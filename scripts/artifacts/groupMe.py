__artifacts_v2__ = {
    "get_groupMe": {
        "name": "GroupMe - Group Information",
        "description": "GroupMe group information",
        "author": "Josh Hickman (josh@thebinaryhick.blog)",
        "creation_date": "2021-02-01",
        "last_update_date": "2026-12-24",
        "requirements": "None",
        "category": "Messaging",
        "notes": "Message Count (stored) and Attachment Count (stored) are the counter values held in "
                 "the groups table; they are not counts of the messages and attachments recovered by "
                 "this artifact. Group Creator and Creator Role are read from the creator's own "
                 "membership row for that group (the members row matching both the group's "
                 "creator_user_id and its group_id; the members table has a unique index on user_id "
                 "and group_id, so a group is reported once). A group whose creator has no row in "
                 "the members table is reported with both cells empty; no tested image held such a "
                 "group, and this was exercised on a constructed copy of the pixel7a_a14 database "
                 "with the creator's members row removed. " "Every groupme.db found is read once per storage location: the views of one app "
                 "directory (data/data, data/user/0, data_mirror) are read once, and a second Android "
                 "user's copy is read as well. Android User names the user the store was read "
                 "from, or the rollback snapshot it sits in, from the storage path; on the tested "
                 "images the store was found only under user 0. "
                 "The -journal, -wal and -shm files are never opened as the database. On "
                 "pixel3_a12 the database sits under three views and is read once; no tested image "
                 "holds a second user's copy.",
        "paths": ('*/com.groupme.android/databases/groupme.db*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.groupme.android vc 240460204 | 1 row",
            "pixel3_a12": "Android 12 | com.groupme.android vc 213010104 | 2 rows",
            "russell_pixel6a_a13": "Android 13 | com.groupme.android vc 231500204 | 1 row",
            "russell_a14": "Android 14 | com.groupme.android vc 242190204 | 0 rows",
            "hickman_a13": "Android 13 | 2 rows",
        },
    },
    "get_groupMe_chat": {
        "name": "GroupMe - Chat Information",
        "description": "GroupMe chat information",
        "author": "Josh Hickman (josh@thebinaryhick.blog), @AlexisBrignoni, Codex, Claude",
        "creation_date": "2021-02-01",
        "last_update_date": "2026-12-24",
        "requirements": "None",
        "category": "Messaging",
        "notes": "Direction is Outgoing when the message's user_id is the logged-in account's user ID and Incoming "
                 "when it is not. The account's ID is read from the same app folder, from files/mmkv/mmkv.default or"
                 " databases/tray.db (see GroupMe - Account). Direction is blank on system messages, and on every "
                 "row when no account ID is found. A non-system row from a service sender also reads as Incoming. On"
                 " pixel3_a12 and pixel7a_a14 it was compared with the image creator's published log of sent and "
                 "received items. Of 43 log entries, 38 had a stored message in the same minute and all 38 agreed. 2"
                 " had the message within 5 seconds of that minute, with the same direction. The 3 call entries had "
                 "only system rows in that minute, which carry no Direction. Only the account stored in the app "
                 "folder is used. Messages sent from another account used on the device read as Incoming. LAVA's "
                 "conversation view puts every row that is not Outgoing on the received side, so rows with a blank "
                 "Direction show there. Conversation is the group name, or the chats table's name for a direct "
                 "message, or the Conversation ID when neither is stored. On pixel7a_a14 and hickman_a13 a direct "
                 "message's Conversation ID was the other person's user ID. "
                 "Picture is the copy of the message's picture kept in the app's groupme_image_cache folder. "
                 "The parser looks for a file named with the Java String.hashCode of the picture's web address"
                 " followed by 0 or .0, then of the address with .large and with .preview added, in the cache "
                 "of the same Android user. Every matched file on the tested images ended in 0. That naming is"
                 " derived from the files, not from the app's code. Picture was filled on 2 of the 4 messages "
                 "with a Picture URL on pixel3_a12, 4 of 10 on pixel7a_a14 and 5 of 9 on hickman_a13. On 10 of"
                 " those 11 the file's width and height equal the Picture Width and Picture Height of the "
                 "message; on the other only the .large copy was cached and it is smaller. A blank Picture "
                 "beside a Picture URL means no cached copy was found under those names. Picture URI is not "
                 "followed: on the tested images it held a content:// or file:// address, and its meaning is "
                 "not established. The tested images hold no message with a Video URL and none marked as a "
                 "GIF. "
                 "Conversation Key is the user the store was read from (or the rollback snapshot it "
                 "sits in), a colon and the Conversation "
                 "ID, so two users' chats with the same ID stay apart in LAVA's conversation view. "
                 "Message Deletion Time and Message Deletion Actor (as stored) are the messages table's "
                 "deleted_at and deletion_actor columns. deleted_at is 0 where no deletion timestamp is "
                 "stored, reported here as an empty cell rather than an epoch date. The database's own "
                 "search_messages_view selects only rows where deleted_at = 0. The value domain of "
                 "deletion_actor is not documented, so it is reported as stored; 'sender' is the only "
                 "value seen in the tested images, and the app binary references the literals 'sender' "
                 "and 'admin' in the method that handles these two columns "
                 "(com.groupme.android.message.MessageUtils.getAffectedItems, base.apk of "
                 "com.groupme.android vc 240460204). On the two deleted rows in the tested images (one "
                 "on pixel7a_a14, one on hickman_a13) the stored message_text reads the literal 'This "
                 "message was deleted'. read (as stored) "
                 "is the messages.read value returned by SQLite without a value mapping; what sets it "
                 "and the meanings of its values are not established. Message Hidden "
                 "(as stored) is the stored integer rather than Yes/No, because the column takes values "
                 "beyond 0 and 1: the only non-zero value seen is 2, on a system row reading 'A message "
                 "was deleted.' A store whose messages table lacks deleted_at and deletion_actor "
                 "has them "
                 "read as NULL, which was exercised on a constructed copy with the two columns dropped "
                 "and not on any tested image. " "Every groupme.db found is read once per storage location: the views of one app "
                 "directory (data/data, data/user/0, data_mirror) are read once, and a second Android "
                 "user's copy is read as well; Conversation Key carries the Android user, so rows from "
                 "two users stay apart in the conversation view. The -journal, -wal and -shm files are "
                 "never opened as the database. On "
                 "pixel3_a12 the database sits under three views and is read once; no tested image "
                 "holds a second user's copy.",
        "paths": ('*/com.groupme.android/databases/groupme.db*',
                  '*/com.groupme.android/databases/tray.db*',
                  '*/com.groupme.android/files/mmkv/mmkv.default',
                  '*/com.groupme.android/files/mmkv/mmkv.default.crc',
                  '*/com.groupme.android/cache/groupme_image_cache/*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Conversation",
                "textColumn": "Message",
                "mediaColumn": "Picture",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Time",
                "senderColumn": "Message Sender",
                "sentMessageStaticLabel": "Account Owner",
            }
        },
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.groupme.android vc 240460204 | 86 rows",
            "pixel3_a12": "Android 12 | com.groupme.android vc 213010104 | 26 rows",
            "russell_pixel6a_a13": "Android 13 | com.groupme.android vc 231500204 | 1 row",
            "russell_a14": "Android 14 | com.groupme.android vc 242190204 | 0 rows",
            "hickman_a13": "Android 13 | 59 rows",
        },
    },
    "groupme_cached_images": {
        "name": "GroupMe - Cached Images",
        "description": "Images in the GroupMe app's image cache, with the web address and the database columns "
                       "that name each one.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per image file in the app's groupme_image_cache folder. Recorded In lists the "
                 "groupme.db columns that hold the web address whose hash is the file's name (Java "
                 "String.hashCode of the address, or of the address with .large or .preview added, followed by"
                 " 0 or .0), read from every column whose name ends in url. messages.photo_url is the column "
                 "GroupMe - Chat Information reports as Picture URL; what the other columns hold is known here"
                 " only from their names. The file naming is derived from the files, not from the app's code. "
                 "Rendition is the ending that was added, blank for the address itself. Recorded In, Image URL"
                 " and Rendition are blank when no address in the database gives the file's name: 7 of 13 "
                 "files on pixel3_a12, 11 of 24 on pixel7a_a14, 12 of 24 on hickman_a13 and 5 of 7 on "
                 "russell_pixel6a_a13. Why a file has no address there is not established, so a blank does not"
                 " show that a message was deleted. File Modified is the modification time the tool reads from"
                 " the input for the file, as a UTC time; what the app was doing then is not established. For "
                 "a folder or single-file input it is the time the operating system reports for that file on "
                 "the examiner's machine. When the input holds a date and time with no zone, File Modified is "
                 "blank and Modified (no zone, as stored) shows that reading; it was blank on every row of the"
                 " tested images. On the tested images the cache was in shared storage "
                 "(media/<n>/Android/data). russell_pixel6a_a13 also lists it under mnt/pass_through, and each"
                 " file is reported once. Files in the separate groupme_gif_cache folder are not listed.",
        "paths": ('*/com.groupme.android/cache/groupme_image_cache/*',
                  '*/com.groupme.android/databases/groupme.db*'),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "pixel3_a12": "Android 12 | com.groupme.android vc 213010104 | 13 rows",
            "pixel7a_a14": "Android 14 | com.groupme.android vc 240460204 | 24 rows",
            "hickman_a13": "Android 13 | 24 rows",
            "russell_pixel6a_a13": "Android 13 | com.groupme.android vc 231500204 | 7 rows",
            "russell_a14": "Android 14 | com.groupme.android vc 242190204 | 0 rows, no groupme_image_cache folder",
        },
    },
    "groupme_account": {
        "name": "GroupMe - Account",
        "description": "The GroupMe account logged in on the device: user ID, name, email and phone "
                       "number, as the app stored them.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "None",
        "category": "Accounts & Credentials",
        "notes": "Read from the com.groupme.android.preference.account entries of "
                 "files/mmkv/mmkv.default, or of databases/tray.db when that file has none. "
                 "The app also stores an access token there. It is not reported. User ID is "
                 "the value the messages table stores in user_id for the account's own messages. On "
                 "pixel3_a12 and pixel7a_a14 the messages carrying this ID matched the sent entries of "
                 "the image creator's published log.",
        "paths": ('*/com.groupme.android/databases/tray.db*',
                  '*/com.groupme.android/files/mmkv/mmkv.default',
                  '*/com.groupme.android/files/mmkv/mmkv.default.crc'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.groupme.android vc 240460204 | 1 row",
            "pixel3_a12": "Android 12 | com.groupme.android vc 213010104 | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.groupme.android vc 231500204 | 1 row",
            "russell_a14": "Android 14 | com.groupme.android vc 242190204 | 0 rows",
            "hickman_a13": "Android 13 | 1 row",
        },
    },
}

