__artifacts_v2__ = {
    "xiaohongshu_play_history": {
        "name": "Xiaohongshu (RED) - Play History",
        "description": "Entries in the Xiaohongshu play history store, with the note identifier, "
                       "the note title and description as stored, the user_name the row stores "
                       "and the recorded timestamp",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Read from the historyRecord table of the PlayHistoryRecordDB Room store in "
                 "com.xingin.xhs (Xiaohongshu, also published as RED and as Little Red Book).\nThe "
                 "user_name and user_id values are reported under their stored field names without "
                 "assigning either value to a note author or account owner. Which party each column names "
                 "is not established; values are reported as stored. On kevin_pocox7_a15 user_id held one "
                 "value on all 45 rows, equal to the User ID in the Account artifact, and user_name held 36 "
                 "distinct values, none equal to the Account nickname. No source was read for what either "
                 "field means. Original artifact contribution: @AlexisBrignoni, Claude. author_id is "
                 "populated on some rows and an empty string on others: 19 of the 45 rows on "
                 "kevin_pocox7_a15 held an empty string. It is reported as stored, so an empty cell is what "
                 "the database holds and not a value the parser dropped. The column is declared NOT NULL "
                 "DEFAULT '', so an empty string can be the column default. On kevin_pocox7_a15 the 19 empty "
                 "rows were the 19 earliest by timestamp.\nThe timestamp is Unix epoch milliseconds. Each "
                 "row names a note by its note_id. The table's primary key is user_id plus note_id, so it "
                 "holds at most one row per note for each user_id. Whether the timestamp is the first or the "
                 "latest play of that note is not established. The app names the database "
                 "PlayHistoryRecordDB and the table historyRecord. This artifact reports the rows without "
                 "asserting how much of a note was played or that the account holder saw any particular "
                 "part of it.\nNote Title and Note Description are stored by the app as the "
                 "note's own text and are reported as stored, in their original language, hashtags "
                 "included. The title was empty on some rows in the tested corpus while the description "
                 "was populated.\nScope: this artifact reads only the PlayHistoryRecordDB SQLite store. The account profile, recent "
                 "chats and app launch times are read from the app's MMKV stores by the other artifacts in"
                 " this module. databases/msgDB and databases/localRelationDB carried no SQLite header on "
                 "the tested corpora and are not read.",
        "paths": ('*/com.xingin.xhs/databases/PlayHistoryRecordDB*',),
        "output_types": "standard",
        "artifact_icon": "play-circle",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | Xiaohongshu | 45 rows",
            "sharon_a14": "Android 14 | Xiaohongshu | 0 rows (store not present)",
        },
    },
    "xiaohongshu_account": {
        "name": "Xiaohongshu (RED) - Account",
        "description": "The Xiaohongshu account profile and login record the app stored on "
                       "the device, with the user id, RED "
                       "id, display name, registration time and the profile fields the app "
                       "cached, including follower and following counts",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-03",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Read from the app's own MMKV stores with the vendored mmkv_parser: the profile "
                 "JSON in the com.xingin.xhs store (key_desc_userinfo) and the login record in "
                 "login_user_info_kv (login_account_info_key). One row, built from the latest write of "
                 "each key. Earlier writes of the same keys can remain in the store and are not "
                 "reported; on kevin_pocox7_a15 the profile key had 8 writes and the login key 2, and the "
                 "reported fields were the same in all of them. Account Role and Real Login come from "
                 "the login record. User ID, Geographic Zone and Holder Country are taken from the "
                 "profile JSON and, when empty there, from the login record; on kevin_pocox7_a15 "
                 "Geographic Zone and Holder Country came from the login record. Source File names "
                 "both stores where both were read. Bind Phone is the bind_phone field, a true or false "
                 "value on the tested account, not a phone number; its meaning is taken from the field "
                 "name. Both globs are scoped to "
                 "the package. Register Time is the register_time field, a Unix seconds value; on "
                 "kevin_pocox7_a15 it fell 14 seconds after the firstInstallTime packages.xml "
                 "records for the package, and this artifact does not assert whether it dates "
                 "the creation of the account or the app's first registration on the device. "
                 "Gender and Account Role are reported as stored. The count and location fields "
                 "are what the app cached and are blank where the app stored nothing. The "
                 "account's session id and token are in the same stores and are not reported. "
                 "Birthday, IP Location and Last Login Type were blank on the tested account and "
                 "are reported as stored.",
        "paths": ('*/com.xingin.xhs/files/mmkv/com.xingin.xhs',
                  '*/com.xingin.xhs/files/mmkv/login_user_info_kv'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | Xiaohongshu | 1 row",
        },
    },
    "xiaohongshu_recent_chats": {
        "name": "Xiaohongshu (RED) - Default Share Users",
        "description": "Users the Xiaohongshu app cached under its default share-user keys, with the account id the key names",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-03",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Read from the IMRecentChatsManager MMKV store, from the keys the app prefixes "
                 "IMRecentChatsManager_Default_Share_User_. One row per entry of the JSON list in the "
                 "latest write of each such key. Earlier writes can remain in the store and are not "
                 "reported (5 writes on kevin_pocox7_a15). Key Suffix is the part of the key after the "
                 "prefix, as stored; on kevin_pocox7_a15 it equalled the User ID in the Account "
                 "artifact. User ID, Nickname and Group Chat are the entry's user_id, nickname and "
                 "is_group_chat fields, reported as stored; their meaning is taken from the field "
                 "names. Each entry's image field, a URL, is not reported. Source and Type are reported "
                 "as stored. The store is named IMRecentChatsManager and the key prefix names the "
                 "entries default share users. What places a user in the list is not established: on "
                 "kevin_pocox7_a15 the two rows had different Source values, one reading as a "
                 "mutual-follow label and one as a recent-chat label. The list is not a message "
                 "history. databases/msgDB carried no "
                 "SQLite header on the tested corpora and is not read here.",
        "paths": ('*/com.xingin.xhs/files/mmkv/IMRecentChatsManager*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "message-circle",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | Xiaohongshu | 2 rows",
        },
    },
    "xiaohongshu_app_launches": {
        "name": "Xiaohongshu (RED) - App Launches",
        "description": "Values the Xiaohongshu app wrote to its last_launch_success_time key, one per write",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-03",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Read from every write of the last_launch_success_time key in the "
                 "app_cold_start_record MMKV store. Each write of the key is a separate entry in "
                 "the file until MMKV rewrites it; one row per entry, in Unix milliseconds. That "
                 "each write marks a launch is taken from the key name, and the store is named "
                 "app_cold_start_record, so the value may cover cold starts only. Entry Position in "
                 "File counts every entry in the store, including other keys, starting at 0; it gives "
                 "the order of the writes and is not a launch count. MMKV appends each write "
                 "and rewrites the file with duplicate keys removed when it fills, so older "
                 "entries can be dropped. On the tested image the earliest entry fell two "
                 "minutes after the first install time the platform recorded for the package, "
                 "which is consistent with no rewrite having removed entries since then; whether "
                 "the app writes the key on every launch is not established. Reference: Tencent, "
                 "MMKV design wiki, https://github.com/Tencent/MMKV/wiki/design, read 2026-10-03 "
                 "(the wiki link is not pinned to a revision)",
        "paths": ('*/com.xingin.xhs/files/mmkv/app_cold_start_record',),
        "output_types": "standard",
        "artifact_icon": "rotate-clockwise",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | Xiaohongshu | 21 rows",
        },
    },
}

