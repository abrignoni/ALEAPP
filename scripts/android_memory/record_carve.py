"""Carve SQLite records by their table's own layout, wherever they lie in RAM.

The page carver needs a valid b-tree page header. Records survive without one: in pages whose
header was overwritten or zeroed, in freed pages, and in app heap buffers. Every SQLite record
starts with a header that lists one serial type per column:
    header length (varint) | serial type of column 1 | ... | serial type of column N | values ...
and the table definition (CREATE TABLE, found in RAM like any other row) says how many columns
there are, what type each is declared with and which may not be NULL. That fixes the shape of the
header closely enough to search for. Each candidate is then decoded in full and kept only if:
the header length equals the header's own size, every value fits in the bytes that follow, every
text value is valid UTF-8 without control characters, and at least a third of the columns hold a value.

Only tables with at least MIN_COLS columns are searched: with fewer, too many byte runs fit by chance.
"""
import hashlib
import re
import struct

from . import parscan
from .page_cache import file_bytes
from .schema_match import table_key
from .sqlite_carve import carve as page_carve, col_len, decode_col, parse_cell, varint

MIN_COLS = 8
GROUP = 40                        # tables per combined search pattern
MAX_COLS = 100                    # wider tables can have a header length of two bytes, not searched
_CONSTRAINT = re.compile(r'^\s*(PRIMARY\s+KEY|FOREIGN\s+KEY|UNIQUE|CHECK|CONSTRAINT)\b', re.I)
_BAD_TEXT = re.compile('[\\x00-\\x08\\x0b\\x0c\\x0e-\\x1f\\x7f\\ufffd]')


def _cls(codes):
    return b'[' + b''.join(re.escape(bytes([c])) for c in codes) + b']'


_NULL = re.escape(bytes([0]))
_VARINT2 = _cls(range(0x81, 0xc0)) + _cls(range(0, 0x80))     # 2-byte serial types (text/blob up to 8 KB)
_TEXT2 = _cls(range(0x81, 0xc0)) + _cls(range(1, 0x80, 2))     # odd value = text
_BLOB2 = _cls(range(0x81, 0xc0)) + _cls(range(0, 0x80, 2))     # even value = blob
_TEXT1 = _cls(range(13, 128, 2))
_BLOB1 = _cls(range(12, 128, 2))
_INT_CODES = [1, 2, 3, 4, 5, 6, 8, 9]
_INT = _cls(_INT_CODES)
_REAL = _cls(range(1, 10))                                     # whole REAL values are stored as integers
_ANY1 = _cls(list(range(1, 10)) + list(range(12, 128)))

NOT_NULL = {
    'integer': _INT,
    'real': _REAL,
    'text': b'(?:' + _TEXT1 + b'|' + _TEXT2 + b')',
    'blob': b'(?:' + _BLOB1 + b'|' + _BLOB2 + b')',
    'any': b'(?:' + _ANY1 + b'|' + _VARINT2 + b')',
}
SERIAL = {k: b'(?:' + _NULL + b'|' + v + b')' for k, v in NOT_NULL.items()}


def _split_cols(body):
    parts, depth, cur = [], 0, ''
    for ch in body:
        if ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        if ch == ',' and depth == 0:
            parts.append(cur)
            cur = ''
        else:
            cur += ch
    parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


def columns(sql):
    """[(name, affinity, is_rowid_alias, not_null)] from a CREATE TABLE statement, or None."""
    s = sql.find('(')
    if s < 0 or not sql.rstrip().endswith(')') or re.search(r'\)\s*WITHOUT\s+ROWID\s*$', sql, re.I):
        return None
    parts = _split_cols(sql[s + 1:sql.rstrip().rfind(')')])
    out, key = [], next(filter(None, (table_key(c.strip()) for c in parts if _CONSTRAINT.match(c))), None)
    for c in parts:
        if _CONSTRAINT.match(c):
            continue
        x = re.match(r'\s*(`[^`]+`|"[^"]+"|\[[^\]]+\]|\S+)\s*(.*)', c, re.S)
        if not x:
            return None
        name, rest = x.group(1).strip('`"[]'), x.group(2).upper()
        t = re.split(r'PRIMARY|NOT|DEFAULT|REFERENCES|NULL|COLLATE|UNIQUE|CHECK', rest)[0]
        if 'INT' in t:
            aff = 'integer'
        elif any(k in t for k in ('CHAR', 'CLOB', 'TEXT')):
            aff = 'text'
        elif 'BLOB' in t:
            aff = 'blob'
        elif any(k in t for k in ('REAL', 'FLOA', 'DOUB')):
            aff = 'real'
        else:
            aff = 'any'
        rowid = bool(re.match(r'\s*INTEGER\s+PRIMARY\s+KEY', rest)) or t.strip() == 'INTEGER' and name.lower() == key
        out.append((name, aff, rowid, 'NOT NULL' in rest and not rowid))
    return out


