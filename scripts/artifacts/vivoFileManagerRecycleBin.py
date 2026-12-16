"""The recycle bin of the vivo file manager (com.android.filemanager on vivo phones).

The bin is a folder named .vivoFileRecycleBin at the top of shared storage, holding the recycled files and a
SQLite database, fm_recycle.db, whose recycle_files table lists them. The database is read with
scripts/sqlite_journal.py, so a hot rollback journal is handled the shared way.

Shared storage is seen under several spellings in one extraction (data/media/<N>, mnt/runtime/<view>/emulated/<N>,
mnt/pass_through/<N>/emulated/<N>, mnt/user/<N>/emulated/<N>, storage/emulated/<N>). storagePathViews only
collapses app data directories, so each path is mapped here to (Android user, path below the storage root) and
the rows of the copies of one database are joined with storagePathViews.union_view_rows: a row the copies share
is reported once.

No vendor source for the table is public; the file manager is closed source. The column names come from an
fm_recycle.db the author examined earlier on a private sample, which is not available for this module. No real
fm_recycle.db was read while writing it, so what each column means is not established: values are reported as
stored, and Date Added is date_added read as Unix milliseconds, the unit seen on that earlier sample.
"""

__artifacts_v2__ = {
    "vivo_file_manager_recycle_bin": {
        "name": "vivo File Manager - Recycle Bin",
        "description": "Rows of the recycle_files table of fm_recycle.db in the .vivoFileRecycleBin folder of "
                       "shared storage (original path, name, size, date_added and recycle path), with the "
                       "recycled file shown as media when the extraction holds it, and a row for each other "
                       "file in that folder",
        "author": "@prcharan592",
        "creation_date": "2026-12-16",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Not validated on a real fm_recycle.db. The columns read (_id, recycle_path, src_path, name, "
                 "type, date_added, file_size, is_dir) are those of an fm_recycle.db examined earlier on a "
                 "private sample; no vendor source is public. Their meaning is taken from their names and is "
                 "not established: Original Path is src_path, Name is name, Size is file_size, Is Directory "
                 "and Type are is_dir and type, all as stored. Date Added is date_added read as Unix "
                 "milliseconds in UTC, the unit seen on that earlier sample; Date Added (as stored) is the "
                 "stored value. A column missing from a version of the table reads blank. "
                 "Media is the file at Recycle Path when the extraction holds it, matched by its path below "
                 "the shared storage root of the same Android user, and read by its content, not its name. "
                 "A file in the .vivoFileRecycleBin folder that no row names gets a row of its own, with "
                 "In fm_recycle.db 'No', Media, Android User, and its path in the extraction as Recycle Path; a "
                 "file inside a recycled folder that a row names gets none. "
                 "Android User is the <N> of the shared storage root (data/media/<N>, "
                 "mnt/runtime/<view>/emulated/<N>, mnt/pass_through/<N>/emulated/<N>, "
                 "mnt/user/<N>/emulated/<N>, storage/emulated/<N>), blank under none, as in a pull of /sdcard. "
                 "The copies of one database under several of those spellings are read and a row they share "
                 "is reported once. On a real extraction of a vivo phone the .vivoFileRecycleBin folder was "
                 "present under five spellings and held no file, and the file manager's own databases "
                 "(FileManagerDb.db, FileManagerRecord.db, HistoricRecords.db, MainItem.db, app_dir_name.db) "
                 "held no recycle table; they are not read here. The vivo gallery's own bin "
                 "(.vivoRecycleBin under com.vivo.gallery) is a different store and is not read.",
        "paths": ('*/.vivoFileRecycleBin/*',),
        "output_types": "standard",
        "artifact_icon": "trash-2",
    },
}

import datetime
import os
import re
import sqlite3
from types import SimpleNamespace

from scripts.artifacts.storagePathViews import union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc
from scripts.sqlite_journal import UnsoundDatabaseError, read_sqlite_with_rollback

DATABASE = 'fm_recycle.db'
TABLE = 'recycle_files'
BIN_FOLDER = '.vivoFileRecycleBin'
LABEL = 'vivo File Manager - Recycle Bin'

# The columns read, in this order. A column a version of the table lacks reads as NULL.
_COLUMNS = ('date_added', 'src_path', 'name', 'file_size', 'is_dir', 'type', 'recycle_path', '_id')
_RECYCLE_PATH = _COLUMNS.index('recycle_path')

# The roots shared storage is seen under, with the Android user each names.
_STORAGE_ROOTS = (
    re.compile(r'(?:^|/)(?:user)?data/media/(\d+)/'),
    re.compile(r'(?:^|/)mnt/runtime/[^/]+/emulated/(\d+)/'),
    re.compile(r'(?:^|/)mnt/pass_through/\d+/emulated/(\d+)/'),
    re.compile(r'(?:^|/)mnt/user/\d+/emulated/(\d+)/'),
    re.compile(r'(?:^|/)storage/emulated/(\d+)/'),
)
_SDCARD = '/sdcard/'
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
    if not db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (TABLE,)).fetchone():
        return _NO_TABLE
    present = {row[1] for row in db.execute(f"PRAGMA table_info('{TABLE}')")}
    selected = ', '.join(f'"{name}"' if name in present else 'NULL' for name in _COLUMNS)
    return db.execute(f'SELECT {selected} FROM "{TABLE}" ORDER BY rowid').fetchall()


