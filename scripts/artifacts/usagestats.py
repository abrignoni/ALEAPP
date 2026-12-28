# pylint: disable=E0606,E1101,W0311,W0702,W1309
__artifacts_v2__ = {
    "get_usagestats": {
        "name": "Usage Stats",
        "description": (
            "Package usage records, device configuration records and event-log entries read "
            "from the Android UsageStats XML and protobuf stores."
        ),
        "author": "Alexis Brignoni, @AlexisBrignoni, Codex",
        "creation_date": "2020-02-25",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Device Activity",
        "notes": (
            "Usage Type names the record kind a row was read from: 'packages' and "
            "'configurations' are per-interval aggregates written by the platform, "
            "'event-log' rows are individually recorded events. Interval is set to daily, "
            "weekly, monthly or yearly when exactly one directory component beneath the "
            "selected store folder has that exact name. No match or multiple matching "
            "components leave Interval empty; host folders and file names are excluded. On "
            "emu_a15_usagestats_known_20261207 every packages and configurations record appears "
            "once in each of the four interval folders and event-log rows are in the daily "
            "folder only, so rows repeated across intervals are not separate occurrences there. "
            "Event Type "
            "shows the name of the UsageEvents.Event constant whose value matches the "
            "stored numeric 'type' field; a value with no matching constant is shown as "
            "stored. The names for values the public reference does not list are the hidden "
            "constants in frameworks/base core/java/android/app/usage/UsageEvents.java at "
            "android-14.0.0_r1 (lines 90 to 344); other Android releases were not compared. "
            "The "
            "constant name is the platform's label for a recorded transition and does not by "
            "itself establish what a person did: ACTIVITY_RESUMED records an activity moving "
            "to the foreground, and SCREEN_INTERACTIVE records the screen entering an "
            "interactive state, which is a separate constant from KEYGUARD_SHOWN and "
            "KEYGUARD_HIDDEN and therefore does not record keyguard (lock) state. "
            "Timestamps are rendered in UTC. Each stored time is an offset from the interval "
            "file's numeric name (its begin time) and is added to it with its sign, as the "
            "platform's readers do (frameworks/base services/usage at android-15.0.0_r1, "
            "https://android.googlesource.com/platform/frameworks/base/+/"
            "4e43ad12e1b211f15152e9c5b16b0fe88e6b93f3/services/usage/java/com/android/server/"
            "usage/: UsageStatsXmlV1.java lines 93, 97, 104, 191 and 214; UsageStatsProto.java "
            "lines 107, 134, 143, 151 and 277; UsageStatsProtoV2.java lines 63, 84, 92, 100, "
            "215 and 251); "
            "all four timestamp columns are converted the same way. A result at or before the "
            "epoch (0 ms) is left empty; a result after it is shown as computed, so a 1970 date "
            "is possible, though none occurs on the 12 images in sample_data. Android 10's "
            "writer stores a time it never set (0) as minus the begin time "
            "(UsageStatsProto.java at android-10.0.0_r1, lines 332 to "
            "346, https://android.googlesource.com/platform/frameworks/base/+/"
            "57bb140be9e48cf08acba131f7463e461777bb8e/services/usage/java/com/android/server/"
            "usage/UsageStatsProto.java); the android-15.0.0_r1 writer leaves such a time out of "
            "the file (UsageStatsProtoV2.java, lines 305 to 314). On galaxys10_a10, 1,629 daily "
            "package records give a last-active result at or before the epoch: 425 exactly at "
            "it and 1,204 between 3,796 and 12,420 ms before it; why those 1,204 differ from "
            "minus the file name is not established. For a result of exactly 0, Android 10's "
            "own reader substitutes the begin time as a default (UsageStatsProto.java at "
            "android-10.0.0_r1, lines 148 to 151 for packages and 284 to 287 for "
            "configurations), so another tool may show the begin time there; it is not a "
            "recorded use. None of those 1,629 packages has an "
            "ACTIVITY_RESUMED event in the same daily file, and all 112 daily package records "
            "with a shown time do. Small negative offsets resolve to times shortly before the "
            "interval began; on userb2_a13 the lowest is -44,735 ms, and the android-15.0.0_r1 "
            "writer stores times up to one hour before the begin time (UsageStatsProtoV2.java, "
            "lines 305 to 314). Time Active (sec) is Time Active (ms) "
            "divided by 1000 and cut to whole seconds. The "
            "millisecond units in the column names come from the protobuf field names "
            "(last_time_active_ms, total_time_visible_ms and siblings); the matching XML "
            "attributes carry no unit in their names. "
            "Standby Bucket and Standby Reason are the high and low 16 bits of the single "
            "stored standbyBucket value; that split is applied by this parser and is not "
            "labelled in the file. Event Flags is the stored numeric 'flags' bitmask, "
            "undecoded. "
            "Configuration is shown only on 'configurations' rows and on CONFIGURATION_CHANGE "
            "events. For protobuf stores it lists the fields that are set, by the names the "
            "bundled ConfigurationProto definition gives them (fields 1 to 20); nested messages "
            "are printed in protobuf text format. Fields the definition does not name are shown "
            "as field <number>=<value> and are not decoded: on samsung_a166u_a16_known_20261117 "
            "every event configuration also held field 21=2147483647 and field 22=4294967295, "
            "and their meaning is not established. A 'configurations' row starts with "
            "active=<value> when the record stores its active flag. A CONFIGURATION_CHANGE "
            "event with no stored configuration has an empty cell. The night bits of ui_mode "
            "(mask 0x30: 0x10 night no, 0x20 night yes) and orientation (1 portrait, 2 "
            "landscape) are named from the constants of android.content.res.Configuration "
            "(https://developer.android.com/reference/android/content/res/Configuration); other "
            "values and the rest of ui_mode are shown as stored numbers. For XML stores it is a "
            "JSON object of the record's XML attributes, with no values named; none of the 12 "
            "images in sample_data holds XML usagestats files, so that path was not run. On "
            "samsung_a166u_a16_known_20261117, of 147 CONFIGURATION_CHANGE events, 83 listed one "
            "to four named fields (19 listed ui_mode alone), 62 listed no named field and 2 "
            "listed 16 named fields. Per the "
            "session record, light mode was selected at 06:40:04 UTC on 2026-11-17 and dark "
            "mode at 06:40:32. Events at 06:39:58 and 06:40:26 held ui_mode 0x10 (night no) and "
            "0x20 (night yes), each 6 seconds earlier than the logged action; the two clocks "
            "were not reconciled. The orientation values were not compared with a recorded "
            "rotation; in samsung_a166u_a16_known_20261117 and sharon_a14 every orientation 1 "
            "row has stored width less than height and every orientation 2 row has width "
            "greater than height. "
            "Reference: Google, 'UsageEvents.Event', "
            "https://developer.android.com/reference/android/app/usage/UsageEvents.Event"
        ),
        "paths": ('*/system/usagestats/*', '*/system_ce/*/usagestats*'),
        "output_types": "standard",
        "artifact_icon": "battery",
        "sample_data": {
            "samsung_a166u_a16_known_20261117": "Android 16 | 13885 rows",
            "anne_a15": "Android 15 | 15346 rows",
            "galaxys10_a10": "Android 10 | 11333 rows",
            "hc_pixel8pro_a16": "Android 16 | 6843 rows",
            "kevin_pocox7_a15": "Android 15 | 14995 rows",
            "pixel7a_a14": "Android 14 | 35075 rows",
            "samsunga53_a14": "Android 14 | 4954 rows",
            "samsungs20_a13": "Android 13 | 15053 rows",
            "sharon_a14": "Android 14 | 13398 rows",
            "russell_pixel6a_a13": "Android 13 | 23654 rows",
            "userb2_a13": "Android 13 | 3115 rows",
            "emu_a15_usagestats_known_20261207": "Android 15 | 1827 rows",
        },
    }
}

