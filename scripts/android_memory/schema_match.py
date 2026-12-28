"""Schema-aware labelling of carved SQLite rows.

1. Table definitions are recovered from carved `sqlite_master` rows (type, name, tbl_name, rootpage, sql).
2. Each definition is parsed into ordered (column, declared type) pairs.
3. Every carved row is matched to the definitions with the same column count whose declared
   types accept every value (SQLite affinity rules, NULL always allowed, INTEGER PRIMARY KEY
   stored as NULL). The best-fitting table names the row's columns.

Generic: works for any app's database; no table names are hard-coded here.
"""
import collections, re

CONSTRAINT_START = re.compile(r'^(?:CONSTRAINT|PRIMARY\s+KEY|UNIQUE|CHECK|FOREIGN\s+KEY)\b', re.I)


def split_top(s):
    out, depth, cur, q = [], 0, [], None
    for ch in s:
        if q:
            cur.append(ch)
            if ch == q:
                q = None
            continue
        if ch in '\'"`[':
            q = ']' if ch == '[' else ch
        elif ch == '(':
            depth += 1
        elif ch == ')':
            depth -= 1
        elif ch == ',' and depth == 0:
            out.append(''.join(cur).strip())
            cur = []
            continue
        cur.append(ch)
    if cur:
        out.append(''.join(cur).strip())
    return out


def table_key(part):
    """The column of a one-column PRIMARY KEY(...) written apart from the columns, as Room does, in lower case. Such a
    key on a column declared INTEGER is the rowid, stored outside the record (sqlite.org/lang_createtable.html)."""
    x = re.match(r'(?:CONSTRAINT\s+\S+\s+)?PRIMARY\s+KEY\s*\(\s*[`"\[]?([^`"\]\s,)]+)[`"\]]?(?:\s+(?:ASC|DESC))?\s*\)', part, re.I)
    return x.group(1).lower() if x else None


def one_statement(sql):
    """A CREATE TABLE statement found in memory cut at the parenthesis that closes its column list (quotes respected),
    keeping a WITHOUT ROWID after it, so text of the next schema record never adds columns to it. None if it never
    closes."""
    start = sql.find('(')
    depth, quote = 0, None
    for i in range(max(start, 0), len(sql)):
        c = sql[i]
        if quote:
            quote = None if c == quote else quote
        elif c in '\'"`[':
            quote = ']' if c == '[' else c
        elif c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                tail = re.match(r'\s*WITHOUT\s+ROWID', sql[i + 1:], re.I)
                return sql[:i + 1] + (' WITHOUT ROWID' if tail else '')
    return None


def parse_create(sql):
    """Return (table, [(col, decltype, is_rowid_alias)]) or None."""
    mt = re.match(r'\s*CREATE\s+(?:TEMP\w*\s+)?TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?[`"\[]?([\w.$]+)[`"\]]?\s*\((.*)\)',
                  sql, re.I | re.S)
    if not mt:
        return None
    table, body = mt.group(1), mt.group(2)
    if re.search(r'\)\s*WITHOUT\s+ROWID', sql, re.I):
        return None                                           # different page format, not carved here
    cols, key = [], None
    for part in split_top(body):
        if not part or CONSTRAINT_START.match(part):
            key = key or table_key(part)
            continue
        mc = re.match(r'[`"\[]?([^`"\]\s]+)[`"\]]?\s*(.*)', part, re.S)
        if not mc:
            continue
        name, rest = mc.group(1), mc.group(2)
        decl = re.match(r'([A-Za-z ]*?)(?:\(|\s+(?:PRIMARY|NOT|NULL|DEFAULT|UNIQUE|REFERENCES|COLLATE|CHECK|CONSTRAINT|AUTOINCREMENT)\b|$)',
                        rest.strip(), re.I)
        decl = (decl.group(1) if decl else '').strip().upper()
        alias = bool(re.match(r'INTEGER$', decl) and re.search(r'PRIMARY\s+KEY', rest, re.I))
        cols.append((name, decl, alias))
    return (table, [(n, d, a or d == 'INTEGER' and n.lower() == key) for n, d, a in cols]) if cols else None


