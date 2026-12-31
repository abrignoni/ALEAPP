__artifacts_v2__ = {
    "slack_messages": {
        "name": "Slack - Messages",
        "description": "Messages and thread replies from the Slack workspace store, with the "
                       "message text, the sending user, the conversation and the first shared "
                       "file found in the app's image cache",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-31",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the messages table of the per-workspace store databases/org_<team id> "
                 "and, where the store has one, its message_threads table. Every org_ file under databases that holds the messages "
                 "and conversation tables is read as a workspace store, the duplicate storage "
                 "paths of one file being read once; senders, conversations and file records are "
                 "resolved inside the store a row came from. A Workspace Store column, the store's "
                 "file path, is added only when more than one store is read. Conversation Key is the "
                 "Android user, the team id in the store's file name and the Conversation ID, joined by "
                 "colons. For a store in a rollback snapshot the user part also names the snapshot, so its "
                 "messages are a separate conversation from those of the live store. Where the path names no "
                 "user, the store's folder takes its place. No tested image had such a store. The conversation "
                 "view groups by this key, so channels with the same name in two workspaces are two "
                 "conversations. pixel7a_a14, pixel3_a12 and hickman_a13 each hold one workspace store, "
                 "so that case was not seen. The Record Source "
                 "column says which table a row came from, so a thread reply appears alongside the "
                 "message it replies to. The stores on pixel3_a12 and "
                 "hickman_a13 have no message_threads table.\n"
                 "The message text is taken from the text field of the message_json (or "
                 "message_blob) document on the row; the column itself holds a JSON document for "
                 "the whole message. User mentions appear in that text as <@Uxxxxxxxx> tokens, the "
                 "mention syntax Slack documents for message text (Reference: Slack, 'Formatting "
                 "message text', https://docs.slack.dev/messaging/formatting-message-text/); they "
                 "are reported as stored rather than substituted. Where the store has a users "
                 "table, the Slack - Users artifact lists those ids with their names; the stores on "
                 "pixel3_a12 and hickman_a13 have none.\n"
                 "Sender is resolved through users.id where the store has a users table. The "
                 "stores on pixel3_a12 and hickman_a13 have none, and there Sender Name holds the stored "
                 "user id. "
                 "The conversation name is resolved through conversation.conversation_id. For a "
                 "DM the stored name is a user id, shown as that user's name where the users table "
                 "has it; on pixel7a_a14 and pixel3_a12 one DM held the account's own user id and the others "
                 "held another user's. On pixel3_a12 and hickman_a13 a DM's Conversation shows the stored "
                 "user id. Timestamps are the ts column, which is Unix epoch "
                 "seconds with a fractional part, held as text.\n"
                 "Subtype is reported as stored. Rows whose subtype is CHANNEL_JOIN and similar "
                 "are events the client recorded in the same table as ordinary messages, not text "
                 "the user typed.\n"
                 "Attachments are linked by recorded identity, not by correlation. This artifact "
                 "takes the SHA-256 of each of nine URL fields on the file record (url_private, "
                 "url_private_download, permalink and six thumb_ sizes) and looks the hex digest "
                 "up among the names of the files under slack_image_cache that end in .1; the "
                 "matching file is checked in as media. When a message carries more than one file, "
                 "Attachment shows the first one found in the cache and Attachment Names lists "
                 "them all. A cache file is matched only when its name is the SHA-256 of one of those "
                 "URL fields. The caches on pixel3_a12 and hickman_a13 name their files with 32 "
                 "hexadecimal characters, not a SHA-256, and are not matched. On pixel3_a12 2 of the 4 "
                 "file entries, and on hickman_a13 all 4, have "
                 "a cache file named with the MD5 of a thumbnail URL, which this artifact does not "
                 "look up. So a file with no match does not show that no copy "
                 "is in the extraction, or that the file was never on the device. The matched file "
                 "can be a thumbnail rather than the shared file; where the store has a files table, "
                 "the Slack - Files artifact's Matched On column says which URL matched.\n"
                 "Reaction Entry Count is the number of entries in the message's reactions list. "
                 "On pixel7a_a14 each entry held a name, a count and a users list (2 messages, one "
                 "entry each). The per-entry count and users are not summed.",
        "paths": ('*/com.Slack/databases/org_*',
                  '*/com.Slack/cache/slack_image_cache/*/*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "pixel7a_a14": "Android 14 | Slack | 33 rows",
            "pixel3_a12": "Android 12 | Slack | 18 rows",
            "hickman_a13": "Android 13 | Slack | 44 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Conversation",
                "textColumn": "Message",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender Name",
                "mediaColumn": "Attachment",
            }
        },
    },
    "slack_conversations": {
        "name": "Slack - Conversations",
        "description": "Channels and direct message conversations in the Slack workspace store, "
                       "with the name, the kind, the membership flags and the last read marker",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the conversation table of databases/org_<team id>. "
                 "Every org_ file under databases that holds the messages and conversation tables "
                 "is read as a workspace store, the duplicate storage paths of one file "
                 "being read once. A Workspace Store column, the store's file path, is added only "
                 "when more than one store is read.\n"
                 "The Kind column is "
                 "the stored type value, observed as PUBLIC and DM on pixel7a_a14 and pixel3_a12. "
                 "For a DM the stored name is a user id, shown as the user's name where the store "
                 "has a users table; on pixel3_a12 it shows the id.\n"
                 "Two column meanings come from the developers' own comments in the CREATE TABLE "
                 "text of this database: is_member is documented there as being set to NULL for "
                 "DMs and group DMs, so an empty Is Member on a DM row is the documented state "
                 "rather than missing data; and name_normalized_no_delimiter is documented as the "
                 "conversation name without delimiters such as - or _.\n"
                 "Last Read is the stored lastRead marker, a Slack message timestamp rather than "
                 "a wall-clock read time, and is reported converted from that value. The older "
                 "store on pixel3_a12 has no lastRead, latest, name_normalized_no_delimiter or "
                 "updated column, so Last Read, Latest Message, Name Without Delimiters and "
                 "Updated are empty there.",
        "paths": ('*/com.Slack/databases/org_*',),
        "output_types": "standard",
        "artifact_icon": "hash",
        "sample_data": {
            "pixel7a_a14": "Android 14 | Slack | 8 rows",
            "pixel3_a12": "Android 12 | Slack | 6 rows",
        },
    },
    "slack_users": {
        "name": "Slack - Users",
        "description": "Members of the Slack workspace, with the handle, real name, email address, "
                       "time zone and the administrator, owner and bot flags",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the users table of databases/org_<team id>. "
                 "Every org_ file under databases that holds the messages and conversation tables "
                 "is read as a workspace store, the duplicate storage paths of one file "
                 "being read once. A Workspace Store column, the store's file path, is added only "
                 "when more than one store is read.\n"
                 "Slack stores the profile "
                 "flattened into profile_ prefixed columns on this table, so the name, email, "
                 "title and phone are read directly rather than out of a JSON blob.\n"
                 "These are the workspace members the client had cached, which is not necessarily "
                 "every member of the workspace. The Slack - Messages artifact resolves senders and DM "
                 "names against these user ids. Mention tokens (<@Uxxxxxxxx>) in message text are "
                 "reported as stored there and can be looked up here. The older store on "
                 "pixel3_a12 has no users table, so this artifact gives no rows for it.",
        "paths": ('*/com.Slack/databases/org_*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "pixel7a_a14": "Android 14 | Slack | 5 rows",
            "pixel3_a12": "Android 12 | Slack | 0 rows, no users table in the workspace store",
        },
    },
    "slack_files": {
        "name": "Slack - Files",
        "description": "Files shared in the Slack workspace, with the name, type, size, the "
                       "uploading user and the cached copy where one is present in the extraction",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the files table of databases/org_<team id>. "
                 "Every org_ file under databases that holds the messages and conversation tables "
                 "is read as a workspace store, the duplicate storage paths of one file "
                 "being read once. A Workspace Store column, the store's file path, is added only "
                 "when more than one store is read.\n"
                 "Each row carries the "
                 "server's file record as JSON in file_blob, and the name, type, size and "
                 "timestamps are read from it. The uploader and the conversation are read from "
                 "the user and channels columns; a files table without them, as on hickman_a13, "
                 "keeps them only in file_blob, and there the user field and every id in its "
                 "channels, groups and ims lists are read, joined with commas. On hickman_a13 "
                 "Deleted was No on every row.\n"
                 "The cached copy is linked by recorded identity rather than by correlation. The "
                 "app's image cache keeps DiskLruCache files: a journal, and a <key>.0 and <key>.1 "
                 "file per entry. The journal lists keys and does not say how a key is made. That "
                 "the key is the SHA-256 of a URL is observed: on pixel7a_a14 each of "
                 "the 4 file records matched a .1 file named with the SHA-256 of one of its URLs. "
                 "Nine URL fields on the file record are hashed and looked up (url_private, "
                 "url_private_download, permalink and six thumb_ sizes), and the .1 file at the "
                 "first key found is checked in as media. On pixel7a_a14 "
                 "three files matched on the full-size url_private and one only on its thumb_720 "
                 "thumbnail, so the Matched On column records which URL produced the hit and "
                 "therefore whether the checked-in image is the full file or a thumbnail.\n"
                 "No match means no .1 file under slack_image_cache is named with the SHA-256 of one "
                 "of those URLs. The older cache on pixel3_a12 and hickman_a13 names its files with 32 "
                 "hexadecimal characters and is not matched, so on hickman_a13 Cached Copy and "
                 "Matched On are empty on every row. No match does not show that no copy is in the "
                 "extraction, or that the file was never on the device.",
        "paths": ('*/com.Slack/databases/org_*',
                  '*/com.Slack/cache/slack_image_cache/*/*'),
        "output_types": "standard",
        "artifact_icon": "file",
        "sample_data": {
            "pixel7a_a14": "Android 14 | Slack | 4 rows",
            "pixel3_a12": "Android 12 | Slack | 0 rows, no files table in the workspace store",
            "hickman_a13": "Android 13 | Slack | 4 rows",
        },
    },
    "slack_account": {
        "name": "Slack - Account",
        "description": "The signed-in Slack account and workspace, with the user id, the email "
                       "address, the team name and domain and the last accessed time",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the accounts table of databases/account_manager.\n"
                 "That table also holds token_encrypted, token_encrypted_ext1 and "
                 "token_encrypted_ext1_checksum, and the older store on pixel3_a12 also a token "
                 "column. They are not reported. Their names suggest the account's sign-in token; "
                 "nothing here establishes more than the names. On pixel7a_a14 and pixel3_a12 the "
                 "one account row held a 192-character text value in token_encrypted and a "
                 "different one in token_encrypted_ext1. The checksum column was NULL on both, and "
                 "the token column was NULL on pixel3_a12.\n"
                 "A column the store version does not have is reported empty.",
        "paths": ('*/com.Slack/databases/account_manager*',),
        "output_types": "standard",
        "artifact_icon": "user-check",
        "sample_data": {
            "pixel7a_a14": "Android 14 | Slack | 1 row",
            "pixel3_a12": "Android 12 | Slack | 1 row",
        },
    },
}

