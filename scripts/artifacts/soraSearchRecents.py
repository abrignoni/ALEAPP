__artifacts_v2__ = {
    "sora_search_recents": {
        "name": "Sora - Search Recents",
        "description": "Entries of the recents list stored in the Sora file *_sora_search_recents.json under files/datastore/",
        "author": "@Jadoo4QFan",
        "creation_date": "2026-11-28",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Social Media",
        "notes": (
            "Reads each *_sora_search_recents.json under com.openai.sora/files/datastore/. "
            "Each file is JSON with a list at d.recents; every entry that is a JSON object "
            "becomes one row, "
            "and the keys id, username, display_name, follower_count, is_following, "
            "follows_you, is_blocked, verified, can_cameo, permalink and avatar_url are "
            "reported. Text values are shown as stored; a value that is not text is shown "
            "as Python prints it, and JSON true and false are shown as True and False. Any "
            "other key in an entry is not reported. A blank cell is a key that is absent, "
            "null or an empty string; in Follower Count and the true/false columns it is "
            "also a value of another type. "
            "Entity Type is a label this module assigns from the id prefix: 'user-' is User, "
            "'ch_' is Character, any other id is Unknown, and no id is blank. The labels are "
            "this module's reading of the prefix; the app's own meaning is not established. "
            "Account Scope is the file name before _sora_search_recents.json, as stored; its "
            "parts are not decoded. "
            "The entries in the one sample seen have no time key, and this module reports "
            "none. List Index is the position in d.recents, counted from 0, as stored; whether that order is recency, and how long the list can grow, is not "
            "established. "
            "A row from a rollback snapshot is left out when the live file of the same Android "
            "user has a row equal to it in every column but Source File, List Index included, "
            "so an entry that moved in the list is reported again under the snapshot path. "
            "Not read: any .preferences_pb file at the same path, and every other Sora file "
            "under files/datastore/ and databases/. "
            "The test case is invented data in the shape of a file from one real Android 15 "
            "device."
        ),
        "paths": ('*/com.openai.sora/files/datastore/*_sora_search_recents.json',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "search",
    }
}

import json
import os

from scripts.artifacts.storagePathViews import (
    android_user,
    snapshot_key,
    unique_files,
    without_snapshot_repeats,
)
from scripts.ilapfuncs import artifact_processor, logfunc

_FILE_SUFFIX = '_sora_search_recents.json'


def _android_user(rel_path):
    """Return the Android user ID for live storage views and rollback snapshots."""
    user_id = android_user(rel_path)
    if user_id:
        return user_id
    snap = snapshot_key(rel_path)
    if snap and '\x00' in snap:
        parts = snap.split('\x00')
        if len(parts) >= 2 and ':' in parts[1]:
            return parts[1].split(':', 1)[1]
    return ''


def _account_scope(file_path):
    """Return the file name before _sora_search_recents.json."""
    name = os.path.basename(file_path)
    if name.endswith(_FILE_SUFFIX):
        return name[:-len(_FILE_SUFFIX)]
    return ''


def _entity_type(profile_id):
    if not isinstance(profile_id, str) or not profile_id:
        return ''
    if profile_id.startswith('user-'):
        return 'User'
    if profile_id.startswith('ch_'):
        return 'Character'
    return 'Unknown'


def _as_text(value):
    if value is None:
        return ''
    return str(value)


def _as_bool(value):
    if isinstance(value, bool):
        return value
    return ''


def _as_int(value):
    if isinstance(value, int) and not isinstance(value, bool):
        return value
    return ''


@artifact_processor
def sora_search_recents(context):
    data_headers = (
        ('List Index', 'number'),
        'Android User',
        'Account Scope',
        'Entity Type',
        'Profile ID',
        'Username',
        'Display Name',
        ('Follower Count', 'number'),
        'Following',
        'Follows You',
        'Blocked',
        'Verified',
        'Can Cameo',
        'Permalink',
        'Avatar URL',
        'Source File',
    )

    data_list = []
    source_paths = set()

    for file_found in unique_files(context):
        file_found = str(file_found)
        if not os.path.isfile(file_found):
            continue
        if not os.path.basename(file_found).endswith(_FILE_SUFFIX):
            continue

        try:
            with open(file_found, 'r', encoding='utf-8') as handle:
                payload = json.load(handle)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as ex:
            reason = ex.strerror if isinstance(ex, OSError) else ex
            logfunc(f'Sora Search Recents: error reading '
                    f'{context.get_relative_path(file_found)}: {reason}')
            continue

        if not isinstance(payload, dict):
            logfunc('Sora Search Recents: unexpected JSON root in '
                    f'{context.get_relative_path(file_found)}')
            continue

        data_block = payload.get('d')
        if not isinstance(data_block, dict):
            continue

        recents = data_block.get('recents')
        if not isinstance(recents, list) or not recents:
            continue

        rel_path = context.get_relative_path(file_found)
        user_id = _android_user(rel_path)
        scope = _account_scope(file_found)
        added_any = False

        for idx, item in enumerate(recents):
            if not isinstance(item, dict):
                continue

            profile_id = _as_text(item.get('id'))
            data_list.append((
                idx,
                user_id,
                scope,
                _entity_type(profile_id),
                profile_id,
                _as_text(item.get('username')),
                _as_text(item.get('display_name')),
                _as_int(item.get('follower_count')),
                _as_bool(item.get('is_following')),
                _as_bool(item.get('follows_you')),
                _as_bool(item.get('is_blocked')),
                _as_bool(item.get('verified')),
                _as_bool(item.get('can_cameo')),
                _as_text(item.get('permalink')),
                _as_text(item.get('avatar_url')),
                rel_path,
            ))
            added_any = True

        if added_any:
            source_paths.add(file_found)

    if data_list:
        data_list = without_snapshot_repeats(data_list, source_index=-1)
        remaining_rel_paths = {row[-1] for row in data_list}
        source_paths = {
            path for path in source_paths
            if context.get_relative_path(path) in remaining_rel_paths
        }

    return data_headers, data_list, '\n'.join(sorted(source_paths))