def affinity(decl):
    if 'INT' in decl: return 'INTEGER'
    if any(k in decl for k in ('CHAR', 'CLOB', 'TEXT')): return 'TEXT'
    if 'BLOB' in decl or decl == '': return 'BLOB'
    if any(k in decl for k in ('REAL', 'FLOA', 'DOUB')): return 'REAL'
    return 'NUMERIC'


def accepts(aff, v):
    if v is None: return True
    isblob = isinstance(v, str) and v.startswith('<blob ')
    if aff == 'INTEGER': return isinstance(v, (int, float))
    if aff == 'TEXT': return isinstance(v, str) and not isblob
    if aff == 'REAL': return isinstance(v, (int, float))
    if aff == 'NUMERIC': return isinstance(v, (int, float))
    return True                                                  # BLOB / no type: anything


def collect_schemas(rows):
    """rows: carved dicts. Returns {table: [schema dicts]} with distinct column lists."""
    seen, schemas = set(), collections.defaultdict(list)
    for r in rows:
        v = r['values']
        if not v or r['ncols'] != 5 or v[0] != 'table' or not isinstance(v[4], str):
            continue
        p = parse_create(v[4])
        if not p:
            continue
        table, cols = p
        key = (table, tuple(c[0] for c in cols))
        if key in seen:
            continue
        seen.add(key)
        schemas[table].append(dict(table=table, cols=cols, sql=v[4], offset=r['offset'],
                                   affs=[affinity(c[1]) for c in cols]))
    return schemas



SQL_TEXT = re.compile(rb'CREATE TABLE (?:IF NOT EXISTS )?["`\[]?([A-Za-z_][A-Za-z0-9_]*)["`\]]?\s*\(')


def text_schemas(m, schemas, log=print, order=None):
    """Table definitions from CREATE TABLE text anywhere in memory (the SQL an app's SQLite keeps after opening
    a database), for tables with no definition with the same columns in `schemas` (sqlite_master records).
    Adds them to `schemas` in place: rows of a database whose table list was not in RAM can then still be
    labelled, even when another app has a table of the same name. order: text that crosses an unproven page edge is
    not used, since column names from two places would label rows wrongly."""
    n = split = 0
    seen = {(t, tuple(c[0] for c in s['cols'])) for t, lst in schemas.items() for s in lst}
    for x in SQL_TEXT.finditer(m):
        table = x.group(1).decode('ascii')
        raw = m[x.start():x.start() + 16384].split(b'\0', 1)[0].split(b';', 1)[0]     # one statement
        # bytes after the statement need not be text: isolate it first, then require the statement itself to be UTF-8
        sql = one_statement(raw.decode('utf-8', 'surrogateescape'))
        try:
            if sql:
                sql.encode('utf-8')
        except UnicodeEncodeError:
            continue
        p = parse_create(sql) if sql else None
        if not p or p[0] != table or not p[1]:  # pylint: disable=unsubscriptable-object
            continue
        key = (table, tuple(c[0] for c in p[1]))  # pylint: disable=unsubscriptable-object
        if key in seen:
            continue
        end = x.start() + len(sql[:sql.rfind(')') + 1].encode('utf-8', 'surrogateescape'))   # the statement's own bytes, not what follows
        if order is not None and order.gaps(x.start(), end):
            split += 1
            continue
        seen.add(key)
        schemas.setdefault(table, []).append(dict(table=table, cols=p[1], sql=sql, offset=x.start(), from_text=True,  # pylint: disable=unsubscriptable-object
                                                  affs=[affinity(c[1]) for c in p[1]]))  # pylint: disable=unsubscriptable-object
        n += 1
    log('    table definitions from SQL text in memory: %d (not in a sqlite_master record in RAM)' % n)
    if split:
        log('    table definitions not used, they cross an unproven page edge: %d' % split)
    return n

MAX_ADDED_COLUMNS = 40     # rows written before ALTER TABLE ADD COLUMN carry fewer columns
MAX_SHORTFALL = 0.25       # ... but at most this share of the table's columns may be missing


