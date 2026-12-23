__artifacts_v2__ = {
    "fbg_master": {
        "name": "Files By Google - Files Master",
        "description": "The Files by Google app's index of the files on the phone, with the "
                       "taken time, location, camera model and SHA-256 the app stored for a file",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex, Claude",
        "creation_date": "2021-01-18",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per file in files_master_table, the app's index of the files on the "
                 "phone, with six columns of files_metadata_table for it. A file in the index need "
                 "not still be on the phone. Taken Time is taken_date_ms, read as Unix "
                 "milliseconds and shown in UTC, and it can be hours off. The app's code (version "
                 "code 1508395) reads the photo's EXIF DateTime. It applies the photo's OffsetTime "
                 "when that is recorded and is not zero, and otherwise reads the time in the time "
                 "zone the phone had when the app read the file. Of the 351 photos with a taken "
                 "time on kevin_pocox7_a15 and dragna_pixel9a_a16, 306 equalled the EXIF time less "
                 "the photo's recorded offset. The other 45 record a zero offset or none, and "
                 "their Taken Time was 4 or 5 hours later than the EXIF time. Check the photo "
                 "itself. Latitude, Longitude and Address are the app's stored values for the "
                 "file; how the app makes the address was not established. A stored 0, 0 is left "
                 "blank. The map output labels each point with Date Modified, not Taken Time. "
                 "SHA-256 is file_hash, which the app stores for some files only: it equalled the "
                 "SHA-256 of the file's bytes on all 55 files compared from those two images. The "
                 "metadata table has no address column on the older app versions of hickman_a13, "
                 "pixel3_a11, pixel3_a12 and russell_pixel6a_a13. Media Type (as stored) holds "
                 "media_type; no meaning for its values is asserted. Root Path is read from each "
                 "file entry, and Android User is the user whose app data holds the database.",
        "paths": ('*/com.google.android.apps.nbu.files/databases/files_master_database*',),
        "output_types": "all",
        "artifact_icon": "file",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.nbu.files vc 1508395 | 434 rows",
            "hickman_a13": "Android 13 | com.google.android.apps.nbu.files | 171 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.nbu.files vc 2027683 | 508 rows",
            "russell_a14": "Android 14 | com.google.android.apps.nbu.files vc 972871 | 359 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.apps.nbu.files vc 1923535 | 125 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.nbu.files vc 1849879 | 71 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.nbu.files vc 695143 | 228 rows",
            "pixel3_a12": "Android 12 | com.google.android.apps.nbu.files vc 380423 | 93 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.nbu.files vc 492527 | 95 rows",
            "pixel3_a11": "Android 11 | com.google.android.apps.nbu.files | 2 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.nbu.files vc 1107071 | 8 rows",
        },
    },
    "fbg_file_opens": {
        "name": "Files By Google - File Opens",
        "description": "Files the Files by Google app recorded as opened, with the time of each "
                       "opening",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per record of file_open_info_table, joined to the app's file index for "
                 "the file's name and path. Opened is file_open_time_stamp_ms, read as Unix "
                 "milliseconds and shown in UTC. The app's own code calls the newest of them for a "
                 "file its latest file open timestamp. What action writes a record, and whether it "
                 "covers files opened in another app, was not established. A file opened several "
                 "times has a row for each time. On kevin_pocox7_a15, 18 of the 43 records came "
                 "less than two seconds after the record of another file, so a record does not "
                 "show that the file was looked at for any length of time. The table is absent on "
                 "pixel3_a11.",
        "paths": ('*/com.google.android.apps.nbu.files/databases/files_master_database*',),
        "output_types": "standard",
        "artifact_icon": "eye",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.nbu.files vc 1508395 | 43 rows",
            "hickman_a13": "Android 13 | com.google.android.apps.nbu.files | 1 row",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.nbu.files vc 2027683 | 25 rows",
            "russell_a14": "Android 14 | com.google.android.apps.nbu.files vc 972871 | 5 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.apps.nbu.files vc 1923535 | 3 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.nbu.files vc 1849879 | 2 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.nbu.files vc 695143 | 4 rows",
            "pixel3_a12": "Android 12 | com.google.android.apps.nbu.files vc 380423 | 3 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.nbu.files vc 492527 | 1 row",
            "pixel3_a11": "Android 11 | com.google.android.apps.nbu.files | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.nbu.files | 1 row",
        },
    },
    "fbg_text_and_labels": {
        "name": "Files By Google - Text and Labels Read From Files",
        "description": "Text the Files by Google app read from pictures and documents, and its "
                       "labels for what pictures show",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per file for which the app stored text it read from a picture or "
                 "document (files_content_table) or a label for what a picture shows "
                 "(file_label_table). Text joins the pieces stored for the file in the order they "
                 "are stored, one per line, which is not always the reading order. Text and labels "
                 "come from text recognition and image labelling and can be wrong; the number "
                 "after each label is the stored confidence, rounded to two decimals. Date "
                 "Modified is the file's, not the time it was read. Neither table has a time "
                 "column. pixel7a_a14 holds labels and no text. Language is recognized_language, a "
                 "column pixel7a_a14 and russell_a14 do not have. Both tables are absent on the "
                 "older app versions of hickman_a13, pixel3_a11, pixel3_a12 and "
                 "russell_pixel6a_a13.",
        "paths": ('*/com.google.android.apps.nbu.files/databases/files_master_database*',),
        "multiline_columns": ["Text"],
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.nbu.files vc 1508395 | 293 rows",
            "hickman_a13": "Android 13 | com.google.android.apps.nbu.files | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.nbu.files vc 2027683 | 173 rows",
            "russell_a14": "Android 14 | com.google.android.apps.nbu.files vc 972871 | 177 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.apps.nbu.files vc 1923535 | 67 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.nbu.files vc 1849879 | 13 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.nbu.files vc 695143 | 97 rows",
            "pixel3_a12": "Android 12 | com.google.android.apps.nbu.files vc 380423 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.nbu.files vc 492527 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.apps.nbu.files | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.nbu.files | 3 rows",
        },
    },
    "fbg_searchhistory": {
        "name": "Files By Google - Search History",
        "description": "Searches made in the Files by Google app",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2021-01-18",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per row of the search_history_content table. Timestamp is read as Unix "
                 "milliseconds and shown in UTC. Android User is the user whose app data holds the "
                 "database.",
        "paths": ('*/com.google.android.apps.nbu.files/databases/search_history_database*',),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.nbu.files vc 1508395 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.apps.nbu.files | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.nbu.files vc 2027683 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.apps.nbu.files vc 972871 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.apps.nbu.files vc 1923535 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.nbu.files vc 1849879 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.nbu.files vc 695143 | 0 rows",
            "pixel3_a12": "Android 12 | com.google.android.apps.nbu.files vc 380423 | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.nbu.files vc 492527 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.apps.nbu.files | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.nbu.files | 0 rows",
        },
    },
}