def pattern(cols):
    """Regex (lookahead) for the record header of a table with these columns."""
    parts = []
    for _n, aff, rowid, notnull in cols:
        parts.append(_NULL if rowid else NOT_NULL[aff] if notnull else SERIAL[aff])
    # the header length is N + 1 when every serial type takes one byte; each text, blob or untyped
    # column may add one byte (a 2-byte serial type for values over 57 bytes)
    n = len(cols) + 1
    wide = sum(1 for _n, aff, rowid, _nn in cols if not rowid and aff in ('text', 'blob', 'any'))
    return _cls(range(n, min(128, n + wide + 1))) + b''.join(parts)


def decode(m, hdr_at, ncols, end):
    """Values of the record whose header starts at hdr_at, or None if it does not decode cleanly."""
    try:
        hlen, p = varint(m, hdr_at)
        if not 2 <= hlen <= 600:
            return None
        types = []
        while p < hdr_at + hlen and len(types) <= ncols:
            t, p = varint(m, p)
            if t in (10, 11):
                return None
            types.append(t)
        if p != hdr_at + hlen or len(types) != ncols:
            return None
        vals, q = [], p
        for t in types:
            n = col_len(t)
            if q + n > end:
                return None
            vals.append(decode_col(t, bytes(m[q:q + n]), keep_blob=True))
            q += n
        return vals, q, types
    except (ValueError, IndexError):
        return None


_ZERO = bytes(4096)


def _runs(m, a, b, skip):
    """Byte ranges in [a, b) to search: pages not marked in skip and not all zero, joined into runs."""
    runs, start = [], None
    for o in range(a & ~4095, min(b, len(m)), 4096):
        pg = o >> 12
        bad = (pg < len(skip) and skip[pg]) or m[o:o + 4096] == _ZERO
        if bad:
            if start is not None:
                runs.append((start, o))
                start = None
        elif start is None:
            start = o
    if start is not None:
        runs.append((start, min(b, len(m))))
    return runs


def _reach(m, rb, b, skip):
    """Where a header starting before rb may end: a run that stops only because its slice does goes on in the next
    slice, so the end of a header (its length is one byte, so 127 at most) is looked for there."""
    return min(rb + 127, len(m)) if rb == b < len(m) and _runs(m, b, b + 1, skip) else rb


# Tables that store text as BLOBs: Samsung Notes keeps a note's text that way
TEXT_BLOB_TABLES = {'sdoc'}
_PRINTABLE = bytes([9, 10, 13] + list(range(32, 127)))
_WORD = re.compile(r'[^\W_]{3}')