import datetime
import glob
import json
import os
import scripts.artifacts.usagestats_pb.usagestatsservice_pb2 as usagestatsservice_pb2
import scripts.artifacts.usagestats_pb.usagestatsservice_v2_pb2 as usagestatsservice_v2_pb2
import sqlite3
import xml.etree.ElementTree as ET

from enum import IntEnum
from google.protobuf import text_format
from scripts.ilapfuncs import artifact_processor, logfunc, is_platform_windows


def _str_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.strptime(str(value), '%Y-%m-%d %H:%M:%S').replace(
            tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError):
        return ''


# Names for the numeric event 'type' field. The values 1, 2, 10, 12, 15, 16, 17, 18 and 23
# match the public UsageEvents.Event constants; the remaining names are the platform's own
# labels for the same field (core/java/android/app/usage/UsageEvents.java) and are not part
# of the public API. A name identifies the recorded transition, nothing beyond it.
# Reference: Google, 'UsageEvents.Event',
# https://developer.android.com/reference/android/app/usage/UsageEvents.Event

class EventType(IntEnum):
    NONE = 0
    ACTIVITY_RESUMED = 1  # prev MOVE_TO_FOREGROUND
    ACTIVITY_PAUSED = 2   # prev MOVE_TO_BACKGROUND
    END_OF_DAY = 3
    CONTINUE_PREVIOUS_DAY = 4
    CONFIGURATION_CHANGE = 5
    SYSTEM_INTERACTION = 6
    USER_INTERACTION = 7
    SHORTCUT_INVOCATION = 8
    CHOOSER_ACTION = 9
    NOTIFICATION_SEEN = 10
    STANDBY_BUCKET_CHANGED = 11
    NOTIFICATION_INTERRUPTION = 12
    SLICE_PINNED_PRIV = 13
    SLICE_PINNED = 14
    SCREEN_INTERACTIVE = 15
    SCREEN_NON_INTERACTIVE = 16
    KEYGUARD_SHOWN = 17
    KEYGUARD_HIDDEN = 18
    FOREGROUND_SERVICE_START = 19
    FOREGROUND_SERVICE_STOP = 20
    CONTINUING_FOREGROUND_SERVICE = 21
    ROLLOVER_FOREGROUND_SERVICE = 22
    ACTIVITY_STOPPED = 23
    ACTIVITY_DESTROYED = 24
    FLUSH_TO_DISK = 25
    DEVICE_SHUTDOWN = 26
    DEVICE_STARTUP = 27
    USER_UNLOCKED = 28
    USER_STOPPED = 29
    LOCUS_ID_SET = 30
    APP_COMPONENT_USED = 31

    def __str__(self):
        return self.name # This returns 'KNOWN' instead of 'EventType.KNOWN'


