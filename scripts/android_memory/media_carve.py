"""Carve images and videos from a RAM dump by their file structure.

Each candidate is found by its file signature, then its internal structure is followed to find
where it ends and whether it is whole:
  JPEG  markers and segment lengths up to the image data, then the end-of-image marker
  PNG   every chunk's CRC-32 must match (a mismatch means the file is not contiguous in RAM)
  GIF   blocks up to the trailer
  WebP  RIFF size, VP8/VP8L/VP8X chunk
  MP4/3GP/MOV/HEIC  top-level boxes (ftyp, moov, mdat...) whose sizes must chain
RAM holds files in 4 KB pages that are often not next to each other, so anything larger than a page
may be cut short or mixed with other data. `status` says what was confirmed; `decodes` (when Pillow
is installed) says whether an image decoder accepted the bytes.
"""
import hashlib, io, os, re, struct, zlib

from . import parscan

try:
    from PIL import Image                      # optional: only used to confirm images decode
except ImportError:                            # pragma: no cover
    Image = None

MAX_IMAGE = 32 << 20
MAX_VIDEO = 512 << 20
MIN_SIZE = 256

SIG = re.compile(rb'\xff\xd8\xff[\xc0-\xfe]|\x89PNG\r\n\x1a\n|GIF8[79]a|RIFF[\x00-\xff]{4}WEBP|'
                 rb'[\x00-\xff]{4}ftyp(?:isom|iso[2-6]|mp4[12]|avc1|3gp[4-6]|3g2a|qt  |M4V |heic|heix|mif1|msf1|dash|MSNV)',
                 re.S)


# ---------------------------------------------------------------- JPEG
def _exif(seg):
    """A few EXIF fields from an APP1 'Exif' segment: Make, Model, DateTimeOriginal, GPS present."""
    out = {}
    if not seg.startswith(b'Exif\0\0') or len(seg) < 14:
        return out
    t = seg[6:]
    le = t[:2] == b'II'
    E = '<' if le else '>'
    try:
        def ifd(off):
            n, = struct.unpack_from(E + 'H', t, off)
            for i in range(min(n, 200)):
                tag, typ, cnt, val = struct.unpack_from(E + 'HHI4s', t, off + 2 + i * 12)
                yield tag, typ, cnt, val, off + 2 + i * 12 + 8

        def string(typ, cnt, val):
            if typ != 2:
                return None
            raw = val[:cnt] if cnt <= 4 else t[struct.unpack(E + 'I', val)[0]:][:cnt]
            return raw.split(b'\0')[0].decode('latin-1', 'replace').strip() or None

        def rationals(typ, cnt, val):
            if typ not in (5, 10) or not 1 <= cnt <= 3:
                return None
            o = struct.unpack(E + 'I', val)[0]
            out_ = []
            for i in range(cnt):
                num, den = struct.unpack_from(E + ('II' if typ == 5 else 'ii'), t, o + 8 * i)
                if den == 0:
                    return None
                out_.append(num / den)
            return out_

        first, = struct.unpack_from(E + 'I', t, 4)
        sub = gps = None
        for tag, typ, cnt, val, _ in ifd(first):
            if tag == 0x010F: out['exif_make'] = string(typ, cnt, val)
            elif tag == 0x0110: out['exif_model'] = string(typ, cnt, val)
            elif tag == 0x0132: out['exif_datetime'] = string(typ, cnt, val)
            elif tag == 0x8769: sub = struct.unpack(E + 'I', val)[0]
            elif tag == 0x8825:
                out['exif_gps'] = 'present'
                gps = struct.unpack(E + 'I', val)[0]
        if sub:
            for tag, typ, cnt, val, _ in ifd(sub):
                if tag == 0x9003: out['exif_datetime_original'] = string(typ, cnt, val)
        if gps:
            g = {}
            for tag, typ, cnt, val, _ in ifd(gps):
                if tag in (1, 3): g[tag] = string(typ, cnt, val)            # N/S, E/W
                elif tag in (2, 4, 7): g[tag] = rationals(typ, cnt, val)    # lat, lon, time
                elif tag == 29: g[tag] = string(typ, cnt, val)              # date
            for ref, key, name, lim in ((1, 2, 'exif_latitude', 90), (3, 4, 'exif_longitude', 180)):
                d = g.get(key)
                if d and len(d) == 3 and g.get(ref) in ('N', 'S', 'E', 'W'):
                    v = d[0] + d[1] / 60 + d[2] / 3600
                    if g[ref] in ('S', 'W'):
                        v = -v
                    if -lim <= v <= lim and v != 0:
                        out[name] = round(v, 7)
            if g.get(29) and g.get(7) and len(g[7]) == 3:
                h, mi, s = g[7]
                out['exif_gps_time_utc'] = '%s %02d:%02d:%02d' % (g[29].replace(':', '-'), h, mi, s)
    except (struct.error, IndexError):
        pass
    return out


