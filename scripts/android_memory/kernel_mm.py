"""Process command lines, memory-mapped files and removable storage from the kernel, without symbols.

Builds on a calibrated kernel_procs.Kernel. Offsets are found from the dump itself:
  task_struct -> mm        the pointer that equals the next one (mm == active_mm) for user tasks and leads to a
                           struct whose code/data/brk/stack/arg/env block has the shape of mm_struct's
  mm_struct -> pgd         page-aligned pointer to a table whose entries are valid table descriptors
  arguments                arg_start..arg_end of the process, read through its own page tables (arm64, 4 KiB
                           pages, 3 or 4 levels); the physical base of RAM is the one under which the most
                           command lines read as text
  mm_struct -> mmap        first vm_area_struct (vm_start, vm_end, vm_next) at offset 0 (kernels before 6.1)
  vm_area_struct           vm_mm (back pointer), vm_flags (VM_MAYREAD set), vm_file (a struct file with a path)
  struct mount -> devname  pointer to a device name ("/dev/block/...", "tmpfs", "proc"...)
Pages of a process that were swapped out (zram) or not in the dump cannot be read. A page table entry that is not
empty and has no valid bit and no bits above 57 is a swap entry (arm64, Linux arch/arm64/include/asm/pgtable.h); how
many there are is logged.
"""
import collections
import re
import struct

MASK = 0x0000fffffffff000
PHYS_BASES = (0x80000000, 0x40000000, 0x0, 0x880000000, 0x100000000, 0x8080000000)
SYSTEM = re.compile(r'^/(system|system_ext|vendor|product|odm|apex|dev|proc|sys|data/dalvik-cache|data/misc/apexdata|'
                    r'data/resource-cache|data/misc/shared_relro|linkerconfig|memfd:|anon_inode:|bionic|'
                    r'data/system/package_cache)(/|$)')
# where Android's volume daemon mounts an SD card or a USB drive (AOSP android-14.0.0_r1, system/vold commit
# ab623c5088f8c55eaccf44ae9cf0cde7b96c44ca, model/PublicVolume.cpp and model/PrivateVolume.cpp)
REMOVABLE = re.compile(r'^/(mnt/media_rw|mnt/expand|mnt/runtime/\w+|storage)/(?!emulated(/|$)|self(/|$))[^/]+')
VOLD = re.compile(r'^/dev/block/vold/public:')
DEVNAME = re.compile(rb'^(/dev/[\w./:-]+|[a-z][\w-]{1,30}|/[\w./:-]+|[\w-]+:[\w./:-]+)$')
MAP_COLUMNS = ['pid', 'process', 'uid', 'path', 'mappings', 'size_kb', 'permissions', 'first_address']
CMD_COLUMNS = ['pid', 'ppid', 'uid', 'comm', 'command_line', 'arguments_read']
MOUNT_COLUMNS = ['mount_point', 'device', 'fs_type', 'mount_namespaces', 'files_seen']


def _permissions(flags):
    """r, w, x and s (shared) or p (private) from vm_flags: VM_READ 1, VM_WRITE 2, VM_EXEC 4, VM_SHARED 8."""
    return ''.join((('-', 'r')[flags & 1], ('-', 'w')[flags >> 1 & 1], ('-', 'x')[flags >> 2 & 1], ('p', 's')[flags >> 3 & 1]))


SHIFTS = (39, 30, 21, 12)


def swap_entry(e):
    """True for a page table entry of a page that was swapped out."""
    return e != 0 and not e & 1 and e >> 58 == 0


def leaf_entry(m, pgd, va, levels, p2f):
    """The last-level page table entry of user address va under pgd, or None when a table above it is missing."""
    t = pgd
    for s in SHIFTS[4 - levels:]:
        e, = struct.unpack_from('<Q', m, t + ((va >> s) & 511) * 8)
        if s == 12:
            return e
        t = p2f(e & MASK) if e & 3 == 3 else None
        if t is None:
            return None
    return None


