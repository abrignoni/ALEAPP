__artifacts_v2__ = {
    "deviceUsageLogcatEvents": {
        "name": "Device Usage - Logcat Events",
        "description": "Logcat lines that a rule of this module recognises by tag and message (screen on and off, "
                       "wake and sleep, keyguard, activity resume and pause, activity start and display, charger, "
                       "dream), from the persistent logd files and the vendor log folders of the extraction",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Read from text files under misc/logd, data/log, persist_log, oppo/log and miuilog, which no "
                 "other module reads as logcat; bug reports (also those kept in these folders) and "
                 "extra/logcat.txt are left to the modules that already list their lines. A text file is read as logcat when at least 3 of its first 50 "
                 "non-blank lines are logcat lines (threadtime, with or without uid and year, or epoch); SQLite "
                 "and gzip files are not read. The members of a zip found there are read the same way, in "
                 "memory, following zips inside zips to 3 levels; Source File names the member "
                 "(archive.zip!/member). A line becomes a row only when its tag equals the tag of a rule and its "
                 "message matches that rule's pattern: no rule matches on a keyword alone. Each rule is in the "
                 "RULES table of the module with the link, pinned to a commit, of the AOSP line that writes it "
                 "(Android 9 to 14). Vendor builds can change or drop these lines, so a rule that matches nothing "
                 "is not evidence that the event did not happen. The first charger row shows the first state seen. "
                 "After that, only changes are shown. Keyguard states are compared per display when the line "
                 "includes a display ID. Logcat can print each buffer name once and then switch without a "
                 "marker, even across rotated files. Before an explicit switch, only the line just after a "
                 "beginning marker gets a buffer name. Other uncertain rows leave Buffer blank. Message gives "
                 "the recorded power key action, including releases. Time As "
                 "Printed is kept as printed. Year Source says where the year comes from: printed, "
                 "the file modification time the extraction records (UTC, moved 14 hours on, the largest UTC "
                 "offset), a file or zip member time recorded without a zone (used as printed), or the epoch; "
                 "in each case the latest year that does not put the line more than a day after that time. Time "
                 "(UTC) converts the local time with persist.sys.timezone from persistent_properties and is empty, "
                 "with the reason logged, when there is no year or no single zone. Package (as printed) is the "
                 "text before '/' of the component the line names; lines that name only a class give none. Logcat "
                 "is a ring buffer: it holds only the last part of the device's activity, and a screen-on line is "
                 "not evidence that a person used the device. The miuilog archives on kevin_pocox7_a15 "
                 "gave rows. The five other samples listed in sample_data had files under data/log but gave "
                 "no matching rows. No matching row from the other folders was verified on these six samples.",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 182 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
        },
        "paths": ('*/misc/logd/*', '*/data/log/*', '*/persist_log/*', '*/oppo/log/*', '*/miuilog/*',
                  '*/property/persistent_properties'),
        "output_types": "standard",
        "artifact_icon": "smartphone",
    },
    "deviceUsageLogcatSessions": {
        "name": "Device Usage - Screen Sessions (logcat)",
        "description": "Periods between a screen-on, wake or keyguard-hidden line and the next screen-off or "
                       "sleep line of the same log, with the packages whose activities were resumed in between",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Built from the rows of Device Usage - Logcat Events, one log (Source File) at a time. "
                 "Events are ordered by resolved UTC, or by local time when all have a year and use the "
                 "same local clock. Otherwise they stay in file order. A session starts at the first screen-on or "
                 "wake line, or at the first keyguard-hidden line when no start was seen. The start moves to the keyguard-hidden "
                 "line when one follows before the end. In that case duration starts when the keyguard is "
                 "hidden and excludes the earlier screen-on time. A session ends at the next screen-off, sleep-requested or "
                 "going-to-sleep line. A session with no end line is listed with End Rule 'open at end of log'. "
                 "Packages Resumed lists, in order and without immediate repeats, the packages of the activity "
                 "resume lines inside the session (after the keyguard-hidden line when the start moved there). "
                 "Duration (s) is computed from the UTC times, or from the local times when both are threadtime "
                 "lines with a year; a session with one epoch boundary and one boundary without a UTC time has none. Neither boundary establishes who used the device. The miuilog archives on kevin_pocox7_a15 gave sessions.",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 18 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
        },
        "paths": ('*/misc/logd/*', '*/data/log/*', '*/persist_log/*', '*/oppo/log/*', '*/miuilog/*',
                  '*/property/persistent_properties'),
        "output_types": "standard",
        "artifact_icon": "clock",
    },
}

