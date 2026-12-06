# Microsoft Copilot App (com.microsoft.copilot)
# Author: Dolly Aswin Harahap <dolly.aswin@gmail.com>
#
# Tested with the following versions:
# 2026-05-09: Android 10, App 30.0.440505001
#
# Requirements: json, xml

__artifacts_v2__ = {
    "copilot_account": {
        "name": "Copilot - Account",
        "description": "Accounts signed in to the Microsoft Copilot app, from the OneAuth account store.",
        "author": "Dolly Aswin Harahap <dolly.aswin@gmail.com>",
        "version": "0.2",
        "creation_date": "2026-05-09",
        "last_update_date": "2026-12-05",
        "requirements": "xml, json",
        "category": "AI Assistants",
        "notes": ("Read from shared_prefs/com.microsoft.oneauth.accounts.xml. Each preference holds one "
                  "account as JSON; Token Issued and Token Expired are the iat and exp values inside its "
                  "additional_properties JSON. Tested on Android 10, app 30.0.440505001."),
        "paths": ('*/com.microsoft.copilot/shared_prefs/com.microsoft.oneauth.accounts.xml',),
        "output_types": "standard",
        "artifact_icon": "user"
    },
    "copilot_sessions": {
        "name": "Copilot - Sessions",
        "description": "Conversation sessions listed by the Microsoft Copilot app.",
        "author": "Dolly Aswin Harahap <dolly.aswin@gmail.com>",
        "version": "0.2",
        "creation_date": "2026-05-09",
        "last_update_date": "2026-12-05",
        "requirements": "json",
        "category": "AI Assistants",
        "notes": ("Read from files/offline_cache/offline_sessions.json. The Session ID matches the "
                  "Conversation ID in Copilot - Conversations."),
        "paths": ('*/com.microsoft.copilot/files/offline_cache/offline_sessions.json',),
        "output_types": "standard",
        "artifact_icon": "list"
    },
    "copilot_sessions_conversation": {
        "name": "Copilot - Conversations",
        "description": "Messages of Microsoft Copilot conversations cached by the app (the Author column indicates human or ai).",
        "author": "Dolly Aswin Harahap <dolly.aswin@gmail.com>",
        "version": "0.2",
        "creation_date": "2026-05-09",
        "last_update_date": "2026-12-05",
        "requirements": "json",
        "category": "AI Assistants",
        "notes": ("Read from files/offline_cache/offline_conv_<conversation id>.json, one file per "
                  "conversation. Text parts are joined into Message, citation parts into Citations."),
        "paths": ('*/com.microsoft.copilot/files/offline_cache/offline_conv_*.json',),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation ID",
                "textColumn": "Message",
                "directionColumn": "Author",
                "directionSentValue": "human",
                "timeColumn": "Created At",
                "senderColumn": "Author",
            }
        }
    }
}

import json
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc
from scripts.artifacts.storagePathViews import unique_files


def _iso_to_utc(value):
    '''ISO 8601 string as written by the app (e.g. 2026-05-09T03:12:45.123Z) to a UTC datetime.'''
    if not value or not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        logfunc(f'Copilot: timestamp not parsed: {value}')
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _files(context, suffix):
    found = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isfile(file_found) and file_found.endswith(suffix):
            found.append(file_found)
    return found


def _load_json(path):
    try:
        with open(path, 'r', encoding='utf-8') as json_file:
            return json.load(json_file)
    except (OSError, ValueError) as error:
        logfunc(f'Copilot: file not read: {path}: {error}')
        return None


# ─────────────────────────────────────────────
#  ARTIFACT 1 — copilot_account
#  Source: com.microsoft.oneauth.accounts.xml
# ─────────────────────────────────────────────