DATA_COLUMNS = (
    'usage_type', 'lastime', 'timeactive', 'last_time_service_used',
    'total_time_service_used', 'last_time_visible', 'total_time_visible',
    'last_time_component_used', 'app_launch_count', 'package', 'types', 'classs',
    'event_flags', 'shortcut_id', 'standby_bucket', 'standby_reason',
    'notification_channel', 'instance_id', 'task_root_package', 'task_root_class',
    'locus_id', 'interaction_category', 'interaction_action', 'source', 'fullatt'
)


# android.content.res.Configuration constants (developer.android.com reference):
# UI_MODE_NIGHT_MASK 0x30, UI_MODE_NIGHT_NO 0x10, UI_MODE_NIGHT_YES 0x20;
# ORIENTATION_PORTRAIT 1, ORIENTATION_LANDSCAPE 2.
_NIGHT = {0x10: 'night no', 0x20: 'night yes'}
_ORIENTATION = {1: 'portrait', 2: 'landscape'}


def _unknown_fields(message):
    """Fields of a message that its bundled definition does not name, as number=value."""
    try:
        from google.protobuf.unknown_fields import UnknownFieldSet  # pylint: disable=import-outside-toplevel
        fields = UnknownFieldSet(message)
    except (ImportError, TypeError, ValueError):
        return []
    parts = []
    for field in fields:
        value = field.data
        if isinstance(value, (bytes, bytearray)):
            value = value.hex()
        elif not isinstance(value, (int, float)):
            value = '<group>'
        parts.append(f"field {field.field_number}={value}")
    return parts


def _config_text(config, active=None):
    """The fields set in a ConfigurationProto, one line, ui_mode night bits and orientation named.

    Fields the bundled definition does not name are added as 'field <number>=<value>'.
    """
    parts = [] if active is None else [f"active={active}"]
    for descriptor, value in config.ListFields():
        values = value if descriptor.label == descriptor.LABEL_REPEATED else [value]
        for item in values:
            if descriptor.message_type is not None:
                text = text_format.MessageToString(item, as_one_line=True, print_unknown_fields=True)
                parts.append(f"{descriptor.name}={{{text}}}")
            elif descriptor.name == 'ui_mode':
                night = _NIGHT.get(item & 0x30)
                parts.append(f"ui_mode={item:#x}" + (f" ({night})" if night else ''))
            elif descriptor.name == 'orientation':
                name = _ORIENTATION.get(item)
                parts.append(f"orientation={item}" + (f" ({name})" if name else ''))
            else:
                parts.append(f"{descriptor.name}={item}")
    parts.extend(_unknown_fields(config))
    return '; '.join(parts)


def _event_config(event):
    """The configuration a CONFIGURATION_CHANGE event carries, or ''."""
    if 'config' not in event.DESCRIPTOR.fields_by_name or not event.HasField('config'):
        return ''
    return _config_text(event.config)


def _insert_data(cursor, **values):
    placeholders = ','.join('?' for _ in DATA_COLUMNS)
    cursor.execute(
        f"INSERT INTO data ({','.join(DATA_COLUMNS)}) VALUES ({placeholders})",
        tuple(values.get(column, '') for column in DATA_COLUMNS)
    )


def _event_type_name(value):
    try:
        return EventType(int(value)).name
    except (ValueError, TypeError):
        return str(value) if value not in (None, '') else ''


def _event_flags_value(value):
    """Return the stored event 'flags' value unchanged.

    The field is a bitmask and the platform's flag names are not part of the public API,
    so the raw value is carried through rather than decoded to a name.
    """
    if value in (None, ''):
        return ''
    return str(value)


