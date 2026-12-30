# pylint: disable=W0718
__artifacts_v2__ = {
    "get_teams": {
        "name": "Teams - Messages",
        "description": "Parses Microsoft Teams messages (timestamp, sender, direction, content as readable text and "
                       "as stored, topic, deleteTime value and conversation) from SkypeTeams.db.",
        "author": "@abrignoni, Claude",
        "creation_date": "2021-04-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Content is readable text made from the stored HTML. Tags are taken out and character codes become "
                 "characters. Runs of ordinary spaces and line breaks in the HTML are reduced to at most one space, "
                 "except in a pre tag; a non-breaking space becomes a space and a br tag a line break. Square brackets "
                 "hold what the text alone would not show: [picture: name], with the alt of the picture's tag or, when "
                 "that is empty, its title, or [picture, no name]; [quoted: text] for a blockquote tag, or [quoted, no "
                 "text]; [link: address] when the words of a link are not its address, leaving aside a mailto: prefix "
                 "and a slash right after the host name; [comment: text] for an HTML comment or other markup that is "
                 "not a tag, except a DOCTYPE, which is left out; and the name and text of any other tag that is not "
                 "one of the usual layout and text tags, such as the tags of a ThreadActivity row. When a tag shown by "
                 "name holds nothing, its attributes are given instead. [no text] is a message whose HTML holds no "
                 "text and none of these; any words after it are the last parts of the itemtype values in that HTML. "
                 "Text hidden by a style is kept. Someone can also type square brackets in a message. Content (as "
                 "stored) holds the value of the content column. It also has the attributes that Content leaves out, "
                 "such as a picture's address or the eventtime and initiator of a livesharingstopped tag. Content is "
                 "the same as stored, character codes included, when the stored value has no closed tag, line break "
                 "tag or picture tag, or when its HTML could not be read. The message type does not decide this: 78 of "
                 "the 79 rows of type Text with content on the tested images hold HTML, and the other has no tag. "
                 "Delete Time is the deleteTime value, read as milliseconds since 1970-01-01 UTC. What it marks is not "
                 "established: both values on pixel7a_a14 are in the minute of a deletion in the image creator's "
                 "published log, and the one on pixel3_a12 is 21 days after the deletion in its log. "
                 "Direction is Outgoing when the message's from value is the mri of the active account and Incoming "
                 "when it is not. The active account is the User row whose objectId is the Active_User_global value "
                 "of shared_prefs/com.microsoft.teams_app_preferences.xml in the same app folder. Direction is blank"
                 " on rows whose messageType starts with ThreadActivity/ (AddMember, TopicUpdate, PictureUpdate and "
                 "JoiningEnabledUpdate on the tested images), and on every row when no active account is found. "
                 "Messages sent from another account used on the device read as Incoming. On pixel3_a12 and "
                 "pixel7a_a14 it was compared with the image creator's published log of sent and received items: 46 "
                 "of the 55 log entries had messages of one direction in the same minute, and all 46 agreed. In 2 "
                 "the minute held both directions. 7 had no message in that minute, 6 of them calls. LAVA's "
                 "conversation view puts every row that is not Outgoing on the received side, so rows with a blank "
                 "Direction show there. "
                 "User Display Name is the name stored on the message and is blank on some rows. Sender Name is "
                 "that name or, where it is blank, the displayName of the User row with the message's from value. "
                 "Conversation is the topic name or, where there is none, the names of the people whose messages "
                 "read as Incoming in it. It is the Conversation ID when there are none, for example when "
                 "every message in it reads as Outgoing, when it holds only ThreadActivity rows, when no active "
                 "account was found, or when no name is stored for the senders. Conversation Key is the Android User, a "
                 "colon and the Conversation ID, so two users' chats with the same ID stay apart in LAVA's "
                 "conversation view. Topic Name was empty on the tested images. Each Android user's database is read, and Android User names the "
                 "user. Android User was 0 on every row of the tested images.",
        "paths": ('*/com.microsoft.teams/databases/SkypeTeams.db*',
                  '*/com.microsoft.teams/shared_prefs/com.microsoft.teams_app_preferences.xml'),
        "output_types": "standard",
        "multiline_columns": ["Content"],
        "artifact_icon": "message",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Conversation",
                "textColumn": "Content",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Sender Name",
                "sentMessageStaticLabel": "Account Owner",
            }
        },
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.microsoft.teams vc 2024132725 | 32 rows",
            "pixel3_a12": "Android 12 | com.microsoft.teams | 51 rows",
            "hickman_a13": "Android 13 | com.microsoft.teams | 83 rows",
        },
    },
    "get_teams_users": {
        "name": "Teams - Users",
        "description": "Parses Microsoft Teams users (last sync, name, email, phone numbers and account flags) from SkypeTeams.db.",
        "author": "@abrignoni",
        "creation_date": "2021-04-29",
        "last_update_date": "2021-04-29",
        "requirements": "none",
        "category": "Messaging",
        "notes": "",
        "paths": ('*/com.microsoft.teams/databases/SkypeTeams.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.microsoft.teams vc 2024132725 | 3 rows",
        },
    },
    "get_teams_calllog": {
        "name": "Teams - Call Log",
        "description": "Parses Microsoft Teams call log properties (connect and end time, state, type, "
                       "originator, direction, target and the target's given name) from SkypeTeams.db.",
        "author": "@abrignoni",
        "creation_date": "2021-04-29",
        "last_update_date": "2026-10-04",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per MessagePropertyAttribute row whose propertyId is CallLog. Target is the "
                 "target value of the call log property, as stored. Target Participant Name is the "
                 "givenName of the User table row whose mri equals that target and whose tenantId "
                 "equals the property row's tenantId (the User table's primary key is mri and "
                 "tenantId); it is blank when the User table has no such row, and the call is still "
                 "reported. On pixel7a_a14 both call log properties matched a User row on both "
                 "columns. The blank case was exercised on a copy of that database with the "
                 "target's User row removed (constructed input): 2 rows with a blank name, where "
                 "the earlier inner join returned 0.",
        "paths": ('*/com.microsoft.teams/databases/SkypeTeams.db*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.microsoft.teams vc 2024132725 | 2 rows",
        },
    },
    "get_teams_activity": {
        "name": "Teams - Activity Feed",
        "description": "Parses the Microsoft Teams activity feed (timestamp, display name, message preview, activity type and read state) from SkypeTeams.db.",
        "author": "@abrignoni",
        "creation_date": "2021-04-29",
        "last_update_date": "2021-04-29",
        "requirements": "none",
        "category": "Messaging",
        "notes": "",
        "paths": ('*/com.microsoft.teams/databases/SkypeTeams.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.microsoft.teams vc 2024132725 | 0 rows",
        },
    },
    "get_teams_fileinfo": {
        "name": "Teams - File Info",
        "description": "Parses Microsoft Teams file references (modified time, file name, type, object URL, folder flag and last modified by) from SkypeTeams.db.",
        "author": "@abrignoni",
        "creation_date": "2021-04-29",
        "last_update_date": "2021-04-29",
        "requirements": "none",
        "category": "Messaging",
        "notes": "",
        "paths": ('*/com.microsoft.teams/databases/SkypeTeams.db*',),
        "output_types": "standard",
        "artifact_icon": "file",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.microsoft.teams vc 2024132725 | 0 rows",
        },
    }
}

