"""Pages of processes swapped out to zram, read back from the compressed copy zram keeps in RAM.

A page that Android swaps out goes to zram, a compressed block device held in RAM. The process's page table entry
then holds a swap entry instead of a page (arm64: not valid, swap type in bits 2-7, slot in bits 8 and up; Linux
arch/arm64/include/asm/pgtable.h). Found from the dump itself, without symbols:
  kernel page table   the page that translates addresses of the kernel's linear map to the same places the linear
                      map does (searched in the kernel image, or the whole dump when the image was not found)
  struct zram         the struct whose fourth pointer is the gendisk named zram<n> (Linux drivers/block/zram/zram_drv.h:
                      table, mem_pool, comp, disk), with its compressor's name in the bytes after it
  table               one entry per slot: the zsmalloc handle and a word whose low bits are the compressed size; the
                      entry size (16, 24 or 32 bytes), the width of the index in a handle and the width of the size are
                      the ones under which most sampled slots lead to a block that carries its handle and decompresses
  block               the handle points at the object's location: its page frame number and its index, after a one-bit
                      tag (Linux mm/zsmalloc.c). Every allocated object of a class smaller than a page starts with its own
                      handle with the low bit set, and the compressed bytes follow it.
A page is given back only when the block's first eight bytes are its own handle and the block decompresses to exactly
4,096 bytes. A page zram stored as one repeated value, stored uncompressed, or whose block runs on into the next page of
the zspage, is not read, and the reason is said.
"""
import collections
import re
import struct
import time

from . import parscan

MASK = 0x0000fffffffff000
COMPRESSORS = (b'lzo-rle', b'lzo', b'lz4hc', b'lz4', b'zstd', b'842', b'deflate')
STRIDES = (16, 24, 32)                      # bytes per table entry: handle, flags, then fields some kernels add
SAMPLE = range(1, 2 << 20, 1021)          # slots spread over the first 8 GB of swap: the low ones are often free
_ready = {}


class DecompressError(Exception):
    """The compressed bytes did not decode to one page."""


# ---------------------------------------------------------------------------------------------------- decompressors
def _ext(src, ip, base):
    zeros = 0
    while src[ip] == 0:
        zeros += 1
        ip += 1
    return base + zeros * 255 + src[ip], ip + 1


def _copy(out, dist, length):
    if dist <= 0 or dist > len(out):
        raise DecompressError('match before the start')
    start = len(out) - dist
    if dist >= length:
        out += out[start:start + length]
    else:
        pat = bytes(out[start:])
        reps, rem = divmod(length, dist)
        out += pat * reps + pat[:rem]