def _rows_of(path, relative):
    """The recycle_files rows of one database, or None when it is not read or has no such table."""
    label = f'{LABEL}: {relative}'
    try:
        rows, _journal = read_sqlite_with_rollback(path, _read_table, label)
    except (UnsoundDatabaseError, sqlite3.Error, OSError) as ex:
        logfunc(f'{label} not read ({_error(ex)})')
        return None
    if rows is None:
        logfunc(f'{label} could not be opened as SQLite, not read')
        return None
    if rows is _NO_TABLE:
        logfunc(f'{label} has no {TABLE} table')
        return None
    return rows


def _place_key(user, tail):
    return f'shared storage {user}/{tail}'


def _recycled_place(recycle_path):
    """The (Android user or '', path below the storage root) a stored recycle path names, or None."""
    recycle_path = _stored(recycle_path)
    if not isinstance(recycle_path, str) or not recycle_path:
        return None
    user, tail = _storage_place(recycle_path)
    if not user and recycle_path.startswith(_SDCARD):
        tail = recycle_path[len(_SDCARD):]
    return user, tail


@artifact_processor
def vivo_file_manager_recycle_bin(context):
    data_headers = (('Date Added', 'datetime'), ('Media', 'media'), 'Android User', 'Original Path', 'Name',
                    'Size', 'Is Directory (as stored)', 'Type (as stored)', 'Recycle Path',
                    'Date Added (as stored)', 'Row ID', 'In fm_recycle.db')
    files = unique_files(context)
    databases, bin_files = [], {}
    for path in files:
        relative = _slashes(context.get_relative_path(path))
        if f'/{BIN_FOLDER}/' not in f'/{relative}':
            continue
        name = relative.rsplit('/', 1)[-1]
        if name == DATABASE:
            databases.append((path, relative))
        elif not name.startswith(f'{DATABASE}-') and os.path.isfile(path):
            bin_files.setdefault(_storage_place(relative), []).append(path)

    # The copies of one database under different shared storage spellings share one key, so
    # union_view_rows reports a row they share once. The path rides at the end of each row and is ignored.
    keyed = SimpleNamespace(get_relative_path=lambda path: _place_key(*_storage_place(
        context.get_relative_path(path))))
    file_rows, sources = [], []
    for path, relative in databases:
        sources.append(path)
        rows = _rows_of(path, relative)
        if rows is not None:
            file_rows.append((path, [tuple(row) + (path,) for row in rows]))
    kept = union_view_rows(keyed, file_rows, ignore=(len(_COLUMNS),))

    data_list, named, media_sources = [], set(), []
    for row in kept:
        values, path = row[:-1], row[-1]
        user = _storage_place(context.get_relative_path(path))[0]
        place = _recycled_place(values[_RECYCLE_PATH])
        media = ''
        if place is not None:
            if not place[0]:
                place = (user, place[1])
            named.add(place)
            for candidate in bin_files.get(place, ()):
                media = check_in_media(candidate, place[1].rsplit('/', 1)[-1]) or ''
                if media:
                    media_sources.append(candidate)
                    break
        date_added, src_path, name, size, is_dir, kind, recycle_path, row_id = values
        data_list.append((_ms_to_utc(date_added), media, user, _stored(src_path), _stored(name), _stored(size),
                          _stored(is_dir), _stored(kind), _stored(recycle_path), _stored(date_added),
                          _stored(row_id), 'Yes'))

    for place in sorted(set(bin_files) - named):
        user, tail = place
        if any(tail.startswith(f'{other}/') for other_user, other in named if other_user == user):
            continue  # inside a recycled folder a row names
        media = ''
        for candidate in bin_files[place]:
            media = check_in_media(candidate, tail.rsplit('/', 1)[-1]) or ''
            if media:
                media_sources.append(candidate)
                break
        shown = _slashes(context.get_relative_path(bin_files[place][0]))
        data_list.append(('', media, user, '', '', '', '', '', shown, '', '', 'No'))

    return data_headers, data_list, '\n'.join(sources + media_sources)
