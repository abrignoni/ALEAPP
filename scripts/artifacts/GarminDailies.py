__artifacts_v2__ = {
    "get_garmin_dailies": {
        "name": "GarminDailies",
        "description": "Get Information from the table user_daily_summary from the cache-database in the Garmin Connect App",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-23",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "One row per calendar date with the daily wellness and activity values the app cached "
                 "(totals, and also averages, minimums, maximums and percentages). "
                 "Whether a given Garmin Connect version still populates cache-database is not "
                 "established here; gcm_cache.db and garmin.api files are parsed by the "
                 "GarminJson, garmin and Garmin*API modules. Every Android user's cache-database is "
                 "read and Android User names the user.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/cache-database*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "hickman_a13": "Android 13 | com.garmin.android.apps.connectmobile vc 6998 | 14 rows",
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 4 rows",
            "pixel3_a12": "Android 12 | com.garmin.android.apps.connectmobile vc 6255 | 0 rows live (user_daily_summary emptied once the WAL is applied; 6 rows remain in the pre-WAL main file)",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 0 rows (cache-database present, user_daily_summary table absent)",
        },
    }
}

import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import user_files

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
    logfunc("Processing data for Garmin User Dailies")
    data_list = []
    sources = []
    for source_path, user in user_files(context, 'cache-database'):
        db = open_sqlite_db_readonly(source_path)
        if db is None:
            logfunc(f'Garmin Dailies: could not open {context.get_relative_path(source_path)}')
            continue
        # The file was found and opened, so record it even when it holds no rows.
        sources.append(source_path)
        try:
            cursor = db.cursor()
            # Some Garmin Connect cache-databases lack this table (pixel7a_a14, vc 8806).
            present = {row[0] for row in cursor.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'")}
            if 'user_daily_summary' not in present:
                logfunc(f'Garmin Dailies: {context.get_relative_path(source_path)} holds no '
                        f'user_daily_summary table, so nothing was read from it.')
                rows = []
            else:
                cursor.execute(f'''
                    SELECT {", ".join(col for col, _ in FIELDS)}
                    from user_daily_summary
                ''')
                rows = cursor.fetchall()
        except sqlite3.DatabaseError as ex:
            logfunc(f'Garmin Dailies: could not query {context.get_relative_path(source_path)}, so no rows were read: {ex}')
            rows = []
        finally:
            db.close()
        for row in rows:
            data_list.append(tuple(row) + (user,))
    logfunc(f"Found {len(data_list)} entries")

    data_headers = tuple(header for _, header in FIELDS) + ('Android User',)
    return data_headers, data_list, '\n'.join(sources)