@artifact_processor
def copilot_account(context):
    data_list = []
    source_paths = []

    for file_found in _files(context, 'com.microsoft.oneauth.accounts.xml'):
        relative = context.get_relative_path(file_found)
        source_paths.append(relative)
        try:
            root = ET.parse(file_found).getroot()
        except ET.ParseError as error:
            logfunc(f'Copilot: XML not parsed: {relative}: {error}')
            continue

        # Each SharedPreferences entry is one account (name = account id, value = JSON)
        for elem in root:
            account_raw = elem.attrib.get('value') if 'value' in elem.attrib else elem.text
            try:
                account_data = json.loads(account_raw)
            except (ValueError, TypeError):
                continue
            if not isinstance(account_data, dict):
                continue

            # additional_properties is a second JSON level holding the token iat and exp
            token_issued = None
            token_expired = None
            try:
                additional_props = json.loads(account_data.get('additional_properties') or '{}')
                if additional_props.get('iat'):
                    token_issued = convert_unix_ts_to_utc(int(additional_props['iat']))
                if additional_props.get('exp'):
                    token_expired = convert_unix_ts_to_utc(int(additional_props['exp']))
            except (ValueError, TypeError, AttributeError):
                pass

            data_list.append((
                token_issued,
                token_expired,
                account_data.get('id', ''),
                account_data.get('display_name', ''),
                account_data.get('first_name', ''),
                account_data.get('last_name', ''),
                account_data.get('email', ''),
                account_data.get('login_name', ''),
                account_data.get('account_type', ''),
                account_data.get('birthday', ''),
                account_data.get('location', ''),
                account_data.get('realm_name', ''),
                account_data.get('sovereignty', ''),
                relative,
            ))

    data_headers = (
        ('Token Issued', 'datetime'),
        ('Token Expired', 'datetime'),
        'Account ID',
        'Display Name',
        'First Name',
        'Last Name',
        'Email',
        'Login Name',
        'Account Type',
        'Birthday',
        'Location',
        'Realm Name',
        'Sovereignty',
        'Source File',
    )

    return data_headers, data_list, '\n'.join(source_paths)


# ─────────────────────────────────────────────
#  ARTIFACT 2 — copilot_sessions
#  Source: offline_sessions.json
# ─────────────────────────────────────────────

@artifact_processor
def copilot_sessions(context):
    data_list = []
    source_paths = []

    for file_found in _files(context, 'offline_sessions.json'):
        relative = context.get_relative_path(file_found)
        source_paths.append(relative)
        raw_data = _load_json(file_found)
        if not isinstance(raw_data, dict):
            continue

        for session in raw_data.get('sessions', []):
            if not isinstance(session, dict):
                continue
            data_list.append((
                _iso_to_utc(session.get('updatedAt')),
                _iso_to_utc(session.get('continuedAt')),
                session.get('id', ''),
                session.get('title', ''),
                session.get('type', ''),
                session.get('isPinned', False),
                session.get('url') or '',
                session.get('group') or '',
                session.get('hasUnreadMessages', False),
                relative,
            ))

    data_headers = (
        ('Updated At', 'datetime'),
        ('Continued At', 'datetime'),
        'Session ID',
        'Title',
        'Type',
        'Is Pinned',
        'URL',
        'Group',
        'Has Unread Messages',
        'Source File',
    )

    return data_headers, data_list, '\n'.join(source_paths)


# ─────────────────────────────────────────────
#  ARTIFACT 3 — copilot_sessions_conversation
#  Source: offline_conv_*.json (one file per conversation)
# ─────────────────────────────────────────────

@artifact_processor
def copilot_sessions_conversation(context):
    data_list = []
    source_paths = []

    for file_found in _files(context, '.json'):
        if not os.path.basename(file_found).startswith('offline_conv_'):
            continue
        relative = context.get_relative_path(file_found)
        source_paths.append(relative)
        raw_data = _load_json(file_found)
        if not isinstance(raw_data, dict):
            continue

        conversation_id = raw_data.get('conversationId', '')

        for message in raw_data.get('messages', []):
            if not isinstance(message, dict):
                continue
            message_text_parts = []
            citations_parts = []

            content = message.get('content', [])
            if isinstance(content, list):
                for part in content:
                    if not isinstance(part, dict):
                        continue
                    part_type = part.get('type', '')
                    if part_type == 'text':
                        if part.get('text'):
                            message_text_parts.append(part['text'])
                    elif part_type == 'citation':
                        title = part.get('title', '')
                        url = part.get('url', '')
                        if title and url:
                            citations_parts.append(f'{title} ({url})')
                        elif url or title:
                            citations_parts.append(url or title)

            data_list.append((
                _iso_to_utc(message.get('createdAt')),
                message.get('author', ''),     # 'human' or 'ai'
                '\n'.join(message_text_parts),
                conversation_id,
                message.get('id', ''),
                message.get('channel', ''),
                ';\n'.join(citations_parts),
                relative,
            ))

    data_headers = (
        ('Created At', 'datetime'),
        'Author',
        'Message',
        'Conversation ID',
        'Message ID',
        'Channel',
        'Citations',
        'Source File',
    )

    return data_headers, data_list, '\n'.join(source_paths)
