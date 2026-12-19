__artifacts_v2__ = {
    "get_garmin_dailies": {
        "name": "GarminDailies",
        "description": "Get Information from the table user_daily_summary from the cache-database in the Garmin Connect App",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-19",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Whether a given Garmin Connect version still populates cache-database is not "
                 "established here; gcm_cache.db and garmin.api files are parsed by the "
                 "GarminJson, GarminGcmJsonActivities, garmin and Garmin*API modules.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/cache-database*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 4 rows",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 0 rows",
        },
    }
}

import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

# (column, header) pairs - duplicates from the original query/headers removed so LAVA column names stay unique
FIELDS = [
    ('calendarDate', 'Calendar Date'),
    ('totalKilocalories', 'Total Kilocalories'),
    ('activeKilocalories', 'Active Kilocalories'),
    ('bmrKilocalories', 'BMR Kilocalories'),
    ('wellnessActiveKilocalories', 'Wellness Active Kilocalories'),
    ('burnedKilocalories', 'Burned Kilocalories'),
    ('consumedKilocalories', 'Consumed Kilocalories'),
    ('remainingKilocalories', 'Remaining Kilocalories'),
    ('totalSteps', 'Total Steps'),
    ('totalDistanceMeters', 'Total Distance Meters'),
    ('wellnessDistanceMeters', 'Wellness Distance Meters'),
    ('highlyActiveSeconds', 'Highly Active Seconds'),
    ('activeSeconds', 'Active Seconds'),
    ('moderateIntensityMinutes', 'Moderate Intensity Minutes'),
    ('floorsAscendedInMeters', 'Floors Ascended In Meters'),
    ('floorsDescendedInMeters', 'Floors Descended In Meters'),
    ('minHeartRate', 'Min Heart Rate'),
    ('maxHeartRate', 'Max Heart Rate'),
    ('restingHeartRate', 'Resting Heart Rate'),
    ('lastSevenDaysAvgRestingHeartRate', 'Last Seven Days Avg Resting Heart Rate'),
    ('averageStressLevel', 'Average Stress Level'),
    ('maxStressLevel', 'Max Stress Level'),
    ('stressDuration', 'Stress Duration'),
    ('restStressDuration', 'Rest Stress Duration'),
    ('activityStressDuration', 'Activity Stress Duration'),
    ('uncategorizedStressDuration', 'Uncategorized Stress Duration'),
    ('totalStressDuration', 'Total Stress Duration'),
    ('lowStressDuration', 'Low Stress Duration'),
    ('mediumStressDuration', 'Medium Stress Duration'),
    ('highStressDuration', 'High Stress Duration'),
    ('stressPercentage', 'Stress Percentage'),
    ('restStressPercentage', 'Rest Stress Percentage'),
    ('activityStressPercentage', 'Activity Stress Percentage'),
    ('uncategorizedStressPercentage', 'Uncategorized Stress Percentage'),
    ('lowStressPercentage', 'Low Stress Percentage'),
    ('mediumStressPercentage', 'Medium Stress Percentage'),
    ('highStressPercentage', 'High Stress Percentage'),
    ('bodyBatteryChargedValue', 'Body Battery Charged Value'),
    ('bodyBatteryDrainedValue', 'Body Battery Drained Value'),
    ('bodyBatteryHighestValue', 'Body Battery Highest Value'),
    ('bodyBatteryLowestValue', 'Body Battery Lowest Value'),
    ('bodyBatteryMostRecentValue', 'Body Battery Most Recent Value'),
    ('hydrationValueInML', 'Hydration Value In ML'),
    ('averageSpo2', 'Average Spo2'),
    ('latestSpo2', 'Latest Spo2'),
]


@artifact_processor
def get_garmin_dailies(context):
    files_found = context.get_files_found()
    logfunc("Processing data for Garmin User Dailies")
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
        missing = [table for table in ('user_daily_summary',) if table not in present]
        if missing:
            logfunc(f'Garmin Dailies: {context.get_relative_path(source_path)} holds no '
                    f'{", ".join(missing)} {"table" if len(missing) == 1 else "tables"}, so nothing was read from it.')
            all_rows = []
        else:
            cursor.execute(f'''
                SELECT {", ".join(col for col, _ in FIELDS)}
                from user_daily_summary
            ''')
            all_rows = cursor.fetchall()
    except sqlite3.DatabaseError as ex:
        logfunc(f'Garmin Dailies: could not query {context.get_relative_path(source_path)}, so no rows were read: {ex}')
        all_rows = []
    finally:
        db.close()
    logfunc(f"Found {len(all_rows)} entries")

    data_list = [tuple(row) for row in all_rows]
    data_headers = tuple(header for _, header in FIELDS)
    return data_headers, data_list, source_path
