__artifacts_v2__ = {
    "sdhmsBatteryAppHistory": {
        "name": "SDHMS Battery App History",
        "description": "Per-UID usage in time windows from the sec_batterystats_history database of com.sec.android.sdhms (APP_HISTORY table): power, foreground/background time, CPU, wakelocks, network packets, GPS and audio use.",
        "author": "@abrignoni, @AlexisBrignoni, @deagler4n6, Claude",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Window Start and Window End are start_time and end_time read as Unix "
                 "milliseconds. Foreground Time, Background Time, CPU Time, Wakelock Time, GPS Time and Audio Time are fg_time, bg_time, cpu_time, wakelock_time, gps_time and audio_time as stored. Their unit is not established. Where the database has no bluetooth_scan column the "
                 "Bluetooth Scan column is empty. "
                 "The table has two layouts. Up to One UI 8.5 it holds fg_time and "
                 "bg_time; in One UI 9 (seen on a Galaxy S-series phone, December 2026) "
                 "those are gone and it holds screen_time and p0_top_time to "
                 "p6_cached_time instead. Every column of both layouts is listed, and "
                 "the ones a database lacks are empty. Screen Time is screen_time, and "
                 "the p0_top_time to p6_cached_time columns are reported under their "
                 "own names, as stored; what each one measures is not established. On the One UI 9 "
                 "and One UI 8.5 phones examined, screen_time (One UI 9) and fg_time "
                 "(One UI 8.5) matched the on-screen minutes Device care showed for "
                 "apps, read as milliseconds. Sync Time is sync_time as stored. "
                 "In a One UI 9 database Foreground Time and Background Time are empty "
                 "on every row. In a One UI 8.5 database Screen Time, p0_top_time, "
                 "p1_fgs_time, p2_fg_time, p3_bg_time, p4_ts_time, p5_hw_time and "
                 "p6_cached_time are empty on every row. On the One UI 9 phone examined "
                 "(129,155 rows) p5_hw_time held 0 on every row. On the lightly used One "
                 "UI 8.5 test phone examined (210 rows) Mobile Packets, GPS Time, Mobile "
                 "Active and Sync Time held 0 on every row. "
                 "Files named sec_batterystats_history are read from the app's databases "
                 "folder and from any folder named log. Storage views of the app database "
                 "that read the same are read once, and a copy that does not open is logged "
                 "and skipped. In SamsungDeviceHealthManagerService 1.0.0 (versionCode 33, "
                 "decompiled from the s20fe_a13 image; other versions were not checked), "
                 "dumping the service with dumpsys sdhms (no argument, -a or power) copies "
                 "the database, its -wal and its -shm to /data/log, overwriting files of "
                 "the same name. The copy is a plain file copy made while the service runs, "
                 "with no checkpoint first, and if one of the three files cannot be copied "
                 "the later ones are skipped. Whether a copy reads as the database did at "
                 "the dump was not tested. On s20fe_a13 a byte-identical copy (main file, "
                 "-wal and -shm) is also under media/0/log; what writes it was not "
                 "established. App databases are read first, then the other copies in path "
                 "order. A row equal in every column to a row an earlier copy gave is listed "
                 "once. Rows from more than one copy are covered by unit tests on built "
                 "databases; the log copies on s20fe_a13 hold 0 rows. When rows come from "
                 "more than one copy, Source File is the evidence-relative path of the copy "
                 "each row came from; otherwise the column is left out.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*'),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
        "sample_data": {
            "anne_a15": "Android 15 | com.sec.android.sdhms | 1533 rows",
            "galaxys10_a10": "Android 10 | com.sec.android.sdhms | 3341 rows",
            "samsunga53_a14": "Android 14 | com.sec.android.sdhms | 397 rows",
            "s20fe_a13": "Android 13 | com.sec.android.sdhms | 770 rows, /data/log and media/0/log copies 0 rows",
            "samsungs20_a13": "Android 13 | com.sec.android.sdhms | 246 rows",
            "sharon_a14": "Android 14 | com.sec.android.sdhms | 961 rows",
        },
    },
    "sdhmsBatteryDeviceHistory": {
        "name": "SDHMS Battery Device History",
        "description": "Device-wide screen and discharge figures in time windows from the sec_batterystats_history database of com.sec.android.sdhms (DEVICE_HISTORY table).",
        "author": "@abrignoni, @AlexisBrignoni, Claude",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Window Start and Window End are start_time and end_time read as Unix "
                 "milliseconds. Screen On Time, Screen Off Time, High Brightness Time and High Refresh Time are reported as stored. Their unit is not established. Where the database has no "
                 "screen_on_count column the Screen On Count, High Brightness Time and High "
                 "Refresh Time columns are empty. "
                 "Files named sec_batterystats_history are read from the app's databases "
                 "folder and from any folder named log. Storage views of the app database "
                 "that read the same are read once, and a copy that does not open is logged "
                 "and skipped. In SamsungDeviceHealthManagerService 1.0.0 (versionCode 33, "
                 "decompiled from the s20fe_a13 image; other versions were not checked), "
                 "dumping the service with dumpsys sdhms (no argument, -a or power) copies "
                 "the database, its -wal and its -shm to /data/log, overwriting files of "
                 "the same name. The copy is a plain file copy made while the service runs, "
                 "with no checkpoint first, and if one of the three files cannot be copied "
                 "the later ones are skipped. Whether a copy reads as the database did at "
                 "the dump was not tested. On s20fe_a13 a byte-identical copy (main file, "
                 "-wal and -shm) is also under media/0/log; what writes it was not "
                 "established. App databases are read first, then the other copies in path "
                 "order. A row equal in every column to a row an earlier copy gave is listed "
                 "once. Rows from more than one copy are covered by unit tests on built "
                 "databases; the log copies on s20fe_a13 hold 0 rows. When rows come from "
                 "more than one copy, Source File is the evidence-relative path of the copy "
                 "each row came from; otherwise the column is left out.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*'),
        "output_types": "standard",
        "artifact_icon": "smartphone",
        "sample_data": {
            "anne_a15": "Android 15 | com.sec.android.sdhms | 322 rows",
            "galaxys10_a10": "Android 10 | com.sec.android.sdhms | 567 rows",
            "samsunga53_a14": "Android 14 | com.sec.android.sdhms | 37 rows",
            "s20fe_a13": "Android 13 | com.sec.android.sdhms | 159 rows, /data/log and media/0/log copies 0 rows",
            "samsungs20_a13": "Android 13 | com.sec.android.sdhms | 42 rows",
            "sharon_a14": "Android 14 | com.sec.android.sdhms | 69 rows",
        },
    },
    "sdhmsBatteryEventHistory": {
        "name": "SDHMS Battery Event History",
        "description": "Battery events from the sec_batterystats_history database of com.sec.android.sdhms (BATTERY_EVENT_HISTORY table). Event type "
                       "and value are stored as integers whose meaning is not established, "
                       "so they are reported as stored.",
        "author": "@abrignoni, @AlexisBrignoni, Claude",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Update Time is update_time read as Unix milliseconds. Where the table has no id column the ID column is empty. "
                 "Files named sec_batterystats_history are read from the app's databases "
                 "folder and from any folder named log. Storage views of the app database "
                 "that read the same are read once, and a copy that does not open is logged "
                 "and skipped. In SamsungDeviceHealthManagerService 1.0.0 (versionCode 33, "
                 "decompiled from the s20fe_a13 image; other versions were not checked), "
                 "dumping the service with dumpsys sdhms (no argument, -a or power) copies "
                 "the database, its -wal and its -shm to /data/log, overwriting files of "
                 "the same name. The copy is a plain file copy made while the service runs, "
                 "with no checkpoint first, and if one of the three files cannot be copied "
                 "the later ones are skipped. Whether a copy reads as the database did at "
                 "the dump was not tested. On s20fe_a13 a byte-identical copy (main file, "
                 "-wal and -shm) is also under media/0/log; what writes it was not "
                 "established. App databases are read first, then the other copies in path "
                 "order. A row equal in every column to a row an earlier copy gave is listed "
                 "once. Rows from more than one copy are covered by unit tests on built "
                 "databases; the log copies on s20fe_a13 hold 0 rows. When rows come from "
                 "more than one copy, Source File is the evidence-relative path of the copy "
                 "each row came from; otherwise the column is left out.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*'),
        "output_types": "standard",
        "artifact_icon": "battery",
        "sample_data": {
            "anne_a15": "Android 15 | com.sec.android.sdhms | 232 rows",
            "galaxys10_a10": "Android 10 | com.sec.android.sdhms | 362 rows",
            "samsunga53_a14": "Android 14 | com.sec.android.sdhms | 23 rows",
            "s20fe_a13": "Android 13 | com.sec.android.sdhms | 417 rows, /data/log and media/0/log copies 0 rows",
            "samsungs20_a13": "Android 13 | com.sec.android.sdhms | 225 rows",
            "sharon_a14": "Android 14 | com.sec.android.sdhms | 67 rows",
        },
    },
    "sdhmsBatterySystemHistory": {
        "name": "SDHMS Battery System History",
        "description": "System power drain in time windows from the sec_batterystats_history database of com.sec.android.sdhms (SYSTEM_HISTORY table). The drain type is stored as a raw integer and is reported "
                       "as-is.",
        "author": "@abrignoni, @AlexisBrignoni, Claude",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Window Start and Window End are start_time and end_time read as Unix "
                 "milliseconds. Used Time is the used_time column as stored. Its unit is not "
                 "established. On samsungs20_a13, the 38 rows of one Drain Type hold values close "
                 "to the window length in seconds, and the 10 rows of the other hold about 158 to "
                 "1,001 times that length. On galaxys10_a10 no Drain Type follows that pattern, "
                 "so do not carry it to another image. "
                 "Files named sec_batterystats_history are read from the app's databases "
                 "folder and from any folder named log. Storage views of the app database "
                 "that read the same are read once, and a copy that does not open is logged "
                 "and skipped. In SamsungDeviceHealthManagerService 1.0.0 (versionCode 33, "
                 "decompiled from the s20fe_a13 image; other versions were not checked), "
                 "dumping the service with dumpsys sdhms (no argument, -a or power) copies "
                 "the database, its -wal and its -shm to /data/log, overwriting files of "
                 "the same name. The copy is a plain file copy made while the service runs, "
                 "with no checkpoint first, and if one of the three files cannot be copied "
                 "the later ones are skipped. Whether a copy reads as the database did at "
                 "the dump was not tested. On s20fe_a13 a byte-identical copy (main file, "
                 "-wal and -shm) is also under media/0/log; what writes it was not "
                 "established. App databases are read first, then the other copies in path "
                 "order. A row equal in every column to a row an earlier copy gave is listed "
                 "once. Rows from more than one copy are covered by unit tests on built "
                 "databases; the log copies on s20fe_a13 hold 0 rows. When rows come from "
                 "more than one copy, Source File is the evidence-relative path of the copy "
                 "each row came from; otherwise the column is left out.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*'),
        "output_types": "standard",
        "artifact_icon": "cpu",
        "sample_data": {
            "anne_a15": "Android 15 | com.sec.android.sdhms | 490 rows",
            "galaxys10_a10": "Android 10 | com.sec.android.sdhms | 577 rows",
            "samsunga53_a14": "Android 14 | com.sec.android.sdhms | 36 rows",
            "s20fe_a13": "Android 13 | com.sec.android.sdhms | 169 rows, /data/log and media/0/log copies 0 rows",
            "samsungs20_a13": "Android 13 | com.sec.android.sdhms | 48 rows",
            "sharon_a14": "Android 14 | com.sec.android.sdhms | 83 rows",
        },
    },
}

