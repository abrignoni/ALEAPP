__artifacts_v2__ = {
    "SimpleStorage_applaunch": {
        "name": "SimpleStorage - App Launch",
        "description": "Parses the EchoAppLaunchMetricsEvents table of the SimpleStorage database (com.google.android.as): timestamp, package name and launch location id",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2022-12-13",
        "last_update_date": "2026-12-03",
        "last_updated": "2025-09-12",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "The query and the Launched From names for launchLocationId values 1, 2, 4, 7, 8, "
                 "12 and 1000 come from Josh Hickman's (@josh_hickman1) research and testing. No "
                 "published reference for them is cited here. Any other value is shown as stored. "
                 "Every row the query selects is reported. On russell_pixel6a_a13 user 0's database "
                 "holds 114 rows. Each of its 38 combinations of timestampMillis, packageName and "
                 "launchLocationId appears in three rows. Within a combination the rows differ in "
                 "predictionSourceId and id, and in some combinations in predictionRank. This artifact "
                 "does not report those columns, so the report shows each combination three times. "
                 "Whether the three rows are one launch is not established here. Each SimpleStorage "
                 "database found is read, a file held under two storage views once, and a second "
                 "Android user's copy adds its own rows; Android User is the user whose storage holds "
                 "the database (0 under data/data). russell_pixel6a_a13 holds a "
                 "second one under data/user/10 with 60 rows, so the artifact gives 174 rows there "
                 "(both tables counted directly). Raw Timestamp "
                 "Millis and Launch Location ID preserve the source values beside the converted "
                 "timestamp and credited label; the label meanings remain unverified here. A database "
                 "without the EchoAppLaunchMetricsEvents table is logged as not holding it and adds no "
                 "rows, instead of a query error. On pixel3_a12 SimpleStorage has no such table; the "
                 "absence of the table says nothing about whether apps were launched.",
        "paths": ('*/com.google.android.as/databases/SimpleStorage*'),
        "output_types": "standard",
        "artifact_icon": "loader",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.google.android.as vc 14926349 | 30 rows",
            "hickman_a13": "Android 13 | com.google.android.as | 434 rows",
            "pixel3_a12": "Android 12 | com.google.android.as | 0 rows (no EchoAppLaunchMetricsEvents table)",
            "pixel7a_a14": "Android 14 | com.google.android.as vc 10790541 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.as vc 8828817 | 174 rows",
            "userb2_a13": "Android 13 | com.google.android.as vc 8997612 | 0 rows",
        },
    }
}


from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, convert_ts_human_to_utc, \
    convert_utc_human_to_timezone, does_table_exist_in_db, logfunc
from scripts.context import Context
from scripts.artifacts.storagePathViews import user_files

@artifact_processor
def SimpleStorage_applaunch(context):
    data_list = []

    source_paths = []

    query = '''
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
    END AS "Launched From"
    FROM EchoAppLaunchMetricsEvents
    '''

    for source_path, user in user_files(context, 'SimpleStorage'):
        source_path = str(source_path)
        if not does_table_exist_in_db(source_path, 'EchoAppLaunchMetricsEvents'):
            logfunc(f'SimpleStorage App Launch: {Context.get_relative_path(source_path)} holds no '
                    'EchoAppLaunchMetricsEvents table')
            continue
        source_paths.append(source_path)

        db_records = get_sqlite_db_records(source_path, query)

        for record in db_records:
            time_launched = record[0]
            if time_launched is None:
                pass
            else:
                time_launched = convert_utc_human_to_timezone(convert_ts_human_to_utc(time_launched),'UTC')
            data_list.append((time_launched,record[1],record[2],record[3],record[4], Context.get_relative_path(source_path),
                              user))

    data_headers = (('App Launched Timestamp','datetime'),'Raw Timestamp Millis','App Name',
                    'Launch Location ID (as stored)','Launched From', 'Source File', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)