import hashlib
import json
import os

from scripts.artifacts.storagePathViews import store_user, unique_files
from scripts.ilapfuncs import (artifact_processor, check_in_media, convert_unix_ts_to_utc,
                               does_table_exist_in_db, get_file_path, get_sqlite_db_records,
                               null_absent_columns, is_sqlite_sidecar)

# The workspace store is named after the team id, so it cannot be matched by a
# fixed name. Its org_ prefix and these tables identify it. An older store has no
# users table, so users is read where present and not required.
ORG_DB_TABLES = ('messages', 'conversation')


def _org_db_paths(context):
    """databases/org_<team id> carries a workspace. Confirm by its tables rather
    than by name, because the name contains the team id. Every such store is
    returned, each once however many storage paths the extraction holds for it."""
    stores = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if '/databases/' not in file_found.replace(os.sep, '/') or os.path.isdir(file_found):
            continue
        if is_sqlite_sidecar(os.path.basename(file_found)):
            continue
        if not os.path.basename(file_found).startswith('org_'):
            continue
        if all(does_table_exist_in_db(file_found, table) for table in ORG_DB_TABLES):
            stores.append(file_found)
    return stores


def _with_store(context, headers, rows, row_stores, stores):
    """Add the Workspace Store column when rows can come from more than one store."""
    if len(stores) > 1:
        headers = tuple(headers) + ('Workspace Store',)
        rows = [tuple(row) + (context.get_relative_path(store),)
                for row, store in zip(rows, row_stores)]
    return headers, rows, '\n'.join(stores)


