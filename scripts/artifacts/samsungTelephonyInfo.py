__artifacts_v2__ = {
    "get_samsung_radio_events": {
        "name": "Samsung Radio Events",
        "description": "Airplane mode states, radio power-off steps and other radio events that Samsung's telephony "
                       "code records in telephony_database_slot<n>.db, one file per SIM slot.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "Meanings are from the decompiled telephony-common.jar of galaxys10_a10, sharon_a13 and sharon_a14 "
                 "(Android 10, 13 and 14) and the TeleService.apk of sharon_a14. The code of other Android versions "
                 "was not read. Local Time is the device's clock in its own time zone when the row was written, "
                 "stored with no zone, so it is text and is not converted. The clock can be set back, so rows are "
                 "listed in Row ID order within each slot. Row IDs start again in each slot's file.\n"
                 "Event is the stored key. Detail is the stored text; if a row has more than one value they are "
                 "joined with a semicolon.\n"
                 "airplane_mode_status is the state at that moment, not proof that someone switched it. In the "
                 "Android 14 code it is written when the mode changes and also each time the phone service starts, "
                 "so a repeated state fits a restart. In the Android 10 code it is written on the airplane mode "
                 "broadcast. It is only written to the first slot's database.\n"
                 "shutdown is Samsung's name for the key and does not by itself mean the phone was turned off. "
                 "hangupAndPowerOff and 'Wait up to 10s for data to disconnect' are steps in turning the radio off, "
                 "which also happens when airplane mode goes on. requestShutdown is written when the phone service "
                 "is told to shut the radios down, and the Android 14 code then marks the device as shutting down.\n"
                 "nr_mode_changed is a request to set the 5G mode, with the package that asked for it. The Android "
                 "13 code writes it before the request is carried out, so it does not show that the mode changed. "
                 "The mode number is as stored. ril_monitor_reset_rild, in the Android 14 code, is written just "
                 "before the code restarts the radio process. No tested image has one.\n"
                 "Before each new row the code deletes the oldest one of that key once the limit is reached: 50 for "
                 "airplane_mode_status, 4 for shutdown, 10 for the other two. A missing event is not evidence that "
                 "nothing happened.\n"
                 "Network time rows are in Samsung Network Time Updates. Five keys are left out. "
                 "set_preferred_network_mode, allow_nettype_list and tmo_device_config hold network type and "
                 "carrier configuration values. geolocation_default_value is a marker that a default was set once. "
                 "The code that writes multi_time_zone_popup was not found in the files read. A key not named here "
                 "is reported as stored.\n"
                 "Slot is the number in the file name, counted from 0. Android User held 0 on every row of the "
                 "tested images.",
        "paths": ('*/com.android.phone/databases/telephony_database_slot*.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "radio",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 24 rows",
            "anne_a15": "Android 15 | 58 rows",
            "cookbook_a11": "Android 11 | 5 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows (file not present)",
            "falken_a326u_a13": "Android 13 | 30 rows",
            "galaxys10_a10": "Android 10 | 9 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "kevin_pocox7_a15": "Android 15 | 0 rows (file not present)",
            "pixel3_a12": "Android 12 | 0 rows (file not present)",
            "pixel7a_a14": "Android 14 | 0 rows (file not present)",
            "russell_a14": "Android 14 | 0 rows (file not present)",
            "russell_pixel6a_a13": "Android 13 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 54 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 22 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 45 rows",
            "samsunga53_a14": "Android 14 | 13 rows",
            "samsungs20_a13": "Android 13 | 58 rows",
            "sharon_a13": "Android 13 | 31 rows",
            "sharon_a14": "Android 14 | 60 rows",
        },
    },
    "get_samsung_nitz": {
        "name": "Samsung Network Time Updates",
        "description": "Time messages received from the mobile network (NITZ), with the network's UTC offset and the "
                       "operator read when the row was written, from Samsung's telephony_database_slot<n>.db.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-25",
        "last_update_date": "2026-12-25",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "Meanings are from the decompiled telephony-common.jar of galaxys10_a10, sharon_a13 and sharon_a14 "
                 "(Android 10, 13 and 14). The code of other Android versions was not read. Network Time is the "
                 "time the network sent, which the code reads as UTC, so it does not depend on the phone's clock. "
                 "Network UTC Offset and Daylight Saving Hours are from the same message: the code reads the offset "
                 "in quarter hours and the other in hours.\n"
                 "Operator is the network's MCC and MNC as stored, blank where the code had none. Operator, "
                 "Automatic Time Zone and Automatic Time are read when the row is written, which the code "
                 "schedules for 2 minutes after the message. Recorded (Local Time) is the device's clock in its own "
                 "time zone at that point, stored with no zone, so it is text and is not converted. It can be many "
                 "minutes after Network Time; that gap is not a measure of clock error.\n"
                 "Phone Started (Estimated) is Network Time minus the time the phone had been running when the "
                 "message arrived, which the row also stores. Messages of one start agreed within 37 seconds on the "
                 "tested images. It is blank where the row does not have the running time, as on galaxys10_a10.\n"
                 "Before each new row the code deletes the oldest one once a slot has 50, so this is a recent "
                 "window. The row does not say where the phone was: the offset and operator are the network's.\n"
                 "Slot is the number in the file name, counted from 0. On every row of the images listed for this "
                 "artifact Slot held 0, Android User held 0, Automatic Time Zone held ON and Automatic Time held "
                 "ON. A phone using a second SIM can have rows for slot 1. Daylight Saving Hours held one value on "
                 "some images.",
        "paths": ('*/com.android.phone/databases/telephony_database_slot*.db*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 13 rows",
            "anne_a15": "Android 15 | 50 rows",
            "cookbook_a11": "Android 11 | 15 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows (file not present)",
            "falken_a326u_a13": "Android 13 | 50 rows",
            "galaxys10_a10": "Android 10 | 21 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows (file not present)",
            "kevin_pocox7_a15": "Android 15 | 0 rows (file not present)",
            "pixel3_a12": "Android 12 | 0 rows (file not present)",
            "pixel7a_a14": "Android 14 | 0 rows (file not present)",
            "russell_a14": "Android 14 | 0 rows (file not present)",
            "russell_pixel6a_a13": "Android 13 | 0 rows (file not present)",
            "s20fe_a13": "Android 13 | 0 rows (no network time rows)",
            "samsung_a166u_a16_known_20261116": "Android 16 | 4 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 7 rows",
            "samsunga53_a14": "Android 14 | 18 rows",
            "samsungs20_a13": "Android 13 | 32 rows",
            "sharon_a13": "Android 13 | 50 rows",
            "sharon_a14": "Android 14 | 50 rows",
        },
    },
}