def lzo1x_decompress(src, limit=4096):
    """Decode an LZO1X stream of bitstream version 0 or 1 (LZO-RLE, which zram writes). Written from the Linux kernel's
    Documentation/staging/lzo.rst: a version 1 stream starts with 17 and the version byte, and in it a 0001HLLL
    instruction whose distance works out to 0xbfff is a run of zeros of ((X << 3) | LLL) + 4 bytes, X being the byte
    after its two distance bytes. The stream ends at a 0001HLLL instruction of distance 16384."""
    src = bytes(src)
    n = len(src)
    out = bytearray()
    ip, version = 0, 0
    if n >= 5 and src[0] == 17:
        version, ip = src[1], 2
        if version > 1:
            raise DecompressError('LZO bitstream version %d' % version)
    try:
        t = src[ip]
        state = 0
        if t > 17:                                   # first byte: a literal run
            ip += 1
            t -= 17
            out += src[ip:ip + t]
            ip += t
            state = t if t < 4 else 4
        while True:
            t = src[ip]
            ip += 1
            if t < 16:
                if state == 0:                       # 0000LLLL: literal run
                    if t == 0:
                        t, ip = _ext(src, ip, 15)
                    t += 3
                    if ip + t > n:
                        raise DecompressError('literal run past the end')
                    out += src[ip:ip + t]
                    ip += t
                    state = 4
                    continue
                nxt = t & 3
                if state != 4:                       # 2 bytes, up to 1 KiB back
                    _copy(out, (t >> 2) + (src[ip] << 2) + 1, 2)
                else:                                # 3 bytes, 2 to 3 KiB back
                    _copy(out, (t >> 2) + (src[ip] << 2) + 2049, 3)
                ip += 1
            elif t >= 64:                            # 01LDDDSS / 1LLDDDSS
                nxt = t & 3
                _copy(out, ((t >> 2) & 7) + (src[ip] << 3) + 1, (t >> 5) + 1)
                ip += 1
            elif t >= 32:                            # 001LLLLL and two bytes
                length = t & 31
                if length == 0:
                    length, ip = _ext(src, ip, 31)
                v = src[ip] | (src[ip + 1] << 8)
                ip += 2
                nxt = v & 3
                _copy(out, (v >> 2) + 1, length + 2)
            else:                                    # 0001HLLL and two bytes
                v_at = ip
                low = t & 7
                length = low
                if version == 1 and t & 8 and src[ip] | (src[ip + 1] << 8) >= 0xfffc:
                    v = src[ip] | (src[ip + 1] << 8)   # distance 0xbfff: a run of zeros, then one more byte
                    nxt = v & 3
                    run = ((src[ip + 2] << 3) | low) + 4
                    ip += 3
                    out += bytes(run)
                else:
                    if length == 0:
                        length, ip = _ext(src, ip, 7)
                    v = src[ip] | (src[ip + 1] << 8)
                    ip += 2
                    nxt = v & 3
                    dist = ((t & 8) << 11) + (v >> 2)
                    if dist == 0:                    # end of stream
                        if length + 2 != 3 or v_at + 2 != ip:
                            raise DecompressError('malformed end marker')
                        if ip != len(src):
                            raise DecompressError('bytes after the end of the stream')
                        break
                    _copy(out, dist + 0x4000, length + 2)
            state = nxt
            if nxt:
                out += src[ip:ip + nxt]
                ip += nxt
            if len(out) > limit:
                raise DecompressError('more than a page')
    except IndexError:
        raise DecompressError('stream ends inside an instruction') from None
    return bytes(out)


def _has_zstd():
    try:
        from compression import zstd as _z   # pylint: disable=import-outside-toplevel,unused-import
        return True
    except ImportError:
        pass
    try:
        import zstd as _z2                   # pylint: disable=import-outside-toplevel,unused-import
        return True
    except ImportError:
        return False


def zstd_bounded(data):
    """True when a zstd frame cannot decode to much more than a page, from its block headers (RFC 8878, 3.1.1):
    raw and RLE blocks say how much they give and may give a page in all, and at most one compressed block, which
    gives at most 128 KiB. A zram page is one frame, so anything after its last block refuses it too."""
    if len(data) < 6 or data[:4] != b'\x28\xb5\x2f\xfd':
        return False
    fhd = data[4]
    single = (fhd >> 5) & 1
    at = 5 + (0 if single else 1) + (0, 1, 2, 4)[fhd & 3] + (1 if single else 0, 2, 4, 8)[fhd >> 6]
    given = compressed = 0
    while at + 3 <= len(data):
        header = int.from_bytes(data[at:at + 3], 'little')
        last, kind, size = header & 1, (header >> 1) & 3, header >> 3
        at += 3
        if kind == 0:                                   # raw
            given, at = given + size, at + size
        elif kind == 1:                                 # RLE: one byte repeated
            given, at = given + size, at + 1
        elif kind == 2:                                 # compressed
            compressed, at = compressed + 1, at + size
        else:
            return False
        if given > 4096 or compressed > 1:
            return False
        if last:
            return at + (4 if fhd & 4 else 0) == len(data)
    return False


def _zstd(data):
    try:
        from compression import zstd as z    # Python 3.14 and later  # pylint: disable=import-outside-toplevel
        d = z.ZstdDecompressor()
        out = d.decompress(data, max_length=4097)
        if not d.eof or d.unused_data:
            raise DecompressError('zstd stream incomplete, or bytes after it')
        return out
    except ImportError:
        pass
    try:
        import zstd as z2                    # installed with mister_skinnylegs' readers  # pylint: disable=import-outside-toplevel
    except ImportError:
        raise DecompressError('no zstd decoder (Python 3.14, or the zstd package)') from None
    # this decoder takes no output limit: a frame is decoded only when its blocks cannot give much more than a page
    if not zstd_bounded(data):
        raise DecompressError('zstd frame could give more than a page, or holds bytes after it')
    return z2.decompress(data)  # pylint: disable=c-extension-no-member