def _interval_time(value, interval_begin):
    """Return epoch milliseconds for a stored time, or '' when there is none.

    The platform stores each time as an offset from the interval's begin time (the file's
    numeric name) and reads it back as begin + offset, sign included (UsageStatsXmlV1.java,
    UsageStatsProto.java and UsageStatsProtoV2.java). Android 10's writer stores a time it
    never set (0) as minus the begin time, so a result at or before the epoch is left empty.
    """
    if value in (None, ''):
        return ''
    absolute = interval_begin + int(value)
    return absolute if absolute > 0 else ''


def _duration(value):
    """Return the magnitude of a stored duration or count."""
    if value in (None, ''):
        return ''
    return abs(int(value))


def _field(message, name):
    return getattr(message, name) if message.HasField(name) else ''


def _pool_string(strings, index):
    """Return the pooled string for a stored index.

    The stored index is read as one-based, and an absent or zero index as 'no value'. An
    index that falls outside the pool returns '' instead of raising, so a damaged or
    truncated file does not abort the run.
    """
    if not index:
        return ''
    offset = int(index) - 1
    return strings[offset] if 0 <= offset < len(strings) else ''


def _standby_parts(value):
    if value in (None, ''):
        return '', ''
    numeric = int(value)
    return (numeric & 0xFFFF0000) >> 16, numeric & 0x0000FFFF

def get_string_by_token(packages, token1, token2=0):
    """Resolve a token pair against the per-package string lists in the mappings file."""
    strings = packages.get(token1, None)
    if not strings:
        # The mappings file carries no strings for this token, so it cannot be resolved.
        return ''
    # Optional event token fields are represented by an empty string in the
    # shared field helper. They are not package-name token 0.
    if token2 in (None, ''):
        return ''
    try:
        token2 = int(token2)
    except (TypeError, ValueError):
        return ''
    if token2 == 0:
        # A package token carrying no sub-token resolves to the first string of the entry,
        # which in the observed mappings files holds the package name.
        return strings[0]
    if len(strings) >= token2:
        return strings[token2 - 1]
    logfunc(f'index {token2 - 1} out of range')
    return ''

def ReadUsageStatsV2PbFile(input_path):
    '''Opens file, reads usagestats protobuf and returns IntervalStatsObfuscatedProto object'''
    stats_ob = usagestatsservice_v2_pb2.IntervalStatsObfuscatedProto()

    with open (input_path, 'rb') as f:
        stats_ob.ParseFromString(f.read())
        return stats_ob

def AddV2EntriesToDb(sourced, file_name_int, stats_ob, db, packages):
    cursor = db.cursor()
    # packages
    for usagestat_ob in stats_ob.packages:
        pkg = get_string_by_token(packages, usagestat_ob.package_token)
        _insert_data(
            cursor,
            usage_type='packages',
            lastime=_interval_time(_field(usagestat_ob, 'last_time_active_ms'), file_name_int),
            timeactive=_duration(_field(usagestat_ob, 'total_time_active_ms')),
            last_time_service_used=_interval_time(
                _field(usagestat_ob, 'last_time_service_used_ms'), file_name_int),
            total_time_service_used=_duration(
                _field(usagestat_ob, 'total_time_service_used_ms')),
            last_time_visible=_interval_time(
                _field(usagestat_ob, 'last_time_visible_ms'), file_name_int),
            total_time_visible=_duration(_field(usagestat_ob, 'total_time_visible_ms')),
            last_time_component_used=_interval_time(
                _field(usagestat_ob, 'last_time_component_used_ms'), file_name_int),
            app_launch_count=_duration(_field(usagestat_ob, 'app_launch_count')),
            package=pkg,
            source=sourced,
        )
    #configurations
    for conf in stats_ob.configurations:
        usagetype = 'configurations'
        finalt = ''
        if conf.HasField('last_time_active_ms'):
            finalt = _interval_time(conf.last_time_active_ms, file_name_int)
        tac = ''
        if conf.HasField('total_time_active_ms'):
            tac = abs(conf.total_time_active_ms)
        fullatti_str = _config_text(
            conf.config, conf.active if conf.HasField('active') else None)
        _insert_data(cursor, usage_type=usagetype, lastime=finalt, timeactive=tac,
                     source=sourced, fullatt=fullatti_str)
    #event-log
    usagetype = 'event-log'
    for event in stats_ob.event_log:
        pkg = ''
        classy = ''
        tipes = ''
        finalt = ''
        if event.HasField('time_ms'):
            finalt = _interval_time(event.time_ms, file_name_int)
        if event.HasField('package_token'):
            pkg = get_string_by_token(packages, event.package_token)
        if event.HasField('class_token'):
            classy = get_string_by_token(packages, event.package_token, event.class_token)
        if event.HasField('type'):
            tipes = _event_type_name(event.type)
        event_package_token = _field(event, 'package_token')
        task_root_package_token = _field(event, 'task_root_package_token')
        standby_bucket, standby_reason = _standby_parts(_field(event, 'standby_bucket'))
        interaction_category = ''
        interaction_action = ''
        if event.HasField('interaction_extras'):
            interaction_category = get_string_by_token(
                packages, event_package_token,
                _field(event.interaction_extras, 'category_token'))
            interaction_action = get_string_by_token(
                packages, event_package_token,
                _field(event.interaction_extras, 'action_token'))
        _insert_data(
            cursor,
            usage_type=usagetype,
            lastime=finalt,
            package=pkg,
            types=tipes,
            classs=classy,
            event_flags=_event_flags_value(_field(event, 'flags')),
            shortcut_id=get_string_by_token(
                packages, event_package_token, _field(event, 'shortcut_id_token')),
            standby_bucket=standby_bucket,
            standby_reason=standby_reason,
            notification_channel=get_string_by_token(
                packages, event_package_token, _field(event, 'notification_channel_id_token')),
            instance_id=_field(event, 'instance_id'),
            task_root_package=get_string_by_token(packages, task_root_package_token),
            task_root_class=get_string_by_token(
                packages, task_root_package_token, _field(event, 'task_root_class_token')),
            locus_id=get_string_by_token(
                packages, event_package_token, _field(event, 'locus_id_token')),
            interaction_category=interaction_category,
            interaction_action=interaction_action,
            source=sourced,
            fullatt=_event_config(event),
        )

    db.commit()

