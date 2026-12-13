__artifacts_v2__ = {
    "coloros_fm_recent_files": {
        "name": "ColorOS File Manager - Recent Files",
        "description": "Rows of the recent_files table of internal_filemanager.db of com.coloros.filemanager: "
                       "last_modified, name, paths, size and type",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per row of recent_files in internal_filemanager.db, as stored. Last Modified is "
                 "last_modified read as Unix seconds in UTC; whether it is the file's modification time or the "
                 "time the app listed it is not established. Type is the stored number. Android User is the "
                 "user whose storage holds the database; the duplicate storage views of one database are read "
                 "once. No public image holds this package. Seen on a private sample, where last_modified held "
                 "ten digits on every row and Type held 4 or 16; the meaning of the columns is taken from their "
                 "names, no vendor source has been checked. "
                 "Besides internal_filemanager.db and interal_recycle.db (the Recycle Bin artifact), the "
                 "package keeps collect-privacy.db, the app's own log of the categories of data it collected "
                 "with a time and a count, which is not read because a row is not tied to anything the user "
                 "did; AdMobOfflineBufferedPings.db, advertising requests of an ad library, not read; and its "
                 "preferences, not examined.",
        "paths": ('*/com.coloros.filemanager/databases/internal_filemanager.db*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "coloros_fm_file_open_times": {
        "name": "ColorOS File Manager - File Open Times",
        "description": "Rows of the file_open_time table of internal_filemanager.db of com.coloros.filemanager: "
                       "file_path, file_open_time and file_create_time",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per row of file_open_time in internal_filemanager.db. File Opened and File Created "
                 "are file_open_time and file_create_time read as Unix milliseconds in UTC; what the app records "
                 "in them is taken from the column names. Android User is the user whose storage holds the "
                 "database; the duplicate storage views of one database are read once. Seen on a private "
                 "sample, where both columns held 13 digits on every row; no vendor source has been checked.",
        "paths": ('*/com.coloros.filemanager/databases/internal_filemanager.db*',),
        "output_types": "standard",
        "artifact_icon": "file",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "coloros_fm_search_history": {
        "name": "ColorOS File Manager - Search History",
        "description": "Rows of the search_history table of internal_filemanager.db of com.coloros.filemanager: "
                       "search_content, extend and search_time",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per row of search_history in internal_filemanager.db. Search Time is search_time "
                 "read as Unix milliseconds in UTC; Search Text and Extend are search_content and extend as "
                 "stored. Android User is the user whose storage holds the database; the duplicate storage "
                 "views of one database are read once. Seen on a private sample, with Extend empty, so Extend "
                 "is unverified.",
        "paths": ('*/com.coloros.filemanager/databases/internal_filemanager.db*',),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "coloros_fm_labels": {
        "name": "ColorOS File Manager - File Labels",
        "description": "Rows of the file_label table of internal_filemanager.db of com.coloros.filemanager, with "
                       "the file_label_mapping rows of each label",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "file_label of internal_filemanager.db left joined to file_label_mapping: one row per mapped "
                 "file, and one row for a label with none; when the database has no file_label_mapping table "
                 "the labels are read alone, with the mapping columns blank. Last Used, Pinned and Labelled are "
                 "last_used_time, pin_timestamp and the mapping's timestamp read as Unix milliseconds in UTC; 0 "
                 "is shown blank. Android User is the user whose storage holds the database; the duplicate "
                 "storage views of one database are read once. Seen on a private sample with Pinned blank and "
                 "file_label_mapping empty, so Labelled, File Path and the columns after it are unverified on "
                 "real data.",
        "paths": ('*/com.coloros.filemanager/databases/internal_filemanager.db*',),
        "output_types": "standard",
        "artifact_icon": "tag",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "coloros_fm_recycle_bin": {
        "name": "ColorOS File Manager - Recycle Bin",
        "description": "Rows of the files table of interal_recycle.db of com.coloros.filemanager: original path, "
                       "recycle path, sizes and times",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per row of the files table of interal_recycle.db (the app's own spelling), as "
                 "stored. Modified is date_modified read as Unix seconds in UTC; recycle_date is shown as "
                 "stored, since no row read held a value to establish its unit. Android User is the user whose "
                 "storage holds the database; the duplicate storage views of one database are read once. Seen "
                 "on a private sample, where the rows held only a recycle path and a modification time, so the "
                 "other columns are unverified on real data. The recycled files at Recycle Path are not read "
                 "here.",
        "paths": ('*/com.coloros.filemanager/databases/interal_recycle.db*',),
        "output_types": "standard",
        "artifact_icon": "trash-2",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
}

from scripts.artifacts.storagePathViews import user_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, does_table_exist_in_db,
                               get_sqlite_db_records, null_absent_columns)


def _blank(values):
    return tuple('' if value is None else value for value in values)


def _report(context, data_headers, database, query, build):
    """(headers, rows, paths that gave rows) over every user's copy of database: each row is build(user, row).

    query is the SQL text, or a function of the database path returning it."""
    rows, sources = [], []
    for path, user in user_files(context, database):
        sql = query(path) if callable(query) else query
        records = get_sqlite_db_records(path, null_absent_columns(path, sql))
        if records:
            sources.append(path)
            rows.extend(build(user, row) for row in records)
    return data_headers, rows, '\n'.join(sources)


@artifact_processor
def coloros_fm_recent_files(context):
    data_headers = (('Last Modified', 'datetime'), 'Android User', 'Display Name', 'Absolute Path', 'Relative Path',
                    'Another Name', 'Parent Date (as stored)', 'Size', 'Type (as stored)', 'Volume', 'Row ID')
    return _report(context, data_headers, 'internal_filemanager.db',
                   'SELECT last_modified, display_name, absolute_path, relative_path, another_name, '
                   'parent_date, size, type, volume_name, id FROM recent_files ORDER BY last_modified DESC',
                   lambda user, row: (convert_unix_ts_to_utc(row[0]) or '', user) + _blank(row[1:]))


@artifact_processor
def coloros_fm_file_open_times(context):
    data_headers = (('File Opened', 'datetime'), 'Android User', ('File Created', 'datetime'), 'File Path', 'Row ID')
    return _report(context, data_headers, 'internal_filemanager.db',
                   'SELECT file_open_time, file_create_time, file_path, _id FROM file_open_time '
                   'ORDER BY file_open_time DESC',
                   lambda user, row: (convert_unix_ts_to_utc(row[0]) or '', user,
                                      convert_unix_ts_to_utc(row[1]) or '') + _blank(row[2:]))


@artifact_processor
def coloros_fm_search_history(context):
    data_headers = (('Search Time', 'datetime'), 'Android User', 'Search Text', 'Extend', 'Row ID')
    return _report(context, data_headers, 'internal_filemanager.db',
                   'SELECT search_time, search_content, extend, _id FROM search_history '
                   'ORDER BY search_time DESC',
                   lambda user, row: (convert_unix_ts_to_utc(row[0]) or '', user) + _blank(row[1:]))


def _labels_query(path):
    if does_table_exist_in_db(path, 'file_label_mapping'):
        return ('SELECT l.last_used_time, l.pin_timestamp, m.timestamp, l.name, l.view_count, l.use_count, '
                'm.file_path, m.local_type, m.mime_type, m.visible, l._id FROM file_label l '
                'LEFT JOIN file_label_mapping m ON m.label_id = l._id ORDER BY l.last_used_time DESC')
    return ('SELECT last_used_time, pin_timestamp, NULL, name, view_count, use_count, NULL, NULL, NULL, NULL, _id '
            'FROM file_label ORDER BY last_used_time DESC')


@artifact_processor
def coloros_fm_labels(context):
    data_headers = (('Last Used', 'datetime'), 'Android User', ('Pinned', 'datetime'), ('Labelled', 'datetime'),
                    'Label', 'View Count', 'Use Count', 'File Path', 'File Type (as stored)', 'MIME Type',
                    'Visible (as stored)', 'Label Row ID')
    return _report(context, data_headers, 'internal_filemanager.db', _labels_query,
                   lambda user, row: (convert_unix_ts_to_utc(row[0]) or '', user, convert_unix_ts_to_utc(row[1]) or '',
                                      convert_unix_ts_to_utc(row[2]) or '') + _blank(row[3:]))


@artifact_processor
def coloros_fm_recycle_bin(context):
    data_headers = (('Modified', 'datetime'), 'Android User', 'Recycled (as stored)', 'Original Path',
                    'Display Name', 'Recycle Path', 'Size', 'MIME Type', 'Media Type (as stored)', 'Relative Path',
                    'Volume', 'Row ID')
    return _report(context, data_headers, 'interal_recycle.db',
                   'SELECT date_modified, recycle_date, origin_path, _display_name, recycle_path, _size, '
                   'mime_type, media_type, relative_path, volume_name, _id FROM files '
                   'ORDER BY date_modified DESC',
                   lambda user, row: (convert_unix_ts_to_utc(row[0]) or '', user) + _blank(row[1:]))
