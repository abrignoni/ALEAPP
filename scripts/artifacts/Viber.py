__artifacts_v2__ = {
    "get_Viber": {
        "name": "Viber - Call Logs",
        "description": "Parses Viber call logs (start time, phone number, direction, a computed "
                       "end time and the stored call type value) from the calls table of viber_data.",
        "author": "@markmckinnon",
        "creation_date": "2020-12-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Call Direction is decoded from the calls table 'type' column. Direction/status value "
                  "mappings are not vendor-documented and the evidence for them is not recorded here; "
                  "unrecognized values are reported as stored, so a value the mapping does not cover (a "
                  "missed, rejected or unanswered call, for example) appears as the stored number "
                  "rather than as a direction.\n"
                  "Call End Time is not a stored column: it is computed as start time plus the duration "
                  "column, which is treated as whole seconds; the unit of duration is not documented.\n"
                  "Viber Call Type (as stored) carries the calls table 'viber_call_type' column as the "
                  "stored number. No source for the meaning of its values was found, so no label is "
                  "applied; the stored values were 1 and 4 on the 7 call rows of hc_pixel8pro_a16 and "
                  "pixel7a_a14.\n"
                  "Each Android user's viber_data is read. Android User is the user number taken from "
                  "the database's path (data/data is user 0). It is blank when the path names no user. "
                  "A copy of the database kept from before an app update is not read when the same "
                  "user's live database is present. The run log names the copy when it differs from the "
                  "live database; one that reads the same is left out without a log line. "
                  "hc_pixel8pro_a16, pixel7a_a14 and sharon_a14 hold no such copy, so this was "
                  "exercised only in the unit test. A second user can hold a second account: "
                  "abrignoni/ALEAPP#443 reports a phone with Viber set up twice. Android User held 0 on "
                  "every row of hc_pixel8pro_a16 and pixel7a_a14. Reading a second user's calls was "
                  "exercised only in the unit test: sharon_a14, the second user of a constructed "
                  "two-user tree, holds none."),
        "paths": ('*/com.viber.voip/databases/*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.viber.voip vc 1281010 | 2 rows",
            "pixel7a_a14": "Android 14 | com.viber.voip vc 1231070 | 5 rows",
            "sharon_a14": "Android 14 | com.viber.voip vc 1233020 | 0 rows",
        },
    },
    "get_Viber_contacts": {
        "name": "Viber - Contacts",
        "description": "Parses Viber contacts (display name and phone number) from the Viber databases.",
        "author": "@markmckinnon",
        "creation_date": "2020-12-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Each Android user's viber_data is read. Android User is the user number taken from "
                  "the database's path (data/data is user 0). It is blank when the path names no user. "
                  "A copy of the database kept from before an app update is not read when the same "
                  "user's live database is present. The run log names the copy when it differs from the "
                  "live database; one that reads the same is left out without a log line. "
                  "hc_pixel8pro_a16, pixel7a_a14 and sharon_a14 hold no such copy, so this was "
                  "exercised only in the unit test. A second user can hold a second account: "
                  "abrignoni/ALEAPP#443 reports a phone with Viber set up twice. Android User held 0 on "
                  "every row of hc_pixel8pro_a16, pixel7a_a14 and sharon_a14. On a constructed tree "
                  "with pixel7a_a14's Viber as user 0 and sharon_a14's as user 95, each user gave the "
                  "rows of its own image."),
        "paths": ('*/com.viber.voip/databases/*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.viber.voip vc 1281010 | 2 rows",
            "pixel7a_a14": "Android 14 | com.viber.voip vc 1231070 | 14 rows",
            "sharon_a14": "Android 14 | com.viber.voip vc 1233020 | 23 rows",
        },
    },
    "get_Viber_messages": {
        "name": "Viber - Messages",
        "description": "Parses Viber messages (date, sender and recipients, thread, content, direction, unread flag and attachments) from the Viber databases.",
        "author": "@markmckinnon",
        "creation_date": "2020-12-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Direction is decoded from the messages table 'send_type' column. From Phone Number "
                  "is the number of the participant the message row names, and Recipients lists the "
                  "numbers of the other participant rows of the same conversation; it is not a stored "
                  "recipient list. Every row of the messages table is reported: From Phone Number is "
                  "blank when the message's participant row is not found in its conversation, and "
                  "Recipients is blank when the conversation has no other participant row. Neither case "
                  "occurred on hc_pixel8pro_a16 (17 messages), pixel7a_a14 (34) or sharon_a14 (5051). "
                  "Direction/status value mappings are not vendor-documented and the evidence for them "
                  "is not recorded here; unrecognized values are reported as stored.\n"
                  "In the conversation view only rows labelled Outgoing are shown as sent by the "
                  "account of that row's database; a row whose direction value is blank or unrecognized "
                  "is not.\n"
                  "Unread carries the messages table 'unread' column as stored; it is not a read flag.\n"
                  "Each Android user's viber_messages is read. Android User is the user number taken "
                  "from the database's path (data/data is user 0). It is blank when the path names no "
                  "user. Conversation Key is the Android User, a colon and the Thread ID, so two users' "
                  "threads with the same number stay apart in the conversation view. When Android User "
                  "is blank it is the Thread ID alone. A copy of the database kept from before an app "
                  "update is not read when the same user's live database is present. The run log names "
                  "the copy when it differs from the live database; one that reads the same is left out "
                  "without a log line. hc_pixel8pro_a16, pixel7a_a14 and sharon_a14 hold no such copy, "
                  "so this was exercised only in the unit test. A second user can hold a second "
                  "account: abrignoni/ALEAPP#443 reports a phone with Viber set up twice. Android User "
                  "held 0 on every row of hc_pixel8pro_a16, pixel7a_a14 and sharon_a14. On a "
                  "constructed tree with pixel7a_a14's Viber as user 0 and sharon_a14's as user 95, "
                  "each user gave the rows of its own image."),
        "paths": ('*/com.viber.voip/databases/*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.viber.voip vc 1281010 | 17 rows",
            "pixel7a_a14": "Android 14 | com.viber.voip vc 1231070 | 34 rows",
            "sharon_a14": "Android 14 | com.viber.voip vc 1233020 | 5051 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Message Date",
                "senderColumn": "From Phone Number"
            }
        },
    },
    "get_Viber_additional": {
        "name": "Viber - Additional",
        "description": "Hidden chat PIN hash from the kvdata table of viber_prefs, and the 4 "
                       "digit PIN this parser finds by trying each one against that hash (SHA-256 "
                       "of the PIN followed by a fixed string whose source is not cited); 'Not "
                       "recovered' when none matches",
        "author": "@markmckinnon",
        "creation_date": "2020-12-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Each Android user's viber_prefs is read. Android User is the user number taken from "
                  "the database's path (data/data is user 0). It is blank when the path names no user. "
                  "A copy of the database kept from before an app update is not read when the same "
                  "user's live database is present. The run log names the copy when it differs from the "
                  "live database; one that reads the same is left out without a log line. "
                  "hc_pixel8pro_a16, pixel7a_a14 and sharon_a14 hold no such copy, so this was "
                  "exercised only in the unit test. A second user can hold a second account: "
                  "abrignoni/ALEAPP#443 reports a phone with Viber set up twice. hc_pixel8pro_a16, "
                  "pixel7a_a14 and sharon_a14 hold no hidden chat PIN row, so PIN recovery and reading "
                  "a second user's viber_prefs ran only in the unit test."),
        "paths": ('*/com.viber.voip/databases/*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "lock",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.viber.voip vc 1281010 | 0 rows",
            "pixel7a_a14": "Android 14 | com.viber.voip vc 1231070 | 0 rows",
            "sharon_a14": "Android 14 | com.viber.voip vc 1233020 | 0 rows",
        },
    }
}