def ReadUsageStatsPbFile(input_path):
    '''Opens file, reads usagestats protobuf and returns IntervalStatsProto object'''
    stats = usagestatsservice_pb2.IntervalStatsProto()

    with open (input_path, 'rb') as f:
        stats.ParseFromString(f.read())
        return stats

def AddEntriesToDb(sourced, file_name_int, stats, db):
    cursor = db.cursor()
    # packages
    for usagestat in stats.packages:
        pkg = (_pool_string(stats.stringpool.strings, usagestat.package_index)
               if usagestat.HasField('package_index') else _field(usagestat, 'package'))
        _insert_data(
            cursor,
            usage_type='packages',
            lastime=_interval_time(_field(usagestat, 'last_time_active_ms'), file_name_int),
            timeactive=_duration(_field(usagestat, 'total_time_active_ms')),
            last_time_service_used=_interval_time(
                _field(usagestat, 'last_time_service_used_ms'), file_name_int),
            total_time_service_used=_duration(
                _field(usagestat, 'total_time_service_used_ms')),
            last_time_visible=_interval_time(
                _field(usagestat, 'last_time_visible_ms'), file_name_int),
            total_time_visible=_duration(_field(usagestat, 'total_time_visible_ms')),
            last_time_component_used=_interval_time(
                _field(usagestat, 'last_time_component_used_ms'), file_name_int),
            app_launch_count=_duration(_field(usagestat, 'app_launch_count')),
            package=pkg,
            source=sourced,
        )
    #configurations
    for conf in stats.configurations:
        usagetype = 'configurations'
        finalt = ''
        if conf.HasField('last_time_active_ms'):
            finalt = _interval_time(conf.last_time_active_ms, file_name_int)
        tac = ''
        if conf.HasField('total_time_active_ms'):
            tac = abs(conf.total_time_active_ms)
        fullatti_str = _config_text(
            conf.config, conf.active if conf.HasField('active') else None)
        _insert_data(cursor, usage_type=usagetype, lastime=finalt, timeactive=tac,
                     source=sourced, fullatt=fullatti_str)
    #event-log
    usagetype = 'event-log'
    for event in stats.event_log:
        pkg = ''
        classy = ''
        tipes = ''
        finalt = ''
        if event.HasField('time_ms'):
            finalt = _interval_time(event.time_ms, file_name_int)
        if event.HasField('package_index'):
            pkg = _pool_string(stats.stringpool.strings, event.package_index)
        elif event.HasField('package'):
            pkg = event.package
        if event.HasField('class_index'):
            classy = _pool_string(stats.stringpool.strings, event.class_index)
        elif event.HasField('class'):
            classy = getattr(event, 'class')
        if event.HasField('type'):
            tipes = _event_type_name(event.type)
        standby_bucket, standby_reason = _standby_parts(_field(event, 'standby_bucket'))
        notification_channel = _field(event, 'notification_channel')
        if not notification_channel and event.HasField('notification_channel_index'):
            notification_channel = _pool_string(
                stats.stringpool.strings, event.notification_channel_index)
        _insert_data(
            cursor,
            usage_type=usagetype,
            lastime=finalt,
            package=pkg,
            types=tipes,
            classs=classy,
            event_flags=_event_flags_value(_field(event, 'flags')),
            shortcut_id=_field(event, 'shortcut_id'),
            standby_bucket=standby_bucket,
            standby_reason=standby_reason,
            notification_channel=notification_channel,
            instance_id=_field(event, 'instance_id'),
            task_root_package=_pool_string(
                stats.stringpool.strings, _field(event, 'task_root_package_index')),
            task_root_class=_pool_string(
                stats.stringpool.strings, _field(event, 'task_root_class_index')),
            locus_id=_pool_string(stats.stringpool.strings, _field(event, 'locus_id_index')),
            source=sourced,
            fullatt=_event_config(event),
        )

    db.commit()

