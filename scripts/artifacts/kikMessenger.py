__artifacts_v2__ = {
    "kik_messages": {
        "name": "Kik Messages",
        "description": "Messages from the Kik messagesTable, with the conversation partner, the "
                       "body, and the attachment metadata held against the message content id",
        "author": "@AlexisBrignoni, Claude, @G33KF",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Messaging",
        "notes": "The code reads a database file whose name ends in kikDatabase.db, so a name "
                 "that carries a prefix before it is read. Direction is taken from the was_me "
                 "column: 1 is reported as Outgoing and 0 as Incoming, and no source for that "
                 "reading is cited here. Direction and Sender are left blank on a row whose "
                 "was_me is neither 1 nor 0 and on a row that stores a Status Message or a "
                 "System Message value, because who such a row is from was not established. "
                 "Was Me (as stored) holds the column value on every row. Sender on an Outgoing "
                 "row is the user name from the first kikCoreDatabase row that has one, active "
                 "rows first; on an Incoming row it is the conversation partner. Read state "
                 "is reported as the stored integer.",
        "paths": ('*/kik.android/databases/*kikDatabase.db*',
                  '*/kik.android/databases/kikCoreDatabase.db*',
                  '*/kik.android/*/cache/chatPics*/*',
                  '*/[Dd][Cc][Ii][Mm]/Kik/*',
                  '*/Android/data/kik.android/cache/temp/*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "pixel7a_a14": "Android 14 | kik.android | 17 rows",
            "hc_pixel8pro_a17": "Android 17 | kik.android | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Chat ID",
                "textColumn": "Body",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender",
                "mediaColumn": "Attachment",
            }
        },
    },
    "kik_users": {
        "name": "Kik Users",
        "description": "Entries in the Kik contacts table, covering individual users and groups "
                       "with their display name, user name and roster flags",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Messaging",
        "notes": "A column the store version does not have is reported empty.",
        "paths": ('*/kik.android/databases/*kikDatabase.db*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "pixel7a_a14": "Android 14 | kik.android | 5 rows",
            "hc_pixel8pro_a17": "Android 17 | kik.android | 0 rows",
            "pixel3_a12": "Android 12 | kik.android | 67 rows",
        },
    },
    "kik_attachments": {
        "name": "Kik Attachments",
        "description": "Attachment properties from the Kik content table, pivoted so each content "
                       "id gives one row with its file name, size, source app and URLs",
        "author": "@AlexisBrignoni, Claude, @G33KF",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Messaging",
        "notes": "KIKContentTable stores one row per property, keyed by content id; this artifact "
                 "pivots those rows and adds the platform URIs from KIKContentURITable. Property "
                 "names are reported as the app wrote them. Files kept on the device under "
                 "DCIM/Kik or the chatPics caches are matched to a content id by file name and "
                 "checked in; files in those locations and in Android/data/kik.android/cache/temp "
                 "whose name is not shaped like a content id are listed as rows of their own, "
                 "except files of zero size or with a name starting with a dot. A file named with "
                 "a content id that has no row in KIKContentTable is listed the same way, with "
                 "the content id taken from its file name and the table columns blank.",
        "paths": ('*/kik.android/databases/*kikDatabase.db*',
                  '*/kik.android/*/cache/chatPics*/*',
                  '*/[Dd][Cc][Ii][Mm]/Kik/*',
                  '*/Android/data/kik.android/cache/temp/*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "paperclip",
        "sample_data": {
            "pixel7a_a14": "Android 14 | kik.android | 3 rows",
            "hc_pixel8pro_a17": "Android 17 | kik.android | 0 rows",
        },
    },
    "kik_chat_metadata": {
        "name": "Kik Chat Metadata",
        "description": "Rows from chatMetaInfTable, including the chat end time and the "
                       "anonymous-chat flag columns shown as Yes or No",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-08-06",
        "requirements": "none",
        "category": "Messaging",
        "notes": "",
        "paths": ('*/kik.android/databases/*kikDatabase.db*',),
        "output_types": "standard",
        "artifact_icon": "info",
        "sample_data": {
            "pixel7a_a14": "Android 14 | kik.android | 1 row",
            "hc_pixel8pro_a17": "Android 17 | kik.android | 0 rows",
            "pixel3_a12": "Android 12 | kik.android | 3 rows",
        },
    },
    "kik_local_account": {
        "name": "Kik Local Account",
        "description": "Account rows from kikCoreDatabase, giving the core id and the user "
                       "name held against it",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-08-06",
        "requirements": "none",
        "category": "Messaging",
        "notes": "",
        "paths": ('*/kik.android/databases/kikCoreDatabase.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "pixel7a_a14": "Android 14 | kik.android | 1 row",
            "hc_pixel8pro_a17": "Android 17 | kik.android | 1 row",
        },
    },
    "kik_roster": {
        "name": "Kik Roster and Contact Profiles",
        "description": "Bare JIDs held in the user roster and contact profile databases, with the "
                       "profile update time where the app records one",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-10-07",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Original contribution credited to Claude. This artifact reads bare_jid from both "
                 "tables and last_update_timestamp from "
                 "ContactProfileEntries; the other columns of the two tables are not read and what "
                 "they hold was not established here. The JIDs are reported so roster membership "
                 "can be compared against the Kik Users artifact. Database File Name Prefix is the "
                 "text of "
                 "the database file name before its first dot; it is not compared with the core id "
                 "held in kikCoreDatabase.",
        "paths": ('*/kik.android/databases/*userRosterEntries.db*',
                  '*/kik.android/databases/*contactProfileEntries.db*'),
        "output_types": "standard",
        "artifact_icon": "list",
        "sample_data": {
            "pixel7a_a14": "Android 14 | kik.android | 5 rows",
            "hc_pixel8pro_a17": "Android 17 | kik.android | 4 rows",
        },
    },
}