import datetime
import os
import xml.etree.ElementTree as ET

from scripts.artifacts.messageHtml import readable_text
from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


def _teams_db(files_found):
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('SkypeTeams.db'):
            return file_found
    return ''


def _run(source_path, sql):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        return []
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except Exception as e:
        logfunc(str(e))
        rows = []
    db.close()
    return rows


def _app_folder(context, path):
    """The app data folder a file sits in, the same for every storage view of it."""
    return canonical_path(context.get_relative_path(path))[0].split('/com.microsoft.teams/')[0]


def _active_accounts(context, files):
    """{app folder: (objectId of the active account, preference file)}."""
    accounts = {}
    for path in files:
        if os.path.basename(path) != 'com.microsoft.teams_app_preferences.xml':
            continue
        try:
            root = ET.parse(path).getroot()
        except (ET.ParseError, OSError) as ex:
            logfunc(f'Teams - Messages: {context.get_relative_path(path)} not read: {type(ex).__name__}')
            continue
        active = next((entry.text for entry in root if entry.get('name') == 'Active_User_global'), None)
        if active:
            accounts[_app_folder(context, path)] = (active, path)
    return accounts


@artifact_processor
def get_teams(context):
    data_list = []
    source_paths = []
    files = unique_files(context)
    accounts = _active_accounts(context, files)
    for source_path in files:
        if os.path.basename(source_path) != 'SkypeTeams.db':
            continue
        active, prefs_path = accounts.get(_app_folder(context, source_path), (None, None))
        source_paths.extend(path for path in (source_path, prefs_path) if path)
        user = android_user(context.get_relative_path(source_path))
        names = {}
        own = set()
        for mri, object_id, name in _run(source_path, 'SELECT mri, objectId, displayName FROM User'):
            names[mri] = names.get(mri) or name
            if active and object_id == active:
                own.add(mri)
        rows = _run(source_path, '''
            SELECT arrivalTime, userDisplayName, content, displayName, deleteTime,
            Message.conversationId, messageId, "from", messageType
            FROM Message
            left join Conversation on Message.conversationId = Conversation.conversationId
            ORDER BY Message.conversationId, arrivalTime, Message.rowid, Conversation.rowid
        ''')
        parsed = []
        others = {}
        topics = {}
        for row in rows:
            sender = row[1] or names.get(row[7]) or ''
            direction = ''
            if own and not str(row[8]).startswith('ThreadActivity/'):
                direction = 'Outgoing' if row[7] in own else 'Incoming'
            if direction == 'Incoming' and sender:
                # Named by sender ID, so a person whose name changed is listed once
                others.setdefault(row[5], {}).setdefault(row[7], names.get(row[7]) or sender)
            topics[row[5]] = topics.get(row[5]) or row[3]
            parsed.append((row, sender, direction))
        for row, sender, direction in parsed:
            label = topics[row[5]] or ', '.join(others.get(row[5], {}).values()) or row[5]
            data_list.append((_ms_to_utc(row[0]), _ms_to_utc(row[4]), direction, sender, label,
                              readable_text(row[2]), row[1], row[3], f'{user}:{row[5]}', row[5], row[6], user, row[2]))
    data_headers = (('Timestamp', 'datetime'), ('Delete Time', 'datetime'), 'Direction', 'Sender Name', 'Conversation',
                    'Content', 'User Display Name', 'Topic Name', 'Conversation Key',
                    'Conversation ID', 'Message ID', 'Android User', 'Content (as stored)')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_teams_users(context):
    files_found = context.get_files_found()
    source_path = _teams_db(files_found)
    rows = _run(source_path, '''
        SELECT lastSyncTime, givenName, surname, displayName, email, secondaryEmail, alternativeEmail,
        telephoneNumber, homeNumber, accountEnabled, type, userType, isSkypeTeamsUser, isPrivateChatEnabled
        from User
    ''')
    data_list = [(_ms_to_utc(r[0]), r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12], r[13]) for r in rows]
    data_headers = (('Last Sync', 'datetime'), 'Given Name', 'Surname', 'Display Name', 'Email', 'Secondary Email', 'Alt. Email', ('Telephone Number', 'phonenumber'), ('Home Number', 'phonenumber'), 'Account Enabled?', 'Type', 'User Type', 'Is Teams User?', 'Is Private Chat Enabled?')
    return data_headers, data_list, source_path


