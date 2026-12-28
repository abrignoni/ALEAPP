# pylint: disable=W0718
__artifacts_v2__ = {
    "get_line": {
        "name": "Line - Contacts",
        "description": "Parses LINE contacts (user ID and name) from the LINE databases.",
        "author": "@markmckinnon, Claude",
        "creation_date": "2021-03-15",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("One row per row of the contacts table in each naver_line database and in each "
                  "contact database (databases/contact), with Database naming which one. From "
                  "naver_line, user_id is the m_id column and user_name the server_name column; from "
                  "contact, user_id is the mid column and user_name the profile_name column. All are "
                  "reported as stored. On samsung_a166u_a16_known_20261116, "
                  "samsung_a166u_a16_known_20261117 and pixel7a_a14 the contact database held 2 rows "
                  "each, and every mid there equals a chat_id in the chat table of the naver_line "
                  "beside it. On the two known-data images (LINE 26.17.1) naver_line has no contacts "
                  "table, and on pixel7a_a14 its contacts table is empty, so no tested image held "
                  "rows in both databases, and whether one "
                  "contact can appear in both is not checked here. The other columns of both contacts "
                  "tables are not reported: naver_line also holds name, custom_name and "
                  "addressbook_name columns, and contact holds overridden_name and "
                  "address_book_name.\n"
                  "The duplicate storage views of one database are collapsed first, and where "
                  "the extraction holds more than one database (a second Android user) every "
                  "one is read, with Android User carrying the user number taken from the "
                  "database's path; a database under data/data is reported as user 0. Every tested "
                  "image held LINE databases for one Android user only, so the two user case was "
                  "checked on a tree built by hand from the pixel3_a12 database, carrying a "
                  "second user whose copy had one contact removed: it returned five rows "
                  "under user 0 and four under user 10. "
                  "What puts a row in either contacts table is not established here. A row does not "
                  "show that messages were exchanged with that id, and a missing row does not show "
                  "they were not: on pixel7a_a14 the naver_line contacts table is empty while "
                  "chat_history holds 30 rows. On the three images with contact database rows, one "
                  "of the two rows has a mid equal to owner_mid in the chat table, so a row is not "
                  "established to be another person. Zero rows here is not evidence that the "
                  "account had no contacts."),
        "paths": ('*/jp.naver.line.android/databases/**',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "hickman_a13": "Android 13 | jp.naver.line.android vc 121200277 | 6 rows",
            "pixel3_a11": "Android 11 | jp.naver.line.android | 6 rows",
            "pixel3_a12": "Android 12 | jp.naver.line.android | 5 rows",
            "pixel7a_a14": "Android 14 | jp.naver.line.android vc 141220285 | 2 rows, contact database; "
                           "naver_line contacts table empty",
            "samsung_a166u_a16_known_20261116": "Android 16 | jp.naver.line.android 26.17.1 vc 261710173 | "
                                                "2 rows, contact database; no contacts table in naver_line",
            "samsung_a166u_a16_known_20261117": "Android 16 | jp.naver.line.android 26.17.1 vc 261710173 | "
                                                "2 rows, contact database; no contacts table in naver_line",
        },
    },
    "get_line_messages": {
        "name": "Line - Messages",
        "description": "LINE messages, with any picture the app kept shown on the message's own "
                       "row, plus time, direction, sender, group members on sent messages, "
                       "status and thread.",
        "author": "@markmckinnon",
        "creation_date": "2021-03-15",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Direction is read from the chat_history 'from_mid' and 'type' columns. A message row "
                  "whose from_mid is empty, or is the account's own id, is Outgoing, and one with "
                  "another id is Incoming. In the decompiled code of LINE vc 141220285, the version on "
                  "pixel7a_a14, a query named MyServerMessageIds (class S31.y$q) picks out the "
                  "account's own messages by a from_mid that is the account's id or NULL. The code of "
                  "the other LINE versions was not read. The account's own id is taken from the chat_id "
                  "of a type 33 row, which that code names CREATE_MEMO_CHAT (class T31.c, as are the "
                  "other message types). On pixel3_a12, pixel7a_a14 and "
                  "samsung_a166u_a16_known_20261116 the chat table row with that id holds the same id "
                  "in owner_mid. On pixel7a_a14 the contact database profile name for it is the display "
                  "name in the image creation log. On samsung_a166u_a16_known_20261116 the Keep Memo "
                  "note the known-data record logs is in that chat. Where a database has no type 33 row "
                  "the account's own id is not known, and a row with that id in from_mid would read "
                  "Incoming. No row on pixel3_a12, pixel7a_a14 or samsung_a166u_a16_known_20261116 has "
                  "that id in from_mid, so that branch was run on a made-up database only.\n"
                  "On pixel7a_a14 and pixel3_a12 the published image creation logs list the text "
                  "messages with an empty from_mid as sent and those with an id as received, for the "
                  "rows the logs cover; the logs do not cover every row.\n"
                  "Message rows are those with type 1, 5, 8 or 17, which the code names MESSAGE, "
                  "STICKER, POSTNOTIFICATION and E2EE_UNDECRYPTED and groups as normal messages. It "
                  "puts type 4, VOIP, in that group too. The code also defines an end of group call "
                  "notice of that type, and the code that writes such notices sets no from_mid. Whether "
                  "LINE writes that notice was not established, so Direction is blank on type 4 rows. "
                  "Every other type also has a blank Direction. For some of them, such as a member "
                  "joining or a message being unsent, that code can store the row without a from_mid "
                  "whoever acted.\n"
                  "Status is the chat_history 'status' column with the name in that code (class "
                  "l51.a$b) and the stored number in parentheses: 2 and 5 Sending, 8 Requested, 1, 3 "
                  "and 7 Fixed, 4 and 6 Failed; another value is reported as stored, without a name. It "
                  "describes the state of the message and not its direction. What Fixed covers was not "
                  "established. On pixel3_a12, pixel7a_a14 and samsung_a166u_a16_known_20261116 every "
                  "row held 3.\n"
                  "In the conversation view the Outgoing rows are shown as the local user's and every "
                  "other row as received, including the rows with a blank Direction.\n"
                  "Thread ID is the row's own chat_history.chat_id on every row. To ID is filled only "
                  "for Outgoing rows whose chat id has rows in the membership table, and it holds that "
                  "table's m_id values for the chat id. On every other row it is blank; a chat id is "
                  "not reported as a recipient. Whether the member list includes the account itself was "
                  "not established. The membership table was empty on pixel3_a12, pixel7a_a14 and "
                  "samsung_a166u_a16_known_20261116, so To ID was run on a made-up database only.\n"
                  "Messages are reported even when the contacts and membership tables are empty; on a "
                  "tested Android 14 image both were empty while chat_history held rows, and the "
                  "previous inner join dropped every message. On samsung_a166u_a16_known_20261116 (LINE "
                  "26.17.1) naver_line has no contacts table, and the query that named it failed and "
                  "reported no messages; the contacts branch of the chat-id lookup is now left out "
                  "where the table is absent. That image then reported its 23 chat_history rows in 2 "
                  "threads, including the Keep Memo note the known-data record logs at 15:50:45 UTC "
                  "(created_time stored 15:50:42 UTC); every row held status 3.\n"
                  "Attachment shows the file the app kept for that message, on the message's own row. "
                  "The link is one the app recorded rather than a match on size or time: the app writes "
                  "the file to files/chats/<chat id>/messages/<message id>, so the folder is the row's "
                  "chat_id and the file name is the row's id. Every one of the seven attachment files "
                  "across the tested images sat under the chat_id its row names and was named for that "
                  "row's id.\n"
                  "Those files are not in the app's private storage. On both tested images that carry "
                  "them they sit in the user's external storage, under "
                  "Android/data/jp.naver.line.android/files/chats, while the database sits in the app's "
                  "private storage, so an extraction that collected one and not the other will show "
                  "messages with no picture or files with no message.\n"
                  "A full file and a .thumb sibling can both exist. The full file is the one shown; the "
                  "thumbnail is shown only when the full file is absent, and Attachment File names "
                  "which of the two was used, so a row reading .thumb is a row whose full sized file "
                  "was not in the extraction. That case is real: on the tested Android 12 image one row "
                  "had a thumbnail and no full file.\n"
                  "Attachment Format is read from the file's leading bytes rather than from its name, "
                  "because these files carry no extension. All seven files across the tested images "
                  "were JPEG. A file whose bytes match no known signature is reported by name and "
                  "format so the examiner knows it exists, and is not rendered.\n"
                  "Because the two live in different places, a file is paired with a message on the "
                  "Android user both belong to, read from the path: data/data is user 0, and "
                  "data/user/<n>, data_mirror, data/media/<n> and storage/emulated/<n> name their own. "
                  "Where no user can be read from a path, nothing is paired with it and a line is "
                  "logged, because a wrong picture on a message is worse than no picture.\n"
                  "The app keeps a separate database per Android user and every one of them is read, "
                  "with Android User carrying the one each row came from, rather than only the last "
                  "database the extraction happened to offer. The duplicate storage views of one file "
                  "are collapsed first, so a database is not read once per view. Every tested image "
                  "held one Android user, so the two user case was checked on a tree built by hand from "
                  "one of them, carrying a second user whose chat folder held files of the same names "
                  "with different content: the rows doubled to twenty six under each user, a message "
                  "altered in the added copy appeared only against that user, and each row resolved to "
                  "the file in its own user's storage. Before every database was read, the same tree "
                  "returned one user's twenty six rows and none of the other's.\n"
                  "Attachment Type and Local URI are reported as stored. The code of LINE vc 141220285 "
                  "names the Attachment Type values seen here (class G71.z3): 0 NONE, 1 IMAGE, 2 VIDEO, "
                  "4 HTML, 15 LOCATION, 16 POSTNOTIFICATION and 17 RICH. The values seen on the tested "
                  "images were 0, 1, 2, 4, 15, 16 and 17; the four rows that resolved to a file all "
                  "carried type 1. Rows with a type of 6, which that code names CALL, are excluded "
                  "here, and calls are reported by the Line - Call Logs artifact from call_history. "
                  "Every row with message type 4 on the tested images had attachment type 6, so no such "
                  "row is reported from them. Local URI held a value on one row of one tested image, a "
                  "content:// MediaStore reference to a video, and was null on every other row; it is "
                  "reported as stored and is not resolved to a file here."),
        "paths": ('*/jp.naver.line.android/databases/**',
                  '*/jp.naver.line.android/files/chats/*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "pixel3_a11": "Android 11 | jp.naver.line.android | 12 rows",
            "pixel3_a12": "Android 12 | jp.naver.line.android | 26 rows",
            "pixel7a_a14": "Android 14 | jp.naver.line.android vc 141220285 | 26 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | jp.naver.line.android 26.17.1 vc 261710173 | 23 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread ID",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Start Time",
                "senderColumn": "From ID",
                "sentMessageStaticLabel": "Local User",
                "mediaColumn": "Attachment"
            }
        },
    },
    "get_line_calls": {
        "name": "Line - Call Logs",
        "description": "Parses LINE call logs (start and end time, participant IDs, direction and call type) from the LINE databases.",
        "author": "@markmckinnon",
        "creation_date": "2021-03-15",
        "last_update_date": "2026-11-16",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Direction is decoded from the last character of the call_history 'call_type' "
                  "column, O read as Outgoing and I as Incoming, and Call Type from the "
                  "'voip_type' letter, V read as Video, A as Audio and G as a group call whose "
                  "media type is then read from voip_gc_media_type. Those mappings predate this "
                  "work and no source for them was found; every other value is reported as "
                  "stored.\n"
                  "On the tested images call_type ended in O or I on all twelve rows, six of "
                  "each, and voip_type held only A or V, six of each, so those four readings "
                  "are the ones the data exercises and the G branch is code present and "
                  "unexercised.\n"
                  "To ID is filled only for rows recognized as outgoing, and it is read "
                  "from the membership table, so it names the members of a group call and "
                  "is empty for a one to one call. On the tested images direction did "
                  "resolve, two Incoming and two Outgoing on each, and To ID was empty on "
                  "all twelve rows because every tested call was one to one and the "
                  "membership table was empty.\n"
                  "Calls are read from each call_history database that has a naver_line "
                  "database in the same folder, because the query reads the contacts and "
                  "membership tables from it; a call_history with none beside it is not "
                  "read and a line is logged. The duplicate storage views of one database "
                  "are collapsed first, and where the extraction holds more than one (a "
                  "second Android user) every one is read, with Android User carrying the "
                  "user number taken from the database's path. Every tested image held one "
                  "Android user, so the two user case was checked on a tree built by hand from the "
                  "pixel3_a12 databases, carrying a second user whose copy had one call "
                  "removed: it returned four rows under user 0 and three under user 10, "
                  "where the code before this change returned four rows from one "
                  "database. "
                  "Where the naver_line database has no contacts table (seen on "
                  "samsung_a166u_a16_known_20261116, LINE 26.17.1) the contacts branch of the "
                  "lookup is left out rather than failing the query. On that image the query then "
                  "ran without error against a call_history table that held no rows, so the path is "
                  "exercised for the query and not for any call row. "
                  "Calls are reported even when the contacts and membership tables are empty; "
                  "on a tested Android 14 image both were empty while call_history held rows, "
                  "and the previous inner join dropped every call."),
        "paths": ('*/jp.naver.line.android/databases/**',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "pixel3_a11": "Android 11 | jp.naver.line.android | 4 rows",
            "pixel3_a12": "Android 12 | jp.naver.line.android | 4 rows",
            "pixel7a_a14": "Android 14 | jp.naver.line.android vc 141220285 | 4 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | jp.naver.line.android 26.17.1 vc 261710173 | "
                                                "0 rows, call_history table empty",
        },
    }
}