# What this module does not cover, and why.
#
# The account profile, recent chats and app launch times are read from the app's MMKV
# stores under files/mmkv. The message bodies and contact relations are not:
#
# Xiaohongshu keeps its messages in databases/msgDB and its contact relations in
# databases/localRelationDB. In both tested corpora those files carry no SQLite
# header and measure Shannon entropy of 8.00 (msgDB) and 7.95 (localRelationDB)
# over the sampled bytes, while their -wal sidecars carry the standard SQLite WAL
# magic. That combination is consistent with page-level encryption of the main
# database, such as SQLCipher. The app links Tencent WCDB, whose dex strings name
# SQLiteCipherSpec and setCipherSpec, so the cipher is WCDB rather than plain
# SQLCipher. A search of the app's shared_prefs found no key. They are therefore
# not parsed here, and no claim is made about their contents.
#
# The same applies to xhs_common_demotion_cache.db, which is the largest store in
# the package at about 11 MB.
#
# databases/cg.db and databases/dim.db are readable SQLite but hold base64 blobs
# under single-letter column names, which in the tested corpus decoded to SDK
# configuration rather than user data, so they are not reported.

import json
import os

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, does_table_exist_in_db,
                               get_file_path, get_sqlite_db_records, logfunc)
from scripts.mmkv_parser import MMKVError, decode_value, read_dict, read_entries


