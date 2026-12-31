__artifacts_v2__ = {
    "get_burnerMessages": {
        "name": "Burner - Messages",
        "description": "Text messages, calls and voicemails from the two message stores of the Burner app: "
                       "DbMessage in com.adhoclabs.burner.messages.db and MessageEntity in burnerDatabase.db. "
                       "A message held in both is reported once.",
        "author": "Heather Charpentier (With Tons of Help from Alexis Brignoni!), @AlexisBrignoni, Claude",
        "version": "0.0.2",
        "creation_date": "2024-02-15",
        "last_update_date": "2026-12-31",
        "requirements": "none",
        "category": "Messaging",
        "notes": "A message in both stores is matched on its message id and taken from DbMessage. On "
                 "pixel7a_a14 the one MessageEntity message was also in DbMessage. Contact is the stored "
                 "conversation id. It was the other party's number on all 16 rows of pixel7a_a14. What it "
                 "holds for a group conversation is not established. Contact Name comes from the ContactEntity"
                 " row with the same number and is blank when there is none. State is as stored. DbMessage "
                 "keeps one for calls and voicemails only, so for a message in both stores a state missing "
                 "there is taken from MessageEntity. Voicemail Duration is in whole seconds as the app writes "
                 "it. Group Sender is kept by MessageEntity only and is taken from there for a message in both "
                 "stores. pixel7a_a14 has no voicemail or group "
                 "message, so Voicemail Transcription, Voicemail Duration (seconds) and Group Sender held no "
                 "value there; they come from the app's schema and code. The record layout the earlier version"
                 " of this artifact read (message, contactPhoneNumber and a numeric direction, 1 inbound and 2"
                 " outbound) is still read. None of the three tested images has it. The app's Glide image "
                 "cache names a cached download by the SHA-256 of its address (SafeKeyGenerator in the app), "
                 "so Attachment shows the cached file named by the hash of the stored address. A blank "
                 "Attachment beside an address means no such file was in the cache. "
                 "Conversation Key is the Android user, the stored burnerId and the Contact value, joined by "
                 "colons. For a "
                 "store in a rollback snapshot the user part also names the snapshot, so its messages are a "
                 "separate conversation from those of the live store. Where the path names no user, the "
                 "store's folder takes its place. No tested image had such a store. The "
                 "conversation view groups by the key, so messages with one contact on two Burner numbers are two "
                 "conversations. The app's own schema refers a DbMessage row to its conversation by burnerId "
                 "and contact id. pixel7a_a14 holds one Burner number, so that case was not seen.",
        "paths": ('*/com.adhoclabs.burner/databases/burnerDatabase.db*',
                  '*/com.adhoclabs.burner/databases/com.adhoclabs.burner.messages.db*',
                  '*/com.adhoclabs.burner/cache/image_manager_disk_cache/*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "hickman_a13": "Android 13 | 0 rows (older app version, see Burner - Communications)",
            "pixel3_a12": "Android 12 | 0 rows (older app version, see Burner - Communications)",
            "pixel7a_a14": "Android 14 | com.adhoclabs.burner vc 2104 | 16 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Contact",
                "textColumn": "Message Text",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Contact",
                "mediaColumn": "Attachment",
                "sentMessageStaticLabel": "Local User",
                "extraColumns": ["Burner Number"]
            }
        },
    }
}

import json

from scripts.artifacts.burner import app_folder, cached_attachment, cached_images, databases, \
    ms_to_utc, owner, read_rows
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

_DIRECTIONS = {'Inbound': 'Incoming', 'Outbound': 'Outgoing', 1: 'Incoming', 2: 'Outgoing'}
_READ = {1: 'True', 0: 'False'}


def json_records(database, table):
    """The value documents of a burnerDatabase.db table that parse as JSON objects."""
    for (value,) in read_rows(database, f'SELECT value FROM {table}'):
        try:
            record = json.loads(value)
        except (TypeError, ValueError):
            record = None
        if isinstance(record, dict):
            yield record
        else:
            logfunc(f'Burner: a {table} value is not a JSON object and was skipped')


def _entity_messages(database):
    """MessageEntity records in the column order of the DbMessage query."""
    for record in json_records(database, 'MessageEntity'):
        conversation = record.get('conversation') or {}
        voicemail = record.get('voicemail') or {}
        yield (record.get('id'), record.get('burnerId'),
               conversation.get('conversationId') or record.get('contactPhoneNumber'),
               record.get('dateCreated'), record.get('direction'), record.get('messageType'),
               record.get('state'), record.get('read'), record.get('mediaUrl'),
               record.get('text') or record.get('message'),
               voicemail.get('audioUrl'), voicemail.get('durationSeconds'), voicemail.get('aiTranscription'),
               record.get('groupMessageFrom'))


@artifact_processor
def get_burnerMessages(context):
    files_found = unique_files(context)
    images = cached_images(context, files_found)
    source_paths = databases(files_found, 'com.adhoclabs.burner.messages.db')
    entity_databases = databases(files_found, 'burnerDatabase.db')
    messages = []
    seen = set()
    for database in source_paths:
        for row in read_rows(database, '''
            SELECT DbMessage.id, burnerId, contactId, dateCreated, direction, type, state, isRead,
            mediaUrl, text, audioUrl, duration, transcription, NULL
            FROM DbMessage LEFT JOIN DbVoicemail ON DbVoicemail.id = DbMessage.id
        '''):
            seen.add((app_folder(context, database), row[0]))
            messages.append((database, row))

    numbers = {}
    names = {}
    entity_rows = {}
    for database in entity_databases:
        folder = app_folder(context, database)
        for record in json_records(database, 'BurnerEntity'):
            numbers[(folder, record.get('id'))] = record.get('phoneNumber')
        for record in json_records(database, 'ContactEntity'):
            names[(folder, record.get('phoneNumber'))] = record.get('name')
        for row in _entity_messages(database):
            entity_rows[(folder, row[0])] = row
            if row[0] is None or (folder, row[0]) not in seen:
                messages.append((database, row))

    source_paths = source_paths + entity_databases
    data_list = []
    for database, row in messages:
        folder = app_folder(context, database)
        url = row[8] or row[10]
        entity = entity_rows.get((folder, row[0])) or row
        data_list.append((
            ms_to_utc(row[3]), _DIRECTIONS.get(row[4], row[4]), row[2], row[9] or '',
            cached_attachment(context, database, url, images, source_paths), names.get((folder, row[2])) or '', row[5] or '',
            row[6] or entity[6] or '',
            numbers.get((folder, row[1])) or '', _READ.get(row[7], ''), url or '',
            row[12] or '', '' if row[11] is None else row[11], entity[13] or '',
            f"{owner(context, database)}:{row[1] or ''}:{row[2] or ''}",
        ))
    data_list.sort(key=lambda row: str(row[0]))

    data_headers = (('Timestamp', 'datetime'), 'Direction', ('Contact', 'phonenumber'), 'Message Text',
                    ('Attachment', 'media'), 'Contact Name', 'Type', 'State',
                    ('Burner Number', 'phonenumber'), 'Read Status', 'Attachment URL',
                    'Voicemail Transcription', 'Voicemail Duration (seconds)', 'Group Sender',
                    'Conversation Key')
    return data_headers, data_list, '\n'.join(source_paths)