import datetime
import os
import re

from scripts import filetype
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (artifact_processor, attach_sqlite_db_readonly, check_in_media,
                               logfunc, open_sqlite_db_readonly)


# chat_history.type of the rows that are messages, from LINE's own grouping: MESSAGE, STICKER,
# POSTNOTIFICATION and E2EE_UNDECRYPTED. VOIP (4) is in that group too and gets no side, because the
# app also defines an end of group call notice of that type, written with no sender if at all.
# Every other type gets no side either; most are notices about the chat.
_MESSAGE_TYPES = (1, 5, 8, 17)
_MEMO_CHAT_TYPE = 33
_STATUS = {2: 'Sending', 5: 'Sending', 8: 'Requested', 1: 'Fixed', 3: 'Fixed', 7: 'Fixed',
           4: 'Failed', 6: 'Failed'}


def _status(value):
    return f'{_STATUS[value]} ({value})' if value in _STATUS else value


def _direction(message_type, from_mid, own_ids):
    """Outgoing for a message with no sender or the account's own id, '' for any type not in
    _MESSAGE_TYPES."""
    if message_type not in _MESSAGE_TYPES:
        return ''
    return 'Outgoing' if not from_mid or from_mid in own_ids else 'Incoming'


def _sec_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value), datetime.timezone.utc)
    return ''


