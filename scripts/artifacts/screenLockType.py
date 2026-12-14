__artifacts_v2__ = {
    "screenLockType": {
        "name": "Screen Lock Type",
        "description": "Kind of screen lock (none, pattern, PIN or password) recorded in each Android "
                       "user's current lock screen protector, and whether that protector has a valid "
                       "Weaver slot file. A user whose current protector is not in the extraction gets "
                       "no row.",
        "author": "@farhannurgh",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per Android user whose current protector is in the extraction. The current "
                 "protector is the one named by the sp-handle value in system/locksettings.db; its files "
                 "are in system_de/<user>/spblob/. Other protectors in the same folder are not read. Lock "
                 "Type is the credential type at the start of the protector's .pwd file: -1 None, "
                 "1 Pattern, 2 Password or PIN, 3 PIN, 4 Password. Android 14 does the same, and also "
                 "reads None when the protector has no .pwd file "
                 "(https://android.googlesource.com/platform/frameworks/base/+/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/locksettings/SyntheticPasswordManager.java#713, "
                 "values at "
                 "https://android.googlesource.com/platform/frameworks/base/+/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/com/android/internal/widget/LockPatternUtils.java#110). "
                 "None can therefore also mean that the .pwd file is missing from the extraction. Any "
                 "other value is shown as a number, and a .pwd file shorter than 4 bytes reads Not "
                 "readable. Uses Weaver is Yes when the protector has a valid .weaver file: Android 14 "
                 "then checks the lock with Weaver. Without one it uses Gatekeeper, and may use neither "
                 "when no lock is set (line 1269 of the first file). No can also mean that the .weaver "
                 "file is missing from the extraction. A row can read None with Uses Weaver Yes: "
                 "Android 14 can give a protector a Weaver slot when no lock is set (line 934). Android "
                 "versions other than 14 and manufacturers' own changes, Samsung's included, were not "
                 "sourced. The lock itself is not recovered, and this does not say when it was set or "
                 "used. The Lock Settings artifact shows sp-handle-ts where the database has it, which "
                 "Android 14 writes when it sets the current protector. A user whose sp-handle names a "
                 "protector that is not in system_de, or who has protector files in system_de but no "
                 "sp-handle, is named in the log and gets no row. Some Samsung images also hold spblob "
                 "folders under system/users/<id>/ or sec_backup_de/<id>/; those are not read.",
        "paths": (
            '*/system/locksettings.db*',
            '*/system_de/*/spblob/*.spblob',
            '*/system_de/*/spblob/*.pwd',
            '*/system_de/*/spblob/*.weaver',
        ),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "lock",
        "sample_data": {
            "cookbook_a11": "Android 11 | 2 rows",
            "galaxys10_a10": "Android 10 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | 1 row",
            "russell_a14": "Android 14 | 2 rows",
            "samsungs20_a13": "Android 13 | 2 rows",
            "sharon_a13": "Android 13 | 1 row",
        },
    }
}

import re
import sqlite3
import struct

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

_PROTECTOR_FILE = re.compile(r'(?:^|(.*)/)system_de/(\d+)/spblob/([0-9a-f]{16})\.(spblob|pwd|weaver)')
_LOCKSETTINGS = re.compile(r'(?:^|(.*)/)system/locksettings\.db')
# LockPatternUtils.CREDENTIAL_TYPE_* (see the notes for the commit).
_LOCK_TYPES = {-1: 'None', 1: 'Pattern', 2: 'Password or PIN', 3: 'PIN', 4: 'Password'}
_WEAVER_LENGTH = 5
_WEAVER_VERSION = 1


def _current_protectors(path):
    """{user: protector ID as its files are named} from the sp-handle rows of a locksettings.db."""
    db = open_sqlite_db_readonly(path)
    if db is None:
        return {}
    try:
        rows = db.execute("SELECT user, value FROM locksettings WHERE name = 'sp-handle'").fetchall()
    except sqlite3.Error as ex:
        logfunc(f'Screen Lock Type: could not read locksettings.db: {ex}')
        return {}
    finally:
        db.close()
    protectors = {}
    for user, value in rows:
        try:
            # Stored as a signed 64-bit number; the files use it as 16 hexadecimal digits.
            protectors[int(user)] = f'{int(value) & 0xFFFFFFFFFFFFFFFF:016x}'
        except (TypeError, ValueError):
            logfunc(f'Screen Lock Type: the sp-handle of user {user} is not a number')
    return protectors


def _read_start(path, length):
    with open(path, 'rb') as handle:
        return handle.read(length)


def _lock_type(path):
    if path is None:
        return 'None'
    start = _read_start(path, 4)
    if len(start) < 4:
        return 'Not readable (.pwd file is cut short)'
    # Android ignores the first two bytes of the number (PasswordData.fromBytes).
    value = struct.unpack('>2xh', start)[0]
    return _LOCK_TYPES.get(value, str(value))


def _uses_weaver(path):
    if path is None:
        return 'No'
    data = _read_start(path, _WEAVER_LENGTH + 1)
    return 'Yes' if len(data) == _WEAVER_LENGTH and data[0] == _WEAVER_VERSION else 'No'


@artifact_processor
def screenLockType(context):
    data_headers = ('User ID', 'Lock Type', 'Uses Weaver')
    databases = []
    files = {}  # {(data folder, user): {protector ID: {extension: path}}}
    for path in context.get_files_found():
        path = str(path)
        relative = context.get_relative_path(path).replace('\\', '/')
        database = _LOCKSETTINGS.fullmatch(relative)
        if database:
            databases.append((database.group(1) or '', path))
            continue
        found = _PROTECTOR_FILE.fullmatch(relative)
        if found:
            folder, user, protector, extension = found.groups()
            files.setdefault((folder or '', int(user)), {}).setdefault(protector, {})[extension] = path

    data_list = []
    sources = []
    current_users = set()
    for folder, database in sorted(databases):
        for user, protector in sorted(_current_protectors(database).items()):
            current_users.add((folder, user))
            current = files.get((folder, user), {}).get(protector, {})
            if 'spblob' not in current:
                logfunc(f'Screen Lock Type: the current protector of user {user} is not in system_de')
                continue
            data_list.append((user, _lock_type(current.get('pwd')), _uses_weaver(current.get('weaver'))))
            for path in (database, *current.values()):
                if path not in sources:
                    sources.append(path)

    for _folder, user in sorted(set(files) - current_users):
        logfunc(f'Screen Lock Type: user {user} has protector files but no readable sp-handle')

    return data_headers, data_list, '\n'.join(sources)