import collections
import fnmatch
import io
import lzma
import math
import os
import re
import zipfile
import zlib
from datetime import datetime, timedelta, timezone

from scripts import dumpstate_reader
from scripts import dumpstate_logscrash as logscrash
from scripts.android_boot_reason import StoreError, read_persistent_properties
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

Rule = collections.namedtuple('Rule', 'rule_id buffer tag pattern package event group role state source')

_GOOGLE = 'https://android.googlesource.com/platform/frameworks/base/+/'
_MIRROR = 'https://github.com/aosp-mirror/platform_frameworks_base/blob/'
_A9 = '6549309f6c473b792ec62d1aebadec62bcf07827'     # android-9
_A10 = '57bb140be9e48cf08acba131f7463e461777bb8e'    # android-10.0.0_r1
_A12 = '34a1b9c951c38537ab96b69bc308f6e0884823f5'
_A14 = '299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368'    # android-14.0.0_r1
_POWER_SCREEN = r'^\[(?P<on>{}),-?\d+,-?\d+,-?\d+,-?\d+\]$'
_RESUME = r'^\[-?\d+,-?\d+,-?\d+,(?P<component>[^,\]]+)\]'
_PAUSE = r'^\[-?\d+,-?\d+,(?P<component>[^,\]]+),userLeaving=(?:true|false)'
_CALLED = r'^\[-?\d+,(?P<component>[^,\]]+),[^,\]]*'
_SET_RESUMED = r'^\[-?\d+,(?P<component>[^,\]]+),[^\]]*\]'
_START = r'^START u\d+ \{(?:.*? )?cmp=(?P<component>[^\s}]+)'
_DISPLAYED = r'^Displayed (?P<component>[^\s:]+?)(?: for user \d+)?: [+-]?\S+'
_KEYGUARD = r'^\[(?:(?P<display>\d+),{0},[01],[01](?:,[01])?|{0},[01],[01]),setKeyguardShown\]$'
_BATTERY = r'^\[\d+,\d+,[01],{},[^\]]*\]$'
_DREAM = (r'^{} dream: name=ComponentInfo\{{(?P<component>[^}}]+)\}}, is(?:Test|PreviewMode)=(?:true|false), '
          r'canDoze=(?:true|false), userId=-?\d+')

