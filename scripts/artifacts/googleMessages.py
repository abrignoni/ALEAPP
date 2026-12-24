__artifacts_v2__ = {
    "get_googleMessages": {
        "name": "GoogleMessages",
        "description": "Message parts from the Google Messages bugle_db: one row per part (text or attachment) with its message's sender and conversation.",
        "author": "Josh Hickman (josh@thebinaryhick.blog)",
        "creation_date": "2021-01-30",
        "last_update_date": "2026-12-24",
        "requirements": "None",
        "category": "Messaging",
        "notes": ("Android User is the user whose storage held the row, read from the bugle_db path. "
                  "The artifact reads the bugle_db of each Android user the extraction holds, and each "
                  "row shows the user whose store it was read from. On russell_a14 the column took the "
                  "values 0 (212 rows) and 10 (193 rows) and on russell_pixel6a_a13 0 (19 rows) and 10 "
                  "(17 rows); the rows with 10 were read from the bugle_db under data/user/10. The two "
                  "stores can hold the same message: on russell_a14 133 of the 193 user 10 rows had the "
                  "same Message Timestamp and Message as a user 0 row, and on russell_pixel6a_a13 11 of "
                  "17. Those rows are reported once per store. Android User does not show which person "
                  "sent or read a message. On every other image run with rows the only bugle_db was user "
                  "0's and Android User held 0 on every row. A row from an Android rollback snapshot names "
                  "the snapshot it sits in; no image run held a bugle_db snapshot, so that wording is from "
                  "the path-reading code and was not exercised. When an extraction holds copies of one "
                  "bugle_db that read differently, each is read and a row they share is reported once; on "
                  "the images run one copy per user was read, so this was not exercised here.\n"
                  "Conversation Key is the Android user and the Conversation ID joined by a colon. The "
                  "conversation view groups on it so one user's thread stays apart from another user's "
                  "thread that carries the same per-database Conversation ID: on russell_a14 53 of the 82 "
                  "Conversation IDs were held by both users, so grouping on Conversation ID alone would "
                  "have merged those threads.\n"
                  "Direction comes from the sending participant's sub_id. AOSP treats -2 as the "
                  "marker for a participant other than the device's own, so a sender whose sub_id "
                  "is anything else is the self participant and the message is outgoing. A row "
                  "whose sub_id is NULL is left blank rather than assigned a direction, because a "
                  "NULL comparison is neither true nor false and would otherwise fall through to "
                  "Incoming.\n"
                  "Reference: AOSP Messaging, 'ParticipantData (OTHER_THAN_SELF_SUB_ID = -2, "
                  "isSelf())', https://android.googlesource.com/platform/packages/apps/Messaging/"
                  "+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/datamodel/data/ParticipantData.java#54 "
                  "(the rule is taken from the AOSP Messaging source; the Google Messages build is "
                  "not open source)""\n"
                  "Read and Seen are messages.read and messages.seen of the part's message, as stored, so a "
                  "message with several parts repeats them on each row. A bugle_db without one of these columns "
                  "shows it blank. AOSP Messaging uses a database of the same name with these columns; its comment "
                  "on seen is 'When the message has been seen by a user in a notification', and its comment on read "
                  "says the message has been read. There, dismissing the notification marks messages seen, in every "
                  "conversation when the notification names none.\n"
                  "References: AOSP Messaging, 'DatabaseHelper (MessageColumns SEEN and READ)', "
                  "https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/datamodel/DatabaseHelper.java#230; "
                  "'NotificationReceiver (ACTION_RESET_NOTIFICATIONS)', "
                  "https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/receiver/NotificationReceiver.java#41; "
                  "'MarkAsSeenAction', "
                  "https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/datamodel/action/MarkAsSeenAction.java#76\n"
                  "Tested with known data on emu_a15_messages_seen_known_20261206 (Android 15 emulator, Google "
                  "Messages versionCode 242498063, three texts sent to it, each step done with power key, swipe "
                  "and tap input sent over adb): Seen stayed 0 when the screen was woken to the lock screen and when the "
                  "notification shade was opened. One swipe of the Messages notification, which listed both "
                  "texts, set Seen to 1 on two texts in two different conversations, so Seen 1 does not show which message a person saw. "
                  "Read became 1 only on the text whose notification was tapped, which opened its conversation, "
                  "and Seen became 1 on it too; whether opening a conversation sets Seen without the notification "
                  "was not separated. Each incoming text also had a second messages row with message_status 206 "
                  "and no parts; this artifact lists parts, so that row is not shown, and the code of Google Messages "
                  "versionCode 311755063, a later version than the one tested here, calls 206 "
                  "MESSAGE_STATUS_TOMBSTONE_ONE_ON_ONE_SMS_CREATED. Other Google Messages versions and real phones were not tested. On russell_a14, 71 "
                  "incoming rows had Read 0, 70 of them with Seen 1 and 1 with Seen 0.\n"
                  "Direction says which side a message belongs to, not that it was sent. Message Status is "
                  "messages.message_status, with the stored code in parentheses, and shows an Outgoing row that is "
                  "a draft, failed, or is waiting for its scheduled time. A code without a name here is shown alone. "
                  "Among Outgoing rows, russell_a14 and russell_pixel6a_a13 each had one draft, and anne_a15 had "
                  "one failed message, shown as four rows because it has four parts. "
                  "Codes 1 to 9 and 100 to 107 have the same names in AOSP Messaging and in Google Messages "
                  "versionCode 311755063; the others come from "
                  "that build's code only, so another version could use them differently. On "
                  "emu_a15_messages_scheduled_known_20261222 the message with status 16 (Outgoing Scheduled) had as "
                  "Message Timestamp the time it was scheduled, not the time it was due; see the Google Messages - Scheduled Messages artifact.\n"
                  "Reference: AOSP Messaging, 'MessageData (BUGLE_STATUS constants)', "
                  "https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/datamodel/data/MessageData.java#120\n"
                  "Web ID is messages.web_id. In the code of Google Messages versionCode "
                  "311755063 (base.apk sha256 0fa7f925829d030ef2f7d74141cea5367a816070f9b35dc872e28ff331fed435), "
                  "SendMessageDelegate, which handles a send requested by a linked device such as Messages for web, "
                  "stores an ID from that request there; who assigns "
                  "the ID was not established. Other code copies an existing value onto another message row. This was read from the code only: no image checked held "
                  "a value, and no linked device was tested. A blank value does not show that the message was "
                  "typed on the phone."),
        "paths": ('*/com.google.android.apps.messaging/databases/bugle_db*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.messaging vc 289151900 | 94 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.messaging vc 311755063 | 81 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.messaging vc 289151063 | 243 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.messaging vc 238308063 | 1123 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.messaging vc 292971900 | 45 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.messaging vc 293261063 | 40 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.messaging vc 161637900 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.messaging vc 186597063 | 36 rows across 2 Android users (0: 19, 10: 17)",
            "russell_a14": "Android 14 | com.google.android.apps.messaging vc 242498063 | 405 rows across 2 Android users (0: 212, 10: 193)",
            "hickman_a13": "Android 13 | com.google.android.apps.messaging | 123 rows",
            "emu_a15_messages_seen_known_20261206": "Android 15 | com.google.android.apps.messaging vc 242498063 (known data) | 3 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.messaging vc 259818063 | 21 rows",
            "emu_a15_messages_scheduled_known_20261222": "Android 15 | com.google.android.apps.messaging vc 311755063 (known data) | 3 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Other Participant/Conversation Name",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Timestamp",
                "senderColumn": "Message Sender"
            }
        },
    },
    "googleMessagesScheduled": {
        "name": "Google Messages - Scheduled Messages",
        "description": "Messages scheduled to be sent later, from the scheduled_send table of the Google Messages bugle_db: the time each was due, when it was scheduled, and its text. In testing a record was removed once its message went out.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "None",
        "category": "Messaging",
        "notes": ("One row per scheduled_send record, with the text and part types of its message. Scheduled Time is "
                  "scheduled_time and Created is creation_time. Status is scheduled_send.status with the stored "
                  "code in parentheses; the names Scheduled (0) and Sending (1) come from the code of Google "
                  "Messages versionCode 311755063 (ScheduledSendTable), and the one record seen in data had 0.\n"
                  "Tested with known data on emu_a15_messages_scheduled_known_20261222 (Android 15 emulator, that "
                  "same version, no Google account): one text scheduled and left waiting gave this row. A second "
                  "text was scheduled and went out by itself at its time; its scheduled_send record and its "
                  "original messages row were then gone, and a new messages row held the text with the time it "
                  "was sent. So in this test the scheduled message that had gone out was not listed here, and in GoogleMessages "
                  "its row had the same Message Status as a text sent at once. An empty result does not show that "
                  "scheduling was never used. "
                  "When an extraction holds copies of one bugle_db that differ, each is read "
                  "and a row they share is reported once. Android User also names the rollback snapshot when a row "
                  "comes from the copy Android keeps from before an app update. "
                  "Scheduled attachments, group conversations and other versions were not tested."),
        "paths": ('*/com.google.android.apps.messaging/databases/bugle_db*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.messaging vc 289151900 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.messaging vc 311755063 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.messaging vc 289151063 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.messaging vc 238308063 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.messaging vc 292971900 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.messaging vc 293261063 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.messaging vc 161637900 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.messaging vc 186597063 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.apps.messaging vc 242498063 | 0 rows",
            "emu_a15_messages_seen_known_20261206": "Android 15 | com.google.android.apps.messaging vc 242498063 (known data) | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.messaging vc 259818063 | 0 rows",
            "emu_a15_messages_scheduled_known_20261222": "Android 15 | com.google.android.apps.messaging vc 311755063 (known data) | 1 row",
        },
    },
    "googleMessagesPairedDevices": {
        "name": "Google Messages - Paired Devices",
        "description": "Browsers and other devices linked to Google Messages, such as Messages for web, from the desktop table of the bugle_db.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "None",
        "category": "Messaging",
        "notes": ("One row per desktop record. No image checked held a record and no device was paired in testing, so "
                  "the columns were read from the code of Google Messages versionCode 311755063 (base.apk sha256 "
                  "0fa7f925829d030ef2f7d74141cea5367a816070f9b35dc872e28ff331fed435) and are not confirmed with data. "
                  "In that code a record is written when a device is paired, and Record Created is the phone's clock "
                  "at that write; one pairing path also deletes and writes records again, so it may not be the first "
                  "pairing. Last Connection is last_connection_time. A stored "
                  "time of 0, the table's default, is left blank. Browser, Device Type and Pairing Type show the "
                  "names that code gives the stored codes, with the code in parentheses. Anonymous (0), Web (0) "
                  "and Unknown (0) are also the defaults, so they can mean that nothing was recorded. Active and Persistent are the "
                  "stored 0 or 1. Google Account is gaia_email. Client Info is the client_info text.\n"
                  "That code removes records (deleteScannedDesktop, removeStaleDesktops), so an empty table does not "
                  "show that no device was ever paired. The table also holds an encryption key and an HMAC key for "
                  "each device; they are not reported.\n"
                  "When an extraction holds copies of one bugle_db that differ, each is read "
                  "and a row they share is reported once. Android User also names the rollback snapshot when a row "
                  "comes from the copy Android keeps from before an app update."),
        "paths": ('*/com.google.android.apps.messaging/databases/bugle_db*',),
        "output_types": "standard",
        "artifact_icon": "monitor",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.messaging vc 289151900 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.messaging vc 311755063 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.messaging vc 289151063 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.messaging vc 238308063 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.messaging vc 292971900 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.messaging vc 293261063 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.messaging vc 161637900 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.messaging vc 186597063 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.apps.messaging vc 242498063 | 0 rows",
            "emu_a15_messages_seen_known_20261206": "Android 15 | com.google.android.apps.messaging vc 242498063 (known data) | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.messaging vc 259818063 | 0 rows",
            "emu_a15_messages_scheduled_known_20261222": "Android 15 | com.google.android.apps.messaging vc 311755063 (known data) | 0 rows",
        },
    }
}

