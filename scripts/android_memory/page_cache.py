"""Files rebuilt from the kernel page cache, and the SQLite tables read from them.

The kernel stage finds every open file. Each one leads to its page cache: the file's 4 KiB pages in RAM,
each tagged with its page number in the file (Kernel.calibrate_page_cache / Kernel.file_pages). Putting
those pages back at their own positions rebuilds the file; pages not in RAM are zero-filled holes and are
counted. A rebuilt database is read with sqlite_pages, which applies its -wal and skips holes, so its rows
come with the table and column names of the database itself.
"""
import hashlib
import os
import re
import struct

from . import sqlite_carve
from . import sqlite_pages

REGULAR_FS = ('ext4', 'f2fs', 'vfat', 'exfat', 'sdcardfs', 'fuse', 'esdfs')


_EXT = '\\\\?\\'


def _plain(p):
    """The path without an extended-length prefix (ALEAPP hands paths over with one)."""
    p = str(p)
    return p[len(_EXT):] if p.startswith(_EXT) else p


def _long(p):
    """Windows refuses paths over 260 characters unless written in their extended form."""
    return _EXT + os.path.abspath(_plain(p)) if os.name == 'nt' else p


def rebuild(k, open_files, outdir=None, log=print):
    """open_files: rows of the open_files table (struct_file, path, fs_type).
    Returns (manifest rows, {path: (size, {page index: dump offset})}). Writes files under outdir/files
    when outdir is given; the dump is only read."""
    objs = [f['struct_file'] for f in open_files if f.get('struct_file') and f.get('fs_type') in REGULAR_FS]
    if not objs or not k.calibrate_page_cache(objs):
        return [], {}
    seen, rows, cache = set(), [], {}
    for f in open_files:
        fo = f.get('struct_file')
        if not fo or f.get('fs_type') not in REGULAR_FS or not f.get('path'):
            continue
        iva, size, pages = k.file_pages(fo)
        if iva in seen or size is None:
            continue
        seen.add(iva)
        n = (size + 4095) // 4096
        row = dict(offset=fo, path=f['path'], size=size, pages=n, pages_in_ram=len(pages),
                   holes=n - len(pages), complete=int(n > 0 and len(pages) == n), saved_as='', sha256='', found_via='open file',
                   first_page_offset_hex='0x%X' % pages[min(pages)] if pages else '')
        if pages:
            prev = cache.get(f['path'])
            if prev is None or len(pages) > len(prev[1]):
                cache[f['path']] = (size, pages)
            if outdir:
                fh, rel = _open_out(outdir, _rel('files', f['path']), '%X' % (iva & 0xFFFFFFFFFF), f['path'])
                with fh:
                    digest = write_rebuilt(fh, k.m, size, pages)
                row['saved_as'], row['sha256'] = rel.replace('\\', '/'), digest
        rows.append(row)
    log('    page cache: %d distinct open files, %d with pages in RAM, %d complete'
        % (len(rows), sum(1 for r in rows if r['pages_in_ram']), sum(r['complete'] for r in rows)))
    return rows, cache


def file_bytes(m, size, pages, chunks=False):
    """A rebuilt file, with zeros for its pages not in RAM: bytes, or with chunks its pages one at a time."""
    parts = _pieces(m, size, pages)
    return parts if chunks else b''.join(parts)


def _pieces(m, size, pages):
    n = (size + 4095) // 4096
    for i in range(n):
        c = m[pages[i]:pages[i] + 4096] if i in pages else ZERO_PAGE
        yield c[:size - i * 4096] if i == n - 1 else c


ZERO_PAGE = bytes(4096)
FSCTL_SET_SPARSE = 0x900C4


def mark_sparse(fh):
    """On Windows, mark fh sparse, so that NTFS keeps the ranges skipped by a seek as holes; other systems make
    a hole from a seek with no flag. True when marked. A volume that cannot keep sparse files (FAT, exFAT)
    refuses it, and the file is then written with its zeros, as before."""
    if os.name != 'nt':
        return False
    try:
        import ctypes                          # pylint: disable=import-outside-toplevel
        import msvcrt                          # pylint: disable=import-outside-toplevel,import-error
        from ctypes import wintypes            # pylint: disable=import-outside-toplevel
        kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel32.DeviceIoControl.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                                             wintypes.LPVOID, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD),
                                             wintypes.LPVOID]
        kernel32.DeviceIoControl.restype = wintypes.BOOL
        returned = wintypes.DWORD()
        return bool(kernel32.DeviceIoControl(msvcrt.get_osfhandle(fh.fileno()), FSCTL_SET_SPARSE, None, 0,
                                             None, 0, ctypes.byref(returned), None))
    except (OSError, AttributeError, ValueError):
        return False


