__artifacts_v2__ = {
    "get_imo_account": {
        "name": "IMO - Account ID",
        "description": "Parses the local IMO account (account ID and name) from the IMO accountdb.db.",
        "author": "@markmckinnon",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-11-27",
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
        "description": "Parses IMO messages (timestamp, direction, chat partner, message, From ID and To ID (the buid value, placed by direction), read status and attachment path) from the messages table of imofriends.db or imofriends_<number>.db. Rows are read from the messages table, with the delete and edit records the store keeps for a message, and the timestamp column is read as nanoseconds since 1970.",
        "author": "@markmckinnon, @BrunoFischerGermany, @AlexisBrignoni, Claude",
        "creation_date": "2021-03-11",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Direction is decoded from the messages table 'message_type' column. "
                  "Direction is mapped from message_type values 1 Incoming and 2 Outgoing; that "
                  "mapping is not sourced from the app. Unrecognized "
                  "values are reported as stored, so rows the mapping does not cover are not "
                  "labelled as sent or received.\n"
                  "In the conversation view only rows labelled Outgoing are attributed to the "
                  "device owner; a row whose direction value is blank or unrecognized is not "
                  "attributed to the owner.\n"
                  "From ID and To ID are filled only when the direction is recognized, and both "
                  "repeat the buid; Chat Partner holds the buid on every row. The messages table "
                  "also has an author column, which this artifact does not read; in test data from "
                  "a com.imo.android.imoim install it differed from buid on 9 of 31 rows labelled "
                  "Incoming.\n"
                  "On pixel7a_a14 (22 rows) and pixel3_a12 (14 rows) message_type held only 0 and 1 "
                  "(11 and 11, 8 and 6), so the rows holding 0 show 0 in Direction and no row was "
                  "labelled Outgoing; what 0 means is not established.\n"
                  "In the decompiled code of one app version a query divides the messages timestamp "
                  "by 1000000000 and reads the result as Unix seconds; the older stores on the public "
                  "images were not sourced. Read as nanoseconds "
                  "since 1970 its values fall on 2024-04-21 to 2024-04-22 on pixel7a_a14 and on "
                  "2021-11-23 to 2021-11-24 on pixel3_a12, and every stored value on both was a "
                  "whole number of milliseconds; in test data from a com.imo.android.imoim install "
                  "18 of 50 values were not. The Timestamp column is cut to whole seconds, and "
                  "is blank when the stored value is empty.\n"
                  "Message rows are read without a join to the friends table, so a message whose buid has no row "
                  "in the friends table is still reported. pixel7a_a14 and pixel3_a12 held no such "
                  "message; test data from a com.imo.android.imoim install held 2, and both were "
                  "reported. A query error is written to the run log.\n"
                  "Read from the com.imo.android.imous and com.imo.android.imoim packages, and from "
                  "imofriends.db or imofriends_<number>.db. In test data from a com.imo.android.imoim "
                  "install the messages table held the six columns this artifact reads, and the file "
                  "was named imofriends_<number>.db. With several such files the rows of each are "
                  "reported, and Database names the file each row came from. Conversation Key joins the "
                  "Database and the buid, so the conversation view keeps the same buid in two "
                  "databases apart.\n"
                  "Deletion Type comes from the message_delete_record table. A record is matched to a "
                  "message when its buid is the message's buid and its sender_delete_ts equals the "
                  "message's sender_timestamp_nano. The code is decoded as the app encodes it in its "
                  "decompiled code: -2 Removed, -1 None, 0 Revoke, 1 Auto delete, 2 Sync delete, 3 "
                  "Burnt; another value is reported as stored. With several records for one message "
                  "their types are listed in record order. The record holds no message text. In the "
                  "app's decompiled code sender_delete_ts is the value the app used to find the "
                  "deleted message: its sender_timestamp_nano, or on one path its timestamp. It is not "
                  "the time of deletion. Deletion Type is blank when no record names the message.\n"
                  "Edit Record Timestamp and Edit Record Status come from the message_replace_record "
                  "table, matched the same way by replace_sender_im_ts. In the app's decompiled code a "
                  "status 0 record is written with the timestamp field of the message that carried the "
                  "edit and with the new text. Whether that field is the time the edit was made is not "
                  "established. Edit Record Timestamp reads it as nanoseconds since 1970, cut to whole "
                  "seconds. A status 1 record is written with a timestamp of 0, so Edit Record "
                  "Timestamp is blank on it, before the account's own edit is sent, and is removed "
                  "once the send succeeds. The app's queries also exclude a status 2. With several "
                  "records for one message, the lowest status is shown. The record's text is the "
                  "text after the edit, so the earlier wording is not recovered, and it is not "
                  "reported.\n"
                  "A delete or edit record that matches no message row is reported on a row of its "
                  "own: Row Source is record only, Timestamp is read from the record's sender_delete_ts "
                  "or replace_sender_im_ts, and the message columns are blank. A record only row has "
                  "no direction, so the conversation view does not show who sent the message it "
                  "names. No image run produced such a row. Row Source is messages on every other "
                  "row. A store "
                  "whose messages table has no sender_timestamp_nano column matches no record, so "
                  "its records are all reported that way.\n"
                  "On pixel7a_a14, pixel3_a11, pixel3_a12 and hickman_a13 the store has neither record table, so Deletion "
                  "Type, Edit Record Timestamp and Edit Record Status have no value on any row there, "
                  "and Row Source held messages on every row. Delete and edit records were mapped "
                  "from a private sample; no sample data is recorded for them."),
        "paths": ('*/com.imo.android.imous/databases/imofriends*.db*',
                  '*/com.imo.android.imoim/databases/imofriends*.db*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.imo.android.imous vc 2043 | 22 rows",
            "pixel3_a12": "Android 12 | com.imo.android.imous | 14 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Chat Partner",
                "textColumn": "Last Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Chat Partner",
                "sentMessageStaticLabel": "Local User"
            }
        },
    }
}