# Table definitions used when RAM holds none with the same columns: a database whose schema pages were not
# in RAM still has its row pages labelled. Only tables an artifact reads, whose layout has not changed in years.
REFERENCE_SQL = [
    # Chromium (Chrome, Brave, Edge, Samsung Internet, WebView ...) History
    'CREATE TABLE urls(id INTEGER PRIMARY KEY AUTOINCREMENT,url LONGVARCHAR,title LONGVARCHAR,'
    'visit_count INTEGER DEFAULT 0 NOT NULL,typed_count INTEGER DEFAULT 0 NOT NULL,'
    'last_visit_time INTEGER NOT NULL,hidden INTEGER DEFAULT 0 NOT NULL)',
    'CREATE TABLE keyword_search_terms (keyword_id INTEGER NOT NULL,url_id INTEGER NOT NULL,'
    'term LONGVARCHAR NOT NULL,normalized_term LONGVARCHAR NOT NULL)',
]


def reference_schemas(schemas):
    """Built-in definitions (REFERENCE_SQL) not already in `schemas` with the same columns (another app's
    table of the same name, with other columns, does not replace them)."""
    out = {}
    for sql in REFERENCE_SQL:
        table, cols = parse_create(sql)
        names = [c[0] for c in cols]
        if not any([c[0] for c in s['cols']] == names for s in schemas.get(table, [])):
            out[table] = [dict(table=table, cols=cols, sql=sql, offset=None, builtin=True,
                               affs=[affinity(c[1]) for c in cols])]
    return out


def label_rows(rows, schemas):
    """Yield (row, table, column_names, alternatives, alias_flags, candidates) for every carved row
    that fits a schema. A row may have fewer columns than its table definition: SQLite keeps old
    rows as they were when columns are added later, and fills the missing ones with defaults.
    `candidates` lists every fitting (table, column_names, alias_flags), best first.
    Built-in definitions (REFERENCE_SQL) are added where RAM holds none with the same columns."""
    by_n = collections.defaultdict(list)
    for lst in list(schemas.values()) + list(reference_schemas(schemas).values()):
        for s in lst:
            by_n[len(s['cols'])].append(s)
    memo = {}                      # the match depends only on each value's kind, so work it out once per shape
    for r in rows:
        v = r['values']
        if not v:
            continue
        shape = (r['ncols'], tuple(_kind(x) for x in v))
        hit = memo.get(shape)
        if hit is None:
            hit = memo[shape] = _fit(r, v, by_n)
        if hit:
            yield (r,) + hit


def _kind(v):
    if v is None:
        return 0
    if isinstance(v, (int, float)):
        return 1
    if isinstance(v, str):
        return 3 if v.startswith('<blob ') else 2
    return 4


def _fit(r, v, by_n):
    """(table, column names, alternatives, alias flags, candidates) for a row, or ()."""
    fits = []
    # a row may predate later ALTER TABLE ADD COLUMNs, but must still hold most of the table
    top = min(r['ncols'] + MAX_ADDED_COLUMNS, int(r['ncols'] / (1 - MAX_SHORTFALL)))
    for n in range(r['ncols'], top + 1):
        for s in by_n.get(n, ()):
            ok, typed = True, 0
            for (_name, _decl, alias), aff, val in zip(s['cols'], s['affs'], v):
                if alias and val is not None:
                    ok = False; break
                if not accepts(aff, val):
                    ok = False; break
                if val is not None and aff != 'BLOB':
                    typed += 1
            if ok:
                fits.append((n == r['ncols'], typed, -n, s))
    if not fits:
        return ()
    fits.sort(key=lambda t: (not t[0], -t[1], -t[2]))
    best = fits[0]
    cands = [(s['table'], [c[0] for c in s['cols']], [c[2] for c in s['cols']]) for *_, s in fits]
    alts = sorted({s['table'] for e, t, n, s in fits
                   if (e, t) == best[:2] and s['table'] != best[3]['table']})
    s = best[3]
    return s['table'], [c[0] for c in s['cols']], alts, [c[2] for c in s['cols']], cands
