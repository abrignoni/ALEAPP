__artifacts_v2__ = {
    "SimpleStorage_applaunch": {
        "name": "SimpleStorage - App Launch",
        "description": "Parses the EchoAppLaunchMetricsEvents table of the SimpleStorage database (com.google.android.as): timestamp, package name and launch location id, with stored rows that share those three values shown as one row",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2022-12-13",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "The Launched From names for launchLocationId values 1, 2, 4, 7, 8, 12 and 1000 "
                 "and the original query are credited to Josh Hickman (@josh_hickman1). Value 8 "
                 "did not occur on the tested images. No published reference for the names is cited "
                 "here. Any other value is shown as stored. "
                 "Stored rows that share timestampMillis, packageName and launchLocationId are shown "
                 "as one row, in the order of their first stored row. Stored Rows gives how many rows "
                 "were grouped, and Prediction Source and Rank lists each one's predictionSourceId and "
                 "predictionRank as stored, in row id order. The grouping rests only on those three "
                 "values being identical; whether the grouped rows record one launch, and what the "
                 "prediction source and rank values mean, is not established here. On the tested "
                 "images (russell_pixel6a_a13, hickman_a13, hc_pixel8pro_a16) every group held three "
                 "rows, each with a different predictionSourceId, except two groups of four on "
                 "hickman_a13. predictionUiSurfaceId held 1 on every row of the tested images and is "
                 "not reported. The row id is not reported either. A table without both prediction "
                 "columns leaves Prediction Source and Rank blank; no tested image has such a table, "
                 "and that path ran only on a test fixture. Each SimpleStorage database found is read, a file "
                 "held under two storage views once, and a second Android user's copy adds its own "
                 "rows; Android User is the Android user id read from the database's path (0 for "
                 "data/data); it is blank for a path outside the app data folders, such as a rollback "
                 "snapshot. russell_pixel6a_a13 holds one under data/data (114 stored rows, 38 groups) "
                 "and one under data/user/10 (60 stored rows, 20 groups). Raw Timestamp Millis and "
                 "Launch Location ID preserve the source values beside the converted timestamp and "
                 "credited label; the label meanings remain unverified here. App Launched Timestamp "
                 "is timestampMillis read as Unix milliseconds in UTC and cut to whole seconds. The "
                 "column name gives the scale; the epoch and zone are not sourced from the app's "
                 "code, and which moment the time marks is not established here. A database without the "
                 "EchoAppLaunchMetricsEvents table is logged as not holding it and adds no rows, "
                 "instead of a query error. On pixel3_a12 SimpleStorage has no such table; the absence "
                 "of the table says nothing about whether apps were launched.",
        "paths": ('*/com.google.android.as/databases/SimpleStorage*'),
        "output_types": "standard",
        "artifact_icon": "loader",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.google.android.as vc 14926349 | 10 rows (30 stored rows grouped)",
            "hickman_a13": "Android 13 | com.google.android.as | 144 rows (434 stored rows grouped)",
            "pixel3_a12": "Android 12 | com.google.android.as | 0 rows (no EchoAppLaunchMetricsEvents table)",
            "pixel7a_a14": "Android 14 | com.google.android.as vc 10790541 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.as vc 8828817 | 58 rows (174 stored rows grouped)",
            "userb2_a13": "Android 13 | com.google.android.as vc 8997612 | 0 rows",
        },
    }
}


from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, convert_ts_human_to_utc, \
    convert_utc_human_to_timezone, does_table_exist_in_db, does_column_exist_in_db, logfunc
from scripts.context import Context
from scripts.artifacts.storagePathViews import user_files

LAUNCH_QUERY = '''
    SELECT
    datetime(EchoAppLaunchMetricsEvents.timestampMillis/1000,'unixepoch') AS "Time App Launched",
    EchoAppLaunchMetricsEvents.timestampMillis,
    EchoAppLaunchMetricsEvents.packageName AS "App",
    EchoAppLaunchMetricsEvents.launchLocationId,
    CASE
        WHEN EchoAppLaunchMetricsEvents.launchLocationId=1 THEN "Home Screen"
        WHEN EchoAppLaunchMetricsEvents.launchLocationId=2 THEN "Suggested Apps (Home Screen)"
        WHEN EchoAppLaunchMetricsEvents.launchLocationId=4 THEN "App Drawer"
        WHEN EchoAppLaunchMetricsEvents.launchLocationId=7 THEN "Suggested Apps (App Drawer)"
        WHEN EchoAppLaunchMetricsEvents.launchLocationId=8 THEN "Search (Top of App Drawer/GSB)"
        WHEN EchoAppLaunchMetricsEvents.launchLocationId=12 THEN "Recent Apps/Multi-Tasking Menu"
        WHEN EchoAppLaunchMetricsEvents.launchLocationId=1000 THEN "Notification"
        ELSE EchoAppLaunchMetricsEvents.launchLocationId
    END AS "Launched From",
    {source} AS predictionSourceId,
    {rank} AS predictionRank
    FROM EchoAppLaunchMetricsEvents
    ORDER BY EchoAppLaunchMetricsEvents.rowid
    '''


def prediction_pair(source, rank):
    '''One stored row's predictionSourceId and predictionRank, or None when the table lacks them.'''
    if source is None and rank is None:
        return None
    return f'source {source} rank {rank}'


@artifact_processor
def SimpleStorage_applaunch(context):
    data_list = []

    source_paths = []

    for source_path, user in user_files(context, 'SimpleStorage'):
        source_path = str(source_path)
        if not does_table_exist_in_db(source_path, 'EchoAppLaunchMetricsEvents'):
            logfunc(f'SimpleStorage App Launch: {Context.get_relative_path(source_path)} holds no '
                    'EchoAppLaunchMetricsEvents table')
            continue
        source_paths.append(source_path)

        # Both prediction columns or neither, so a pair is never half filled.
        if all(does_column_exist_in_db(source_path, 'EchoAppLaunchMetricsEvents', name)
               for name in ('predictionSourceId', 'predictionRank')):
            query = LAUNCH_QUERY.format(source='EchoAppLaunchMetricsEvents.predictionSourceId',
                                        rank='EchoAppLaunchMetricsEvents.predictionRank')
        else:
            query = LAUNCH_QUERY.format(source='NULL', rank='NULL')

        # Stored rows that share timestampMillis, packageName and launchLocationId become one row,
        # in the order of their first stored row, with the count and each row's prediction values.
        groups = {}
        for record in get_sqlite_db_records(source_path, query):
            key = (record[1], record[2], record[3])
            group = groups.get(key)
            if group is None:
                group = groups[key] = {'record': record, 'count': 0, 'pairs': []}
            group['count'] += 1
            pair = prediction_pair(record[5], record[6])
            if pair is not None:
                group['pairs'].append(pair)

        for group in groups.values():
            record = group['record']
            time_launched = record[0]
            if time_launched is not None:
                time_launched = convert_utc_human_to_timezone(convert_ts_human_to_utc(time_launched), 'UTC')
            data_list.append((time_launched, record[1], record[2], record[3], record[4], group['count'],
                              '; '.join(group['pairs']), user))

    data_headers = (('App Launched Timestamp', 'datetime'), 'Raw Timestamp Millis', 'Package Name',
                    'Launch Location ID (as stored)', 'Launched From', ('Stored Rows', 'number'),
                    'Prediction Source and Rank (as stored)', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)
