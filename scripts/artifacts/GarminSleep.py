__artifacts_v2__ = {
    "get_garmin_sleep": {
        "name": "GarminSleep",
        "description": "Get Information relative to the sleep data in the database cache-database from the table sleep_detail in the Garmin Connect app",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-23",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Whether a given Garmin Connect version still populates cache-database is not "
                 "established here; gcm_cache.db and garmin.api files are parsed by the "
                 "GarminJson, garmin and Garmin*API modules. Sleep Start Time GMT and Sleep End Time GMT are the "
                 "sleepStartTimeGMT and sleepEndTimeGMT values read as Unix milliseconds and "
                 "shown in UTC; no source for that unit is recorded here. Average SpO2 Value and "
                 "Average SpO2 HR Sleep are shown blank where the stored value is -1 or null. An "
                 "Average SpO2 Value of -1 is not a valid oxygen-saturation percentage; whether -1 is "
                 "the app's explicit no-value code, and the meaning of Average SpO2 HR Sleep, are not "
                 "established here. On the tested images every stored value was -1, so the non-blank "
                 "path is not exercised by known data.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/cache-database*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "hickman_a13": "Android 13 | com.garmin.android.apps.connectmobile vc 6998 | 14 rows",
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 3 rows",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 0 rows",
        },
    }
}

import datetime
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


def _spo2(value):
    # -1 and null are shown blank; -1 is not a valid SpO2 percentage and its meaning is not established.
    if value is None or value == -1:
        return ''
    return value


@artifact_processor
def get_garmin_sleep(context):
    files_found = context.get_files_found()
    logfunc("Processing data for Garmin Sleep")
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
        missing = [table for table in ('sleep_detail',) if table not in present]
        if missing:
            logfunc(f'Garmin Sleep: {context.get_relative_path(source_path)} holds no '
                    f'{", ".join(missing)} {"table" if len(missing) == 1 else "tables"}, so nothing was read from it.')
            all_rows = []
        else:
            cursor.execute('''
                SELECT
                sleepStartTimeGMT,
                sleepEndTimeGMT,
                sleepTimeInSeconds,
                deepSleepSeconds,
                lightSleepSeconds,
                remSleepSeconds,
                awakeSleepSeconds,
                averageSpO2Value,
                averageSpO2HRSleep
                from sleep_detail
            ''')
            all_rows = cursor.fetchall()
    except sqlite3.DatabaseError as ex:
        logfunc(f'Garmin Sleep: could not query {context.get_relative_path(source_path)}, so no rows were read: {ex}')
        all_rows = []
    finally:
        db.close()
    logfunc(f"Found {len(all_rows)} sleep entries")

    data_list = []
    for row in all_rows:
        data_list.append((_ms_to_utc(row[0]), _ms_to_utc(row[1]), row[2], row[3], row[4], row[5], row[6],
                          _spo2(row[7]), _spo2(row[8])))

    data_headers = (('Sleep Start Time GMT', 'datetime'), ('Sleep End Time GMT', 'datetime'), 'Sleep Time In Seconds',
                    'Deep Sleep Seconds', 'Light Sleep Seconds', 'REM Sleep Seconds', 'Awake Sleep Seconds',
                    'Average SpO2 Value', 'Average SpO2 HR Sleep')
    return data_headers, data_list, source_path