def _cache_by_key(files_found):
    """The image cache is a DiskLruCache: <sha256 of the url>.0 holds the response
    metadata and .1 the body. Index the body files by their key."""
    cache = {}
    for file_found in files_found:
        file_found = str(file_found)
        name = os.path.basename(file_found)
        if name.endswith('.1') and 'slack_image_cache' in file_found.replace(os.sep, '/'):
            cache[name[:-2]] = file_found
    return cache


# The URL fields Slack puts on a file record, most complete first, so a full size
# match is preferred over a thumbnail.
FILE_URL_FIELDS = ('url_private', 'url_private_download', 'permalink',
                   'thumb_1024', 'thumb_800', 'thumb_720', 'thumb_360', 'thumb_80', 'thumb_64')


def _match_cached_file(blob, cache):
    """Return (media, matched_on) for a file record by hashing each recorded URL and
    looking the digest up in the cache index."""
    for field in FILE_URL_FIELDS:
        url = blob.get(field)
        if not isinstance(url, str) or not url:
            continue
        key = hashlib.sha256(url.encode('utf-8')).hexdigest()
        path = cache.get(key)
        if not path:
            continue
        media = check_in_media(path, blob.get('name') or key,
                               force_type=blob.get('mimetype'),
                               force_extension=blob.get('filetype')) or ''
        return media, field
    return '', ''


