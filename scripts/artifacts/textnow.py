# pylint: disable=W0702
__artifacts_v2__ = {
    "get_textnow_call_logs": {
        "name": "Text Now - Call Logs",
        "description": "Parses rows of message_type 100 and 102 in the messages table of the TextNow textnow_data.db, which this artifact treats as call records (that mapping is not sourced): start time, a computed end time, participant IDs and direction.",
        "author": "@markmckinnon, @G33KF, Claude",
        "creation_date": "2021-03-15",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Call Direction is decoded from the messages table 'message_direction' column, the "
                  "same column and mapping used by Text Now - Messages. Values 1 and 2 are "
                  "labelled Incoming and Outgoing; that mapping is not vendor-documented and no "
                  "source or measurement for it is given here, so the labels are unverified. "
                  "Unrecognized values are reported as "
                  "stored.\n"
                  "End Time is not stored by the app: it is the start time plus the 'message_text' "
                  "column read as a number of seconds. That column is not established to hold a "
                  "duration, so this value is a computation and not a recorded end time.\n"
                  "From ID and To ID are filled only when the direction value is recognized.\n"
                  "Contact Name is the contact_name the messages row stores. "
                  "Each database is read once across its data/data, data/user/0 and data_mirror "
                  "copies, and a database goes to the source paths once it gave rows; given both copies of "
                  "pixel3_a11 every row was reported twice."),
        "sample_data": {
            "pixel3_a11": "Android 11 | 3 rows",
            "pixel3_a12": "Android 12 | 0 rows",
        },
        "paths": ('*/com.enflick.android.TextNow/databases/textnow_data.db*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
    },
    "get_textnow_messages": {
        "name": "Text Now - Messages",
        "description": "Parses TextNow messages (timestamp, sender and recipient IDs, direction, message, read state and attachments) from the TextNow textnow_data.db.",
        "author": "@markmckinnon, @G33KF, Claude",
        "creation_date": "2021-03-15",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Each messages table row whose message_type is not 100 or 102 is reported "
                  "once, whether or not its contact_value is present in the contacts table. "
                  "Thread ID and the member list shown in To ID are filled only when the "
                  "message's contact_value matches a groups row that has group_members rows; "
                  "no tested image held a group. On pixel3_a11 the store held 25 such messages "
                  "and 25 rows are reported; on pixel3_a12 the messages table was empty. "
                  "Direction is decoded from the messages table 'message_direction' column, the same "
                  "column and mapping used by Text Now - Call Logs. Values 1 and 2 are labelled "
                  "Incoming and Outgoing; that mapping is not vendor-documented and no source or "
                  "measurement for it is given here, so the labels are unverified. Unrecognized "
                  "values are reported as stored. Contact Name is the contact_name the messages row "
                  "stores; on pixel3_a11 it was filled on 21 of the 25 rows. "
                  "Each database is read once across its data/data, data/user/0 and data_mirror "
                  "copies, and a database goes to the source paths once it gave rows; given both copies of "
                  "pixel3_a11 every row was reported twice."),
        "paths": ('*/com.enflick.android.TextNow/databases/textnow_data.db*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "pixel3_a11": "Android 11 | 25 rows",
            "pixel3_a12": "Android 12 | 0 rows",
        },
    },
    "get_textnow_contacts": {
        "name": "Text Now - Contacts",
        "description": "Parses TextNow contacts (number and name; where no name is stored the name column repeats the number) from the TextNow textnow_data.db.",
        "author": "@markmckinnon, @G33KF, Claude",
        "creation_date": "2021-03-15",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Each database is read once across its data/data, data/user/0 and data_mirror "
                  "copies, and a database goes to the source paths once it gave rows; given both copies of "
                  "pixel3_a11 every row was reported twice."),
        "paths": ('*/com.enflick.android.TextNow/databases/textnow_data.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "pixel3_a11": "Android 11 | 30 rows",
            "pixel3_a12": "Android 12 | 0 rows",
        },
    },
    "textnow_conversation_files": {
        "name": "Text Now - Conversation Files",
        "description": "One row per convo_<contact>.xml preference file TextNow keeps, with the "
                       "earliest_message_id_<contact> value it holds",
        "author": "@G33KF, Claude",
        "creation_date": "2026-12-03",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per shared_prefs/convo_<contact>.xml file. Contact is the file name after convo_, as "
                 "the app wrote it. Earliest Message ID (as stored) is the value of the "
                 "earliest_message_id_<contact> key. On pixel3_a11 each of the 16 files names a contact of the "
                 "conversations table and its value equals the message_id of a messages row of that contact. On "
                 "pixel3_a12 the 17 files remain while the messages, conversations and contacts tables are "
                 "empty: a file is a preference file named for that contact, with no message rows to "
                 "corroborate it, and says nothing about when or what was exchanged. The other key of these files holds an opaque string and is not reported.",
        "paths": ('*/com.enflick.android.TextNow/shared_prefs/convo_*.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "file-text",
        "sample_data": {
            "pixel3_a11": "Android 11 | 16 rows",
            "pixel3_a12": "Android 12 | 17 rows",
        },
    },
}

import datetime
import os
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, null_absent_columns, open_sqlite_db_readonly