def _data_folder(context):
    """The folder evidence is staged into, or None when the context does not say."""
    getter = getattr(context, 'get_data_folder', None)
    return getter() if getter else None

def _folders_and_parents(files_found, data_folder=None):
    """Each folder hit, and each folder above a hit, once, in first-seen order.

    A zip that stores no folder entries gives only file hits, so the store folder this
    artifact reads is never a hit itself; it is found as the parent of its files. The
    walk stops at the staging folder, so the examiner's own folder names are never tested."""
    root = os.path.normcase(os.path.abspath(data_folder)) if data_folder else None
    seen = set()
    for file_found in files_found:
        path = str(file_found)
        if not os.path.isdir(path):
            path = os.path.dirname(path)
        while path and path not in seen:
            if root is not None:
                full = os.path.normcase(os.path.abspath(path))
                # Stop at the staging folder: the examiner's folders above it are not evidence.
                if full == root or not full.startswith(root + os.sep):
                    break
            seen.add(path)
            yield path
            parent = os.path.dirname(path)
            if parent == path:
                break
            path = parent

@artifact_processor
def get_usagestats(context):
    files_found = context.get_files_found()

    logfunc('Android Usagestats XML & Protobuf Parser')

    slash = '\\' if is_platform_windows() else '/'

    uids_processed = set()
    data_list = []
    source = ''

    for file_found in _folders_and_parents(files_found, _data_folder(context)):
        parts = file_found.split(slash)
        if os.path.isdir(file_found): # filter for directory only.
            # Two store layouts are handled, selected by the shape of the path rather than
            # by OS version: .../system/usagestats/<uid> and .../system_ce/<uid>/usagestats
            if len(parts) > 2 and parts[-2] == 'usagestats' and parts[-3] == 'system':
                uid = parts[-1]
                try:
                    int(uid)
                except ValueError:
                    continue # uid was not a number
                # A Magisk mirror path presents the same store under a second path, so skip
                # it rather than parse the same files twice.
                if file_found.find('{0}mirror{0}'.format(slash)) >= 0:
                    continue
                source = source or file_found
                data_list.extend(process_usagestats(file_found, uid, 1))
            elif len(parts) > 3 and parts[-1] == 'usagestats' and parts[-3] == 'system_ce':
                uid = parts[-2]
                try:
                    uid_int = int(uid)
                except ValueError:
                    continue # uid was not a number
                # A Magisk mirror path presents the same store under a second path, so skip
                # it rather than parse the same files twice. Skip it before recording the
                # user, or a mirror seen first would block the real store.
                if file_found.find('{0}mirror{0}'.format(slash)) >= 0:
                    continue
                if uid_int in uids_processed:
                    continue
                uids_processed.add(uid_int)
                source = source or file_found
                data_list.extend(process_usagestats(file_found, uid, 2))

    data_headers = (
        ('Timestamp / Last Time Active', 'datetime'), ('Last Time Service Used', 'datetime'),
        ('Last Time Visible', 'datetime'), ('Last Time Component Used', 'datetime'),
        'User (UID)', 'Usage Type', 'Time Active (ms)', 'Time Active (sec)',
        'Total Time Service Used (ms)', 'Total Time Visible (ms)', 'App Launch Count', 'Package',
        'Event Type', 'Class', 'Event Flags (as stored)', 'Shortcut ID',
        'Standby Bucket (high 16 bits)', 'Standby Reason (low 16 bits)',
        'Notification Channel', 'Instance ID', 'Task Root Package',
        'Task Root Class', 'Locus ID', 'Interaction Category', 'Interaction Action',
        'Interval', 'Configuration'
    )
    return data_headers, data_list, source

def _usage_interval(file_path, store_folder):
    """Classify directory components beneath the selected store, not host folders."""
    try:
        relative = os.path.relpath(file_path, store_folder)
    except ValueError:
        return ''
    if os.path.isabs(relative):
        return ''
    if os.altsep:
        relative = relative.replace(os.altsep, os.sep)
    parts = relative.split(os.sep)
    if '..' in parts:
        return ''
    matches = [part for part in parts[:-1]
               if part in ('daily', 'weekly', 'monthly', 'yearly')]
    return matches[0] if len(matches) == 1 else ''


