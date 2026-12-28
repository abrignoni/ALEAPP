"""Read tables from a SQLite database whose file has missing pages (rebuilt from a RAM page cache).

SQLite gives up on a table at its first unreadable page. This reader follows the file format
(https://www.sqlite.org/fileformat2.html) directly and skips what is missing instead:
  - pages come from the main file, overridden by the newest committed copy in the -wal file. As SQLite
    does, frames are used only while their salts equal the WAL header's and their cumulative checksum
    matches, and only up to the last valid commit frame; a frame whose bytes are missing from RAM
    makes the whole WAL unusable for the rebuilt copy: the frames before the gap can be older than the main
    file (a checkpoint may already have written later ones into it), so none is applied;
    The database size is the one the last valid commit frame records;
  - sqlite_schema (page 1) names every table and its root page;
  - each table b-tree is walked from its root: interior pages (0x05) give child page numbers,
    leaf pages (0x0D) give rows; a child that is missing or not a b-tree page is counted, not guessed;
  - records longer than the page keep their overflow chain when those pages are present.
Rows therefore carry the table and column names from the database itself.
"""
import struct

from .sqlite_carve import Blob, col_len, decode_col, varint
from .schema_match import parse_create


def _wal_sum(b, big, s0=0, s1=0):
    """SQLite's WAL checksum of b (a multiple of 8 bytes), continuing from (s0, s1)."""
    words = struct.unpack(('>' if big else '<') + '%dI' % (len(b) // 4), b)
    for i in range(0, len(words), 2):
        s0 = (s0 + words[i] + s1) & 0xFFFFFFFF
        s1 = (s1 + words[i + 1] + s0) & 0xFFFFFFFF
    return s0, s1


def wal_frames(wal, page_size, have=None):
    """[(page number, page bytes, file offset of the page, commit size)] of the valid committed frames of a WAL
    file, in order, the database size in pages after the last of them (None when no commit is valid), and
    whether a page missing from RAM cut the chain (no frames are returned then).
    have: the 4 KiB file pages that were in RAM (None: all of them)."""
    def in_ram(a, n):
        return have is None or all(i in have for i in range(a // 4096, (a + n - 1) // 4096 + 1))
    if not wal:
        return [], None, False
    if not in_ram(0, 32):
        return [], None, True
    if len(wal) < 32:
        return [], None, False
    magic, _ver, ps, _ckpt, salt1, salt2, c1, c2 = struct.unpack_from('>8I', wal, 0)
    if magic not in (0x377f0682, 0x377f0683) or ps != page_size:
        return [], None, False
    big = magic & 1
    s = _wal_sum(wal[:24], big)
    if s != (c1, c2):
        return [], None, False
    out, pending, size, o = [], [], None, 32
    while o + 24 + page_size <= len(wal):
        if not in_ram(o, 24):
            return [], None, True
        pgno, commit, fs1, fs2, f1, f2 = struct.unpack_from('>6I', wal, o)
        data = wal[o + 24:o + 24 + page_size]
        if (fs1, fs2) != (salt1, salt2) or not pgno:
            break
        if not in_ram(o, 24 + page_size):
            return [], None, True
        s = _wal_sum(data, big, *_wal_sum(wal[o:o + 8], big, *s))
        if s != (f1, f2):
            break                                        # not this WAL generation's next frame
        pending.append((pgno, data, o + 24, commit))
        if commit:                                       # a transaction ends here: its frames count
            out += pending
            pending, size = [], commit
        o += 24 + page_size
    return out, size, False


class Pages:
    """Database pages by page number. main / wal: file bytes; main_map / wal_map: {4 KiB file page index:
    dump offset} so each page (and each row) can be traced back to the dump. Holes are zero-filled."""

    def __init__(self, main, wal=None, main_map=None, wal_map=None):
        self.main_map, self.wal_map = main_map or {}, wal_map or {}
        self.page_size = 4096
        if main[:16] == b'SQLite format 3\x00':
            ps = struct.unpack_from('>H', main, 16)[0]
            self.page_size = 65536 if ps == 1 else ps
            # a power of two from 512 to 65536 (sqlite.org/fileformat2.html, page size)
            if self.page_size < 512 or self.page_size & (self.page_size - 1):
                raise ValueError('invalid SQLite page size %d' % self.page_size)
        P = self.page_size
        self.pages, self.where = {}, {}             # pgno -> bytes, pgno -> ('main'|'wal', file offset)
        for i in range(len(main) // P):
            self.pages[i + 1] = main[i * P:(i + 1) * P]
            self.where[i + 1] = ('main', i * P)
        self.from_wal = set()
        frames, self.db_size, self.wal_cut = wal_frames(wal, P, wal_map if wal_map else None)
        for pgno, data, fo, _commit in frames:
            self.pages[pgno] = data
            self.where[pgno] = ('wal', fo)
            self.from_wal.add(pgno)
        if self.db_size:                               # pages a committed transaction truncated are not kept
            for k in [k for k in self.pages if k > self.db_size]:
                del self.pages[k]
                self.where.pop(k, None)
                self.from_wal.discard(k)

    def get(self, n):
        d = self.pages.get(n)
        if d is None or len(d) < self.page_size or not any(d[:64]) or not self.resident(n):
            return None
        return d

    def overflow(self, n):
        """An overflow page: it has no header to check, and the last one of a value of zeros is all zeros. Without
        a page map a zero page cannot be told from a missing one."""
        kind, _fo = self.where.get(n, (None, None))
        d = self.pages.get(n)
        if d is not None and len(d) == self.page_size and (kind == 'wal' or self.main_map) and self.resident(n):
            return d
        return self.get(n)

    def resident(self, n):
        """True when every 4 KiB of the dump behind page n was in RAM (always True without page maps). A page
        from an applied WAL frame counts as read: wal_frames applies a frame only when its bytes match the
        frame's checksum."""
        kind, fo = self.where.get(n, (None, None))
        if kind == 'wal':
            return True
        mp = self.main_map
        if kind is None or not mp:
            return kind is not None
        return all(i in mp for i in range(fo // 4096, (fo + self.page_size - 1) // 4096 + 1))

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
        return page[p:p + total], p + total <= len(page)      # past the page's end: a damaged cell, cut short
    M = ((U - 12) * 32 // 255) - 23
    K = M + ((total - M) % (U - 4))
    local = K if K <= X else M
    data = bytearray(page[p:p + local])
    nxt = struct.unpack_from('>I', page, p + local)[0]
    seen = set()
    while len(data) < total and nxt and nxt not in seen:
        seen.add(nxt)
        ov = pages.overflow(nxt)
        if ov is None:
            return bytes(data), False
        nxt = struct.unpack_from('>I', ov, 0)[0]
        data += ov[4:4 + min(U - 4, total - len(data))]
    return bytes(data), len(data) >= total


def _record(buf, total):
    """(values, whole). whole: the sizes in the record's header add up to total, its own size. SQLite takes a record
    where they do not for a damaged one (OP_Column in vdbe.c)."""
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
    return vals, p == hl and q == total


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
        kind = page[hdr]
        try:
            cells = _cells(page, hdr)
            below = [struct.unpack_from('>I', page, c)[0] for c in [hdr + 8] + list(cells)] if kind == 0x05 else []
        except struct.error:                              # damaged: its cells do not fit in the page
            stats['pages_missing'] += 1
            continue
        stats['pages_read'] += 1
        if kind == 0x05:                                  # the right-most child is in the page header
            stack.extend(below)
            continue
        for c in cells:
            try:
                total, p = varint(page, c)
                rowid, p = varint(page, p)
                if rowid >= 1 << 63:                      # varints are unsigned; a rowid is a signed 64-bit integer
                    rowid -= 1 << 64
                buf, complete = _payload(pages, page, p, total)
                vals, whole = _record(buf, total)
                out.append((rowid, vals, complete and whole, pages.dump_offset(n, c)))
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
