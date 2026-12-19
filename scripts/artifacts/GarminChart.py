__artifacts_v2__ = {
    "get_garmin_chart": {
        "name": "GarminCharts",
        "description": "Reads the activity_details and activity_chart_data tables of the Garmin Connect cache-database. Only activities with a chart row are reported. Distance is rounded to a whole number and Duration is the stored duration divided by 60 and rounded.",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-19",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Whether a given Garmin Connect version still populates cache-database is not "
                 "established here; gcm_cache.db and garmin.api files are parsed by the "
                 "GarminJson, GarminGcmJsonActivities, garmin and Garmin*API modules."
                 " Activity Last Updated and Chart Last Updated are read as Unix milliseconds and "
                 "shown in UTC; no source for that unit is recorded here. No chart row exists on the "
                 "tested images, so neither time column has been produced.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/cache-database*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 0 rows, no activity_chart_data rows",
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


@artifact_processor
def get_garmin_chart(context):
    files_found = context.get_files_found()
    logfunc("Processing data for Garmin Chart")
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
        missing = [table for table in ('activity_details', 'activity_chart_data') if table not in present]
        if missing:
            logfunc(f'Garmin Chart: {context.get_relative_path(source_path)} holds no '
                    f'{", ".join(missing)} {"table" if len(missing) == 1 else "tables"}, so nothing was read from it.')
            all_rows = []
        else:
            cursor.execute('''
                Select
                activity_details.activityId,
                activity_details.lastUpdated,
                activityName,
                startTimeGMT,
                activityTypeKey,
                round(distance, 0),
                round(duration/60, 0),
                steps,
                acd.lastUpdated,
                chartType,
                chartXList,
                chartYList
                from activity_details
                left join activity_chart_data acd on activity_details.activityId = acd.activityId
                where activity_details.activityId = acd.activityId
            ''')
            all_rows = cursor.fetchall()
    except sqlite3.DatabaseError as ex:
        logfunc(f'Garmin Chart: could not query {context.get_relative_path(source_path)}, so no rows were read: {ex}')
        all_rows = []
    finally:
        db.close()
    logfunc(f'Found {len(all_rows)} Garmin chart rows')

    data_list = []
    for row in all_rows:
        data_list.append((row[3], _ms_to_utc(row[1]), _ms_to_utc(row[8]), row[0], row[2], row[4], row[5], row[6],
                          row[7], row[9], row[10], row[11]))

    data_headers = ('Start Time GMT', ('Activity Last Updated', 'datetime'), ('Chart Last Updated', 'datetime'), 'Activity ID',
                    'Activity Name', 'Activity Type Key', 'Distance', 'Duration', 'Steps',
                    'Chart Type', 'Chart X List', 'Chart Y List')
    return data_headers, data_list, source_path
