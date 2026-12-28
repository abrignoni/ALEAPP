# pylint: disable=W0718
__artifacts_v2__ = {
    "Turbo_Battery": {
        "name": "Turbo - Phone Battery",
        "description": "Battery level records from the battery_event table of Device Health Services' turbo.db, with what the phone was plugged into and whether Battery Saver was on.",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-06-29",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per battery_event record. Timestamp is timestamp_millis read as Unix "
                 "milliseconds and reported in UTC, in whole seconds. Timezone is the timezone text "
                 "stored on the row; it is not applied to Timestamp. Charge Type and Battery "
                 "Saver name the charge_type and battery_saver integers from the app's own code, "
                 "decompiled from the copy preinstalled on hc_pixel8pro_a16 (1.27.0, version code "
                 "10271942) and the newer one installed on hc_pixel8pro_a17: charge_type is 0 when the "
                 "battery intent's plugged value is 0, 1 for AC, 2 for USB, 3 for wireless, 5 for a dock "
                 "and 4 for any other value; battery_saver is 1 when Battery Saver was on and 2 when it "
                 "was not, read when the app stored the record, which can be later than Timestamp. Older versions of the app were not read. On the ten images with records, "
                 "between consecutive records with the same Charge Type the level rose 8,740 times and fell 49 times "
                 "while plugged in, and fell 9,110 times and rose 8 times while not. "
                 "When the extraction holds this database under more than one storage path (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is reported once, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. This added 2 rows on pixel3_a11, 2 on pixel3_a12 and 1 on hickman_a13.",
        "paths": ('*/com.google.android.apps.turbo/databases/turbo.db*',),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.turbo | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.turbo | 794 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.turbo vc 10235989 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.turbo vc 10272287 | 397 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.apps.turbo | 842 rows",
            "hickman_a13": "Android 13 | com.google.android.apps.turbo | 1361 rows",
            "pixel3_a11": "Android 11 | com.google.android.apps.turbo | 2058 rows",
            "pixel3_a12": "Android 12 | com.google.android.apps.turbo | 3650 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.turbo vc 10270262 | 1416 rows",
            "russell_a14": "Android 14 | com.google.android.apps.turbo | 2022 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.turbo vc 10261629 | 5604 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.turbo | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.turbo | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.turbo vc 10261629 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.turbo vc 10270697 | 572 rows",
        }
    },
    "Turbo_Bluetooth": {
        "name": "Turbo - Bluetooth Device Info",
        "description": "Parses the battery and volume level events recorded for Bluetooth devices in Device Health Services' bluetooth.db",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-06-29",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Timestamp is timestamp_millis read as Unix milliseconds and reported in UTC, in "
                 "whole seconds. The code that writes this database was not in the app versions read, so "
                 "that unit is taken from the column name and the values on pixel3_a12. Timezone is the "
                 "time_zone text stored on the row; it is not applied to Timestamp. Device Identifier is "
                 "device_identifier; what it identifies was not established. Battery ID (as stored) is battery_id; one device can hold several, and "
                 "what each number stands for was not established. On pixel3_a12 the 174 records are of "
                 "one device with battery IDs 1, 2 and 3. When an extraction holds copies of the database "
                 "that differ, each is read and a row they share is reported once.",
        "paths": ('*/com.google.android.apps.turbo/databases/bluetooth.db*',),
        "output_types": "standard",
        "artifact_icon": "bluetooth",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.google.android.apps.turbo vc 10235989 | 0 rows",
            "pixel3_a12": "Android 12 | com.google.android.apps.turbo | 174 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.turbo vc 10261629 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.turbo | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.turbo vc 10261629 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.turbo vc 10270697 | 0 rows",
        }
    }
}

import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, convert_ts_human_to_utc, logfunc, open_sqlite_db_readonly

_CHARGE_TYPES = {0: 'Not plugged in', 1: 'AC', 2: 'USB', 3: 'Wireless', 4: 'Other', 5: 'Dock'}
_BATTERY_SAVER = {1: 'On', 2: 'Off'}


def _query(db, sql, path):
    """Rows of sql on one copy of the database, or none and a log line when the query fails there."""
    try:
        return db.execute(sql).fetchall()
    except sqlite3.Error as error:
        logfunc(f'Turbo: query failed on {path}: {error}')
        return []


def _time(value):
    """A UTC time from the text the query returns, or the text itself when it cannot be read."""
    try:
        return convert_ts_human_to_utc(value) if value else ''
    except ValueError:
        return value


def _read(context, name, sql, make_row):
    """(rows, source paths) of every copy of the database called name."""
    file_rows = []
    for path, user in user_files(context, name, keep_differing_views=True):
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        try:
            rows = [make_row(row, user) for row in _query(db, sql, context.get_relative_path(path))]
        finally:
            db.close()
        file_rows.append((path, rows))
    return union_view_rows(context, file_rows), '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def Turbo_Battery(context):
    data_headers = (('Timestamp', 'datetime'), 'Battery Level', 'Charge Type', 'Battery Saver', 'Timezone',
                    'Android User')
    data_list, source_path = _read(context, 'turbo.db', '''
        SELECT
            CASE timestamp_millis WHEN 0 THEN '' ELSE datetime(timestamp_millis/1000, 'unixepoch') END,
            battery_level,
            charge_type,
            battery_saver,
            timezone
        FROM battery_event
        ''', lambda row, user: (_time(row[0]), row[1], _CHARGE_TYPES.get(row[2], row[2]),
                                _BATTERY_SAVER.get(row[3], row[3]), row[4], user))
    return data_headers, data_list, source_path


@artifact_processor
def Turbo_Bluetooth(context):
    data_headers = (('Timestamp', 'datetime'), 'BT Device MAC Address', 'Device Identifier (as stored)', 'Battery ID (as stored)',
                    'Battery Level', 'Volume Level', 'Timezone', 'Android User')
    data_list, source_path = _read(context, 'bluetooth.db', '''
        SELECT
            datetime(timestamp_millis/1000, 'unixepoch'),
            bd_addr,
            device_identifier,
            battery_id,
            battery_level,
            volume_level,
            time_zone
        FROM battery_event
        JOIN device_address ON battery_event.device_idx = device_address.device_idx
        ''', lambda row, user: (_time(row[0]), *row[1:], user))
    return data_headers, data_list, source_path