def jpeg(m, o, end):
    p, w = o + 2, {}
    sof = dqt = False
    while p + 4 <= end:
        if m[p] != 0xFF:
            return None
        mk = m[p + 1]
        if mk == 0xFF:
            p += 1; continue
        ln, = struct.unpack_from('>H', m, p + 2)
        if ln < 2:
            return None
        seg = m[p + 4:p + 2 + ln]
        if 0xC0 <= mk <= 0xCF and mk not in (0xC4, 0xC8, 0xCC):
            if len(seg) >= 5:
                h, wd = struct.unpack_from('>HH', seg, 1)
                w.update(width=wd, height=h); sof = True
        elif mk == 0xDB: dqt = True
        elif mk == 0xC4: pass                     # DHT: not needed to accept the image
        elif mk == 0xE1: w.update(_exif(bytes(seg)))
        elif mk == 0xDA:
            if not (sof and dqt) or not w.get('width') or not w.get('height'):
                return None
            q = p + 2 + ln
            lim = min(end, q + MAX_IMAGE)
            while q < lim:
                q = m.find(b'\xff', q, lim)
                if q < 0:
                    break
                nx = m[q + 1]
                if nx == 0xD9:
                    return q + 2, 'complete (end-of-image marker reached)', w
                if nx == 0x00 or 0xD0 <= nx <= 0xD7 or nx == 0xFF:
                    q += 1; continue
                if nx == 0xDA or nx == 0xC4 or nx == 0xDB or nx == 0xDD:   # progressive: more scans
                    q += 1; continue
                return q, 'cut short (unexpected marker in image data)', w
            return None
        p += 2 + ln
    return None


# ---------------------------------------------------------------- PNG
def png(m, o, end):
    p, w, n = o + 8, {}, 0
    while p + 12 <= end:
        ln, typ = struct.unpack_from('>I4s', m, p)
        if ln > MAX_IMAGE or not typ.isalpha():
            return (p, 'cut short at chunk %d (bad chunk header)' % n, w) if n else None
        data = m[p + 8:p + 8 + ln]
        crc, = struct.unpack_from('>I', m, p + 8 + ln)
        if zlib.crc32(typ + data) & 0xffffffff != crc:
            return (p, 'cut short at chunk %d (%s CRC mismatch: not contiguous in RAM)' % (n, typ.decode()), w) if n else None
        if typ == b'IHDR':
            w['width'], w['height'] = struct.unpack_from('>II', data)
        n += 1
        p += 12 + ln
        if typ == b'IEND':
            return p, 'complete (every chunk CRC matched)', w
    return None


# ---------------------------------------------------------------- GIF / WebP
def gif(m, o, end):
    w = dict(zip(('width', 'height'), struct.unpack_from('<HH', m, o + 6)))
    flags = m[o + 10]
    p = o + 13 + (3 * (2 << (flags & 7)) if flags & 0x80 else 0)
    while p < min(end, o + MAX_IMAGE):
        b = m[p]
        if b == 0x3B:
            return p + 1, 'complete (trailer reached)', w
        if b == 0x21:
            p += 2
        elif b == 0x2C:
            fl = m[p + 9]; p += 10 + (3 * (2 << (fl & 7)) if fl & 0x80 else 0) + 1
        else:
            return (p, 'cut short (bad block)', w) if p > o + 13 else None
        while True:
            sz = m[p]; p += 1 + sz
            if sz == 0:
                break
    return None


def webp(m, o, end):
    size, = struct.unpack_from('<I', m, o + 4)
    if not 12 < size < MAX_IMAGE or m[o + 12:o + 15] != b'VP8' or o + 8 + size > min(end, len(m)):
        return None                                  # a file cut off by the end of the dump is not taken
    return o + 8 + size, 'complete per RIFF size (not verified further)', {}


# ---------------------------------------------------------------- MP4 family
TOP = {b'ftyp', b'moov', b'mdat', b'free', b'skip', b'wide', b'uuid', b'meta', b'pdin', b'moof', b'mfra',
       b'sidx', b'styp', b'udta', b'pnot', b'iinf', b'iloc', b'idat'}


def mp4(m, o, end):
    p, boxes, w, cut = o, [], {}, ''
    while p + 8 <= end and p - o < MAX_VIDEO:
        sz, typ = struct.unpack_from('>I4s', m, p)
        if sz == 1 and p + 16 <= end:
            sz, = struct.unpack_from('>Q', m, p + 8)
        if typ == b'mdat' and sz == 0:             # runs to the end of its file, which the dump does not record
            cut = 'mdat of unknown length'
            break
        if typ not in TOP or sz < 8:
            break
        if p + sz > min(end, o + MAX_VIDEO):
            cut = '%s longer than the dump or the size limit' % typ.decode()
            break
        if typ == b'moov':
            q, stop = p + 8, p + sz                # the movie header is one of the boxes inside, whole
            while q + 28 <= stop and 8 <= (size := struct.unpack_from('>I', m, q)[0]) <= stop - q:
                if m[q + 4:q + 8] != b'mvhd':
                    q += size
                    continue
                if size >= 28 and m[q + 8] == 0:
                    ct, _, ts, dur = struct.unpack_from('>IIII', m, q + 12)
                    if ts:
                        w['duration_s'] = round(dur / ts, 2)
                    if ct > 2082844800:
                        w['created_epoch'] = ct - 2082844800
                break
        boxes.append(typ.decode())
        p += sz
    if not boxes or boxes[0] != 'ftyp' or len(boxes) < 2:
        return None
    whole = 'moov' in boxes and 'mdat' in boxes
    w['boxes'] = ' '.join(boxes)
    return p, ('cut short (%s)' % cut if cut else
               'box sizes chain; moov and mdat present (contents not verified)' if whole else 'box sizes chain, but moov or mdat missing'), w