def add_xml_or_v1_usagestats_to_db(folder, db):
    '''Process usagestats xml files or version 1 of protobuf files'''
    err=0
    ferr = 0
    stats = None

    for filename in glob.iglob(os.path.join(folder, '**'), recursive=True):
        if os.path.isfile(filename): # filter dirs
            file_name = os.path.basename(filename)
            #Test if xml is well formed
            if file_name == 'version':
                continue
            else:
                sourced = _usage_interval(filename, folder)

                try:
                    file_name_int = int(file_name)
                except:
                    logfunc('Invalid filename: ')
                    logfunc(filename)
                    logfunc('')
                    err = 1
                    ferr = 1

                try:
                    ET.parse(filename)
                except ET.ParseError:
                    # Not well-formed XML, so try the version 1 protobuf layout.
                    try:
                        stats = ReadUsageStatsPbFile(filename)
                        err = 0
                    except:
                        logfunc('Parse error - Non XML and Non Protobuf file? at: ')
                        logfunc(filename)
                        logfunc('')
                        err = 1
                    if stats:
                        if ferr == 1:
                          ferr = 0
                          continue
                        else:
                          AddEntriesToDb(sourced, file_name_int, stats, db)
                          continue

                if err == 1:
                    err = 0
                    continue
                else:
                    tree = ET.parse(filename)
                    root = tree.getroot()
                    for elem in root:
                        usagetype = elem.tag
                        if usagetype == 'packages':
                            for subelem in elem:
                                fullatti_str = json.dumps(subelem.attrib)
                                finalt = _interval_time(subelem.attrib['lastTimeActive'], file_name_int)
                                pkg = (subelem.attrib['package'])
                                tac = subelem.attrib['timeActive']
                                cursor = db.cursor()
                                _insert_data(
                                    cursor,
                                    usage_type=usagetype,
                                    lastime=finalt,
                                    timeactive=tac,
                                    last_time_service_used=_interval_time(
                                        subelem.attrib.get('lastTimeServiceUsed', ''), file_name_int),
                                    total_time_service_used=_duration(
                                        subelem.attrib.get('totalTimeServiceUsed', '')),
                                    last_time_visible=_interval_time(
                                        subelem.attrib.get('lastTimeVisible', ''), file_name_int),
                                    total_time_visible=_duration(
                                        subelem.attrib.get('totalTimeVisible', '')),
                                    last_time_component_used=_interval_time(
                                        subelem.attrib.get('lastTimeComponentUsed', ''), file_name_int),
                                    app_launch_count=subelem.attrib.get('appLaunchCount', ''),
                                    package=pkg,
                                    source=sourced,
                                    fullatt=fullatti_str,
                                )
                                db.commit()

                        elif usagetype == 'configurations':
                            for subelem in elem:
                                fullatti_str = json.dumps(subelem.attrib)
                                finalt = _interval_time(subelem.attrib['lastTimeActive'], file_name_int)
                                tac = (subelem.attrib['timeActive'])
                                #insert in database
                                cursor = db.cursor()
                                _insert_data(cursor, usage_type=usagetype, lastime=finalt,
                                             timeactive=tac, source=sourced, fullatt=fullatti_str)
                                db.commit()

                        elif usagetype == 'event-log':
                            for subelem in elem:
                                finalt = _interval_time(subelem.attrib['time'], file_name_int)
                                pkg = (subelem.attrib['package'])
                                tipes = _event_type_name(subelem.attrib['type'])
                                fullatti_str = json.dumps(subelem.attrib)
                                standby_bucket, standby_reason = _standby_parts(
                                    subelem.attrib.get('standbyBucket', ''))
                                cursor = db.cursor()
                                _insert_data(
                                    cursor,
                                    usage_type=usagetype,
                                    lastime=finalt,
                                    package=pkg,
                                    types=tipes,
                                    classs=subelem.attrib.get('class', ''),
                                    event_flags=_event_flags_value(subelem.attrib.get('flags', '')),
                                    shortcut_id=subelem.attrib.get('shortcutId', ''),
                                    standby_bucket=standby_bucket,
                                    standby_reason=standby_reason,
                                    notification_channel=subelem.attrib.get(
                                        'notificationChannel', ''),
                                    instance_id=subelem.attrib.get('instanceId', ''),
                                    task_root_package=subelem.attrib.get('taskRootPackage', ''),
                                    task_root_class=subelem.attrib.get('taskRootClass', ''),
                                    locus_id=subelem.attrib.get('locusId', ''),
                                    # Some of the tested XML stores carry the shorter
                                    # 'category' / 'action' attribute names instead.
                                    interaction_category=subelem.attrib.get(
                                        'interactionCategory', subelem.attrib.get('category', '')),
                                    interaction_action=subelem.attrib.get(
                                        'interactionAction', subelem.attrib.get('action', '')),
                                    source=sourced,
                                    fullatt=fullatti_str,
                                )
                                db.commit()