# (rule id, buffer, tag, message pattern, package from the component, event, group, session role, state, source)
# Tag-anchored only: a line is a row only when its tag equals the rule's tag and its message matches the pattern.
# Session roles: start_screen, start_unlock, end, resume, none. State: rows kept only where (key, value) changes.
RULES = tuple(Rule(r[0], r[1], r[2], re.compile(r[3]), *r[4:]) for r in (
    ('screen_toggled_on', 'events', 'screen_toggled', r'^\[?1\]?$', False, 'Screen on (started waking up)',
     'screen', 'start_screen', None, _GOOGLE + _A14 + '/services/core/java/com/android/server/policy/EventLogTags.logtags#7'),
    ('screen_toggled_off', 'events', 'screen_toggled', r'^\[?0\]?$', False, 'Screen off (finished going to sleep)',
     'screen', 'end', None, _GOOGLE + _A14 + '/services/core/java/com/android/server/policy/EventLogTags.logtags#7'),
    ('power_screen_state_on', 'events', 'power_screen_state', _POWER_SCREEN.format(1), False,
     'Screen on (interactive change finished)', 'screen', 'start_screen', None,
     _GOOGLE + _A14 + '/services/core/java/com/android/server/EventLogTags.logtags#28'),
    ('power_screen_state_off', 'events', 'power_screen_state', _POWER_SCREEN.format(0), False,
     'Screen off (interactive change finished)', 'screen', 'end', None,
     _GOOGLE + _A14 + '/services/core/java/com/android/server/EventLogTags.logtags#28'),
    ('power_sleep_requested', 'events', 'power_sleep_requested', r'^\[?\d+\]?$', False, 'Sleep requested', 'power',
     'end', None, _GOOGLE + _A14 + '/services/core/java/com/android/server/EventLogTags.logtags#20'),
    ('pms_waking_up', 'system', 'PowerManagerService',
     r'^Waking up from \w+ \(uid=-?\d+, reason=[^,]+, details=.*\)\.\.\.$', False, 'Waking up', 'power',
     'start_screen', None, _GOOGLE + _A14 + '/services/core/java/com/android/server/power/PowerManagerService.java#2221'),
    ('pms_going_to_sleep', 'system', 'PowerManagerService', r'^Going to sleep due to \S+ \(uid -?\d+(?:, [^)]*)?\)\.\.\.$',
     False, 'Going to sleep', 'power', 'end', None,
     _GOOGLE + _A14 + '/services/core/java/com/android/server/power/PowerManagerService.java#2239'),
    ('intercept_power_key', 'events', 'intercept_power',
     r'^\[(?:ACTION_DOWN|ACTION_UP|ACTION_MULTIPLE|-?\d+),[01],\d+\]$', False, 'Power key event', 'powerkey', 'none',
     None, _GOOGLE + _A14 + '/services/core/java/com/android/server/policy/EventLogTags.logtags#8'),
    ('am_resume_activity', 'events', 'am_resume_activity', _RESUME, True, 'Activity resumed', 'activity', 'resume',
     None, _MIRROR + _A10 + '/services/core/java/com/android/server/am/EventLogTags.logtags#L29'),
    ('wm_resume_activity', 'events', 'wm_resume_activity', _RESUME, True, 'Activity resumed', 'activity', 'resume',
     None, _MIRROR + _A14 + '/services/core/java/com/android/server/wm/EventLogTags.logtags#L21'),
    ('am_set_resumed_activity', 'events', 'am_set_resumed_activity', _SET_RESUMED, True, 'Resumed activity set',
     'activity', 'resume', None, _MIRROR + _A10 + '/services/core/java/com/android/server/am/EventLogTags.logtags#L91'),
    ('wm_set_resumed_activity', 'events', 'wm_set_resumed_activity', _SET_RESUMED, True, 'Resumed activity set',
     'activity', 'resume', None, _MIRROR + _A14 + '/services/core/java/com/android/server/wm/EventLogTags.logtags#L40'),
    ('am_pause_activity', 'events', 'am_pause_activity', _PAUSE, True, 'Activity pausing', 'activity', 'none', None,
     _MIRROR + _A10 + '/services/core/java/com/android/server/am/EventLogTags.logtags#L41'),
    ('wm_pause_activity', 'events', 'wm_pause_activity', _PAUSE, True, 'Activity pausing', 'activity', 'none', None,
     _MIRROR + _A14 + '/services/core/java/com/android/server/wm/EventLogTags.logtags#L29'),
    ('am_on_resume_called', 'events', 'am_on_resume_called', _CALLED, False, 'Activity onResume completed',
     'activity', 'none', None, _MIRROR + _A10 + '/services/core/java/com/android/server/am/EventLogTags.logtags#L59'),
    ('wm_on_resume_called', 'events', 'wm_on_resume_called', _CALLED, False, 'Activity onResume completed',
     'activity', 'none', None, _MIRROR + _A14 + '/core/java/android/app/EventLogTags.logtags#L11'),
    ('am_on_paused_called', 'events', 'am_on_paused_called', _CALLED, False, 'Activity onPause completed',
     'activity', 'none', None, _MIRROR + _A10 + '/services/core/java/com/android/server/am/EventLogTags.logtags#L57'),
    ('wm_on_paused_called', 'events', 'wm_on_paused_called', _CALLED, False, 'Activity onPause completed',
     'activity', 'none', None, _MIRROR + _A14 + '/core/java/android/app/EventLogTags.logtags#L9'),
    ('am_start_intent_activitymanager', 'system', 'ActivityManager', _START, True, 'Activity start requested',
     'activity', 'none', None, _MIRROR + _A9 + '/services/core/java/com/android/server/am/ActivityStarter.java#L602'),
    ('atm_start_intent', 'system', 'ActivityTaskManager', _START, True, 'Activity start requested', 'activity', 'none',
     None, _MIRROR + _A14 + '/services/core/java/com/android/server/wm/ActivityStarter.java#L946'),
    ('am_displayed_activitymanager', 'system', 'ActivityManager', _DISPLAYED, True, 'Activity displayed', 'activity',
     'none', None, _MIRROR + _A9 + '/services/core/java/com/android/server/am/ActivityRecord.java#L2048'),
    ('atm_displayed', 'system', 'ActivityTaskManager', _DISPLAYED, True, 'Activity displayed', 'activity', 'none', None,
     _MIRROR + _A14 + '/services/core/java/com/android/server/wm/ActivityMetricsLogger.java#L1207'),
    ('keyguard_hidden', 'events', 'wm_set_keyguard_shown', _KEYGUARD.format(0), False, 'Keyguard hidden', 'keyguard',
     'start_unlock', ('keyguard', 'hidden'),
     _GOOGLE + _A14 + '/services/core/java/com/android/server/wm/EventLogTags.logtags#52'),
    ('keyguard_shown', 'events', 'wm_set_keyguard_shown', _KEYGUARD.format(1), False, 'Keyguard shown', 'keyguard',
     'none', ('keyguard', 'shown'),
     _GOOGLE + _A14 + '/services/core/java/com/android/server/wm/KeyguardController.java#190'),
    ('keyguard_going_away', 'events', 'wm_set_keyguard_shown',
     r'^\[(?:\d+,[01],[01],1(?:,[01])?|[01],[01],1),keyguardGoingAway\]$', False, 'Keyguard going away', 'keyguard',
     'none', None, _GOOGLE + _A12 + '/services/core/java/com/android/server/wm/KeyguardController.java#189'),
    ('battery_plugged', 'events', 'battery_status', _BATTERY.format(r'[1-9]\d*'), False, 'Charger connected',
     'charging', 'none', ('plug', 'connected'),
     _GOOGLE + _A14 + '/services/core/java/com/android/server/EventLogTags.logtags#9'),
    ('battery_unplugged', 'events', 'battery_status', _BATTERY.format('0'), False, 'Charger disconnected',
     'charging', 'none', ('plug', 'disconnected'),
     _GOOGLE + _A12 + '/services/core/java/com/android/server/BatteryService.java#564'),
    ('dream_started', 'system', 'DreamController', _DREAM.format('Starting'), True, 'Dream started', 'dream', 'none',
     None, _GOOGLE + _A14 + '/services/core/java/com/android/server/dreams/DreamController.java#183'),
    ('dream_stopped', 'system', 'DreamController', _DREAM.format('Stopping'), True, 'Dream stopped', 'dream', 'none',
     None, _GOOGLE + _A14 + '/services/core/java/com/android/server/dreams/DreamController.java#285'),
))
RULES_BY_TAG = collections.defaultdict(list)
for _rule in RULES:
    RULES_BY_TAG[_rule.tag].append(_rule)

