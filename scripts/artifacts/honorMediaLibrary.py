__artifacts_v2__ = {
    "honorMediaLibrary": {
        "name": "HONOR - Media Library (Gallery)",
        "description": "Parses file metadata from the gallery_media table of HONOR's gallery databases",
        "author": "@bitpwny, @G33KF, Claude",
        "creation_date": "2026-06-20",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The Hash (as stored) column is the gallery_media.hash column reported unchanged; the "
                 "hashing algorithm is not recorded in the database and has not been established. "
                 "Recycled? shows 'Yes (flag = n)' for every non-zero recycleFlag value. The "
                 "observations behind that reading are not recorded here, and the meaning of the "
                 "individual non-zero values has not been "
                 "established. "
                 "The table is read from com.hihonor.medialibrary/databases/gallery.db and from "
                 "com.hihonor.photos/databases/medialibrary.db, gallery.db and gallery_data.db; each "
                 "database that holds gallery_media gives rows, and one without it gives none and no "
                 "error; a database goes to the source paths once it gave rows. The same file under /data/data and "
                 "/data/user/0 is read once. A column a "
                 "database lacks is reported empty. Timestamps are converted with the unit taken from "
                 "their magnitude; 0 is shown blank. Latitude and Longitude are blank where neither is a "
                 "position (NULL, 0 or NaN). Time Zone is time_zone of the JSON in expand, blank where "
                 "expand is not a JSON object. Source DB is the database a row was read from. Seen on a private sample, where the gallery was "
                 "com.hihonor.photos, the table with rows was in medialibrary.db, gallery.db and "
                 "gallery_data.db held it empty, and most rows stored both coordinates as 0. No public "
                 "test image holds an HONOR gallery. Not reported: t_geo_knowledge, face, the "
                 "image_classify_info, image_collection, video_highlight_info and ai_sync tables, and "
                 "garbage_album.",
        "paths": ('*/com.hihonor.medialibrary/databases/gallery.db*',
                  '*/com.hihonor.photos/databases/medialibrary.db*',
                  '*/com.hihonor.photos/databases/gallery.db*',
                  '*/com.hihonor.photos/databases/gallery_data.db*'),
        "output_types": "standard",
        "artifact_icon": "file"
    },
    "honor_gallery_interactions": {
        "name": "HONOR - Gallery Photo Interactions",
        "description": "Per-photo counters stored by the HONOR gallery: visits, edits, shares, zooms, last visit",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-04",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The browser_behaviour_daily and browser_behaviour_collect tables as stored, one row per "
                 "table row, the table named in Counter Table; what separates the two tables is not "
                 "established. Read from the same databases as HONOR - Media Library (Gallery); a "
                 "database without either table gives no rows, and a database goes to the source paths once it gave "
                 "rows. Last Visit is last_visit_time read as Unix "
                 "milliseconds, UTC, 0 shown blank. Visit Time (as stored) is visit_time, unit not "
                 "established. Frequent Visits (as stored) is visit_count_offen and Favourite (as stored) "
                 "is is_favourite; Edits and Shares are edit_count and share_count as stored. Path and Hash (as stored) are as the counter table stores them; the "
                 "hash is a field available for comparison with gallery_media.hash when both values are present. The counters are "
                 "what the gallery stored; they are not a count of views made outside the gallery. A "
                 "column a database lacks is reported empty. Source File is the database a row was read from. "
                 "Seen on a private sample: both tables held rows, last_visit_time held 13-digit values, "
                 "and edit_count and share_count were 0 on every row. No public test image holds an HONOR gallery. Not "
                 "reported: browser_behaviour_tag_collect and visionAnalyse.db.",
        "paths": ('*/com.hihonor.medialibrary/databases/gallery.db*',
                  '*/com.hihonor.photos/databases/medialibrary.db*',
                  '*/com.hihonor.photos/databases/gallery.db*',
                  '*/com.hihonor.photos/databases/gallery_data.db*'),
        "output_types": "standard",
        "artifact_icon": "eye"
    }
}

import json
import math
import os

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (
    artifact_processor,
    does_table_exist_in_db,
    get_sqlite_db_records,
    convert_unix_ts_to_utc,
    null_absent_columns
)

GALLERY_DATABASES = ('gallery.db', 'medialibrary.db', 'gallery_data.db')


def gallery_databases(context):
    """Each gallery database found, with duplicate storage views collapsed."""
    return [str(path) for path in unique_files(context) if os.path.basename(str(path)) in GALLERY_DATABASES]