import sqlite3
from collections import Counter

from scripts.artifacts.storagePathViews import user_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, does_column_exist_in_db, logfunc

_APP_FOLDER = '/com.sec.android.sdhms/databases/'


def _history_dbs(context):
    '''Every sec_batterystats_history copy, the app's own database first.

    user_files collapses the storage views of the app database (data/data, data/user/0,
    data_mirror) and skips -wal/-shm sidecars. A copy under a log folder is kept as its
    own file.
    '''
    paths = [path for path, _user in user_files(
        context, 'sec_batterystats_history', keep_differing_views=True)]
    return sorted(paths, key=lambda path: (
        _APP_FOLDER not in path.replace('\\', '/'), context.get_relative_path(path)))


def _read_copies(context, table, column_sql, query):
    '''(rows, source paths, several copies) for one table across every copy.

    column_sql(path) returns the select list for that copy. A row
    that an earlier copy already gave is listed as many times as the copy holding it most
    often holds it, so a log copy that repeats the app database adds nothing. Each row
    ends with the evidence-relative path of the copy it was first read from. The paths
    returned are the copies that opened, and several is True when rows came from more
    than one of them.
    '''
    seen = Counter()
    rows = []
    read_paths = []
    for path in _history_dbs(context):
        try:
            columns = column_sql(path)
            records = list(get_sqlite_db_records(path, query.format(columns=columns)))
        except sqlite3.DatabaseError as ex:
            logfunc(f'{table}: {context.get_relative_path(path)} not read ({ex})')
            continue
        read_paths.append(path)
        own = Counter()
        relative = context.get_relative_path(path)
        for record in records:
            values = tuple(record)
            own[values] += 1
            if own[values] > seen[values]:
                seen[values] += 1
                rows.append(values + (relative,))
    rows.sort(key=lambda row: row[0] or 0, reverse=True)
    return rows, read_paths, len({row[-1] for row in rows}) > 1


