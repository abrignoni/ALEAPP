__artifacts_v2__ = {
    "claudeAccountInfo": {
        "name": "Claude Account Information",
        "description": "Account information from each cache.json matched for the Claude app, one row per file",
        "author": "Brandon Baye, @AlexisBrignoni, Claude",
        "creation_date": "2026-07-23",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "Timestamps stored as ISO 8601 combined date-time format. "
                 "Display Name is reported as stored. An XML file in the app container also "
                 "holds the email address; that file is not read by this artifact. Every "
                 "matched cache.json is read, and Android User is the user whose storage holds it. "
                 "The two recorded samples each returned one row for user 0.",
        "paths": ('*/com.anthropic.claude/cache/app_start/acc_*/org_*/cache.json'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "s20fe_a13": "1 row",
            "hc_pixel8pro_a17": "1 row",
        },
    },

    "claudeConversations": {
        "name": "Claude Conversations",
        "description": "Conversations in the Claude app's cache, with their stored summary and project",
        "author": "Brandon Baye, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-07-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "Each cachedConversations row holds a JSON object. Conversation Start Time is its created_at "
                 "value, Summary its summary and Project Name its project.name. Summary is text stored with "
                 "the conversation; who or what wrote it is not established here. It was filled on 12 of 14 "
                 "conversations on s20fe_a13 and on none on hc_pixel8pro_a17. Temporary is the is_temporary "
                 "value and Conversation Starred the is_starred value; a value other than 0 or 1 is shown as "
                 "Unknown. What the app does with is_temporary is not established here. Timestamps are ISO "
                 "8601 text, ending in Z on both samples, shown in UTC. Android User is the user whose storage "
                 "holds the database.",
        "paths": ('*/com.anthropic.claude/databases/acc_*_claude_cache.db*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "s20fe_a13": "14 rows",
            "hc_pixel8pro_a17": "1 row",
        },
    },

    "claudeMessages": {
        "name": "Claude Messages",
        "description": "Messages in the Claude app's cache, with the tool calls each one holds",
        "author": "Brandon Baye, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-07-21",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "Each message is joined to its conversation on the conversation uuid so the conversation name "
                 "appears on the row. Message is the text of the message's text blocks, joined with spaces. "
                 "Tool Calls lists each tool_use block as the tool's name and its input, one per line. On "
                 "s20fe_a13 every input is text and is shown as stored; any other input is written as JSON. A "
                 "web or image search shows its query and a memory tool what it was given. What the tool "
                 "returned is not shown. s20fe_a13 has a tool call on 9 of 78 rows. Other Blocks counts the "
                 "remaining block types, such as thinking and tool_result, whose content is not shown. In the "
                 "cache database timestamps are ISO 8601 text, ending in Z on both samples, shown in UTC, and "
                 "First Stored File Name is the first file name in the message's files list, whatever its "
                 "type; later files are not reported, and the module does not look for the file itself. Claude "
                 "1.261124.19 (versionCode 26112419, decompiled) also keeps messages in "
                 "acc_<account>_org_<org>_conversation_snapshots.db, and each snapshot_messages row whose body "
                 "is a JSON object gives one row; a body that is not JSON is logged and skipped. For those "
                 "rows Message Created Time is the body's created_at in Unix milliseconds, blank where the "
                 "body has none or the value is not a positive integer, blocks are taken in index order, and "
                 "First Stored File Name is empty because the record's attachments and files keys are not "
                 "read. The app's serializer names five content kinds (artifact, rest, text, thinking and "
                 "tool); text and rest are read, and the others are only counted. Conversation Name then comes "
                 "from cachedConversations in the claude_cache.db beside the snapshots database. A message "
                 "held in both stores gives one row per store. Neither recorded sample holds a "
                 "conversation_snapshots.db; that path is covered by a unit test on constructed input. Android "
                 "User is the user whose storage holds the database.",
        "paths": ('*/com.anthropic.claude/databases/acc_*_claude_cache.db*',
                  '*/com.anthropic.claude/databases/acc_*_conversation_snapshots.db*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "s20fe_a13": "78 rows",
            "hc_pixel8pro_a17": "8 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation ID",
                "conversationLabelColumn": "Conversation Name",
                "textColumn": "Message",
                "directionColumn": "Sender",
                "directionSentValue": "human",
                "timeColumn": "Message Created Time",
                "senderColumn": "Sender",
            }
        }
    },

    "claudeProjects": {
        "name": "Claude Projects",
        "description": "Parses the project records held in the Claude app's cache database",
        "author": "Brandon Baye, @AlexisBrignoni, Claude",
        "creation_date": "2026-07-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "Project Creator is the creator.full_name value of the project record, as "
                 "stored. "
                 "Timestamps are ISO 8601 combined date-time format. Every matched cache "
                 "database is read, and Android User is the user whose storage holds it.",
        "paths": ('*/com.anthropic.claude/databases/acc_*_claude_cache.db*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "sample_data": {
            "s20fe_a13": "1 row",
            "hc_pixel8pro_a17": "0 rows",
        },
    }
}

