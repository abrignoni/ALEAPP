__artifacts_v2__ = {
    "get_tikTok": {
        "name": "TikTok - Messages",
        "description": "Parses TikTok direct messages (timestamp, user, nickname, message, "
                       "links, read state and conversation) from the TikTok IM databases, "
                       "covering each <uid>_im.db file found.",
        "author": "@abrignoni; @AlexisBrignoni, Codex",
        "creation_date": "2021-03-02",
        "last_update_date": "2026-10-06",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Every database named <uid>_im.db is parsed, including those named "
                 "biz_2_<uid>_im.db. The Account ID column carries the uid from the file "
                 "name, and messages whose sender equals it are marked Outgoing. On the "
                 "tested images every database holding messages was named for a uid listed "
                 "in logged_in_uid_list in aweme_user.xml. Two tested images also held "
                 "another <uid>_im.db and a biz_2_<uid>_im.db, both without messages, named "
                 "for a uid that logged_in_uid_list does not contain.\n"
                 "Every msg row is reported when the msg table has every column this "
                 "artifact selects, which held on every tested image. The Message, "
                 "Link GIF Name and Link GIF URL columns are filled only when the row's "
                 "content field holds JSON; rows whose content is not JSON report the SQL "
                 "columns alone, with Message Type and Deleted as stored since no source "
                 "for those integers was verified. read_status (as stored) carries the selected "
                 "database value without a read or unread interpretation; its meaning has not "
                 "been established. No derived Local Info label is reported.\n"
                 "Sender names are resolved against SIMPLE_USER in db_im_xx and "
                 "IM_USER_BASE_INFO in the db_im_contact databases, where present. A sender "
                 "in neither store shows a bare UID.\n"
                 "Path patterns are anchored to the TikTok package names, "
                 "com.zhiliaoapp.musically and com.ss.android.ugc.trill; only the former "
                 "appears in the registered corpora. Another app can keep IM databases "
                 "whose names match the same file patterns (observed with Lemon8, "
                 "com.bd.nproject, on one tested image); the package anchor keeps those "
                 "files out of this artifact.",
        "paths": ('*/com.zhiliaoapp.musically/*_im.db*',
                  '*/com.zhiliaoapp.musically/*db_im_xx*',
                  '*/com.zhiliaoapp.musically/*db_im_contact*',
                  '*/com.ss.android.ugc.trill/*_im.db*',
                  '*/com.ss.android.ugc.trill/*db_im_xx*',
                  '*/com.ss.android.ugc.trill/*db_im_contact*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.zhiliaoapp.musically vc 2024108030 | 31 rows",
            "kevin_pocox7_a15": "Android 15 | com.zhiliaoapp.musically vc 2024109030 | 88 rows",
            "russell_a14": "Android 14 | 20 rows",
            "pixel3_a11": "Android 11 | 14 rows",
            "pixel3_a12": "Android 12 | 12 rows",
            "pixel7a_a14": "Android 14 | com.zhiliaoapp.musically vc 2023507030 | 11 rows",
            "sharon_a14": "Android 14 | com.zhiliaoapp.musically vc 2023600040 | 6 rows",
            "samsungs20_a13": "Android 13 | com.zhiliaoapp.musically vc 2024301040 | 4 rows",
            "russell_pixel6a_a13": "Android 13 | com.zhiliaoapp.musically vc 2023000030 | 0 rows",
            "userb2_a13": "Android 13 | com.zhiliaoapp.musically vc 2023705030 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "galaxys10_a10": "Android 10 | com.zhiliaoapp.musically vc 2021809050 | 0 rows",
            "samsunga53_a14": "Android 14 | com.zhiliaoapp.musically present without IM "
                              "databases; a Lemon8 (com.bd.nproject) _im.db is outside "
                              "the anchored paths | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation ID",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Nickname"
            }
        },
    },
    "get_tikTok_contacts": {
        "name": "TikTok - Contacts",
        "description": "Parses TikTok contacts (UID, nickname, unique ID, avatar and follow "
                       "status) from the TikTok IM databases.",
        "author": "@abrignoni",
        "creation_date": "2021-03-02",
        "last_update_date": "2026-09-12",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Contacts come from IM_USER_BASE_INFO in the db_im_contact databases and "
                 "from SIMPLE_USER in db_im_xx. A UID present in more than one store is "
                 "reported once, from the first store that returns it, with "
                 "IM_USER_BASE_INFO preferred since it also records an update timestamp. "
                 "Update Time, Blocked and Deleted are only available from "
                 "IM_USER_BASE_INFO; Blocked and Deleted are reported as stored since no "
                 "source for those integers was verified. IM_USER_BASE_INFO rows are "
                 "reported only when that table has every column this artifact selects; "
                 "on three tested images it lacked a DELETED column, so none of its rows "
                 "were reported and the rows shown came from SIMPLE_USER alone.\n"
                 "Path patterns are anchored to the TikTok package names, "
                 "com.zhiliaoapp.musically and com.ss.android.ugc.trill; only the former "
                 "appears in the registered corpora, and files under any other package "
                 "name are not read.",
        "paths": ('*/com.zhiliaoapp.musically/*db_im_xx*',
                  '*/com.zhiliaoapp.musically/*db_im_contact*',
                  '*/com.ss.android.ugc.trill/*db_im_xx*',
                  '*/com.ss.android.ugc.trill/*db_im_contact*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.zhiliaoapp.musically vc 2024109030 | 188 rows",
            "anne_a15": "Android 15 | com.zhiliaoapp.musically vc 2024108030 | 48 rows",
            "russell_a14": "Android 14 | 13 rows",
            "sharon_a14": "Android 14 | com.zhiliaoapp.musically vc 2023600040 | 8 rows",
            "sharon_a13": "Android 13 | 5 rows",
            "russell_pixel6a_a13": "Android 13 | com.zhiliaoapp.musically vc 2023000030 | 5 rows",
            "samsungs20_a13": "Android 13 | com.zhiliaoapp.musically vc 2024301040 | 4 rows",
            "pixel3_a12": "Android 12 | 4 rows",
            "pixel3_a11": "Android 11 | 4 rows",
            "userb2_a13": "Android 13 | com.zhiliaoapp.musically vc 2023705030 | 2 rows",
            "pixel7a_a14": "Android 14 | com.zhiliaoapp.musically vc 2023507030 | 2 rows",
            "galaxys10_a10": "Android 10 | com.zhiliaoapp.musically vc 2021809050 | 1 row",
            "samsunga53_a14": "Android 14 | com.zhiliaoapp.musically present without IM "
                              "contact stores | 0 rows",
        },
    },
    "get_tikTok_app_open": {
        "name": "TikTok - App Open Records",
        "description": "Rows from the app_open table in TIKTOK.db, one timestamp per row, "
                       "reported as stored.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-08-16",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Hu and Karabiyik describe TIKTOK.db as keeping track of the timestamps "
                 "for each instance the app is opened. On the tested image every open_time "
                 "value fell exactly on a local midnight; the value is reported as stored and "
                 "its granularity is not established. "
                 "Reference: Xiao Hu and Umit Karabiyik, 'Shopping while Watching: An "
                 "Updated Forensic Analysis of TikTok on Android and iOS', ISNCC 2024, "
                 "https://doi.org/10.1109/ISNCC62547.2024.10759027",
        "paths": ('*/com.zhiliaoapp.musically/databases/TIKTOK.db*',),
        "output_types": "standard",
        "artifact_icon": "calendar",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.zhiliaoapp.musically vc 2024109030 | 145 rows",
            "russell_a14": "Android 14 | 68 rows",
            "russell_pixel6a_a13": "Android 13 | com.zhiliaoapp.musically vc 2023000030 | 24 rows",
            "anne_a15": "Android 15 | com.zhiliaoapp.musically vc 2024108030 | 14 rows",
            "sharon_a14": "Android 14 | com.zhiliaoapp.musically vc 2023600040 | 5 rows",
            "pixel7a_a14": "Android 14 | com.zhiliaoapp.musically vc 2023507030 | 4 rows",
            "samsungs20_a13": "Android 13 | com.zhiliaoapp.musically vc 2024301040 | 3 rows",
            "galaxys10_a10": "Android 10 | com.zhiliaoapp.musically vc 2021809050 | 3 rows",
            "pixel3_a12": "Android 12 | 3 rows",
            "pixel3_a11": "Android 11 | 2 rows",
            "sharon_a13": "Android 13 | 2 rows",
            "userb2_a13": "Android 13 | com.zhiliaoapp.musically vc 2023705030 | 1 row",
        },
    },
    "get_tikTok_downloads": {
        "name": "TikTok - Downloads",
        "description": "Rows from the downloader table in downloader.db: URL, save path, "
                       "name, sizes, status and timestamps as stored.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-08-16",
        "requirements": "none",
        "category": "Social Media",
        "notes": "On the tested image the rows were the app's own resource downloads "
                 "(models, assets, images), not user-saved videos; what a given row "
                 "represents is read from its URL and save path, not asserted here. "
                 "Status and the md5 column are reported as stored. Older builds lack the "
                 "download timestamp columns (observed on an Android 11 era image); absent "
                 "columns report as blank rather than dropping the rows. "
                 "Reference: Xiao Hu and Umit Karabiyik, 'Shopping while Watching: An "
                 "Updated Forensic Analysis of TikTok on Android and iOS', ISNCC 2024, "
                 "https://doi.org/10.1109/ISNCC62547.2024.10759027",
        "paths": ('*/com.zhiliaoapp.musically/databases/downloader.db*',),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.zhiliaoapp.musically vc 2024109030 | 518 rows",
            "russell_a14": "Android 14 | 411 rows",
            "anne_a15": "Android 15 | com.zhiliaoapp.musically vc 2024108030 | 187 rows",
            "pixel7a_a14": "Android 14 | com.zhiliaoapp.musically vc 2023507030 | 102 rows",
            "sharon_a14": "Android 14 | com.zhiliaoapp.musically vc 2023600040 | 94 rows",
            "russell_pixel6a_a13": "Android 13 | com.zhiliaoapp.musically vc 2023000030 | 78 rows",
            "userb2_a13": "Android 13 | com.zhiliaoapp.musically vc 2023705030 | 77 rows",
            "samsungs20_a13": "Android 13 | com.zhiliaoapp.musically vc 2024301040 | 75 rows",
            "sharon_a13": "Android 13 | 60 rows",
            "pixel3_a12": "Android 12 | 49 rows",
            "pixel3_a11": "Android 11 | 48 rows (schema lacks the timestamp columns)",
            "samsunga53_a14": "Android 14 | com.zhiliaoapp.musically | 12 rows",
            "galaxys10_a10": "Android 10 | com.zhiliaoapp.musically vc 2021809050 | 5 rows",
        },
    },
    "get_tikTok_app_log_events": {
        "name": "TikTok - App Log Events",
        "description": "Rows from the event and session tables in ss_app_log.db: event "
                       "tag, JSON payload, session and user ids with millisecond "
                       "timestamps, reported as stored.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-11-26",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Event rows carry the app's own tag strings and an ext_json payload "
                 "reported as stored; what an individual event means is not established "
                 "here. Session rows carry the session table's value column (shown as Session "
                 "UUID), and the app version and duration as stored in Session Info; the unit of "
                 "duration is not established. Session ID is the event table's session_id on event "
                 "rows and the session table's _id on session rows; whether they match is not "
                 "established. The user_id column is reported as stored; this artifact does not "
                 "join it to an account. "
                 "Reference: Xiao Hu and Umit Karabiyik, 'Shopping while Watching: An "
                 "Updated Forensic Analysis of TikTok on Android and iOS', ISNCC 2024, "
                 "https://doi.org/10.1109/ISNCC62547.2024.10759027 "
                 "When the extraction holds this database under more than one storage path (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is reported once, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. The Source column of a shared row names the first copy read. This added 4 rows on pixel3_a11 (24 to 28) and 4 on pixel3_a12 (2 to 6, three copies).",
        "paths": ('*/com.zhiliaoapp.musically/databases/ss_app_log.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "sharon_a14": "Android 14 | com.zhiliaoapp.musically vc 2023600040 | 107 rows",
            "pixel3_a11": "Android 11 | 28 rows",
            "russell_a14": "Android 14 | 15 rows",
            "sharon_a13": "Android 13 | 7 rows",
            "pixel7a_a14": "Android 14 | com.zhiliaoapp.musically vc 2023507030 | 6 rows",
            "pixel3_a12": "Android 12 | 6 rows",
            "anne_a15": "Android 15 | com.zhiliaoapp.musically vc 2024108030 | 2 rows",
            "galaxys10_a10": "Android 10 | com.zhiliaoapp.musically vc 2021809050 | 2 rows",
            "russell_pixel6a_a13": "Android 13 | com.zhiliaoapp.musically vc 2023000030 | 2 rows",
            "kevin_pocox7_a15": "Android 15 | com.zhiliaoapp.musically vc 2024109030 | 1 row",
            "userb2_a13": "Android 13 | com.zhiliaoapp.musically vc 2023705030 | 1 row",
            "samsungs20_a13": "Android 13 | com.zhiliaoapp.musically vc 2024301040 | 0 rows",
        },
    },
    "get_tikTok_account": {
        "name": "TikTok - Account",
        "description": "Account values from the aweme_user.xml preference file, reported "
                       "as stored under the app's own key names.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-08-16",
        "requirements": "none",
        "category": "Social Media",
        "notes": "aweme_user.xml keeps one entry per key; several entries hold JSON "
                 "documents whose names carry the account uid as a prefix "
                 "(<uid>_account_user_info, <uid>_aweme_user_info, "
                 "<uid>_significant_user_info) alongside user_info_raw. String, number "
                 "and boolean fields of those documents are reported one per row, empty "
                 "values skipped; nested objects are not descended. Where a document holds a data "
                 "object, the fields of that object are reported and the document's other "
                 "top-level fields are not. Plain entries (current_foreground_uid, "
                 "logged_in_uid_list, mandatory_2sv) are reported as rows too. On the "
                 "tested image the documents carried the account uid, sec_uid, name, "
                 "avatar URLs, country code and registration values.",
        "paths": ('*/com.zhiliaoapp.musically/shared_prefs/aweme_user.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "samsungs20_a13": "Android 13 | com.zhiliaoapp.musically vc 2024301040 | 225 rows",
            "kevin_pocox7_a15": "Android 15 | com.zhiliaoapp.musically vc 2024109030 | 224 rows",
            "anne_a15": "Android 15 | com.zhiliaoapp.musically vc 2024108030 | 223 rows",
            "userb2_a13": "Android 13 | com.zhiliaoapp.musically vc 2023705030 | 214 rows",
            "pixel7a_a14": "Android 14 | com.zhiliaoapp.musically vc 2023507030 | 209 rows",
            "sharon_a14": "Android 14 | com.zhiliaoapp.musically vc 2023600040 | 209 rows",
            "russell_a14": "Android 14 | 208 rows",
            "sharon_a13": "Android 13 | 195 rows",
            "russell_pixel6a_a13": "Android 13 | com.zhiliaoapp.musically vc 2023000030 | 191 rows",
            "pixel3_a12": "Android 12 | 167 rows",
            "galaxys10_a10": "Android 10 | com.zhiliaoapp.musically vc 2021809050 | 157 rows",
            "pixel3_a11": "Android 11 | 148 rows",
        },
    }
}