import os

from scripts.ilapfuncs import (
    artifact_processor,
    check_in_media,
    convert_unix_ts_to_utc,
    get_sqlite_db_records,
    null_absent_columns, is_sqlite_sidecar,
)
from scripts.artifacts.storagePathViews import unique_files


def _ms(value):
    """Kik stores epoch milliseconds; zero and empty values stay blank."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    return convert_unix_ts_to_utc(value)


def _table_exists(db_path, table):
    # get_sqlite_db_records returns a cursor, so the rows have to be pulled out of it.
    rows = list(get_sqlite_db_records(
        db_path, f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'"))
    return len(rows) > 0


def _query(db_path, table, query):
    if not db_path or not _table_exists(db_path, table):
        return []
    return get_sqlite_db_records(db_path, query)


def _main_db(files_found):
    """The databases carry the account core id as a prefix, so match on the suffix."""
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('kikDatabase.db'):
            return file_found
    return ''


def _db_ending_with(files_found, suffix):
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if file_found.endswith(suffix):
            return file_found
    return ''


def _local_username(files_found):
    core_db = _db_ending_with(files_found, 'kikCoreDatabase.db')
    for record in _query(core_db, 'CoreTable',
                         'SELECT username FROM CoreTable ORDER BY is_active DESC'):
        if record[0]:
            return record[0]
    return ''


def _media_index(files_found):
    """Map content ids to files kept on the device, keeping unmatched media aside.

    Kik writes received pictures to DCIM/Kik and caches chat pictures under the account
    folder, both named after the content id. The temp folder keeps a working copy that
    carries no content id at all.
    """
    by_content_id = {}
    unmatched = []
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not os.path.isfile(file_found):
            continue
        # A Windows seeker stages backslash paths; the folders below are written with slashes
        lowered = file_found.replace('\\', '/').lower()
        if not ('/dcim/kik/' in lowered or '/cache/chatpics' in lowered
                or '/kik.android/cache/temp/' in lowered):
            continue
        stem = os.path.splitext(os.path.basename(file_found))[0]
        if len(stem) == 36 and stem.count('-') == 4:
            by_content_id.setdefault(stem, []).append(file_found)
        else:
            unmatched.append(file_found)
    return by_content_id, unmatched


def _check_in(paths):
    references = [check_in_media(path, os.path.basename(path)) for path in paths]
    references = [reference for reference in references if reference]
    if len(references) == 1:
        return references[0]
    return references if references else ''


def _attachment_properties(db_path):
    """Pivot KIKContentTable into {content_id: {property: value}}."""
    pivot = {}
    for record in _query(db_path, 'KIKContentTable',
                         'SELECT content_id, content_name, content_string FROM KIKContentTable'):
        pivot.setdefault(record[0], {})[record[1]] = record[2]
    return pivot


@artifact_processor
def kik_messages(context):
    files_found = unique_files(context)
    source_path = _main_db(files_found)
    data_list = []

    local_user = _local_username(files_found)
    attachments = _attachment_properties(source_path)
    media_by_content_id, _ = _media_index(files_found)

    query = '''
    SELECT messagesTable.timestamp, messagesTable.was_me, messagesTable.partner_jid,
           KIKcontactsTable.display_name, messagesTable.body, messagesTable.read_state,
           messagesTable.bin_id, messagesTable.content_id, messagesTable.app_id,
           messagesTable.uid, KIKcontactsTable.is_group, messagesTable.stat_msg,
           messagesTable.sys_msg
    FROM messagesTable
    LEFT JOIN KIKcontactsTable ON messagesTable.partner_jid = KIKcontactsTable.jid
    ORDER BY messagesTable.timestamp
    '''
    for record in _query(source_path, 'messagesTable', query):
        partner = record[3] or record[2]
        # A status or system row carries no established author, and neither does a
        # was_me value other than 1 or 0.
        if record[11] or record[12] or isinstance(record[1], bool) or record[1] not in (0, 1):
            direction, sender = '', ''
        elif record[1] == 1:
            direction, sender = 'Outgoing', local_user
        else:
            direction, sender = 'Incoming', partner
        properties = attachments.get(record[7], {}) if record[7] else {}
        data_list.append((
            _ms(record[0]),
            direction,
            sender,
            record[4],
            _check_in(media_by_content_id.get(record[7], [])) if record[7] else '',
            record[2],
            record[3],
            properties.get('file-name', ''),
            properties.get('file-size', ''),
            properties.get('file-url', ''),
            properties.get('app-name', ''),
            record[5],
            'Yes' if record[10] else 'No',
            record[6],
            record[11],
            record[12],
            record[7],
            record[8],
            record[9],
            record[1],
        ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'Direction',
        'Sender',
        'Body',
        ('Attachment', 'media'),
        'Partner JID',
        'Partner Display Name',
        'Attachment File Name',
        'Attachment File Size',
        'Attachment URL',
        'Attachment Source App',
        'Read State Value',
        'Group Chat',
        'Chat ID',
        'Status Message',
        'System Message',
        'Content ID',
        'App ID',
        'Message UID',
        'Was Me (as stored)',
    )
    return data_headers, data_list, source_path


@artifact_processor
def kik_users(context):
    source_path = _main_db(unique_files(context))
    data_list = []
    query = '''
    SELECT jid, display_name, user_name, local_name, is_group, group_size, group_hashtag,
           in_roster, is_blocked, is_ignored, is_stub, verified, user_type,
           user_permission_level, is_user_admin, is_user_removed, description, photo_url,
           photo_timestamp
    FROM KIKcontactsTable
    ORDER BY display_name
    '''
    # Older stores lack some of these columns (user_type on the version 20 schema).
    if source_path:
        query = null_absent_columns(source_path, query)
    for record in _query(source_path, 'KIKcontactsTable', query):
        data_list.append((
            _ms(record[18]),
            record[0], record[1], record[2], record[3], 'Yes' if record[4] else 'No', record[5],
            record[6], 'Yes' if record[7] else 'No', 'Yes' if record[8] else 'No',
            'Yes' if record[9] else 'No', 'Yes' if record[10] else 'No',
            'Yes' if record[11] else 'No', record[12], record[13],
            'Yes' if record[14] else 'No', 'Yes' if record[15] else 'No', record[16],
            record[17],
        ))

    data_headers = (
        ('Photo Timestamp', 'datetime'),
        'JID',
        'Display Name',
        'User Name',
        'Local Name',
        'Group',
        'Group Size',
        'Group Hashtag',
        'In Roster',
        'Blocked',
        'Ignored',
        'Stub Entry',
        'Verified',
        'User Type',
        'Permission Level',
        'Admin',
        'Removed',
        'Description',
        'Photo URL',
    )
    return data_headers, data_list, source_path


@artifact_processor
def kik_attachments(context):
    files_found = unique_files(context)
    source_path = _main_db(files_found)
    data_list = []
    pivot = _attachment_properties(source_path)
    media_by_content_id, unmatched_media = _media_index(files_found)

    uris = {}
    for record in _query(source_path, 'KIKContentURITable',
                         '''SELECT content_id, content_uri, type, platform, file_content_type
                            FROM KIKContentURITable'''):
        uris.setdefault(record[0], []).append(record)

    for content_id, properties in pivot.items():
        uri_rows = uris.get(content_id, [])
        data_list.append((
            _check_in(media_by_content_id.get(content_id, [])),
            properties.get('file-name', ''),
            properties.get('file-size', ''),
            properties.get('app-name', ''),
            properties.get('layout', ''),
            properties.get('file-url', ''),
            uri_rows[0][1] if uri_rows else '',
            uri_rows[0][4] if uri_rows else '',
            properties.get('allow-forward', ''),
            properties.get('preview', ''),
            properties.get('icon', ''),
            content_id,
            context.get_relative_path(media_by_content_id.get(content_id, [''])[0])
            if media_by_content_id.get(content_id) else '',
        ))

    # Files named with a content id that KIKContentTable does not hold, then files
    # whose name is not shaped like a content id.
    loose_media = [(path, content_id)
                   for content_id, paths in media_by_content_id.items()
                   if content_id not in pivot for path in paths]
    loose_media += [(path, '') for path in unmatched_media]
    for path, content_id in loose_media:
        name = os.path.basename(path)
        size = os.path.getsize(path)
        if name.startswith('.') or size == 0:
            continue
        data_list.append((
            _check_in([path]), name, size, '', '', '', '', '', '', '', '', content_id,
            context.get_relative_path(path),
        ))

    data_headers = (
        ('Media', 'media'),
        'File Name',
        'File Size',
        'Source App',
        'Layout',
        'File URL',
        'Platform URI',
        'File Content Type',
        'Allow Forward',
        'Preview Reference',
        'Icon Reference',
        'Content ID',
        'Local File Path',
    )
    return data_headers, data_list, source_path


@artifact_processor
def kik_chat_metadata(context):
    source_path = _main_db(unique_files(context))
    data_list = []
    query = '''
    SELECT chat_end_time, bin_id, retained, show_when_empty, is_anonymously_matched,
           anon_chat_session_uuid, anon_has_been_reported, anon_chat_has_been_rated,
           anon_friending_initiated, sort_order
    FROM chatMetaInfTable
    ORDER BY chat_end_time
    '''
    for record in _query(source_path, 'chatMetaInfTable', query):
        data_list.append((
            _ms(record[0]), record[1], 'Yes' if record[2] else 'No',
            'Yes' if record[3] else 'No', 'Yes' if record[4] else 'No', record[5],
            'Yes' if record[6] else 'No', 'Yes' if record[7] else 'No',
            'Yes' if record[8] else 'No', record[9],
        ))

    data_headers = (
        ('Chat End Time', 'datetime'),
        'Chat ID',
        'Retained',
        'Show When Empty',
        'Anonymously Matched',
        'Anonymous Session UUID',
        'Anonymous Chat Reported',
        'Anonymous Chat Rated',
        'Anonymous Friending Started',
        'Sort Order',
    )
    return data_headers, data_list, source_path


@artifact_processor
def kik_local_account(context):
    source_path = _db_ending_with(unique_files(context), 'kikCoreDatabase.db')
    data_list = []
    for record in _query(source_path, 'CoreTable',
                         'SELECT username, core_id, is_active FROM CoreTable'):
        data_list.append((record[0], record[1], 'Yes' if record[2] else 'No'))

    data_headers = ('User Name', 'Core ID', 'Active')
    return data_headers, data_list, source_path


@artifact_processor
def kik_roster(context):
    files_found = unique_files(context)
    data_list = []
    sources = []

    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('userRosterEntries.db'):
            sources.append(file_found)
            for record in _query(file_found, 'UserRosterEntries',
                                 'SELECT bare_jid FROM UserRosterEntries ORDER BY bare_jid'):
                data_list.append(('', record[0], 'User roster',
                                  os.path.basename(file_found).split('.')[0]))
        elif file_found.endswith('contactProfileEntries.db'):
            sources.append(file_found)
            for record in _query(file_found, 'ContactProfileEntries',
                                 '''SELECT bare_jid, last_update_timestamp
                                    FROM ContactProfileEntries ORDER BY bare_jid'''):
                data_list.append((_ms(record[1]), record[0], 'Contact profile',
                                  os.path.basename(file_found).split('.')[0]))

    data_headers = (
        ('Profile Update Time', 'datetime'),
        'Bare JID',
        'Held In',
        'Database File Name Prefix',
    )
    return data_headers, data_list, '\n'.join(sources)
