__artifacts_v2__ = {
    "get_cmh": {
        "name": "Samsung CMH - Photos and Videos",
        "description": "Photos and videos in Samsung's CMH media database, with their dates, folder, coordinates, stored address, URI and path",
        "author": "@abrignoni, Claude",
        "creation_date": "2020-03-05",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Reads the files table rows with media_type 1 (Image) or 3 (Video). The files table uses "
                 "column names that Android's MediaStore also uses. The units applied here (datetaken in "
                 "milliseconds, date_added and date_modified in seconds) and media_type 1 for images and 3 for "
                 "videos are MediaStore's documented conventions "
                 "(https://developer.android.com/reference/android/provider/MediaStore.MediaColumns and "
                 "https://developer.android.com/reference/android/provider/MediaStore.Files.FileColumns); that "
                 "the CMH files table follows them was not sourced. Address is address_text from the "
                 "database's own location_view, joined on location_view._id = files._id. The view's CREATE "
                 "VIEW text selects _id from files inner joined to the location table on equal latitude and "
                 "longitude and to android_metadata on equal locale; the location and android_metadata tables "
                 "have no _id column, so the view's _id is the files row's _id. The CREATE VIEW text was the "
                 "same on galaxys10_a10, samsunga53_a14, samsungs20_a13, sharon_a14 and anne_a15, and on each "
                 "of them the view held one row per _id. Address is therefore the location table's text for a "
                 "row holding the same coordinates as the file, and it is blank when the location table holds "
                 "no such row for the database's locale. URI is the files row's uri column, as stored. Android "
                 "User is the user whose storage holds the database. It was 0 on every image, and also 150 for "
                 "a second database on cookbook_a11, samsungs20_a13 and samsung_a166u_a16_known_20261117; what "
                 "user 150 is is not established here. Videos are 56 of the 8,481 rows on the images in "
                 "sample_data. The isprivate column is not reported: it held no value on any of those rows. On "
                 "a Samsung Android 16 database that is not in sample_data (213 rows in files) the "
                 "location_view was still in the schema but the location table it selects from was not, so "
                 "querying the view failed with \"no such table: main.location\". The artifact tests the view "
                 "first and, when it cannot be queried, reports the files rows with Address blank because "
                 "there is no table to read it from; that blank does not show the photos had no address. On "
                 "that database Latitude and Longitude held no value on any of the 213 rows. On a second "
                 "Samsung Android 16 database (5,523 image rows in files, same missing location table) Date "
                 "Added, Date Modified, Title and Bucket Name held no value on any row, as did Latitude and "
                 "Longitude, while Date Taken, URI and Data Location were filled on all 5,523; those columns "
                 "are NULL in the files table, not dropped by this artifact. On two further Android 16 "
                 "extractions the owner's database (4,561 and 1,447 image rows) also lacked the location "
                 "table, and a second Android user's database (21 and 3 rows) was read beside it. Whether "
                 "other builds keep addresses in another table was not examined.",
        "paths": ('*/cmh.db*',),
        "output_types": "all",
        "artifact_icon": "file",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.samsung.cmh | 32 rows",
            "cookbook_a11": "Android 11 | com.samsung.cmh | 17 rows",
            "samsungs20_a13": "Android 13 | com.samsung.cmh | 16 rows",
            "s20fe_a13": "Android 13 | com.samsung.cmh | 9 rows",
            "sharon_a13": "Android 13 | com.samsung.cmh | 336 rows",
            "adams_ss135dl_a13": "Android 13 | com.samsung.cmh | 94 rows",
            "falken_a326u_a13": "Android 13 | com.samsung.cmh | 30 rows",
            "samsunga53_a14": "Android 14 | com.samsung.cmh | 2 rows",
            "sharon_a14": "Android 14 | com.samsung.cmh | 1439 rows",
            "anne_a15": "Android 15 | com.samsung.cmh | 223 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.samsung.cmh | 6283 rows",
        },
    }
}

import datetime
import sqlite3

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, does_table_exist_in_db, is_sqlite_sidecar

# android.provider.MediaStore.Files.FileColumns MEDIA_TYPE_IMAGE and MEDIA_TYPE_VIDEO
MEDIA_TYPES = {1: 'Image', 3: 'Video'}


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


def _sec_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value), datetime.timezone.utc)
    return ''


def cmh_databases(context):
    """[(path, Android user)] of the cmh.db files, with every copy that reads differently."""
    databases = []
    for file_found in unique_files(context, keep_differing_views=True):
        file_found = str(file_found)
        relative = str(context.get_relative_path(file_found))
        if is_sqlite_sidecar(file_found) or ('.magisk' in relative and 'mirror' in relative):
            continue
        databases.append((file_found, android_user(relative)))
    return databases


@artifact_processor
def get_cmh(context):
    file_rows = []
    sources = []
    for file_found, user in cmh_databases(context):
        if not does_table_exist_in_db(file_found, 'files'):
            logfunc(f'No files table in {file_found} (unsupported CMH schema version?)')
            continue

        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        try:
            # Older CMH versions defined an images view as exactly
            # "SELECT ... FROM files WHERE media_type=1"; newer versions
            # dropped the view, so query the files table directly.
            # location_view selects from the location table. A database can keep the view
            # and lack that table, which makes the view, and any query joining it, fail.
            address, join = 'location_view.address_text', 'LEFT JOIN location_view ON location_view._id = files._id'
            try:
                cursor.execute('SELECT _id FROM location_view LIMIT 1').fetchall()
            except sqlite3.OperationalError:
                logfunc(f'CMH: location_view could not be queried in {file_found}; Address is left blank')
                address, join = 'NULL', ''
            cursor.execute(f'''
                SELECT
                files.datetaken, files.date_added, files.date_modified, files.media_type, files.title,
                files.bucket_display_name, files.latitude, files.longitude,
                {address}, files.uri, files._data
                FROM files
                {join}
                WHERE files.media_type IN (1, 3)
            ''')
            all_rows = cursor.fetchall()
        except sqlite3.OperationalError as ex:
            logfunc(f'Unable to query {file_found} (unsupported CMH schema version?): {ex}')
            all_rows = []
        db.close()

        if all_rows:
            sources.append(file_found)
        file_rows.append((file_found, [
            (_ms_to_utc(r[0]), _sec_to_utc(r[1]), _sec_to_utc(r[2]), MEDIA_TYPES[r[3]], *r[4:], user) for r in all_rows]))

    data_headers = (('Date Taken', 'datetime'), ('Date Added', 'datetime'), ('Date Modified', 'datetime'), 'Media Type',
                    'Title', 'Bucket Name', 'Latitude', 'Longitude', 'Address', 'URI', 'Data Location', 'Android User')
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(sources)