import datetime
import json
import os
import re
import sqlite3
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, is_sqlite_sidecar
from scripts.artifacts.storagePathViews import union_view_rows, unique_files

_ACCOUNT_DB_RE = re.compile(r'(\d+)_im\.db$')


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _rows(source_path, sql):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        return []
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except sqlite3.Error:
        rows = []
    db.close()
    return rows


def _files_ending(context, suffix, keep_differing_views=False):
    '''The context's files ending in suffix, one copy per duplicate storage view.

    With keep_differing_views, a copy under another spelling that reads differently is
    kept too (see storagePathViews.unique_files).
    '''
    return unique_files(context, [f for f in context.get_files_found()
                                  if str(f).endswith(suffix)], keep_differing_views)


def _account_dbs(context):
    '''Every per-account <uid>_im.db, as [(account uid, path)].'''
    account_dbs = []
    for file_found in _files_ending(context, '_im.db'):
        match = _ACCOUNT_DB_RE.search(os.path.basename(file_found))
        if match:
            account_dbs.append((match.group(1), file_found))
    return sorted(account_dbs, key=lambda item: item[1])


def _contact_sources(context):
    '''Contact stores as [(table, path)], IM_USER_BASE_INFO stores first.'''
    contact_dbs = []
    simple_dbs = []
    for file_found in unique_files(context):
        name = os.path.basename(file_found)
        if name == 'db_im_xx':
            simple_dbs.append(('SIMPLE_USER', file_found))
        elif name == 'db_im_contact' or (name.startswith('db_im_contact-')
                                         and not is_sqlite_sidecar(name)):
            contact_dbs.append(('IM_USER_BASE_INFO', file_found))
    return sorted(contact_dbs, key=lambda item: item[1]) + sorted(
        simple_dbs, key=lambda item: item[1])