def _text(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return value
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return value


def _store_dict(path):
    try:
        return read_dict(path)
    except (MMKVError, OSError) as error:
        logfunc(f'Xiaohongshu: could not read {os.path.basename(path)}: {error}')
        return {}


def _json(value):
    if isinstance(value, (bytes, bytearray)):
        try:
            value = value.decode('utf-8')
        except UnicodeDecodeError:
            return None
    if not isinstance(value, str) or value[:1] not in '{[':
        return None
    try:
        return json.loads(value)
    except ValueError:
        return None


@artifact_processor
def xiaohongshu_play_history(context):
    source_path = get_file_path(context.get_files_found(), 'PlayHistoryRecordDB')
    data_list = []

    if source_path and does_table_exist_in_db(source_path, 'historyRecord'):
        query = '''
        SELECT timestamp, note_title, note_desc, user_name, note_id, author_id, user_id
        FROM historyRecord
        ORDER BY timestamp
        '''
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((
                convert_unix_ts_to_utc(record[0]) if record[0] else '',
                record[1],
                record[2],
                record[3],
                record[4],
                record[5],
                record[6],
            ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'Note Title',
        'Note Description',
        "user_name (as stored)",
        'Note ID',
        'author_id (as stored)',
        "user_id (as stored)",
    )
    return data_headers, data_list, source_path


@artifact_processor
def xiaohongshu_account(context):
    data_headers = (
        ('Register Time', 'datetime'),
        'User ID',
        'RED ID',
        'Nickname',
        'Gender (as stored)',
        'Birthday',
        'IP Location',
        'Location',
        'Bind Phone (as stored)',
        'Geographic Zone',
        'Holder Country',
        'Account Role (as stored)',
        'Last Login Type',
        'Fans',
        'Follows',
        'Liked',
        'Collected',
        'Real Login',
        'Source File',
    )
    data_list = []
    sources = []
    profile = {}
    login = {}
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        base = os.path.basename(file_found)
        if base == 'com.xingin.xhs':
            profile = _json(_store_dict(file_found).get('key_desc_userinfo')) or {}
            sources.append(file_found)
        elif base == 'login_user_info_kv':
            login = _json(_store_dict(file_found).get('login_account_info_key')) or {}
            sources.append(file_found)
    if profile or login:
        register = profile.get('register_time')
        data_list.append((
            convert_unix_ts_to_utc(int(register)) if str(register).isdigit() else '',
            _text(profile.get('userid') or login.get('userId')),
            _text(profile.get('red_id')),
            _text(profile.get('nickname')),
            _text(profile.get('gender')),
            _text(profile.get('birthday')),
            _text(profile.get('ip_location')),
            _text(profile.get('location')),
            _text(profile.get('bind_phone')),
            _text(profile.get('account_geographic_zone') or login.get('geographicZone')),
            _text(profile.get('account_holder_country') or login.get('holderCountry')),
            _text(login.get('accountRole')),
            _text(profile.get('last_login_type')),
            _text(profile.get('fans')),
            _text(profile.get('follows')),
            _text(profile.get('liked')),
            _text(profile.get('collected')),
            _text(login.get('isRealLogin')),
            ', '.join(context.get_relative_path(path) for path in sources),
        ))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def xiaohongshu_recent_chats(context):
    data_headers = (
        'Key Suffix (as stored)',
        'User ID (as stored)',
        'Nickname',
        'Group Chat',
        'Source (as stored)',
        'Type (as stored)',
        'Source File',
    )
    data_list = []
    sources = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        base = os.path.basename(file_found)
        if os.path.isdir(file_found) or file_found.endswith('.crc') or not base.startswith('IMRecentChatsManager'):
            continue
        rows = 0
        for key, value in _store_dict(file_found).items():
            if not key.startswith('IMRecentChatsManager_Default_Share_User_'):
                continue
            for entry in _json(value) or []:
                if not isinstance(entry, dict):
                    continue
                data_list.append((
                    key[len('IMRecentChatsManager_Default_Share_User_'):],
                    _text(entry.get('user_id')),
                    _text(entry.get('nickname')),
                    _text(entry.get('is_group_chat')),
                    _text(entry.get('source')),
                    _text(entry.get('type')),
                    context.get_relative_path(file_found),
                ))
                rows += 1
        if rows:
            sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def xiaohongshu_app_launches(context):
    data_headers = (
        ('last_launch_success_time', 'datetime'),
        ('Entry Position in File', 'number'),
        'Source File',
    )
    data_list = []
    source = ''
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isdir(file_found) or os.path.basename(file_found) != 'app_cold_start_record':
            continue
        try:
            entries = read_entries(file_found)
        except (MMKVError, OSError) as error:
            logfunc(f'Xiaohongshu: could not read {os.path.basename(file_found)}: {error}')
            continue
        rows = 0
        for index, (key, raw) in enumerate(entries):
            if key != 'last_launch_success_time':
                continue
            value = decode_value(raw)
            if isinstance(value, int):
                data_list.append((convert_unix_ts_to_utc(value), index,
                                  context.get_relative_path(file_found)))
                rows += 1
        if rows:
            source = file_found
    return data_headers, data_list, source