def _ms_to_utc(value):
    if not value:
        return ''
    return convert_unix_ts_to_utc(int(value) / 1000)


def _finish(rows, paths, several, convert, headers):
    data_list = [convert(row[:-1]) + ((row[-1],) if several else ()) for row in rows]
    if several:
        headers += ('Source File',)
    return headers, data_list, '\n'.join(paths)


# APP_HISTORY columns, in report order. One UI 8.5 and earlier store fg_time and bg_time;
# One UI 9 stores screen_time and p0_top_time..p6_cached_time instead. A column a copy
# lacks is reported empty, so one query reads every layout.
_APP_COLUMNS = ('start_time', 'end_time', 'uid', 'power', 'screen_power', 'fg_time',
                'bg_time', 'cpu_time', 'wakelock_time', 'mobile_packet', 'wifi_packet',
                'wakeup_alarm', 'gps_time', 'audio_time', 'mobile_active', 'bluetooth_scan',
                'screen_time', 'p0_top_time', 'p1_fgs_time', 'p2_fg_time', 'p3_bg_time',
                'p4_ts_time', 'p5_hw_time', 'p6_cached_time', 'sync_time')


@artifact_processor
def sdhmsBatteryAppHistory(context):
    def columns(path):
        present = {str(row[1]).lower() for row in
                   get_sqlite_db_records(path, "PRAGMA table_info('APP_HISTORY')")}
        return ', '.join(name if name in present else "''" for name in _APP_COLUMNS)
    rows, paths, several = _read_copies(context, 'APP_HISTORY', columns, '''
        SELECT {columns}
        FROM APP_HISTORY
        ORDER BY start_time DESC, APP_HISTORY.rowid
    ''')
    data_headers = (
        ('Window Start', 'datetime'),
        ('Window End', 'datetime'),
        'UID',
        'Power',
        'Screen Power',
        'Foreground Time',
        'Background Time',
        'CPU Time',
        'Wakelock Time',
        'Mobile Packets',
        'Wi-Fi Packets',
        'Wakeup Alarms',
        'GPS Time',
        'Audio Time',
        'Mobile Active',
        'Bluetooth Scan',
        'Screen Time',
        'p0_top_time',
        'p1_fgs_time',
        'p2_fg_time',
        'p3_bg_time',
        'p4_ts_time',
        'p5_hw_time',
        'p6_cached_time',
        'Sync Time',
    )
    return _finish(rows, paths, several,
                   lambda row: (_ms_to_utc(row[0]), _ms_to_utc(row[1])) + row[2:], data_headers)