def add_v2_usagestats_to_db(folder, db):
    '''Process usagestats version 2 protobuf files'''
    mappings_path = os.path.join(folder, 'mappings')
    mappings = usagestatsservice_v2_pb2.ObfuscatedPackagesProto()
    packages = {} # { token: (string, string, ..), .. }

    with open (mappings_path, 'rb') as f:
        mappings.ParseFromString(f.read())
        for package in mappings.packages_map:
            if package.HasField('package_token'):
                packages[package.package_token] = package.strings
            else:
                logfunc('No package_token, mapping may be problematic!')

    for filepath in glob.iglob(os.path.join(folder, '**'), recursive=True):
        if os.path.isfile(filepath): # filter dirs
            file_name = os.path.basename(filepath)
            if file_name in ('version', 'migrated', 'mappings'):
                continue

            sourced = _usage_interval(filepath, folder)

            try:
                file_name_int = int(file_name)
            except:
                logfunc('Invalid filename at {filename}')
                continue

            # Version 2 (token-obfuscated) protobuf layout.
            try:
                stats_ob = ReadUsageStatsV2PbFile(filepath)
                AddV2EntriesToDb(sourced, file_name_int, stats_ob, db, packages)
            except:
                logfunc(f'Parse error - Error parsing Protobuf file: {filepath}')

def process_usagestats(folder, uid, version):

    # In-memory working database; the parsed rows are returned to the framework
    # for rendering as one consolidated table across all users.
    db = sqlite3.connect(':memory:')
    cursor = db.cursor()

    cursor.execute('''
        CREATE TABLE data(usage_type TEXT, lastime INTEGER, timeactive INTEGER,
                          last_time_service_used INTEGER, total_time_service_used INTEGER,
                          last_time_visible INTEGER, total_time_visible INTEGER,
                          last_time_component_used INTEGER, app_launch_count INTEGER,
                          package TEXT, types TEXT, classs TEXT, event_flags TEXT,
                          shortcut_id TEXT, standby_bucket INTEGER, standby_reason INTEGER,
                          notification_channel TEXT, instance_id INTEGER,
                          task_root_package TEXT, task_root_class TEXT, locus_id TEXT,
                          interaction_category TEXT, interaction_action TEXT,
                          source TEXT, fullatt TEXT)
    ''')

    db.commit()

    if version == 1:
        add_xml_or_v1_usagestats_to_db(folder, db)
    else:
        add_v2_usagestats_to_db(folder, db)

    # Query for reporting. Stored times are epoch milliseconds; 'UNIXEPOCH' renders them in
    # UTC and keeps SQLite from applying the examiner machine's local time zone.
    cursor.execute('''
    select
    case lastime WHEN '' THEN ''
     ELSE datetime(lastime/1000, 'UNIXEPOCH')
    end as lasttimeactive,
    usage_type,
    timeactive as time_Active_in_msecs,
    case timeactive WHEN '' THEN ''
     ELSE timeactive/1000
    end as timeactive_in_secs,
    case last_time_service_used  WHEN '' THEN ''
     ELSE datetime(last_time_service_used/1000, 'UNIXEPOCH')
    end last_time_service_used,
    total_time_service_used,
    case last_time_visible  WHEN '' THEN ''
     ELSE datetime(last_time_visible/1000, 'UNIXEPOCH')
    end last_time_visible,
    total_time_visible,
    case last_time_component_used WHEN '' THEN ''
     ELSE datetime(last_time_component_used/1000, 'UNIXEPOCH')
    end last_time_component_used,
    app_launch_count,
    package,
    types,
    classs,
    event_flags,
    shortcut_id,
    standby_bucket,
    standby_reason,
    notification_channel,
    instance_id,
    task_root_package,
    task_root_class,
    locus_id,
    interaction_category,
    interaction_action,
    source,
    fullatt
    from data
    order by lasttimeactive DESC, data.rowid
    ''')
    all_rows = cursor.fetchall()

    data_list = []
    for row in all_rows:
        data_list.append((
            _str_to_utc(row[0]), _str_to_utc(row[4]), _str_to_utc(row[6]), _str_to_utc(row[8]),
            uid, row[1], row[2], row[3], row[5], row[7], row[9], row[10],
            row[11], row[12], row[13], row[14], row[15], row[16], row[17], row[18],
            row[19], row[20], row[21], row[22], row[23], row[24],
            row[25] if row[1] == 'configurations' or row[11] == 'CONFIGURATION_CHANGE' else ''
        ))

    logfunc(f'Records processed for user {uid}: {len(data_list)}')
    db.close()
    return data_list
