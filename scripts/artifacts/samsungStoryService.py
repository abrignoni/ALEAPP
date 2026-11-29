__artifacts_v2__ = {
    "samsungStoryServiceInfo": {
        "name": "Samsung Story Service - Media Info",
        "description": "Media entries indexed by the Samsung story service (dme.db, info "
                       "table): taken/added times, file path, coordinates (blank when NULL or "
                       "0,0), the stored place name, scene name and face count columns, the "
                       "is_delete value and the moment_id each entry carries.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Reference: Cellebrite Location Booklet 2025."
                 " When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.samsung.storyservice/databases/dme.db*',),
        "output_types": "all",
        "artifact_icon": "image",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.storyservice | 0 rows",
            "galaxys10_a10": "Android 10 | com.samsung.storyservice | 32 rows",
            "samsunga53_a14": "Android 14 | com.samsung.storyservice | 2 rows",
            "samsungs20_a13": "Android 13 | com.samsung.storyservice | 16 rows",
            "sharon_a14": "Android 14 | com.samsung.storyservice | 1435 rows",
        },
    },
    "samsungStoryServiceMoments": {
        "name": "Samsung Story Service - Moments",
        "description": "Moments grouped by the Samsung story service (dme.db, moment "
                       "table): the time range each moment covers, the creation_time column, "
                       "title, media count and recorded place information.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Creation Time was empty on all 73 rows of sharon_a14, samsungs20_a13, samsunga53_a14 "
                 "and galaxys10_a10. When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.samsung.storyservice/databases/dme.db*',),
        "output_types": "standard",
        "artifact_icon": "book-open",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.storyservice | 0 rows",
            "galaxys10_a10": "Android 10 | com.samsung.storyservice | 6 rows",
            "samsunga53_a14": "Android 14 | com.samsung.storyservice | 1 row",
            "samsungs20_a13": "Android 13 | com.samsung.storyservice | 4 rows",
            "sharon_a14": "Android 14 | com.samsung.storyservice | 62 rows",
        },
    },
}


import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, null_absent_columns, \
    convert_unix_ts_to_utc, logfunc


def _ts(value):
    if not value:
        return ''
    return convert_unix_ts_to_utc(value)


def _coord_pair(latitude, longitude):
    '''Blank the unset coordinate pair (NULL, or 0/0).'''
    if latitude is None or longitude is None:
        return '', ''
    if latitude == 0 and longitude == 0:
        return '', ''
    return latitude, longitude


@artifact_processor
def samsungStoryServiceInfo(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('dme.db')]:
        copy_rows = []
        try:
            db_records = get_sqlite_db_records(file_found, null_absent_columns(file_found, '''
                SELECT datetaken, date_added, title, _data, media_type, latitude, longitude,
                       country_name, locality, poi_name, poi_city, street_name, scene_names,
                       face_count, is_delete, moment_id
                FROM info
                ORDER BY datetaken DESC
            '''))

            for row in db_records:
                latitude, longitude = _coord_pair(row[5], row[6])
                copy_rows.append((
                    _ts(row[0]),
                    _ts(row[1]),
                    row[2],
                    row[3],
                    row[4],
                    latitude,
                    longitude,
                    row[7],
                    row[8],
                    row[9],
                    row[10],
                    row[11],
                    row[12],
                    row[13],
                    row[14],
                    row[15],
                ))
        except sqlite3.Error as ex:
            logfunc(f'samsungStoryServiceInfo: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('Date Taken', 'datetime'),
        ('Date Added', 'datetime'),
        'Title',
        'Path',
        'Media Type',
        'Latitude',
        'Longitude',
        'Country',
        'Locality',
        'POI Name',
        'POI City',
        'Street Name',
        'Scene Names',
        'Face Count',
        'Is Delete',
        'Moment ID',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def samsungStoryServiceMoments(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('dme.db')]:
        copy_rows = []
        try:
            db_records = get_sqlite_db_records(file_found, null_absent_columns(file_found, '''
                SELECT start_time, end_time, creation_time, title, media_count, country_name,
                       location, poi_info, street_name_info, type, story_id, moment_id
                FROM moment
                ORDER BY start_time DESC
            '''))

            for row in db_records:
                copy_rows.append((
                    _ts(row[0]),
                    _ts(row[1]),
                    _ts(row[2]),
                    row[3],
                    row[4],
                    row[5],
                    row[6],
                    row[7],
                    row[8],
                    row[9],
                    row[10],
                    row[11],
                ))
        except sqlite3.Error as ex:
            logfunc(f'samsungStoryServiceMoments: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('Start Time', 'datetime'),
        ('End Time', 'datetime'),
        ('Creation Time', 'datetime'),
        'Title',
        'Media Count',
        'Country',
        'Location',
        'POI Info',
        'Street Name Info',
        'Type',
        'Story ID',
        'Moment ID',
    )
    return data_headers, data_list, '\n'.join(sources)