import datetime
import re
import sqlite3

from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records,
                               logfunc, null_absent_columns)
from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files

# AOSP Messaging MessageData names 1 to 9 and 100 to 107. The rest are the names in the
# code of Google Messages versionCode 311755063.
MESSAGE_STATUS = {
    1: 'Outgoing Complete', 2: 'Outgoing Delivered', 3: 'Outgoing Draft', 4: 'Outgoing Yet To Send',
    5: 'Outgoing Sending', 6: 'Outgoing Resending', 7: 'Outgoing Awaiting Retry', 8: 'Outgoing Failed',
    9: 'Outgoing Failed Emergency Number', 10: 'Outgoing Send After Processing', 11: 'Outgoing Displayed',
    12: 'Outgoing Canceled', 13: 'Outgoing Failed Too Large', 14: 'Outgoing Not Delivered Yet',
    15: 'Outgoing Revocation Pending', 16: 'Outgoing Scheduled', 17: 'Outgoing Failed Recipient Lost RCS',
    18: 'Outgoing Failed No Retry No Fallback', 19: 'Outgoing Failed Recipient Did Not Decrypt',
    20: 'Outgoing Validating', 21: 'Outgoing Failed Recipient Lost Encryption',
    22: 'Outgoing Failed Recipient Did Not Decrypt No More Retry', 23: 'Outgoing Deleted',
    24: 'Outgoing Failed Recipient Negative Delivery', 26: 'Outgoing Restricted',
    27: 'Outgoing Failed To Encrypt',
    100: 'Incoming Complete', 101: 'Incoming Yet To Manual Download', 102: 'Incoming Retrying Manual Download',
    103: 'Incoming Manual Downloading', 104: 'Incoming Retrying Auto Download', 105: 'Incoming Auto Downloading',
    106: 'Incoming Download Failed', 107: 'Incoming Expired Or Not Available', 108: 'Incoming Delivered',
    109: 'Incoming Displayed', 110: 'Incoming Download Canceled', 111: 'Incoming Download Failed Too Large',
    112: 'Incoming Download Failed SIM Has No Data', 115: 'Incoming Awaiting Auto Download',
    116: 'Incoming Unknown Content Type', 117: 'Incoming Deleted', 118: 'Incoming Download Restricted',
}
SCHEDULED_STATUS = {0: 'Scheduled', 1: 'Sending'}
BROWSER = {0: 'Unknown', 1: 'Other', 2: 'Chrome', 3: 'Firefox', 4: 'Safari', 5: 'Opera', 6: 'IE', 7: 'Edge'}
DEVICE_TYPE = {0: 'Web', 1: 'Satellite', 2: 'PWA'}
PAIRING_TYPE = {0: 'Anonymous', 1: 'GAIA'}