def _slack_ts(value):
    """Slack timestamps are Unix epoch seconds with a fractional part, held as text."""
    if value in (None, '', '0000000000.000000'):
        return ''
    try:
        return convert_unix_ts_to_utc(float(value))
    except (TypeError, ValueError):
        return str(value)


def _json_or_empty(value):
    if not value:
        return {}
    try:
        parsed = json.loads(value)
    except (ValueError, TypeError):
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _lookups(path):
    """Build {user id: (name, real name)} and {conversation id: (name, kind)}.

    For a DM the conversation's name_or_user column holds a user
    id rather than a name, so resolve it through the users table."""
    users = {}
    if does_table_exist_in_db(path, 'users'):
        for record in get_sqlite_db_records(
                path, 'SELECT id, name, profile_real_name FROM users'):
            users[record[0]] = (record[1] or '', record[2] or '')
    conversations = {}
    if does_table_exist_in_db(path, 'conversation'):
        for record in get_sqlite_db_records(
                path, 'SELECT conversation_id, name_or_user, type FROM conversation'):
            label = record[1] or ''
            if label in users:
                name, real_name = users[label]
                label = real_name or name or label
            conversations[record[0]] = (label, record[2] or '')
    return users, conversations


def _resolve(users, value):
    """A stored user id shown on its own is not useful; give the name where known."""
    if value in users:
        name, real_name = users[value]
        return real_name or name or value
    return value or ''


@artifact_processor
def slack_messages(context):
    files_found = context.get_files_found()
    stores = _org_db_paths(context)
    data_list = []
    row_stores = []
    cache = _cache_by_key(files_found)
    for source_path in stores:
        # org_<team id>, under the Android user whose storage holds it
        relative = context.get_relative_path(source_path)
        team = os.path.basename(source_path)[len('org_'):]
        user = store_user(relative) or os.path.dirname(relative)
        _store_messages(source_path, cache, data_list, f'{user}:{team}')
        row_stores.extend([source_path] * (len(data_list) - len(row_stores)))

    order = sorted(range(len(data_list)), key=lambda i: str(data_list[i][0]))
    data_list = [data_list[i] for i in order]
    row_stores = [row_stores[i] for i in order]
    return _with_store(context, _MESSAGE_HEADERS, data_list, row_stores, stores)


