__artifacts_v2__ = {
    "get_battery_usage_v4": {
        "name": "battery_usage_v4",
        "description": "Parses battery usage records (timestamp, application, uid, consumer type, power "
                       "consumed, foreground and background usage, battery level and status) from the "
                       "BatteryState table of the settings intelligence battery-usage-db-v4 database. Most "
                       "rows name an app; some carry no package name.",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2021-12-21",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Timestamp is the timestamp column, read as milliseconds since 1970-01-01 UTC, which is "
                 "how AOSP ConvertUtils formats it.\n"
                 "Battery Status is labelled on the reading that the batteryStatus column holds the AOSP BatteryManager status constants (1 Unknown, 2 Charging, 3 Discharging, 4 Not Charging, 5 Fully Charged); any other value is reported as the raw number. No source for what this database stores in that column is cited here. Reference: Android Developers, BatteryManager, https://developer.android.com/reference/android/os/BatteryManager "
                 "\n"
                 "The database is in the data folder of com.google.android.settings.intelligence. That app's "
                 "source was not read. The column names match the keys defined in AOSP Settings "
                 "BatteryHistEntry (lines 29 to 47, Android 12 release branch; Reference: AOSP Settings, "
                 "https://android.googlesource.com/platform/packages/apps/Settings/+/3b7fccb233b3472f01e4e09965a6faff4257a17a/src/com/android/settings/fuelgauge/BatteryHistEntry.java#29). "
                 "ConvertUtils line 74 defines the consumer type constants (Reference: AOSP Settings, "
                 "https://android.googlesource.com/platform/packages/apps/Settings/+/3b7fccb233b3472f01e4e09965a6faff4257a17a/src/com/android/settings/fuelgauge/ConvertUtils.java#74). "
                 "So the readings below come from AOSP and are not established for this writer.\n"
                 "UID, User ID and Consumer Type (as stored) are the uid, userId and consumerType columns. "
                 "AOSP names consumer type 1 CONSUMER_TYPE_UID_BATTERY, 2 CONSUMER_TYPE_USER_BATTERY and 3 "
                 "CONSUMER_TYPE_SYSTEM_BATTERY. Type 2 was not present on these images. On pixel3_a12, "
                 "russell_pixel6a_a13 and userb2_a13 no row of type 3 has a package name; on "
                 "russell_pixel6a_a13 some rows of type 1 have none either. "
                 "The drainType and batteryHealth columns are not reported.\n"
                 "Boot Timestamp is computed, not stored: it is the record timestamp minus the bootTimestamp "
                 "column, which AOSP describes as the elapsed time since boot from "
                 "SystemClock.elapsedRealtime().\n"
                 "Percent Of Total is the stored percentOfTotal value. On the three images with rows it "
                 "never equals Consumed Power divided by Total Power times 100. It equals that ratio "
                 "multiplied by a whole number that varies between records; what that number is was not "
                 "established. Some stored values are negative on russell_pixel6a_a13 and userb2_a13.\n"
                 "Battery Level is the batteryLevel column as stored. Its values were 15 to 100 on these "
                 "images; the unit is not sourced.\n"
                 "When the extraction holds this database under more than one storage path (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is reported once, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. On pixel3_a12 this added 129 rows (8,514 to 8,643).\n"
                 "A device with more than one Android user can hold one database per user. Each is read and "
                 "its rows are reported together; Database User is the Android user whose storage holds the "
                 "database, taken from its path. Rows are not compared across users, so a record both "
                 "databases hold appears once per database. On russell_pixel6a_a13 the user 0 and user 10 "
                 "databases were read, and each held rows of both userId values. A copy under a rollback "
                 "snapshot folder (misc_ce/<n>/rollback) would be read as another copy, with an empty "
                 "Database User; no tested image held one.",
        "paths": ('*/com.google.android.settings.intelligence/databases/battery-usage-db-v4*',),
        "output_types": "standard",
        "artifact_icon": "battery",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.google.android.settings.intelligence vc 1000282241 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.settings.intelligence | 58017 rows",
            "pixel3_a12": "Android 12 | com.google.android.settings.intelligence | 8643 rows",
            "pixel7a_a14": "Android 14 | com.google.android.settings.intelligence vc 1000230247 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.settings.intelligence vc 1000217934 | 98857 rows",
            "userb2_a13": "Android 13 | com.google.android.settings.intelligence vc 1000232695 | 108 rows",
        },
    }
}

import datetime

import sqlite3
from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, logfunc
from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files


def _query(db, sql, path):
    """Rows of sql on one copy of the database, or none and a log line when the query fails there."""
    try:
        return db.execute(sql).fetchall()
    except sqlite3.Error as error:
        logfunc(f'Battery Usage v4: query failed on {path}: {error}')
        return []


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


@artifact_processor
def get_battery_usage_v4(context):
    files_found = unique_files(context, keep_differing_views=True)

    file_rows = []
    source_paths = []
    for file_found in files_found:
        file_name = str(file_found)
        if not file_name.endswith('battery-usage-db-v4'):
            continue  # Skip -shm, -wal, etc.

        db = open_sqlite_db_readonly(file_name)
        if db is None:
            continue
        source_paths.append(file_name)
        all_rows = _query(db, '''
            select
            timestamp,
            appLabel,
            packageName,
            case isHidden when 0 then '' when 1 then 'Yes' end,
            (timestamp-bootTimestamp),
            zoneId,
            totalPower,
            consumePower,
            percentOfTotal,
            foregroundUsageTimeInMs*.001 as 'Foreground Usage (Seconds)',
            backgroundUsageTimeInMs*.001 as 'Background Usage (Seconds)',
            batteryLevel,
            uid,
            userId,
            consumerType,
            case BatteryStatus when 1 then 'Unknown' when 2 then 'Charging' when 3 then 'Discharging'
                               when 4 then 'Not Charging' when 5 then 'Fully Charged'
                               else BatteryStatus end
            from BatteryState
        ''', context.get_relative_path(file_name))
        db.close()

        store_user = android_user(context.get_relative_path(file_name))
        file_rows.append((file_name, [
            (_ms_to_utc(row[0]), _ms_to_utc(row[4]), row[1], row[2], row[12], row[13], row[14], row[3],
             row[5], row[6], row[7], row[8], row[9], row[10], row[11], row[15], store_user)
            for row in all_rows]))

    data_list = union_view_rows(context, file_rows)

    data_headers = (('Timestamp', 'datetime'), ('Boot Timestamp', 'datetime'), 'Application',
                    'Package Name', 'UID', 'User ID', 'Consumer Type (as stored)', 'Hidden', 'Timezone',
                    'Total Power', 'Consumed Power', 'Percent Of Total', 'Foreground Usage (Seconds)',
                    'Background Usage (Seconds)', 'Battery Level', 'Battery Status', 'Database User')
    return data_headers, data_list, '\n'.join(source_paths)
