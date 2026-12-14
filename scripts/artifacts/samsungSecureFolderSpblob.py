__artifacts_v2__ = {
    "samsungSecureFolderSpblob": {
        "name": "Samsung Secure Folder - spblob",
        "description": "Parses Android/Samsung Synthetic Password Blob (spblob) files to determine lock type and Weaver usage per user.",
        "author": "@farhannurgh",
        "creation_date": "2026-12-13",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": (
            "Parses synthetic password protector metadata under system_de/<user_id>/spblob/ using the active sp-handle from locksettings.db. "
            "Based on Android 14 LockSettings / SyntheticPasswordManager implementation "
            "(https://cs.android.com/android/platform/superproject/+/android14-release:frameworks/base/services/core/java/com/android/server/locksettings/SyntheticPasswordManager.java); "
            "Samsung Knox implementations may differ. "
            "Note: This parser does not currently cover spblob directories located under system/users/<id>/ or backup copies under sec_backup_de found on some Samsung devices/images."
        ),
        "paths": ('*/system_de/*/spblob/*', '*/system/locksettings.db*'),
        "artifact_icon": "lock",
        "sample_data": {
            "samsungs20_a13": "Android 13 | 2 user rows (User 0 and User 150) | Samsung Galaxy S20 Full File System (NIST CFReDS 2026MSABCTFAndroid)"
        },
        "output_types": ["html", "tsv", "lava"]
    }
}

import os
import sqlite3
import struct
from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly


def _get_active_sp_handles(locksettings_files):
    handles = {}
    for db_path in locksettings_files:
        if not db_path.endswith('locksettings.db') or not os.path.isfile(db_path):
            continue
        conn = None
        try:
            conn = open_sqlite_db_readonly(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT user, value FROM locksettings WHERE name = 'sp-handle'")
            for user_id, val in cursor.fetchall():
                try:
                    int_val = int(val)
                    hex_handle = f"{int_val & 0xFFFFFFFFFFFFFFFF:016x}"
                    handles[str(user_id)] = hex_handle
                except (ValueError, TypeError):
                    continue
        except sqlite3.Error:
            pass
        finally:
            if conn:
                conn.close()
    return handles


def _parse_pwd_lock_type(pwd_path):
    if not pwd_path or not os.path.isfile(pwd_path):
        return "None"
    with open(pwd_path, 'rb') as f:
        header = f.read(4)
    if len(header) < 4:
        return "Unknown"
    cred_type = struct.unpack('>i', header)[0]
    cred_map = {
        -1: "None",
        1: "Pattern",
        2: "Password or PIN (Legacy)",
        3: "PIN",
        4: "Password",
    }
    return cred_map.get(cred_type, f"Unknown ({cred_type})")


@artifact_processor
def samsungSecureFolderSpblob(context):
    files_found = context.get_files_found()

    locksettings_files = [f for f in files_found if os.path.basename(f).startswith('locksettings.db')]
    spblob_files = [f for f in files_found if '/spblob/' in f.replace('\\', '/') and os.path.isfile(f)]

    active_handles = _get_active_sp_handles(locksettings_files)

    users_data = {}
    source_paths = []

    for file_path in spblob_files:
        spblob_dir = os.path.dirname(file_path)
        user_id_str = os.path.basename(os.path.dirname(spblob_dir))
        if not user_id_str.isdigit():
            continue

        file_name = os.path.basename(file_path)
        parts = file_name.split('.', 1)
        if len(parts) < 2:
            continue
        protector_id, ext = parts[0].lower(), parts[1].lower()

        users_data.setdefault(user_id_str, {}).setdefault(protector_id, {})[ext] = file_path
        source_paths.append(file_path)

    data_list = []

    for user_id_str in sorted(users_data.keys(), key=int):
        protectors = users_data[user_id_str]
        active_handle = active_handles.get(user_id_str)

        selected_protector = None
        if active_handle and active_handle in protectors:
            selected_protector = active_handle
        else:
            for prot_id, exts in sorted(protectors.items()):
                if prot_id != '0000000000000000' and 'pwd' in exts:
                    selected_protector = prot_id
                    break

        if selected_protector:
            exts = protectors[selected_protector]
            lock_type = _parse_pwd_lock_type(exts.get('pwd'))
            uses_weaver = "Yes" if 'weaver' in exts else "No"
        else:
            lock_type = "None"
            uses_weaver = "No"

        data_list.append((
            int(user_id_str),
            lock_type,
            uses_weaver,
        ))

    data_headers = (
        'User ID',
        'Lock Type',
        'Uses Weaver',
    )

    unique_sources = sorted(set(source_paths + [f for f in locksettings_files if os.path.isfile(f)]))
    return data_headers, data_list, '\n'.join(unique_sources)