def _store_messages(source_path, cache, data_list, workspace):
    """Append the message and thread rows of one workspace store to data_list."""
    users, conversations = _lookups(source_path)

    files_by_id = {}
    if does_table_exist_in_db(source_path, 'files'):
        for record in get_sqlite_db_records(source_path, 'SELECT id, file_blob FROM files'):
            files_by_id[record[0]] = _json_or_empty(record[1])

    def emit(ts, channel_id, user_id, subtype, blob, thread_ts, origin):
        message = _json_or_empty(blob)
        name, real_name = users.get(user_id, ('', ''))
        conversation, kind = conversations.get(channel_id, ('', ''))
        attachment = ''
        attached_names = []
        for entry in message.get('files') or []:
            if not isinstance(entry, dict):
                continue
            record = files_by_id.get(entry.get('id')) or entry
            attached_names.append(record.get('name') or '')
            media, _ = _match_cached_file(record, cache)
            if media and not attachment:
                attachment = media
        reactions = message.get('reactions') or []
        data_list.append((
            _slack_ts(ts),
            _slack_ts(thread_ts),
            real_name or name or user_id,
            conversation or channel_id,
            message.get('text', ''),
            attachment,
            ', '.join(n for n in attached_names if n),
            kind,
            subtype or message.get('subtype', '') or '',
            'Yes' if message.get('edited') else 'No',
            len(reactions),
            origin,
            user_id or '',
            channel_id or '',
            ts or '',
            f"{workspace}:{channel_id or ''}",
        ))

    query = ('SELECT ts, channel_id, user_id, subtype, message_json, thread_ts '
             'FROM messages ORDER BY ts')
    for record in get_sqlite_db_records(source_path, query):
        emit(record[0], record[1], record[2], record[3], record[4], record[5], 'messages')

    if does_table_exist_in_db(source_path, 'message_threads'):
        query = ('SELECT ts, channel_id, event_sub_type, message_blob, thread_ts '
                 'FROM message_threads ORDER BY ts')
        for record in get_sqlite_db_records(source_path, query):
            message = _json_or_empty(record[3])
            emit(record[0], record[1], message.get('user'), record[2], record[3],
                 record[4], 'message_threads')


_MESSAGE_HEADERS = (
    ('Timestamp', 'datetime'),
    ('Thread Parent Timestamp', 'datetime'),
    'Sender Name',
    'Conversation',
    'Message',
    ('Attachment', 'media'),
    'Attachment Names',
    'Conversation Kind',
    'Subtype (as stored)',
    'Edited',
    'Reaction Entry Count',
    'Record Source',
    'Sender User ID',
    'Conversation ID',
    'Raw Timestamp (as stored)',
    'Conversation Key',
)


@artifact_processor
def slack_conversations(context):
    stores = _org_db_paths(context)
    data_list = []
    row_stores = []
    query = '''
    SELECT lastRead, name_or_user, type, is_member, is_open, is_starred, latest,
           name_normalized_no_delimiter, conversation_id, updated
    FROM conversation
    '''
    for source_path in stores:
        users, _ = _lookups(source_path)
        # An older store lacks lastRead, latest, name_normalized_no_delimiter and
        # updated; a column the store does not have is reported empty.
        for record in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
            data_list.append((
                _slack_ts(record[0]),
                _resolve(users, record[1]),
                record[2],
                '' if record[3] is None else ('Yes' if record[3] else 'No'),
                'Yes' if record[4] else 'No',
                'Yes' if record[5] else 'No',
                _slack_ts(record[6]),
                record[7] or '',
                record[8],
                convert_unix_ts_to_utc(record[9]) if record[9] else '',
            ))
            row_stores.append(source_path)

    return _with_store(context, _CONVERSATION_HEADERS, data_list, row_stores, stores)


_CONVERSATION_HEADERS = (
    ('Last Read', 'datetime'),
    'Name',
    'Kind',
    'Is Member',
    'Is Open',
    'Is Starred',
    ('Latest Message', 'datetime'),
    'Name Without Delimiters',
    'Conversation ID',
    ('Updated', 'datetime'),
)


@artifact_processor
def slack_users(context):
    stores = _org_db_paths(context)
    data_list = []
    row_stores = []

    query = '''
    SELECT name, profile_real_name, profile_email, profile_phone, profile_title,
           tz, tz_label, is_admin, is_owner, is_primary_owner, is_bot, is_restricted,
           deleted, is_suspended, id, team_id, updated
    FROM users
    '''
    for source_path in stores:
        if not does_table_exist_in_db(source_path, 'users'):
            continue
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((
                convert_unix_ts_to_utc(record[16]) if record[16] else '',
                record[0] or '',
                record[1] or '',
                record[2] or '',
                record[3] or '',
                record[4] or '',
                record[5] or '',
                record[6] or '',
                'Yes' if record[7] else 'No',
                'Yes' if record[8] else 'No',
                'Yes' if record[9] else 'No',
                'Yes' if record[10] else 'No',
                'Yes' if record[11] else 'No',
                'Yes' if record[12] else 'No',
                'Yes' if record[13] else 'No',
                record[14],
                record[15],
            ))
            row_stores.append(source_path)

    return _with_store(context, _USER_HEADERS, data_list, row_stores, stores)