import os
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import (
    artifact_processor,
    get_sqlite_db_records,
    json,
    logfunc,
    convert_human_ts_to_utc
)
from scripts.artifacts.storagePathViews import android_user, unique_files


def _cache_files(context, wanted):
    """Every matched file of one kind, with duplicate storage views of a file collapsed."""
    found = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        name = os.path.basename(file_found)
        if wanted == 'cache.json' and name == 'cache.json':
            found.append(file_found)
        elif wanted == 'db' and name.endswith('_claude_cache.db'):
            found.append(file_found)
        elif wanted == 'snapshots' and name.endswith(_SNAPSHOTS):
            found.append(file_found)
    return found


_SNAPSHOTS = '_conversation_snapshots.db'


def _snapshot_time(value):
    '''created_at of a snapshot message, Unix milliseconds, as a UTC datetime.'''
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return None
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(milliseconds=value)
    except OverflowError:
        return None


def _content_blocks(content):
    '''The content items of a cached message, from the JSON array json_extract returns.'''
    try:
        blocks = json.loads(content or '[]')
    except ValueError:
        return []
    return [block for block in blocks if isinstance(block, dict)] if isinstance(blocks, list) else []


def _snapshot_blocks(blocks):
    '''The blocks of a snapshot message, in index order and in the shape of a cached content item.

    A block's content is a "text" item, whose words are the block's own text value, or a
    "rest" item wrapping a server block under "block". Any other kind keeps only its name.'''
    found = []
    if not isinstance(blocks, list):
        return found
    for block in sorted((b for b in blocks if isinstance(b, dict)),
                        key=lambda b: b.get('index') if isinstance(b.get('index'), int) else 0):
        content = block.get('content')
        if not isinstance(content, dict):
            continue
        if content.get('type') == 'text':
            found.append({'type': 'text', 'text': block.get('text')})
        elif content.get('type') == 'rest' and isinstance(content.get('block'), dict):
            found.append(content['block'])
        else:
            found.append({'type': content.get('type')})
    return found


def _message_text(blocks):
    '''(text, tool calls, count of the other block types) of a message's blocks.

    A tool_use block is shown as its tool name and input, one per line. Every other block
    type is counted, not shown.'''
    texts = []
    tools = []
    others = {}
    for block in blocks:
        kind = block.get('type')
        if kind == 'text':
            if isinstance(block.get('text'), str) and block['text']:
                texts.append(block['text'])
        elif kind == 'tool_use':
            tool_input = block.get('input')
            if not isinstance(tool_input, str):
                tool_input = '' if tool_input is None else json.dumps(tool_input, ensure_ascii=False)
            tools.append(': '.join(part for part in (block.get('name') or 'tool_use', tool_input) if part))
        else:
            others[str(kind)] = others.get(str(kind), 0) + 1
    return ' '.join(texts), '\n'.join(tools), '; '.join(f'{kind} {count}' for kind, count in others.items())


def _conversation_names(cache_path):
    names = {}
    if cache_path and os.path.exists(cache_path):
        for uuid, name in get_sqlite_db_records(
                cache_path, "SELECT uuid, json_extract(conversation_json, '$.name') "
                            "FROM cachedConversations"):
            names[uuid] = name
    return names