import datetime
import json
import os
import re
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import unique_files

# imofriends.db (seen under com.imo.android.imous) or imofriends_<number>.db (seen under
# com.imo.android.imoim).
_IMOFRIENDS = re.compile(r'imofriends(?:_\d+)?\.db')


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
            has_sender_time = 'sender_timestamp_nano' in _columns(
                cursor, 'messages', context.get_relative_path(file_name))
            sender_time = 'sender_timestamp_nano' if has_sender_time else 'NULL'
            try:
                cursor.execute(f'''
                             SELECT messages.buid AS buid, imdata, last_message, timestamp/1000000000,
                                    case message_type when 1 then "Incoming" when 2 then "Outgoing" else message_type end message_type, message_read,
                                    {sender_time}
                               FROM messages
                ''')
                all_rows = cursor.fetchall()
            except sqlite3.Error as ex:
                logfunc(f'IMO: could not query {context.get_relative_path(file_name)}: {type(ex).__name__}')
                all_rows = []
            deletes, edits = _records(cursor, context, file_name)
            matched_deletes, matched_edits = set(), set()

            for row in all_rows:
                from_id = ''
                to_id = ''
                attachmentPath = ''
                if row[4] == "Incoming":
                    from_id = row[0]
                elif row[4] == "Outgoing":
                    to_id = row[0]
                if row[1] is not None:
                    imdata_dict = json.loads(row[1])

                    # set to none if the key doesn't exist in the dict
                    attachmentOriginalPath = imdata_dict.get('original_path', None)
                    attachmentLocalPath = imdata_dict.get('local_path', None)
                    if attachmentOriginalPath:
                        attachmentPath = attachmentOriginalPath
                    else:
                        attachmentPath = attachmentLocalPath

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
                data_list.append((timestamp, edit_time, row[4], row[0], row[2], from_id, to_id, row[5],
                                  attachmentPath, f'{database}/{row[0]}', database,
                                  deletion, edit_status, 'messages'))
            database = context.get_relative_path(file_name)
            # A record whose message row is gone is still reported, on a row of its own.
            for key in sorted(set(deletes) | set(edits), key=str):
                if key in matched_deletes or key in matched_edits:
                    continue
                buid, sender_time = key
                edit_time, edit_status = edits.get(key, ('', ''))
                data_list.append((_ns_to_utc(sender_time), edit_time, '', buid, '', '', '', '', '',
                                  f'{database}/{buid}', database, deletes.get(key, ''),
                                  edit_status, 'record only'))
            db.close()

    data_headers = (
        ('Timestamp', 'datetime'),
        ('Edit Record Timestamp', 'datetime'),
        'Direction',
        'Chat Partner',
        'Last Message',
        'From ID',
        'To ID',
        'Message Read',
        'Attachment',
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
