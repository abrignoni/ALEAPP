__artifacts_v2__ = {
    "critical_event_log": {
        "name": "Critical Event Log",
        "description": "Process crashes, processes not responding, system server starts and package install "
                       "runs from the last 20 entries Android keeps in its critical event log, with the stored "
                       "time or uptime of each. Crash and not-responding rows show the process name when one "
                       "is stored.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Read from data/misc/critical-events/critical_event_log.pb, a protobuf file holding "
                 "repeated events. Event names, field names and process classes are the ones in Android's "
                 "critical_event_log.proto (start_count from the android-17.0.0_r1 version).\n"
                 "The file keeps the last 20 events of all types together, so older ones are gone.\n"
                 "Which clock an event carries depends on the Android build. The source at "
                 "android-13.0.0_r1, 14.0.0_r1, 15.0.0_r1 and 16.0.0_r1 stores the wall clock "
                 "(System.currentTimeMillis), shown as Timestamp. The source at android-17.0.0_r1 stores "
                 "the uptime (SystemClock.uptimeMillis), shown as Uptime (ms): milliseconds since the "
                 "device booted, not counting time in deep sleep. Two Android 16 Pixel images "
                 "(hc_pixel8pro_a16 and dragna_pixel9a_a16) hold uptimes too. An uptime is not a date, so Timestamp is blank on those rows, and Uptime (ms) is "
                 "blank on rows with a wall-clock time. A stored "
                 "value below 1,000,000,000,000 (31 years of uptime, or 9 September 2001 as a date) is "
                 "treated as an uptime; a device clock set before that date would be shown as one.\n"
                 "Log Position is the order in the file, 1 being the oldest entry. Uptime starts again at "
                 "each boot, so order uptime rows by Log Position.\n"
                 "anr: the process stopped responding; Detail is the stored subject. java_crash: Detail is "
                 "the exception class. native_crash: no detail is stored. UID and PID are as stored, "
                 "including -1. A row alone does not show that a person was using the app: stored "
                 "subjects include broadcasts and services as well as input timeouts.\n"
                 "system_server_started: written when the system server finishes starting its services. "
                 "start_count, where stored, is described in the android-17.0.0_r1 proto as the number of "
                 "system server starts since the last reboot.\n"
                 "install_packages: written when the package manager begins a set of install requests, "
                 "before it checks them. It names no package and does not show the install succeeded.\n"
                 "Additional Fields holds only start_count and the uuid of a watchdog event, so it is blank "
                 "otherwise.\n"
                 "watchdog, half_watchdog and excessive_binder_calls are mapped from the proto. None of the 35 "
                 "images read on 2026-12-12 that hold this file had one, so those rows are exercised only by a "
                 "unit test with made-up values.\n"
                 "References, at pinned commits. "
                 "Event and field names: "
                 "https://android.googlesource.com/platform/frameworks/base/+/"
                 "94b4c163b7dfe5ce3607f7bb8456f9573f7de57d/"
                 "proto/src/criticalevents/critical_event_log.proto#50; "
                 "wall clock in android-16.0.0_r1: "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/"
                 "99b01a65cc4c104933788b3143285ab6bae65827/"
                 "services/core/java/com/android/server/criticalevents/CriticalEventLog.java#L144; "
                 "uptime in android-17.0.0_r1: "
                 "https://android.googlesource.com/platform/frameworks/base/+/"
                 "94b4c163b7dfe5ce3607f7bb8456f9573f7de57d/"
                 "services/core/java/com/android/server/criticalevents/CriticalEventLog.java#146; "
                 "what uptime counts: "
                 "https://android.googlesource.com/platform/frameworks/base/+/"
                 "94b4c163b7dfe5ce3607f7bb8456f9573f7de57d/"
                 "core/java/android/os/SystemClock.java#58; "
                 "limit of 20 events: "
                 "https://android.googlesource.com/platform/frameworks/base/+/"
                 "94b4c163b7dfe5ce3607f7bb8456f9573f7de57d/"
                 "services/core/java/com/android/server/criticalevents/CriticalEventLog.java#118; "
                 "start_count: "
                 "https://android.googlesource.com/platform/frameworks/base/+/"
                 "94b4c163b7dfe5ce3607f7bb8456f9573f7de57d/"
                 "proto/src/criticalevents/critical_event_log.proto#75; "
                 "system server start: "
                 "https://android.googlesource.com/platform/frameworks/base/+/"
                 "94b4c163b7dfe5ce3607f7bb8456f9573f7de57d/"
                 "services/java/com/android/server/SystemServer.java#1054; "
                 "package install: "
                 "https://android.googlesource.com/platform/frameworks/base/+/"
                 "94b4c163b7dfe5ce3607f7bb8456f9573f7de57d/"
                 "services/core/java/com/android/server/pm/InstallPackageHelper.java#1089",
        "paths": ('*/misc/critical-events/critical_event_log.pb',),
        "output_types": "standard",
        "artifact_icon": "alert-octagon",
        "sample_data": {
            "anne_a15": "Android 15 | 8 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | 20 rows",
            "emu_a15_oss2_v1": "Android 15 | 5 rows",
            "emu_a15_oss2_v2": "Android 15 | 11 rows",
            "emu_a15_oss2_v3": "Android 15 | 12 rows",
            "emu_a15_oss_v1": "Android 15 | 19 rows",
            "emu_a15_oss_v2": "Android 15 | 20 rows",
            "emu_a15_oss_v3": "Android 15 | 20 rows",
            "emu_a15_oss_v4": "Android 15 | 20 rows",
            "emu_a15_oss_v5": "Android 15 | 20 rows",
            "emu_a15_oss_v6": "Android 15 | 20 rows",
            "emu_a15_oss_v7": "Android 15 | 20 rows",
            "emu_a15_oss_v8": "Android 15 | 20 rows",
            "emu_a15_oss_v9": "Android 15 | 20 rows",
            "emu_a15_oss_v10": "Android 15 | 20 rows",
            "emu_a15_oss_v11": "Android 15 | 20 rows",
            "emu_a15_oss_v12": "Android 15 | 20 rows",
            "emu_a15_oss_v13": "Android 15 | 20 rows",
            "emu_a15_oss_v14": "Android 15 | 20 rows",
            "emu_a15_oss_v15": "Android 15 | 20 rows",
            "emu_a15_oss_v16": "Android 15 | 20 rows",
            "emu_a15_oss_v17": "Android 15 | 20 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 20 rows",
            "hc_pixel8pro_a17": "Android 17 | 20 rows",
            "hickman_a13": "Android 13 | 4 rows",
            "kevin_pocox7_a15": "Android 15 | 20 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 20 rows",
            "russell_a14": "Android 14 | 20 rows",
            "russell_pixel6a_a13": "Android 13 | 20 rows",
            "s20fe_a13": "Android 13 | 2 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 20 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 20 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 1 row",
            "sharon_a13": "Android 13 | 20 rows",
            "sharon_a14": "Android 14 | 20 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
}

import struct
from datetime import datetime, timedelta, timezone

from google.protobuf.message import DecodeError

from scripts import blackboxprotobuf
from scripts.ilapfuncs import artifact_processor, logfunc

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

_INT = {'type': 'int', 'name': ''}
_BYTES = {'type': 'bytes', 'name': ''}

# CriticalEventProto's oneof: field number -> event name, and each event's fields in number order
# from 1. native_crash has no text field, so its process is field 1 and not field 2.
_EVENTS = {
    '2': 'watchdog',
    '3': 'half_watchdog',
    '4': 'anr',
    '5': 'java_crash',
    '6': 'native_crash',
    '7': 'system_server_started',
    '8': 'install_packages',
    '9': 'excessive_binder_calls',
}
_FIELDS = {
    'watchdog': ('subject', 'uuid'),
    'half_watchdog': ('subject',),
    'anr': ('subject', 'process', 'pid', 'uid', 'process_class'),
    'java_crash': ('exception_class', 'process', 'pid', 'uid', 'process_class'),
    'native_crash': ('process', 'pid', 'uid', 'process_class'),
    'system_server_started': ('start_count',),
    'install_packages': (),
    'excessive_binder_calls': ('uid',),
}
_TEXT_FIELDS = ('subject', 'exception_class', 'process', 'uuid')
_PROCESS_CLASS = {0: 'PROCESS_CLASS_UNKNOWN', 1: 'DATA_APP', 2: 'SYSTEM_APP', 3: 'SYSTEM_SERVER'}

# Below this a stored time is read as an uptime: 31 years of it, or September 2001 as a date.
_WALL_CLOCK_FLOOR_MS = 1_000_000_000_000

_DECODE_ERRORS = (DecodeError, ValueError, TypeError, IndexError, KeyError, OverflowError,
                  struct.error)


def _decode(data, types):
    return blackboxprotobuf.decode_message(data, types)[0]


def _last(value):
    '''The last value of a field written once by Android, as protobuf readers take it.'''
    return value[-1] if isinstance(value, list) else value


def _event(data):
    '''(stored time, event name, {field name: value}) of one CriticalEventProto.'''
    message = _decode(data, {'1': dict(_INT), **{number: dict(_BYTES) for number in _EVENTS}})
    stored_time = _last(message.get('1'))
    for number, name in _EVENTS.items():
        if number not in message:
            continue
        names = {str(key): field for key, field in enumerate(_FIELDS[name], 1)}
        types = {key: dict(_BYTES if field in _TEXT_FIELDS else _INT) for key, field in names.items()}
        body = _decode(_last(message[number]), types)
        fields = {}
        for key, field in names.items():
            if key in body:
                value = _last(body[key])
                fields[field] = value.decode('utf-8', 'replace') if field in _TEXT_FIELDS else value
        return stored_time, name, fields
    others = ', '.join(sorted(key for key in message if key != '1'))
    return stored_time, f'field {others} (not in the proto read)' if others else '', {}


def _row(stored_time, name, fields, position):
    timestamp = uptime = ''
    if stored_time is not None:
        if stored_time >= _WALL_CLOCK_FLOOR_MS:
            timestamp = _EPOCH + timedelta(milliseconds=stored_time)
        else:
            uptime = stored_time
    process_class = fields.get('process_class', '')
    extra = '; '.join(f'{key}: {fields[key]}' for key in ('start_count', 'uuid') if key in fields)
    return (timestamp, uptime, name, fields.get('process', ''),
            fields.get('subject', fields.get('exception_class', '')),
            fields.get('uid', ''), fields.get('pid', ''),
            _PROCESS_CLASS.get(process_class, process_class), extra, position)


@artifact_processor
def critical_event_log(context):
    data_headers = (('Timestamp', 'datetime'), ('Uptime (ms)', 'number'), 'Event', 'Process', 'Detail',
                    'UID', 'PID', 'Process Class', 'Additional Fields', ('Log Position', 'number'))
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith('critical_event_log.pb'):
            continue
        sources.append(file_found)
        shown = context.get_relative_path(file_found)
        try:
            with open(file_found, 'rb') as handle:
                events = _decode(handle.read(), {'1': dict(_BYTES)}).get('1', [])
        except (OSError, *_DECODE_ERRORS) as error:
            logfunc(f'Critical Event Log: could not read {shown} ({type(error).__name__})')
            continue
        for position, data in enumerate(events if isinstance(events, list) else [events], 1):
            try:
                data_list.append(_row(*_event(data), position))
            except _DECODE_ERRORS as error:
                logfunc(f'Critical Event Log: could not read entry {position} of {shown} '
                        f'({type(error).__name__})')

    return data_headers, data_list, '\n'.join(sources)
