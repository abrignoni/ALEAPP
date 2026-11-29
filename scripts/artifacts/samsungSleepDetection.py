__artifacts_v2__ = {
    "samsungSleepScreenData": {
        "name": "Samsung Sleep Detection Screen Data",
        "description": "Rows of the screen_data table in SleepDetection.db of the "
                       "com.samsung.android.mcfds package: a time, a screenState "
                       "value, and the userPresent and useKeyGuard values. State values are "
                       "stored as raw integers and are reported as-is. What causes the "
                       "service to write a row is not established.",
        "author": "@abrignoni, @AlexisBrignoni, Codex",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-11-26",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "The Time Text column is the timeText string as stored; the store records "
                 "no zone for it. On anne_a15 the text was 7 hours behind the Time column "
                 "(UTC) on 46 rows and 4 hours behind on 40 rows, changing once in time "
                 "order, so the text is not a fixed offset from UTC on this image. That is "
                 "consistent with a device local clock reading, but the code that writes "
                 "timeText was not read, so how it is produced is not established. On "
                 "anne_a15, 33 of the 85 rows after the first, in time order, have the same "
                 "screenState as the row before. The stored time values are Unix "
                 "milliseconds; they are shown to the second and the millisecond part is "
                 "not reported. The same database also has motion_data and user_info "
                 "tables. This module does not read them. Both were empty on anne_a15."
                 " When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.samsung.android.mcfds/databases/SleepDetection.db*',),
        "output_types": "standard",
        "artifact_icon": "smartphone",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.mcfds | 86 rows",
        },
    },
    "samsungSleepTime": {
        "name": "Samsung Sleep Detection Sleep Times",
        "description": "Rows of the sleep_time table in SleepDetection.db of the "
                       "com.samsung.android.mcfds package: the startTime, endTime and time values as UTC "
                       "with their stored text forms, and ignoreSleep as stored. What the "
                       "service uses these rows for is not established.",
        "author": "@abrignoni, @AlexisBrignoni, Codex",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-11-26",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "The Sleep Start Text, Sleep End Text and Time Text columns are the "
                 "startTimeText, endTimeText and timeText strings as stored (month, day, "
                 "hour and minute, with no year and no zone). On anne_a15 each was 4 hours "
                 "behind its UTC column on all 5 rows. The headers Sleep Start and Sleep "
                 "End are the startTime and endTime columns of the sleep_time table. Time "
                 "is the time column, and what it marks is not established. On anne_a15 "
                 "all 5 rows hold the same Time value, later than every Sleep End. Whether "
                 "a row is a detected sleep period is not established. On anne_a15 the "
                 "span from startTime to endTime ran from about 2.6 to about 14.2 hours "
                 "over 5 rows, and ignoreSleep was 0 on all 5. The stored time values are "
                 "Unix milliseconds; they are shown to the second and the millisecond part "
                 "is not reported. The same database also has motion_data and user_info "
                 "tables. This module does not read them. Both were empty on anne_a15."
                 " When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.samsung.android.mcfds/databases/SleepDetection.db*',),
        "output_types": "standard",
        "artifact_icon": "moon",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.mcfds | 5 rows",
        },
    },
}


import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, logfunc


@artifact_processor
def samsungSleepScreenData(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('SleepDetection.db')]:
        copy_rows = []
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT time, timeText, screenState, userPresent, useKeyGuard
                FROM screen_data
                ORDER BY time DESC
            ''')

            for row in db_records:
                copy_rows.append((
                    convert_unix_ts_to_utc(row[0]),
                    row[1],
                    row[2],
                    row[3],
                    row[4],
                ))
        except sqlite3.Error as ex:
            logfunc(f'samsungSleepScreenData: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('Time', 'datetime'),
        'Time Text',
        'Screen State',
        'User Present',
        'Use Keyguard',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def samsungSleepTime(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('SleepDetection.db')]:
        copy_rows = []
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT startTime, startTimeText, endTime, endTimeText, time, timeText,
                       ignoreSleep
                FROM sleep_time
                ORDER BY startTime DESC
            ''')

            for row in db_records:
                copy_rows.append((
                    convert_unix_ts_to_utc(row[0]),
                    row[1],
                    convert_unix_ts_to_utc(row[2]),
                    row[3],
                    convert_unix_ts_to_utc(row[4]),
                    row[5],
                    row[6],
                ))
        except sqlite3.Error as ex:
            logfunc(f'samsungSleepTime: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('Sleep Start', 'datetime'),
        'Sleep Start Text',
        ('Sleep End', 'datetime'),
        'Sleep End Text',
        ('Time', 'datetime'),
        'Time Text',
        'Ignore Sleep',
    )
    return data_headers, data_list, '\n'.join(sources)
