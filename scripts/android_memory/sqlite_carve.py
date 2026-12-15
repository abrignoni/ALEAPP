"""Generic SQLite table-leaf page carver for memory dumps.

Finds b-tree table leaf pages (flag 0x0D) anywhere in the dump, whether they sit in the
kernel page cache (4 KiB aligned) or in an app's SQLite page cache (any alignment), and
decodes every cell that fits inside the page. Overflowing records are marked, not guessed.
"""
import re, struct

FILE_MAGIC = b'SQLite format 3\x00'
PAGE_SIZES = (4096, 1024, 2048, 8192, 16384, 32768, 65536)
# flag 0D | freeblock u16 | ncells u16 (1..511) | content start u16 | frag u8 (<64)
LEAF_HDR = re.compile(rb'\x0d[\x00-\xff][\x00-\xff](?:\x00[\x01-\xff]|\x01[\x00-\xff])[\x00-\xff][\x00-\xff][\x00-\x3f]',
                      re.S)


def varint(b, p):
    v = 0
    for i in range(8):
        c = b[p + i]
        v = (v << 7) | (c & 0x7f)
        if c < 0x80:
            return v, p + i + 1
    return (v << 8) | b[p + 8], p + 9


def col_len(t):
    if t in (0, 8, 9, 12, 13): return 0
    if 1 <= t <= 4: return t
    if t == 5: return 6
    if t in (6, 7): return 8
    if t >= 12: return (t - 12) // 2 if t % 2 == 0 else (t - 13) // 2
    raise ValueError


KEEP_BLOB = 65536                                               # largest BLOB kept with its bytes


class Blob(str):
    """A BLOB value: reads as '<blob N bytes>' everywhere; .raw holds the bytes when they were kept."""
    __slots__ = ('raw',)

    def __new__(cls, raw, keep=False):
        s = str.__new__(cls, '<blob %d bytes>' % len(raw))
        s.raw = bytes(raw) if keep and len(raw) <= KEEP_BLOB else None  # pylint: disable=attribute-defined-outside-init
        return s

    def __reduce__(self):
        return (_blob, (self.raw, str(self)))


def _blob(raw, text):
    b = str.__new__(Blob, text)
    b.raw = raw  # pylint: disable=attribute-defined-outside-init
    return b


def decode_col(t, raw, keep_blob=False):
    if len(raw) < col_len(t):                                   # cut short, as by the end of the dump
        raise ValueError('value cut short')
    if t == 0: return None
    if t == 8: return 0
    if t == 9: return 1
    if 1 <= t <= 6: return int.from_bytes(raw, 'big', signed=True)
    if t == 7: return struct.unpack('>d', raw)[0]
    if t >= 13 and t % 2:                                       # text
        try:
            return raw.decode('utf-8')
        except UnicodeDecodeError as exc:
            raise ValueError from exc
    return Blob(raw, keep_blob) if keep_blob else '<blob %d bytes>' % len(raw)


def parse_cell(m, cell, page_end):
    plen, p = varint(m, cell)
    rowid, p = varint(m, p)
    if rowid >= 1 << 63:                                        # rowid is a signed 64-bit integer
        rowid -= 1 << 64
    if plen == 0 or plen > 1 << 20:
        raise ValueError
    hstart = p
    hlen, p = varint(m, p)
    if hlen < 2 or hlen > 300 or hlen > plen:
        raise ValueError
    types = []
    while p < hstart + hlen:
        t, p = varint(m, p)
        if t in (10, 11) or t > 1 << 20:
            raise ValueError
        types.append(t)
    if p != hstart + hlen or not types:
        raise ValueError
    body = sum(col_len(t) for t in types)
    if hlen + body != plen:
        raise ValueError
    if hstart + plen > page_end:                                # overflow record: payload continues elsewhere
        return rowid, types, None
    vals, q = [], hstart + hlen
    for t in types:
        n = col_len(t)
        vals.append(decode_col(t, m[q:q + n], keep_blob=True))
        q += n
    return rowid, types, vals


def cell_lead(m, cell):
    """Bytes of the cell before its record's header: the record's length and the rowid."""
    return varint(m, varint(m, cell)[1])[1] - cell


def cell_end(m, cell):
    """Offset just past the cell at cell, when its record is stored whole in the page."""
    plen, p = varint(m, cell)
    return varint(m, p)[1] + plen


def carve(m, start=0, end=None, min_cells=1, page_size=None):
    """Yield dict rows: page_offset, cell_offset, rowid, ncols, values (list) or overflow flag.
    page_size: the pages' size when it is known (a write-ahead log's frames)."""
    end = len(m) if end is None else end
    last_page = -1
    for x in LEAF_HDR.finditer(m, start, end):
        o = x.start()
        if o < last_page:
            continue
        fb, n, cs, _frag = struct.unpack_from('>HHHB', m, o + 1)
        if n < min_cells:
            continue
        cs = cs or 65536
        # page 1 of a database: the b-tree header follows the 100-byte file header, and cell offsets
        # count from the start of the page (the file header), whose page size field is authoritative
        base, hdr = o, 0
        if o >= 100 and m[o - 100:o - 84] == FILE_MAGIC:
            base, hdr = o - 100, 100
        best = None
        if hdr:
            ps = struct.unpack_from('>H', m, base + 16)[0]
            ps = 65536 if ps == 1 else ps
            if ps in PAGE_SIZES and cs <= ps and hdr + 8 + 2 * n <= cs:
                best = ps
        else:
            fits = [ps for ps in ((page_size,) if page_size else PAGE_SIZES)
                    if cs <= ps and 8 + 2 * n <= cs and (fb == 0 or 8 + 2 * n <= fb < ps) and base + ps <= end]
            if len(fits) > 1 and o + 8 + 2 * n <= end:
                # cells fill a page from its end, so the size at which the last one ends is the page's;
                # when no size does (its record continues on another page), 4096 is tried first
                try:
                    last = cell_end(m, o + max(struct.unpack_from('>%dH' % n, m, o + 8))) - base
                except (IndexError, struct.error):
                    continue
                fits = [ps for ps in fits if ps == last] or fits
            best = fits[0] if fits else None
        if not best or base + best > end:
            continue
        ptrs = struct.unpack_from('>%dH' % n, m, o + 8)
        if any(not (cs <= c < best) for c in ptrs) or len(set(ptrs)) != n:
            continue
        rows = []
        try:
            for c in ptrs:
                rowid, types, vals = parse_cell(m, base + c, base + best)
                rows.append((base + c, rowid, types, vals))
        except (ValueError, IndexError, struct.error):
            continue
        last_page = base + best
        for cell, rowid, types, vals in rows:
            yield dict(offset=cell, lead=cell_lead(m, cell), page_offset=base, page_size=best, rowid=rowid, ncols=len(types),
                       overflow=vals is None, values=vals)
