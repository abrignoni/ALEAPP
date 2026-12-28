__artifacts_v2__ = {
    "get_chatgpt": {
        "name": "ChatGPT - Conversations Metadata",
        "description": "Metadata for the ChatGPT conversations stored by the app.",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-09",
        "last_update_date": "2026-12-08",
        "requirements": "",
        "category": "AI Assistants",
        "notes": ("Read from DBConversation in <account>_conversations.db, under databases/ or under "
                  "files/sessions/<session>/<id>/databases/, a newer layout exercised by a synthetic "
                  "unit test."),
        "paths": ('**/com.openai.chatgpt/databases/*_conversations.db*',
                  '**/com.openai.chatgpt/files/sessions/*/databases/*_conversations.db*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "anne_a15": "Android 15 | com.openai.chatgpt vc 2525902 | 2 rows",
        },
    },
    "get_chatgpt_conversations": {
        "name": "ChatGPT - Messages (Legacy)",
        "description": "Messages in ChatGPT conversations (the role column indicates the author), older DBMessage.messageNode schema (see ChatGPT - Conversations / chatgpt2 for the newer DBMessageChunk schema)",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-09",
        "last_update_date": "2026-12-07",
        "requirements": "",
        "category": "AI Assistants",
        "notes": "",
        "paths": ('**/com.openai.chatgpt/databases/*_conversations.db*',
                  '**/com.openai.chatgpt/files/sessions/*/databases/*_conversations.db*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "anne_a15": "Android 15 | com.openai.chatgpt vc 2525902 | 0 rows",
        },
    },
    "get_chatgpt_user": {
        "name": "ChatGPT - User",
        "description": "ChatGPT user preferences (user.preferences_pb or user.json)",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-09",
        "last_update_date": "2026-12-07",
        "requirements": "",
        "category": "AI Assistants",
        "notes": ("Read from files/datastore/<name>.preferences_pb, where the JSON object is inside the"
                  " protobuf, or from files/sessions/<session>/preferences/<name>.json, a newer layout "
                  "in which the object is under the key d. The keys this module reads have the same "
                  "names in both forms. The JSON form is exercised by a synthetic unit test."),
        "paths": ('**/com.openai.chatgpt/files/datastore/*_user.preferences_pb',
                  '**/com.openai.chatgpt/files/sessions/*/preferences/*_user.json'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "anne_a15": "Android 15 | com.openai.chatgpt vc 2525902 | 1 row",
        },
    },
    "get_chatgpt_accountstatus": {
        "name": "ChatGPT - Account Status",
        "description": "ChatGPT account status preferences (accountstatus.preferences_pb or accountstatus.json)",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-09",
        "last_update_date": "2026-12-01",
        "requirements": "",
        "category": "AI Assistants",
        "notes": ("Read from files/datastore/<name>.preferences_pb, where the JSON object is inside the"
                  " protobuf, or from files/sessions/<session>/preferences/<name>.json, a newer layout "
                  "in which the object is under the key d. The keys this module reads have the same "
                  "names in both forms. The JSON form is exercised by a synthetic unit test."),
        "paths": ('**/com.openai.chatgpt/files/datastore/*_accountstatus.preferences_pb',
                  '**/com.openai.chatgpt/files/sessions/*/preferences/*_accountstatus.json'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user-check",
        "sample_data": {
            "anne_a15": "Android 15 | com.openai.chatgpt vc 2525902 | 2 rows",
        },
    },
    "get_chatgpt_accountuserstate": {
        "name": "ChatGPT - Account User State",
        "description": "ChatGPT account user state preferences (accountuser_state.preferences_pb or accountuser_state.json)",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-09",
        "last_update_date": "2026-12-08",
        "requirements": "",
        "category": "AI Assistants",
        "notes": ("Read from files/datastore/<name>.preferences_pb, where the JSON object is inside the"
                  " protobuf, or from files/sessions/<session>/preferences/<name>.json, a newer layout "
                  "in which the object is under the key d. The keys this module reads have the same "
                  "names in both forms. The JSON form is exercised by a synthetic unit test."
                  " Account Creation Time is the created value read as Unix seconds and shown in UTC; "
                  "no source for that unit is recorded here. Plan Expiration Date is shown as stored."),
        "paths": ('**/com.openai.chatgpt/files/datastore/*_accountuser_state.preferences_pb',
                  '**/com.openai.chatgpt/files/sessions/*/preferences/*_accountuser_state.json'),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | com.openai.chatgpt vc 2525902 | 1 row",
        },
    },
    "get_chatgpt_custominstructions": {
        "name": "ChatGPT - Custom Instructions",
        "description": "Custom instructions text stored by the ChatGPT app (custom_instructions.preferences_pb or custom_instructions.json)",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-09",
        "last_update_date": "2026-12-01",
        "requirements": "",
        "category": "AI Assistants",
        "notes": ("Read from files/datastore/<name>.preferences_pb, where the JSON object is inside the"
                  " protobuf, or from files/sessions/<session>/<id>/preferences/<name>.json, a newer "
                  "layout in which the object is under the key d. The keys this module reads have the "
                  "same names in both forms. The JSON form is exercised by a synthetic unit test."),
        "paths": ('**/com.openai.chatgpt/files/datastore/*_custom_instructions.preferences_pb',
                  '**/com.openai.chatgpt/files/sessions/*/preferences/*_custom_instructions.json'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "edit",
        "sample_data": {
            "anne_a15": "Android 15 | com.openai.chatgpt vc 2525902 | 1 row",
        },
    },
    "get_chatgpt_usersettings": {
        "name": "ChatGPT - User Settings",
        "description": "ChatGPT user settings (user_settings.preferences_pb or user_settings.json)",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-09",
        "last_update_date": "2026-12-01",
        "requirements": "",
        "category": "AI Assistants",
        "notes": ("Read from files/datastore/<name>.preferences_pb, where the JSON object is inside the"
                  " protobuf, or from files/sessions/<session>/<id>/preferences/<name>.json, a newer "
                  "layout in which the object is under the key d. The keys this module reads have the "
                  "same names in both forms. The JSON form is exercised by a synthetic unit test."),
        "paths": ('**/com.openai.chatgpt/files/datastore/*_user_settings.preferences_pb',
                  '**/com.openai.chatgpt/files/sessions/*/preferences/*_user_settings.json'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
        "sample_data": {
            "anne_a15": "Android 15 | com.openai.chatgpt vc 2525902 | 1 row",
        },
    },
    "get_chatgpt_analytics": {
        "name": "ChatGPT - User Analytics",
        "description": "ChatGPT analytics user/device traits (analytics-android-oai.xml)",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-09",
        "last_update_date": "2026-12-01",
        "requirements": "",
        "category": "AI Assistants",
        "notes": "",
        "paths": ('**/com.openai.chatgpt/shared_prefs/analytics-android-oai.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "chart-bar",
        "sample_data": {
            "anne_a15": "Android 15 | com.openai.chatgpt vc 2525902 | 1 row",
        },
    },
    "get_chatgpt_media": {
        "name": "ChatGPT - Cached Media",
        "description": "Image files present in the ChatGPT cache directory",
        "author": "Evangelos Dragonas (@theAtropos4n6), @G33KF, Claude",
        "creation_date": "2024-07-09",
        "last_update_date": "2026-12-01",
        "requirements": "",
        "category": "AI Assistants",
        "notes": "",
        "paths": ('**/com.openai.chatgpt/cache/files/*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "photo",
    }
}

import datetime
import json
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.ilapfuncs import decode_protobuf, is_sqlite_sidecar
from scripts.artifacts.storagePathViews import unique_files
from PIL import Image, UnidentifiedImageError

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, check_in_media, \
    does_column_exist_in_db


def _iso_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromisoformat(value.replace('Z', '+00:00')).astimezone(datetime.timezone.utc)
    except (ValueError, TypeError, AttributeError):
        return ''


def _sec_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value), datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _account(file_name, suffix):
    return file_name[:-len(suffix)] if file_name.endswith(suffix) else file_name


def _pb_json(file_found):
    '''Decode a *.preferences_pb file and return the embedded JSON dict (or None).'''
    try:
        with open(file_found, 'rb') as f:
            values, _ = decode_protobuf(f.read())
        if isinstance(values, dict):
            pb = values.get('1', {}).get('2', {}).get('5', b'{}')
            return json.loads(pb.decode('utf-8'))
    except (ValueError, KeyError, TypeError, AttributeError, UnicodeDecodeError) as ex:
        logfunc(f'ChatGPT: error parsing {os.path.basename(file_found)} protobuf: {ex}')
    return None


def _prefs_json(file_found):
    '''The JSON object a preferences file holds: the protobuf form (files/datastore/
    *.preferences_pb) or the JSON form (files/sessions/.../preferences/*.json), whose
    object is under "d".'''
    if not file_found.endswith('.json'):
        return _pb_json(file_found)
    try:
        with open(file_found, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError, UnicodeDecodeError) as ex:
        logfunc(f'ChatGPT: error parsing {os.path.basename(file_found)}: {ex}')
        return None
    if isinstance(data, dict) and isinstance(data.get('d'), dict):
        return data['d']
    logfunc(f'ChatGPT: {os.path.basename(file_found)} holds no "d" object')
    return None


def _is_image(file_path):
    try:
        with Image.open(file_path):
            return True
    except (UnidentifiedImageError, OSError):
        return False


@artifact_processor
def get_chatgpt(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('_conversations.db'):
            continue
        source_path = file_found
        account = _account(os.path.basename(file_found), '_conversations.db')
        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        cursor.execute('''
            SELECT id, json_extract(conversation, '$.id'), json_extract(conversation, '$.remote_id'),
            json_extract(conversation, '$.creation_date'), json_extract(conversation, '$.modification_date'),
            json_extract(conversation, '$.title'), json_extract(conversation, '$.moderation_results'),
            json_extract(conversation, '$.gizmo_id'),
            CASE WHEN json_extract(conversation, '$.has_title') = true THEN 'Yes' ELSE 'No' END
            FROM DBConversation
        ''')
        for row in cursor.fetchall():
            data_list.append((_iso_to_utc(row[3]), _iso_to_utc(row[4]), account, row[5], row[6], row[7],
                              row[0], row[1], row[2]))
        db.close()

    data_headers = (('Creation Date', 'datetime'), ('Modification Date', 'datetime'), 'Account', 'Title',
                    'Moderation Results', 'Gizmo ID', 'ID', 'Conversation ID', 'Remote ID')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def get_chatgpt_conversations(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('_conversations.db'):
            continue
        if not does_column_exist_in_db(file_found, 'DBMessage', 'messageNode'):
            logfunc(f'Skipping {file_found}: no DBMessage.messageNode column '
                    '(newer ChatGPT schema, parsed by ChatGPT - Conversations)')
            continue
        source_path = file_found
        account = _account(os.path.basename(file_found), '_conversations.db')
        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        cursor.execute('''
            SELECT DBMessage.id, DBMessage.conversationId,
            json_extract(DBConversation.conversation, '$.title'),
            json_extract(DBMessage.messageNode, '$.content.role'),
            json_extract(DBMessage.messageNode, '$.content.content.content'),
            json_extract(DBMessage.messageNode, '$.content.date'),
            json_extract(DBMessage.messageNode, '$.content.role_name'),
            json_extract(DBMessage.messageNode, '$.content.attachments'),
            json_extract(DBMessage.messageNode, '$.content.model'),
            CASE WHEN json_extract(DBMessage.messageNode, '$.content.is_complete') = true THEN 'Yes' ELSE 'No' END,
            CASE WHEN json_extract(DBMessage.messageNode, '$.content.is_blocked') = true THEN 'Yes' ELSE 'No' END,
            CASE WHEN json_extract(DBMessage.messageNode, '$.content.is_flagged') = true THEN 'Yes' ELSE 'No' END,
            CASE WHEN json_extract(DBMessage.messageNode, '$.content.is_interrupted') = true THEN 'Yes' ELSE 'No' END,
            CASE WHEN json_extract(DBMessage.messageNode, '$.content.is_user_system_message') = true THEN 'Yes' ELSE 'No' END,
            CASE WHEN json_extract(DBMessage.messageNode, '$.content.is_voice_message') = true THEN 'Yes' ELSE 'No' END
            FROM DBMessage JOIN DBConversation ON DBMessage.conversationId = DBConversation.id
        ''')
        for row in cursor.fetchall():
            data_list.append((_iso_to_utc(row[5]), account, row[0], row[1], row[2], row[3], row[4], row[6],
                              row[7], row[8], row[9], row[10], row[11], row[12], row[13], row[14]))
        db.close()

    data_headers = (('Message Date', 'datetime'), 'Account', 'Message ID', 'Conversation ID', 'Title', 'Role',
                    'Content', 'Role Name', 'Attachments', 'Model', 'Complete', 'Blocked', 'Flagged',
                    'Interrupted', 'User System Message', 'Voice Message')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def get_chatgpt_user(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not file_found.endswith(('_user.preferences_pb', '_user.json')):
            continue
        source_path = file_found
        info = _prefs_json(file_found)
        if info:
            data_list.append((_sec_to_utc(info.get('created', 0)), info.get('id'),
                              info.get('email', ''),
                              info.get('name', ''), info.get('picture', '')))

    data_headers = (('Account Creation Time', 'datetime'), 'User-ID', 'Email', 'Name', 'Picture')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def get_chatgpt_accountstatus(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not file_found.endswith(('_accountstatus.preferences_pb', '_accountstatus.json')):
            continue
        source_path = file_found
        info = _prefs_json(file_found)
        for key, account in (info or {}).get('accounts', {}).items():
            subscription = account.get('subscription', {})
            data_list.append((key, account.get('account_id'), account.get('account_user_id'),
                              subscription.get('plan', ''), account.get('plan_type', ''),
                              subscription.get('purchase_origin', ''), subscription.get('will_renew', False),
                              account.get('structure', ''), account.get('is_deactivated', False)))

    data_headers = ('Account', 'Account-ID', 'Account-User-ID', 'Subscription Plan', 'Plan Type',
                    'Subscription Purchase Origin', 'Subscription Will Renew', 'Structure', 'Is Deactivated')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def get_chatgpt_accountuserstate(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not file_found.endswith(('_accountuser_state.preferences_pb', '_accountuser_state.json')):
            continue
        source_path = file_found
        info = _prefs_json(file_found)
        if not info:
            continue
        active_account_id = info.get('active_account_id')
        for entry in info.get('available_account_users', []):
            account = entry.get('account', {})
            user = entry.get('user', {})
            subscription = account.get('subscription', {})
            data_list.append((
                _sec_to_utc(user.get('created', 0)),
                subscription.get('expiration_date', ''),
                'Yes' if active_account_id == account.get('account_id') else 'No', account.get('account_id'), user.get('id'),
                account.get('account_user_id'), user.get('email', ''),
                user.get('name', ''), subscription.get('plan', ''),
                account.get('plan_type', ''), subscription.get('purchase_origin', ''),
                subscription.get('will_renew', False), account.get('structure', ''),
                account.get('is_deactivated', False), user.get('picture', '')))

    data_headers = (('Account Creation Time', 'datetime'), 'Plan Expiration Date', 'Is Active Account', 'Account-ID',
                    'User-ID', 'Account-User-ID', 'Email', 'Name', 'Subscription Plan',
                    'Plan Type', 'Subscription Purchase Origin', 'Subscription Will Renew',
                    'Structure', 'Is Deactivated', 'Picture')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def get_chatgpt_custominstructions(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not file_found.endswith(('_custom_instructions.preferences_pb', '_custom_instructions.json')):
            continue
        source_path = file_found
        info = _prefs_json(file_found)
        if info:
            data_list.append((info.get('enabled', False), info.get('about_user_message', ''),
                              info.get('about_model_message', '')))

    data_headers = ('Are Enabled', 'About User Message', 'About Model Message')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def get_chatgpt_usersettings(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not file_found.endswith(('_user_settings.preferences_pb', '_user_settings.json')):
            continue
        source_path = file_found
        info = _prefs_json(file_found)
        if info:
            data_list.append((info.get('history_disabled', False),
                              info.get('seen_custom_instructions_introduction', False),
                              info.get('has_seen_voice_intro', False),
                              info.get('has_seen_voice_selection', False)))

    data_headers = ('Chat History Disabled', 'Seen Custom Instructions Intro', 'Seen Voice Intro',
                    'Seen Voice Selection')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def get_chatgpt_analytics(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if os.path.basename(file_found) != 'analytics-android-oai.xml':
            continue
        source_path = file_found
        try:
            root = ET.parse(file_found).getroot()
        except ET.ParseError:
            with open(file_found, 'r', encoding='utf-8', errors='replace') as f:
                text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', f.read())
            try:
                root = ET.fromstring(text)
            except ET.ParseError:
                continue
        prefs = {elem.get('name'): elem.text for elem in root.findall('string')}
        try:
            traits = json.loads(prefs['segment.traits'])
            data_list.append((prefs.get('segment.userId'), prefs.get('segment.anonymousId'),
                              traits.get('email'), prefs.get('segment.device.id'), traits.get('workspace_id'),
                              traits.get('account_has_plus'), traits.get('plan_type'),
                              traits.get('has_active_subscription'), prefs.get('segment.app.version')))
        except (KeyError, ValueError, TypeError) as ex:
            logfunc(f'ChatGPT: error parsing analytics XML: {ex}')

    data_headers = ('User-ID', 'Anonymous-ID', 'Email', 'Device-ID', 'Workspace-ID', 'Account Has Plus',
                    'Plan Type', 'Has Active Subscription', 'App Version')
    return data_headers, data_list, context.get_relative_path(source_path)


@artifact_processor
def get_chatgpt_media(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if not os.path.isfile(file_found) or not ('cache' in file_found and 'files' in file_found):
            continue
        if not _is_image(file_found):
            continue
        name = os.path.basename(file_found)
        source_path = str(Path(file_found).parents[1])
        data_list.append((check_in_media(file_found, name), name, context.get_relative_path(file_found)))

    data_headers = (('Thumbnail', 'media'), 'Filename', 'Location')
    return data_headers, data_list, context.get_relative_path(source_path)
