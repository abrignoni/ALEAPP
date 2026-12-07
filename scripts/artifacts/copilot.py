# Microsoft Copilot App (com.microsoft.copilot)
# Author: @dollyaswin
#
# Tested with the following versions:
# 2026-05-09: Android 10, App 30.0.440505001
#
# Requirements: json, xml

__artifacts_v2__ = {
    "copilot_account": {
        "name": "Copilot - Account",
        "description": "Accounts signed in to the Microsoft Copilot app, from the OneAuth account store.",
        "author": "@dollyaswin",
        "version": "0.6",
        "creation_date": "2026-05-09",
        "last_update_date": "2026-12-08",
        "requirements": "xml, json",
        "category": "AI Assistants",
        "notes": ("Read from shared_prefs/com.microsoft.oneauth.accounts.xml. Each preference holds one "
                  "account as JSON. Token Issued and Token Expiry are the iat and exp values stored "
                  "inside its additional_properties JSON. Token Expiry is the stored expiry time of "
                  "the cached token; it can lie after the extraction time, so it does not show that "
                  "the token had expired. Tested on Android 10, app 30.0.440505001."),
        "paths": ('*/com.microsoft.copilot/shared_prefs/com.microsoft.oneauth.accounts.xml',),
        "output_types": "standard",
        "artifact_icon": "user"
    },
    "copilot_sessions": {
        "name": "Copilot - Sessions",
        "description": "Conversation sessions listed by the Microsoft Copilot app.",
        "author": "@dollyaswin",
        "version": "0.6",
        "creation_date": "2026-05-09",
        "last_update_date": "2026-12-08",
        "requirements": "json",
        "category": "AI Assistants",
        "notes": ("Read from files/offline_cache/offline_sessions.json. The Session ID matches the "
                  "Conversation ID in Copilot - Conversations. Is Pinned and Has Unread Messages are "
                  "blank when the session has no such field. On the test device (OnePlus 5T, "
                  "Android 10, app 30.0.440505001) these fields were empty in every session: "
                  "continuedAt, group, url."),
        "paths": ('*/com.microsoft.copilot/files/offline_cache/offline_sessions.json',),
        "output_types": "standard",
        "artifact_icon": "list"
    },
    "copilot_sessions_conversation": {
        "name": "Copilot - Conversations",
        "description": "Messages of Microsoft Copilot conversations cached by the app (the Author column indicates human or ai).",
        "author": "@dollyaswin",
        "version": "0.6",
        "creation_date": "2026-05-09",
        "last_update_date": "2026-12-08",
        "requirements": "json",
        "category": "AI Assistants",
        "notes": ("Read from files/offline_cache/offline_conv_<conversation id>.json, one file per "
                  "conversation. Conversation Title is the title of the session with the same id in "
                  "offline_sessions.json in the same folder; it is blank when the conversation is not "
                  "listed there. Text parts are joined into Message and citation parts into Citations. "
                  "Every other part is counted by type in Other Parts, and any prompt or URL value it "
                  "holds, to 32 levels of nesting, is listed in Other Part Details; the rest of such a part is not read. "
                  "Channel is reported as stored. On the test device (OnePlus 5T, Android 10, app "
                  "30.0.440505001) every message had channel web or ios, none android, so the channel "
                  "does not show that a message was typed on this phone, and whether it was is not "
                  "established."),
        "paths": ('*/com.microsoft.copilot/files/offline_cache/offline_conv_*.json',
                  '*/com.microsoft.copilot/files/offline_cache/offline_sessions.json'),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation ID",
                "conversationLabelColumn": "Conversation Title",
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
from scripts.artifacts.storagePathViews import canonical_path, unique_files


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


def _folder_key(context, path):
    """Storage-view independent key of the folder that holds path.

    data/data/<pkg>, data/user/0/<pkg> and data_mirror/data_ce/<volume>/0/<pkg> give the
    same key, while another Android user (data/user/10/<pkg>) gets its own.
    """
    folder = os.path.dirname(str(context.get_relative_path(path)).replace('\\', '/'))
    return canonical_path(folder + '/')[0]


def _load_json(path):
    try:
        # utf-8-sig also accepts a file that starts with a UTF-8 byte order mark
        with open(path, 'r', encoding='utf-8-sig') as json_file:
            return json.load(json_file)
    except (OSError, ValueError, RecursionError) as error:
        # RecursionError: nesting deeper than the JSON decoder can follow
        logfunc(f'Copilot: file not read: {path}: {type(error).__name__}: {error}')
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
            except (ValueError, TypeError, RecursionError) as error:
                logfunc(f'Copilot: account entry not read in {relative}: {type(error).__name__}')
                continue
            if not isinstance(account_data, dict):
                continue

            # additional_properties is a second JSON level holding the token iat and exp
            token_issued = None
            token_expiry = None
            try:
                additional_props = json.loads(account_data.get('additional_properties') or '{}')
                if additional_props.get('iat'):
                    token_issued = convert_unix_ts_to_utc(int(additional_props['iat']))
                if additional_props.get('exp'):
                    token_expiry = convert_unix_ts_to_utc(int(additional_props['exp']))
            except (ValueError, TypeError, AttributeError, RecursionError):
                pass

            data_list.append((
                token_issued,
                token_expiry,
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
        ('Token Expiry', 'datetime'),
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

        sessions = raw_data.get('sessions')
        if not isinstance(sessions, list):
            logfunc(f'Copilot: no sessions list in {relative}')
            continue
        for session in sessions:
            if not isinstance(session, dict):
                continue
            data_list.append((
                _iso_to_utc(session.get('updatedAt')),
                _iso_to_utc(session.get('continuedAt')),
                session.get('id', ''),
                session.get('title', ''),
                session.get('type', ''),
                session.get('isPinned'),            # None when the app wrote no value
                session.get('url') or '',
                session.get('group') or '',
                session.get('hasUnreadMessages'),   # None when the app wrote no value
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

DETAIL_KEY_WORDS = ('prompt', 'url', 'uri')


def _part_details(node, path='', depth=0):
    """Prompt and URL string values anywhere in a non-text part, as 'key=value'."""
    found = []
    if depth > 32:
        return found
    if isinstance(node, dict):
        for key, value in node.items():
            name = f'{path}.{key}' if path else str(key)
            if isinstance(value, str):
                if value and any(word in str(key).lower() for word in DETAIL_KEY_WORDS):
                    found.append(f'{name}={value}')
            else:
                found.extend(_part_details(value, name, depth + 1))
    elif isinstance(node, list):
        key = path.rsplit('.', 1)[-1].lower()
        for value in node:
            if isinstance(value, str):  # a list of strings under a prompt or URL field
                if value and any(word in key for word in DETAIL_KEY_WORDS):
                    found.append(f'{path}={value}')
            else:
                found.extend(_part_details(value, path, depth + 1))
    return found


def _session_titles(context):
    """{(folder key, session id): title} from every offline_sessions.json found.

    The folder key is the canonical storage-view key, so a session list and a conversation
    file of one Android user match whichever storage view each was found under, and a
    second Android user's titles stay apart.
    """
    titles = {}
    for file_found in _files(context, 'offline_sessions.json'):
        raw_data = _load_json(file_found)
        sessions = raw_data.get('sessions') if isinstance(raw_data, dict) else None
        if not isinstance(sessions, list):
            continue
        folder = _folder_key(context, file_found)
        for session in sessions:
            if isinstance(session, dict) and session.get('id'):
                titles[(folder, session['id'])] = session.get('title') or ''
    return titles


@artifact_processor
def copilot_sessions_conversation(context):
    data_list = []
    source_paths = []
    titles = _session_titles(context)

    for file_found in _files(context, '.json'):
        if not os.path.basename(file_found).startswith('offline_conv_'):
            continue
        relative = context.get_relative_path(file_found)
        source_paths.append(relative)
        raw_data = _load_json(file_found)
        if not isinstance(raw_data, dict):
            continue

        conversation_id = raw_data.get('conversationId', '')
        conversation_title = titles.get((_folder_key(context, file_found), conversation_id), '')

        messages = raw_data.get('messages')
        if not isinstance(messages, list):
            logfunc(f'Copilot: no messages list in {relative}')
            continue
        for message in messages:
            if not isinstance(message, dict):
                continue
            message_text_parts = []
            citations_parts = []
            other_counts = {}
            other_details = []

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
                    else:
                        label = str(part_type) if part_type else 'unknown'
                        other_counts[label] = other_counts.get(label, 0) + 1
                        other_details.extend(f'{label}: {d}' for d in _part_details(part))

            data_list.append((
                _iso_to_utc(message.get('createdAt')),
                message.get('author', ''),     # 'human' or 'ai'
                conversation_title,
                '\n'.join(message_text_parts),
                conversation_id,
                message.get('id', ''),
                message.get('channel', ''),
                ';\n'.join(citations_parts),
                '; '.join(f'{k} {v}' for k, v in other_counts.items()),
                ';\n'.join(other_details),
                relative,
            ))

    data_headers = (
        ('Created At', 'datetime'),
        'Author',
        'Conversation Title',
        'Message',
        'Conversation ID',
        'Message ID',
        'Channel',
        'Citations',
        'Other Parts',
        'Other Part Details',
        'Source File',
    )

    return data_headers, data_list, '\n'.join(source_paths)
