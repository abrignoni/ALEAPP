__artifacts_v2__ = {
    "updateEnginePrefs": {
        "name": "Update Engine - Preferences",
        "description": "The preferences update_engine keeps in /data/misc/update_engine/prefs, one file per key: the "
                       "key, the value as stored and the file time",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per file of the prefs folder: the file name (or its path below prefs for a sub-key) is "
                 "the key and the whole content the value, decoded as UTF-8. Every file is reported; AOSP Meaning "
                 "is filled for boot-id, previous-version and previous-slot only. In AOSP update_engine "
                 "(https://android.googlesource.com/platform/system/update_engine/+/"
                 "26f0c1a3eeeca9e7dbe9f22748d93c05049ff2ee/aosp/update_attempter_android.cc, "
                 "UpdatePrefsAndReportUpdateMetricsOnReboot) the three keys are written together when no "
                 "previous-version exists or the stored version or slot differs from the current one, so they "
                 "describe the boot on which they were last saved, not necessarily the last boot. File Time is the "
                 "modification time the input records for the file: in UTC when it records one, else its reading "
                 "with no zone as text, else blank. A copy of a key under "
                 "a second root with the same bytes and the same recorded file time is reported once.",
        "paths": ('*/misc/update_engine/prefs/*',),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 3 rows",
            "hickman_a13": "Android 13 | 22 rows",
            "userb2_a13": "Android 13 | 2 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 20 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "updateEngineLog": {
        "name": "Update Engine - Log",
        "description": "Each line of the update_engine log files in /data/misc/update_engine_log: the time as "
                       "stored, the severity, the source file and line, the message",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Line prefix [MMDD/HHMMSS.uuuuuu] from localtime_r (AOSP update_engine "
                 "aosp/logging_android.cc FileLogger::GetPrefix, same commit as Update Engine - Preferences): no "
                 "year and no zone, kept as text. The daemon's own lines then carry [SEVERITY:file(line)]; lines "
                 "written by libraries do not (Level and Source blank). On pixel3_a12 the offset of line "
                 "times to UTC changed within one file, so line times of different files are not on one clock and "
                 "their text order is not chronological. The start of a daemon is in the file name, in device local "
                 "time with no zone; File Time of Update Engine - Log Files is the recorded modification of the "
                 "file, which can differ from the order of the starts. A line that does not match is kept whole in Message; empty lines are not "
                 "rows, and Line is the line number in the file, counting them. A copy of a file under a second "
                 "root with the same bytes and the same recorded file time is reported once.",
        "paths": ('*/misc/update_engine_log/update_engine.*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "file-text",
        "sample_data": {
            "pixel3_a11": "Android 11 | 15 rows",
            "pixel3_a12": "Android 12 | 42 rows",
            "hickman_a13": "Android 13 | 283 rows",
            "userb2_a13": "Android 13 | 199 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 209 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "updateEngineLogFiles": {
        "name": "Update Engine - Log Files",
        "description": "One row per update_engine log file: the start time in its name, its first and last line "
                       "times as stored, the exit code it records, its error lines and the file time",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "In AOSP update_engine (aosp/logging_android.cc SetupLogFile and DeleteOldLogs) the daemon creates "
                 "update_engine.<YYYYMMDD-HHMMSS> when it starts, the name in device local time with no zone, and "
                 "deletes the older ones beyond 5. One file therefore marks one start of the update_engine process; "
                 "whether a start is a boot is not proven, since init restarts a service that dies. File Time is the "
                 "modification time the input records for the file, as in Update Engine - Preferences. File Time "
                 "minus Last Line Time needs the UTC file time and takes the year of the file name (the next year "
                 "only when the name month is November or December and the line month January or February; "
                 "any other earlier line month leaves the cell blank), drops the microseconds and reads the last line time as if UTC: it "
                 "is arithmetic, not a zone. Exit Code is the signed integer of the last line that is the daemon's \"Update Engine "
                 "terminating with exit code <n>\" message with nothing after it. A file whose name is not "
                 "update_engine.<YYYYMMDD-HHMMSS> is logged and not read by either log artifact. Rows are in name order, "
                 "which on pixel3_a12 was not the order of the file times. Six files were seen on three of the public "
                 "images (sample_data), so the count on a device can exceed 5.",
        "paths": ('*/misc/update_engine_log/update_engine.*',),
        "output_types": "standard",
        "artifact_icon": "list",
        "sample_data": {
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 4 rows",
            "hickman_a13": "Android 13 | 6 rows",
            "userb2_a13": "Android 13 | 6 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 6 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
}

import datetime
import os
import pathlib
import re

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

_PREFS = {
    'boot-id': 'kPrefsBootId: boot id (/proc/sys/kernel/random/boot_id) when the keys were last saved',
    'previous-version': 'kPrefsPreviousVersion: ro.build.version.incremental when the keys were last saved',
    'previous-slot': 'kPrefsPreviousSlot: current boot slot (boot_control GetCurrentSlot) when the keys were last '
                     'saved',
}
_PREFS_DIR = 'update_engine/prefs'
_LINE = re.compile(r'^\[(\d{4}/\d{6}\.\d{6})\] (?:\[([A-Z]+):([^\]]*)\] )?(.*)$')
_NAME = re.compile(r'^update_engine\.(\d{8}-\d{6})$')
_EXIT = re.compile(r'^(?:A/B |Chrome OS )?Update Engine terminating with exit code (-?\d+)$')


def _usable(value):
    """Whether a recorded time is a nonzero, finite number."""
    return isinstance(value, (int, float)) and value != 0 and value == value and abs(value) != float('inf')


def _file_times(seeker, path):
    """(UTC seconds, reading with no zone) the input records for a staged file.

    The staged copy's own time is not used: for a FAT, exFAT or DOS-only zip reading it is
    that reading placed in the examiner's time zone.
    """
    infos = getattr(seeker, 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare)
                 if name in infos), None)
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if _usable(modified):
        return modified, ''
    # a reading with no zone comes before the older field, which is never read as its UTC time
    reading = getattr(times, 'modified_no_zone', None)
    if reading:
        return None, reading
    modified = getattr(info, 'modification_date', None)
    if _usable(modified):
        return modified, ''
    return None, ''


def _sec_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(seconds=value // 1)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _times(context, path):
    """(UTC file time or '', reading with no zone or '')."""
    recorded, reading = _file_times(context.get_seeker(), path)
    return _sec_to_utc(recorded), reading


def _rel_key(path, anchor=None):
    """The path below the folder `anchor` (posix); the base name without an anchor."""
    posix = pathlib.PurePath(path).as_posix()
    if anchor and f'/{anchor}/' in posix:
        return posix.rsplit(f'/{anchor}/', 1)[1]
    return os.path.basename(posix)


def _files(context, label, anchor=None):
    """(path, bytes) of each file, sorted by file name then path; a copy under a second root with the same key, bytes and recorded file
    times is read once."""
    seen, out = set(), []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if not os.path.isfile(file_found):
            continue
        try:
            with open(file_found, 'rb') as f:
                raw = f.read()
        except OSError as ex:
            logfunc(f'{label}: {context.get_relative_path(file_found)} not read: {type(ex).__name__}')
            continue
        key = (_rel_key(file_found, anchor), raw, _file_times(context.get_seeker(), file_found))
        if key not in seen:
            seen.add(key)
            out.append((file_found, raw))
    return sorted(out, key=lambda item: (os.path.basename(item[0]), item[0]))


def _lines(raw):
    """(line number in the file, line) of each line that is not blank."""
    # split at LF only (splitlines would also split at U+2028 or VT inside a message); CR is the CRLF remainder
    return [(number, line.rstrip('\r')) for number, line in
            enumerate(raw.decode('utf-8', 'backslashreplace').split('\n'), 1) if line.strip()]


@artifact_processor
def updateEnginePrefs(context):
    data_list, source_paths = [], []
    for file_found, raw in _files(context, 'Update Engine - Preferences', _PREFS_DIR):
        source_paths.append(file_found)
        key = _rel_key(file_found, _PREFS_DIR)
        data_list.append(_times(context, file_found) + (key, raw.decode('utf-8', 'backslashreplace'),
                                                        _PREFS.get(key, '')))
    data_headers = (('File Time (modified, UTC)', 'datetime'), 'File Time (modified, no zone, as recorded)', 'Key',
                    'Value (as stored)', 'AOSP Meaning (update_engine)')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def updateEngineLog(context):
    data_list, source_paths = [], []
    for file_found, raw in _files(context, 'Update Engine - Log'):
        name, lines = os.path.basename(file_found), _lines(raw)
        if not _NAME.match(name):
            logfunc(f'Update Engine - Log: {context.get_relative_path(file_found)}: name has no start time, '
                    'not read')
            continue
        if lines:
            source_paths.append(file_found)
        for number, line in lines:
            match = _LINE.match(line)
            stamp, level, where, message = match.groups(default='') if match else ('', '', '', line)
            data_list.append((stamp, level, where, message, name, number))
    data_headers = ('Line Time (as stored, zone not proven)', 'Level', 'Source', 'Message', 'Log File', 'Line')
    return data_headers, data_list, '\n'.join(source_paths)


def _offset(file_stamp, name_time, line_time):
    """File time minus the last line time read as UTC, with the year taken from the file name."""
    if not (file_stamp and name_time and line_time):
        return ''
    year = int(name_time[:4])
    if line_time[:2] < name_time[4:6]:
        if not (name_time[4:6] >= '11' and line_time[:2] <= '02'):
            return ''
        year += 1
    try:
        line = datetime.datetime.strptime(f'{year}{line_time[:11]}', '%Y%m%d/%H%M%S')
    except ValueError:
        return ''
    seconds = round((file_stamp - line.replace(tzinfo=datetime.timezone.utc)).total_seconds())
    sign, seconds = ('-' if seconds < 0 else '+'), abs(seconds)
    return f'{sign}{seconds // 3600}:{seconds // 60 % 60:02d}:{seconds % 60:02d}'


@artifact_processor
def updateEngineLogFiles(context):
    data_list, source_paths = [], []
    for file_found, raw in _files(context, 'Update Engine - Log Files'):
        name = os.path.basename(file_found)
        named = _NAME.match(name)
        if not named:
            logfunc(f'Update Engine - Log Files: {context.get_relative_path(file_found)}: name has no start time, '
                    'not read')
            continue
        source_paths.append(file_found)
        name_time = named.group(1)
        lines = _lines(raw)
        parsed = [match for match in (_LINE.match(line) for _number, line in lines) if match]
        first = parsed[0].group(1) if parsed else ''
        last = parsed[-1].group(1) if parsed else ''
        exits = [e.group(1) for e in (_EXIT.match(m.group(4)) for m in parsed) if e]
        stamp, reading = _times(context, file_found)
        data_list.append((stamp, reading, name_time, first, last, _offset(stamp, name_time, last), len(lines),
                          exits[-1] if exits else '', sum(1 for m in parsed if m.group(2) == 'ERROR'), name))
    data_headers = (('File Time (modified, UTC)', 'datetime'), 'File Time (modified, no zone, as recorded)',
                    'Log File Name Time (as stored, zone not proven)', 'First Line Time (as stored, zone not proven)',
                    'Last Line Time (as stored, zone not proven)', 'File Time minus Last Line Time', 'Lines',
                    'Exit Code (as stored)', 'Error Lines', 'Log File')
    return data_headers, data_list, '\n'.join(source_paths)
