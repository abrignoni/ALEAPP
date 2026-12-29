__artifacts_v2__ = {
    "instagramDirectMessages": {
        "name": "Instagram - Direct Messages",
        "description": "Direct messages from the messages table of the Instagram (or Threads from Instagram) database "
                       "direct.db, with the direction, the sender's username and the media URL "
                       "for media messages",
        "author": "@AlexisBrignoni, Claude, @G33KF, Codex",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Each messages row holds a JSON copy of the message; the sender, content type "
                 "and media fields are read from it. Message and Item Type are the table's own "
                 "text and message_type columns. Its thread_key and timestamp fields agreed with "
                 "the table's own thread_id and timestamp columns on every row of the tested "
                 "images that held messages. Timestamps are stored as epoch microseconds.\n"
                 "One store can hold the messages of several accounts. Account ID is the row's own "
                 "user_id column, which this artifact takes as the account the row belongs to; no source "
                 "for that reading is cited. On the eight tested images whose stores hold messages and one "
                 "session user_id, the column equalled that user_id on every row, received messages "
                 "included. samsungs20_a13 has three session user_ids and messages under two of them. "
                 "Where the row has no user_id, the session table's user_id is used if it holds only one, "
                 "and otherwise Account ID and Direction are blank. Direction is derived from the JSON "
                 "user_id (the sender) against the Account ID: equal is Outgoing, a different id is "
                 "Incoming, and Direction is blank where either id is missing. "
                 "Sender Username uses the "
                 "participant list in the thread's thread_info JSON first. If the sender has no name there, "
                 "the reader checks the account preferences of the same app and Android profile. It leaves "
                 "the name blank when neither source resolves the id. Conversation Key joins the Android user, App, "
                 "Account ID and Thread ID, so one thread held by two Android users or two accounts stays "
                 "apart. No tested image held such a thread, so this was checked only in the unit test. "
                 "Thread is the display label.\n"
                 "Item Type is reported as stored. Rows typed video_call_event are reported by "
                 "the Instagram - Direct Call Events artifact, not here. Rows typed media "
                 "carried no text on the tested images; their Media URL column holds the first "
                 "image or video candidate URL from the JSON, with the media's stored taken_at "
                 "time and owner where present. The URLs are reported as text and are not "
                 "fetched. No cached copy of any direct-message media was locatable in the "
                 "tested images by media id or URL file name, so no media is rendered; absence "
                 "of a cached copy is a property of these extractions, not proof the media never "
                 "existed on the device.\nOn some tested images this database held no messages; a "
                 "zero-row result is not evidence no messages existed. The direct.db of Threads from Instagram "
                 "(com.instagram.threadsapp) holds the same messages, threads and session tables and is read the same "
                 "way; App names the package each row comes from. On pixel3_a11 and pixel3_a12 the Threads "
                 "store held all the Instagram message IDs and thread IDs. On pixel3_a12 it held ten additional "
                 "message IDs. A message held by both stores is reported once per app.",
        "paths": ('*/com.instagram.android/databases/direct.db*',
                  '*/com.instagram.threadsapp/databases/direct.db*',
                  '*/com.instagram.android/shared_prefs/com.instagram.android_preferences.xml',
                  '*/com.instagram.threadsapp/shared_prefs/com.instagram.threadsapp_preferences.xml'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 40 rows (both apps)",
            "pixel3_a12": "Android 12 | 54 rows (both apps)",
            "samsungs20_a13": "Android 13 | 11 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 2 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "sharon_a14": "Android 14 | 1 row",
            "anne_a15": "Android 15 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 2 rows",
            "hc_pixel8pro_a17": "Android 17 | 2 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Thread",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender Username",
            }
        },
    },
    "instagramDirectCalls": {
        "name": "Instagram - Direct Call Events",
        "description": "Video call events from the messages table of the Instagram (or Threads from Instagram) "
                       "database direct.db, with the stored action, description and joined flag",
        "author": "@AlexisBrignoni, Claude, @G33KF, Codex",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Rows of the messages table whose type is video_call_event. Action, "
                 "Description and Did Join are the stored values of the event JSON; the "
                 "description is the text stored in the event JSON (for example 'You "
                 "started a video "
                 "chat'). Timestamps are epoch microseconds. Account ID and Direction are "
                 "derived as in the Instagram - Direct Messages artifact. An "
                 "event row is not a call log; start and end appear as separate rows where "
                 "the app recorded both. The direct.db of Threads from Instagram (com.instagram.threadsapp) holds the "
                 "same messages, threads and session tables and is read the same way; App names the package each row "
                 "comes from. Sender Username uses the thread participants first, then the account preferences "
                 "of the same app and Android profile.",
        "paths": ('*/com.instagram.android/databases/direct.db*',
                  '*/com.instagram.threadsapp/databases/direct.db*',
                  '*/com.instagram.android/shared_prefs/com.instagram.android_preferences.xml',
                  '*/com.instagram.threadsapp/shared_prefs/com.instagram.threadsapp_preferences.xml'),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 16 rows (both apps)",
            "pixel3_a12": "Android 12 | 12 rows (both apps)",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 4 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "anne_a15": "Android 15 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
        },
    },
    "instagramDirectThreads": {
        "name": "Instagram - Direct Threads",
        "description": "Conversation threads from the threads table of the Instagram (or Threads from "
                       "Instagram) database direct.db, with the participants, the inviter and the last "
                       "activity time",
        "author": "@AlexisBrignoni, Claude, @G33KF, Codex",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Social Media",
        "notes": "One row per threads table entry. Participants and the inviter are read from "
                 "the thread_info JSON as username (full name) pairs. Participants is the stored "
                 "recipients (or users) list, each id once; the inviter appears there only "
                 "where that list holds it, and is also shown in Inviter Username. Last "
                 "Activity Time is "
                 "the table's own column, stored as epoch microseconds. Thread Title is the "
                 "stored title, reported as stored. Account ID is the row's own user_id column, or the "
                 "session table's only user_id where the row has none, as in the Instagram - Direct Messages "
                 "artifact. The direct.db of Threads from Instagram (com.instagram.threadsapp)"
                 " holds the same messages, threads and session tables and is read the same way; App names the package"
                 " each row comes from.",
        "paths": ('*/com.instagram.android/databases/direct.db*',
                  '*/com.instagram.threadsapp/databases/direct.db*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 4 rows (both apps)",
            "pixel3_a12": "Android 12 | 6 rows (both apps)",
            "samsungs20_a13": "Android 13 | 2 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows",
            "sharon_a14": "Android 14 | 1 row",
            "anne_a15": "Android 15 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | 1 row",
        },
    },
    "instagramAccounts": {
        "name": "Instagram - Accounts",
        "description": "Account profiles from the 'current' and 'user_access_map' keys of "
                       "the shared preferences of Instagram and Threads from Instagram, with the source app, "
                       "username, user id and profile fields",
        "author": "@AlexisBrignoni, Claude, @G33KF, Codex",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Parses the account JSON the app keeps in the 'current' and 'user_access_map' "
                 "preference keys; entries from both are reported and the Source Key column "
                 "says which one a row came from, so the same account can appear twice with "
                 "different levels of detail. The user id is the JSON id, instagram_pk or pk "
                 "field, whichever is present. Follower Count, Following Count, Biography and "
                 "External URL are filled only where the entry carries them, which on tested "
                 "images was some user_access_map entries; a blank is absence from the file, not "
                 "a "
                 "zero. Account Type is reported as stored; nothing in the extraction maps "
                 "its values. App names the package containing the preferences file. The same account can appear "
                 "in both apps.",
        "paths": ('*/com.instagram.android/shared_prefs/com.instagram.android_preferences.xml',
                  '*/com.instagram.threadsapp/shared_prefs/com.instagram.threadsapp_preferences.xml'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 2 rows",
            "pixel3_a11": "Android 11 | 4 rows (both apps)",
            "pixel3_a12": "Android 12 | 4 rows (both apps)",
            "samsungs20_a13": "Android 13 | 4 rows",
            "sharon_a13": "Android 13 | 2 rows",
            "pixel7a_a14": "Android 14 | 2 rows",
            "samsunga53_a14": "Android 14 | 2 rows",
            "sharon_a14": "Android 14 | 2 rows",
            "anne_a15": "Android 15 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 2 rows",
            "hc_pixel8pro_a16": "Android 16 | 2 rows",
            "hc_pixel8pro_a17": "Android 17 | 2 rows",
        },
    },
    "instagramContacts": {
        "name": "Instagram - Contacts",
        "description": "Contacts from the contacts table of the Instagram database "
                       "ig_msys_database, with names, Instagram IDs, usernames, phone numbers, email "
                       "addresses and block state as stored",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Social Media",
        "notes": "The per-account ig_msys_database_<number> is plain SQLite in the tested "
                 "images and its contacts table carries named columns, which are reported "
                 "under their own names. Secondary Name is secondary_name. The app's meaning for it is "
                 "not sourced. It was set on 63 of the 64 rows of the tested images, where the username column was "
                 "empty on every row. For the 7 contacts whose Instagram ID also appears as a thread "
                 "participant in a direct.db of the tested images, it equalled that participant's username. "
                 "Instagram ID and Follow Status are ig_id and ig_follow_status of the ig_contact_info row "
                 "with the same contact id. Contact ID is a different number, and Instagram ID is the one "
                 "to compare with Sender ID in Instagram - Direct Messages. The integer columns "
                 "ig_follow_status, contact_type and "
                 "blocked_by_viewer_status are reported as stored; their meaning is not "
                 "established. Blocked Since converts "
                 "blocked_since_timestamp_ms where present. In one tested image five "
                 "contacts were present only in the write-ahead log, so the database must "
                 "be read with its -wal file beside it.\n"
                 "A contact row is an entry in the app's local contact store. Its presence "
                 "does not establish that the account holder communicated with, followed or "
                 "knew the listed account.",
        "paths": ('*/com.instagram.android/databases/ig_msys_database_*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows",
            "sharon_a14": "Android 14 | 4 rows",
            "anne_a15": "Android 15 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 58 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
        },
    },
    "instagramTimeInApp": {
        "name": "Instagram - Time In App",
        "description": "Rows from the intervals table of the Instagram database "
                       "time_in_app_<user id>.db, with the start and end times and the stored "
                       "event codes",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Social Media",
        "notes": "One row per intervals table entry. start_walltime and end_walltime are "
                 "stored as epoch seconds. The start_event and end_event integers are "
                 "reported as stored; their meaning is not established. The user id in "
                 "the User ID column is taken from the database file name. What an interval "
                 "measures is taken from the database and table names and is not sourced. An extraction "
                 "can hold one store under several storage paths. Copies that differ are each read, and a "
                 "row they share is reported once: on pixel3_a12 one copy held one interval the other "
                 "did not. This "
                 "artifact does not "
                 "interpret what activity occurred within it.",
        "paths": ('*/com.instagram.android/databases/time_in_app_*.db*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 40 rows",
            "pixel3_a11": "Android 11 | 211 rows",
            "pixel3_a12": "Android 12 | 453 rows",
            "samsungs20_a13": "Android 13 | 38 rows",
            "sharon_a13": "Android 13 | 104 rows",
            "pixel7a_a14": "Android 14 | 25 rows",
            "samsunga53_a14": "Android 14 | 55 rows",
            "sharon_a14": "Android 14 | 92 rows",
            "anne_a15": "Android 15 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 70 rows",
            "hc_pixel8pro_a16": "Android 16 | 113 rows",
            "hc_pixel8pro_a17": "Android 17 | 142 rows",
        },
    },
}