import datetime
import sqlite3
from hashlib import sha256

from scripts.artifacts.storagePathViews import canonical_path, snapshot_key, user_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


def _each_user(context, name, reader):
    """Rows of the Viber database called name, one database per Android user, with the user at the end.

    A second user (Samsung's Dual Messenger, a work profile, a Secure Folder) holds its own copy of the
    app, and taking the first match left the other accounts out. The name is compared in full:
    viberpay_data and viber_unicode_emoji_data also end in "_data".
    """
    stores, copies = [], []
    for path, user in user_files(context, name):
        live_key = snapshot_key(context.get_relative_path(path))
        (stores if live_key is None else copies).append((path, user, live_key))
    live = {canonical_path(context.get_relative_path(path))[0] for path, _user, _key in stores}
    for path, _user, live_key in copies:
        if live_key in live:
            logfunc(f'Viber: a {name} copy from before an app update was not read because the live database was read. Copy: '
                    f'{context.get_relative_path(path)}')
        else:
            stores.append((path, live_key.split('\x00')[1].partition(':')[2], live_key))
    data_list, sources = [], []
    for path, user, _key in stores:
        db = open_sqlite_db_readonly(path)
        if db is None:
            logfunc(f'Viber: {name} could not be opened: {context.get_relative_path(path)}')
            continue
        sources.append(path)
        try:
            data_list.extend(tuple(row) + (user,) for row in reader(db.cursor()))
        except (sqlite3.Error, TypeError, ValueError, OverflowError, OSError) as ex:
            logfunc(f'Viber: {name} not fully read from {context.get_relative_path(path)}: {ex}')
        finally:
            db.close()
    return data_list, '\n'.join(sources)