import datetime
import re
import sqlite3
from pathlib import Path

from scripts.artifacts.FCMQueuedMessagesGroupMe import _RENDITIONS, _java_string_hash_code
from scripts.artifacts.TorBrowser import _file_times, _utc
from scripts.artifacts.storagePathViews import android_user, app_folders, canonical_path, snapshot_key, store_user, unique_files
from scripts.ilapfuncs import (
    artifact_processor, check_in_media, does_table_exist_in_db, get_sqlite_db_records, logfunc, null_absent_columns)
from scripts.mmkv_parser import MMKVError, read_dict

ACCOUNT_KEY = 'com.groupme.android.preference.account.'
_CACHE_ENTRY = re.compile(r'-?\d+(?:\.\d+)?$')
_SHARED_USER = re.compile(r'/(?:media|emulated)/(\d+)/Android/data/')


def _store_paths(context):
    """Every groupme.db the seeker found, one per storage location.

    The paths glob also matches groupme.db-journal, -wal and -shm, so taking the first
    match could open a sidecar as the database. unique_files collapses the views of one
    app directory (data/data, data/user/0, data_mirror) and keeps a second Android
    user's copy, which is read too.
    """
    return [path for path in unique_files(context) if Path(path).name == 'groupme.db']


def _app_folder(context, path):
    """The app data folder a file sits in, the same for every storage view of it."""
    return canonical_path(context.get_relative_path(path))[0].split('/com.groupme.android/')[0]


