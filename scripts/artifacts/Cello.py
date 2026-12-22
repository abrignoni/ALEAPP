__artifacts_v2__ = {
    "get_Cello": {
        "name": "Cello - Google Drive",
        "description": "Items of the Google Drive app's cello.db for each account folder: dates, title, MIME type, "
                       "quota bytes and flags, with the file the app stored for an item where the extraction holds "
                       "it",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex, Claude",
        "creation_date": "2020-12-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Account is the name of the folder under app_cello that holds the database, an email address "
                 "on every image in sample_data with rows, and Android User is the user in the path. Every "
                 "account's database is read. Stored File is the file under shiny_blobs/blobs, in the app's "
                 "cache or files folder, whose name is the blobKey of the item's content_metadata property. 6 "
                 "item rows have one: 1 on pixel7a_a14, 2 on russell_a14 and 3 on sharon_a13, all from the "
                 "cache folder. All 6 files had the size the property records, and the 3 whose property holds "
                 "an md5checksum matched it. The files show the app stored a copy; they do not show the person "
                 "opened it. A stored file that no item of the same Android user names gets a row of its own "
                 "with only Stored File and Android User filled. russell_pixel6a_a13 holds 3, all PDF files of "
                 "user 10; the account they belong to is not known. Files of one name whose bytes differ are "
                 "all shown. A blobKey with no file leaves Stored File blank. Properties whose item is not in "
                 "the items table give no row; on sharon_a14 three of them name a file the extraction does not "
                 "hold. Files under secure_blobs and blobs_in_construction are not read. The Shared With Me "
                 "Date, Modified By Me Date and Viewed By Me Date columns are the shared_with_me_date, "
                 "modified_by_me_date and viewed_by_me_date columns of the items table; which account the name "
                 "refers to is not recorded in the row and is not established here. Quota Size is quota_bytes. "
                 "It was 0 for every folder and for 44 of 101 files, including 3 on sharon_a13 whose stored "
                 "file is not empty, so a 0 does not mean an empty file; it equalled the size of the stored "
                 "file on the other 3. The Trashed column is the trashed flag as stored; the table also has an "
                 "explicitly_trashed column and, on every image with rows except pixel3_a11, a trashed_date "
                 "column, and this artifact reports neither. Offline is Yes when the item has an offlineStatus "
                 "property of 1; no item on the images in sample_data has that property, and what a value of 1 "
                 "means was not sourced. No source for the unit of the dates was found; they are read as Unix "
                 "milliseconds. On 5 of the 6 items with a stored file, a date read this way is within one "
                 "second of the modification time of the file in the extraction. A date stored as 0 or NULL is "
                 "reported blank. When an extraction holds differing copies of one database under several "
                 "storage paths, a row the copies share is reported once. A cello.db that cannot be read in "
                 "full, and a stored file that cannot be read, are named in the run log.",
        "paths": ('*/com.google.android.apps.docs/app_cello/*/cello.db*',
                  '*/com.google.android.apps.docs/files/shiny_blobs/blobs/*',
                  '*/com.google.android.apps.docs/cache/shiny_blobs/blobs/*'),
        "output_types": "standard",
        "artifact_icon": "file",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.docs vc 214164863 | 3 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.docs vc 211210540 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.docs vc 214512167 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 22 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.docs vc 214173331 | 2 rows",
            "pixel3_a11": "Android 11 | 16 rows",
            "pixel3_a12": "Android 12 | 20 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.docs vc 213440084 | 4 rows",
            "russell_a14": "Android 14 | 19 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.docs vc 213183212 | 4 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.docs vc 214258185 | 17 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.docs vc 214207580 | 0 rows",
            "sharon_a13": "Android 13 | 6 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.docs vc 213692448 | 20 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.docs vc 213806576 | 4 rows",
        },
    }
}

import datetime
import filecmp
import json
import sqlite3
from collections import defaultdict

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, check_in_media, logfunc
from scripts.artifacts.storagePathViews import (android_user, canonical_path, snapshot_key, union_view_rows,
                                                unique_files)

_PACKAGE = '/com.google.android.apps.docs/'


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _app_folder(relative_path):
    """The app data folder a file belongs to, the same for its storage views and its rollback copy."""
    key = snapshot_key(relative_path) or canonical_path(relative_path)[0]
    return f'/{key}'.split(_PACKAGE)[0]  # the package can be the first folder of the extraction