def decompress(name, data):
    """One page from a zram block compressed with `name`."""
    try:
        if name in ('lzo', 'lzo-rle'):
            return lzo1x_decompress(data)
        if name in ('lz4', 'lz4hc'):
            from scripts.vendor.qnxprobe import lz4_block_decompress   # pylint: disable=import-outside-toplevel
            return lz4_block_decompress(data, limit=4096)
        if name == 'zstd':
            return _zstd(data)
    except DecompressError:
        raise
    except Exception as ex:                  # pylint: disable=broad-exception-caught
        raise DecompressError(str(ex) or type(ex).__name__) from None
    raise DecompressError('compressor %s is not read' % name)


# ---------------------------------------------------------------------------------------------------- whole-dump searches
def _lin(lay, p):
    """File offset of a kernel address of the linear map or the kernel image (kernel_procs.Kernel.v2f)."""
    if lay['img'] is not None and lay['img_lo'] <= p < lay['img_hi']:
        fo = p - lay['img']
        return fo if 0 <= fo < lay['N'] - 8 else None
    q = p - lay['base']
    for s, e, fo in lay['banks']:
        if s <= q < e:
            r = fo + (q - s)
            return r if r < lay['N'] - 8 else None
    return None


def _walk(m, lay, pgd, va):
    """File offset of kernel address va under the page table at pgd, with no fallback to the linear map."""
    t = pgd
    shifts = (39, 30, 21, 12)[4 - lay['levels']:]
    for i, sh in enumerate(shifts):
        e = struct.unpack_from('<Q', m, t + ((va >> sh) & 511) * 8)[0]
        if not e & 1:
            return None
        size = 1 << sh
        phys = (e & MASK) & ~(size - 1) if i < len(shifts) - 1 and not e & 2 else e & MASK
        f = _lin(lay, lay['base'] + phys - lay['phys']) if phys >= lay['phys'] else None
        if f is None or f > lay['N'] - 4096:
            return None
        if i < len(shifts) - 1 and not e & 2:
            return f + (va & (size - 1))
        t = f
    return t + (va & 0xfff)


def _kernel_tables(m, start, end, lay, probes, lo, hi):
    """Pages in [start, end) and [lo, hi) that translate every probe address to where the linear map puts it."""
    i0 = ((probes[0] >> (30 if lay['levels'] == 3 else 39)) & 511) * 8
    out = []
    for fo in range(max(start, lo) + 0xfff & ~0xfff, min(end, hi, len(m) - 4096), 4096):
        if struct.unpack_from('<Q', m, fo + i0)[0] & 1 and all(_walk(m, lay, fo, p) == _lin(lay, p) for p in probes):
            out.append(fo)
    return out


def _pointers(m, start, end, targets):
    """(position, value) of every 8-aligned word in [start, end) equal to one of targets."""
    pat = re.compile(b'|'.join(re.escape(struct.pack('<Q', t)) for t in targets))
    return [(x.start(), struct.unpack_from('<Q', m, x.start())[0])
            for x in pat.finditer(m, start, min(end + 7, len(m))) if not x.start() % 8 and x.start() < end]


