__artifacts_v2__ = {
    "get_garmin_json": {
        "name": "GarminJson",
        "description": "Cached JSON concepts from the Garmin Connect gcm_cache.db json table, one row per concept with its saved time",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-23",
        "requirements": "Python 3.7 or higher and json module",
        "category": "Health & Fitness",
        "notes": "Reads the gcm_cache.db json table (distinct from the json_activities and devices "
                 "tables other Garmin modules read). Concept Name is the stored key and JSON is the "
                 "stored value re-indented with its keys sorted and any escaped JSON unwrapped; an "
                 "empty value or '[]' is shown blank. The ALL_DEVICES and INTELLIGENT_ROLES concepts are not "
                 "reported: ALL_DEVICES is Garmin's model catalogue (hundreds of models with a CDN url "
                 "and a refresh date, not the user's devices) and INTELLIGENT_ROLES holds the app's "
                 "device, profile and performance indicators. The saved time is read as Unix "
                 "milliseconds and shown in UTC. Every Android user's gcm_cache.db is read and "
                 "Android User names the user.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/gcm_cache.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "hickman_a13": "Android 13 | com.garmin.android.apps.connectmobile vc 6998 | 9 rows",
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 2 rows",
            "pixel3_a12": "Android 12 | com.garmin.android.apps.connectmobile vc 6255 | 9 rows",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 2 rows",
        },
    }
}

import datetime
import json
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import user_files

_EXCLUDED = ('ALL_DEVICES', 'INTELLIGENT_ROLES')


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


def _pretty_json(raw):
    if not raw or raw == '[]':
        return ''
    try:
        s = raw.replace('\\"', '"').replace('"{', '{').replace('}"', '}')
        return json.dumps(json.loads(s), indent=4, sort_keys=True)
    except (ValueError, TypeError):
        return raw


@artifact_processor
def get_garmin_json(context):
    logfunc("Processing data for Garmin JSON")
    data_list = []
    sources = []
    placeholders = ', '.join('?' for _ in _EXCLUDED)
    for source_path, user in user_files(context, 'gcm_cache.db'):
        db = open_sqlite_db_readonly(source_path)
        if db is None:
            logfunc(f'Garmin JSON: could not open {context.get_relative_path(source_path)}')
            continue
        try:
            cursor = db.cursor()
            cursor.execute(
                f'SELECT _id, saved_timestamp, concept_name, cached_val '
                f'FROM json WHERE concept_name NOT IN ({placeholders})', _EXCLUDED)
            rows = cursor.fetchall()
        except sqlite3.DatabaseError as ex:
            logfunc(f'Garmin JSON: could not query {context.get_relative_path(source_path)}: {ex}')
            rows = []
        finally:
            db.close()
        sources.append(source_path)
        for row in rows:
            data_list.append((_ms_to_utc(row[1]), row[0], row[2], _pretty_json(row[3]), user))

    logfunc(f"Found {len(data_list)} JSON entries")
    data_headers = (('saved_timestamp', 'datetime'), '_id', 'concept_name', 'json', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