@artifact_processor
def get_textnow_call_logs(context):
    data_list = []
    source_paths = []
    for file_found in unique_files(context):
        file_name = str(file_found)
        if file_name.endswith('textnow_data.db'):
            db = open_sqlite_db_readonly(file_found)
            cursor = db.cursor()
            try:
                cursor.execute(null_absent_columns(file_name, '''
                    SELECT contact_value     AS num,
                           case message_direction when 1 then "Incoming" when 2 then "Outgoing" else message_direction end AS direction,
                            date/1000 + message_text      AS duration,
                            date/1000              AS datetime,
                            contact_name
                      FROM  messages AS M
                     WHERE  message_type IN ( 100, 102 )
                '''))
                all_rows = cursor.fetchall()
            except:
                all_rows = []
            if all_rows:
                source_paths.append(file_name)

            for row in all_rows:
                phone_number_from = None
                phone_number_to = None
                if row[1] == "Outgoing":
                    phone_number_to = row[0]
                elif row[1] == "Incoming":
                    phone_number_from = row[0]
                starttime = datetime.datetime.fromtimestamp(int(row[3]), datetime.timezone.utc)
                endtime = datetime.datetime.fromtimestamp(int(row[2]), datetime.timezone.utc)
                data_list.append((starttime, endtime, phone_number_from, phone_number_to, row[1], row[4]))

            db.close()

    data_headers = (
        ('Start Time', 'datetime'),
        ('End Time (computed from message_text)', 'datetime'),
        ('From ID', 'phonenumber'),
        ('To ID', 'phonenumber'),
        'Call Direction',
        'Contact Name',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_textnow_messages(context):
    data_list = []
    source_paths = []
    for file_found in unique_files(context):
        file_name = str(file_found)
        if file_name.endswith('textnow_data.db'):
            db = open_sqlite_db_readonly(file_found)
            cursor = db.cursor()
            try:
                cursor.execute(null_absent_columns(file_name, '''
                    SELECT CASE
                             WHEN messages.message_direction == 2 THEN NULL
                             WHEN contact_book_w_groups.to_addresses IS NULL THEN
                             messages.contact_value
                           END from_address,
                           CASE
                             WHEN messages.message_direction == 1 THEN NULL
                             WHEN contact_book_w_groups.to_addresses IS NULL THEN
                             messages.contact_value
                             ELSE contact_book_w_groups.to_addresses
                           END to_address,
                           CASE messages.message_direction
                             WHEN 1 THEN "Incoming"
                             WHEN 2 THEN "Outgoing"
                             ELSE messages.message_direction
                           END message_direction,
                           messages.message_text,
                           messages.READ,
                           messages.DATE/1000,
                           messages.attach,
                           thread_id,
                           messages.contact_name
                    FROM   messages
                           left join (SELECT GM.contact_value,
                                             Group_concat(GM.member_contact_value) AS to_addresses,
                                             G.contact_value                       AS thread_id
                                      FROM   group_members AS GM
                                             join GROUPS AS G
                                               ON G.contact_value = GM.contact_value
                                      GROUP  BY GM.contact_value) AS contact_book_w_groups
                             ON messages.contact_value = contact_book_w_groups.contact_value
                    WHERE  message_type NOT IN ( 102, 100 )
                '''))
                all_rows = cursor.fetchall()
            except:
                all_rows = []
            if all_rows:
                source_paths.append(file_name)

            for row in all_rows:
                sendtime = datetime.datetime.fromtimestamp(int(row[5]), datetime.timezone.utc)

                data_list.append((sendtime, row[7], row[0], row[1], row[2], row[3], row[4],  row[6], row[8]))

            db.close()

    data_headers = (
        ('Send Timestamp', 'datetime'),
        'Thread ID',
        'From ID',
        'To ID',
        'Direction',
        'Message',
        'Read',
        'Attachment',
        'Contact Name',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_textnow_contacts(context):
    data_list = []
    source_paths = []
    for file_found in unique_files(context):
        file_name = str(file_found)
        if file_name.endswith('textnow_data.db'):
            db = open_sqlite_db_readonly(file_found)
            cursor = db.cursor()
            try:
                cursor.execute('''
                     SELECT C.contact_value AS number,
                            CASE
                              WHEN contact_name IS NULL THEN contact_value
                              WHEN contact_name == "" THEN contact_value
                              ELSE contact_name
                            END             name
                     FROM   contacts AS C        ''')
                all_rows = cursor.fetchall()
            except:
                all_rows = []
            if all_rows:
                source_paths.append(file_name)

            for row in all_rows:
                data_list.append((row[0], row[1]))

            db.close()

    data_headers = (('number', 'phonenumber'), 'name')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def textnow_conversation_files(context):
    data_list = []
    source_paths = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        name = os.path.basename(file_found)
        if not (name.startswith('convo_') and name.endswith('.xml')):
            continue
        contact = name[len('convo_'):-len('.xml')]
        try:
            root = ET.parse(file_found).getroot()
        except (ET.ParseError, OSError) as ex:
            logfunc(f'Text Now - Conversation Files: {name} not read: {type(ex).__name__}')
            continue
        key = 'earliest_message_id_' + contact
        earliest = next((entry.get('value') for entry in root if entry.get('name') == key), '')
        source_paths.append(file_found)
        data_list.append((contact, earliest))
    data_headers = (('Contact', 'phonenumber'), 'Earliest Message ID (as stored)')
    return data_headers, data_list, '\n'.join(source_paths)