def _user(relative_path):
    """The Android user of an app file, also when it sits in a rollback snapshot."""
    snapshot = snapshot_key(relative_path)
    return snapshot.split('\x00')[1].split(':')[1] if snapshot else android_user(relative_path)


def _cache_places(context, store_path):
    """Where the pictures of one groupme.db are kept: its own app folder, then its user's shared storage."""
    relative = context.get_relative_path(store_path)
    return *app_folders(relative, 'com.groupme.android'), f'shared {_user(relative)}'


def _cached_images(context):
    """{(place, entry name): (Android user, path)} of the image cache, in shared storage or the app folder."""
    index = {}
    for path in unique_files(context):
        relative = '/' + context.get_relative_path(path).replace('\\', '/')
        folder, _, name = relative.rpartition('/')
        if folder.endswith('/com.groupme.android/cache/groupme_image_cache') and _CACHE_ENTRY.match(name):
            shared = _SHARED_USER.search(relative)
            if shared:
                index.setdefault((f'shared {shared.group(1)}', name), (shared.group(1), str(path)))
            else:
                index.setdefault((_app_folder(context, path), name), (_user(relative), str(path)))
    return index


def _cache_names(url, rendition):
    """The two spellings of the cache entry name the app derives from an image address."""
    key = _java_string_hash_code(url + rendition)
    return f'{key}0', f'{key}.0'


