__artifacts_v2__ = {
    "get_garmin_spo2": {
        "name": "GarminSPO2",
        "description": "Reads the acclimation_pulse_ox_details table of the Garmin Connect cache-database. Rows with no spo2Value are not reported. spo2Value and spo2ValueAverage are reported separately without fallback; timestamps are as stored.",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-19",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Whether a given Garmin Connect version still populates cache-database is not "
                 "established here; gcm_cache.db and garmin.api files are parsed by the "
                 "GarminJson, GarminGcmJsonActivities, garmin and Garmin*API modules. "
                 "The pixel7a_a14 cache-database has no acclimation_pulse_ox_details table. Its "
                 "zero count comes from the missing table, not from an empty one. "
                 "Stored value and average remain distinct; no unit or additional meaning is inferred.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/cache-database*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 0 rows, every acclimation_pulse_ox_details row has no spo2Value",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 0 rows",
        },
    }
}

import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly


@artifact_processor
def get_garmin_spo2(context):
    files_found = context.get_files_found()
    logfunc("Processing data for Garmin Pulse Ox details")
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
        missing = [table for table in ('acclimation_pulse_ox_details',) if table not in present]
        if missing:
            logfunc(f'Garmin SpO2: {context.get_relative_path(source_path)} holds no '
                    f'{", ".join(missing)} {"table" if len(missing) == 1 else "tables"}, so nothing was read from it.')
            all_rows = []
        else:
            cursor.execute('''
                SELECT
                userProfilePk,
                startTimestampGMT,
                endTimestampGMT,
                spo2Value,
                spo2ValueAverage,
                spo2ValuesArray
                from acclimation_pulse_ox_details
                where spo2Value is not null
            ''')
            all_rows = cursor.fetchall()
    except sqlite3.DatabaseError as ex:
        logfunc(f'Garmin SpO2: could not query {context.get_relative_path(source_path)}, so no rows were read: {ex}')
        all_rows = []
    finally:
        db.close()
    logfunc(f'Found {len(all_rows)} Garmin Pulse Ox details')

    data_list = []
    for row in all_rows:
        data_list.append((row[1], row[2], row[0], row[3], row[4], row[5]))

    data_headers = ('Start Timestamp GMT', 'End Timestamp GMT', 'User Profile PK',
                    'SpO2 Value (as stored)', 'SpO2 Value Average (as stored)', 'SPO2 Values Array')
    return data_headers, data_list, source_path