import datetime
import json
import os
import re
import sqlite3
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, is_sqlite_sidecar
from scripts.artifacts.storagePathViews import store_user, canonical_path, unique_files, union_view_rows

_EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)


def _epoch_to_utc(value, unit_divisor):
    try:
        number = int(value)
    except (TypeError, ValueError):
        return ''
    if number == 0:
        return ''
    try:
        return _EPOCH + datetime.timedelta(seconds=number / unit_divisor)
    except OverflowError:
        return ''


def _us_to_utc(value):
    return _epoch_to_utc(value, 1_000_000)


def _ms_to_utc(value):
    return _epoch_to_utc(value, 1_000)


def _s_to_utc(value):
    return _epoch_to_utc(value, 1)


def _rows(source_path, sql, params=()):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        return []
    try:
        return db.execute(sql, params).fetchall()
    except sqlite3.Error as ex:
        logfunc(f'Instagram: query failed on {source_path}: {ex}')
        return []
    finally:
        db.close()


def _loads(raw):
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
    except (ValueError, TypeError):
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _files_ending(context, *suffixes):
    return [f for f in unique_files(context)
            if f.replace('\\', '/').endswith(suffixes)]


def _direct_dbs(context):
    return _files_ending(context, '/direct.db')


_DIRECT_APPS = ('com.instagram.android', 'com.instagram.threadsapp')