# The app writes a message's attachment to files/chats/<chat id>/messages/<message id>, with a
# ".thumb" sibling for the thumbnail, so the file itself carries the link the app recorded.
_CHATS = '/jp.naver.line.android/files/chats/'
# The database sits in the app's private storage and the chat files in the user's external
# storage, so the two share no directory and are paired on the Android user instead. Ordered
# with the views that name a user first; data/data is user 0 by definition.
_USER_VIEWS = (
    re.compile(r'(?:^|/)data/user/(\d+)/jp\.naver\.line\.android/'),
    re.compile(r'(?:^|/)data/user_de/(\d+)/jp\.naver\.line\.android/'),
    re.compile(r'(?:^|/)data_mirror/data_[cd]e/[^/]+/(\d+)/jp\.naver\.line\.android/'),
    re.compile(r'(?:^|/)data/media/(\d+)/Android/data/jp\.naver\.line\.android/'),
    re.compile(r'(?:^|/)storage/emulated/(\d+)/Android/data/jp\.naver\.line\.android/'),
)
_USER_ZERO = re.compile(r'(?:^|/)data/data/jp\.naver\.line\.android/')


def _android_user(path):
    """The Android user a Line file belongs to, or '' when the path does not name one."""
    path = str(path).replace('\\', '/')
    for pattern in _USER_VIEWS:
        match = pattern.search(path)
        if match:
            return match.group(1)
    return '0' if _USER_ZERO.search(path) else ''