import datetime
import re
import sqlite3

from scripts.artifacts.storagePathViews import store_user, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc

SLOT_FILE = re.compile(r'telephony_database_slot(\d+)\.db$')
NITZ = re.compile(r'(\d\d)/(\d\d)/(\d\d),(\d\d):(\d\d):(\d\d)([+-]\d+)(?:,(\d+))?')
NITZ_UPTIME = re.compile(r',(\d+) start=\d+ delay=')  # milliseconds since boot
NITZ_STATUS = re.compile(r'(Operator Numeric|AutoTimezone|AutoTime): ([^,]*)')
SETTING_KEYS = {'set_preferred_network_mode', 'allow_nettype_list', 'tmo_device_config', 'geolocation_default_value',
                'multi_time_zone_popup'}
QUERY = 'select date, key, value1, value2, value3, value4, value5, _id from telephony_info order by _id'


def _rows(context, wanted):
    """(date, key, values, row id, slot, user) of the rows whose key is wanted, rows two copies share once."""
    file_rows = {}
    for path in map(str, unique_files(context, keep_differing_views=True)):
        slot = SLOT_FILE.search(path)
        if not slot or not does_table_exist_in_db(path, 'telephony_info'):
            continue
        user = store_user(context.get_relative_path(path))
        rows = []
        file_rows[path] = rows
        try:
            for date, key, *values, row_id in get_sqlite_db_records(path, QUERY):
                if wanted(key):
                    rows.append((date, key, tuple(value for value in values if value), row_id, slot.group(1), user))
        except sqlite3.DatabaseError as error:
            logfunc(f'Stopped reading {context.get_relative_path(path)}: {error}')
    return union_view_rows(context, file_rows.items()), '\n'.join(file_rows)


def _network_time(text):
    """(UTC time, offset, daylight saving hours) of a NITZ line, blank for what it does not hold."""
    match = NITZ.search(text)
    if not match:
        return '', '', ''
    year, *rest = (int(part) for part in match.groups()[:6])
    quarters = int(match.group(7))
    offset = f'{"-" if quarters < 0 else "+"}{abs(quarters) // 4:02}:{abs(quarters) % 4 * 15:02}'
    try:
        stamp = datetime.datetime(2000 + year, *rest, tzinfo=datetime.timezone.utc)
    except ValueError:
        logfunc('Samsung network time: a value is not a date and is left blank')
        stamp = ''
    return stamp, offset, int(match.group(8)) if match.group(8) else ''


def _started(stamp, text):
    uptime = NITZ_UPTIME.search(text)
    if not stamp or not uptime:
        return ''
    return (stamp - datetime.timedelta(milliseconds=int(uptime.group(1)))).replace(microsecond=0)


@artifact_processor
def get_samsung_radio_events(context):
    headers = ('Local Time', 'Event', 'Detail', 'Row ID', 'Slot', 'Android User')
    rows, source = _rows(context, lambda key: key != 'nitz_status' and key not in SETTING_KEYS)
    return headers, [(date, key, '; '.join(values), *rest) for date, key, values, *rest in rows], source


@artifact_processor
def get_samsung_nitz(context):
    headers = (('Network Time', 'datetime'), ('Phone Started (Estimated)', 'datetime'), 'Recorded (Local Time)',
               'Network UTC Offset', 'Daylight Saving Hours', 'Operator', 'Automatic Time Zone', 'Automatic Time',
               'Row ID', 'Slot', 'Android User')
    rows, source = _rows(context, lambda key: key == 'nitz_status')
    data_list = []
    for date, _key, values, *rest in rows:
        text = '; '.join(values)
        stamp, offset, daylight = _network_time(text)
        status = dict(NITZ_STATUS.findall(text))
        operator = status.get('Operator Numeric', '')
        data_list.append((stamp, _started(stamp, text), date, offset, daylight,
                          '' if operator == 'null' else operator, status.get('AutoTimezone', ''),
                          status.get('AutoTime', ''), *rest))
    return headers, data_list, source