def _picture(url, places, cached):
    """The cached copy of a message's picture, the full address before its smaller renditions."""
    for rendition in _RENDITIONS if url else ():
        for name in _cache_names(url, rendition):
            for place in places:
                path = cached.get((place, name), ('', None))[1]
                reference = check_in_media(path, 'GroupMe picture' + rendition) if path else None
                if reference:
                    return reference
    return ''


def _optional_records(context, path, query):
    """Rows of a store that only adds to the messages, so a damaged one is logged and skipped."""
    try:
        return list(get_sqlite_db_records(path, query))
    except sqlite3.DatabaseError as ex:
        logfunc(f'GroupMe: {context.get_relative_path(path)} not read: {ex}')
        return []


def _accounts(context):
    """{app folder: (account entries, file read)}, from MMKV first and tray.db after it."""
    accounts = {}
    files = unique_files(context)
    for path in files:
        if Path(path).name == 'mmkv.default':
            try:
                entries = read_dict(path)
            except (MMKVError, OSError) as ex:
                logfunc(f'GroupMe: {context.get_relative_path(path)} not read: {type(ex).__name__}')
                continue
            if entries.get(ACCOUNT_KEY + 'USER_ID'):
                accounts[_app_folder(context, path)] = (entries, path)
    for path in files:
        folder = _app_folder(context, path)
        if Path(path).name == 'tray.db' and folder not in accounts:
            entries = dict(_optional_records(context, path, 'SELECT KEY, VALUE FROM TrayPreferences'))
            if entries.get(ACCOUNT_KEY + 'USER_ID'):
                accounts[folder] = (entries, path)
    return accounts


def _sec_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value), datetime.timezone.utc)
    return ''


@artifact_processor
def get_groupMe(context):
    store_paths = _store_paths(context)
    query = '''
        SELECT
        groups.created_at,
        groups.name,
        groups.group_type,
        members.user_real_name,
        members.role,
        groups.message_count,
        groups.attachment_count,
        groups.last_message_created_at,
        groups.updated_at
        FROM groups
        LEFT JOIN members ON members.user_id=groups.creator_user_id
        AND members.group_id=groups.group_id
        ORDER BY groups.created_at ASC
    '''

    data_list = []
    for source_path in store_paths:
        user = store_user(context.get_relative_path(source_path))
        for row in get_sqlite_db_records(source_path, query):
            data_list.append((_sec_to_utc(row[0]), row[1], row[2], row[3], row[4], row[5], row[6],
                              _sec_to_utc(row[7]), _sec_to_utc(row[8]), user))

    data_headers = (('Group Creation Time', 'datetime'), 'Group Name', 'Group Type', 'Group Creator', 'Creator Role',
                    'Message Count (stored)', 'Attachment Count (stored)',
                    ('Time of Last Message in Group', 'datetime'), ('Time Group Last Updated', 'datetime'),
                    'Android User')
    return data_headers, data_list, '\n'.join(store_paths)