def _attachment_files(files_found, user):
    """{(chat id, message id): {'full': path, 'thumb': path}} for one Android user.

    Only files belonging to the same Android user as the database are paired, so a second
    user's copy of the app cannot supply a picture for this one's message. When the user
    cannot be read from a path nothing is paired with it, because a wrong picture on a
    message is worse than no picture.
    """
    found = {}
    for file_found in files_found:
        path = str(file_found).replace('\\', '/')
        if _CHATS not in path or os.path.isdir(path):
            continue
        if not user or _android_user(path) != user:
            continue
        parts = path.split(_CHATS, 1)[1].split('/')
        if len(parts) < 3 or parts[1] != 'messages':
            continue
        chat_id, name = parts[0], parts[-1]
        kind = 'thumb' if name.endswith('.thumb') else 'full'
        message_id = name[:-len('.thumb')] if kind == 'thumb' else name
        found.setdefault((chat_id, message_id), {})[kind] = file_found
    return found


def _attachment(pair):
    """(media reference, file name shown, format) for the best file of a message.

    The full sized file is preferred and the thumbnail is used only when it is absent, so a
    row naming a ".thumb" file is one whose full sized file was not in the extraction. The
    format is read from the leading bytes rather than from the name, because these files
    carry no extension, and a file whose bytes match no known signature is reported by name
    and not rendered.
    """
    path = pair.get('full') or pair.get('thumb')
    if not path:
        return '', '', ''
    name = os.path.basename(str(path).replace('\\', '/'))
    try:
        kind = filetype.guess(str(path))
    except Exception as ex:                      # pylint: disable=broad-except
        logfunc(f'Line: could not read {name}: {ex}')
        kind = None
    if not kind:
        return '', name, 'unrecognised'
    reference = check_in_media(str(path), name, force_type=kind.mime,
                               force_extension=kind.extension)
    return reference or '', name, kind.mime