from contextlib import closing

from scripts.artifacts.storagePathViews import user_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, open_sqlite_db_readonly

MASTER_DATABASE = 'files_master_database'
METADATA_COLUMNS = ('taken_date_ms', 'latitude', 'longitude', 'address', 'device_description', 'file_hash')


def _ms(value):
    try:
        return convert_unix_ts_to_utc(int(value) / 1000) if value else ''
    except (TypeError, ValueError, OverflowError):
        return ''


def _columns(database, table):
    return {row[1] for row in database.execute(f'PRAGMA table_info({table})')}


def _databases(context, name):
    """(path, Android user, open connection) of each user's database that can be opened."""
    for path, user in user_files(context, name):
        database = open_sqlite_db_readonly(path)
        if database is None:
            continue
        with closing(database):
            yield path, user, database


@artifact_processor
def fbg_master(context):
    data_list = []
    sources = []
    for path, user, database in _databases(context, MASTER_DATABASE):
        sources.append(path)
        present = _columns(database, 'files_metadata_table')
        metadata = ', '.join(f'meta.{name}' if name in present else f'NULL AS {name}'
                             for name in METADATA_COLUMNS)
        join = 'LEFT JOIN files_metadata_table meta ON meta.file_id = files.id' if present else ''
        for row in database.execute(f'''
                SELECT files.file_date_modified_ms, files.root_path, files.root_relative_file_path,
                       files.file_name, files.size, files.mime_type, files.media_type, files.uri,
                       files.is_hidden, files.title, files.parent_folder_name, {metadata}
                FROM files_master_table files {join}
                ORDER BY files.rowid'''):
            taken, latitude, longitude, address, camera, file_hash = row[11:]
            if latitude is None or longitude is None or (latitude, longitude) == (0, 0):
                latitude = longitude = ''
            data_list.append((
                _ms(row[0]), _ms(taken), *row[1:8], 'Yes' if row[8] == 1 else '', row[9], row[10],
                latitude, longitude, (address or '').strip(), camera or '', file_hash or '', user))
    data_headers = (
        ('Date Modified', 'datetime'), ('Taken Time', 'datetime'), 'Root Path', 'Root Relative Path',
        'File Name', 'Size', 'Mime Type', 'Media Type (as stored)', 'URI', 'Hidden', 'Title',
        'Parent Folder', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Address', 'Camera',
        ('SHA-256', 'hash'), 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def fbg_file_opens(context):
    data_list = []
    sources = []
    for path, user, database in _databases(context, MASTER_DATABASE):
        if not _columns(database, 'file_open_info_table'):
            continue
        sources.append(path)
        for row in database.execute('''
                SELECT opens.file_open_time_stamp_ms, files.file_name, files.root_path,
                       files.root_relative_file_path, files.mime_type, files.size,
                       files.file_date_modified_ms
                FROM file_open_info_table opens
                LEFT JOIN files_master_table files ON files.id = opens.file_id
                ORDER BY opens.file_open_time_stamp_ms'''):
            data_list.append((_ms(row[0]), _ms(row[6]), *row[1:6], user))
    data_headers = (
        ('Opened', 'datetime'), ('Date Modified', 'datetime'), 'File Name', 'Root Path',
        'Root Relative Path', 'Mime Type', 'Size', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def fbg_text_and_labels(context):
    data_list = []
    sources = []
    for path, user, database in _databases(context, MASTER_DATABASE):
        texts = {}
        labels = {}
        columns = _columns(database, 'files_content_table')
        if columns:
            language = 'recognized_language' if 'recognized_language' in columns else 'NULL'
            for file_id, content, spoken in database.execute(
                    f'SELECT file_id, content, {language} FROM files_content_table ORDER BY rowid'):
                texts.setdefault(file_id, []).append((content, spoken))
        if _columns(database, 'file_label_table'):
            for file_id, label, confidence in database.execute(
                    'SELECT file_id, label, confidence FROM file_label_table ORDER BY confidence DESC'):
                labels.setdefault(file_id, []).append(f'{label} ({confidence:.2f})')
        if not texts and not labels:
            continue
        sources.append(path)
        files = {row[0]: row[1:] for row in database.execute(
            'SELECT id, file_date_modified_ms, file_name, root_path, root_relative_file_path, mime_type '
            'FROM files_master_table')}
        for file_id in sorted(texts.keys() | labels.keys()):
            modified, *details = files.get(file_id, (None, '', '', '', ''))
            pieces = texts.get(file_id, [])
            data_list.append((
                _ms(modified), *details, '\n'.join(content for content, _ in pieces),
                ', '.join(sorted({spoken for _, spoken in pieces if spoken})),
                ', '.join(labels.get(file_id, [])), user))
    data_headers = (
        ('Date Modified', 'datetime'), 'File Name', 'Root Path', 'Root Relative Path', 'Mime Type',
        'Text', 'Language', 'Labels', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def fbg_searchhistory(context):
    data_list = []
    sources = []
    for path, user, database in _databases(context, 'search_history_database'):
        sources.append(path)
        data_list.extend((_ms(timestamp), term, user) for timestamp, term in database.execute(
            'SELECT timestamp, searched_term FROM search_history_content'))
    data_headers = (('Timestamp', 'datetime'), 'Search Term', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