def _label(names, code):
    if code is None:
        return ''
    return f'{names[code]} ({code})' if code in names else str(code)


def _utc(milliseconds):
    if not milliseconds:
        return ''
    return datetime.datetime.fromtimestamp(int(milliseconds) / 1000, datetime.timezone.utc)


def _store_user(relative_path):
    """The Android user of a bugle_db path, naming the rollback snapshot it sits in, if any."""
    snapshot = re.search(r'misc_[cd]e/(\d+)/rollback/(\d+)/', relative_path.replace('\\', '/'))
    if snapshot:
        return f'{snapshot[1]} (rollback snapshot {snapshot[2]})'
    return android_user(relative_path)


def _read(context, file_found, query):
    """The query's rows, up to the point where a damaged database stops being readable."""
    records = []
    try:
        for record in get_sqlite_db_records(file_found, null_absent_columns(file_found, query)):
            records.append(record)
    except sqlite3.DatabaseError as error:
        logfunc(f'{context.get_relative_path(file_found)} could not be read past {len(records)} row(s): {error}')
    return records


def _table_rows(context, table, query, build_row):
    """(rows, source paths) from the table in every bugle_db, reading copies of one store that differ."""
    source_paths = [str(path) for path in unique_files(context, keep_differing_views=True)
                    if str(path).endswith('bugle_db')]
    file_rows = []
    for file_found in source_paths:
        relative_path = context.get_relative_path(file_found)
        if not does_table_exist_in_db(file_found, table):
            logfunc(f'No readable {table} table in {relative_path}')
            continue
        user = _store_user(relative_path)
        file_rows.append((file_found, [build_row(record) + (user,) for record in _read(context, file_found, query)]))
    return union_view_rows(context, file_rows), '\n'.join(source_paths)