def _contacts_union(cursor, schema=''):
    """The contacts branch of the chat-id lookup, or '' where the database has no contacts table.

    naver_line from LINE 26.17.1 (samsung_a166u_a16_known_20261116) has no contacts table, and a query that
    names it fails as a whole, which reported no messages from a chat_history of 23 rows.
    """
    prefix = f'{schema}.' if schema else ''
    rows = cursor.execute(f"SELECT 1 FROM {prefix}sqlite_master WHERE type='table' AND name='contacts'").fetchall()
    return f'UNION SELECT m_id, NULL FROM {prefix}contacts' if rows else ''


def _message_dbs(files_found):
    """Every naver_line the extraction carries, one per Android user after the views collapse.

    The app keeps a separate database per Android user, so taking one of them drops the
    other user's messages with no error.
    """
    found = []
    for file_found in files_found:
        path = str(file_found)
        if path.lower().endswith('naver_line') and path not in found:
            found.append(path)
    return found


def _call_dbs(files_found):
    """(call_history, the naver_line beside it or '') for every call_history found.

    The two databases of one Android user sit in the same databases folder, so the pair is
    made on the folder and one user's calls are never read against another user's tables.
    """
    beside = {os.path.dirname(path.replace('\\', '/')): path
              for path in _message_dbs(files_found)}
    found = []
    for file_found in files_found:
        path = str(file_found)
        if path.lower().endswith('call_history') and path not in [pair[0] for pair in found]:
            found.append((path, beside.get(os.path.dirname(path.replace('\\', '/')), '')))
    return found