def _container(context, path):
    """Match the database and preferences across aliases of the same app directory."""
    relative = context.get_relative_path(path).replace('\\', '/')
    return canonical_path(relative)[0].rsplit('/', 2)[0]


def _app(context, source_path):
    """The package directly above databases or shared_prefs."""
    package = _container(context, source_path).rsplit('/', 1)[-1]
    return package if package in _DIRECT_APPS else ''


def _preferences(context):
    endings = tuple(f'/{app}/shared_prefs/{app}_preferences.xml' for app in _DIRECT_APPS)
    return _files_ending(context, *endings)


def _account_entries(file_found):
    '''(source key, account dict) pairs from the app preferences.'''
    try:
        root = ET.parse(file_found).getroot()
    except (ET.ParseError, OSError, LookupError, ValueError) as ex:
        logfunc(f'Instagram: could not read preferences XML {file_found}: {type(ex).__name__}')
        return []
    entries = []
    for item in root:
        key = item.attrib.get('name')
        if key not in ('current', 'user_access_map'):
            continue
        try:
            parsed = json.loads(item.text or '')
        except (ValueError, TypeError):
            continue
        if isinstance(parsed, dict):
            entries.append((key, parsed))
        elif isinstance(parsed, list):
            for element in parsed:
                if isinstance(element, dict):
                    entries.append((key, element.get('user_info', element)))
    return [(key, user) for key, user in entries if isinstance(user, dict)]


