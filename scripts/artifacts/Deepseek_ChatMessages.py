import json
import math
import re
import sqlite3
from collections import Counter

from scripts.artifacts.Deepseek_ChatInfo import CHAT_DATABASE, read_databases, utc_seconds
from scripts.ilapfuncs import artifact_processor, logfunc

__artifacts_v2__ = {
    "deepseek_chat_messages": {
        "name": "Deepseek Chat Messages",
        "description": "Deepseek chat messages from the chat_session_messages tables: chat title, role, inserted_at value and the "
                       "text of the REQUEST and RESPONSE fragments.",
        "author": "RicardoBentoSantos, @AlexisBrignoni, Claude",
        "creation_date": "2026-05-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "Timestamp is inserted_at read as Unix seconds and shown in UTC. The unit and what inserted_at marks "
                 "were not checked against the app's code or a real database, so Inserted At (as stored) shows the "
                 "value as text; Timestamp is blank when it is empty, zero or cannot be read as Unix seconds. Chat is the title of the chat_session_list row whose id "
                 "equals the end of the message table's name (chat_session_messages_<id>), any character other than an "
                 "ASCII letter or digit read as an underscore; that the two match this way was taken from the names and "
                 "not checked against data. With no such row, an empty title, or two rows that match, Chat is the "
                 "table name. Direction is Outgoing when the role is exactly USER, Incoming for any other role and "
                 "blank with no role; the role values the app stores were not checked against its code or data, so "
                 "read it together with Role. Chat Key, which the conversation view groups by, is the Android "
                 "user, the database's file name and the table name. Fragment types other than "
                 "REQUEST and RESPONSE are left out. When the fragments value cannot be parsed, the whole value is "
                 "reported as stored. When an extraction holds the same database under more than one storage path and "
                 "the copies differ, each is read and a row they share is reported once. A copy in a rollback folder is read "
                 "as a file of its own. Android User is taken from the folder the database sits in (data/data is user 0) and is "
                 "blank when that names no user.",
        "paths": ('*/com.deepseek.chat/databases/deepseek_chat_*.db*',),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "message",
        "multiline_columns": ["Message Content"],
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Chat Key",
                "conversationLabelColumn": "Chat",
                "textColumn": "Message Content",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Role"
            }
        }
    }
}

_PREFIX = 'chat_session_messages_'


def _sort_time(value):
    """A sort key for inserted_at. A value that is not a finite number sorts first."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0
    return number if math.isfinite(number) else 0


def extract_content_from_fragments(fragments):
    """The text of the REQUEST and RESPONSE fragments, or the stored value when it cannot be parsed."""
    if not fragments:
        return ''
    try:
        return '\n\n'.join(item.get('content') or '' for item in json.loads(fragments)
                           if item.get('type') in ('REQUEST', 'RESPONSE'))
    except (AttributeError, RecursionError, TypeError, ValueError):
        return str(fragments)


def _key(value):
    return re.sub(r'[^0-9A-Za-z]', '_', str(value))


def _titles(db):
    """{chat id as it can appear in a table name: title}; an id that stands for two chats is left out."""
    try:
        sessions = db.execute('SELECT id, title FROM chat_session_list').fetchall()
    except sqlite3.Error as error:
        logfunc(f'Deepseek: chat titles not read: {error}')
        return {}
    keys = Counter(_key(chat) for chat, _title in sessions)
    return {_key(chat): title for chat, title in sessions if title and keys[_key(chat)] == 1}


def _messages(db, name, user):
    titles = _titles(db)
    tables = [table for (table,) in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
              if table.startswith(_PREFIX)]
    for table in tables:
        try:
            rows = db.execute(f'SELECT role, inserted_at, fragments FROM "{table}"').fetchall()
        except sqlite3.Error as error:
            logfunc(f'Deepseek: a message table could not be read: {error}')
            continue
        for role, inserted, fragments in sorted(rows, key=lambda row: _sort_time(row[1])):
            direction = 'Outgoing' if role == 'USER' else 'Incoming' if role else ''
            yield (utc_seconds(inserted), direction, role, titles.get(_key(table[len(_PREFIX):]), table),
                   extract_content_from_fragments(fragments), f'{user}/{name}/{table}', '' if inserted is None else str(inserted))


@artifact_processor
def deepseek_chat_messages(context):
    data_headers = (('Timestamp', 'datetime'), 'Direction', 'Role', 'Chat', 'Message Content', 'Chat Key',
                    'Inserted At (as stored)', 'Android User')
    data_list, source_path = read_databases(context, CHAT_DATABASE, _messages)
    return data_headers, data_list, source_path
