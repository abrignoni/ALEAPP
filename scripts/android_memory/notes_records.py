"""Samsung Notes records (sdoc.db) recovered from a RAM dump by their SQLite record structure.

Every Samsung Notes note row stores the note's file path, /data/user/<n>/com.samsung.android.app.notes/
SDocData/<created-ms>.sdocx, in a `filePath` column. That path is the anchor: for each place it occurs,
the bytes before it are tried as the start of a SQLite record (header length varint, one serial type per
column). A start is accepted only if the decoded columns line up exactly, i.e. the column that the
table definition calls `filePath` begins at the path's own offset, and the record matches a Samsung
Notes table definition carved from the same dump (sdoc, text_search, ...). The column names therefore
come from the dump itself, not from a fixed layout, so a different app version decodes too.

This finds rows that the page carver misses: rows in the app's own SQLite page cache, in freed cells,
or in pages whose header was overwritten.
"""
import datetime, re

from .sqlite_carve import col_len, decode_col, varint

PATH = re.compile(rb'/data/user/\d{1,3}/com\.samsung\.android\.app\.notes/SDocData/(\d{13})\.sdocx')
LOOKBACK = 16384            # bytes before the path searched for a record start
MAX_HEADER = 1024


def _ms(v):
    if isinstance(v, int) and 946684800000 < v < 2208988800000:
        return datetime.datetime.fromtimestamp(v / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
    return None


def _text(v):
    """strippedContent / content are BLOBs: UTF-8 text, or UTF-16LE in some columns."""
    if isinstance(v, bytes):
        if len(v) >= 4 and v[1::2].count(0) > len(v) // 4:
            v = v.decode('utf-16-le', 'replace')
        else:
            v = v.decode('utf-8', 'replace')
    if isinstance(v, str):
        return re.sub(r'[\x00-\x08\x0b-\x1f]+', '\n', v).strip('\n ') or None
    return v


def _record(m, h, path_at):
    """Decode a record whose header starts at h. Returns (values, column offsets and the record's end) or None."""
    try:
        hl, p = varint(m, h)
        if not 2 <= hl <= MAX_HEADER:
            return None
        end_hdr = h + hl
        types = []
        while p < end_hdr:
            t, p = varint(m, p)
            if t in (10, 11):
                return None
            types.append(t)
        if p != end_hdr or len(types) < 3:
            return None
        vals, offs, q = [], [], end_hdr
        for t in types:
            n = col_len(t)
            offs.append(q)
            if q + n > path_at + 512:
                return None
            raw = m[q:q + n]
            if t >= 12 and t % 2 == 0:
                vals.append(bytes(raw))                       # BLOB: keep bytes, decoded per column later
            else:
                vals.append(decode_col(t, raw))
            q += n
        if path_at not in offs:
            return None
        return vals, offs + [q]
    except (ValueError, IndexError):
        return None


def _note_tables(schemas):
    """Table definitions with a filePath column from the dump's own CREATE TABLE statements."""
    out = []
    for lst in schemas.values():
        for s in lst:
            names = [c[0] for c in s['cols']]
            if 'filePath' in names and ('UUID' in names or 'sdocUUID' in names):
                out.append((s['table'], names, [c[2] for c in s['cols']]))
    return out


def scan(m, schemas, progress=print, order=None):
    tables = _note_tables(schemas)
    if not tables:
        progress('  no Samsung Notes table definitions in the dump; skipped')
        return []
    found, hits = {}, []
    for x in PATH.finditer(m):
        path_at = x.start()
        best = None
        for h in range(path_at - 3, max(0, path_at - LOOKBACK), -1):
            r = _record(m, h, path_at)
            if not r:
                continue
            vals, offs = r
            for table, names, alias in tables:
                if len(vals) > len(names) or len(names) - len(vals) > 40:
                    continue
                col = names.index('filePath')             # a NULL, 0 or 1 before it starts at the same byte
                if col >= len(vals) or offs[col] != path_at or not isinstance(vals[col], str):
                    continue
                d = dict(zip(names, vals))
                for n, a in zip(names, alias):
                    if a and d.get(n) is None:
                        d[n] = None
                uuid = d.get('UUID') or d.get('sdocUUID')
                if not (isinstance(uuid, str) and re.fullmatch(r'[0-9a-f-]{36}', uuid)):
                    continue
                best = (h, table, d, offs[-1])
                break
            if best:
                break
        if not best:
            continue
        h, table, d, end = best
        cat = d.get('categoryUUID')
        row = dict(offset=h, source_table=table,
                   note_uuid=d.get('UUID') or d.get('sdocUUID'),
                   title=_text(d.get('title')) if table != 'text_search' else None,
                   text=_text(d.get('strippedContent')) or _text(d.get('content')),
                   folder=cat if isinstance(cat, str) else None,
                   in_trash=('yes' if (isinstance(cat, str) and cat.startswith('trash'))
                             or _ms(d.get('recycle_bin_time_moved')) else
                             ('no' if isinstance(cat, str) else None)),
                   deleted_flag=d.get('isDeleted'),
                   created_utc=_ms(d.get('createdAt')),
                   modified_utc=_ms(d.get('lastModifiedAt')),
                   moved_to_trash_utc=_ms(d.get('recycle_bin_time_moved')),
                   file_path=d.get('filePath'),
                   file_name_time_utc=_ms(int(x.group(1))))
        hits.append((row, (h, end)))

    def same(hit):
        return tuple((k, str(v)) for k, v in hit[0].items() if k != 'offset')
    if order is not None:
        hits = order.sift(hits, lambda hit: hit[1], same, 'note', 'Samsung Notes', lambda hit: 'table %s' % hit[0]['source_table'])
    for hit in hits:
        row, key = hit[0], same(hit)
        if key in found:
            found[key]['_offs'].add(row.get('offset'))     # copies = distinct places in the dump
            found[key]['copies'] = len(found[key]['_offs'])
            continue
        row['copies'] = 1
        row['_offs'] = {row.get('offset')}
        found[key] = row
    rows = list(found.values())
    rows.sort(key=lambda r: (r['file_name_time_utc'] or '', r['source_table'], r['modified_utc'] or ''))
    return rows


def not_in(rows, database_rows):
    """rows without the places already read as rows of the notes database: one record is listed once."""
    read = set().union(*(r['_places'] for r in database_rows))
    out = []
    for r in rows:
        left = r['_offs'] - read
        if left:
            out.append(dict(r, offset=r['offset'] if r['offset'] in left else min(left), copies=len(left), _offs=left))
    return out


COLUMNS = ['source_table', 'note_uuid', 'title', 'text', 'folder', 'in_trash', 'deleted_flag', 'created_utc',
           'modified_utc', 'moved_to_trash_utc', 'file_path', 'file_name_time_utc', 'copies']