def _account_username_map(context):
    """Index account names by app container and user id, with their source file."""
    usernames = {}
    for path in _preferences(context):
        container = _container(context, path)
        for _key, user in _account_entries(path):
            user_id = str(user.get('id') or user.get('instagram_pk') or user.get('pk') or '')
            if user_id and user.get('username'):
                usernames.setdefault((container, user_id), (user['username'], path))
    return usernames


def _sender_name(members, accounts, container, sender_id, sources):
    name = members.get(sender_id)
    if name:
        return name
    name, path = accounts.get((container, sender_id), ('', ''))
    if path and path not in sources:
        sources.append(path)
    return name


def _session_user_id(source_path):
    '''The one user_id the session table holds, or blank when it holds none or
    more than one distinct value, so that no row is picked by return order.'''
    rows = _rows(source_path,
                 'SELECT DISTINCT user_id FROM session WHERE user_id IS NOT NULL')
    return str(rows[0][0]) if len(rows) == 1 else ''


def _account_column(source_path, table):
    '''user_id where the table has it, else NULL. It names the account a row belongs to.'''
    columns = {row[1] for row in _rows(source_path, f'PRAGMA table_info("{table}")')}
    return 'user_id' if 'user_id' in columns else 'NULL'


def _participants(info):
    '''The participant dicts of a thread_info JSON, inviter included. The list key
    is recipients in the tested generations; users is accepted as well.'''
    participants = []
    for key in ('recipients', 'users'):
        value = info.get(key)
        if isinstance(value, list):
            participants.extend(value)
    inviter = info.get('inviter')
    if isinstance(inviter, dict):
        participants.append(inviter)
    return [user for user in participants if isinstance(user, dict)]


