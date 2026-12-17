"""The recycle bin of the vivo file manager (com.android.filemanager on vivo phones).

The bin is a folder named .vivoFileRecycleBin at the top of shared storage, holding the recycled files and a
SQLite database, fm_recycle.db, whose recycle_files table lists them. The database is read with
scripts/sqlite_journal.py, so a hot rollback journal is handled the shared way.

Shared storage is seen under several spellings in one extraction (data/media/<N>, mnt/runtime/<view>/emulated/<N>,
mnt/pass_through/<N>/emulated/<N>, mnt/user/<N>/emulated/<N>, storage/emulated/<N>). Each database is keyed here
by (Android user, path below the storage root), and the rows of the copies under one key are joined: a row the
copies share is reported once, as whatsAppLocalBackups.py does for its backups.

The recycled files themselves are not read. Matching them to rows rests on the layout of recycle_path, and no
populated bin has been read to show that layout; a file stored under a new name would come out as unlisted.
They are left for a later change, once a populated bin has been read, with files no row names in their own
artifact.

No vendor source for the table is public; the file manager is closed source. The column names come from an
fm_recycle.db the author examined earlier on a private sample, which is not available for this module. No real
fm_recycle.db was read while writing it, so what each column means is not established: values are reported as
stored, and Date Added is date_added read as Unix milliseconds, the unit seen on that earlier sample.
"""

