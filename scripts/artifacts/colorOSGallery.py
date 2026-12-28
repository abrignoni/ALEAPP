__artifacts_v2__ = {
    "coloros_gallery_media": {
        "name": "ColorOS Gallery - Media",
        "description": "The ColorOS gallery's own index of photos and videos (com.coloros.gallery3d), with its "
                       "recycle bin columns and each item's original path",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of local_media in gallery.db, as stored. Date Taken and "
                 "Recycled are datetaken and date_recycled read as Unix milliseconds in UTC, Date Added and "
                 "Date Modified are date_added and date_modified read as Unix seconds. Zero is blank. "
                 "Original Path is _original_data as stored. Coordinates are blank for a missing or invalid pair and for "
                 "0,0. A single zero is valid. Each "
                 "Android user's gallery.db is read. Copies of one database under several storage views give "
                 "their shared rows once, and Sources lists the databases that supplied rows. gallery.db "
                 "also holds an FTS table using the icu tokenizer (ocr_pages_v2), which is not read. Seen on a "
                 "private sample. Latitude, Longitude, MD5, Cloud ID, and Favourite are unverified on "
                 "real data. The meaning of the columns is taken from their names. No vendor source has been checked.",
        "paths": ('*/com.coloros.gallery3d/databases/gallery.db*',),
        "output_types": "standard",
        "artifact_icon": "image"
    },
    "coloros_gallery_faces": {
        "name": "ColorOS Gallery - Face Groups",
        "description": "Media the ColorOS gallery scanned for faces, and the face group each face was put in",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of scan_face in gallery.db, as stored: one per face, or one per media item "
                 "with no face (No Face 1). Group ID is the group the gallery formed and Group Name the name "
                 "stored for it. The age, sex, race and skin estimates the table also holds are not reported. "
                 "Each Android user's gallery.db is read. Copies of one database under several storage views "
                 "give their shared rows once, and Sources lists the databases that supplied rows. Seen "
                 "on a private sample. Group Name is unverified on real data.",
        "paths": ('*/com.coloros.gallery3d/databases/gallery.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users"
    },
    "coloros_gallery_memories": {
        "name": "ColorOS Gallery - Memories",
        "description": "Memories composed by the ColorOS gallery: name, period, place and number of items",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of memories_set in gallery.db, as stored. Start and End are start_time and "
                 "end_time read as Unix milliseconds in UTC. Type and Name Type are stored codes and are not "
                 "named. Latitude and Longitude are both empty unless the pair is valid. A single zero is valid. "
                 "The pair 0,0 is blank. Each "
                 "Android user's gallery.db is read. Copies of one database under several storage views give "
                 "their shared rows once, and Sources lists the databases that supplied rows. Seen on a "
                 "private sample. City and Deleted are unverified on real data.",
        "paths": ('*/com.coloros.gallery3d/databases/gallery.db*',),
        "output_types": "standard",
        "artifact_icon": "calendar"
    },
}

import sqlite3
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, does_table_exist_in_db, logfunc,
                               null_absent_columns, open_sqlite_db_readonly)

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_MEDIA = ('datetaken', 'date_added', 'date_modified', 'date_recycled', 'is_trashed', '_data', '_original_data',
          '_display_name', 'mime_type', '_size', 'duration', 'is_favorite', 'latitude', 'longitude', 'width', 'height',
          'invalid', '_md5', '_global_id', 'media_id', '_id')