def _participant_id(user):
    return str(user.get('pk') or user.get('pk_id') or user.get('id') or '')


def _thread_maps(source_path):
    '''Per (account, thread_id): a display title, and user_id -> username from thread_info.
    One store can hold the threads of several accounts.'''
    titles = {}
    users = {}
    account = _account_column(source_path, 'threads')
    session_id = _session_user_id(source_path)
    for account_id, thread_id, info_raw in _rows(
            source_path, f'SELECT {account}, thread_id, thread_info FROM threads'):
        info = _loads(info_raw)
        members = {}
        names = []
        for user in _participants(info):
            pk = _participant_id(user)
            username = user.get('username') or ''
            if pk and pk not in members:
                members[pk] = username
                if username:
                    names.append(username)
        title = info.get('thread_title') or ', '.join(sorted(set(names)))
        key = (str(account_id or session_id), str(thread_id))
        titles[key] = title
        users[key] = members
    return titles, users


def _media_fields(message):
    '''(media url, taken_at datetime, owner username) for a media message.'''
    media = message.get('media')
    if not isinstance(media, dict):
        return '', '', ''
    url = ''
    for key in ('image_versions2', 'video_versions'):
        value = media.get(key)
        candidates = value.get('candidates') if isinstance(value, dict) else value
        if isinstance(candidates, list) and candidates:
            first = candidates[0]
            if isinstance(first, dict) and first.get('url'):
                url = first['url']
                break
    owner = media.get('user')
    owner_name = owner.get('username', '') if isinstance(owner, dict) else ''
    return url, _s_to_utc(media.get('taken_at')), owner_name