@artifact_processor
def get_teams_calllog(context):
    files_found = context.get_files_found()
    source_path = _teams_db(files_found)
    rows = _run(source_path, '''
        SELECT
        json_extract(attributeValue, '$.connectTimeMillis'),
        json_extract(attributeValue, '$.endTimeMillis'),
        json_extract(attributeValue, '$.callState'),
        json_extract(attributeValue, '$.callType'),
        json_extract(attributeValue, '$.originatorDisplayName'),
        json_extract(attributeValue, '$.callDirection'),
        User.givenName,
        json_extract(attributeValue, '$.sessionType'),
        json_extract(attributeValue, '$.target')
        from MessagePropertyAttribute
        left join User on json_extract(attributeValue, '$.target') = User.mri
        and MessagePropertyAttribute.tenantId = User.tenantId
        where propertyId = 'CallLog'
    ''')
    data_list = [(_ms_to_utc(r[0]), _ms_to_utc(r[1]), r[2], r[3], r[4], r[5], r[8], r[6], r[7]) for r in rows]
    data_headers = (('Connect Time', 'datetime'), ('End Time', 'datetime'), 'Call State', 'Call Type', 'Originator', 'Call Direction', 'Target', 'Target Participant Name', 'Session Type')
    return data_headers, data_list, source_path


@artifact_processor
def get_teams_activity(context):
    files_found = context.get_files_found()
    source_path = _teams_db(files_found)
    rows = _run(source_path, '''
        SELECT activityTimestamp, sourceUserImDisplayName, messagePreview, activityType, activitySubtype, isRead
        FROM ActivityFeed
    ''')
    data_list = [(_ms_to_utc(r[0]), r[1], r[2], r[3], r[4], r[5]) for r in rows]
    data_headers = (('Timestamp', 'datetime'), 'Display Name', 'Message Preview', 'Activity Type', 'Activity Subtype', 'Is read?')
    return data_headers, data_list, source_path


@artifact_processor
def get_teams_fileinfo(context):
    files_found = context.get_files_found()
    source_path = _teams_db(files_found)
    rows = _run(source_path, '''
        SELECT lastModifiedTime, fileName, type, objectUrl, isFolder, lastModifiedBy
        FROM FileInfo
    ''')
    data_list = []
    for r in rows:
        mtime = r[0].replace('T', ' ') if r[0] else ''
        data_list.append((mtime, r[1], r[2], r[3], r[4], r[5]))
    data_headers = ('Timestamp', 'File Name', 'Type', 'Object URL', 'Is Folder?', 'Last Modified By')
    return data_headers, data_list, source_path
