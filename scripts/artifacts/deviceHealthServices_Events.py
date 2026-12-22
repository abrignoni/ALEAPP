__artifacts_v2__ = {
    "deviceHealthStateChanges": {
        "name": "Device Health - Screen, Airplane Mode and Do Not Disturb",
        "description": "Screen on and off, airplane mode and Do Not Disturb records from Device Health "
                       "Services' battery_event.db, each with the time and the UTC offset it was stored with.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per row of the screen_events, airplane_events and dnd_events tables. Timestamp is "
                 "timestamp_millis, read as Unix milliseconds in UTC. UTC Offset is the timezone column, a "
                 "number of milliseconds, shown as hours and minutes; it is not applied to Timestamp. State is "
                 "On for 1 and Off for 0, and any other value is shown as stored. The meaning was read from "
                 "the app, decompiled from the copy preinstalled on hc_pixel8pro_a16 and the newer "
                 "one installed on hc_pixel8pro_a17: the screen value is 1 when any display reports "
                 "state 2 (Display.STATE_ON), the airplane value is 1 when the airplane_mode_on setting is not "
                 "0, and the Do Not Disturb value is 1 when the zen_mode setting is not 0. A row shows what the "
                 "app read when it recorded the change, not who or what caused it. The time can trail the "
                 "change: on dragna_pixel9a_a16, hc_pixel8pro_a16 and hc_pixel8pro_a17 most screen rows inside the "
                 "period UsageStats covers follow a UsageStats screen event of the same state, by seconds in most "
                 "cases and by more than an hour in the longest. A change with no row is not "
                 "evidence that it did not happen. The app deletes older rows from all three tables. When an "
                 "extraction holds copies of the database that differ, each is read and a row they share is "
                 "reported once.",
        "paths": ('*/com.google.android.apps.turbo/databases/battery_event.db*',),
        "output_types": "standard",
        "artifact_icon": "device-mobile",
        "sample_data": {
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.turbo | 612 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.turbo vc 10272287 | 81 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.apps.turbo | 160 rows",
        },
    },
    "deviceHealthForegroundScreens": {
        "name": "Device Health - Foreground App Samples",
        "description": "The app and activity of the most recent running task, as Device Health Services stored them with "
                       "a temperature reading in the AppThermal table of turbo_db.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per AppThermal row. Timestamp is read as Unix milliseconds in UTC. Package, Top "
                 "Activity and Base Activity are stored as text. In the app, decompiled from the copy "
                 "preinstalled on hc_pixel8pro_a16 and the newer one installed on hc_pixel8pro_a17, they come from the first task ActivityManager.getRunningTasks returns: its top activity, the "
                 "package of that activity, and the activity the task was started with. Temperature is "
                 "temperatureCelsius as stored; which sensor it comes from was not established. The app stores no "
                 "row for packages on a configured list or when there is no top activity. These are "
                 "samples, so a row shows what was on top at that moment, not when an app was opened or for how "
                 "long it was used, and time without rows is not evidence that the device was idle. On "
                 "dragna_pixel9a_a16, most samples taken while UsageStats covered the period named "
                 "the package UsageStats last recorded as resumed. Other tables of "
                 "the same database are not reported: Temperature, ThermalTierHistory and ThermalEventHistory hold "
                 "device temperatures and name no app, TopActivityData holds counts per activity, "
                 "AppWakeLockData holds wake locks per app and not what was on screen, and the meaning of the "
                 "numbers in DeviceHealthLeversEvent was not established. On russell_a14 the database has no AppThermal table. When an extraction holds copies of the database that differ, each is read "
                 "and a row they share is reported once.",
        "paths": ('*/com.google.android.apps.turbo/databases/turbo_db*',),
        "output_types": "standard",
        "artifact_icon": "app-window",
        "sample_data": {
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.turbo | 282 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.turbo vc 10272287 | 1014 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.apps.turbo | 1014 rows",
        },
    },
}

import sqlite3
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

_STATE_TABLES = (
    ('screen_events', 'Screen'),
    ('airplane_events', 'Airplane mode'),
    ('dnd_events', 'Do Not Disturb'),
)
_STATES = {0: 'Off', 1: 'On'}


def _query(db, table, sql, path):
    """Rows of sql on one copy of a database; none when it has no such table, or when the query fails (logged)."""
    try:
        if not db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,)).fetchone():
            return []
        return db.execute(sql).fetchall()
    except sqlite3.Error as error:
        logfunc(f'Device Health Services: query failed on {path}: {error}')
        return []


def _time(value):
    """Unix milliseconds as a UTC time, or blank when the stored value is not a number."""
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(milliseconds=value) if value else ''
    except (OverflowError, TypeError):
        return ''


def _offset(value):
    """A UTC offset in milliseconds as +HH:MM, or the value as stored when it is not one."""
    if not isinstance(value, int):
        return '' if value is None else value
    hours, minutes = divmod(abs(value) // 60000, 60)
    return f"{'-' if value < 0 else '+'}{hours:02d}:{minutes:02d}"


def _read(context, name, reader):
    """(rows, source paths) of every copy of the database called name, through reader(db, path, user)."""
    file_rows = []
    for path, user in user_files(context, name, keep_differing_views=True):
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        try:
            file_rows.append((path, reader(db, context.get_relative_path(path), user)))
        finally:
            db.close()
    return union_view_rows(context, file_rows), '\n'.join(path for path, _rows in file_rows)


def _state_rows(db, path, user):
    rows = []
    for table, label in _STATE_TABLES:
        for stamp, state, offset in _query(
                db, table, f'SELECT timestamp_millis, state, timezone FROM {table}', path):
            rows.append((_time(stamp), label, _STATES.get(state, state), _offset(offset), user))
    return rows


def _sample_rows(db, path, user):
    return [(_time(stamp), package, top, base, temperature, user)
            for stamp, package, top, base, temperature in _query(
                db, 'AppThermal',
                'SELECT timestamp, packageName, topActivity, baseActivity, temperatureCelsius FROM AppThermal', path)]


@artifact_processor
def deviceHealthStateChanges(context):
    data_headers = (('Timestamp', 'datetime'), 'Setting', 'State', 'UTC Offset', 'Android User')
    data_list, source_path = _read(context, 'battery_event.db', _state_rows)
    data_list.sort(key=lambda row: str(row[0]))
    return data_headers, data_list, source_path


@artifact_processor
def deviceHealthForegroundScreens(context):
    data_headers = (('Timestamp', 'datetime'), 'Package', 'Top Activity', 'Base Activity', 'Temperature (C)',
                    'Android User')
    data_list, source_path = _read(context, 'turbo_db', _sample_rows)
    data_list.sort(key=lambda row: str(row[0]))
    return data_headers, data_list, source_path
