__artifacts_v2__ = {
    "magisk_policies": {
        "name": "Magisk - Superuser Policies",
        "description": "Root (superuser) decisions stored by Magisk in magisk.db per UID: the package when stored, "
                       "the policy and its expiry as stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-14",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "One row per row of the policies table of data/adb/magisk.db. Policy labels follow the SuPolicy "
                 "enum of the Magisk app (INTERACTIVE 0, DENY 1, ALLOW 2, "
                 "https://github.com/topjohnwu/Magisk/blob/2c6adbc69ba0e5dce09cd13c6d9aca5de30efe76/app/src/main/"
                 "java/com/topjohnwu/magisk/core/model/su/SuPolicy.kt#L5-L7); the database is also written by the "
                 "native daemon, whose enum was not checked, so the stored number is shown beside the label. "
                 "Package is the package_name column, which older Magisk versions store and later ones do not "
                 "(blank then; the UID is not resolved). Until, Logging and Notification are as stored: their "
                 "units were not traced to a source. A policy row records a stored decision, not that root was "
                 "used: Superuser Log (magisk.py, sulogs.db) holds the requests. The hidelist (older versions) and "
                 "denylist (later) tables are not read: they held no row on any public image read.",
        "paths": ('*/adb/magisk.db*',),
        "output_types": "standard",
        "artifact_icon": "shield",
        "sample_data": {
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
            "userb2_a13": "Android 13 | 2 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "magisk_settings": {
        "name": "Magisk - Daemon Settings",
        "description": "The settings and strings tables of magisk.db, key and value as stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-14",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "data/adb/magisk.db settings (integer values) and strings (text values), one row per key, Table "
                 "naming which. Values are as stored: no setting was traced to a source. A key that is absent "
                 "is only absent from the database read: it does not show that a feature was off, nor which "
                 "value the daemon used.",
        "paths": ('*/adb/magisk.db*',),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "magisk_log": {
        "name": "Magisk - Daemon Log",
        "description": "Lines of the Magisk daemon log (magisk.log, and magisk.log.bak from an earlier boot): "
                       "time as stored, level, process and thread ids, message",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "data/cache/magisk.log and magisk.log.bak, one row per non-empty line; Line is its index among "
                 "the non-empty lines of its file. Line shape \"MM-DD HH:MM:SS.mmm PID TID L : message\", each "
                 "entry ended by a newline and a NUL byte (Magisk v23.0 daemon.cpp logfile_writer, "
                 "https://github.com/topjohnwu/Magisk/blob/97c1e181c5a96217021d96bcdc4d4e31fbfce2ac/native/jni/"
                 "core/daemon.cpp). The time has no year and no zone and is kept as text; it is not monotonic "
                 "across boot stages, so it is not converted. At that commit the log is renamed to .bak at "
                 "post-fs-data when it holds data, so .bak normally holds an earlier boot and older boots are "
                 "gone. A line without that shape is kept whole in Message with the other columns empty. "
                 "Identical lines of a second copy of the same file are reported once. Only Magisk 23.0 was "
                 "read on the public images for Magisk 23.0, 25.2 and 28.0. Magisk 20.4 (canary e66b0bf3, version "
                 "code 20425, pixel3_a11) wrote logcat threadtime lines, with the tag Magisk between the level "
                 "and the colon; the tag is left out of Message, and its two '--------- beginning of' lines "
                 "are kept whole.",
        "paths": ('*/cache/magisk.log*',),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "pixel3_a11": "Android 11 | 2249 rows",
            "pixel3_a12": "Android 12 | 137 rows",
            "hickman_a13": "Android 13 | 56 rows",
            "userb2_a13": "Android 13 | 24 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
    "magisk_files": {
        "name": "Magisk - Installation Files",
        "description": "Files of the Magisk installation folder data/adb/magisk: path, size, SHA-256, file time, "
                       "and the Magisk version recorded in util_functions.sh",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "One row per file under data/adb/magisk, Path relative to that folder. SHA-256 is computed over "
                 "the extracted file. Modified is the UTC modification time the input records for the file, not "
                 "a time written by Magisk, and blank when it records none (a reading with no zone is in its own "
                 "column, as recorded); on pixel3_a12 five binaries "
                 "carry 1 January 1981, earlier than the Magisk release, so it is not an install time. Magisk "
                 "Version and Version Code are read from the MAGISK_VER (quoted with ' or \") and MAGISK_VER_CODE "
                 "lines of "
                 "util_functions.sh, on that row only. A file listed here is installed, not proof it ran. "
                 "Byte-identical copies of the same file are reported once.",
        "paths": ('*/adb/magisk/*',),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "pixel3_a11": "Android 11 | 10 rows",
            "pixel3_a12": "Android 12 | 11 rows",
            "hickman_a13": "Android 13 | 12 rows",
            "userb2_a13": "Android 13 | 13 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
        },
    },
}

import datetime
import hashlib
import os
import re
import sqlite3

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

_POLICY = {0: 'interactive', 1: 'deny', 2: 'allow'}
# daemon.cpp logfile_writer (v23.0): strftime "%m-%d %T" + ".%03d %5d %5d %c : " + message
# Magisk 20.4 wrote logcat threadtime lines, with a tag before the colon
_LOG_LINE = re.compile(r'(\d\d-\d\d \d\d:\d\d:\d\d\.\d{3}) +(\d+) +(\d+) ([A-Z]) (?:\S+ +)?: (.*)')
_VERSION = re.compile(r"""MAGISK_VER=['"]?([^'"\s]*)""")
_VERSION_CODE = re.compile(r'MAGISK_VER_CODE=(\d+)')
_FOLDER = '/adb/magisk/'


def _blank(value):
    return '' if value is None else value


def _tables(db):
    return {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def _policies_sql(db):
    if 'policies' not in _tables(db):
        return None
    have = {row[1] for row in db.execute('PRAGMA table_info(policies)')}
    wanted = ('uid', 'package_name', 'policy', 'until', 'logging', 'notification')
    return f"SELECT {', '.join(name if name in have else 'NULL' for name in wanted)} FROM policies ORDER BY 1"


def _union_sql(db, columns, names, order):
    parts = [f"SELECT '{name}', {columns} FROM {name}" for name in names if name in _tables(db)]
    return ' UNION ALL '.join(parts) + f' ORDER BY {order}' if parts else None


def _db_rows(context, label, build_sql):
    """Rows of each magisk.db with its relative path, and the paths read."""
    found, source_paths = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if not file_found.endswith('magisk.db'):
            continue  # -wal and -shm are read through the database
        relative = context.get_relative_path(file_found)
        db, sql, rows = None, None, []
        try:
            db = open_sqlite_db_readonly(file_found)
            if db is None:
                logfunc(f'{label}: {relative} not opened')
                continue
            sql = build_sql(db)
            if sql:
                rows = db.execute(sql).fetchall()
        except sqlite3.Error as ex:
            logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
            continue
        finally:
            if db is not None:
                db.close()
        if not sql:
            logfunc(f'{label}: {relative} has none of the tables read')
        if rows:
            source_paths.append(file_found)
        found.extend(rows)
    return found, source_paths


@artifact_processor
def magisk_policies(context):
    found, source_paths = _db_rows(context, 'Magisk - Superuser Policies', _policies_sql)
    data_list = [(_blank(uid), _blank(package), _POLICY.get(policy, ''), _blank(policy), _blank(until),
                  _blank(logging), _blank(notification))
                 for uid, package, policy, until, logging, notification in found]
    data_headers = ('UID (as stored)', 'Package', 'Policy', 'Policy (as stored)', 'Until (as stored)',
                    'Logging (as stored)', 'Notification (as stored)')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def magisk_settings(context):
    found, source_paths = _db_rows(context, 'Magisk - Daemon Settings',
                                   lambda db: _union_sql(db, 'key, value', ('settings', 'strings'), '1, 2'))
    data_list = [tuple(_blank(value) for value in row) for row in found]
    return ('Table', 'Key', 'Value (as stored)'), data_list, '\n'.join(source_paths)


@artifact_processor
def magisk_log(context):
    data_list, source_paths, seen = [], [], set()
    for file_found in unique_files(context):
        file_found = str(file_found)
        name = os.path.basename(file_found)
        if name not in ('magisk.log', 'magisk.log.bak'):
            continue
        relative = context.get_relative_path(file_found)
        try:
            with open(file_found, 'rb') as f:
                text = f.read().decode('utf-8', 'replace')
        except OSError as ex:
            logfunc(f'Magisk - Daemon Log: {relative} not read: {type(ex).__name__}')
            continue
        lines = [line for line in (part.strip('\0') for part in text.split('\n')) if line.strip()]
        if lines:
            source_paths.append(file_found)
        for number, line in enumerate(lines, 1):
            if (name, number, line) in seen:
                continue  # the same line of a second copy of this file
            seen.add((name, number, line))
            match = _LOG_LINE.fullmatch(line)
            if match:
                when, pid, tid, level, message = match.groups()
                data_list.append((when, level, int(pid), int(tid), message, name, number))
            else:
                data_list.append(('', '', '', '', line, name, number))
    data_headers = ('Time (as stored, no year or zone)', 'Level', 'PID', 'TID', 'Message', 'Log File', 'Line')
    return data_headers, data_list, '\n'.join(source_paths)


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


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            digest.update(chunk)
    return digest.hexdigest()


def _version(path):
    with open(path, encoding='utf-8', errors='replace') as f:
        lines = f.read().splitlines()
    version = next((m.group(1) for m in (_VERSION.match(line) for line in lines) if m), '')
    code = next((int(m.group(1)) for m in (_VERSION_CODE.match(line) for line in lines) if m), '')
    return version, code


@artifact_processor
def magisk_files(context):
    data_list, source_paths, seen = [], [], set()
    seeker = context.get_seeker()
    for file_found in unique_files(context):
        file_found = str(file_found)
        unix = file_found.replace('\\', '/')
        if _FOLDER not in unix or not os.path.isfile(file_found):
            continue
        inner = unix.split(_FOLDER, 1)[1]
        relative = context.get_relative_path(file_found)
        try:
            size, sha = os.path.getsize(file_found), _sha256(file_found)
            version, code = _version(file_found) if inner == 'util_functions.sh' else ('', '')
        except OSError as ex:
            logfunc(f'Magisk - Installation Files: {relative} not read: {type(ex).__name__}')
            continue
        source_paths.append(file_found)
        if (inner, sha) in seen:
            continue  # a byte-identical copy of the same file
        seen.add((inner, sha))
        recorded, reading = _file_times(seeker, file_found)
        data_list.append((_sec_to_utc(recorded), reading, inner, size, sha, version, code))
    data_list.sort(key=lambda row: row[2])
    data_headers = (('Modified (file time, UTC)', 'datetime'), 'Modified (file time, no zone, as recorded)', 'Path',
                    'Size', ('SHA-256', 'hash'), 'Magisk Version', 'Magisk Version Code')
    return data_headers, data_list, '\n'.join(source_paths)
