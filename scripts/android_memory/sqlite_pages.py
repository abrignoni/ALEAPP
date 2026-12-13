"""Read tables from a SQLite database whose file has missing pages (rebuilt from a RAM page cache).

SQLite gives up on a table at its first unreadable page. This reader follows the file format
(https://www.sqlite.org/fileformat2.html) directly and skips what is missing instead:
  - pages come from the main file, overridden by the newest committed copy in the -wal file
    (WAL frame header: page number, commit size; frames after the last commit are ignored);
  - sqlite_schema (page 1) names every table and its root page;
  - each table b-tree is walked from its root: interior pages (0x05) give child page numbers,
    leaf pages (0x0D) give rows; a child that is missing or not a b-tree page is counted, not guessed;
  - records longer than the page keep their overflow chain when those pages are present.
Rows therefore carry the table and column names from the database itself.
"""
import struct

from .sqlite_carve import Blob, col_len, decode_col, varint
from .schema_match import parse_create


class Pages:
    """Database pages by page number. main / wal: file bytes; main_map / wal_map: {4 KiB file page index:
    dump offset} so each page (and each row) can be traced back to the dump. Holes are zero-filled."""

    def __init__(self, main, wal=None, main_map=None, wal_map=None):
        self.main_map, self.wal_map = main_map or {}, wal_map or {}
        self.page_size = 4096
        if main[:16] == b'SQLite format 3\x00':
            ps = struct.unpack_from('>H', main, 16)[0]
            self.page_size = 65536 if ps == 1 else ps
        P = self.page_size
        self.pages, self.where = {}, {}             # pgno -> bytes, pgno -> ('main'|'wal', file offset)
        for i in range(len(main) // P):
            self.pages[i + 1] = main[i * P:(i + 1) * P]
            self.where[i + 1] = ('main', i * P)
        self.from_wal = set()
        if wal and len(wal) > 32 and struct.unpack_from('>I', wal, 0)[0] in (0x377f0682, 0x377f0683)                 and struct.unpack_from('>I', wal, 8)[0] == P:
            pending, o = {}, 32
            while o + 24 + P <= len(wal):
                pgno, commit = struct.unpack_from('>II', wal, o)
                data = wal[o + 24:o + 24 + P]
                if pgno and any(data[:64]):          # a frame that is a hole in the rebuilt -wal is skipped
                    pending[pgno] = (data, o + 24)
                if commit:                            # only frames of committed transactions count
                    for k, (d, fo) in pending.items():
                        self.pages[k] = d
                        self.where[k] = ('wal', fo)
                        self.from_wal.add(k)
                    pending = {}
                o += 24 + P

    def get(self, n):
        d = self.pages.get(n)
        if d is None or len(d) < self.page_size or not any(d[:64]):
            return None
        return d

    def dump_offset(self, pgno, within):
        """Dump offset of byte `within` of page pgno, or None if that byte was a hole."""
        kind, fo = self.where.get(pgno, (None, None))
        if kind is None:
            return None
        off = fo + within
        mp = self.main_map if kind == 'main' else self.wal_map
        base = mp.get(off // 4096)
        return None if base is None else base + off % 4096


def _cells(page, hdr):
    n = struct.unpack_from('>H', page, hdr + 3)[0]
    start = hdr + (12 if page[hdr] in (0x02, 0x05) else 8)
    return [struct.unpack_from('>H', page, start + 2 * i)[0] for i in range(n)]


def _payload(pages, page, p, total):
    """Local part of a record plus its overflow chain; returns (bytes, complete)."""
    U = pages.page_size
    X = U - 35
    if total <= X:
        return page[p:p + total], True
    M = ((U - 12) * 32 // 255) - 23
    K = M + ((total - M) % (U - 4))
    local = K if K <= X else M
    data = bytearray(page[p:p + local])
    nxt = struct.unpack_from('>I', page, p + local)[0]
    seen = set()
    while len(data) < total and nxt and nxt not in seen:
        seen.add(nxt)
        ov = pages.get(nxt)
        if ov is None:
            return bytes(data), False
        nxt = struct.unpack_from('>I', ov, 0)[0]
        data += ov[4:4 + min(U - 4, total - len(data))]
    return bytes(data), len(data) >= total


def _record(buf):
    hl, p = varint(buf, 0)
    types = []
    while p < hl:
        t, p = varint(buf, p)
        types.append(t)
    vals, q = [], hl
    for t in types:
        n = col_len(t)
        raw = buf[q:q + n]
        if len(raw) < n:
            vals.append(None)                         # cut short (overflow page missing)
        elif t >= 12 and t % 2 == 0:
            vals.append(Blob(raw, True))              # reads as '<blob N bytes>'; .raw keeps the bytes
        else:
            try:
                vals.append(decode_col(t, raw))
            except ValueError:
                vals.append(raw.decode('utf-8', 'replace'))
        q += n
    return vals


def table_rows(pages, root):
    """Yield (rowid, values, complete) for a table b-tree; stats counts missing pages."""
    stats = dict(pages_read=0, pages_missing=0)
    out = []
    stack, seen = [root], set()
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        page = pages.get(n)
        hdr = 100 if n == 1 else 0
        if page is None or page[hdr] not in (0x05, 0x0D):
            stats['pages_missing'] += 1
            continue
        stats['pages_read'] += 1
        kind = page[hdr]
        cells = _cells(page, hdr)
        if kind == 0x05:
            stack.append(struct.unpack_from('>I', page, hdr + 8)[0])          # right-most child
            for c in cells:
                stack.append(struct.unpack_from('>I', page, c)[0])
            continue
        for c in cells:
            try:
                total, p = varint(page, c)
                rowid, p = varint(page, p)
                if rowid >= 1 << 63:                      # varints are unsigned; a rowid is a signed 64-bit integer
                    rowid -= 1 << 64
                buf, complete = _payload(pages, page, p, total)
                out.append((rowid, _record(buf), complete, pages.dump_offset(n, c)))
            except (IndexError, ValueError, struct.error):
                stats['bad_cells'] = stats.get('bad_cells', 0) + 1
    out.sort(key=lambda r: r[0])
    return out, stats


def schema(pages):
    """[(table, root page, [column names], sql)] from sqlite_schema; empty if page 1 is missing."""
    rows, _ = table_rows(pages, 1)
    out = []
    for _rowid, v, _ok, _off in rows:
        if len(v) >= 5 and v[0] == 'table' and isinstance(v[3], int) and isinstance(v[4], str):
            p = parse_create(v[4])
            if p:
                out.append((v[1], v[3], [c[0] for c in p[1]], [c[2] for c in p[1]], v[4]))
    return out


def read_database(main, wal=None, main_map=None, wal_map=None):
    """(tables, pages). tables: [(table, columns, alias flags, rows, stats)], rows: (rowid, values,
    complete, dump offset)."""
    pages = Pages(main, wal, main_map, wal_map)
    out = []
    for table, root, cols, alias, _sql in schema(pages):
        rows, stats = table_rows(pages, root)
        out.append((table, cols, alias, rows, stats))
    return out, pages