def _plausible(vals, types, ncols):
    """A chance fit of bytes to a header is ruled out by its values: text must be text (no control
    characters) and at least one text value must hold a word of three letters or digits; and at least
    a third of the columns must hold a value that is not a blob."""
    texts = [v for v, t in zip(vals, types) if t >= 13 and t % 2 and v]
    if not texts or any(_BAD_TEXT.search(v) for v in texts) or not any(_WORD.search(v) for v in texts):
        return False
    filled = sum(1 for t in types if t != 0 and not (t >= 12 and t % 2 == 0))
    return filled >= max(3, ncols // 3)


def _scan(m, a, b, tables, skip=b''):
    """Worker: (table key, offset, values) for record headers starting in [a, b).
    All tables are searched in one pass: one alternation, one group per table."""
    out = []
    end = len(m)
    runs = _runs(m, a, b, skip)
    for i in range(0, len(tables), GROUP):
        part = tables[i:i + GROUP]
        rx = re.compile(b'|'.join(b'(' + pat + b')' for _k, _n, pat in part), re.S)
        single = [re.compile(pat, re.S) for _k, _n, pat in part]
        for ra, rb in runs:
            pos = ra
            while True:
                x = rx.search(m, pos, _reach(m, rb, b, skip))
                if x is None or x.start() >= rb:
                    break
                o = x.start()
                pos = o + 1                       # a header that does not decode must not hide one inside it
                # the alternation reports the first table whose header shape fits; later ones may fit too
                for j in range(x.lastindex - 1, len(part)):
                    key, ncols, _p = part[j]
                    if j >= x.lastindex and not single[j].match(m, o):
                        continue
                    r = decode(m, o, ncols, min(end, o + 65536))
                    if r is None:
                        continue
                    vals, types = r[0], r[2]
                    if not _plausible(vals, types, ncols):
                        continue
                    out.append((key, o, vals))
                    break
    return out


def carve(m, schemas, path=None, log=print, skip=b''):
    """schemas: {key: CREATE TABLE sql}. skip: one byte per 4 KiB page of the dump, non-zero for pages
    not to search (pages of files already read some other way). Returns {key: [[offset, values, copies]]},
    duplicates collapsed (the earliest offset kept)."""
    tables = []
    for key, sql in schemas.items():
        cols = columns(sql)
        if cols and MIN_COLS <= len(cols) <= MAX_COLS:
            tables.append((key, len(cols), pattern(cols)))
    if not tables:
        return {}
    hits = parscan.scan(path, m, _scan, args=(tables, bytes(skip)))
    found, seen = {}, {}
    for key, o, vals in sorted(hits, key=lambda h: h[1]):
        sig = (key, tuple(str(v) for v in vals))
        if sig in seen:
            seen[sig][2] += 1
            continue
        rec = [o, vals, 1]
        seen[sig] = rec
        found.setdefault(key, []).append(rec)
    log('    record carving: %d tables searched, %d distinct records in %d tables'
        % (len(tables), sum(len(v) for v in found.values()), len(found)))
    return found


# ---------------------------------------------------------------- use on a dump's rebuilt databases
LIBRARY_DB = re.compile(r'(google_app_measurement|datatransport|androidx\.work\.workdb|/app_webview/|/app_chrome/|'
                        r'mixpanel|appcenter|leanplum|crashlytics|__hs_|_jobqueue|phenotype|exported-configuration)', re.I)
USER_WORDS = re.compile(r'(messag|chat|conversation|thread|contact|call|sms|mms|mail|participant|attach|media|file|'
                        r'photo|image|video|album|note|event|calendar|history|location|place|account|user|'
                        r'download|upload|comment|post|story|search|bookmark|reminder|task|log|record)', re.I)


def schema_rows(b):
    """Values of the sqlite_master rows of a database file image (pages missing from RAM are zeros).
    Page 1 is read directly: its b-tree header follows the 100-byte file header while its cell pointers
    count from the start of the page, which the page carver (header at the page start) does not handle.
    Schema rows on other pages (a schema larger than one page) come from the page carver."""
    out = []
    if len(b) >= 112 and b[100] == 0x0d:
        n = struct.unpack_from('>H', b, 103)[0]
        ps = struct.unpack_from('>H', b, 16)[0]
        ps = 65536 if ps == 1 else ps
        for i in range(min(n, (ps - 108) // 2)):
            c = struct.unpack_from('>H', b, 108 + 2 * i)[0]
            if not 108 <= c < ps:
                continue
            try:
                _rowid, _types, vals = parse_cell(b, c, ps)
            except (ValueError, IndexError, struct.error):
                continue
            if vals is not None:                         # None: the record goes on in another page
                out.append(vals)
    for r in page_carve(b):
        v = r.get('values') or []
        if v not in out:
            out.append(v)
    return out


def tables_from_cache(m, cache):
    """(by_sql {CREATE TABLE sql: [(database path, table)]}, info {sql: columns}, skip bytearray) for the
    tables of databases only partly in RAM; skip marks pages that cannot hold their records: pages of
    complete named files (read in full elsewhere) and of named files that are not databases."""
    skip = bytearray(len(m) >> 12)
    by_sql, info, whole = {}, {}, []
    for p, (size, pages) in cache.items():
        n = (size + 4095) // 4096
        is_db = 0 in pages and m[pages[0]:pages[0] + 15] == b'SQLite format 3'
        if '<inode' not in p and not p.endswith(('-journal', '-wal')) and (
                len(pages) == n                       # complete named file: read in full elsewhere
                or (0 in pages and not is_db)         # named file that is not a database: no records in it
                or (0 not in pages and NOT_DB.search(p) and not DB_NAME.search(p))):
            for fo in pages.values():
                skip[fo >> 12] = 1
        if not is_db or LIBRARY_DB.search(p):
            continue
        if len(pages) == n:
            whole.append((p, size, pages))
            continue
        for v in schema_rows(file_bytes(m, size, pages)):
            if len(v) > 4 and v[0] == 'table' and isinstance(v[4], str) and v[4].upper().startswith('CREATE TABLE'):
                cols = columns(v[4])
                # a column with no usable declared type (NUMERIC, STRING, BOOLEAN...) may hold anything, so its
                # layout does not constrain a search: tables made mostly of such columns match text by chance
                if cols and MIN_COLS <= len(cols) <= MAX_COLS and sum(c[1] == 'any' for c in cols) * 2 <= len(cols):
                    by_sql.setdefault(v[4], []).append((p, v[1]))
                    info[v[4]] = cols
    # a database that is whole in RAM is not searched for, but a loose record can still be an older copy of
    # one of its rows: name it among the databases the record may belong to
    for p, size, pages in whole if by_sql else ():
        for v in schema_rows(file_bytes(m, size, pages)):
            if len(v) > 4 and v[0] == 'table' and v[4] in by_sql:
                by_sql[v[4]].append((p, v[1]))
    return by_sql, info, skip


DB_NAME = re.compile(r'(\.db|\.sqlite3?|/databases/[^/]+)$', re.I)
NOT_DB = re.compile(r'^/(system|vendor|product|odm|apex|system_ext)/|\.(apk|so|odex|vdex|oat|art|dex|jar|ttf|otf|'
                    r'png|jpe?g|webp|gif|mp4|xml|json|ldb|pb|proto|shm)$', re.I)
_ONE = {'integer': set(_INT_CODES), 'real': set(range(1, 10)), 'text': set(range(13, 128, 2)),
        'blob': set(range(12, 128, 2)), 'any': set(range(1, 10)) | set(range(12, 128))}
_ALLOW = {'integer': 'i', 'real': 'if', 'text': 't', 'blob': 'b', 'any': 'iftb'}


def _sigclass(t):
    return '0' if t == 0 else 'f' if t == 7 else 'i' if t < 12 else 't' if t % 2 else 'b'


def signature(cols):
    """Regex over a record's type signature (one letter per column: 0 null, i integer, f float, t text,
    b blob) that the table's columns allow."""
    return ''.join('0' if rowid else '[%s%s]' % (_ALLOW[aff], '' if nn else '0') for _n, aff, rowid, nn in cols)


def union_pattern(colsets):
    """One header pattern for tables with the same number of columns: per column, every serial type any
    of them allows. Candidates are then decoded and matched to a table by type signature."""
    n = len(colsets[0])
    hi = max(n + 1 + sum(1 for _n, aff, rowid, _nn in c if not rowid and aff in ('text', 'blob', 'any'))
             for c in colsets)
    parts = []
    for i in range(n):
        codes, two = set(), False
        for c in colsets:
            _n, aff, rowid, nn = c[i]
            if rowid:
                codes.add(0)
                continue
            if not nn:
                codes.add(0)
            codes |= _ONE[aff]
            two = two or aff in ('text', 'blob', 'any')
        cls = _cls(sorted(codes))
        parts.append(b'(?:' + _VARINT2 + b'|' + cls + b')' if two else cls)
    # a real header holds at least one serial type of 9 or less (NULL, an integer or the constants 0 and 1):
    # runs of plain text, which fit wide text-only layouts by chance, have none and are dropped here
    small = b'(?=' + _cls(range(10, 256)) + b'{0,%d}' % hi + _cls(range(0, 10)) + b')'
    return _cls(range(n + 1, min(128, hi + 1))) + small + b''.join(parts)


def _texty_blobs(m, p, types):
    """True if a blob value of 8 bytes or more is plain printable text: the record is then a run of
    text cut into fields by chance (most real blobs are binary), unless its page or its table says otherwise."""
    for t in types:
        n = col_len(t)
        if t >= 12 and t % 2 == 0 and n >= 8 and not bytes(m[p:p + n]).translate(None, _PRINTABLE):
            return True
        p += n
    return False


def _group_scan(m, a, b, groups, skip=b''):
    """Worker: (keys of the tables it fits, offset, end, values, digest of its bytes, _texty_blobs) for record headers
    starting in [a, b). The caller picks the table: it knows which file the page belongs to.
    groups: [(column count, union pattern, [(table key, signature regex)] in order of preference)]."""
    out = []
    end = len(m)
    runs = _runs(m, a, b, skip)
    for ncols, upat, tabs in groups:
        rx = re.compile(upat, re.S)
        sx = [(k, re.compile(sig)) for k, sig in tabs]
        memo = {}
        for ra, rb in runs:
            pos = ra
            while True:
                x = rx.search(m, pos, _reach(m, rb, b, skip))
                if x is None or x.start() >= rb:
                    break
                o = x.start()
                pos = o + 1                       # a header that does not decode must not hide one inside it
                r = decode(m, o, ncols, min(end, o + 65536))
                if r is None:
                    continue
                vals, q, types = r
                if not any(t <= 9 for t in types):
                    continue
                sig = ''.join(map(_sigclass, types))
                hit = memo.get(sig)
                if hit is None:
                    hit = memo[sig] = [k for k, rxs in sx if rxs.fullmatch(sig)]
                if hit and _plausible(vals, types, ncols):
                    out.append((tuple(hit), o, q, vals, hashlib.sha256(m[o:q]).digest(),
                                _texty_blobs(m, varint(m, o)[0] + o, types)))
    return out


def _db_layout(m, path, pages):
    """Where the database pages lie in a file whose 4 KB pages can cut one: (first, step, size) for a write-ahead log
    or a database with pages over 4 KB, read from the file's own header. A record never crosses a database page
    (a longer one goes on in overflow pages), so in a database of 4 KB pages, or when the header is not in RAM,
    None: nothing is joined across its edges."""
    if 0 not in pages:
        return None
    head = bytes(m[pages[0]:pages[0] + 100])
    if path.endswith('-wal'):
        if head[:4] not in (b'\x37\x7f\x06\x82', b'\x37\x7f\x06\x83'):
            return None
        ps = struct.unpack('>I', head[8:12])[0]
        return (32 + 24, ps + 24, ps) if ps >= 512 and ps & (ps - 1) == 0 and ps <= 65536 else None
    if path.endswith('-journal') or head[:16] != b'SQLite format 3\0':
        return None
    ps = struct.unpack('>H', head[16:18])[0]
    ps = 65536 if ps == 1 else ps
    return (0, ps, ps) if ps > 4096 and ps & (ps - 1) == 0 else None


def _inside_one(layout, start, end):
    """True when file bytes start..end lie in one database page of that layout."""
    first, step, size = layout
    if start < first:
        return False
    page = first + (start - first) // step * step
    return end <= page + size


def _in_file_order(m, cache, place, o, ncols, layout):
    """The record at o read from its file's own pages in file order, not from the pages beside it in the dump:
    (values, length, types, digest), or None when it does not decode or a page it needs is not in RAM."""
    p, i = place[o >> 12]
    pages = cache[p][1]
    buf = bytes(m[o:(o | 4095) + 1])
    for j in range(i + 1, i + 17):                  # a record is read within 64 KB, as in the dump
        r = decode(buf, 0, ncols, len(buf))
        if r is not None:
            at = i * 4096 + (o & 4095)                 # where the record starts in its file
            if not _inside_one(layout, at, at + r[1]):
                return None
            return r[0], r[1], r[2], hashlib.sha256(buf[:r[1]]).digest()
        if j not in pages:
            return None
        buf += bytes(m[pages[j]:pages[j] + 4096])
    return None


def _join_loose_copies(found):
    """found: {(table, record digest, owning file or None): [offset, values, copy offsets, owning file, other fitting tables]}. The same
    record in two databases stays two records. A copy in memory that belongs to no known file is counted with the
    one database that holds the record, whose own offset is kept, and stays apart when several do."""
    owners = {}
    for key, sig, home in found:
        if home is not None:
            owners.setdefault((key, sig), []).append(home)
    for key, sig, home in list(found):
        if home is None and len(owners.get((key, sig), ())) == 1:
            loose, rec = found.pop((key, sig, None)), found[(key, sig, owners[(key, sig)][0])]
            rec[2] |= loose[2]


def from_cache(m, cache, order, path=None, log=print, per_call=6, only=None):
    """Carve records of every table whose database was only partly in RAM.

    cache: {path: (size, {page index: dump offset})} from the page cache. Tables are taken from each
    incomplete database's own sqlite_master (in RAM); library tables shared by many apps are left out.
    Every table is searched, in one pass per column count, so the result does not depend on machine speed.
    A record that fits more than one table is given to the first in a fixed order (likely user content
    first: table name, then number of text columns). Pages that cannot hold these records are not searched.
    order: page_order.PageOrder; a record that crosses an unproven page edge goes to its joins.
    only: a set of table names to limit the search to (None: every table).
    Returns (labelled rows in the form page_cache.read_databases gives, rows for the carved_records table)."""
    import collections
    import json
    import time
    by_sql, info, skip = tables_from_cache(m, cache)
    if only is not None:                                # targeted: only tables some artifact reads
        by_sql = {q: v for q, v in by_sql.items() if any(t in only for _p, t in v)}
    if not by_sql:
        return [], []

    def score(sql):
        names = ' '.join(t for _p, t in by_sql[sql])
        texts = sum(1 for c in info[sql] if c[1] == 'text')
        return (not USER_WORDS.search(names), -texts, -len(info[sql]), sql)
    ranked = sorted(by_sql, key=score)
    byn = collections.defaultdict(list)
    for sql in ranked:
        byn[len(info[sql])].append(sql)
    groups = [(n, union_pattern([info[q] for q in byn[n]]), [(q, signature(info[q])) for q in byn[n]])
              for n in sorted(byn)]
    ndb = len({p for v in by_sql.values() for p, _t in v})
    log('    record carving%s: %d tables of %d incomplete databases, %d column counts; %.0f%% of memory to search'
        % (' (tables read by artifacts)' if only is not None else '', len(ranked), ndb, len(groups), 100.0 * (len(skip) - sum(1 for x in skip if x)) / max(1, len(skip))))
    t0, found, elsewhere, split = time.time(), {}, 0, []
    owner_file = {fo >> 12: p for p, (_size, pages) in cache.items() if '<inode' not in p for fo in pages.values()}
    owner = {k: re.sub(r'-(wal|journal)$', '', p) for k, p in owner_file.items()}
    place = {fo >> 12: (p, i) for p, (_size, pages) in cache.items() if '<inode' not in p for i, fo in pages.items()}
    in_order = {}                                    # record: the places it was read across a page edge, from its file's next page
    layouts = {p: _db_layout(m, p, pages) for p, (_size, pages) in cache.items() if '<inode' not in p}
    for i in range(0, len(groups), per_call):
        part = groups[i:i + per_call]
        for keys, o, q, vals, digest, texty in parscan.scan(path, m, _group_scan, args=(part, bytes(skip))):
            home = owner.get(o >> 12)            # the file this page of memory belongs to, when known
            if texty and home is None:           # only a table known to hold such values can claim it
                keys = [k for k in keys if any(t in TEXT_BLOB_TABLES for _p, t in by_sql[k])]
                if not keys:
                    continue
            key = keys[0] if home is None else next((k for k in keys if any(p == home for p, _t in by_sql[k])), None)
            if key is None:
                elsewhere += 1                   # a record of another file that happens to fit this layout
                continue
            if order.gaps(o, q):
                split.append((key, digest, home, o, q))     # pages side by side in RAM: not shown to be one record
                continue
            rec = found.setdefault((key, digest, home), [o, vals, set(), home, set()])
            if home is None:                     # the other tables whose layout it fits equally well
                rec[4].update(k for k in keys if k != key)
            rec[0] = min(rec[0], o)
            rec[2].add(o)                        # copies = distinct places in the dump
        log('    record carving: tables of %d to %d columns done (%d of %d column counts), %d records, %.0f s'
            % (part[0][0], part[-1][0], min(i + per_call, len(groups)), len(groups), len(found), time.time() - t0))
    # A record that runs over the end of a page of its file goes on in the file's next pages, which are elsewhere in
    # the dump unless they happen to lie side by side. Each such page of a searched file is searched again joined to
    # as many of its file's next pages as one database page can reach, in batches of a bounded size.
    searched = {p for v in by_sql.values() for p, _t in v}
    windows = collections.defaultdict(list)          # pages per window: [dump offsets of the file's pages in order]
    for p, (_size, pages) in cache.items():
        lay = layouts.get(p)
        if not lay or re.sub(r'-(wal|journal)$', '', p) not in searched:
            continue
        n = max(2, min(17, lay[2] // 4096 + 1))      # a frame of a small page can still cross a 4 KB edge
        for i, fo in pages.items():
            if i + 1 not in pages or pages[i + 1] == fo + 4096 or (fo >> 12 < len(skip) and skip[fo >> 12]):
                continue
            w = [fo]
            while len(w) < n and i + len(w) in pages:
                w.append(pages[i + len(w)])
            windows[n].append(w)
    if windows:
        t1, before = time.time(), len(in_order)
        for n, ws in sorted(windows.items()):
            size = n * 4096
            per = max(1, (32 << 20) // size)
            for b0 in range(0, len(ws), per):
                batch = ws[b0:b0 + per]
                buf = b''.join(b''.join(bytes(m[x:x + 4096]) for x in w).ljust(size, b'\0') for w in batch)
                for i in range(0, len(groups), per_call):
                    for keys, o, q, vals, digest, _texty in _group_scan(buf, 0, len(buf), groups[i:i + per_call]):
                        start = o - o % size
                        w = batch[start // size]
                        if o - start >= 4096 or q - start <= 4096 or q - start > len(w) * 4096:
                            continue             # not one that starts in the page and ends in its file's next pages
                        o, end = w[0] + o - start, q - o
                        fp, fi = place[o >> 12]
                        if not _inside_one(layouts[fp], fi * 4096 + (o & 4095), fi * 4096 + (o & 4095) + end):
                            continue             # it would cross a database page: an overflow record or a chance fit
                        home = owner.get(o >> 12)
                        key = next((k for k in keys if any(x == home for x, _t in by_sql[k])), None)
                        if key is None:
                            continue
                        got = found.setdefault((key, digest, home), [o, vals, set(), home, set()])
                        got[0] = min(got[0], o)
                        got[2].add(o)
                        in_order.setdefault((key, digest, home), set()).add(o)
        log('    record carving: %d page ends of files searched again with the next pages of the same file, %d records, '
            '%.0f s' % (sum(map(len, windows.values())), len(in_order) - before, time.time() - t1))
    _join_loose_copies(found)
    whole = {}
    for (key, digest, home), rec in found.items():
        whole.setdefault((key, digest), {})[home] = rec
    apart = joined = 0
    unproven = {}                                    # (table, digest): places it was found across an unproven edge
    for key, digest, home, o, q in split:
        recs = whole.get((key, digest), {})          # the same bytes found whole, by the file that holds them
        rec = recs.get(home) or recs.get(None)
        if rec is None and home is None and len(recs) == 1:
            rec = next(iter(recs.values()))
        if rec is not None:                          # one more copy of that record, never of another file's
            rec[2].add(o)
            unproven.setdefault((key, digest), set()).add(o)
            continue
        lay = layouts.get(place[o >> 12][0]) if o >> 12 in place else None
        r = _in_file_order(m, cache, place, o, len(info[key]), lay) if home is not None and lay else None
        if r is not None and _plausible(r[0], r[2], len(info[key])) and \
                re.fullmatch(signature(info[key]), ''.join(map(_sigclass, r[2]))):
            joined += 1
            got = found.setdefault((key, r[3], home), [o, r[0], set(), home, set()])
            got[0] = min(got[0], o)
            got[2].add(o)
            in_order.setdefault((key, r[3], home), set()).add(o)
            continue
        apart += 1
        dbp, table = next((x for x in by_sql[key] if x[0] == home), by_sql[key][0])
        order.add((o, q), 'app record', 'Carved App Records', 'fits table %s of %s' % (table, dbp), home=home)
    if elsewhere:
        log('    record carving: %d matches left out, found in a file that does not have the table' % elsewhere)
    _join_loose_copies(found)                        # again: a record read across an edge here may have loose copies
    if joined:
        log('    record carving: %d matches read across a page edge from the next page of their own file' % joined)
    if apart:
        log('    record carving: %d matches kept apart, they cross an unproven page edge' % apart)
    labelled, rows = [], []
    for (sql, _sig, _home), (o, vals, copies, home, fits) in sorted(found.items(), key=lambda kv: kv[1][0]):
        crossed = in_order.get((sql, _sig, _home), set())
        proven = copies - crossed - unproven.get((sql, _sig), set())     # found whole, in one piece in the dump
        across = bool(crossed) and not proven        # read across an edge and not also found whole
        if o not in proven:                          # Offset is a whole copy when there is one
            o = min(proven) if proven else min(crossed or copies)
        cols = info[sql]
        names = [c[0] for c in cols]
        flags = [c[2] for c in cols]
        places = [x for x in by_sql[sql] if x[0] == home] or by_sql[sql]
        dbp, table = places[0]
        others = sorted({'%s (%s)' % (t, p) for p, t in places[1:]} | {'%s (%s)' % (t, p) for k in fits for p, t in by_sql[k]})
        paths = list(dict.fromkeys(p for p, _t in places))
        # a record in the database's log only: an older, uncommitted or replaced version as likely as the current one
        owned = [owner_file[x >> 12] for x in copies if owner_file.get(x >> 12)]    # loose copies say nothing here
        logs = {re.search(r'-(wal|journal)$', f) for f in owned}
        where = 'in a page of its file'
        if home is not None and owned and None not in logs:
            kinds = {x.group(1) for x in logs}
            where = 'in a page of its %s, not shown to be the current version' % (
                'write-ahead log' if kinds == {'wal'} else 'rollback journal' if kinds == {'journal'} else 'logs')
        if across:
            where += ', read on into the next page of that file'
        if len(paths) == 1:
            src = 'record carved from RAM (%s, table layout of %s)' % ('its file is not known' if home is None else where, dbp)
        else:                                    # which of these databases the record came from is not known
            src = 'record carved from RAM (table layout of %d databases: %s%s)' % (
                len(paths), '; '.join(paths[:3]), '; and %d more' % (len(paths) - 3) if len(paths) > 3 else '')
        r = dict(offset=o, rowid=None, ncols=len(vals), values=vals, source=src,
                 also_at=sorted(x for x in copies if x != o))   # the other places this record was found
        alts = [(by_sql[k][0][1], [c[0] for c in info[k]], [c[2] for c in info[k]]) for k in sorted(fits)]
        labelled.append((r, table, names, [], flags, [(table, names, flags)] + alts))
        rows.append(dict(offset=o, database=dbp, table=table, also_in=', '.join(others), copies=len(copies),
                         found_in=('a page of this database' + where[len('in a page of its file'):] if where.startswith('in a page of its file')
                                   else where[3:]) if home is not None
                         else 'memory whose file is not known',
                         columns=json.dumps({c: v for c, v in zip(names, vals) if v not in (None, '')},
                                            ensure_ascii=False, default=str)[:4000]))
    return labelled, rows


CARVED_COLUMNS = ['database', 'table', 'found_in', 'columns', 'copies', 'also_in']