@artifact_processor
def sdhmsBatteryDeviceHistory(context):
    def columns(path):
        # older One UI versions lack the screen_on_count/high_brightness_time/
        # high_refresh_time columns
        if does_column_exist_in_db(path, 'DEVICE_HISTORY', 'screen_on_count'):
            return 'screen_on_count, high_brightness_time, high_refresh_time'
        return "'', '', ''"
    rows, paths, several = _read_copies(context, 'DEVICE_HISTORY', columns, '''
        SELECT start_time, end_time, all_power, screen_power, screen_on_time,
               screen_off_time, screen_on_discharge, screen_off_discharge,
               {columns}
        FROM DEVICE_HISTORY
        ORDER BY start_time DESC
    ''')
    data_headers = (
        ('Window Start', 'datetime'),
        ('Window End', 'datetime'),
        'All Power',
        'Screen Power',
        'Screen On Time',
        'Screen Off Time',
        'Screen On Discharge',
        'Screen Off Discharge',
        'Screen On Count',
        'High Brightness Time',
        'High Refresh Time',
    )
    return _finish(rows, paths, several,
                   lambda row: (_ms_to_utc(row[0]), _ms_to_utc(row[1])) + row[2:], data_headers)


@artifact_processor
def sdhmsBatteryEventHistory(context):
    def columns(path):
        # older One UI versions lack the id column
        return 'id' if does_column_exist_in_db(path, 'BATTERY_EVENT_HISTORY', 'id') else "''"
    rows, paths, several = _read_copies(context, 'BATTERY_EVENT_HISTORY', columns, '''
        SELECT update_time, event_type, event_value, {columns}
        FROM BATTERY_EVENT_HISTORY
        ORDER BY update_time DESC
    ''')
    data_headers = (
        ('Update Time', 'datetime'),
        'Event Type',
        'Event Value',
        'ID',
    )
    return _finish(rows, paths, several,
                   lambda row: (_ms_to_utc(row[0]),) + row[1:], data_headers)


@artifact_processor
def sdhmsBatterySystemHistory(context):
    rows, paths, several = _read_copies(context, 'SYSTEM_HISTORY', lambda path: '', '''
        SELECT start_time, end_time, drain_type, power, used_time{columns}
        FROM SYSTEM_HISTORY
        ORDER BY start_time DESC
    ''')
    data_headers = (
        ('Window Start', 'datetime'),
        ('Window End', 'datetime'),
        'Drain Type',
        'Power',
        'Used Time',
    )
    return _finish(rows, paths, several,
                   lambda row: (_ms_to_utc(row[0]), _ms_to_utc(row[1])) + row[2:], data_headers)