def to_utc(value, scale=None):
    """value as UTC (divided by scale, else the unit taken from its magnitude); '' for 0 or NULL."""
    if not value:
        return ''
    return convert_unix_ts_to_utc(int(value) / scale if scale else int(value))


def no_position(value):
    try:
        number = float(value or 0)
    except (TypeError, ValueError):
        return False
    return number == 0 or math.isnan(number)


def time_zone(expand):
    try:
        value = json.loads(expand).get('time_zone') if expand else None
    except (TypeError, ValueError, AttributeError):
        return ''
    return '' if value is None else value


@artifact_processor
def honorMediaLibrary(context):
    data_list = []
    source_paths = []

    query = '''
    SELECT
        date_added                              AS added_timestamp,
        date_modified                           AS modified_timestamp,
        datetaken                               AS taken_timestamp,
        _data                                   AS path,
        title                                   AS title,
        _display_name                           AS display_name,
        _size                                   AS file_size,
        latitude                                AS latitude,
        longitude                               AS longitude,
        expand                                  AS expand,
        bucket_display_name                     AS bucket_display_name,
        NULLIF(duration, 0)                     AS duration,
        resolution                              AS resolution,
        hash                                    AS file_hash,
        CASE
            -- recycleFlag: all values other than 0 treated as recycled; see the artifact notes
            WHEN recycleFlag = 0 THEN NULL
            ELSE 'Yes (flag = ' || recycleFlag || ')'
        END                                     AS recycled,
        NULLIF(recycledTime, 0)                 AS recycled_timestamp,
        sourcePath                              AS source_file_path,
        sourceFileName                          AS source_file_name
    FROM gallery_media
    '''

    for source_path in gallery_databases(context):
        if not does_table_exist_in_db(source_path, 'gallery_media'):
            continue
        database = context.get_relative_path(source_path)
        before = len(data_list)
        records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query))
        for record in records:
            no_place = no_position(record[7]) and no_position(record[8])
            data_list.append((
                to_utc(record[0]),                  #added_timestamp
                to_utc(record[1]),                  #modified_timestamp
                to_utc(record[2]),                  #taken_timestamp
                record[3],                          #path
                record[4],                          #title
                record[5],                          #display_name
                record[6],                          #file_size
                '' if no_place else record[7],      #latitude
                '' if no_place else record[8],      #longitude
                time_zone(record[9]),               #time_zone
                record[10],                         #bucket_display_name
                record[11],                         #duration
                record[12],                         #resolution
                record[13],                         #file_hash
                record[14],                         #recycled
                to_utc(record[15]),                 #recycled_timestamp
                record[16],                         #source_file_path
                record[17],                         #source_file_name
                database,
            ))
        if len(data_list) > before:
            source_paths.append(source_path)

    data_headers = (
        ('Added Timestamp', 'datetime'),
        ('Modified Timestamp', 'datetime'),
        ('Taken Timestamp', 'datetime'),
        'Path',
        'Title',
        'Display Name',
        'File Size',
        'Latitude',
        'Longitude',
        'Time Zone',
        'Bucket Display Name',
        'Duration',
        'Resolution',
        'Hash (as stored)',
        'Recycled?',
        ('Recycled Timestamp', 'datetime'),
        'Source File Path',
        'Source File Name',
        'Source DB',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def honor_gallery_interactions(context):
    data_list = []
    source_paths = []

    query = '''
    SELECT last_visit_time, _data, visit_count, visit_time, zoom_big_count, edit_count, share_count,
        visit_count_offen, is_favourite, hash
    FROM {table}
    '''

    for source_path in gallery_databases(context):
        tables = [table for table in ('browser_behaviour_daily', 'browser_behaviour_collect')
                  if does_table_exist_in_db(source_path, table)]
        if not tables:
            continue
        database = context.get_relative_path(source_path)
        before = len(data_list)
        for table in tables:
            records = get_sqlite_db_records(source_path, null_absent_columns(source_path, query.format(table=table)))
            for record in records:
                data_list.append((to_utc(record[0], 1000),) + tuple(record[1:10]) + (table, database))
        if len(data_list) > before:
            source_paths.append(source_path)

    data_headers = (
        ('Last Visit', 'datetime'),
        'Path',
        'Visits',
        'Visit Time (as stored)',
        'Zooms',
        'Edits (as stored)',
        'Shares (as stored)',
        'Frequent Visits (as stored)',
        'Favourite (as stored)',
        'Hash (as stored)',
        'Counter Table',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(source_paths)
