__artifacts_v2__ = {
    "oplus_docs_recent": {
        "name": "OPPO Documents - Recent Documents",
        "description": "Rows of the recent_open_files table of file-recent.db of the OPPO document viewer "
                       "(andes.oplus.documentsreader): open and creation times, name, extension and path",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per row of recent_open_files in file-recent.db, as stored. File Opened and File "
                 "Created are file_open_time and file_create_time read as Unix time in UTC. ALEAPP infers the unit "
                 "from the magnitude. Zero and missing times are blank. Each Android user's "
                 "database adds its own rows, and a row two storage views of one database share is reported "
                 "once. The contributor saw these fields on a private sample. The time units and other "
                 "column meanings are inferred from the names and remain unverified. The parser skips "
                 "file-recycle.db (its recycle_files table held no row on the private sample) and "
                 "crash_collector_db.",
        "paths": ('*/andes.oplus.documentsreader/databases/file-recent.db*',),
        "output_types": "standard",
        "artifact_icon": "file-text"
    },
    "oplus_docs_operations": {
        "name": "OPPO Documents - File Operations",
        "description": "Rows of the file_operation table of oppo_office.db of the OPPO document viewer: "
                       "operation time, operation type as stored and file path",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per row of file_operation in oppo_office.db, as stored. Operation Time is "
                 "operation_time read as Unix time in UTC. ALEAPP infers the unit from the magnitude. "
                 "Zero and missing times are blank. Operation is operation_type as stored. Each Android user's "
                 "database adds its own rows, and a row two storage views of one database share is reported "
                 "once. The contributor saw open on every row of a private sample. Other values and the "
                 "time units remain unverified.",
        "paths": ('*/andes.oplus.documentsreader/databases/oppo_office.db*',),
        "output_types": "standard",
        "artifact_icon": "activity"
    },
    "oplus_docs_reading_positions": {
        "name": "OPPO Documents - Reading Positions",
        "description": "Rows of the file_open_info and word_open_info tables of oppo_office.db of the OPPO "
                       "document viewer: file name, page, scroll offset and open flag as stored",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Table names the source table. The parser reads page and scroll_y from file_open_info "
                 "and is_open and scroll_y from word_open_info in oppo_office.db. It reads each table on its "
                 "own, so a database without one of them still gives the other's rows. Neither table records "
                 "a time, so the artifact is not on the timeline. File is file_name as stored. Each Android "
                 "user's database adds its own rows, and a row two storage views of one database share is "
                 "reported once. The contributor saw full paths on a private sample. A table name alone "
                 "does not establish the document format.",
        "paths": ('*/andes.oplus.documentsreader/databases/oppo_office.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "book-open"
    },
}

import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, logfunc, null_absent_columns,
                               open_sqlite_db_readonly)


def _time(value, label):
    if value in (None, '', 0, '0'):
        return ''
    try:
        return convert_unix_ts_to_utc(value)
    except (TypeError, ValueError, OverflowError) as ex:
        logfunc(f'OPPO Documents - {label}: time not converted: {type(ex).__name__}')
        return ''


def _blank(values):
    return tuple('' if value is None else value for value in values)


def _read(context, database, table, query, label):
    """[(path, Android user, rows)] for each copy of database read; a table missing from a copy is logged."""
    found = []
    for path, user in user_files(context, database, keep_differing_views=True):
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        try:
            if not db.execute(f'PRAGMA table_info("{table}")').fetchone():
                logfunc(f'OPPO Documents - {label}: no {table} table in {context.get_relative_path(path)}')
                found.append((path, user, []))
                continue
            rows = db.execute(null_absent_columns(path, query)).fetchall()
        except sqlite3.Error as ex:
            logfunc(f'OPPO Documents - {label}: {context.get_relative_path(path)} not read: {type(ex).__name__}')
            continue
        finally:
            db.close()
        found.append((path, user, rows))
    return found


def _result(context, data_headers, file_rows):
    sources = [path for path, _ in file_rows]
    return data_headers, union_view_rows(context, file_rows), '\n'.join(dict.fromkeys(sources))


@artifact_processor
def oplus_docs_recent(context):
    label = 'Recent Documents'
    data_headers = (('File Opened', 'datetime'), ('File Created', 'datetime'), 'Android User', 'Display Name',
                    'Extension', 'File Path', 'Row ID')
    found = _read(context, 'file-recent.db', 'recent_open_files',
                  'SELECT file_open_time, file_create_time, _display_name, file_ext, file_path, _id '
                  'FROM recent_open_files ORDER BY file_open_time DESC', label)
    file_rows = [(path, [(_time(r[0], label), _time(r[1], label), user) + _blank(r[2:]) for r in rows])
                 for path, user, rows in found]
    return _result(context, data_headers, file_rows)


@artifact_processor
def oplus_docs_operations(context):
    label = 'File Operations'
    data_headers = (('Operation Time', 'datetime'), 'Android User', 'Operation (as stored)', 'File Path', 'Row ID')
    found = _read(context, 'oppo_office.db', 'file_operation',
                  'SELECT operation_time, operation_type, file_path, _id FROM file_operation '
                  'ORDER BY operation_time DESC', label)
    file_rows = [(path, [(_time(r[0], label), user) + _blank(r[1:]) for r in rows]) for path, user, rows in found]
    return _result(context, data_headers, file_rows)


@artifact_processor
def oplus_docs_reading_positions(context):
    label = 'Reading Positions'
    data_headers = ('Android User', 'Table', 'File', 'Page', 'Scroll Offset', 'Open (as stored)', 'Row ID')
    file_rows = []
    for table, columns in (('file_open_info', 'file_name, page, scroll_y, NULL, _id'),
                           ('word_open_info', 'file_name, NULL, scroll_y, is_open, _id')):
        query = f'SELECT {columns} FROM {table}'
        for path, user, rows in _read(context, 'oppo_office.db', table, query, label):
            file_rows.append((path, [(user, table) + _blank(r) for r in rows]))
    return _result(context, data_headers, file_rows)
