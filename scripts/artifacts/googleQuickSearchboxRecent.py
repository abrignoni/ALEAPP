# pylint: disable=W0718
__artifacts_v2__ = {
    "get_quicksearch_recent": {
        "name": "Google Quick Search Recent",
        "description": "Entries decoded from the Google app files/recently files and RecentsDataStore.pb: a time (field 4 read as Unix milliseconds), a text (field 5) and a linked screenshot where one is found. The field meanings are not sourced.",
        "author": "@ydkhatri",
        "creation_date": "2020-03-22",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Field 4 is read as a Unix-millisecond time (the Timestamp column) and field 5 as "
                 "text (the Search Query column); their meanings are not sourced from the app and the "
                 "values are reported as decoded, field 5 holding short human-readable search terms "
                 "on the images with rows. A screenshot is linked "
                 "when a .jpg named for the account (read from accounts.notifications.db) and the "
                 "entry's screenshot id is present among the matched files; the account name is read "
                 "from accounts.notifications.db and only the last row's value is kept, so a "
                 "screenshot named for any other account is not linked. "
                 "Source File names the file each row came from. On the tested extractions rows "
                 "were produced on pixel3_a11, pixel3_a12 and hickman_a13; on the other tested "
                 "extractions the only file the paths matched was accounts.notifications.db, with "
                 "no files/recently entry or RecentsDataStore.pb present, so no rows.",
        "paths": ('*/com.google.android.googlequicksearchbox/files/recently/*',
                  '*/com.google.android.googlequicksearchbox/files/accounts/*/RecentsDataStore.pb',
                  '*/com.google.android.googlequicksearchbox/databases/accounts.notifications.db*'),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.google.android.googlequicksearchbox vc 301139116 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.googlequicksearchbox vc 301302075 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.googlequicksearchbox vc 301639434 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.googlequicksearchbox vc 301671258 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.googlequicksearchbox vc 301381725 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.googlequicksearchbox vc 301246250 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.googlequicksearchbox vc 301427619 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.googlequicksearchbox | 3 rows",
            "pixel3_a12": "Android 12 | com.google.android.googlequicksearchbox | 1 row",
            "hickman_a13": "Android 13 | com.google.android.googlequicksearchbox | 1 row",
        },
    }
}

import datetime
import json
import os
import sqlite3

from scripts.ilapfuncs import decode_protobuf

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, check_in_media
from scripts.artifacts.storagePathViews import unique_files

_TYPES = {'1': {'type': 'message', 'message_typedef': {
    '1': {'type': 'uint', 'name': 'id'},
    '4': {'type': 'uint', 'name': 'timestamp1'},
    '5': {'type': 'str', 'name': 'search-query'},
    '7': {'type': 'message', 'message_typedef': {
        '1': {'type': 'str', 'name': 'url'},
        '2': {'type': 'str', 'name': 'url-domain'},
        '3': {'type': 'str', 'name': 'title'}}, 'name': 'page'},
    '8': {'type': 'message', 'message_typedef': {
        '1': {'type': 'str', 'name': 'category'},
        '2': {'type': 'str', 'name': 'engine'}}, 'name': 'search'},
    '9': {'type': 'int', 'name': 'screenshot-id'},
    '17': {'type': 'uint', 'name': 'timestamp2'}}, 'name': ''}}


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _recursive_bytes_to_str(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            obj[k] = _recursive_bytes_to_str(v)
        return obj
    if isinstance(obj, list):
        return [_recursive_bytes_to_str(v) for v in obj]
    if isinstance(obj, bytes):
        return obj.decode('utf8', 'backslashreplace')
    return obj


@artifact_processor
def get_quicksearch_recent(context):
    files_found = unique_files(context)
    account_name = ''
    screenshots = {}
    pb_files = []
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('accounts.notifications.db'):
            db = open_sqlite_db_readonly(file_found)
            cursor = db.cursor()
            try:
                cursor.execute('SELECT account_name FROM accounts')
                for row in cursor.fetchall():
                    account_name = row[0]
            except sqlite3.Error:
                pass
            db.close()
        elif file_found.endswith('.jpg'):
            screenshots[os.path.basename(file_found)] = file_found
        elif '/mirror/' in file_found.replace('\\', '/') or os.path.isdir(file_found):
            continue
        else:
            pb_files.append(file_found)

    data_list = []
    source_path = ''
    for file_found in pb_files:
        source_path = file_found
        try:
            with open(file_found, 'rb') as f:
                values, _ = decode_protobuf(f.read(), _TYPES)
        except Exception:
            continue
        items = values.get('1')
        if isinstance(items, dict):
            items = [items]
        elif not isinstance(items, list):
            continue
        for item in items:
            screenshot_id = str(item.get('screenshot-id', ''))
            search_query = str(item.get('search-query', ''))
            name = f'{account_name}-{screenshot_id}.jpg'
            screenshot = check_in_media(screenshots[name], name) if name in screenshots else ''
            _recursive_bytes_to_str(item)
            data_list.append((_ms_to_utc(item.get('timestamp1')), search_query, screenshot,
                              json.dumps(item, ensure_ascii=False), context.get_relative_path(file_found)))

    data_headers = (('Timestamp', 'datetime'), 'Search Query', ('Screenshot', 'media'),
                    'Protobuf Data', 'Source File')
    return data_headers, data_list, context.get_relative_path(source_path)