# ---------------------------------------------------------------------------------------------------- zram
class Zram:
    """The zram device of a dump, found on first use. page(pte) gives a swapped-out page back, or None and why."""

    def __init__(self, k, phys, levels, log=print, path=None):
        self.k, self.m, self.N, self.phys, self.levels, self.log = k, k.m, len(k.m), phys, levels, log
        self.path = path                 # the dump file, for searching it in parallel
        self.kpgd = self.table = self.compressor = None
        self.stride = self.shift = self.ibits = None
        self.why = None
        self.cache = {}
        self.counts = collections.Counter()
        t0 = time.time()
        try:
            self._find()
        except (struct.error, IndexError, ValueError) as ex:
            self.why = 'zram not found (%s)' % ex
        if self.why:
            log('    zram: %s' % self.why)
        else:
            log('    zram: table at 0x%X, %s, %d-byte entries, size in the low %d bits, %.0f s'
                % (self.table, self.compressor, self.stride, self.shift, time.time() - t0))

    # ---- addresses
    def q(self, fo, o=0):
        return struct.unpack_from('<Q', self.m, fo + o)[0]

    def p2f(self, phys):
        if phys < self.phys:
            return None
        f = self.k.v2f(self.k.base + phys - self.phys)
        return f if f is not None and f <= self.N - 4096 else None

    def _f2v(self, fo):
        for s, e, f0 in self.k.banks:
            if f0 <= fo < f0 + (e - s):
                return self.k.base + s + fo - f0
        return None

    def _walk(self, pgd, va):
        """File offset of kernel address va under the page table at pgd, with no fallback to the linear map."""
        t = pgd
        shifts = (39, 30, 21, 12)[4 - self.levels:]
        for i, sh in enumerate(shifts):
            e = self.q(t, ((va >> sh) & 511) * 8)
            if not e & 1:
                return None
            if i < len(shifts) - 1 and not e & 2:
                size = 1 << sh
                f = self.p2f((e & MASK) & ~(size - 1))
                return f + (va & (size - 1)) if f is not None else None
            t = self.p2f(e & MASK)
            if t is None:
                return None
        return t + (va & 0xfff)

    def kf(self, va):
        f = self.k.v2f(va)
        if f is None:
            f = self._walk(self.kpgd, va)
        return f if f is not None and 0 <= f <= self.N - 8 else None

    # ---- calibration
    def _find(self):
        k, m = self.k, self.m
        probes = [self._f2v(self.N * i // 6 & ~0x1fffff) for i in range(1, 6)]   # addresses spread over all of RAM
        probes = [p for p in probes if p is not None]
        if not probes:
            self.why = 'no address of the linear map to check the kernel page table with'
            return
        if k.img is not None:
            lo, hi = max(0, k.img_lo - k.img), min(self.N, k.img_hi - k.img)
        else:
            lo, hi = 0, self.N
        lay = dict(img=k.img, img_lo=k.img_lo, img_hi=k.img_hi, base=k.base, banks=k.banks, N=self.N, phys=self.phys,
                   levels=self.levels)
        found = parscan.scan(self.path, m, _kernel_tables, (lay, probes, lo, hi))
        if len(found) != 1:
            self.why = 'kernel page table not found (%d candidates)' % len(found)
            return
        self.kpgd = found[0]
        devs = set()
        disks = {self._f2v(x.start() - 12) for x in re.finditer(rb'zram\d{1,2}\x00', m)} - {None}   # gendisk: major,
        if disks:                                                                      # first_minor, minors, disk_name
            for p, _g in parscan.scan(self.path, m, _pointers, (sorted(disks),)):
                if p < 24:
                    continue
                table = self.q(p, -24)
                if table >> 48 != 0xffff or table & 0xfff or self._walk(self.kpgd, table) is None:
                    continue
                c = re.search(rb'\x00(' + b'|'.join(re.escape(n) for n in COMPRESSORS) + rb')\x00', bytes(m[p:p + 1024]))
                if c:
                    devs.add((table, c.group(1).decode()))
        if len(devs) != 1:
            self.why = 'zram device not found (%d candidates)' % len(devs)
            return
        self.table, self.compressor = devs.pop()
        if self.compressor == 'zstd' and not _has_zstd():
            self.why = 'zram blocks are zstd and no zstd decoder is installed (Python 3.14, or the zstd package)'
            self.table = None
            return
        # Entry size and index width. Under a wrong entry size a slot can still land on the start of a real entry
        # (another slot's) and lead to a real block, so the most blocks found does not decide it. The true size
        # divides the table offset of every real block found under any size, and is the largest size that does.
        best = ([], 16, 27)
        for ibits in (27, 28, 26, 29, 30):
            self.ibits = ibits
            found = {}
            for stride in STRIDES:
                self.stride = stride
                found[stride] = [slot for slot in SAMPLE if isinstance(self._locate(slot), tuple)]
            offsets = {stride * slot for stride, slots in found.items() for slot in slots}
            sizes = [stride for stride in STRIDES if offsets and all(o % stride == 0 for o in offsets)]
            if sizes and len(found[max(sizes)]) > len(best[0]):
                best = (found[max(sizes)], max(sizes), ibits)
            if len(best[0]) >= 3:                            # the first width under which blocks are found decides
                break
        hits, self.stride, self.ibits = best
        got, best_shift = 0, 24
        for shift in (24, 13):                               # the width of the size: most blocks that decompress
            self.shift = shift
            n = sum(1 for slot in hits[:200] if self._read(slot)[0] is not None)
            if n > got:
                got, best_shift = n, shift
        if got < 3 or got * 5 < min(len(hits), 200) * 4:             # most of the blocks found have to decompress
            self.why = 'zram table layout not recognised (%d blocks found in %d sampled slots, %d decompressed)' % (
                len(hits), len(SAMPLE), got)
            self.table = None
            return
        self.shift = best_shift

    # ---- pages
    def _locate(self, slot):
        """(table entry's second word, file offset of the block's page, offset of the block in it), or why not."""
        entry = self.table + slot * self.stride
        f = self._walk(self.kpgd, entry)
        g = self._walk(self.kpgd, entry + 8)                  # the flags can start the next page of the table
        if f is None or g is None:
            return 'zram table page not in dump'
        h, v = self.q(f), self.q(g)
        hf = self.kf(h) if h else None
        if hf is None:
            return 'zram slot holds one repeated value or is free' if not v & 0xfff else 'zram block handle not in dump'
        pf = self.p2f((self.q(hf) >> 1 >> self.ibits) << 12)
        if pf is None:
            return 'zram block page not in dump'
        page = bytes(self.m[pf:pf + 4096])
        want = struct.pack('<Q', h | 1)
        o = page.find(want)
        while o != -1 and o % 8:
            o = page.find(want, o + 1)
        if o == -1:
            return 'zram block not found at its handle'
        return v, pf, o

    def _read(self, slot):
        r = self._locate(slot)
        if isinstance(r, str):
            return None, r
        v, pf, o = r
        size = v & ((1 << self.shift) - 1)
        if size == 0:
            return None, 'zram slot holds one repeated value or is free'
        if size >= 4096:
            return None, 'zram stored the page uncompressed, not read'
        if o + 8 + size > 4096:
            return None, 'zram block runs on into another page, not read'
        try:
            out = decompress(self.compressor, bytes(self.m[pf + o + 8:pf + o + 8 + size]))
        except DecompressError as ex:
            if str(ex).startswith('no zstd decoder'):
                return None, 'zram blocks are zstd and no zstd decoder is installed'
            return None, 'zram block did not decompress'
        if len(out) != 4096:
            return None, 'zram block did not decompress to one page'
        return out, 'read from zram'

    def page(self, pte):
        """(4,096 bytes or None, what happened) for the page of a swap entry."""
        if self.table is None:
            return None, self.why or 'zram not found'
        if (pte >> 2) & 0x3f:
            return None, 'swapped out to another swap area'
        slot = (pte >> 8) & ((1 << 50) - 1)
        if slot not in self.cache:
            self.cache[slot] = self._read(slot)
            self.counts[self.cache[slot][1]] += 1
        return self.cache[slot]


def calibrated(k, phys, levels, log=print, path=None):
    """Zram(k, ...), found once per dump."""
    if _ready.get('dump') is not k.m:
        _ready.clear()
        _ready.update(dump=k.m, zram=Zram(k, phys, levels, log=log, path=path))
    return _ready['zram']


def lazy(k, phys, levels, log=print, path=None):
    """A page(pte) function that finds zram only when the first swapped-out page is asked for, and reports what it read
    when first asked."""
    def page(pte):
        z = calibrated(k, phys, levels, log, path)
        return z.page(pte)
    return page


def report(what, log=print):
    """Log what became of the swapped-out pages asked for since the last report, if zram was looked for."""
    z = _ready.get('zram')
    if z is not None and z.counts:
        log('    zram, %s: %s' % (what, ', '.join('%d %s' % (n, w) for w, n in z.counts.most_common())))
        z.counts.clear()


def forget():
    _ready.clear()