_USER_HEADERS = (
    ('Updated', 'datetime'),
    'Handle',
    'Real Name',
    'Email',
    'Phone',
    'Title',
    'Time Zone',
    'Time Zone Label',
    'Is Admin',
    'Is Owner',
    'Is Primary Owner',
    'Is Bot',
    'Is Restricted',
    'Deleted',
    'Is Suspended',
    'User ID',
    'Team ID',
)


@artifact_processor
def slack_files(context):
    files_found = context.get_files_found()
    stores = _org_db_paths(context)
    data_list = []
    row_stores = []
    cache = _cache_by_key(files_found)
    for source_path in stores:
        if not does_table_exist_in_db(source_path, 'files'):
            continue
        users, conversations = _lookups(source_path)
        # A store without the user and channels columns keeps them only in file_blob.
        query = 'SELECT id, file_blob, user, channels, deleted FROM files'
        for record in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
            blob = _json_or_empty(record[1])
            media, matched_on = _match_cached_file(blob, cache)
            uploader = record[2] or blob.get('user') or ''
            name, real_name = users.get(uploader, ('', ''))
            channel_ids = [record[3]] if record[3] else [
                c for field in ('channels', 'groups', 'ims') for c in blob.get(field) or []]
            conversation = ', '.join(conversations.get(c, ('', ''))[0] or c for c in channel_ids)
            data_list.append((
                convert_unix_ts_to_utc(int(blob['created'])) if str(blob.get('created', '')).isdigit() else '',
                blob.get('name', ''),
                media,
                matched_on,
                real_name or name or uploader,
                conversation,
                blob.get('mimetype', ''),
                blob.get('size', ''),
                'Yes' if record[4] else 'No',
                record[0],
            ))
            row_stores.append(source_path)

    return _with_store(context, _FILE_HEADERS, data_list, row_stores, stores)


_FILE_HEADERS = (
    ('Created', 'datetime'),
    'File Name',
    ('Cached Copy', 'media'),
    'Matched On',
    'Uploaded By',
    'Conversation',
    'MIME Type',
    'Size',
    'Deleted',
    'File ID',
)


@artifact_processor
def slack_account(context):
    source_path = get_file_path(context.get_files_found(), 'account_manager')
    data_list = []

    if source_path and does_table_exist_in_db(source_path, 'accounts'):
        # The token_ columns are deliberately not selected; their meaning is not
        # established beyond the names.
        query = '''
        SELECT last_accessed, email, user_id, team_id, team_domain, enterprise_id,
               environment_variant, secondary_auth_enabled, is_logged_out, created_ts, team_json
        FROM accounts
        '''
        # Older stores lack environment_variant and is_logged_out; a column the
        # store does not have, or holds as NULL, is reported empty.
        query = null_absent_columns(source_path, query)
        for record in get_sqlite_db_records(source_path, query):
            team = _json_or_empty(record[10])
            data_list.append((
                convert_unix_ts_to_utc(record[0]) if record[0] else '',
                record[1],
                record[2],
                team.get('name', ''),
                record[4],
                record[3],
                record[5],
                record[6],
                '' if record[7] is None else 'Yes' if record[7] else 'No',
                '' if record[8] is None else 'Yes' if record[8] else 'No',
                convert_unix_ts_to_utc(record[9]) if record[9] else '',
            ))

    data_headers = (
        ('Last Accessed', 'datetime'),
        'Email',
        'User ID',
        'Team Name',
        'Team Domain',
        'Team ID',
        'Enterprise ID',
        'Environment',
        'Secondary Auth Enabled',
        'Is Logged Out',
        ('Created', 'datetime'),
    )
    return data_headers, data_list, source_path
