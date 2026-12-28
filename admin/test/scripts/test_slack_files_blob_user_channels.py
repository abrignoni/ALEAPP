"""Slack - Files reads a workspace store whose files table has no user, channels or title column, as on hickman_a13,
taking the uploader and the conversation from file_blob. The table schemas are copied from that image; every id, name
and value is an example value."""
import json
import os
import pathlib
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import slack  # pylint: disable=wrong-import-position

SCHEMA = '''
CREATE TABLE messages(
    _id INTEGER PRIMARY KEY AUTOINCREMENT,
    local_id TEXT NOT NULL UNIQUE,
    ts TEXT,
    channel_id TEXT,
    client_msg_id TEXT,
    msg_send_state TEXT,
    ephemeral_msg_type INTEGER,
    calls_room_id TEXT,
    thread_ts TEXT,
    message_json TEXT,
    reply_broadcast INTEGER,
    subtype TEXT,
    user_id TEXT,
    UNIQUE(ts, channel_id) ON CONFLICT REPLACE,
    UNIQUE(client_msg_id) ON CONFLICT REPLACE
);
CREATE TABLE conversation(
    _id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id TEXT NOT NULL UNIQUE ON CONFLICT REPLACE,
    name_or_user TEXT NOT NULL,
    name_or_user_normalized TEXT NOT NULL,
    name_normalized_no_delimiter TEXT,
    type TEXT NOT NULL,
    is_starred INTEGER DEFAULT 0 NOT NULL,
    is_open INTEGER DEFAULT 0 NOT NULL,
    is_member INTEGER,
    priority REAL,
    lastRead TEXT NOT NULL,
    latest TEXT,
    json_blob BLOB NOT NULL
);
CREATE TABLE files(
    id TEXT NOT NULL UNIQUE PRIMARY KEY,
    needs_update INTEGER DEFAULT 1 NOT NULL,
    deleted INTEGER DEFAULT 0 NOT NULL,
    not_found INTEGER DEFAULT 0 NOT NULL,
    access_denied INTEGER DEFAULT 0 NOT NULL,
    not_visible INTEGER DEFAULT 0 NOT NULL,
    file_blob TEXT NOT NULL,
    content TEXT,
    content_html TEXT,
    content_highlight_html TEXT,
    content_highlight_css TEXT,
    has_malware INTEGER DEFAULT 0 NOT NULL
);
'''


class Context:
    def __init__(self, files):
        self.files = files

    def get_files_found(self):
        return self.files

    @staticmethod
    def get_relative_path(path):
        return pathlib.Path(path).name


class SlackFilesBlobTest(unittest.TestCase):
    def test_uploader_and_conversation_from_file_blob(self):
        with tempfile.TemporaryDirectory() as root:
            folder = os.path.join(root, 'data', 'data', 'com.Slack', 'databases')
            os.makedirs(folder)
            db = os.path.join(folder, 'org_T00000000')
            con = sqlite3.connect(db)
            con.executescript(SCHEMA)
            con.execute("INSERT INTO conversation (conversation_id, name_or_user, name_or_user_normalized, type, "
                        "lastRead, json_blob) VALUES ('C0000000001', 'general', 'general', 'channel', '0', '{}')")
            blob = {'id': 'F0000000001', 'created': '1700000000', 'name': 'example.png', 'mimetype': 'image/png',
                    'size': 10, 'user': 'U0000000001', 'channels': ['C0000000001'], 'groups': [], 'ims': []}
            con.execute('INSERT INTO files (id, deleted, file_blob) VALUES (?, 0, ?)',
                        ('F0000000001', json.dumps(blob)))
            con.commit()
            con.close()
            headers, rows, _ = slack.slack_files.__wrapped__(Context([db]))
        row = dict(zip((h[0] if isinstance(h, tuple) else h for h in headers), rows[0]))
        self.assertEqual((len(rows), row['File Name'], row['Uploaded By'], row['Conversation'], row['Deleted']),
                         (1, 'example.png', 'U0000000001', 'general', 'No'))


if __name__ == '__main__':
    unittest.main()
