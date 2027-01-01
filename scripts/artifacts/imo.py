__artifacts_v2__ = {
    "get_imo_account": {
        "name": "IMO - Account ID",
        "description": "Parses the account table (account ID and name) of the IMO accountdb.db.",
        "author": "@markmckinnon",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Database names the accountdb.db each row came from.",
        "paths": ('*/com.imo.android.imous/databases/accountdb.db*',
                  '*/com.imo.android.imoim/databases/accountdb.db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.imo.android.imous vc 2043 | 1 row",
        },
    },
    "get_imo_calls": {
        "name": "IMO - Calls",
        "description": "Parses IMO call records (call time, call kind, media, state, duration, name, buddy ID, group call, initiator and conversation ID) from the calls_only table of imofriends.db or imofriends_<number>.db.",
        "author": "@BrunoFischerGermany, @AlexisBrignoni, Claude",
        "creation_date": "2026-12-11",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("One row per calls_only row. In the decompiled code of one app version each row is "
                  "written from the call history the imo server returns: Name is the alias the server "
                  "gives, and the stored timestamp is the server's timestamp multiplied by 1000. The "
                  "writer of the older stores on the four public images was not read. Call Time reads "
                  "the stored value as nanoseconds since 1970, as the messages artifact does, cut to "
                  "whole seconds; the app's code treats the server value as microseconds. Call Time "
                  "(as stored) keeps the stored value.\n"
                  "Call Kind is chat_type as stored (incoming, outgoing or missed, audio or video "
                  "call). The app derives it from whether the account started the call, from the call's "
                  "media type and, for a call the account did not start, from the end reason, or for a "
                  "group call from the not answered mark. Media is call_type as stored (audio or "
                  "video).\n"
                  "State is reported as stored. The app derives it from the server's call data. For a "
                  "one-to-one call it follows the end reason, and an outgoing call whose end reason is "
                  "buddy_no_answered or initiator_calls_reach_limit is stored as out_answered, so "
                  "out_answered does not show that the other side answered. For a group call "
                  "in_missed is stored when the call is marked not answered, and an answered state "
                  "only when the duration is above 0.\n"
                  "Duration (as stored) is the server's call_duration value. Its unit is not "
                  "established.\n"
                  "Group Call is is_group as stored. Buddy ID is the buid. Initiator ID and "
                  "Initiator Name are the server's initiator fields.\n"
                  "On pixel7a_a14, pixel3_a11, pixel3_a12 and hickman_a13 the calls_only table "
                  "(com.imo.android.imous) has no duration, state, is_group, initiator or conv_id "
                  "column, so State, Duration (as stored), Group Call, Initiator ID, Initiator Name "
                  "and Conversation ID have no value on any row there. The newer columns were mapped "
                  "from a private sample; no sample data is recorded for them.\n"
                  "Database names the imofriends file each row came from. On pixel7a_a14, pixel3_a11, "
                  "pixel3_a12 and hickman_a13 it held one value on every row.\n"
                  "Not reported: call_timestamps, which keeps one time per buid (a later write for the "
                  "same buid replaces it); and call_out_history and call_intercept_record, which are "
                  "absent from the stores on pixel7a_a14, pixel3_a11, pixel3_a12 and hickman_a13."),
        "paths": ('*/com.imo.android.imous/databases/imofriends*.db*',
                  '*/com.imo.android.imoim/databases/imofriends*.db*'),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.imo.android.imous vc 2043 | 2 rows",
            "pixel3_a11": "Android 11 | com.imo.android.imous | 2 rows",
            "pixel3_a12": "Android 12 | com.imo.android.imous | 2 rows",
            "hickman_a13": "Android 13 | com.imo.android.imous | 2 rows",
        },
    },
    "get_imo_messages": {
        "name": "IMO - Messages",
        "description": "Parses IMO messages (timestamp, direction, From ID (on an Incoming row the stored author, or the buid when there is none), chat partner (its buid and the display name the friends table holds for it), message, To ID (on an Outgoing row the buid), read flag, attachment path and, where the extraction holds it, the file the app recorded under its cache folder) from the messages table of imofriends.db or imofriends_<number>.db. Rows are read from the messages table, with the delete and edit records the store keeps for a message, and the timestamp column is read as nanoseconds since 1970.",
        "author": "@markmckinnon, @BrunoFischerGermany, @AlexisBrignoni, Claude",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Direction is decoded from the messages table 'message_type' column. 0 is shown as "
                  "Outgoing and 1 as Incoming. In the decompiled code of com.imo.android.imous version "
                  "code 2043, the version on pixel7a_a14, the column is written as 0 for a message the "
                  "code names SENT and as 1 for one it names RECEIVED. The decompiled code of one "
                  "com.imo.android.imoim version uses the same names and values. Another value is "
                  "reported as stored.\n"
                  "pixel7a_a14 held 11 rows of each value and pixel3_a12 held 8 rows with 0 and 6 with "
                  "1. The published image creation log of pixel3_a12 lists a sent message or a sent "
                  "picture at the minute of each of its 8 rows with 0, with the stored times read in "
                  "UTC-5.\n"
                  "Message Read is message_read as stored. In the decompiled code the app writes 1 "
                  "there when it stores a message it sends, so on an Outgoing row it does not show that "
                  "the other side read it. In the conversation view the rows labelled Outgoing are "
                  "shown as the local user's. The view has no side for an unknown direction, so a row "
                  "whose Direction is blank or a stored number is drawn with the received ones. From ID "
                  "is blank on such a row, and LAVA shows its sender as Unknown.\n"
                  "Chat Partner holds the buid, the identifier of the other person or of the group "
                  "chat. Chat Partner Name is the display value the friends table holds for that buid, "
                  "and the buid itself where the friends table has no display for it (no row, an empty "
                  "display, or no readable friends table); it is the conversation view's "
                  "label. On an Incoming row From ID is the stored author where there is one and "
                  "otherwise the buid. On an Outgoing row To ID is the buid and From ID is blank; an "
                  "author stored on such a row is not reported. In the decompiled code an author is the "
                  "person's buid followed by ;imo, so the same person can appear in both forms. Author "
                  "was empty on every row of pixel7a_a14 and pixel3_a12. That it identifies the writer "
                  "of a received group message was seen on a private sample.\n"
                  "In the decompiled code of one com.imo.android.imoim version a query divides the "
                  "messages timestamp by 1000000000 and reads the result as Unix seconds. In "
                  "com.imo.android.imous version code 2043 the app sets the timestamp of a message it "
                  "sends to the device clock in milliseconds multiplied by 1000000. The app version on "
                  "pixel3_a12 was not read. Read as nanoseconds since 1970 its values fall on "
                  "2024-04-21 to 2024-04-22 on pixel7a_a14 and on 2021-11-23 to 2021-11-24 on "
                  "pixel3_a12, and every stored value on both was a whole number of milliseconds. The "
                  "Timestamp column is cut to whole seconds, and is blank when the stored value is "
                  "empty.\n"
                  "Message rows are read without a join to the friends table, so a message whose buid "
                  "has no row in the friends table is still reported. pixel7a_a14 and pixel3_a12 held "
                  "no such message. A query error is written to the run log.\n"
                  "Read from the com.imo.android.imous and com.imo.android.imoim packages, and from "
                  "imofriends.db or imofriends_<number>.db. The com.imo.android.imoim store was mapped "
                  "from a private sample; no sample data is recorded for it. With several such files "
                  "the rows of each are reported, and Database names the file each row came from. "
                  "Conversation Key joins the Database and the buid, so the conversation view keeps the "
                  "same buid in two databases apart.\n"
                  "Attachment is the attachment path the message's imdata records: original_path as "
                  "stored when the imdata holds one, otherwise local_path. On the four tested images "
                  "every original_path was a path under /storage/emulated/0, and on an Incoming row it "
                  "is not established which device that path was on; every imdata that held a "
                  "local_path also held an original_path, so Attachment showing a local_path was not "
                  "exercised. local_path is a file the app recorded under its own cache folder; on the "
                  "tested images it was a .webp where original_path named a .jpeg or .png, so it is not "
                  "a byte copy of the original. Attachment Media shows the local_path file when the "
                  "extraction holds it under the package's cache folder as a .webp, .jpg, .jpeg, .png, "
                  ".mp4 or .gif file, matched within the database's own store (its Android user, or its "
                  "rollback snapshot) by the package and the path below it, so a file from one store is "
                  "not shown for a message of another and a snapshot message is not served the live "
                  "file; when that store does not hold the file, Attachment Media is blank and no copy "
                  "from another store is substituted. A second Android user and a rollback snapshot "
                  "were not present on the tested images. On "
                  "pixel7a_a14, pixel3_a11, pixel3_a12 and hickman_a13 one row each had a cached .webp "
                  "on an Outgoing row, and no Incoming row carried a local_path. The file original_path "
                  "names is reported as a path only; the extraction is not searched for it. The cached "
                  "file was mapped from com.imo.android.imous; the com.imo.android.imoim store was not "
                  "exercised for it. A message whose imdata is not valid JSON keeps its row with "
                  "Attachment blank and a line in the run log; this did not occur on the tested "
                  "images.\n"
                  "Deletion Type comes from the message_delete_record table. A record is matched to a "
                  "message when its buid is the message's buid and its sender_delete_ts equals the "
                  "message's sender_timestamp_nano. The code is decoded as the app encodes it in its "
                  "decompiled code: -2 Removed, -1 None, 0 Revoke, 1 Auto delete, 2 Sync delete, 3 "
                  "Burnt; another value is reported as stored. With several records for one message "
                  "their types are listed in record order. The record holds no message text. In the "
                  "app's decompiled code sender_delete_ts is the value the app used to find the deleted "
                  "message: its sender_timestamp_nano, or on one path its timestamp. It is not the time "
                  "of deletion. Deletion Type is blank when no record names the message.\n"
                  "Edit Record Timestamp and Edit Record Status come from the message_replace_record "
                  "table, matched the same way by replace_sender_im_ts. In the app's decompiled code a "
                  "status 0 record is written with the timestamp field of the message that carried the "
                  "edit and with the new text. Whether that field is the time the edit was made is not "
                  "established. Edit Record Timestamp reads it as nanoseconds since 1970, cut to whole "
                  "seconds. A status 1 record is written with a timestamp of 0, so Edit Record "
                  "Timestamp is blank on it, before the account's own edit is sent, and is removed once "
                  "the send succeeds. The app's queries also exclude a status 2. With several records "
                  "for one message, the lowest status is shown. The record's text is the text after the "
                  "edit, so the earlier wording is not recovered, and it is not reported.\n"
                  "A delete or edit record that matches no message row is reported on a row of its own: "
                  "Row Source is record only, Timestamp is read from the record's sender_delete_ts or "
                  "replace_sender_im_ts, Chat Partner is the record's buid, Chat Partner Name resolves "
                  "that buid the same way as a message row, and the other message "
                  "columns are blank. A record only row has no direction. The conversation view draws "
                  "it with the received ones, which does not show who sent the message it names. "
                  "Neither pixel7a_a14 nor pixel3_a12 produced such a row. Row Source is messages on "
                  "every other row. A store whose messages table has no sender_timestamp_nano column "
                  "matches no record, so its records are all reported that way.\n"
                  "On pixel7a_a14, pixel3_a11, pixel3_a12 and hickman_a13 the store has neither record "
                  "table, so Deletion Type, Edit Record Timestamp and Edit Record Status have no value "
                  "on any row there, and Row Source held messages on every row. Delete and edit records "
                  "were mapped from a private sample; no sample data is recorded for them."),
        "paths": ('*/com.imo.android.imous/databases/imofriends*.db*',
                  '*/com.imo.android.imoim/databases/imofriends*.db*',
                  '*/com.imo.android.imo*/cache/*.webp',
                  '*/com.imo.android.imo*/cache/*.jpg',
                  '*/com.imo.android.imo*/cache/*.jpeg',
                  '*/com.imo.android.imo*/cache/*.png',
                  '*/com.imo.android.imo*/cache/*.mp4',
                  '*/com.imo.android.imo*/cache/*.gif'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.imo.android.imous vc 2043 | 22 rows",
            "pixel3_a12": "Android 12 | com.imo.android.imous | 14 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Chat Partner Name",
                "textColumn": "Last Message",
                "mediaColumn": "Attachment Media",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "From ID",
                "sentMessageStaticLabel": "Local User"
            }
        },
    },
    "get_imo_attachments": {
        "name": "IMO - Attachments",
        "description": "Reports the media files (.webp, .jpg, .jpeg, .png, .mp4 or .gif) held under the IMO cache folder of com.imo.android.imous or com.imo.android.imoim, one row per file, with the file shown in the media column. No message database is read, so a cached file no message points at (an orphan) still gets a row, and rows are produced when no message database can be read.",
        "author": "@azizrahaman",
        "creation_date": "2027-01-01",
        "last_update_date": "2027-01-01",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("One row per cached media file. The IMO Messages artifact shows a cached file "
                  "inline on the message whose imdata.local_path names it; this artifact covers "
                  "every such file on disk, including one no message points at, and does not "
                  "depend on a message database being present or readable. Which message, chat "
                  "or account a file belongs to is not reported: nothing here reads imdata, so a "
                  "row does not show who sent or received the file, or when.\n"
                  "Store names the Android user, or the rollback snapshot, the file sits in, as "
                  "the messages artifact resolves it. The same file under several storage "
                  "spellings of one store is reported once, from the spelling the messages "
                  "artifact would prefer; a second Android user and a rollback snapshot each "
                  "keep their own row, so a snapshot file is not merged with the live one.\n"
                  "The cache folder and the six extensions are the ones the messages artifact "
                  "matches local_path against; a cached file of another type, or in a subfolder "
                  "of cache, is not reported. On the tested images (pixel7a_a14, pixel3_a11, "
                  "pixel3_a12, hickman_a13) one row each of the messages artifact had a cached "
                  ".webp; this artifact has not been run against those images, and no sample "
                  "data is recorded for it. It was exercised only on made-up files in unit "
                  "tests, including an orphan with no database, both packages, two Android "
                  "users, a rollback snapshot and duplicate storage spellings."),
        "paths": ('*/com.imo.android.imo*/cache/*.webp',
                  '*/com.imo.android.imo*/cache/*.jpg',
                  '*/com.imo.android.imo*/cache/*.jpeg',
                  '*/com.imo.android.imo*/cache/*.png',
                  '*/com.imo.android.imo*/cache/*.mp4',
                  '*/com.imo.android.imo*/cache/*.gif'),
        "output_types": "standard",
        "artifact_icon": "image",
        "sample_data": {},
    }
}

