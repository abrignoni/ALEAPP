__artifacts_v2__ = {
    "coloros_gallery_media": {
        "name": "ColorOS Gallery - Media",
        "description": "The ColorOS gallery's own index of photos and videos (com.coloros.gallery3d), with its "
                       "recycle bin columns and each item's original path",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of local_media in gallery.db, as stored, with Locked set to yes where the "
                 "row's media_id is in locked_pictures (empty when that table, or either media_id column, is absent). Date Taken and "
                 "Recycled are datetaken and date_recycled read as Unix milliseconds in UTC, Date Added and "
                 "Date Modified are date_added and date_modified read as Unix seconds; 0 is shown blank. "
                 "Original Path is _original_data as stored. Latitude and Longitude are both empty unless the pair is a "
                 "position: either NULL or the text NAN the column default stores, or both 0; a 0 beside a "
                 "valid value is kept. An older local_media without _original_data, "
                 "date_recycled, is_trashed, _md5 and _global_id is read with those columns empty. Each "
                 "Android user's gallery.db is read; copies of one database under several storage views give "
                 "their shared rows once, and a database goes to the source paths once it gave rows. gallery.db "
                 "also holds an FTS table using the icu tokenizer (ocr_pages_v2), which is not read. Seen on a "
                 "private sample; Latitude, Longitude, MD5, Cloud ID, Favourite and Locked are unverified on "
                 "real data. The meaning of the columns is taken from their names, no vendor source has been checked.",
        "paths": ('*/com.coloros.gallery3d/databases/gallery.db*',),
        "output_types": "standard",
        "artifact_icon": "image"
    },
    "coloros_gallery_faces": {
        "name": "ColorOS Gallery - Face Groups",
        "description": "Media the ColorOS gallery scanned for faces, and the face group each face was put in",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of scan_face in gallery.db, as stored: one per face, or one per media item "
                 "with no face (No Face 1). Group ID is the group the gallery formed and Group Name the name "
                 "stored for it. The age, sex, race and skin estimates the table also holds are not reported. "
                 "Each Android user's gallery.db is read; copies of one database under several storage views "
                 "give their shared rows once, and a database goes to the source paths once it gave rows. Seen "
                 "on a private sample; Group Name is unverified on real data.",
        "paths": ('*/com.coloros.gallery3d/databases/gallery.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users"
    },
    "coloros_gallery_memories": {
        "name": "ColorOS Gallery - Memories",
        "description": "Memories composed by the ColorOS gallery: name, period, place and number of items",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of memories_set in gallery.db, as stored. Start and End are start_time and "
                 "end_time read as Unix milliseconds in UTC. Type and Name Type are stored codes and are not "
                 "named. Latitude and Longitude are both empty unless the pair is a position (either NULL or NAN, or "
                 "both 0); a 0 beside a valid value is kept. Each "
                 "Android user's gallery.db is read; copies of one database under several storage views give "
                 "their shared rows once, and a database goes to the source paths once it gave rows. Seen on a "
                 "private sample; City and Deleted are unverified on real data.",
        "paths": ('*/com.coloros.gallery3d/databases/gallery.db*',),
        "output_types": "standard",
        "artifact_icon": "calendar"
    },
    "coloros_gallery_search_history": {
        "name": "ColorOS Gallery - Search History",
        "description": "Search text kept by the ColorOS gallery, with the time of each search",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per row of search_history in gallery.db. Searched is date read as Unix milliseconds "
                 "in UTC; Query and Shown As are query and display1 as stored. Each Android user's gallery.db "
                 "is read; copies of one database under several storage views give their shared rows once, and "
                 "a database goes to the source paths once it gave rows. This artifact is unverified on real "
                 "data.",
        "paths": ('*/com.coloros.gallery3d/databases/gallery.db*',),
        "output_types": "standard",
        "artifact_icon": "search"
    },
}

import math
import sqlite3
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import (artifact_processor, does_column_exist_in_db, does_table_exist_in_db, logfunc,
                               null_absent_columns, open_sqlite_db_readonly)

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_MEDIA = ('datetaken', 'date_added', 'date_modified', 'date_recycled', 'is_trashed', '_data', '_original_data',
          '_display_name', 'mime_type', '_size', 'duration', 'is_favorite', 'latitude', 'longitude', 'width', 'height',
          'invalid', '_md5', '_global_id', 'media_id', '_id')


def _unix(value, per_second=1000):
    """Unix time in 1/per_second units as a UTC datetime; '' for empty, zero or unreadable."""
    try:
        number = int(value or 0)
        return _EPOCH + timedelta(microseconds=number * (1_000_000 // per_second)) if number else ''
    except (TypeError, ValueError, OverflowError):
        return ''


def _blank(row, *names):
    return tuple('' if row[name] is None else row[name] for name in names)


def _missing(value):
    """True for NULL, empty or a non-finite number (the text NAN); other text counts as stored."""
    if value is None or value == '':
        return True
    try:
        return not math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def _is_zero(value):
    try:
        return float(value) == 0
    except (TypeError, ValueError):
        return False


def _place(row):
    """('', '') when the pair is not a position (either side NULL or non-finite, or both 0), else both as
    stored; a 0 beside a valid other side is kept (equator, prime meridian)."""
    lat, lon = row['latitude'], row['longitude']
    if _missing(lat) or _missing(lon) or (_is_zero(lat) and _is_zero(lon)):
        return '', ''
    return lat, lon


def _stores(context, query, name, build):
    """The rows build(row, Android user) makes from each gallery.db, the rows copies of one database share
    once, and the paths that gave rows. query is a string or a function of the database path."""
    file_rows, sources = [], []
    for file_found, user in user_files(context, 'gallery.db', keep_differing_views=True):
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            db.row_factory = sqlite3.Row
            text = query(file_found) if callable(query) else query
            rows = [build(row, user) for row in db.execute(null_absent_columns(file_found, text))]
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


def _media_query(path):
    # both sides qualified: a locked_pictures without media_id must not bind to local_media's own column
    locked = ("CASE WHEN local_media.media_id IN (SELECT lp.media_id FROM locked_pictures AS lp) "
              "THEN 'yes' ELSE '' END"
              if does_table_exist_in_db(path, 'locked_pictures')
              and does_column_exist_in_db(path, 'locked_pictures', 'media_id')
              and does_column_exist_in_db(path, 'local_media', 'media_id') else "''")
    return f"SELECT {', '.join(_MEDIA)}, {locked} AS locked FROM local_media ORDER BY datetaken DESC"


@artifact_processor
def coloros_gallery_media(context):
    data_headers = (('Date Taken', 'datetime'), ('Date Added', 'datetime'), ('Date Modified', 'datetime'),
                    ('Recycled', 'datetime'), 'Trashed', 'Path', 'Original Path', 'Display Name', 'MIME Type', 'Size',
                    'Duration', 'Favourite', 'Latitude', 'Longitude', 'Width', 'Height', 'Locked',
                    'Invalid (as stored)', 'MD5', 'Cloud ID', 'Media ID', 'Row ID', 'Android User')

    def build(r, user):
        return ((_unix(r['datetaken']), _unix(r['date_added'], 1), _unix(r['date_modified'], 1),
                 _unix(r['date_recycled']))
                + _blank(r, 'is_trashed', '_data', '_original_data', '_display_name', 'mime_type', '_size',
                         'duration', 'is_favorite') + _place(r) + _blank(r, 'width', 'height') + (r['locked'],)
                + _blank(r, 'invalid', '_md5', '_global_id', 'media_id', '_id') + (user,))
    data_list, source = _stores(context, _media_query, 'Media', build)
    return data_headers, data_list, source


@artifact_processor
def coloros_gallery_faces(context):
    data_headers = ('Android User', 'Path', 'No Face', 'Group ID', 'Group Name', 'Media Type (as stored)',
                    'Recycled (as stored)', 'Invalid (as stored)', 'Row ID')

    def build(r, user):
        return (user,) + _blank(r, '_data', 'no_face', 'group_id', 'group_name', 'media_type', 'is_recycled',
                                'invalid', '_id')
    data_list, source = _stores(context, 'SELECT _data, no_face, group_id, group_name, media_type, is_recycled, '
                                         'invalid, _id FROM scan_face ORDER BY group_id, _data', 'Face Groups', build)
    return data_headers, data_list, source


@artifact_processor
def coloros_gallery_memories(context):
    data_headers = (('Start', 'datetime'), ('End', 'datetime'), 'Name', 'Type (as stored)', 'Name Type (as stored)',
                    'Country', 'City', 'Latitude', 'Longitude', 'Items', 'Cover Path', 'Deleted (as stored)',
                    'Row ID', 'Android User')

    def build(r, user):
        return ((_unix(r['start_time']), _unix(r['end_time'])) + _blank(r, 'name', 'type', 'name_type', 'country',
                                                                       'city')
                + _place(r) + _blank(r, 'num_of_meta', 'cover_path', 'is_deleted', '_id') + (user,))
    data_list, source = _stores(context, 'SELECT start_time, end_time, name, type, name_type, country, city, '
                                         'latitude, longitude, num_of_meta, cover_path, is_deleted, _id '
                                         'FROM memories_set ORDER BY start_time DESC', 'Memories', build)
    return data_headers, data_list, source


@artifact_processor
def coloros_gallery_search_history(context):
    data_headers = (('Searched', 'datetime'), 'Android User', 'Query', 'Shown As', 'Row ID')

    def build(r, user):
        return (_unix(r['date']), user) + _blank(r, 'query', 'display1', '_id')
    data_list, source = _stores(context, 'SELECT date, query, display1, _id FROM search_history ORDER BY date DESC',
                                'Search History', build)
    return data_headers, data_list, source