@artifact_processor
def claudeAccountInfo(context):
    data_list = []
    source_paths = []

    for file_found in _cache_files(context, 'cache.json'):
        relative = context.get_relative_path(file_found)
        try:
            with open(file_found, 'r', encoding='utf-8') as f:
                data = json.load(f)
            account = data['response']['account']
        except (OSError, ValueError, KeyError, TypeError) as error:
            logfunc(f'Claude account cache not read: {relative}: {error}')
            continue
        source_paths.append(relative)
        user = android_user(relative)

        ts = account.get('created_at')
        created_at = convert_human_ts_to_utc(
            ts.replace('T', ' ').replace('Z', '')) if ts else None

        ts = account.get('updated_at')
        updated_at = convert_human_ts_to_utc(
            ts.replace('T', ' ').replace('Z', '')) if ts else None

        data_list.append((
            created_at,
            updated_at,
            account.get('full_name'),
            account.get('display_name'),
            account.get('email_address'),
            user,
        ))

    data_headers = (
        ('Account Created Time', 'datetime'),
        ('Account Updated Time', 'datetime'),
        'Full Name',
        'Display Name',
        'Email Address',
        'Android User',
    )

    return data_headers, data_list, '\n'.join(source_paths)
    
@artifact_processor
def claudeConversations(context):
    data_list = []
    source_paths = []
    
    query = '''
    SELECT
        json_extract(cachedConversations.conversation_json, '$.created_at') as 'Conversation Start Time',
        json_extract(cachedConversations.conversation_json, '$.updated_at') as 'Conversation Updated Time',
        cachedConversations.uuid AS 'Conversation ID',
        json_extract(cachedConversations.conversation_json, '$.name') as 'Conversation Name',
        json_extract(cachedConversations.conversation_json, '$.model') as 'Model',
        CASE json_extract(cachedConversations.conversation_json, '$.is_temporary')
            WHEN 0 THEN 'False'
            WHEN 1 THEN 'True'
            ELSE 'Unknown'
            END AS 'is_temporary',
        CASE json_extract(cachedConversations.conversation_json, '$.is_starred')
            WHEN 0 THEN 'False'
            WHEN 1 THEN 'True'
            ELSE 'Unknown'
            END AS 'Conversation Starred',
        json_extract(cachedConversations.conversation_json, '$.summary') as 'Summary',
        json_extract(cachedConversations.conversation_json, '$.project.name') as 'Project Name'
    FROM cachedConversations
    '''
    
    records = []
    for db_path in _cache_files(context, 'db'):
        relative = context.get_relative_path(db_path)
        source_paths.append(relative)
        user = android_user(relative)
        for db_record in get_sqlite_db_records(db_path, query):
            records.append((*db_record, user))
    for record in records:
        created_at = convert_human_ts_to_utc(
            record[0].replace('T', ' ').replace('Z', '')
            ) if record[0] else None
            
        updated_at = convert_human_ts_to_utc(
            record[1].replace('T', ' ').replace('Z', '')
            ) if record[1] else None
        
        data_list.append((
            created_at,
            updated_at,
            record[2],
            record[3],
            record[4],
            record[7],
            record[8],
            record[5],
            record[6],
            record[-1]
        ))
        
    data_headers = (
        ('Conversation Start Time', 'datetime'),
        ('Conversation Updated Time', 'datetime'),
        'Conversation ID',
        'Conversation Name',
        'Model',
        'Summary',
        'Project Name',
        'Temporary',
        'Conversation Starred',
        'Android User'
    )
    
    return data_headers, data_list, '\n'.join(source_paths)
    