def _contact_dbs(files_found):
    """Every contact database (databases/contact) the extraction carries, one per Android user
    after the views collapse. LINE 26.17.1 has no contacts table in naver_line and keeps one in
    databases/contact; an earlier build (vc 141220285) has both, with naver_line's empty."""
    found = []
    for file_found in files_found:
        path = str(file_found)
        if (path.replace('\\', '/').endswith('/jp.naver.line.android/databases/contact')
                and path not in found):
            found.append(path)
    return found


def _contacts_rows(context, db_path, query):
    """The rows of the contacts table of one database, or [] with a plain log line where the
    database holds no contacts table."""
    db = open_sqlite_db_readonly(db_path)
    if db is None:
        return []
    try:
        cursor = db.cursor()
        if not cursor.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' "
                              "AND name = 'contacts'").fetchall():
            logfunc(f'Line - Contacts: {context.get_relative_path(db_path)} holds no contacts '
                    'table, so no contacts were read from it')
            return []
        return cursor.execute(query).fetchall()
    except Exception as e:
        logfunc(f'Line - Contacts: could not read {context.get_relative_path(db_path)}: {e}')
        return []
    finally:
        db.close()


@artifact_processor
def get_line(context):
    # One naver_line and one contact database per Android user survive the collapse of the
    # storage views, and every one is read.
    files_found = unique_files(context)
    data_list = []
    read = []
    sources = ([(path, 'naver_line', 'SELECT m_id, server_name FROM contacts')
                for path in _message_dbs(files_found)]
               + [(path, 'contact', 'SELECT mid, profile_name FROM contacts')
                  for path in _contact_dbs(files_found)])
    for db_path, database, query in sources:
        user = _android_user(db_path)
        rows = _contacts_rows(context, db_path, query)
        if rows:
            read.append(db_path)
        for row in rows:
            data_list.append((row[0], row[1], database, user))

    data_headers = ('user_id', 'user_name', 'Database', 'Android User')
    return data_headers, data_list, '\n'.join(read)