@artifact_processor
def get_groupMe_chat(context):
    store_paths = _store_paths(context)
    query = '''
        SELECT
        messages.created_at,
        messages.deleted_at,
        groups.name,
        messages.name,
        messages.sender_type,
        CASE WHEN messages.is_system=0 THEN "No" WHEN messages.is_system=1 THEN "Yes" END,
        messages.hidden,
        messages.read,
        messages.deletion_actor,
        messages.message_text,
        messages.photo_url,
        messages.photo_uri,
        messages.photo_width,
        messages.photo_height,
        CASE WHEN messages.photo_is_gif=0 THEN "No" WHEN messages.photo_is_gif=1 THEN "Yes" END,
        messages.video_url,
        messages.location_lat,
        messages.location_lng,
        messages.location_name,
        messages.user_id,
        messages.is_system,
        messages.conversation_id,
        groups.name
        FROM messages
        LEFT JOIN groups ON groups.group_id=messages.conversation_id
        ORDER BY messages.created_at ASC
    '''

    data_list = []
    accounts = _accounts(context)
    cached = _cached_images(context)
    source_paths = []
    for source_path in store_paths:
        source_file = context.get_relative_path(source_path)
        user = store_user(source_file)
        places = _cache_places(context, source_path)
        entries, account_path = accounts.get(_app_folder(context, source_path), ({}, None))
        owner = str(entries.get(ACCOUNT_KEY + 'USER_ID', ''))
        source_paths.extend(path for path in (source_path, account_path) if path)
        chats = {}
        if does_table_exist_in_db(source_path, 'chats'):
            chats = dict(_optional_records(context, source_path, 'SELECT user_id, name FROM chats'))
        for row in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
            direction = ''
            if owner and row[20] == 0:
                direction = 'Outgoing' if str(row[19]) == owner else 'Incoming'
            data_list.append((_sec_to_utc(row[0]), _sec_to_utc(row[1]), direction, row[3], row[22] or chats.get(row[21]) or row[21],
                              row[9], _picture(row[10], places, cached), row[2], row[4], row[5], row[6], row[7], row[8], row[10], row[11], row[12],
                              row[13], row[14], row[15], row[16], row[17], row[18],
                              f'{user}:{row[21]}', row[21]))

    data_headers = (('Message Time', 'datetime'), ('Message Deletion Time', 'datetime'),
                    'Direction', 'Message Sender', 'Conversation', 'Message', ('Picture', 'media'), 'Group Name', 'Message Sender Type',
                    'Is System Message', 'Message Hidden (as stored)', 'read (as stored)',
                    'Message Deletion Actor (as stored)', 'Picture URL',
                    'Picture URI', 'Picture Width', 'Picture Height', 'Picture Is GIF',
                    'Video URL', 'Message Latitude', 'Message Longitude', 'Location Name',
                    'Conversation Key', 'Conversation ID')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def groupme_account(context):
    data_list = []
    source_paths = []
    for entries, path in _accounts(context).values():
        data_list.append(tuple(entries.get(ACCOUNT_KEY + name, '') for name in
                               ('USER_ID', 'USER_NAME', 'USER_EMAIL', 'PHONE_NUMBER')))
        source_paths.append(path)
    data_headers = ('User ID', 'Name', 'Email', ('Phone Number', 'phonenumber'))
    return data_headers, data_list, '\n'.join(source_paths)


def _recorded_urls(source_path):
    """{URL: [table.column, ...]} for every web address in a groupme.db column named *url."""
    recorded = {}
    tables = get_sqlite_db_records(source_path, "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name")
    for (table,) in tables:
        for info in get_sqlite_db_records(source_path, f'PRAGMA table_info("{table}")'):
            column = info[1]
            if not column.lower().endswith('url'):
                continue
            for (url,) in get_sqlite_db_records(
                    source_path, f'SELECT DISTINCT "{column}" FROM "{table}" WHERE "{column}" LIKE \'http%\''):
                recorded.setdefault(str(url), []).append(f'{table}.{column}')
    return recorded


@artifact_processor
def groupme_cached_images(context):
    named = {}
    source_paths = []
    for source_path in _store_paths(context):
        places = _cache_places(context, source_path)
        try:
            recorded = _recorded_urls(source_path)
        except sqlite3.DatabaseError as ex:
            logfunc(f'GroupMe: {context.get_relative_path(source_path)} not read: {ex}')
            continue
        source_paths.append(source_path)
        for url, columns in recorded.items():
            for rendition in _RENDITIONS:
                for name in _cache_names(url, rendition):
                    for place in places:
                        named.setdefault((place, name), (url, rendition, columns))

    data_list = []
    for (place, name), (user, path) in sorted(_cached_images(context).items()):
        url, rendition, columns = named.get((place, name), ('', '', []))
        modified, no_zone = _file_times(context.get_seeker(), path)
        data_list.append((_utc(modified), no_zone, check_in_media(path, 'GroupMe cached image') or '',
                          ', '.join(columns), url, rendition, name, user))
        source_paths.append(path)

    data_headers = (('File Modified', 'datetime'), 'Modified (no zone, as stored)', ('Image', 'media'),
                    'Recorded In', 'Image URL', 'Rendition', 'File Name', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)