@artifact_processor
def claudeMessages(context):
    data_list = []
    source_paths = []
    
    query = '''
	SELECT
        json_extract(cachedMessages.message_json, '$.created_at') as 'Message Created Time',
        json_extract(cachedMessages.message_json, '$.content') as 'Content',
        json_extract(CachedMessages.message_json, '$.files[0].file_name') as 'First Stored File Name',
        json_extract(cachedMessages.message_json, '$.sender') as 'Sender',
        json_extract(cachedConversations.conversation_json, '$.name') as 'Conversation Name',
        cachedConversations.uuid AS 'Conversation ID'
	FROM cachedMessages
	LEFT JOIN cachedConversations ON cachedConversations.uuid = cachedMessages.conversation_uuid
	'''
    
    records = []
    for db_path in _cache_files(context, 'db'):
        relative = context.get_relative_path(db_path)
        source_paths.append(relative)
        user = android_user(relative)
        for db_record in get_sqlite_db_records(db_path, query):
            records.append((*db_record, user))
    for record in records:
        created_at = convert_human_ts_to_utc(
            record[0].replace('T', ' ').replace('Z', '')
        ) if record[0] else None
        
        text, tools, others = _message_text(_content_blocks(record[1]))
        data_list.append((
            created_at,
            record[3],
            record[4],
            text,
            tools,
            record[2],
            others,
            record[5],
            record[-1],
        ))

    for snapshot_path in _cache_files(context, 'snapshots'):
        relative = context.get_relative_path(snapshot_path)
        source_paths.append(relative)
        user = android_user(relative)
        cache_path = snapshot_path[:-len(_SNAPSHOTS)] + '_claude_cache.db'
        names = _conversation_names(cache_path)
        for conversation_id, message_id, body in get_sqlite_db_records(
                snapshot_path, 'SELECT conversation_id, message_id, body FROM snapshot_messages'):
            try:
                message = json.loads(body)
            except (ValueError, TypeError) as error:
                logfunc(f'Claude snapshot message {message_id} not read: {relative}: {error}')
                continue
            if not isinstance(message, dict):
                continue
            text, tools, others = _message_text(_snapshot_blocks(message.get('blocks')))
            data_list.append((
                _snapshot_time(message.get('created_at')),
                message.get('sender', ''),
                names.get(conversation_id, ''),
                text,
                tools,
                '',
                others,
                conversation_id,
                user,
            ))

    data_headers = (
        ('Message Created Time', 'datetime'),
        'Sender',
        'Conversation Name',
        'Message',
        'Tool Calls',
        'First Stored File Name',
        'Other Blocks',
        'Conversation ID',
        'Android User',
    )
    
    return data_headers, data_list, '\n'.join(source_paths)

@artifact_processor
def claudeProjects(context):
    data_list = []
    source_paths = []
    
    query = '''
    SELECT
        json_extract(cachedProjects.project_json, '$.created_at') as 'Project Created Time',
        json_extract(cachedProjects.project_json, '$.updated_at') as 'Project Updated Time',
        json_extract(cachedProjects.project_json, '$.name') as 'Project Name',
        json_extract(cachedProjects.project_json, '$.description') as 'Project Description',
        json_extract(cachedProjects.project_json, '$.creator.full_name') as 'Project Creator',
        CASE json_extract(cachedProjects.project_json, '$.is_starred') 
            WHEN 0 THEN 'False'
            WHEN 1 THEN 'True'
            ELSE 'Unknown'
        END AS 'Project Starred',
        json_extract(cachedProjects.project_json, '$.docs_count') as 'Number of Documents',
        json_extract(cachedProjects.project_json, '$.files_count') as 'Number of Files'
    FROM cachedProjects
    '''
    
    records = []
    for db_path in _cache_files(context, 'db'):
        relative = context.get_relative_path(db_path)
        source_paths.append(relative)
        user = android_user(relative)
        for db_record in get_sqlite_db_records(db_path, query):
            records.append((*db_record, user))
    for record in records:
        created_at = convert_human_ts_to_utc(
            record[0].replace('T', ' ').replace('Z', '')
            ) if record[0] else None
            
        updated_at = convert_human_ts_to_utc(
            record[1].replace('T', ' ').replace('Z', '')
            ) if record[1] else None
        
        data_list.append((
            created_at,
            updated_at,
            record[2],
            record[3],
            record[4],
            record[5],
            record[6],
            record[7],
            record[-1]
        ))
        
    data_headers = (
        ('Project Created Time', 'datetime'),
        ('Project Updated Time', 'datetime'),
        'Project Name',
        'Project Description',
        'Project Creator',
        'Project Starred',
        'Number of Documents',
        'Number of Files',
        'Android User'
    )
    
    return data_headers, data_list, '\n'.join(source_paths)
