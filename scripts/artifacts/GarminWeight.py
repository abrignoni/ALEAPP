__artifacts_v2__ = {
    "get_garmin_weight": {
        "name": "GarminWeight",
        "description": "Get Information relative to the weight data in the database cache-database from the table weight in the Garmin Connect app",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-23",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Whether a given Garmin Connect version still populates cache-database is not "
                 "established here; gcm_cache.db and garmin.api files are parsed by the "
                 "GarminJson, garmin and Garmin*API modules. Date is the date column read as Unix milliseconds "
                 "and shown in UTC; no source for that unit is recorded here. What the date value marks "
                 "is not established. Weight is shown as stored; its unit is not established here.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/cache-database*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 1 row",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 0 rows",
        },
    }
}

import datetime
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly


@artifact_processor
def get_garmin_weight(context):
    files_found = context.get_files_found()
    logfunc("Processing data for Garmin Weight")
    files_found = [x for x in files_found if not str(x).endswith('wal') and not str(x).endswith('shm')
                   and not str(x).endswith('journal')]
    source_path = str(files_found[0])
    db = open_sqlite_db_readonly(source_path)
    all_rows = []
    try:
        cursor = db.cursor()
        # Some Garmin Connect cache-databases lack some of these tables (pixel7a_a14, vc 8806).
        present = {row[0] for row in cursor.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'")}
        missing = [table for table in ('weight',) if table not in present]
        if missing:
            logfunc(f'Garmin Weight: {context.get_relative_path(source_path)} holds no '
                    f'{", ".join(missing)} {"table" if len(missing) == 1 else "tables"}, so nothing was read from it.')
            all_rows = []
        else:
            cursor.execute('''
                Select "date", weight
                from weight
            ''')
            all_rows = cursor.fetchall()
    except sqlite3.DatabaseError as ex:
        logfunc(f'Garmin Weight: could not query {context.get_relative_path(source_path)}, so no rows were read: {ex}')
        all_rows = []
    finally:
        db.close()
    logfunc(f"Found {len(all_rows)} weight entries")

    data_list = []
    for row in all_rows:
        date = datetime.datetime.fromtimestamp(int(row[0]) / 1000, datetime.timezone.utc) if row[0] else ''
        data_list.append((date, row[1]))

    data_headers = (('Date', 'datetime'), 'Weight')
    return data_headers, data_list, source_path