def _account(relative_path):
    """The folder under app_cello that holds the database."""
    parts = relative_path.replace('\\', '/').split('/')
    return parts[-2] if len(parts) > 2 and parts[-3] == 'app_cello' else ''


def _readable(context, path):
    """Whether a stored file can be read; one that cannot is named in the run log."""
    try:
        with open(path, 'rb') as handle:
            handle.read(1)
        return True
    except OSError as ex:
        logfunc(f'Cello - Google Drive: {context.get_relative_path(path)} was not read: {ex.strerror}')
        return False


def _query(context, db, path, query):
    """The rows of a query, or those read before a damaged page stops it."""
    rows = []
    try:
        for row in db.execute(query):
            rows.append(row)
    except sqlite3.Error as ex:
        logfunc(f'Cello - Google Drive: {context.get_relative_path(path)} could not be read in full: {ex}')
    return rows


def _blob_keys(properties):
    """Item ID to the blobKey values of its content_metadata properties."""
    keys = defaultdict(list)
    for item, value in properties:
        try:
            key = json.loads(value).get('blobKey')
        except (AttributeError, TypeError, ValueError):
            continue
        if isinstance(key, str) and key and key not in keys[item]:
            keys[item].append(key)
    return keys


@artifact_processor
def get_Cello(context):
    databases = []
    blobs = defaultdict(list)
    for file_found in unique_files(context, keep_differing_views=True):
        relative = context.get_relative_path(file_found).replace('\\', '/')
        if '.magisk' in relative and 'mirror' in relative:
            continue
        if relative.rsplit('/', 1)[-1] == 'cello.db':
            databases.append((file_found, relative))
        elif '/shiny_blobs/blobs/' in relative and _readable(context, file_found):
            copies = blobs[(_app_folder(relative), relative.rsplit('/', 1)[-1])]
            if not any(filecmp.cmp(file_found, copy, shallow=False) for copy in copies):
                copies.append(file_found)

    file_rows = []
    linked = set()
    for file_found, relative in databases:
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        items = _query(context, db, file_found, '''
            SELECT stable_id, created_date, title, modified_date, shared_with_me_date, modified_by_me_date,
                   viewed_by_me_date, mime_type, Quota_bytes,
                   case is_folder when 1 then 'Yes' else '' end,
                   case is_owner when 1 then 'Yes' else '' end,
                   case trashed when 1 then 'Yes' else '' end,
                   (SELECT value from item_properties
                        where key='offlineStatus' and item_stable_id=stable_id)
            FROM items
        ''')
        blob_keys = _blob_keys(_query(context, db, file_found, '''
            SELECT item_stable_id, value FROM item_properties
            WHERE key LIKE 'com.google.android.apps.docs:content_metadata%'
        '''))
        db.close()

        rows = []
        for r in items:
            media = []
            for key in blob_keys.get(r[0], ()):
                found = (_app_folder(relative), key)
                if found in blobs:
                    linked.add(found)
                    media.extend(filter(None, (check_in_media(blob, r[2] or '') for blob in blobs[found])))
            rows.append((_ms_to_utc(r[1]), r[2], _ms_to_utc(r[3]), _ms_to_utc(r[4]), _ms_to_utc(r[5]),
                         _ms_to_utc(r[6]), r[7], media if len(media) > 1 else ''.join(media),
                         'Yes' if str(r[12]) == '1' else '', r[8], r[9], r[10], r[11],
                         _account(relative), android_user(relative)))
        file_rows.append((file_found, rows))

    data_list = union_view_rows(context, file_rows)
    sources = [path for path, _rows in file_rows]
    for found, blob in ((found, blob) for found, copies in blobs.items() for blob in copies):
        if found not in linked:  # a stored file no item names
            sources.append(blob)
            data_list.append(('',) * 7 + (check_in_media(blob, found[1]) or '',) + ('',) * 6
                             + (android_user(context.get_relative_path(blob)),))

    data_headers = (('Created Date', 'datetime'), 'File Name', ('Modified Date', 'datetime'),
                    ('Shared With Me Date', 'datetime'), ('Modified By Me Date', 'datetime'),
                    ('Viewed By Me Date', 'datetime'), 'Mime Type', ('Stored File', 'media'), 'Offline',
                    'Quota Size', 'Folder', 'User is Owner', 'Trashed', 'Account', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