__artifacts_v2__ = {
    "vivo_file_manager_recycle_bin": {
        "name": "vivo File Manager - Recycle Bin",
        "description": "Rows of the recycle_files table of fm_recycle.db in the .vivoFileRecycleBin folder of "
                       "shared storage: original path, name, size, date_added and recycle path, as stored",
        "author": "@prcharan592",
        "creation_date": "2026-12-16",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Not validated on a real fm_recycle.db. The columns read (_id, recycle_path, src_path, name, "
                 "type, date_added, file_size, is_dir) are those of an fm_recycle.db examined earlier on a "
                 "private sample; no vendor source is public. Their meaning is taken from their names and is "
                 "not established: Original Path is src_path, Name is name, Size is file_size, Is Directory "
                 "and Type are is_dir and type, and Recycle Path is recycle_path, all as stored. Date Added is "
                 "date_added read as Unix milliseconds in UTC, the unit seen on that earlier sample; Date Added "
                 "(as stored) is the stored value. A column missing from a version of the table reads blank. "
                 "Only fm_recycle.db directly in a .vivoFileRecycleBin folder is read. "
                 "The recycled files in the folder are not read, matched to rows or shown: matching rests on "
                 "the layout of recycle_path, which no populated bin read so far shows, and a file stored "
                 "under a new name would come out as one no row names. A row here does not say whether its "
                 "file is still in the folder; look at the folder named in the source files. "
                 "Android User is the <N> of the shared storage root the database is under (data/media/<N>, "
                 "mnt/runtime/<view>/emulated/<N>, mnt/pass_through/<N>/emulated/<N>, "
                 "mnt/user/<N>/emulated/<N>, storage/emulated/<N>), blank under none, as in a pull of /sdcard. "
                 "The copies of one database under several of those spellings (same user, same path below the "
                 "root) are read and a row they share is reported once. The source files are the databases "
                 "that gave rows, a rollback journal that was rolled back, and the folder each is in. "
                 "On a real extraction of a vivo phone the .vivoFileRecycleBin folder was "
                 "present under five spellings and held no file, and the file manager's own databases "
                 "(FileManagerDb.db, FileManagerRecord.db, HistoricRecords.db, MainItem.db, app_dir_name.db) "
                 "held no recycle table; they are not read here. The vivo gallery's own bin "
                 "(.vivoRecycleBin under com.vivo.gallery) is a different store and is not read.",
        "paths": ('*/.vivoFileRecycleBin/fm_recycle.db*',),
        "output_types": "standard",
        "artifact_icon": "trash-2",
    },
}

import datetime
import os
import re
import sqlite3
from collections import Counter

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.sqlite_journal import UnsoundDatabaseError, read_sqlite_with_rollback

DATABASE = 'fm_recycle.db'
TABLE = 'recycle_files'
BIN_FOLDER = '.vivoFileRecycleBin'
LABEL = 'vivo File Manager - Recycle Bin'

# The columns read, in this order. A column a version of the table lacks reads as NULL.
_COLUMNS = ('date_added', 'src_path', 'name', 'file_size', 'is_dir', 'type', 'recycle_path', '_id')

# The roots shared storage is seen under, with the Android user each names.
_STORAGE_ROOTS = (
    re.compile(r'(?:^|/)(?:user)?data/media/(\d+)/'),
    re.compile(r'(?:^|/)mnt/runtime/[^/]+/emulated/(\d+)/'),
    re.compile(r'(?:^|/)mnt/pass_through/\d+/emulated/(\d+)/'),
    re.compile(r'(?:^|/)mnt/user/\d+/emulated/(\d+)/'),
    re.compile(r'(?:^|/)storage/emulated/(\d+)/'),
)
_NO_TABLE = object()


def _slashes(path):
    return str(path).replace(os.sep, '/')


def _storage_place(path):
    """(Android user, path below the shared storage root); ('', path) when no known root is in the path."""
    path = _slashes(path)
    for pattern in _STORAGE_ROOTS:
        found = pattern.search(path)
        if found:
            return found.group(1), path[found.end():]
    return '', path


def _ms_to_utc(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value != value or value <= 0:
        return ''
    try:
        return (datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
                + datetime.timedelta(milliseconds=value))
    except (OverflowError, ValueError):
        return ''


def _stored(value):
    if value is None:
        return ''
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return value


def _error(ex):
    """A caught error for the run log, without the absolute path an OSError's text carries."""
    if isinstance(ex, OSError):
        return f'{type(ex).__name__}: {ex.strerror or "error"}'
    return f'{type(ex).__name__}: {ex}'


def _read_table(db):
    """The rows of recycle_files, or _NO_TABLE."""
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (TABLE,)).fetchone():
        return _NO_TABLE
    present = {row[1] for row in db.execute(f"PRAGMA table_info('{TABLE}')")}
    selected = ', '.join(f'"{name}"' if name in present else 'NULL' for name in _COLUMNS)
    # Ordered by the declared _id, not rowid: a WITHOUT ROWID table has no rowid column.
    order = ' ORDER BY "_id"' if '_id' in present else ''
    return db.execute(f'SELECT {selected} FROM "{TABLE}"{order}').fetchall()


def _rows_of(path, relative):
    """(rows of one database's recycle_files, the rolled-back journal or None), or None when not read."""
    label = f'{LABEL}: {relative}'
    try:
        rows, journal = read_sqlite_with_rollback(path, _read_table, label)
    except (UnsoundDatabaseError, sqlite3.Error, OSError) as ex:
        logfunc(f'{label} not read ({_error(ex)})')
        return None
    if rows is None:
        logfunc(f'{label} could not be opened as SQLite, not read')
        return None
    if rows is _NO_TABLE:
        logfunc(f'{label} has no {TABLE} table')
        return None
    return rows, journal


@artifact_processor
def vivo_file_manager_recycle_bin(context):
    data_headers = (('Date Added', 'datetime'), 'Android User', 'Original Path', 'Name', 'Size',
                    'Is Directory (as stored)', 'Type (as stored)', 'Recycle Path', 'Date Added (as stored)',
                    'Row ID')
    databases = []
    for path in unique_files(context):
        relative = _slashes(context.get_relative_path(path))
        parts = relative.split('/')
        if len(parts) >= 2 and parts[-1] == DATABASE and parts[-2] == BIN_FOLDER:
            databases.append((path, relative))

    # One key per database: (Android user, path below the shared storage root). The copies of one database under
    # different spellings share a key, and a row is reported as many times as the copy holding it most often
    # holds it, so a row the copies share appears once.
    emitted, data_list, sources = {}, [], []
    for path, relative in sorted(databases, key=lambda item: (_storage_place(item[1]), item[1])):
        result = _rows_of(path, relative)
        if result is None:
            continue
        rows, journal = result
        user, tail = _storage_place(relative)
        seen = emitted.setdefault((user, tail), Counter())
        own = Counter()
        gave = False
        for row in rows:
            value = repr(row)  # compared as the shared union_view_rows compares rows
            own[value] += 1
            if own[value] <= seen[value]:
                continue
            seen[value] += 1
            gave = True
            date_added, src_path, name, size, is_dir, kind, recycle_path, row_id = row
            data_list.append((_ms_to_utc(date_added), user, _stored(src_path), _stored(name), _stored(size),
                              _stored(is_dir), _stored(kind), _stored(recycle_path), _stored(date_added),
                              _stored(row_id)))
        if gave:
            sources.append(path)
            if journal:
                sources.append(journal)
            sources.append(os.path.dirname(path))

    return data_headers, data_list, '\n'.join(sources)