def _calls(cursor):
    for r in cursor.execute('''
            SELECT date, canonized_number,
            case type when 1 then "Incoming" when 2 then "Outgoing" else type end AS direction,
            duration,
            viber_call_type
            FROM calls
        '''):
        start = _ms_to_utc(r[0])
        end = _ms_to_utc(int(r[0]) + int(r[3]) * 1000) if r[0] else ''
        yield start, r[1], r[2], end, r[4]


@artifact_processor
def get_Viber(context):
    data_list, source = _each_user(context, 'viber_data', _calls)
    data_headers = (('Call Start Time', 'datetime'), ('Phone Number', 'phonenumber'), 'Call Direction', ('Call End Time (computed: start + duration)', 'datetime'), 'Viber Call Type (as stored)', 'Android User')
    return data_headers, data_list, source


def _contacts(cursor):
    return cursor.execute('''
            SELECT C.display_name, coalesce(D.data2, D.data1, D.data3) as phone_number
            FROM phonebookcontact AS C
            JOIN phonebookdata AS D ON C._id = D.contact_id
        ''')


@artifact_processor
def get_Viber_contacts(context):
    data_list, source = _each_user(context, 'viber_data', _contacts)
    data_headers = ('Display Name', ('Phone Number', 'phonenumber'), 'Android User')
    return data_headers, data_list, source


def _messages(cursor):
    for r in cursor.execute('''
            SELECT M.msg_date, PI.number AS from_number,
            (SELECT group_concat(PI2.number)
             FROM participants AS P2 JOIN participants_info AS PI2 ON P2.participant_info_id = PI2._id
             WHERE P2.conversation_id = M.conversation_id AND P2._id != M.participant_id) AS recipients,
            M.conversation_id AS thread_id, M.body AS msg_content,
            case M.send_type when 0 then "Incoming" when 1 then "Outgoing" else M.send_type end AS direction,
            M.unread read_status, M.extra_uri AS file_attachment
            FROM messages AS M
            LEFT JOIN participants AS P ON P._id = M.participant_id AND P.conversation_id = M.conversation_id
            LEFT JOIN participants_info AS PI ON PI._id = P.participant_info_id
            ORDER BY M._id
        '''):
        yield _ms_to_utc(r[0]), r[5], r[1], r[4], r[2], r[3], r[6], r[7]


@artifact_processor
def get_Viber_messages(context):
    data_list, source = _each_user(context, 'viber_messages', _messages)
    # Two users' databases number their threads separately.
    data_list = [row[:-1] + (f'{row[-1]}:{row[5]}' if row[-1] and row[5] is not None else row[5], row[-1]) for row in data_list]
    data_headers = (('Message Date', 'datetime'), 'Direction', ('From Phone Number', 'phonenumber'), 'Message', 'Recipients', 'Thread ID', 'Unread', 'File Attachment', 'Conversation Key', 'Android User')
    return data_headers, data_list, source


def _hidden_chats_pin(cursor):
    row = cursor.execute("SELECT key, value from kvdata WHERE key='key_hidden_chats_pin'").fetchone()
    if row is None:
        return
    current_pin = 'Not recovered'
    for i in range(0, 10000):
        candidate = f'{i:04}'
        if sha256((candidate + 'Shawl9_Valid_Yeastv').encode('utf-8')).hexdigest() == row[1]:
            current_pin = candidate
            break
    yield row[1], current_pin


@artifact_processor
def get_Viber_additional(context):
    data_list, source = _each_user(context, 'viber_prefs', _hidden_chats_pin)
    data_headers = ('User PIN Hash', 'User PIN', 'Android User')
    return data_headers, data_list, source