@artifact_processor
def get_line_messages(context):
    # The duplicate storage views of one file are collapsed first, so a database is not read
    # once per view. What survives is one database per Android user, and every one is read.
    files_found = unique_files(context)
    data_list = []
    read = []
    for msg_db in _message_dbs(files_found):
        user = _android_user(msg_db)
        if not user:
            logfunc('Line: the Android user could not be read from the database path, '
                    'so no attachment is paired with a message')
        attachments = _attachment_files(files_found, user)
        db = open_sqlite_db_readonly(msg_db)
        cursor = db.cursor()
        try:
            # LEFT JOIN from chat_history: newer app versions leave the contacts
            # and membership tables empty while chat_history still holds rows,
            # and an inner join against that empty contact book dropped every
            # message. COALESCE keeps the chat id for rows with no match, and
            # guards the type filter against a NULL attachement_type.
            contacts_union = _contacts_union(cursor)
            cursor.execute(f'''
                SELECT COALESCE(contact_book_w_groups.id, messages.chat_id),
                       contact_book_w_groups.members, messages.from_mid,
                       messages.content, messages.created_time/1000, messages.attachement_type,
                       messages.attachement_local_uri,
                       messages.status, messages.id, messages.chat_id, messages.type
                FROM   chat_history AS messages
                       LEFT JOIN (SELECT id, Group_concat(M.m_id) AS members
                                  FROM   membership AS M GROUP BY id
                                  {contacts_union}) AS contact_book_w_groups
                              ON messages.chat_id = contact_book_w_groups.id
                WHERE  COALESCE(messages.attachement_type, -1) != 6
            ''')
            all_rows = cursor.fetchall()
        except Exception as e:
            logfunc(str(e))
            all_rows = []
        db.close()
        if all_rows:
            read.append(msg_db)

        # The memo chat is the account's chat with itself, so its id is the account's own.
        own_ids = {row[9] for row in all_rows if row[10] == _MEMO_CHAT_TYPE}
        for row in all_rows:
            direction = _direction(row[10], row[2], own_ids)
            # Thread ID is the row's own chat_id on every row. To ID is the membership
            # table's member list for that chat id and nothing else: a chat id is not
            # reported as a recipient.
            thread_id = row[9]
            to_id = row[1] if direction == "Outgoing" else None
            # The pairing is on the row's own chat_id and id, which is where the app wrote the
            # file, not on the chat the join resolved, so an unmatched contact cannot move it.
            media, media_name, media_format = _attachment(
                attachments.get((str(row[9]), str(row[8])), {}))
            created_time = _sec_to_utc(row[4])
            data_list.append((created_time, direction, row[2], row[3], media, media_name,
                              media_format, row[5], row[6], to_id, _status(row[7]),
                              thread_id, user))

    data_headers = (('Start Time', 'datetime'), 'Direction', 'From ID', 'Message',
                    ('Attachment', 'media'), 'Attachment File', 'Attachment Format',
                    'Attachment Type (as stored)', 'Local URI (as stored)', 'To ID', 'Status', 'Thread ID',
                    'Android User')
    return data_headers, data_list, '\n'.join(read)


@artifact_processor
def get_line_calls(context):
    # One call_history per Android user survives the collapse of the storage views, and
    # every one is read, against the naver_line in the same folder.
    files_found = unique_files(context)
    data_list = []
    read = []
    for call_db, msg_db in _call_dbs(files_found):
        if not msg_db:
            logfunc('Line: no naver_line database beside a call_history database, '
                    'so its calls are not read')
            continue
        user = _android_user(call_db)
        db = open_sqlite_db_readonly(call_db)
        cursor = db.cursor()
        cursor.execute(attach_sqlite_db_readonly(msg_db, 'naver_line'))
        try:
            contacts_union = _contacts_union(cursor, 'naver_line')
            cursor.execute(f'''
                SELECT case Substr(calls.call_type, -1) when "O" then "Outgoing" when "I" then "Incoming" else Substr(calls.call_type, -1) end AS direction,
                       calls.start_time/1000 AS start_time, calls.end_time/1000 AS end_time,
                       case when Substr(calls.call_type, -1) = "O" then contact_book_w_groups.members else null end AS group_members,
                       calls.caller_mid,
                       case calls.voip_type when "V" then "Video" when "A" then "Audio" when "G" then calls.voip_gc_media_type else calls.voip_type end AS call_type
                FROM   call_history AS calls
                       LEFT JOIN (SELECT id, Group_concat(M.m_id) AS members
                                  FROM   membership AS M GROUP BY id
                                  {contacts_union}) AS contact_book_w_groups
                              ON calls.caller_mid = contact_book_w_groups.id
            ''')
            all_rows = cursor.fetchall()
        except Exception as e:
            logfunc(str(e))
            all_rows = []
        db.close()
        if all_rows:
            read.append(call_db)

        for row in all_rows:
            data_list.append((_sec_to_utc(row[1]), _sec_to_utc(row[2]), row[3], row[4], row[0], row[5], user))

    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), 'To ID', 'From ID', 'Direction', 'Call Type',
                    'Android User')
    return data_headers, data_list, '\n'.join(read)