LABEL = 'Device Usage logcat'
ZONE_PROPERTY = 'persist.sys.timezone'
# bug reports kept in these folders: the Bug Report modules already list their lines
BUG_REPORTS = ('*/dumpstate.txt', '*/bugreport-*', '*/*dumpState*.zip', '*/dumpstate_*.zip')
ZIP_MAGIC = b'PK\x03\x04'
SKIP_MAGIC = (ZIP_MAGIC, b'SQLite format 3', b'\x1f\x8b')
MAX_ZIP_DEPTH = 3
HEAD_BYTES = 64 << 10
MAX_FILE_BYTES = 512 << 20
DETECT_LINES = 50
DETECT_MIN = 3
OPEN_AT_END = 'open at end of log'
FILE_TIME_SOURCE = 'file modification time recorded in the extraction'
# the largest UTC offset: a UTC file time moved this far on is not before any local time of the same moment
EAST_MOST = timedelta(hours=14)
_EPOCH_UID = re.compile(r'^\s*(\d{9,10}\.\d{3,9}) +(\S+) +(\d+) +(\d+) ([VDIWEFS]) (.*)$')
_EPOCH_PLAIN = re.compile(r'^\s*(\d{9,10}\.\d{3,9}) +(\d+) +(\d+) ([VDIWEFS]) (.*)$')
EPOCH = 'epoch as printed'  # Year Source of a line printed as seconds since 1970
_BEGIN = '--------- beginning of '
_SWITCH = '--------- switch to '  # logcat -b a,b prints it when the next line is of another buffer