def _time(value, units=1000):
    """Keep the known unit and subsecond part. The shared converter infers units above ten digits."""
    try:
        number = int(value or 0)
        if not number:
            return ''
        seconds, fraction = divmod(number, units)
        if not seconds or abs(seconds) >= 10**10:
            return _EPOCH + timedelta(microseconds=number * (1_000_000 // units))
        return convert_unix_ts_to_utc(seconds) + timedelta(milliseconds=fraction)
    except (TypeError, ValueError, OverflowError):
        return ''


def _blank(row, *names):
    return tuple('' if row[name] is None else row[name] for name in names)


def _place(row):
    """Keep the stored pair only for a valid position other than 0,0."""
    try:
        lat, lon = float(row['latitude']), float(row['longitude'])
    except (ValueError, TypeError, OverflowError):
        return '', ''
    if -90 <= lat <= 90 and -180 <= lon <= 180 and (lat or lon):
        return row['latitude'], row['longitude']
    return '', ''


def _stores(context, table, query, name, build):
    """Read contributing files once per Android user and collapse duplicate storage views."""
    file_rows, sources = [], []
    for file_found, user in user_files(context, 'gallery.db', keep_differing_views=True):
        if not does_table_exist_in_db(file_found, table):
            continue
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            db.row_factory = sqlite3.Row
            rows = [build(row, user) for row in db.execute(null_absent_columns(file_found, query))]
        except sqlite3.Error as ex:
            logfunc(f'ColorOS Gallery - {name}: {context.get_relative_path(file_found)} not read: '
                    f'{type(ex).__name__}')
            continue
        finally:
            db.close()
        file_rows.append((file_found, rows))
        if rows:
            sources.append(file_found)
    return union_view_rows(context, file_rows), '\n'.join(sources)


@artifact_processor
def coloros_gallery_media(context):
    data_headers = (('Date Taken', 'datetime'), ('Date Added', 'datetime'), ('Date Modified', 'datetime'),
                    ('Recycled', 'datetime'), 'Trashed', 'Path', 'Original Path', 'Display Name', 'MIME Type', 'Size',
                    'Duration', 'Favourite', 'Latitude', 'Longitude', 'Width', 'Height',
                    'Invalid (as stored)', 'MD5', 'Cloud ID', 'Media ID', 'Row ID', 'Android User')

    def build(r, user):
        return ((_time(r['datetaken']), _time(r['date_added'], 1), _time(r['date_modified'], 1),
                 _time(r['date_recycled']))
                + _blank(r, 'is_trashed', '_data', '_original_data', '_display_name', 'mime_type', '_size',
                         'duration', 'is_favorite') + _place(r) + _blank(r, 'width', 'height')
                + _blank(r, 'invalid', '_md5', '_global_id', 'media_id', '_id') + (user,))
    query = f"SELECT {', '.join(_MEDIA)} FROM local_media ORDER BY datetaken DESC"
    data_list, source = _stores(context, 'local_media', query, 'Media', build)
    return data_headers, data_list, source


@artifact_processor
def coloros_gallery_faces(context):
    data_headers = ('Android User', 'Path', 'No Face', 'Group ID', 'Group Name', 'Media Type (as stored)',
                    'Recycled (as stored)', 'Invalid (as stored)', 'Row ID')

    def build(r, user):
        return (user,) + _blank(r, '_data', 'no_face', 'group_id', 'group_name', 'media_type', 'is_recycled',
                                'invalid', '_id')
    query = ('SELECT _data, no_face, group_id, group_name, media_type, is_recycled, '
             'invalid, _id FROM scan_face ORDER BY group_id, _data')
    data_list, source = _stores(context, 'scan_face', query, 'Face Groups', build)
    return data_headers, data_list, source


@artifact_processor
def coloros_gallery_memories(context):
    data_headers = (('Start', 'datetime'), ('End', 'datetime'), 'Name', 'Type (as stored)', 'Name Type (as stored)',
                    'Country', 'City', 'Latitude', 'Longitude', 'Items', 'Cover Path', 'Deleted (as stored)',
                    'Row ID', 'Android User')

    def build(r, user):
        return ((_time(r['start_time']), _time(r['end_time'])) + _blank(r, 'name', 'type', 'name_type', 'country',
                                                                       'city')
                + _place(r) + _blank(r, 'num_of_meta', 'cover_path', 'is_deleted', '_id') + (user,))
    query = ('SELECT start_time, end_time, name, type, name_type, country, city, '
             'latitude, longitude, num_of_meta, cover_path, is_deleted, _id '
             'FROM memories_set ORDER BY start_time DESC')
    data_list, source = _stores(context, 'memories_set', query, 'Memories', build)
    return data_headers, data_list, source