@artifact_processor
def get_googleMessages(context):
    # Older bugle_db generations lack file_size_bytes and local_cache_path on parts
    # (community report, PR #638/#633); absent columns are read as NULL so the query
    # works across generations.
    query = '''
        SELECT
        parts.timestamp,
        parts.content_type AS "Message Type",
        conversations.name AS "Other Participant/Conversation Name",
        participants.display_destination AS "Message Sender",
        parts.text AS "Message",
        CASE
        WHEN parts.file_size_bytes=-1 THEN "N/A"
        ELSE parts.file_size_bytes
        END AS "Attachment Byte Size",
        parts.local_cache_path AS "Attachment Location",
        parts.conversation_id AS "Conversation ID",
        CASE
        WHEN participants.sub_id IS NULL THEN ''
        WHEN participants.sub_id != -2 THEN 'Outgoing'
        ELSE 'Incoming'
        END AS "Direction",
        messages.read AS "Read",
        messages.seen AS "Seen",
        messages.message_status AS "Message Status",
        messages.web_id AS "Web ID"
        FROM
        parts
        JOIN messages ON messages._id=parts.message_id
        JOIN participants ON participants._id=messages.sender_id
        JOIN conversations ON conversations._id=parts.conversation_id
        ORDER BY parts.timestamp ASC, parts.rowid, messages.rowid, participants.rowid, conversations.rowid
        '''

    source_paths = [str(path) for path in unique_files(context, keep_differing_views=True)
                    if str(path).endswith('bugle_db')]
    file_rows = []
    for file_found in source_paths:
        relative_path = context.get_relative_path(file_found)
        if not does_table_exist_in_db(file_found, 'parts'):
            logfunc(f'No readable parts table in {relative_path}')
            continue
        user = _store_user(relative_path)
        rows = []
        for record in _read(context, file_found, query):
            timestamp = _utc(record[0])
            conversation_id = record[7]
            rows.append((timestamp, record[8], record[3], record[2], record[4],
                         _label(MESSAGE_STATUS, record[11]), record[9], record[10],
                         record[1], record[5], record[6], record[12],
                         f'{user}:{conversation_id}', conversation_id, user))
        file_rows.append((file_found, rows))

    data_list = union_view_rows(context, file_rows)
    data_headers = (('Message Timestamp', 'datetime'), 'Direction', ('Message Sender', 'phonenumber'),
                    'Other Participant/Conversation Name', 'Message', 'Message Status', 'Read', 'Seen',
                    'Message Type', 'Attachment Byte Size', 'Attachment Location', 'Web ID',
                    'Conversation Key', 'Conversation ID', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)