# one classified line; sort is the local time with its year (or as printed) used to order a log
Event = collections.namedtuple('Event', 'utc printed year_source zone rule package tag message buffer line label sort')


def _parse(text):
    """``(stamp, is_epoch, tag, message)`` of a logcat line (threadtime or epoch, with or without uid), or None."""
    parsed = logscrash.parse_logcat_line(text)
    if parsed is not None:
        return parsed[0], False, parsed[5], parsed[6]
    found = _EPOCH_UID.match(text) or _EPOCH_PLAIN.match(text)
    if not found:
        return None
    tag, message = logscrash.split_tag(found.group(found.lastindex))
    return found.group(1), True, tag.strip(), message


def _classify(tag, message, buffer):
    """``(rule, package)`` for the first rule whose tag and message match the line, or None."""
    for rule in RULES_BY_TAG.get(tag, ()):
        if buffer and buffer != rule.buffer:
            continue
        found = rule.pattern.match(message)
        if not found:
            continue
        if rule.state and rule.state[0] == 'keyguard':
            rule = rule._replace(state=(('keyguard', found.group('display')), rule.state[1]))
        component = found.groupdict().get('component') or ''
        if component == 'NULL':
            return None
        return rule, (component.split('/', 1)[0] if rule.package and '/' in component else '')
    return None


def _with_year(stamp, reference):
    """Use the latest candidate up to a day after the log reference, even across New Year."""
    cutoff = min(reference, datetime.max - timedelta(days=1)) + timedelta(days=1)
    for year in (cutoff.year, cutoff.year - 1):
        full = f'{year:04d}-{stamp}'
        moment = dumpstate_reader.parse_wall_time(full)
        if moment is not None and moment <= cutoff:
            return full
    return ''


def _zones(files):
    """Map each persist.sys.timezone value to the files that supplied it."""
    zones = collections.defaultdict(list)
    for path in files:
        if os.path.basename(path) != 'persistent_properties':
            continue
        try:
            with open(path, 'rb') as f:
                records, _warning = read_persistent_properties(f.read())
        except (OSError, StoreError) as ex:
            logfunc(f'{LABEL}: {os.path.basename(path)} not read: {type(ex).__name__}')
            continue
        for record in records:
            if record.name == ZONE_PROPERTY and record.value.strip():
                zones[record.value.strip()].append(path)
    return zones