@artifact_processor
def instagramDirectMessages(context):
    data_list = []
    sources = []

    account_usernames = _account_username_map(context)
    for source_path in _direct_dbs(context):
        app = _app(context, source_path)
        user = store_user(context.get_relative_path(source_path))
        container = _container(context, source_path)
        session_id = _session_user_id(source_path)
        titles, users = _thread_maps(source_path)
        account = _account_column(source_path, 'messages')
        rows = _rows(source_path, f'''
            SELECT {account}, timestamp, thread_id, message_type, text, message
            FROM messages WHERE message_type != 'video_call_event'
            ORDER BY timestamp
        ''')
        if rows:
            sources.append(source_path)
        for account_id, timestamp, thread_id, message_type, text, message_raw in rows:
            message = _loads(message_raw)
            own_id = str(account_id or session_id)
            sender_id = str(message.get('user_id') or '')
            direction = ''
            if own_id and sender_id:
                direction = 'Outgoing' if sender_id == own_id else 'Incoming'
            thread_id = str(thread_id)
            thread_key = (own_id, thread_id)
            media_url, media_taken_at, media_owner = _media_fields(message)
            data_list.append((
                _us_to_utc(timestamp),
                media_taken_at,
                direction,
                _sender_name(users.get(thread_key, {}), account_usernames, container, sender_id, sources),
                titles.get(thread_key, ''),
                text or '',
                app,
                own_id,
                message_type,
                message.get('content_type', ''),
                media_url,
                media_owner,
                sender_id,
                thread_id,
                str(message.get('item_id') or ''),
                f'{user}:{app}/{own_id}/{thread_id}',
            ))

    data_headers = (
        ('Timestamp', 'datetime'),
        ('Media Taken At', 'datetime'),
        'Direction',
        'Sender Username',
        'Thread',
        'Message',
        'App',
        'Account ID',
        'Item Type (as stored)',
        'Content Type (as stored)',
        'Media URL',
        'Media Owner Username',
        'Sender ID',
        'Thread ID',
        'Item ID',
        'Conversation Key',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def instagramDirectCalls(context):
    data_list = []
    sources = []

    account_usernames = _account_username_map(context)
    for source_path in _direct_dbs(context):
        app = _app(context, source_path)
        container = _container(context, source_path)
        session_id = _session_user_id(source_path)
        titles, users = _thread_maps(source_path)
        account = _account_column(source_path, 'messages')
        rows = _rows(source_path, f'''
            SELECT {account}, timestamp, thread_id, message
            FROM messages WHERE message_type = 'video_call_event'
            ORDER BY timestamp
        ''')
        if rows:
            sources.append(source_path)
        for account_id, timestamp, thread_id, message_raw in rows:
            message = _loads(message_raw)
            own_id = str(account_id or session_id)
            event = message.get('video_call_event')
            event = event if isinstance(event, dict) else {}
            sender_id = str(message.get('user_id') or '')
            direction = ''
            if own_id and sender_id:
                direction = 'Outgoing' if sender_id == own_id else 'Incoming'
            thread_id = str(thread_id)
            thread_key = (own_id, thread_id)
            data_list.append((
                _us_to_utc(timestamp),
                app,
                own_id,
                direction,
                titles.get(thread_key, ''),
                _sender_name(users.get(thread_key, {}), account_usernames, container, sender_id, sources),
                event.get('action', ''),
                event.get('description', ''),
                event.get('did_join', ''),
                event.get('vc_id', ''),
                sender_id,
                thread_id,
            ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'App',
        'Account ID',
        'Direction',
        'Thread',
        'Sender Username',
        'Action (as stored)',
        'Description (as stored)',
        'Did Join (as stored)',
        'Call ID',
        'Sender ID',
        'Thread ID',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def instagramDirectThreads(context):
    data_list = []
    sources = []

    for source_path in _direct_dbs(context):
        app = _app(context, source_path)
        account = _account_column(source_path, 'threads')
        session_id = _session_user_id(source_path)
        rows = _rows(source_path, f'''
            SELECT {account}, last_activity_time, thread_id, thread_info FROM threads
            ORDER BY last_activity_time
        ''')
        if rows:
            sources.append(source_path)
        for account_id, last_activity, thread_id, info_raw in rows:
            info = _loads(info_raw)
            participants = []
            inviter = info.get('inviter')
            inviter = inviter if isinstance(inviter, dict) else {}
            seen = set()
            stored = []
            for key in ('recipients', 'users'):
                value = info.get(key)
                if isinstance(value, list):
                    stored.extend(user for user in value if isinstance(user, dict))
            for user in stored:
                pk = _participant_id(user)
                if pk and pk in seen:
                    continue
                seen.add(pk)
                username = user.get('username', '')
                full_name = user.get('full_name', '')
                participants.append(f'{username} ({full_name})' if full_name
                                    else username)
            data_list.append((
                _us_to_utc(last_activity),
                app,
                str(account_id or session_id),
                info.get('thread_title', ''),
                '; '.join(participants),
                inviter.get('username', ''),
                str(thread_id),
                str(info.get('thread_v2_id') or ''),
            ))

    data_headers = (
        ('Last Activity Time', 'datetime'),
        'App',
        'Account ID',
        'Thread Title',
        'Participants',
        'Inviter Username',
        'Thread ID',
        'Thread V2 ID',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def instagramAccounts(context):
    data_list = []
    sources = []

    for file_found in _preferences(context):
        app = _app(context, file_found)
        entries = _account_entries(file_found)
        if entries:
            sources.append(file_found)
        for key, user in entries:
            data_list.append((
                app,
                user.get('username', ''),
                user.get('full_name', ''),
                str(user.get('id') or user.get('instagram_pk') or user.get('pk') or ''),
                str(user.get('account_type', '')),
                user.get('is_business', ''),
                user.get('is_verified', ''),
                user.get('follower_count', ''),
                user.get('following_count', ''),
                user.get('biography', ''),
                user.get('external_url', ''),
                user.get('profile_pic_url', ''),
                key,
            ))

    data_headers = (
        'App',
        'Username',
        'Full Name',
        'User ID',
        'Account Type (as stored)',
        'Is Business (as stored)',
        'Is Verified (as stored)',
        'Follower Count',
        'Following Count',
        'Biography',
        'External URL',
        'Profile Pic URL',
        'Source Key',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def instagramContacts(context):
    data_list = []
    sources = []

    for source_path in unique_files(context):
        if is_sqlite_sidecar(source_path):
            continue
        rows = _rows(source_path, '''
            SELECT id, name, first_name, last_name, username, phone_number,
                   email_address, is_messenger_user, contact_type,
                   blocked_by_viewer_status, blocked_since_timestamp_ms,
                   work_company_name, work_job_title, profile_picture_url
            FROM contacts ORDER BY name
        ''')
        # Read on their own, so a store without these columns still gives its contacts.
        second_names, instagram = {}, {}
        if rows:
            sources.append(source_path)
            second_names = dict(_rows(source_path, 'SELECT id, secondary_name FROM contacts'))
            instagram = {contact_id: (ig_id, follow) for contact_id, ig_id, follow in _rows(
                source_path, 'SELECT contact_id, ig_id, ig_follow_status FROM ig_contact_info')}
        for (contact_id, name, first_name, last_name, username, phone, email,
             is_messenger_user, contact_type, blocked_status, blocked_since,
             company, job_title, picture_url) in rows:
            ig_id, follow_status = instagram.get(contact_id, ('', ''))
            data_list.append((
                _ms_to_utc(blocked_since),
                name or '',
                second_names.get(contact_id) or '',
                username or '',
                str(ig_id or ''),
                follow_status,
                str(contact_id),
                first_name or '',
                last_name or '',
                phone or '',
                email or '',
                is_messenger_user,
                contact_type,
                blocked_status,
                company or '',
                job_title or '',
                picture_url or '',
            ))

    data_headers = (
        ('Blocked Since', 'datetime'),
        'Name',
        'Secondary Name (as stored)',
        'Username',
        'Instagram ID',
        'Follow Status (as stored)',
        'Contact ID',
        'First Name',
        'Last Name',
        'Phone Number',
        'Email Address',
        'Is Messenger User (as stored)',
        'Contact Type (as stored)',
        'Blocked By Viewer Status (as stored)',
        'Work Company Name',
        'Work Job Title',
        'Profile Picture URL',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def instagramTimeInApp(context):
    file_rows = {}
    sources = []

    # A second copy of a store that holds other intervals is read too; shared rows are reported once.
    for source_path in unique_files(context, keep_differing_views=True):
        base = os.path.basename(source_path)
        match = re.fullmatch(r'time_in_app_(\d+)\.db', base)
        if not match:
            continue
        user_id = match.group(1)
        rows = _rows(source_path, '''
            SELECT start_walltime, end_walltime, start_event, end_event, seq_num
            FROM intervals ORDER BY start_walltime, intervals.rowid
        ''')
        if rows:
            sources.append(source_path)
        file_rows[source_path] = [
            (_s_to_utc(start_walltime), _s_to_utc(end_walltime), start_event, end_event, user_id, seq_num)
            for start_walltime, end_walltime, start_event, end_event, seq_num in rows]

    data_headers = (
        ('Start Time', 'datetime'),
        ('End Time', 'datetime'),
        'Start Event (as stored)',
        'End Event (as stored)',
        'User ID',
        'Sequence Number',
    )
    return data_headers, union_view_rows(context, file_rows.items()), '\n'.join(sources)