KIND = [(b'\xff\xd8\xff', 'jpg', jpeg), (b'\x89PNG', 'png', png), (b'GIF8', 'gif', gif), (b'RIFF', 'webp', webp)]


def _candidates(m, a, b):
    """Worker: (offset, end, type, status, info, sha256) for structures whose signature starts in [a, b)."""
    N, out = len(m), []
    for x in SIG.finditer(m, a, min(N, b + 16)):
        o = x.start()
        if o >= b:
            break
        head = m[o:o + 4]
        if m[o + 4:o + 8] == b'ftyp':
            ext, fn = 'mp4', mp4
            brand = m[o + 8:o + 12]
            if brand in (b'heic', b'heix', b'mif1', b'msf1'):
                ext = 'heic'
            elif brand.startswith(b'3g'):
                ext = '3gp'
            elif brand == b'qt  ':
                ext = 'mov'
        else:
            ext, fn = next(((e, f) for s_, e, f in KIND if head.startswith(s_)), (None, None))
            if not fn:
                continue
        try:
            r = fn(m, o, N)
        except (struct.error, IndexError):
            r = None
        if not r:
            continue
        stop, status, info = r
        if stop - o < MIN_SIZE:
            continue
        out.append((o, stop, ext, status, info, hashlib.sha256(m[o:stop]).hexdigest()))
    return out


def png_whole(m, start, gaps):
    """True when every page edge in gaps lies inside what a chunk's CRC covers, so that the CRC vouches for both sides of
    it. Not enough: an edge between two chunks, right after a chunk's length (images from one encoder can have chunks of
    the same length in the same place), or one that cuts through the length or the CRC itself."""
    p, left = start + 8, set(gaps)
    while left and p + 12 <= len(m) and p <= max(left):
        size = struct.unpack_from('>I', m, p)[0]
        left -= {g for g in left if p + 4 < g <= p + 8 + size}
        p += 12 + size
    return not left


def candidates(m, path, order):
    """(files that are one piece, files that cross an unproven page edge), as carve takes them."""
    hits = sorted(parscan.scan(path, m, _candidates))
    good, rest = [], []
    for h in hits:
        gaps = order.gaps(h[0], h[1])
        sure = not gaps or (h[2] == 'png' and h[3].startswith('complete') and png_whole(m, h[0], gaps))
        (good if sure else rest).append(h)
    have = {h[5] for h in good}
    return sorted(good + [h for h in rest if h[5] in have]), [h for h in rest if h[5] not in have]


def carve(m, outdir, hits, progress=print):
    """Return one row per distinct carved file (by SHA-256); files are written to outdir.
    hits: one of the lists of candidates()."""
    outdir = str(outdir)
    if outdir.startswith('\\\\?\\'):                # ALEAPP passes extended-length paths
        outdir = outdir[4:]
    os.makedirs(outdir, exist_ok=True)
    found = {}
    for o, stop, ext, status, info, h in hits:
        if h in found:
            found[h]['_offs'].add(o)                   # copies = distinct places in the dump
            found[h]['copies'] = len(found[h]['_offs'])
            continue
        data = m[o:stop]
        size = stop - o
        decodes = None
        if Image is not None and ext in ('jpg', 'png', 'gif', 'webp'):
            try:
                with Image.open(io.BytesIO(data)) as im:
                    im.load()
                decodes = 'yes'
            except Exception as ex:                    # noqa: BLE001  # pylint: disable=broad-exception-caught
                # Pillow's message can name its own in-memory object (<... object at 0x...>): drop it, it is not a dump offset
                decodes = 'no: %s' % re.sub(r'\s*<[^<>]* at 0x[0-9A-Fa-f]+>', '', str(ex))[:60].strip()
        name = '%010X.%s' % (o, ext)
        with open(os.path.join(outdir, name), 'wb') as f:
            f.write(data)
        row = dict(offset=o, type=ext, size=size, file=name, status=status, decodes=decodes, sha256=h, copies=1, _offs={o},
                   pages=(size + (o & 4095) + 4095) // 4096)
        row.update(info)
        found[h] = row
        if len(found) % 1000 == 0:
            progress('    %d distinct files carved' % len(found))
    for r in found.values():
        r.pop('_offs', None)
    return list(found.values())


COLUMNS = ['type', 'size', 'width', 'height', 'status', 'decodes', 'exif_make', 'exif_model',
           'exif_datetime_original', 'exif_latitude', 'exif_longitude', 'exif_gps_time_utc', 'duration_s',
           'copies', 'sha256', 'file']