def _file_time(context, path):
    """Reference for a printed local date. DOS readings have no UTC offset to apply."""
    infos = getattr(context.get_seeker(), 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare) if name in infos), None)
    times = getattr(info, 'times', None)
    value = getattr(times, 'modified', None)
    if not value or (isinstance(value, float) and not math.isfinite(value)):
        reading = getattr(times, 'modified_no_zone', None)
        if reading:
            return dumpstate_reader.parse_wall_time(reading), 'file modification time (no zone)'
        value = getattr(info, 'modification_date', None)
    try:
        if isinstance(value, (int, float)) and value:
            value = datetime.fromtimestamp(value, timezone.utc)
        if isinstance(value, datetime):
            utc = value.astimezone(timezone.utc).replace(tzinfo=None) if value.tzinfo else value
            return min(utc, datetime.max - EAST_MOST) + EAST_MOST, FILE_TIME_SOURCE
    except (OverflowError, OSError, ValueError):
        logfunc(f'{LABEL}: unusable file modification time for {context.get_relative_path(path)}')
    return None, ''


def _logcat_lines(data):
    """Only LF terminates a logcat record. Other separators can occur inside the message."""
    return (line.removesuffix('\r') for line in data.decode('utf-8', 'replace').split('\n'))


def _is_logcat(head):
    """True when the first bytes of a file are logcat text: not zip, SQLite or gzip, and enough logcat lines."""
    if head.startswith(SKIP_MAGIC):
        return False
    first = [t for t in _logcat_lines(head) if t.strip()][:DETECT_LINES]
    return sum(_parse(t) is not None for t in first) >= DETECT_MIN


def _logcat_text(label, path):
    """The lines of a logcat text file, or None when the file is not one (by magic bytes and its first lines)."""
    try:
        if os.path.getsize(path) > MAX_FILE_BYTES:
            logfunc(f'{LABEL}: {label} not read: larger than {MAX_FILE_BYTES >> 20} MB')
            return None
        with open(path, 'rb') as f:
            head = f.read(HEAD_BYTES)
            if not _is_logcat(head):
                return None
            return _logcat_lines(head + f.read())
    except OSError as ex:
        logfunc(f'{LABEL}: {label} not read: {type(ex).__name__}')
        return None


def _is_zip(path):
    try:
        with open(path, 'rb') as f:
            return f.read(len(ZIP_MAGIC)) == ZIP_MAGIC
    except OSError:
        return False


def _zip_logs(label, source, depth=1):
    """(label, lines, modified) of the logcat members of a zip (a path, or a member's bytes in memory), following
    zip members to MAX_ZIP_DEPTH levels; modified is the member's time as the zip records it (local, no zone)."""
    try:
        archive = zipfile.ZipFile(source)
    except (zipfile.BadZipFile, OSError, ValueError, NotImplementedError) as ex:
        logfunc(f'{LABEL}: {label} not read: not a readable zip: {type(ex).__name__}')
        return
    with archive:
        for info in archive.infolist():
            if info.is_dir() or info.file_size > MAX_FILE_BYTES:
                continue
            member_path = '/' + info.filename.replace('\\', '/').lstrip('/')
            if any(fnmatch.fnmatch(member_path, pattern) for pattern in BUG_REPORTS):
                continue
            inner = f'{label}!/{info.filename}'
            try:
                member = archive.read(info)
            except (zipfile.BadZipFile, RuntimeError, OSError, ValueError, NotImplementedError,
                    zlib.error, lzma.LZMAError) as ex:
                logfunc(f'{LABEL}: {inner} not read: {type(ex).__name__}')
                continue
            if member.startswith(ZIP_MAGIC):
                if depth < MAX_ZIP_DEPTH:
                    yield from _zip_logs(inner, io.BytesIO(member), depth + 1)
            elif _is_logcat(member[:HEAD_BYTES]):
                try:
                    modified = datetime(*info.date_time)
                except ValueError:
                    modified = None
                    logfunc(f'{LABEL}: {inner} has an invalid ZIP date')
                yield inner, _logcat_lines(member), modified