import datetime
import json
import os
import re
import sqlite3

from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import canonical_path, store_user, unique_files

# imofriends.db (seen under com.imo.android.imous) or imofriends_<number>.db (seen under
# com.imo.android.imoim).
_IMOFRIENDS = re.compile(r'imofriends(?:_\d+)?\.db')

# The IMO package folder a path sits under (com.imo.android.imous or imoim).
_IMO_PACKAGE = re.compile(r'(com\.imo\.android\.imo\w+)')


def _imo_split(path):
    """(IMO package, path below the package) for a path that sits under one, else None."""
    rel = str(path).replace('\\', '/').lstrip('/')
    match = _IMO_PACKAGE.search(rel)
    if not match:
        return None
    below = rel[match.end():].lstrip('/')
    if not below:
        return None
    return match.group(1), below


def _imo_owner(rel):
    """The store a path belongs to: its Android user, or its rollback snapshot, or when
    neither resolves the folder above the IMO package, so two unresolved stores never merge."""
    owner = store_user(rel)
    if owner:
        return owner
    text = str(rel).replace('\\', '/').lstrip('/')
    match = _IMO_PACKAGE.search(text)
    return text[:match.start()].rstrip('/') if match else text


# message_delete_record.delete_type, decoded as the app encodes it (gpx.g() in the decompiled
# APK): REMOVED -2, NONE -1, REVOKE 0, AUTO_DELETE 1, SYNC_DELETE 2, BURNT 3.
_DELETE_TYPES = {-2: 'Removed', -1: 'None', 0: 'Revoke', 1: 'Auto delete', 2: 'Sync delete', 3: 'Burnt'}