def swapped_out(m, pgd, va, levels, p2f):
    """True when the page tables at pgd say that the page of user address va was swapped out."""
    t = pgd
    for s in SHIFTS[4 - levels:]:
        e, = struct.unpack_from('<Q', m, t + ((va >> s) & 511) * 8)
        if s == 12:
            return swap_entry(e)
        t = p2f(e & MASK) if e & 3 == 3 else None             # else no table below: not mapped, or one large block
        if t is None:
            return False
    return False


class MM:
    swap = None                          # gives back a swapped-out page from zram (zram.Zram.page), when set

    def __init__(self, k, log=print):
        self.k, self.m, self.log = k, k.m, log
        self.ok = False
        self.VMM = self.VFLAGS = self.VFILE = None
        try:
            self._calibrate()
            self.ok = True
        except (RuntimeError, IndexError, struct.error, TypeError, ValueError) as e:
            log('    process memory: offsets not found (%s)' % e)

    # ------------------------------------------------------------------ calibration
    def _argblock(self, mm):
        v = struct.unpack_from('<11Q', self.m, mm + self.ARG)
        return v if v[7] < v[8] == v[9] <= v[10] else None

    def _calibrate(self):
        k, m = self.k, self.m
        ts = k.tasks()
        self.tasks = ts
        cand = ts[-200:]
        sc = collections.Counter()
        for off in range(-k.TASKS, -k.TASKS + 320, 8):
            for c in cand:
                va = k.q(c, off)
                mm = k.v2f(va) if va and va == k.q(c, off + 8) else None
                if mm is None or va == k.base + k._f2v_linear(c + off):          # empty list points to itself  # pylint: disable=protected-access
                    continue
                for a in range(0, 1200, 8):
                    v = struct.unpack_from('<11Q', m, mm + a)
                    if all(0 < x < 1 << 48 for x in v) and v[0] < v[1] <= v[2] <= v[3] and v[4] <= v[5] \
                            and v[7] < v[8] == v[9] < v[10] and v[8] - v[7] < 1 << 17:
                        sc[(off, a)] += 1
                        break
        if not sc:
            raise RuntimeError('no mm_struct')
        (self.MM, self.ARG), _ = sc.most_common(1)[0]
        mms = [k.v2f(k.q(c, self.MM)) for c in cand]
        mms = [x for x in mms if x is not None][:80]
        sc = collections.Counter()
        for off in range(8, 256, 8):
            for mm in mms:
                v = k.q(mm, off)
                t = k.v2f(v) if v & 0xfff == 0 and v >> 48 == 0xffff else None
                if t is None:
                    continue
                nz = [e for e in struct.unpack_from('<512Q', m, t) if e]
                if nz and all(e & 3 == 3 for e in nz) and len(nz) < 128:
                    sc[off] += 1
        if not sc:
            raise RuntimeError('no pgd')
        self.PGD = sc.most_common(1)[0][0]
        best = None
        for po in PHYS_BASES:
            for levels in (3, 4):
                self.phys, self.levels = po, levels
                n = 0
                for c in cand[-120:]:
                    s = self.cmdline(c, limit=64)
                    if s and (s[:1].isalnum() or s[:1] == '/'):
                        n += 1
                if best is None or n > best[0]:  # pylint: disable=unsubscriptable-object
                    best = (n, po, levels)
        if best is None or best[0] < 5:
            raise RuntimeError('page tables could not be read')
        _, self.phys, self.levels = best
        self._calibrate_vma(mms)
        self.log('    process memory: mm -%d from comm, args +%d, pgd +%d, RAM physical base 0x%X, %d-level tables; '
                 'vma: mm +%s, flags +%s, file +%s' % (-self.MM, self.ARG, self.PGD, self.phys, self.levels,
                                                      self.VMM, self.VFLAGS, self.VFILE))

    def _calibrate_vma(self, mms):
        k = self.k
        vmas = []
        for mm in mms[:40]:
            vmas += [v for v in self._vmas_of(mm, 3000)]
        self.VMM = self.VFLAGS = self.VFILE = None
        if len(vmas) < 100:
            return
        sc = collections.Counter()
        for off in range(24, 200, 8):
            for v in vmas[:3000]:
                p = k.v2f(k.q(v, off))
                if p is not None and p in set(mms):
                    sc[off] += 1
        self.VMM = sc.most_common(1)[0][0] if sc else None
        sc = collections.Counter()
        for off in range(80, 280, 8):
            for v in vmas[:1500:3]:
                p = k.q(v, off)
                f = k.v2f(p) if p else None
                if f is None:
                    continue
                try:
                    pth = k.path(f)
                except (struct.error, TypeError, IndexError):
                    pth = None
                if pth and len(pth) > 4 and ('.so' in pth or '.apk' in pth or pth.startswith('/dev/')):
                    sc[off] += 1
        self.VFILE = sc.most_common(1)[0][0] if sc else None
        sc = collections.Counter()
        for off in range(32, (self.VFILE or 200), 8):
            vals = [k.q(v, off) for v in vmas[:3000]]
            if all(x < 1 << 40 for x in vals) and len({x & 7 for x in vals}) >= 3:
                n = sum(1 for x in vals if x & 0x10)
                if n > 0.9 * len(vals):
                    sc[off] = n
        self.VFLAGS = sc.most_common(1)[0][0] if sc else None

    # ------------------------------------------------------------------ user memory
    def _p2f(self, phys):
        return self.k.v2f(self.k.base + phys - self.phys)

    def u2f(self, pgd, va):
        """File offset of user virtual address va under page table pgd (file offset), or None."""
        t = pgd
        shifts = (30, 21, 12) if self.levels == 3 else (39, 30, 21, 12)
        for i, sh in enumerate(shifts):
            e = struct.unpack_from('<Q', self.m, t + ((va >> sh) & 511) * 8)[0]
            if not e & 1:
                return None
            if i < len(shifts) - 1 and not e & 2:                 # block mapping
                size = 1 << sh
                f = self._p2f((e & MASK) & ~(size - 1))
                return f + (va & (size - 1)) if f is not None else None
            t = self._p2f(e & MASK)
            if t is None:
                return None
        return t + (va & 0xfff)

    def read(self, pgd, va, n, zram=None):
        """Bytes va..va+n of a process, up to the first page that cannot be read; None when that is the first. A page
        swapped out is taken from zram when self.swap is set; then True is appended to the list zram, when given."""
        out = bytearray()
        while n > 0:
            f = self.u2f(pgd, va)
            take = min(n, 4096 - (va & 0xfff))
            if f is None:
                pte = leaf_entry(self.m, pgd, va, self.levels, self._p2f) if self.swap is not None else None
                page = self.swap(pte)[0] if pte is not None and swap_entry(pte) else None
                if page is None:
                    return bytes(out) if out else None
                out += page[va & 0xfff:(va & 0xfff) + take]
                if zram is not None:
                    zram.append(True)
            else:
                out += self.m[f:f + take]
            va += take
            n -= take
        return bytes(out)

    def mm_of(self, c):
        return self.k.v2f(self.k.q(c, self.MM))

    def mapped(self, pgd):
        """(address, dump offset, size) of the pages and blocks a process has in RAM, in address order."""
        def walk(t, level, base):
            s = SHIFTS[4 - level]
            for i, e in enumerate(struct.unpack_from('<512Q', self.m, t)):
                if not e & 1:
                    continue
                va = base + (i << s)
                if level > 1 and e & 2:
                    low = self._p2f(e & MASK)
                    if low is not None and low + 4096 <= len(self.m):
                        yield from walk(low, level - 1, va)
                    continue
                f = self._p2f(e & MASK & ~((1 << s) - 1)) if e & 2 or level > 1 else None
                if f is not None and f + (1 << s) <= len(self.m):
                    yield va, f, 1 << s
        if pgd is not None and pgd + 4096 <= len(self.m):
            yield from walk(pgd, self.levels, 0)

    def swapped_pages(self):
        """(entries of swapped-out pages, entries of pages in RAM, processes) over every process's page tables. A page
        that several processes share counts once for each."""
        out = pages = 0
        done = set()

        def walk(t, level):
            nonlocal out, pages
            es = struct.unpack_from('<512Q', self.m, t)
            if level == 1:
                live = sum(1 for e in es if e & 1)
                pages += live
                if live + es.count(0) < 512:
                    out += sum(1 for e in es if swap_entry(e))
                return
            for e in es:
                low = self._p2f(e & MASK) if e & 3 == 3 else None
                if low is not None and low + 4096 <= len(self.m):
                    walk(low, level - 1)
        for c in self.tasks:
            mm = self.mm_of(c)
            pgd = self.k.v2f(self.k.q(mm, self.PGD)) if mm is not None and mm not in done else None
            if pgd is not None and pgd + 4096 <= len(self.m):
                done.add(mm)
                walk(pgd, self.levels)
        return out, pages, len(done)

    def cmdline(self, c, limit=4096):
        return self.arguments(c, limit)[0]

    def arguments(self, c, limit=4096, zram=None):
        """(command line or None, True when all of it was read). zram: as for read()."""
        mm = self.mm_of(c)
        if mm is None:
            return None, False
        v = self._argblock(mm)
        pgd = self.k.v2f(self.k.q(mm, self.PGD))
        if v is None or pgd is None:
            return None, False
        b = self.read(pgd, v[7], min(v[8] - v[7], limit), zram)
        if not b:
            return None, False
        parts = [p for p in b.split(b'\0')]
        while parts and not parts[-1].strip(b' '):
            parts.pop()
        s = ' '.join(p.decode('utf-8', 'replace').rstrip(' ') for p in parts)
        return (s, len(b) == v[8] - v[7]) if s.isprintable() else (None, False)

    def _vmas_of(self, mm, limit=20000):
        k = self.k
        v = k.v2f(k.q(mm, 0))
        last = 0
        for _ in range(limit):
            if v is None:
                return
            s, e = struct.unpack_from('<QQ', self.m, v)
            if not (last <= s < e < 1 << 48):
                return
            yield v
            last = e
            nxt = k.q(v, 16)
            v = k.v2f(nxt) if nxt else None

    # ------------------------------------------------------------------ outputs
    def collect(self):
        """(command line rows, mapped file rows, removable storage rows)."""
        k = self.k
        procs = {r['task_struct'] + k.COMM: r for r in k.processes()}
        cmd_rows, maps, files_by_mnt = [], collections.defaultdict(dict), collections.Counter()
        path_cache = {}
        seen_mm = set()
        for c in self.tasks:
            r = procs.get(c)
            if r is None:
                continue
            mm = self.mm_of(c)
            if mm is None or r['pid'] != r['tgid']:
                continue
            zr = []
            cl, whole = self.arguments(c, zram=zr)
            read = 'no' if cl is None else 'yes' if whole else 'in part'
            cmd_rows.append(dict(offset=c, pid=r['pid'], ppid=r['ppid'], uid=r['uid'], comm=r['comm'], command_line=cl or '',
                                 arguments_read=read + ' (from zram)' if cl is not None and zr else read))
            if mm in seen_mm or self.VFILE is None:
                continue
            seen_mm.add(mm)
            name = cl.split(' ')[0] if cl else r['comm']
            for v in self._vmas_of(mm):
                fp = k.q(v, self.VFILE)
                if not fp:
                    continue
                f = k.v2f(fp)
                if f is None:
                    continue
                key = (k.q(f, k.MNT), k.q(f, k.DENTRY))
                if key not in path_cache:
                    try:
                        path_cache[key] = k.path_of(*key)
                    except (struct.error, TypeError, IndexError):
                        path_cache[key] = None
                    files_by_mnt[key[0]] += 1
                p = path_cache[key]
                if not p:
                    continue
                s, e = struct.unpack_from('<QQ', self.m, v)
                d = maps[(r['pid'], name, r['uid'])].setdefault(p, [0, 0, set(), s, v])   # v: first vm_area_struct
                d[0] += 1
                d[1] += (e - s) // 1024
                if self.VFLAGS is not None:               # else the permissions are not known and stay empty
                    d[2].add(_permissions(k.q(v, self.VFLAGS)))
        map_rows = []
        for (pid, name, uid), files in maps.items():
            for p, (n, kb, perms, first, vma) in files.items():
                if not SYSTEM.match(p):
                    map_rows.append(dict(offset=vma, pid=pid, process=name, uid=uid, path=p, mappings=n, size_kb=kb,
                                         permissions=' '.join(sorted(perms)), first_address='0x%x' % first))
        mounts = self._mounts(files_by_mnt)
        storage = [r for r in mounts if REMOVABLE.match(r['mount_point'] or '') or VOLD.match(r['device'])]
        map_rows.sort(key=lambda r: (r['process'], r['pid'], r['path']))
        self.log('    process memory: %d command lines (%d read), %d mapped files in %d processes, '
                 '%d mounts, %d of them removable storage'
                 % (len(cmd_rows), sum(1 for r in cmd_rows if r['arguments_read'].startswith('yes')), len(map_rows),
                    len(maps), len(mounts), len(storage)))
        return cmd_rows, map_rows, storage

    def _mount_base(self, vm_va):
        k = self.k
        vm = k.v2f(vm_va)
        if vm is None:
            return None
        if k.mount_layout == 'samsung_bp_mount':
            return k.v2f(k.q(vm, k.BP))
        return k.v2f(vm_va - 32)

    def _mounts(self, files_by_mnt):
        k = self.k
        # also every open file's mount
        for c in self.tasks:
            try:
                for f in k._fds(c):  # pylint: disable=protected-access
                    files_by_mnt[k.q(f, k.MNT)] += 1
            except (struct.error, TypeError):
                continue
        bases = {vm: self._mount_base(vm) for vm in files_by_mnt}
        bases = {vm: b for vm, b in bases.items() if b is not None}
        sc = collections.Counter()
        for vm, b in bases.items():
            for off in range(32, 400, 8):
                s = k.cstr(k.deref(b, off), 128)
                if s and DEVNAME.match(s.encode('utf-8', 'replace')):
                    sc[off] += 1
        dev_off = sc.most_common(1)[0][0] if sc else None
        rows = {}
        for vm, b in bases.items():
            vmf = k.v2f(vm)
            try:
                root = k.q(vmf, 0)
                mp = k.path_of(vm, root)
            except (struct.error, TypeError, IndexError):
                continue
            dev = k.cstr(k.deref(b, dev_off), 256) if dev_off is not None else ''
            sb = k.deref(vmf, k.SB)
            t = k.deref(sb, k.STYPE) if sb is not None and k.STYPE is not None else None
            fs = k.cstr(k.deref(t, 0), 32) if t is not None else ''
            key = (mp, dev or '', fs or '')
            r = rows.setdefault(key, dict(offset=vmf, mount_point=mp, device=dev or '', fs_type=fs or '',
                                          mount_namespaces=0, files_seen=0))
            r['mount_namespaces'] += 1                  # the same mount copied into each namespace
            r['files_seen'] += files_by_mnt[vm]
        return sorted(rows.values(), key=lambda r: (r['mount_point'] or '', r['device']))