def _file_events(label, lines, reference, reference_source, clock):
    """Classified lines of a logcat text; the year comes from the line, else from the reference time (None: no
    year), named by reference_source."""
    # Logcat::PrintDividers prints each beginning once. Only -D marks returns to an earlier buffer.
    # https://android.googlesource.com/platform/system/logging/+/0c63e34de3db9d9274f8113b1cde667d19248055/logcat/logcat.cpp
    # Rotation does not reset those markers. One beginning can be followed by a silent return.
    explicit_switches = False
    current = ''
    marker_line = 0
    events = []
    for number, text in enumerate(lines, 1):
        marker = next((m for m in (_BEGIN, _SWITCH) if text.startswith(m)), None)
        if marker:
            current = text[len(marker):].strip()
            explicit_switches |= marker == _SWITCH
            marker_line = number
            continue
        buffer = current if explicit_switches or number == marker_line + 1 else ''
        parsed = _parse(text)
        if parsed is None:
            continue
        stamp, is_epoch, tag, message = parsed
        found = _classify(tag, message, buffer)
        if found is None:
            continue
        if is_epoch:
            seconds, fraction = stamp.split('.')
            microseconds = int(fraction[:6].ljust(6, '0'))
            utc = datetime.fromtimestamp(int(seconds), timezone.utc).replace(microsecond=microseconds)
            events.append(Event(utc, stamp, EPOCH, '', found[0], found[1], tag, message, buffer, number,
                                label, utc.strftime('%Y-%m-%d %H:%M:%S.%f')))
            continue
        if stamp[4] == '-':
            full, source = stamp, 'printed'
        else:
            full, source = (_with_year(stamp, reference) if reference else ''), reference_source
        utc = clock.to_utc(full) if full and clock.known else None
        events.append(Event(utc or '', stamp, source if full else '', clock.name if utc else '', found[0], found[1],
                            tag, message, buffer, number, label, full or stamp))
    return events


def _keep_changes(events):
    """Drop a state row (charger, keyguard) that repeats the state before it in the same log."""
    last = {}
    kept = []
    for event in events:
        state = event.rule.state
        if state:
            if last.get(state[0]) == state[1]:
                continue
            if state[0] == 'plug' and state[0] not in last:
                rule = event.rule._replace(event=f'First charger state observed: {state[1]}')
                event = event._replace(rule=rule)
            last[state[0]] = state[1]
        kept.append(event)
    return kept


def _ordered(log):
    """Never compare a UTC reading to a local clock or sort yearless rows by month."""
    if all(e.utc for e in log):
        # Android logcat can print nanoseconds. Break ties below datetime's microsecond precision.
        return sorted(log, key=lambda e: (e.utc, e.printed.partition('.')[2].ljust(9, '0')[6:], e.line))
    if all(e.year_source and e.year_source != EPOCH for e in log):
        return sorted(log, key=lambda e: (e.sort, e.line))
    return log


def _events(context, artifact):
    """Share one parse with the other artifact on this seeker and these files only."""
    files = tuple(sorted(str(path) for path in unique_files(context)))
    seeker = context.get_seeker()
    cached = getattr(seeker, 'device_usage_logcat_cache', None)
    if cached and cached[0] == files and cached[1] != artifact:
        del seeker.device_usage_logcat_cache
        return cached[2]
    result = _collect(context, files)
    seeker.device_usage_logcat_cache = (files, artifact, result)
    return result