def write_rebuilt(fh, m, size, pages):
    """Write a rebuilt file to fh, a page at a time, leaving its pages not in RAM as holes (they read as zeros,
    and the file takes no disk space for them where the file system keeps sparse files; on Windows the file is
    marked sparse first, see mark_sparse). Returns its SHA-256, of the whole file with the zeros."""
    h = hashlib.sha256()
    n = (size + 4095) // 4096
    if len(pages) < n:
        mark_sparse(fh)
    for i in range(n):
        length = size - i * 4096 if i == n - 1 else 4096
        if i in pages:
            c = m[pages[i]:pages[i] + length]
            fh.write(c)
        else:
            c = ZERO_PAGE[:length]
            fh.seek(length, os.SEEK_CUR)
        h.update(c)
    fh.truncate(size)                                 # a file that ends in a hole is given its full size
    return h.hexdigest()


WAL_MAGIC = (b'\x37\x7f\x06\x82', b'\x37\x7f\x06\x83')


def _wal_committed(b, frames, ps, pages):
    """Frame offsets whose transaction's commit frame was seen: walking forward from the frame, every frame up to
    and including a commit frame (header bytes 4-7, the database size after commit, not 0) is wholly in RAM and
    carries the same salts (header bytes 8-15) as the WAL header, or, when the WAL header is not in RAM, as the
    frame itself. A missing frame, a different salt or the end of the log before a commit leaves the frame unproven."""
    def in_ram(o):
        return all(i // 4096 in pages for i in range(o - o % 4096, o + 24 + ps, 4096))
    head = b[16:24] if 0 in pages and b[:4] in WAL_MAGIC else None
    out, run, salt = set(), [], None
    for o in frames:
        s = b[o + 8:o + 16]
        if not in_ram(o) or (head and s != head) or (run and s != salt):
            run, salt = [], None
            if not in_ram(o) or (head and s != head):
                continue
        salt = s
        run.append(o)
        if struct.unpack_from('>I', b, o + 4)[0]:
            out.update(run)
            run = []
    return out


def _record_in_ram(b, o, page_end, pages):
    """True when every 4 KiB behind the record at o (up to its page's end) was in RAM."""
    total, p = sqlite_carve.varint(b, o)
    _rowid, p = sqlite_carve.varint(b, p)
    last = min(p + total, page_end) - 1
    return all(i in pages for i in range(o // 4096, last // 4096 + 1))


def wal_rows(m, cache, log=print):
    """Rows carved from the frames of write-ahead logs (-wal) that are not applied to a rebuilt database.

    A WAL frame is a 24-byte header and one database page, so its pages do not line up with memory pages
    and the page carver misses them. When the database file is complete, read_databases applies the frames
    SQLite would (sqlite_pages.wal_frames: salts and checksums verified, up to the last valid commit), the newest
    frame of each page; the others (an older version of a page in the same log, a frame of an earlier WAL generation, or of a log with a page missing from RAM, which is not applied at
    all) are carved here, apart from the
    rebuilt database. Rows come back in the form sqlite_carve.carve gives (offset = dump offset), with source
    'carved WAL frame of <database path>' when the frame's commit was seen (see _wal_committed), 'carved WAL
    frame (commit not seen) of <database path>' when not, 'carved WAL frame (page replaced later in the log) of
    <database path>' for an older version of an applied page, and 'carved WAL frame (earlier WAL generation) of
    <database path>' when its salts differ from the WAL header's, for schema_match.label_rows."""
    out, nwal = [], 0
    for path, (size, pages) in cache.items():
        if not path.endswith('-wal') or '<inode' in path or not pages:
            continue
        main = cache.get(path[:-4])
        b = file_bytes(m, size, pages)
        if len(b) < 32:                                    # shorter than a WAL header: no frame in it
            continue
        ps = struct.unpack_from('>I', b, 8)[0] if b[:4] in WAL_MAGIC else 0
        if ps not in (512, 1024, 2048, 4096, 8192, 16384, 32768, 65536):
            mb = file_bytes(m, main[0], main[1]) if main and 0 in main[1] else b''
            ps = struct.unpack_from('>H', mb, 16)[0] if mb[:15] == b'SQLite format 3' else 4096
            ps = 65536 if ps == 1 else ps
        n0 = len(out)
        frames = list(range(32, len(b) - 24 - ps + 1, 24 + ps))
        committed = _wal_committed(b, frames, ps, pages)
        applied, older = set(), set()
        mb0 = m[main[1][0]:main[1][0] + 16] if main and 0 in main[1] else b''
        if mb0 == b'SQLite format 3\x00':
            valid, db_size, _cut = sqlite_pages.wal_frames(b, ps, pages)
            newest = {pg: fo - 24 for pg, _d, fo, _c in valid if pg <= db_size}
            # a later frame replaced the page: carved, marked older, whether or not the database is whole in RAM
            older = {fo - 24 for _pg, _d, fo, _c in valid} - set(newest.values())
            if len(main[1]) == (main[0] + 4095) // 4096:    # complete database: read_databases gives the newest frames' rows
                applied = set(newest.values())
        salts = struct.unpack_from('>II', b, 16) if b[:4] in WAL_MAGIC else None
        for o in frames:
            if o in applied:
                continue
            a = o + 24
            if not any((a + i) // 4096 in pages for i in range(0, ps, 4096)):
                continue
            if salts and any(b[o + 8:o + 16]) and struct.unpack_from('>II', b, o + 8) != salts:
                label = 'carved WAL frame (earlier WAL generation) of '
            elif o in older:
                label = 'carved WAL frame (page replaced later in the log) of '
            else:
                label = 'carved WAL frame of ' if o in committed else 'carved WAL frame (commit not seen) of '
            for r in sqlite_carve.carve(b, a, a + ps, page_size=ps):
                fo = r['offset']
                d = pages.get(fo // 4096)
                if d is None or not _record_in_ram(b, fo, r['page_offset'] + r['page_size'], pages):
                    continue
                r['offset'] = d + fo % 4096
                r['source'] = label + path[:-4]
                out.append(r)
        nwal += len(out) > n0
    log('    WAL frames: %d rows from frames of %d write-ahead logs not applied to a rebuilt database' % (len(out), nwal))
    return out


def name_carved(rows, cache):
    """Name the file a loose carved row's page belonged to, when the page cache knows it (for example a
    database whose table list was not in RAM): its source becomes 'carved SQLite page of <path>'."""
    owner = {}
    for path, (_size, pages) in cache.items():
        if '<inode' in path:
            continue
        for fo in pages.values():
            owner[fo >> 12] = path
    n = 0
    for r in rows:
        p = owner.get(r['offset'] >> 12) if isinstance(r.get('offset'), int) else None
        if p and not r.get('source'):
            r['source'] = 'carved SQLite page of %s' % p
            n += 1
    return n


def add_wal_rows(rows, m, cache, log=print):
    """rows (from the page carver) with their files named, plus the rows of write-ahead log frames. The page carver
    also reads the frames that lie whole in memory: where both found a record, the one from the log is kept, since
    only its source says that the frame is older than the database or that its commit was not seen."""
    logged = wal_rows(m, cache, log=log)
    again = {r['offset'] for r in logged}
    rows = [r for r in rows if r['offset'] not in again]
    name_carved(rows, cache)
    return rows + logged


CUT = ' (row cut short or damaged: some of its values may be missing or wrong)'


def mark_cut(tables, labelled):
    """Say so in the source of every row of tables read from a record with part of it missing or damaged. Done once the
    tables have been joined, because the joins compare sources."""
    cut = {(x[0]['offset'], x[0]['source']) for x in labelled if x[0].get('cut')}
    for rows in tables:
        for r in rows:
            if (r.get('offset'), r.get('source')) in cut:
                r['source'] += CUT


def read_databases(m, cache, log=print):
    """(labelled rows for artifact_parsers.parse, per-table summary rows) for every rebuilt SQLite file."""
    labelled, summary = [], []
    for path, (size, pages) in sorted(cache.items()):
        if 0 not in pages or m[pages[0]:pages[0] + 16] != b'SQLite format 3\x00':
            continue
        main = file_bytes(m, size, pages)
        wal, wal_map = None, None
        if path + '-wal' in cache:
            wsize, wal_map = cache[path + '-wal']
            wal = file_bytes(m, wsize, wal_map)
        try:
            tables, pg = sqlite_pages.read_database(main, wal, pages, wal_map)
        except Exception as ex:                               # noqa: BLE001  one bad file must not stop the run  # pylint: disable=broad-exception-caught
            log('    page cache: could not read %s (%s)' % (path, ex))
            continue
        src = 'rebuilt file %s' % path
        for table, cols, alias, rows, stats in tables:
            summary.append(dict(offset=pages[0], path=path, table=table, rows=len(rows),
                                pages_read=stats['pages_read'], pages_missing=stats['pages_missing'],
                                pages_from_wal=len(pg.from_wal)))
            for rowid, vals, whole, off in rows:
                r = dict(offset=off if off is not None else pages[0], rowid=rowid, ncols=len(vals),
                         values=vals, source=src)
                if off is not None:
                    try:
                        r['lead'] = sqlite_carve.cell_lead(m, off)
                    except IndexError:                        # the dump ends inside it
                        pass
                if not whole:
                    r['cut'] = True
                labelled.append((r, table, cols, [], alias, [(table, cols, alias)]))
    log('    page cache: %d rows from %d tables of %d rebuilt databases'
        % (len(labelled), len(summary), len({s['path'] for s in summary})))
    return labelled, summary


# ---------------------------------------------------------------- saving rebuilt files and database copies
def _makedirs(path):
    """Create a folder and its parents, also past Windows' 260-character limit. os.makedirs on an
    extended (\\\\?\\) path walks up to the bare prefix and fails there, so long paths are created one
    level at a time from the first folder that exists."""
    path = os.path.abspath(_plain(path))
    if os.name != 'nt' or len(path) < 240:
        os.makedirs(path, exist_ok=True)
        return
    todo = []
    while not os.path.isdir(_long(path)):
        todo.append(path)
        parent = os.path.dirname(path)
        if parent == path:
            break
        path = parent
    for p in reversed(todo):
        os.mkdir(_long(p))


_BAD = re.compile(r'[<>:"|?*\\\x00-\x1f]')


def _rel(folder, path):
    """folder/<path> with each part of a path read from RAM made safe: Windows-reserved characters and
    backslashes replaced, '.' and '..' parts and trailing dots or spaces removed, so the result stays
    inside folder."""
    parts = [_BAD.sub('_', x).rstrip(' .') or '_' for x in str(path).strip('/').split('/') if x]
    return os.path.join(folder, *(parts or ['_']))


def _inside(outdir, rel):
    """rel, or None when outdir/rel would resolve outside outdir."""
    root = os.path.abspath(outdir)
    dst = os.path.abspath(os.path.join(root, rel))
    return rel if dst == root or dst.startswith(root + os.sep) else None


_CLAIMS = {}      # output folder -> {export name (lower case): source path}, so two paths never share a file


def _claim(outdir, rel, path):
    """True when outdir/rel is free, or already holds this same source path."""
    names = _CLAIMS.setdefault(os.path.normcase(os.path.abspath(outdir)), {})
    key = os.path.normcase(rel.replace('\\', '/')).lower()
    if names.get(key, path) != path:
        return False
    names[key] = path
    return True


def _open_out(outdir, rel, tag, path=None):
    """Open outdir/rel for writing, falling back to a name under _renamed when the path cannot be used or
    another source path was already written under the same name (cleaning can map two paths to one name).
    Returns (file, relative path written)."""
    path = rel if path is None else path
    dst = os.path.join(outdir, rel)
    try:
        if _inside(outdir, rel) is None:
            raise OSError('outside the output folder')
        if not _claim(outdir, rel, path):
            raise OSError('another file has this name')
        _makedirs(os.path.dirname(dst))
        if os.path.isdir(_long(dst)):
            raise OSError('a folder has this name')
        return open(_long(dst), 'wb'), rel
    except OSError:                  # a file and a folder with one name, or a name Windows refuses
        top = rel.replace('\\', '/').split('/')[0]
        base = '%s_%s' % (tag, _BAD.sub('_', os.path.basename(rel))[:150])
        n = 0
        while True:
            rel = os.path.join(top, '_renamed', base if n == 0 else '%s_%d' % (base, n))
            if _claim(outdir, rel, path):
                break
            n += 1
        dst = os.path.join(outdir, rel)
        _makedirs(os.path.dirname(dst))
        return open(_long(dst), 'wb'), rel


def save_files(m, cache, outdir, folder='files'):
    """Write every rebuilt file under outdir/folder/<original path>. Pages not in RAM read as zeros (holes).
    Returns {path: (relative path written, sha256)}."""
    out, outdir = {}, _plain(outdir)
    for n, (path, (size, pages)) in enumerate(sorted(cache.items())):
        fh, rel = _open_out(outdir, _rel(folder, path), '%05d' % n, path)
        with fh:
            digest = write_rebuilt(fh, m, size, pages)
        out[path] = (rel.replace('\\', '/'), digest)
    return out


def merged_database(m, cache, path):
    """One SQLite file for a rebuilt database: its pages, with the committed pages of its -wal file
    applied, in page order. Pages not in RAM stay zero-filled. The header is set to rollback-journal
    mode so a viewer does not look for a -wal file next to the copy.
    Returns (bytes, details) or (None, reason)."""
    size, pages = cache[path]
    if 0 not in pages or m[pages[0]:pages[0] + 16] != b'SQLite format 3\x00':
        return None, 'first page not in RAM' if 0 not in pages else 'not a SQLite database'
    main = file_bytes(m, size, pages)
    wal, wal_map = None, None
    if path + '-wal' in cache:
        wsize, wal_map = cache[path + '-wal']
        wal = file_bytes(m, wsize, wal_map)
    try:
        pg = sqlite_pages.Pages(main, wal, pages, wal_map)
    except ValueError as ex:                          # an invalid page size: this database only is skipped
        return None, str(ex)
    P = pg.page_size
    first = main[:P]
    # The header's size counts only when it is not 0 and the change counter (offset 24) equals the
    # version-valid-for number (offset 92); otherwise SQLite uses the file size (sqlite.org/fileformat2.html,
    # in-header database size). A size above what the file holds is not used either.
    n_header, counter, valid_for = (struct.unpack_from('>I', first, o)[0] for o in (28, 24, 92))
    n_file = (size + P - 1) // P
    if not n_header or counter != valid_for or n_header > n_file:
        n_header = n_file
    # the size the last valid WAL commit records (its checksums verified); without one, the header's size
    n = pg.db_size or n_header
    missing = [i for i in range(1, n + 1) if len(pg.pages.get(i) or b'') != P or not pg.resident(i)]    # zeros in RAM are not missing
    body = bytearray()
    for i in range(1, n + 1):
        d = pg.pages.get(i)
        body += d if d is not None and len(d) == P else b'\0' * P
    body[18:20] = b'\x01\x01'                       # file format: legacy (no WAL)
    struct.pack_into('>I', body, 28, n)              # database size in pages
    return bytes(body), dict(pages=n, pages_missing=len(missing), pages_from_wal=len(pg.from_wal), wal_cut=pg.wal_cut,
                             missing_pages=' '.join(map(str, missing[:50])) + (' ...' if len(missing) > 50 else ''))


def _check(fpath):
    """What SQLite itself says about a copy: 'ok', or its first complaint."""
    import sqlite3
    from scripts.ilapfuncs import get_sqlite_db_path
    try:
        con = sqlite3.connect(f'file:{get_sqlite_db_path(fpath)}?mode=ro', uri=True)
        try:
            res = con.execute('PRAGMA quick_check(1)').fetchone()[0]
            res = ' '.join(res.replace('*** in database main ***', '').split())
            con.execute('SELECT count(*) FROM sqlite_master').fetchone()
        finally:
            con.close()
        return res
    except Exception as ex:                          # noqa: BLE001  a damaged copy is reported, not fatal  # pylint: disable=broad-exception-caught
        return 'error: %s' % ex


def save_databases(m, cache, outdir, folder='databases', log=print):
    """Write a merged copy of every rebuilt SQLite database under outdir/folder/<original path>.
    Returns manifest rows."""
    rows, outdir = [], _plain(outdir)
    for n, path in enumerate(sorted(cache)):
        if path.endswith(('-wal', '-shm', '-journal')):
            continue
        try:
            data, info = merged_database(m, cache, path)
        except (ValueError, IndexError, struct.error, MemoryError) as ex:    # one damaged database is skipped
            log('    page cache: %s not written (%s)' % (path, type(ex).__name__))
            continue
        if data is None:
            continue
        fh, rel = _open_out(outdir, _rel(folder, path), '%05d' % n, path)
        with fh:
            fh.write(data)
        full = os.path.join(outdir, rel)
        rows.append(dict(offset=cache[path][1][0], path=path, saved_as=rel.replace('\\', '/'),
                         sha256=hashlib.sha256(data).hexdigest(), wal_applied=('no: part of the WAL was not in RAM' if info['wal_cut'] else
                                      'yes' if info['pages_from_wal'] else 'no'),
                         sqlite_check=_check(os.path.abspath(full)), **info))
    log('    page cache: %d database copies written, %d pass SQLite\'s check'
        % (len(rows), sum(1 for r in rows if r['sqlite_check'] == 'ok')))
    return rows


FILE_COLUMNS = ['path', 'size', 'pages', 'pages_in_ram', 'holes', 'complete', 'saved_as', 'sha256',
                'first_page_offset_hex']
DATABASE_COLUMNS = ['path', 'pages', 'pages_missing', 'pages_from_wal', 'wal_applied', 'sqlite_check',
                    'missing_pages', 'saved_as', 'sha256']