def _json_field(content, *path):
    try:
        node = json.loads(content)
    except (ValueError, TypeError):
        return None
    for key in path:
        if isinstance(key, int):
            node = node[key] if isinstance(node, list) and len(node) > key else None
        else:
            node = node.get(key) if isinstance(node, dict) else None
    return node if isinstance(node, (str, int, float)) else None


def _name_map(context):
    '''UID to (unique id, nickname), and the contact stores read to build it.'''
    names = {}
    stores = []
    for table, path in _contact_sources(context):
        stores.append(path)
        for uid, unique_id, nickname in _rows(
                path, f'SELECT UID, UNIQUE_ID, NICK_NAME FROM {table}'):
            if uid is not None and uid not in names:
                names[uid] = (unique_id or '', nickname or '')
    return names, stores


@artifact_processor
def get_tikTok(context):
    data_list = []
    source_paths = []
    names, name_stores = _name_map(context)

    for account_uid, maindb in _account_dbs(context):
        source_paths.append(maindb)
        source_file = context.get_relative_path(maindb)
        for (created, sender, content, message_type, deleted, read_status,
             conversation_id) in _rows(maindb, '''
                SELECT created_time, sender, content, type, deleted, read_status,
                       conversation_id
                FROM msg ORDER BY created_time'''):
            unique_id, nickname = names.get(sender, ('', ''))
            if sender is not None and account_uid:
                direction = 'Outgoing' if str(sender) == account_uid else 'Incoming'
            else:
                direction = ''
            data_list.append((
                _ms_to_utc(created),
                direction,
                nickname,
                _json_field(content, 'text'),
                sender,
                unique_id,
                _json_field(content, 'display_name'),
                _json_field(content, 'url', 'url_list', 0),
                message_type,
                deleted,
                read_status,
                conversation_id,
                account_uid,
                source_file,
            ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'Direction',
        'Nickname',
        'Message',
        'UID',
        'Unique ID',
        'Link GIF Name',
        'Link GIF URL',
        'Message Type (as stored)',
        'Deleted (as stored)',
        'read_status (as stored)',
        'Conversation ID',
        'Account ID',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(source_paths + name_stores)


@artifact_processor
def get_tikTok_contacts(context):
    data_list = []
    source_paths = []
    seen = set()

    for table, path in _contact_sources(context):
        source_paths.append(path)
        source_file = context.get_relative_path(path)
        if table == 'IM_USER_BASE_INFO':
            sql = '''SELECT UID, NICK_NAME, UNIQUE_ID, INITIAL_LETTER, AVATAR_THUMB,
                            FOLLOW_STATUS, UPDATE_TIME, BLOCK, DELETED
                     FROM IM_USER_BASE_INFO'''
        else:
            sql = '''SELECT UID, NICK_NAME, UNIQUE_ID, INITIAL_LETTER, AVATAR_THUMB,
                            FOLLOW_STATUS, NULL, NULL, NULL
                     FROM SIMPLE_USER'''
        for (uid, nickname, unique_id, initial_letter, avatar, follow_status,
             update_time, blocked, deleted) in _rows(path, sql):
            if uid in seen:
                continue
            seen.add(uid)
            data_list.append((
                _ms_to_utc(update_time), uid, nickname, unique_id, initial_letter,
                _json_field(avatar, 'url_list', 0),
                follow_status, blocked, deleted, source_file))

    data_headers = (('Update Time', 'datetime'), 'UID', 'Nickname', 'Unique ID',
                    'Initial Letter', 'Avatar URL', 'Follow Status', 'Blocked (as stored)',
                    'Deleted (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(source_paths)


def _account_json_rows(entry_name, text, source_file):
    try:
        document = json.loads(text)
    except (ValueError, TypeError):
        return [(entry_name, '', text, source_file)]
    if not isinstance(document, dict):
        return [(entry_name, '', text, source_file)]
    if isinstance(document.get('data'), dict):
        document = document['data']
    rows = []
    for key in sorted(document):
        value = document[key]
        if isinstance(value, (str, int, float, bool)) and value != '':
            rows.append((entry_name, key, str(value), source_file))
    return rows


@artifact_processor
def get_tikTok_account(context):
    data_list = []
    source_path = ''

    for file_found in _files_ending(context, 'aweme_user.xml'):
        source_path = source_path or file_found
        source_file = context.get_relative_path(file_found)
        try:
            root = ET.parse(file_found).getroot()
        except (ET.ParseError, OSError, ValueError):
            continue
        for node in root:
            name = node.attrib.get('name', '')
            value = node.attrib.get('value', node.text)
            if value is None or value == '':
                continue
            value = str(value)
            if value.lstrip().startswith('{'):
                data_list.extend(_account_json_rows(name, value, source_file))
            else:
                data_list.append((name, '', value, source_file))

    data_headers = ('Entry', 'Key', 'Value', 'Source File')
    return data_headers, data_list, source_path


def _tolerant_select(source_path, table, columns, tail=''):
    """A SELECT naming every requested column, substituting NULL AS <name> for columns the
    file's schema generation does not have, so one absent column does not silently drop
    every row. Older TikTok builds carry strict subsets; nothing observed was renamed."""
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        return ''
    try:
        present = {row[1] for row in db.execute(f'PRAGMA table_info({table})')}
    except sqlite3.Error:
        present = set()
    db.close()
    if not present:
        return ''
    select_list = ', '.join(
        column if column in present else f'NULL AS {column}' for column in columns)
    return f'SELECT {select_list} FROM {table} {tail}'


@artifact_processor
def get_tikTok_app_open(context):
    data_list = []
    source_path = ''
    for file_found in _files_ending(context, 'TIKTOK.db'):
        source_path = source_path or file_found
        source_file = context.get_relative_path(file_found)
        for (open_time,) in _rows(file_found,
                                  'SELECT open_time FROM app_open ORDER BY open_time'):
            data_list.append((_ms_to_utc(open_time), open_time, source_file))
    data_headers = (('Open Time', 'datetime'), 'open_time (as stored)', 'Source File')
    return data_headers, data_list, source_path


@artifact_processor
def get_tikTok_downloads(context):
    data_list = []
    source_path = ''
    for file_found in _files_ending(context, 'downloader.db'):
        source_path = source_path or file_found
        source_file = context.get_relative_path(file_found)
        sql = _tolerant_select(
            file_found, 'downloader',
            ('downloadStartTimeStamp', 'downloadFinishTimeStamp', 'url', 'savePath',
             'name', 'mimeType', 'status', 'curBytes', 'totalBytes', 'md5'),
            'ORDER BY downloadStartTimeStamp')
        for (start, finish, url, save_path, name, mime, status, cur_bytes,
             total_bytes, md5) in (_rows(file_found, sql) if sql else []):
            data_list.append((
                _ms_to_utc(start), _ms_to_utc(finish), url, save_path, name, mime,
                status, cur_bytes, total_bytes, md5, source_file))
    data_headers = (('Download Start', 'datetime'), ('Download Finish', 'datetime'),
                    'URL', 'Save Path', 'Name', 'MIME Type', 'Status (as stored)',
                    'Current Bytes', 'Total Bytes', 'MD5 (as stored)', 'Source File')
    return data_headers, data_list, source_path


@artifact_processor
def get_tikTok_app_log_events(context):
    file_rows = []
    source_paths = []
    for file_found in _files_ending(context, 'ss_app_log.db', keep_differing_views=True):
        source_paths.append(file_found)
        source_file = context.get_relative_path(file_found)
        data_list = []
        file_rows.append((file_found, data_list))
        for (timestamp, category, tag, label, ext_json, session_id,
             user_id) in _rows(file_found, """
                SELECT timestamp, category, tag, label, ext_json, session_id, user_id
                FROM event ORDER BY timestamp"""):
            data_list.append((
                _ms_to_utc(timestamp), 'event', category, tag, label, ext_json,
                session_id, user_id, '', '', source_file))
        for (timestamp, value, duration, app_version, session_row_id) in _rows(
                file_found, """
                SELECT timestamp, value, duration, app_version, _id
                FROM session ORDER BY timestamp"""):
            data_list.append((
                _ms_to_utc(timestamp), 'session', '', '', '', '', session_row_id, '',
                value, f'{app_version} (duration {duration})', source_file))
    data_list = union_view_rows(context, file_rows, ignore={10})
    data_headers = (('Timestamp', 'datetime'), 'Row Type', 'Category', 'Tag', 'Label',
                    'Payload (as stored)', 'Session ID', 'User ID', 'Session UUID',
                    'Session Info', 'Source File')
    return data_headers, data_list, '\n'.join(source_paths)