def _collect(context, files):
    zones = _zones(files)
    if len(zones) > 1:
        logfunc(f'{LABEL}: {len(zones)} different {ZONE_PROPERTY} values, no UTC time for log files')
    clock = dumpstate_reader.ZoneClock(next(iter(zones)) if len(zones) == 1 else '')
    logs, used = [], []
    for path in files:
        if os.path.basename(path) == 'persistent_properties' or not os.path.isfile(path):
            continue
        label = context.get_relative_path(path)
        evidence_path = '/' + label.replace('\\', '/').lstrip('/')
        if any(fnmatch.fnmatch(evidence_path, pattern) for pattern in BUG_REPORTS):
            continue
        if _is_zip(path):
            found = False
            for inner, lines, modified in _zip_logs(label, path):
                found = True
                logs.append(_file_events(inner, lines, modified, 'zip member modification time', clock))
            if found:
                used.append(path)
            continue
        lines = _logcat_text(label, path)
        if lines is not None:
            reference, source = _file_time(context, path)
            logs.append(_file_events(label, lines, reference, source, clock))
            used.append(path)
    if len(zones) == 1 and any(event.zone for log in logs for event in log):
        used.extend(next(iter(zones.values())))
    logs = [_keep_changes(_ordered(log)) for log in logs]
    for log in logs:
        missing = collections.Counter('no year' if not e.year_source else 'no zone' for e in log if not e.utc)
        for reason, count in missing.items():
            logfunc(f'{LABEL}: {log[0].label}: {count} rows without Time (UTC) ({reason})')
    return [log for log in logs if log], '\n'.join(dict.fromkeys(used))


def _seconds(start, end):
    if start.utc and end.utc:
        return round((end.utc - start.utc).total_seconds(), 3)
    if EPOCH in (start.year_source, end.year_source):  # a UTC reading minus a local one is not a duration
        return ''
    first, last = dumpstate_reader.parse_wall_time(start.sort), dumpstate_reader.parse_wall_time(end.sort)
    if start.year_source and end.year_source and first and last:
        return round((last - first).total_seconds(), 3)
    return ''


def _sessions(log):
    """Screen sessions of one log in time order: (start event, end event or None, packages resumed)."""
    found = []
    start, unlocked, packages = None, False, []
    for event in log:
        role = event.rule.role
        if role in ('start_screen', 'start_unlock'):
            if start is None or (role == 'start_unlock' and not unlocked):
                packages = []  # the session now starts here: earlier resumes are outside it
                start, unlocked = event, role == 'start_unlock'
        elif role == 'end' and start is not None:
            found.append((start, event, packages))
            start = None
        elif role == 'resume' and start is not None and event.package and packages[-1:] != [event.package]:
            packages.append(event.package)
    if start is not None:
        found.append((start, None, packages))
    return found


@artifact_processor
def deviceUsageLogcatEvents(context):
    data_headers = (('Time (UTC)', 'datetime'), 'Time As Printed', 'Year Source', 'Time Zone Used', 'Event',
                    'Package (as printed)', 'Rule ID', 'Tag', 'Message', 'Buffer', 'Source Line', 'Source File')
    logs, used = _events(context, 'events')
    rows = [(e.utc, e.printed, e.year_source, e.zone, e.rule.event, e.package, e.rule.rule_id, e.tag, e.message,
             e.buffer, e.line, e.label) for log in logs for e in log]
    return data_headers, rows, used


@artifact_processor
def deviceUsageLogcatSessions(context):
    data_headers = (('Start (UTC)', 'datetime'), ('End (UTC)', 'datetime'), 'Start As Printed', 'End As Printed',
                    'Duration (s)', 'Start Rule', 'Start Line', 'End Rule', 'End Line', 'Packages Resumed (in order)',
                    'Source File')
    logs, used = _events(context, 'sessions')
    rows = []
    for log in logs:
        for start, end, packages in _sessions(log):
            rows.append((start.utc, end.utc if end else '', start.printed, end.printed if end else '',
                         _seconds(start, end) if end else '', start.rule.rule_id, start.line,
                         end.rule.rule_id if end else OPEN_AT_END, end.line if end else '', ', '.join(packages),
                         start.label))
    return data_headers, rows, used
