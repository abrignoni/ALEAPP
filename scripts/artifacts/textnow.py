# pylint: disable=W0702
__artifacts_v2__ = {
    "get_textnow_call_logs": {
        "name": "Text Now - Call Logs",
        "description": "Parses rows of message_type 100 and 102 in the messages table of the TextNow "
                       "textnow_data.db, which this artifact treats as call records: the row time, a computed end time, participant IDs and direction.",
        "author": "@markmckinnon, @G33KF, Claude",
        "creation_date": "2021-03-15",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Time (date column) is the messages 'date' column divided by 1000 and read as Unix "
                  "seconds in UTC. The millisecond unit is taken from the size of the values (13 "
                  "digits, all in 2020 on pixel3_a11), not from app code. Whether it marks the start "
                  "of the call is not established.\n"
                  "Call Direction is decoded from the messages table 'message_direction' column, the "
                  "same column and mapping used by Text Now - Messages. Values 1 and 2 are "
                  "labelled Incoming and Outgoing. On pixel3_a11 the 3 calls agree with the image "
                  "creator's published log in direction and in the minute they were made. "
                  "Unrecognized values are reported as stored.\n"
                  "On the tested images the messages table has no end time column. End Time is the date "
                  "value plus the 'message_text' column read as a number of seconds. Text that is not "
                  "a number is read as 0, so End Time then equals Time. On pixel3_a11 the 3 rows held "
                  "0, 100 and 75, and the same log gives those calls 0:00 (missed), 1:40 and 1:15. The end "
                  "time is a computation and not a recorded value.\n"
                  "From ID and To ID are the row's contact_value, which is not always a phone number. "
                  "They are filled only when the direction value is recognized.\n"
                  "Contact Name is the contact_name the messages row stores. "
                  "Where an extraction holds the database under data/data, data/user/<n> and "
                  "data_mirror, only the copy under the preferred path is read; the other copies "
                  "are not read or compared. A database goes to the source paths once it gave rows. On pixel3_a11 the "
                  "database is present under data/data and data/user/0 with identical bytes; one copy is "
                  "read and each of the 3 rows is reported once."),
        "sample_data": {
            "pixel3_a11": "Android 11 | 3 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
        },
        "paths": ('*/com.enflick.android.TextNow/databases/textnow_data.db*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
    },
    "get_textnow_messages": {
        "name": "Text Now - Messages",
        "description": "Parses rows of the messages table of the TextNow textnow_data.db whose "
                       "message_type is not 100 or 102: the row time, thread ID, From ID and To ID, "
                       "direction, message text, read value, attachment value, message type, message ID "
                       "and contact name.",
        "author": "@markmckinnon, @G33KF, Claude",
        "creation_date": "2021-03-15",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Each messages table row with a message_type other than 100 or 102 is reported "
                  "once, whether or not its contact_value is present in the contacts table. A row "
                  "with no message_type would be reported by neither this artifact nor Call Logs; "
                  "pixel3_a11 held none in 28 rows, and pixel3_a12 held no rows. Message Type (as stored) is that value. The meaning of the "
                  "type values is not sourced, so not every row is established to be a message: on "
                  "pixel3_a11 the 25 rows held six type values and 3 rows had an empty message text. "
                  "Message ID is the stored message_id. On pixel3_a11 each of the 16 Earliest Message ID "
                  "values of Text Now - Conversation Files equals the Message ID of a row in this "
                  "artifact.\n"
                  "Timestamp (date column) is the messages 'date' column divided by 1000 and read as Unix "
                  "seconds in UTC. The millisecond unit is taken from the size of the values (13 "
                  "digits, all in 2020 on pixel3_a11), not from app code. Whether it is a send, receive or server time is not established.\n"
                  "On pixel3_a11 the store held 25 such rows and 25 rows are reported. On pixel3_a12 "
                  "the messages table was empty.\n"
                  "Read is the messages 'read' column as stored (0 or 1 on pixel3_a11). Its meaning is "
                  "not sourced. Attachment is the messages 'attach' column as stored. On pixel3_a11 it "
                  "was filled on 1 of 25 rows with a file path.\n"
                  "Media is a file the row records, and Media Linked By says how it was found. Attachment path "
                  "is the shared-storage file at the path in Attachment; the row records no hash, so the file "
                  "at that path now is not shown to be the one that was sent. Image cache (message link) is a "
                  "file in the app's image_manager_disk_cache folder whose name is the SHA-256 of the web "
                  "address in Message followed by .0. On pixel3_a11 each filled 1 row. The other 11 rows there "
                  "whose Message is a web address have no such file: 1 of type 2 and 10 of type 8, whose "
                  "addresses contain .wav."
                  "\n"
                  "Direction is decoded from the messages table 'message_direction' column, the same "
                  "column and mapping used by Text Now - Call Logs. Values 1 and 2 are labelled "
                  "Incoming and Outgoing. On pixel3_a11 this was compared with the image creator's "
                  "published log of sent and received items: 4 messages and pictures and 3 calls had a "
                  "row of the same direction in the log's minute, 1 message had its row within 5 seconds "
                  "of that minute, and 1 entry shared its minute with a message of the other direction. "
                  "Unrecognized values are reported as stored, and LAVA's conversation view shows them on "
                  "the received side. From ID and "
                  "To ID both hold the row's contact_value, placed by the direction value: 1 fills "
                  "From ID, 2 fills To ID, and any other value fills both. Thread ID is the row's "
                  "contact_value. Conversation Key is the Android user number from the path, a colon and "
                  "the Thread ID, so two users' threads with the same number stay apart in LAVA's "
                  "conversation view. For a group row (the contact_value matches a "
                  "groups row that has group_members rows) To "
                  "ID lists the members unless the direction is 1, and From ID is empty. No tested "
                  "image exercised the group or unrecognized-direction branches.\n"
                  "Contact Name is the contact_name the messages row stores; on pixel3_a11 it was "
                  "filled on 21 of the 25 rows. "
                  "Where an extraction holds the database under data/data, data/user/<n> and "
                  "data_mirror, only the copy under the preferred path is read; the other copies "
                  "are not read or compared. A database goes to the source paths once it gave rows. On pixel3_a11 the "
                  "database is present under data/data and data/user/0 with identical bytes; one copy is "
                  "read and each of the 25 rows is reported once."),
        "paths": ('*/com.enflick.android.TextNow/databases/textnow_data.db*',
                  '*/com.enflick.android.TextNow/cache/image_manager_disk_cache/*.0'),
        "output_types": "standard",
        "artifact_icon": "message",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "textColumn": "Message",
                "mediaColumn": "Media",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp (date column)",
                "senderColumn": "Contact Name",
                "sentMessageStaticLabel": "Account Owner",
            }
        },
        "sample_data": {
            "pixel3_a11": "Android 11 | 25 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 2 rows",
        },
    },
    "get_textnow_contacts": {
        "name": "Text Now - Contacts",
        "description": "Parses TextNow contacts (contact value and name; where no name is stored the "
                       "name column repeats the contact value) from the TextNow textnow_data.db.",
        "author": "@markmckinnon, @G33KF, Claude",
        "creation_date": "2021-03-15",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Messaging",
        "notes": ("Contact Value is the contacts.contact_value column. On pixel3_a11, 26 of 30 values "
                  "had a full international phone shape (a plus sign and 11 to 15 digits). The other 4 "
                  "were two shorter digit strings, one email-shaped value and one alphanumeric string. "
                  "Name (contact value when none stored) is contact_name, or the contact value when "
                  "contact_name is empty. "
                  "Where an extraction holds the database under data/data, data/user/<n> and "
                  "data_mirror, only the copy under the preferred path is read; the other copies "
                  "are not read or compared. A database goes to the source paths once it gave rows. On pixel3_a11 the "
                  "database is present under data/data and data/user/0 with identical bytes; one copy is "
                  "read and each of the 30 rows is reported once."),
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
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per shared_prefs/convo_<contact>.xml file. Contact is the file name between convo_ "
                 "and .xml. Earliest Message ID (as stored) is the value of the "
                 "earliest_message_id_<contact> key. On pixel3_a11 each of the 16 files names a contact of the "
                 "conversations table and its value equals the message_id of a messages row of that contact. On pixel3_a11, 15 of "
                 "the 16 contacts had a phone number shape and 1 an email shape; on pixel3_a12 it was 16 "
                 "and 1 of 17. On pixel3_a12 17 files are present while "
                 "the messages, conversations and contacts tables are empty; whether the tables once held rows "
                 "for these contacts was not measured. A file is a preference file named for that contact and "
                 "says nothing about when or what was exchanged. On pixel3_a11 each of the 16 files also holds "
                 "one string entry with an opaque name and value, which is not reported. On pixel3_a12 the 17 "
                 "files hold no other entry.",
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
import hashlib
import os
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, app_folders, shared_storage_files, unique_files
from scripts.ilapfuncs import (
    artifact_processor, check_in_media, logfunc, null_absent_columns, open_sqlite_db_readonly)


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
        ('Time (date column)', 'datetime'),
        ('End Time (computed from message_text)', 'datetime'),
        'From ID',
        'To ID',
        'Call Direction',
        'Contact Name',
    )
    return data_headers, data_list, '\n'.join(source_paths)