def _columns(cursor, table, label):
    """The table's column names; empty when the table is absent. A read error is logged."""
    try:
        return {row[1] for row in cursor.execute(f'PRAGMA table_info("{table}")')}
    except sqlite3.Error as ex:
        logfunc(f'IMO: could not read the {table} columns of {label}: {type(ex).__name__}')
        return set()


def _ns_to_utc(value):
    """A stored nanosecond count as a UTC datetime cut to whole seconds; blank for 0 or empty."""
    if not isinstance(value, int) or value <= 0:
        return ''
    return datetime.datetime.fromtimestamp(value // 1000000000, datetime.timezone.utc)


def _friend_names(cursor, label):
    """{buid: display name} from the friends table; empty when it is absent or unreadable."""
    if not {'buid', 'display'} <= _columns(cursor, 'friends', label):
        return {}
    try:
        return {buid: name for buid, name in cursor.execute('SELECT buid, display FROM friends') if name}
    except sqlite3.Error as ex:
        logfunc(f'IMO: could not query friends in {label}: {type(ex).__name__}')
        return {}


def _records(cursor, context, file_name):
    """message_delete_record and message_replace_record keyed by (buid, sender time).

    Returns ({key: deletion type}, {key: (edit record timestamp, status)}). A table that is absent
    or unreadable gives nothing; a read error is written to the run log."""
    deletes, edits = {}, {}
    label = context.get_relative_path(file_name)
    if {'buid', 'sender_delete_ts', 'delete_type'} <= _columns(cursor, 'message_delete_record', label):
        try:
            found = {}
            for buid, sender_time, delete_type in cursor.execute(
                    'SELECT buid, sender_delete_ts, delete_type FROM message_delete_record ORDER BY _id'):
                found.setdefault((buid, sender_time), []).append(_DELETE_TYPES.get(delete_type, delete_type))
            # One message can carry several records with different types: all are listed.
            for key, types in found.items():
                deletes[key] = types[0] if len(types) == 1 else ', '.join(str(t) for t in types)
        except sqlite3.Error as ex:
            logfunc(f'IMO: could not query delete records in {context.get_relative_path(file_name)}: '
                    f'{type(ex).__name__}')
    if {'buid', 'timestamp', 'replace_sender_im_ts', 'replace_message_status'} <= _columns(
            cursor, 'message_replace_record', label):
        try:
            for buid, stamp, sender_time, status in cursor.execute(
                    'SELECT buid, timestamp, replace_sender_im_ts, replace_message_status '
                    'FROM message_replace_record ORDER BY replace_message_status DESC, _id'):
                # With several records for one message, the lowest status is kept.
                edits[(buid, sender_time)] = (_ns_to_utc(stamp), status)
        except sqlite3.Error as ex:
            logfunc(f'IMO: could not query edit records in {context.get_relative_path(file_name)}: '
                    f'{type(ex).__name__}')
    return deletes, edits


@artifact_processor
def get_imo_account(context):
    files_found = unique_files(context)
    data_list = []
    sources = []
    for file_found in files_found:
        file_name = str(file_found)
        if os.path.basename(file_name) == 'accountdb.db':
            sources.append(file_name)
            db = open_sqlite_db_readonly(file_name)
            if db is None:
                logfunc(f'IMO - Account ID: could not open {context.get_relative_path(file_name)}')
                continue
            cursor = db.cursor()
            try:
                cursor.execute('''
                     SELECT uid, name FROM account
                ''')
                all_rows = cursor.fetchall()
            except sqlite3.Error as ex:
                logfunc(f'IMO: could not query {context.get_relative_path(file_name)}: {type(ex).__name__}')
                all_rows = []

            for row in all_rows:
                data_list.append((row[0], row[1], context.get_relative_path(file_name)))
            db.close()

    data_headers = ('Account ID', 'Name', 'Database')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_imo_messages(context):
    files_found = unique_files(context)
    data_list = []
    sources = []
    # The app keeps its own copy of a sent attachment under its cache folder, named by
    # imdata.local_path. Index those files by (store, package, path below the package), the store
    # being the Android user or rollback snapshot the file sits in, so a file is matched only to a
    # message of the same store and package. The index is built from every staged copy, not the
    # deduplicated set, so a snapshot's own copy is kept and a snapshot message is not served the
    # live file. Within one store several storage spellings of a file can be present; keep the
    # one unique_files would prefer (the lowest canonical rank), so the picture comes from the
    # same copy the database does.
    media_index = {}
    for file_found in sorted(context.get_files_found(),
                             key=lambda f: canonical_path(context.get_relative_path(str(f)))[1]):
        file_name = str(file_found)
        if _IMOFRIENDS.fullmatch(os.path.basename(file_name)):
            continue
        rel = context.get_relative_path(file_name)
        split = _imo_split(rel)
        if split:
            package, below = split
            media_index.setdefault((_imo_owner(rel), package, below), file_name)
    for file_found in files_found:
        file_name = str(file_found)
        if _IMOFRIENDS.fullmatch(os.path.basename(file_name)):
            sources.append(file_name)
            db = open_sqlite_db_readonly(file_name)
            if db is None:
                logfunc(f'IMO - Messages: could not open {context.get_relative_path(file_name)}')
                continue
            cursor = db.cursor()
            # sender_timestamp_nano locates a message for its delete and edit records; older
            # stores lack it, and then no record is matched to a message row.
            have = _columns(cursor, 'messages', context.get_relative_path(file_name))
            sender_time = 'sender_timestamp_nano' if 'sender_timestamp_nano' in have else 'NULL'
            author = 'author' if 'author' in have else 'NULL'
            try:
                cursor.execute(f'''
                             SELECT messages.buid AS buid, imdata, last_message, timestamp/1000000000,
                                    case message_type when 0 then 'Outgoing' when 1 then 'Incoming' else message_type end message_type, message_read,
                                    {sender_time}, {author}
                               FROM messages
                ''')
                all_rows = cursor.fetchall()
            except sqlite3.Error as ex:
                logfunc(f'IMO: could not query {context.get_relative_path(file_name)}: {type(ex).__name__}')
                all_rows = []
            deletes, edits = _records(cursor, context, file_name)
            names = _friend_names(cursor, context.get_relative_path(file_name))
            matched_deletes, matched_edits = set(), set()
            # The attachment is resolved within the database's own store, so a snapshot message
            # takes the snapshot's cache and never the live file.
            db_owner = _imo_owner(context.get_relative_path(file_name))

            for row in all_rows:
                from_id = ''
                to_id = ''
                attachmentPath = ''
                attachment_media = ''
                if row[4] == "Incoming":
                    # In a group chat the buid is the group; author is who wrote the message.
                    from_id = row[7] or row[0]
                elif row[4] == "Outgoing":
                    to_id = row[0]
                if row[1] is not None:
                    try:
                        imdata_dict = json.loads(row[1])
                    except (TypeError, ValueError):
                        imdata_dict = None
                        logfunc(f'IMO - Messages: could not read imdata JSON in '
                                f'{context.get_relative_path(file_name)}')
                    if isinstance(imdata_dict, dict):
                        # original_path is the path the attachment was read from, often gone;
                        # local_path is the app's own cached copy, which is reported as media.
                        attachmentOriginalPath = imdata_dict.get('original_path')
                        attachmentLocalPath = imdata_dict.get('local_path')
                        attachmentPath = attachmentOriginalPath or attachmentLocalPath or ''
                        split = _imo_split(attachmentLocalPath) if attachmentLocalPath else None
                        staged = media_index.get((db_owner,) + split) if split else None
                        if staged:
                            attachment_media = check_in_media(
                                staged, os.path.basename(attachmentLocalPath)) or ''

                timestamp = ''
                if row[3] is not None:
                    timestamp = datetime.datetime.fromtimestamp(int(row[3]), datetime.timezone.utc)
                database = context.get_relative_path(file_name)
                key = (row[0], row[6]) if row[6] is not None else None
                deletion = deletes.get(key, '') if key else ''
                edit = edits.get(key) if key else None
                if deletion != '':
                    matched_deletes.add(key)
                if edit is not None:
                    matched_edits.add(key)
                edit_time, edit_status = edit if edit is not None else ('', '')
                data_list.append((timestamp, edit_time, row[4], from_id, names.get(row[0], row[0]), row[2],
                                  attachment_media, to_id, row[5], attachmentPath,
                                  row[0], f'{database}/{row[0]}', database,
                                  deletion, edit_status, 'messages'))
            database = context.get_relative_path(file_name)
            # A record whose message row is gone is still reported, on a row of its own.
            for key in sorted(set(deletes) | set(edits), key=str):
                if key in matched_deletes or key in matched_edits:
                    continue
                buid, sender_time = key
                edit_time, edit_status = edits.get(key, ('', ''))
                data_list.append((_ns_to_utc(sender_time), edit_time, '', '', names.get(buid, buid), '', '', '',
                                  '', '', buid, f'{database}/{buid}', database, deletes.get(key, ''),
                                  edit_status, 'record only'))
            db.close()

    data_headers = (
        ('Timestamp', 'datetime'),
        ('Edit Record Timestamp', 'datetime'),
        'Direction',
        'From ID',
        'Chat Partner Name',
        'Last Message',
        ('Attachment Media', 'media'),
        'To ID',
        'Message Read',
        'Attachment',
        'Chat Partner',
        'Conversation Key',
        'Database',
        'Deletion Type',
        'Edit Record Status',
        'Row Source',
    )
    return data_headers, data_list, '\n'.join(sources)


_CALL_COLUMNS = ('timestamp', 'chat_type', 'call_type', 'state', 'duration', 'name', 'buid',
                 'is_group', 'initiator_uid', 'initiator_nickname', 'conv_id')


@artifact_processor
def get_imo_calls(context):
    files_found = unique_files(context)
    data_list = []
    sources = []
    for file_found in files_found:
        file_name = str(file_found)
        if not _IMOFRIENDS.fullmatch(os.path.basename(file_name)):
            continue
        sources.append(file_name)
        db = open_sqlite_db_readonly(file_name)
        if db is None:
            logfunc(f'IMO - Calls: could not open {context.get_relative_path(file_name)}')
            continue
        cursor = db.cursor()
        have = _columns(cursor, 'calls_only', context.get_relative_path(file_name))
        if not have:
            db.close()
            continue
        # Older stores lack duration, state, initiator, group and conversation columns.
        select = ', '.join(c if c in have else 'NULL' for c in _CALL_COLUMNS)
        try:
            rows = cursor.execute(f'SELECT {select} FROM calls_only ORDER BY timestamp').fetchall()
        except sqlite3.Error as ex:
            logfunc(f'IMO: could not query calls in {context.get_relative_path(file_name)}: {type(ex).__name__}')
            rows = []
        database = context.get_relative_path(file_name)
        for (stamp, chat_type, call_type, state, duration, name, buid, is_group, initiator_uid,
             initiator_name, conv_id) in rows:
            values = (stamp, chat_type, call_type, state, duration, name, buid, is_group, initiator_uid,
                      initiator_name, conv_id)
            data_list.append((_ns_to_utc(stamp),) + tuple('' if v is None else v for v in values)
                             + (database,))
        db.close()

    data_headers = (
        ('Call Time', 'datetime'),
        'Call Time (as stored)',
        'Call Kind',
        'Media',
        'State',
        'Duration (as stored)',
        'Name',
        'Buddy ID',
        'Group Call',
        'Initiator ID',
        'Initiator Name',
        'Conversation ID',
        'Database',
    )
    return data_headers, data_list, '\n'.join(sources)


# The media types the app records under its cache folder, as matched by the messages artifact.
_CACHE_MEDIA = ('.webp', '.jpg', '.jpeg', '.png', '.mp4', '.gif')


@artifact_processor
def get_imo_attachments(context):
    data_list = []
    sources = []
    # One row per cached media file, orphans included; no database is read, so rows appear
    # even when no message database can be. Files are keyed by (store, package, path below
    # the package), as in the messages artifact's media index: several storage spellings of
    # one file in one store collapse to the preferred copy (lowest canonical rank), while a
    # second Android user and a rollback snapshot keep their own row.
    seen = {}
    for file_found in sorted(context.get_files_found(),
                             key=lambda f: canonical_path(context.get_relative_path(str(f)))[1]):
        file_name = str(file_found)
        rel = context.get_relative_path(file_name)
        split = _imo_split(rel)
        if not split:
            continue
        package, below = split
        if not below.startswith('cache/') or '/' in below[len('cache/'):]:
            continue
        if not below.lower().endswith(_CACHE_MEDIA):
            continue
        seen.setdefault((_imo_owner(rel), package, below), file_name)
    for (owner, package, below), file_name in sorted(seen.items()):
        sources.append(file_name)
        data_list.append((
            check_in_media(file_name, os.path.basename(below)) or '',
            os.path.basename(below),
            os.path.splitext(below)[1].lstrip('.').lower(),
            package,
            owner,
            below,
            context.get_relative_path(file_name),
        ))

    data_headers = (
        ('Attachment Media', 'media'),
        'File Name',
        'File Type',
        'Package',
        'Store',
        'Path Below Package',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)