def _scheduled_row(record):
    scheduled, created, status, conversation, body, types, message_id, conversation_id = record
    return (_utc(scheduled), _utc(created), _label(SCHEDULED_STATUS, status), conversation, body, types,
            message_id, conversation_id)


@artifact_processor
def googleMessagesScheduled(context):
    data_list, source_path = _table_rows(context, 'scheduled_send', '''
        SELECT
        scheduled_send.scheduled_time AS scheduled,
        scheduled_send.creation_time AS created,
        scheduled_send.status AS status,
        conversations.name AS conversation,
        (SELECT group_concat(text, char(10)) FROM
            (SELECT parts.text AS text FROM parts WHERE parts.message_id = scheduled_send.message_id ORDER BY parts._id)
        ) AS body,
        (SELECT group_concat(content_type, ', ') FROM
            (SELECT parts.content_type AS content_type FROM parts WHERE parts.message_id = scheduled_send.message_id ORDER BY parts._id)
        ) AS types,
        scheduled_send.message_id AS message_id,
        scheduled_send.conversation_id AS conversation_id
        FROM scheduled_send
        LEFT JOIN conversations ON conversations._id = scheduled_send.conversation_id
        ORDER BY scheduled_send.scheduled_time, scheduled_send._id
        ''', _scheduled_row)

    data_headers = (('Scheduled Time', 'datetime'), ('Created', 'datetime'), 'Status', 'Conversation Name', 'Message',
                    'Message Type', 'Message ID', 'Conversation ID', 'Android User')
    return data_headers, data_list, source_path


def _paired_device_row(record):
    (last_connection, created, browser, os_name, os_version, device_type, pairing_type, account, active,
     persistent, client_info, desktop_id) = record
    return (_utc(last_connection), _utc(created), _label(BROWSER, browser), os_name, os_version,
            _label(DEVICE_TYPE, device_type), _label(PAIRING_TYPE, pairing_type), account, active, persistent,
            (client_info or b'').decode('utf-8', 'backslashreplace'), desktop_id)


@artifact_processor
def googleMessagesPairedDevices(context):
    data_list, source_path = _table_rows(context, 'desktop', '''
        SELECT
        desktop.last_connection_time AS last_connection,
        desktop.creation_time AS created,
        desktop.browser_type AS browser,
        desktop.operating_system AS os,
        desktop.operating_system_version AS os_version,
        desktop.desktop_type AS device_type,
        desktop.pairing_type AS pairing_type,
        desktop.gaia_email AS account,
        desktop.is_active AS active,
        desktop.is_persistent AS persistent,
        CAST(desktop.client_info AS BLOB) AS client_info,
        desktop.desktop_id AS desktop_id
        FROM desktop
        ORDER BY desktop.last_connection_time, desktop._id
        ''', _paired_device_row)

    data_headers = (('Last Connection', 'datetime'), ('Record Created', 'datetime'),
                    'Browser', 'Operating System', 'OS Version', 'Device Type', 'Pairing Type', 'Google Account',
                    'Active', 'Persistent', 'Client Info', 'Device ID', 'Android User')
    return data_headers, data_list, source_path
