__artifacts_v2__ = {
    "sora_search_recents": {
        "name": "Sora - Search Recents",
        "description": "Profile and character summary records stored in the Sora DataStore file *_sora_search_recents.json",
        "author": "@Jadoo4QFan",
        "creation_date": "2026-11-28",
        "last_update_date": "2026-11-28",
        "requirements": "none",
        "category": "Social Media",
        "notes": (
            "Categorization: placed under Social Media because OpenAI Sora's consumer app "
            "(com.openai.sora) functions as a profile, follower, feed, and cameo social "
            "platform rather than a conversational assistant; OpenAI's ChatGPT modules "
            "(com.openai.chatgpt) reside under AI Assistants. "
            "Android storage and schema (verified against com.openai.sora APK v1.2026.112, "
            "versionCode 2611202): parses account-scoped DataStore JSON files matching "
            "*_sora_search_recents.json under com.openai.sora/files/datastore/ (older "
            ".preferences_pb files at the same store path are renamed to .json on "
            "migration). The filename prefix before _sora_search_recents.json is OpenAI's "
            "<user_id>__<account_id> scope token (LegacyAccountUserId; default account ID is "
            "'default'). Files use the DataStore JSON envelope {\"v\": 1, \"d\": "
            "{\"recents\": [...]}} encoded with JsonNamingStrategy.SnakeCase. In APK "
            "v1.2026.112, d.recents is typed strictly as a list of 11-field profile and "
            "character summary records (id, username, display_name, avatar_url, permalink, "
            "follower_count, is_following, is_blocked, follows_you, verified, can_cameo); it "
            "does not store free-text search queries or post/video items. Entity Type is "
            "derived from the id prefix ('user-' -> User, 'ch_' -> Character, otherwise "
            "Unknown). is_blocked defaults to false in the deserializer if absent and is "
            "explicitly serialized as false in observed files; follows_you, verified, "
            "can_cameo, display_name, and permalink are nullable. Blank cells indicate absent "
            "or null keys as stored. In the tested single-user, single-account Android "
            "extraction (4 rows), Android User, Account Scope, Follows You, and Blocked are "
            "uniform across all rows; each column is retained because multi-user devices, "
            "multi-account Sora profiles, reciprocal follows, and blocked profiles produce "
            "distinct values. In the same 4-row sample, Following and Verified hold identical "
            "values only because the single followed profile (@sora) is also the only "
            "verified profile; they map to independent keys (is_following and verified). "
            "Source File identifies which file path (including rollback "
            "snapshots) contributed each row when multiple DataStore files or snapshots are "
            "present. "
            "Records carry no per-entry timestamps; List Index preserves the 0-based array "
            "position as stored in d.recents. Insertion order, deduplication, and maximum "
            "list length were not exercised in com.openai.sora v1.2026.112 (the final "
            "post-shutdown build, where the writer for sora_search_recents was stubbed out), "
            "so array order is reported as stored without asserting recency. "
            "Companion Android stores: sibling *_sora_feed_recent_items.json is not parsed "
            "(3-day TTL feed cache for SoraFeedRepository); other local stores observed in "
            "v1.2026.112 are *_sora_user.json (account owner profile ID, invite quota, "
            "cameo profile IDs), databases/*_sora_cache.db (DBSoraUsersCache, 27-field "
            "cached profiles), and databases/*_websocket_topic_data.db (WebSocket topic "
            "offsets). No local SQLite or file cache for direct messages, drafts, or viewed "
            "posts was present in v1.2026.112. "
            "Android vs. iOS comparison (verified against decrypted com.openai.noface IPA "
            "v1.2026.076, built 2026-03-19): iOS Sora does not use DataStore JSON or SQLite; "
            "it stores recent profile entries in NSUserDefaults.standard "
            "(Library/Preferences/com.openai.noface.plist, key "
            "recent_search_user_profiles_v1) as a JSON-encoded array of 30-field "
            "ProfileResponse records (most-recent-first, deduplicated, capped at 20), and "
            "persists additional unencrypted .json caches under Library/Application Support/ "
            "(calpico-conversations-*, calpico-rooms-*, noface-nf2-*) and "
            "Documents/pending_posts-*. Because the two clients diverge in storage engine "
            "and schema, iOS recency ordering and the 20-item cap are not assumed for "
            "Android. No test data exists for Sora iOS, therefore, it cannot be added to iLEAPP."
            "Duplicate Android storage views (data/data, data/user/<n>, data_mirror, and "
            "byte-identical rollback snapshots) are collapsed via "
            "storagePathViews.unique_files, and duplicate rows from differing rollback "
            "snapshots are filtered via storagePathViews.without_snapshot_repeats."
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
    """Return the <user_id>__<account_id> prefix before _sora_search_recents.json."""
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
            logfunc(f'Sora Search Recents: error reading {file_found}: {ex}')
            continue

        if not isinstance(payload, dict):
            logfunc(f'Sora Search Recents: unexpected JSON root in {file_found}')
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
