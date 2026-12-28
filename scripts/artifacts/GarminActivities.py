__artifacts_v2__ = {
    "get_garmin_activities": {
        "name": "GarminActivities",
        "description": "Reads the activity_details and activity_summaries tables of the Garmin Connect cache-database, one row per activityId. Where a summary JSON exists its values are used, otherwise the activity_details columns.",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-19",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Whether a given Garmin Connect version still populates cache-database is not "
                 "established here; gcm_cache.db and garmin.api files are parsed by the "
                 "GarminJson, GarminGcmJsonActivities, garmin and Garmin*API modules."
                 " Last Updated is the lastUpdate value when the activity has a summary JSON and the "
                 "lastUpdated value otherwise. It is read as Unix milliseconds and shown in UTC; no "
                 "source for that unit is recorded here. On pixel3_a11 the beginTimestamp column of the "
                 "same table, read the same way, equals startTimeGMT on 3 of 3 rows; that corroborates the "
                 "unit for lastUpdated and does not prove it. vO2MaxValue is filled only from the summary "
                 "JSON. It is blank for an activity read from activity_details, even where that table "
                 "holds a v02MaxValue. The summary JSON path produced no row on the tested images.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/cache-database*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 3 rows",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 0 rows",
        },
    }
}

import datetime
import json
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


@artifact_processor
def get_garmin_activities(context):
    files_found = context.get_files_found()
    logfunc("Processing data for Garmin Activities")
    files_found = [x for x in files_found if not str(x).endswith('wal') and not str(x).endswith('shm')
                   and not str(x).endswith('journal')]
    source_path = str(files_found[0])
    db = open_sqlite_db_readonly(source_path)
    all_rows = []
    try:
        cursor = db.cursor()
        # Combine activity_details and activity_summaries (grouped by activityId to drop duplicates)
        # Some Garmin Connect cache-databases lack some of these tables (pixel7a_a14, vc 8806).
        present = {row[0] for row in cursor.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'")}
        missing = [table for table in ('activity_details', 'activity_summaries') if table not in present]
        if missing:
            note = (' Its activity_summaries table is read by Garmin - Cache DB Activities.'
                    if 'activity_summaries' not in missing else '')
            logfunc(f'Garmin Activities: {context.get_relative_path(source_path)} holds no '
                    f'{", ".join(missing)} {"table" if len(missing) == 1 else "tables"}, so nothing was read from it.{note}')
            all_rows = []
        else:
            cursor.execute('''
            Select *
            from (
                SELECT activity_details.activityId, abd.json, lastUpdated, lastUpdate, calendarDate, activityName, activity_details.startTimeGMT, activityTypeKey, distance, duration, movingDuration, elevationGain, elevationLoss, averageSpeed, maxSpeed, startLatitude, startLongitude, ownerId, ownerProfileImageUrlLarge, calories, averageHR, maxHR, averageRunningCadenceInStepsPerMinute, maxRunningCadenceInStepsPerMinute, steps
                from activity_details
                LEFT JOIN activity_summaries abd on activity_details.activityId = abd.activityId
                UNION
                SELECT activity_summaries.activityId, json, lastUpdated, lastUpdate, calendarDate, activityName, acd.startTimeGMT, activityTypeKey, distance, duration, movingDuration, elevationGain, elevationLoss, averageSpeed, maxSpeed, startLatitude, startLongitude, ownerId, ownerProfileImageUrlLarge, calories, averageHR, maxHR, averageRunningCadenceInStepsPerMinute, maxRunningCadenceInStepsPerMinute, steps
                from activity_summaries
                LEFT JOIN activity_details acd on activity_summaries.activityId = acd.activityId
            ) as t
            group by activityId;
            ''')
            all_rows = cursor.fetchall()
    except sqlite3.DatabaseError as ex:
        logfunc(f'Garmin Activities: could not query {context.get_relative_path(source_path)}, so no rows were read: {ex}')
        all_rows = []
    finally:
        db.close()
    logfunc(f"Found {len(all_rows)} Garmin Activities")

    data_list = []
    for row in all_rows:
        if row[1] is not None:
            # row is from activity_summaries; parse the json column
            activityJson = json.loads(row[1])
            activityId = row[0]
            lastUpdated = _ms_to_utc(row[3])
            activityName = activityJson['activityName']
            startTimeGMT = activityJson['startTimeGMT']
            activityTypeKey = activityJson['activityType']['typeKey']
            distance = activityJson['distance']
            duration = activityJson['duration']
            movingDuration = activityJson['movingDuration']
            elevationGain = activityJson['elevationGain']
            elevationLoss = activityJson['elevationLoss']
            averageSpeed = activityJson['averageSpeed']
            maxSpeed = activityJson['maxSpeed']
            startLatitude = activityJson['startLatitude']
            startLongitude = activityJson['startLongitude']
            ownerId = activityJson['ownerId']
            ownerProfileImageURLLarge = activityJson['ownerProfileImageUrlLarge']
            calories = activityJson['calories']
            averageHR = activityJson['averageHR']
            maxHR = activityJson['maxHR']
            averageRunningCadenceInStepsPerMinute = activityJson['averageRunningCadenceInStepsPerMinute']
            maxRunningCadenceInStepsPerMinute = activityJson['maxRunningCadenceInStepsPerMinute']
            steps = activityJson['steps']
            vO2MaxValue = activityJson['vO2MaxValue']
        else:
            # row is from activity_details; use the columns
            activityId = row[0]
            lastUpdated = _ms_to_utc(row[2])
            activityName = row[5]
            startTimeGMT = row[6]
            activityTypeKey = row[7]
            distance = row[8]
            duration = row[9]
            movingDuration = row[10]
            elevationGain = row[11]
            elevationLoss = row[12]
            averageSpeed = row[13]
            maxSpeed = row[14]
            startLatitude = row[15]
            startLongitude = row[16]
            ownerId = row[17]
            ownerProfileImageURLLarge = row[18]
            calories = row[19]
            averageHR = row[20]
            maxHR = row[21]
            averageRunningCadenceInStepsPerMinute = row[22]
            maxRunningCadenceInStepsPerMinute = row[23]
            steps = row[24]
            vO2MaxValue = None

        data_list.append((startTimeGMT, lastUpdated, activityId, activityName, activityTypeKey, distance, duration,
                          movingDuration, elevationGain, elevationLoss, averageSpeed, maxSpeed, startLatitude,
                          startLongitude, ownerId, ownerProfileImageURLLarge, calories, averageHR, maxHR,
                          averageRunningCadenceInStepsPerMinute, maxRunningCadenceInStepsPerMinute, steps, vO2MaxValue))

    data_headers = ('Start Time GMT', ('Last Updated', 'datetime'), 'Activity ID', 'Activity Name', 'Activity Type Key',
                    'Distance', 'Duration', 'Moving Duration', 'Elevation Gain', 'Elevation Loss', 'Average Speed',
                    'Max Speed', 'Start Latitude', 'Start Longitude', 'Owner ID', 'Owner Profile Image URL Large',
                    'Calories', 'Average HR', 'Max HR', 'Average Running Cadence In Steps Per Minute',
                    'Max Running Cadence In Steps Per Minute', 'Steps', 'vO2MaxValue')
    return data_headers, data_list, source_path
