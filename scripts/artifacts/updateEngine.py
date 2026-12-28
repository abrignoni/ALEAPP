__artifacts_v2__ = {
    "updateEnginePrefs": {
        "name": "Update Engine - Preferences",
        "description": "The preferences update_engine keeps in /data/misc/update_engine/prefs, one file per key: the "
                       "key, value, encoding and file time",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The file path below prefs is the key. Encoding identifies UTF-8 text or hexadecimal bytes. "
                 "AOSP update_engine (26f0c1a3eeeca9e7dbe9f22748d93c05049ff2ee, "
                 "UpdatePrefsAndReportUpdateMetricsOnReboot) saves boot-id, previous-version and previous-slot "
                 "when the stored version or slot changes or the version is missing. "
                 "These values can predate the last boot.",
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
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Line time has no year or time zone. The clock can change within one file. "
                 "Line counts blank lines in the file. Unrecognized lines stay in Message. "
                 "AOSP update_engine uses local time in FileLogger::GetPrefix.",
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
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "The name records a daemon start in local time with no zone. A restart can occur without a boot. "
                 "File Modified comes from the extraction. A time with no zone stays as text. "
                 "Exit Code comes from the last termination message from the daemon. "
                 "Both log reports skip and log unsupported names before reading the file.",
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
_EXIT = re.compile(r'^(?:A/B )?Update Engine terminating with exit code (-?\d+)$')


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


def _files(context, label, logs=False):
    paths = sorted(map(str, unique_files(context)), key=lambda path: (os.path.basename(path), path))
    for path in paths:
        if logs:
            match = _NAME.fullmatch(os.path.basename(path))
            try:
                if not match:
                    raise ValueError
                datetime.datetime.strptime(match.group(1), '%Y%m%d-%H%M%S')
            except ValueError:
                logfunc(f'{label}: {context.get_relative_path(path)}: invalid log name, not read')
                continue
        try:
            with open(path, 'rb') as handle:
                raw = handle.read()
        except OSError as ex:
            logfunc(f'{label}: {context.get_relative_path(path)} not read: {type(ex).__name__}')
            continue
        yield path, raw


_BINARY_KEYS = {'manifest-bytes', 'update-state-signature-blob',
                'update-state-sha-256-context', 'update-state-signed-sha-256-context'}


def _value(key, raw):
    if key not in _BINARY_KEYS:
        try:
            text = raw.decode('utf-8')
        except UnicodeDecodeError:
            pass
        else:
            if all(c.isprintable() or c in '\t\r\n' for c in text):
                return text, 'UTF-8'
    return raw.hex(), 'Hex'


def _lines(raw):
    """(line number in the file, line) of each line that is not blank."""
    return [(number, line.rstrip('\r')) for number, line in
            enumerate(raw.decode('utf-8', 'backslashreplace').split('\n'), 1) if line.strip()]


@artifact_processor
def updateEnginePrefs(context):
    data_list, source_paths = [], []
    for file_found, raw in _files(context, 'Update Engine - Preferences'):
        source_paths.append(file_found)
        key = _rel_key(file_found, _PREFS_DIR)
        data_list.append(_times(context, file_found) + (key, *_value(key, raw), _PREFS.get(key, '')))
    data_headers = (('File Modified', 'datetime'), 'File Modified (no zone, as stored)', 'Key',
                    'Value', 'Encoding', 'AOSP Meaning (update_engine)')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def updateEngineLog(context):
    data_list, source_paths = [], []
    for file_found, raw in _files(context, 'Update Engine - Log', logs=True):
        name, lines = os.path.basename(file_found), _lines(raw)
        if lines:
            source_paths.append(file_found)
        for number, line in lines:
            match = _LINE.match(line)
            stamp, level, where, message = match.groups(default='') if match else ('', '', '', line)
            data_list.append((stamp, level, where, message, name, number))
    data_headers = ('Line Time (as stored, zone not proven)', 'Level', 'Source', 'Message', 'Log File', 'Line')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def updateEngineLogFiles(context):
    data_list, source_paths = [], []
    for file_found, raw in _files(context, 'Update Engine - Log Files', logs=True):
        name = os.path.basename(file_found)
        source_paths.append(file_found)
        name_time = name.partition('.')[2]
        lines = _lines(raw)
        parsed = [match for match in (_LINE.match(line) for _number, line in lines) if match]
        first = parsed[0].group(1) if parsed else ''
        last = parsed[-1].group(1) if parsed else ''
        exits = [e.group(1) for e in (_EXIT.match(m.group(4)) for m in parsed) if e]
        stamp, reading = _times(context, file_found)
        data_list.append((stamp, reading, name_time, first, last, len(lines),
                          exits[-1] if exits else '', sum(1 for m in parsed if m.group(2) == 'ERROR'), name))
    data_headers = (('File Modified', 'datetime'), 'File Modified (no zone, as stored)',
                    'Log File Name Time (as stored, zone not proven)', 'First Line Time (as stored, zone not proven)',
                    'Last Line Time (as stored, zone not proven)', 'Lines',
                    'Exit Code (as stored)', 'Error Lines', 'Log File')
    return data_headers, data_list, '\n'.join(source_paths)
