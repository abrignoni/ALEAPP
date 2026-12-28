__artifacts_v2__ = {
    "magisk_policies": {
        "name": "Magisk - Superuser Policies",
        "description": "Root (superuser) decisions stored by Magisk in magisk.db per UID: the package when stored, "
                       "the policy and its expiry as stored",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-14",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "The policies table records a decision for a UID. A row does not establish use of root. "
                 "Labels follow QUERY, DENY and ALLOW in Magisk v23.0, "
                 "https://github.com/topjohnwu/Magisk/blob/v23.0/native/jni/include/db.hpp. "
                 "The package_name column is present on pixel3_a11 and pixel3_a12. It stays blank when absent. "
                 "Until is the stored value. Its unit is unverified.",
        "paths": ('*/adb/magisk.db*',),
        "output_types": ["html", "tsv", "lava"],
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
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-14",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "The settings and strings tables hold key and value pairs. An absent key gives no information "
                 "about the value in use.",
        "paths": ('*/adb/magisk.db*',),
        "output_types": ["html", "tsv", "lava"],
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
    "magisk_lists": {
        "name": "Magisk - Package and Process Lists",
        "description": "Package and process names recorded in the hidelist and denylist tables of magisk.db",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "The table identifies where the entry was stored. A row does not show whether a process ran. "
                 "The tables were empty on the four samples with this database. Populated rows were tested "
                 "with invented records.",
        "paths": ('*/adb/magisk.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "list",
        "sample_data": {
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "magisk_log": {
        "name": "Magisk - Daemon Log",
        "description": "Lines of the Magisk daemon log (magisk.log, and magisk.log.bak from an earlier boot): "
                       "time as stored, level, process and thread ids, message",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Each non-empty line of magisk.log or its backup contributes one row. "
                 "Line is the position among non-empty lines. The clock has no year or time zone. "
                 "Unrecognized lines stay in Message. The two formats follow the daemon log and logcat.",
        "paths": ('*/cache/magisk.log*',),
        "output_types": ["html", "tsv", "lava"],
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
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Path starts at the installation folder. The version fields come from util_functions.sh. "
                 "The modification time comes from the extraction. A clock reading without a zone stays as text.",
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

from scripts.artifacts.storagePathViews import canonical_path, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, null_absent_columns, open_sqlite_db_readonly

_POLICY = {0: 'query', 1: 'deny', 2: 'allow'}
# daemon.cpp logfile_writer (v23.0): strftime "%m-%d %T" + ".%03d %5d %5d %c : " + message
# Magisk 20.4 wrote logcat threadtime lines, with a tag before the colon
_LOG_LINE = re.compile(r'(\d\d-\d\d \d\d:\d\d:\d\d\.\d{3}) +(\d+) +(\d+) ([A-Z]) (?:\S+ +)?: (.*)')
_VERSION = re.compile(r"""MAGISK_VER=['"]?([^'"\s]*)""")
_VERSION_CODE = re.compile(r'MAGISK_VER_CODE=(\d+)')

def _system_path(relative, folder):
    """Return the path within a system folder, independent of the staging directory."""
    path = str(relative).replace('\\', '/').lstrip('/')
    if canonical_path(path)[0] != path:
        return ''
    parent, marker, inner = ('/' + path).partition('/' + folder + '/')
    if marker and (not parent or parent.endswith(('/data', '/userdata'))):
        return inner
    return ''


def _blank(value):
    return '' if value is None else value


def _tables(db):
    return {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def _policies_sql(db, path):
    if 'policies' not in _tables(db):
        return None
    query = 'SELECT uid, package_name, policy, until, logging, notification FROM policies ORDER BY 1'
    return null_absent_columns(path, query)


def _union_sql(db, columns, names):
    tables = _tables(db)
    parts = [f"SELECT '{name}', {columns} FROM {name}" for name in names if name in tables]
    return ' UNION ALL '.join(parts) + ' ORDER BY 1, 2' if parts else None


def _db_rows(context, label, build_sql):
    """Rows of each magisk.db with its relative path, and the paths read."""
    found, source_paths = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        if _system_path(relative, 'adb') != 'magisk.db':
            continue  # SQLite opens the sidecars through the database
        db, sql, rows = None, None, []
        try:
            db = open_sqlite_db_readonly(file_found)
            if db is None:
                logfunc(f'{label}: {relative} not opened')
                continue
            sql = build_sql(db, file_found)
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
        found.extend((relative, tuple(row)) for row in rows)
    suffix = ('Source File',) if len(source_paths) > 1 else ()
    return [row + ((relative,) if suffix else ()) for relative, row in found], source_paths, suffix


@artifact_processor
def magisk_policies(context):
    found, source_paths, suffix = _db_rows(context, 'Magisk - Superuser Policies', _policies_sql)
    data_list = [(_blank(uid), _blank(package), _POLICY.get(policy, ''), _blank(policy), _blank(until),
                  _blank(logging), _blank(notification), *source)
                 for uid, package, policy, until, logging, notification, *source in found]
    data_headers = ('UID (as stored)', 'Package', 'Policy', 'Policy (as stored)', 'Until (as stored)',
                    'Logging (as stored)', 'Notification (as stored)')
    return data_headers + suffix, data_list, '\n'.join(source_paths)


@artifact_processor
def magisk_settings(context):
    found, source_paths, suffix = _db_rows(context, 'Magisk - Daemon Settings',
                                   lambda db, _: _union_sql(db, 'key, value', ('settings', 'strings')))
    data_list = [tuple(_blank(value) for value in row) for row in found]
    return ('Table', 'Key', 'Value (as stored)') + suffix, data_list, '\n'.join(source_paths)


@artifact_processor
def magisk_lists(context):
    found, sources, suffix = _db_rows(
        context, 'Magisk - Package and Process Lists',
        lambda db, _: _union_sql(db, 'package_name, process', ('hidelist', 'denylist')))
    rows = [tuple(_blank(value) for value in row) for row in found]
    return ('Table', 'Package', 'Process') + suffix, rows, '\n'.join(sources)


@artifact_processor
def magisk_log(context):
    data_list, source_paths = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        name = _system_path(relative, 'cache')
        if name not in ('magisk.log', 'magisk.log.bak'):
            continue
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
    data_list, source_paths = [], []
    seeker = context.get_seeker()
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        inner = _system_path(relative, 'adb/magisk')
        if not inner or not os.path.isfile(file_found):
            continue
        try:
            size, sha = os.path.getsize(file_found), _sha256(file_found)
            version, code = _version(file_found) if inner == 'util_functions.sh' else ('', '')
        except OSError as ex:
            logfunc(f'Magisk - Installation Files: {relative} not read: {type(ex).__name__}')
            continue
        source_paths.append(file_found)
        recorded, reading = _file_times(seeker, file_found)
        data_list.append((_sec_to_utc(recorded), reading, inner, size, sha, version, code))
    data_list.sort(key=lambda row: row[2])
    data_headers = (('Modified (file time, UTC)', 'datetime'), 'Modified (file time, no zone, as recorded)', 'Path',
                    'Size', ('SHA-256', 'hash'), 'Magisk Version', 'Magisk Version Code')
    return data_headers, data_list, '\n'.join(source_paths)