_PACKAGE = 'com.enflick.android.TextNow'


def _image_cache(context):
    """{(app folder, file name): path} of the app's Glide image cache."""
    index = {}
    for path in unique_files(context):
        relative = context.get_relative_path(path).replace('\\', '/')
        if '/com.enflick.android.TextNow/cache/image_manager_disk_cache/' in '/' + relative:
            index[(app_folders(relative, _PACKAGE)[0], os.path.basename(relative))] = str(path)
    return index


def _message_media(context, folders, attach, text, cached):
    """(media reference, what linked it) for the file a message records."""
    for path in shared_storage_files(context, attach):
        reference = check_in_media(path, os.path.basename(path))
        if reference:
            return reference, 'Attachment path'
    if str(text or '').startswith(('http://', 'https://')):
        name = hashlib.sha256(text.encode('utf-8')).hexdigest() + '.0'
        for folder in folders:
            path = cached.get((folder, name))
            reference = check_in_media(path, 'TextNow cached image') if path else None
            if reference:
                return reference, 'Image cache (message link)'
    return '', ''


@artifact_processor
def get_textnow_messages(context):
    data_list = []
    source_paths = []
    cached = _image_cache(context)
    for file_found in unique_files(context):
        file_name = str(file_found)
        if file_name.endswith('textnow_data.db'):
            user = android_user(context.get_relative_path(file_found))
            folders = app_folders(context.get_relative_path(file_found), _PACKAGE)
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
                           messages.contact_value,
                           messages.contact_name,
                           messages.message_type,
                           messages.message_id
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

                media, linked_by = _message_media(context, folders, row[6], row[3], cached)
                data_list.append((sendtime, row[2], row[8], row[3], media, row[7], f'{user}:{row[7]}',
                                  row[0], row[1], row[4], row[6], linked_by,
                                  row[9], row[10]))

            db.close()

    data_headers = (
        ('Timestamp (date column)', 'datetime'),
        'Direction',
        'Contact Name',
        'Message',
        ('Media', 'media'),
        'Thread ID',
        'Conversation Key',
        'From ID',
        'To ID',
        'Read',
        'Attachment',
        'Media Linked By',
        'Message Type (as stored)',
        'Message ID',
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

    data_headers = ('Contact Value', 'Name (contact value when none stored)')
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
    data_headers = ('Contact', 'Earliest Message ID (as stored)')
    return data_headers, data_list, '\n'.join(source_paths)
