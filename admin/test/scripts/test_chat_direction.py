"""Direction and conversation columns of the GroupMe, Teams, Wire and TextNow messages.

All names, IDs and texts are invented.
"""
import fnmatch
import sqlite3
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import groupMe, teams, textnow, wireMessenger  # noqa: E402

ACCOUNT = groupMe.ACCOUNT_KEY
SELF_ID = '00000000-0000-4000-8000-000000000001'
OTHER_ID = '00000000-0000-4000-8000-000000000002'


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return sorted(str(path) for path in self.root.rglob('*') if path.is_file())

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


def database(path, *statements):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    for statement in statements:
        db.execute(statement)
    db.commit()
    db.close()


def mmkv(path, entries):
    def item(raw):
        return bytes([len(raw)]) + raw
    body = b''.join(item(key.encode()) + item(item(value.encode())) for key, value in entries.items())
    body = b'\xff\xff\xff\x07' + body
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack('<I', len(body)) + body + bytes(64))


def column(result, name):
    headers = [header[0] if isinstance(header, tuple) else header for header in result[0]]
    return [row[headers.index(name)] for row in result[1]]


class ChatDirection(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = Path(holder.name)
        self.context = Context(self.root)

    # GroupMe

    def groupme(self, folder):
        database(folder / 'databases/groupme.db',
                 'CREATE TABLE groups (group_id, name)', 'CREATE TABLE chats (user_id, name)',
                 'CREATE TABLE messages (created_at, user_id, conversation_id, is_system, message_text)',
                 "INSERT INTO groups VALUES ('900', 'Test Group')", "INSERT INTO chats VALUES ('22', 'Other')",
                 "INSERT INTO messages VALUES (1, '11', '900', 0, 'a'), (2, '22', '900', 0, 'b'), "
                 "(3, 'system', '900', 1, 'c'), (4, '22', '22', 0, 'd'), (5, '11', '33', 0, 'e')")

    def tray(self, folder, user):
        database(folder / 'databases/tray.db', 'CREATE TABLE TrayPreferences (KEY, VALUE)',
                 f"INSERT INTO TrayPreferences VALUES ('{ACCOUNT}USER_ID', '{user}'), ('{ACCOUNT}USER_NAME', 'Owner'), "
                 f"('{ACCOUNT}ACCESS_TOKEN', 'secret')")

    def test_groupme_from_tray(self):
        app = self.root / 'data/data/com.groupme.android'
        self.groupme(app)
        self.tray(app, '11')
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual(column(result, 'Direction'), ['Outgoing', 'Incoming', '', 'Incoming', 'Outgoing'])
        self.assertEqual(column(result, 'Conversation'), ['Test Group'] * 3 + ['Other', '33'])
        self.assertIn('tray.db', result[2])
        account = groupMe.groupme_account.__wrapped__(self.context)
        self.assertEqual(account[1], [('11', 'Owner', '', '')])

    def test_groupme_prefers_mmkv(self):
        app = self.root / 'data/data/com.groupme.android'
        self.groupme(app)
        self.tray(app, '22')
        mmkv(app / 'files/mmkv/mmkv.default', {ACCOUNT + 'USER_ID': '11'})
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual(column(result, 'Direction')[:2], ['Outgoing', 'Incoming'])

    def test_groupme_without_a_chats_table_keeps_its_messages(self):
        app = self.root / 'data/data/com.groupme.android'
        self.groupme(app)
        self.tray(app, '11')
        database(app / 'databases/groupme.db', 'DROP TABLE chats')
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual(column(result, 'Conversation'), ['Test Group'] * 3 + ['22', '33'])

    def test_groupme_with_a_damaged_tray_keeps_its_messages(self):
        app = self.root / 'data/data/com.groupme.android'
        self.groupme(app)
        (app / 'databases/tray.db').write_bytes(b'not a database' * 100)
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual(column(result, 'Direction'), [''] * 5)

    def test_groupme_collects_the_mmkv_length_file(self):
        name = 'data/data/com.groupme.android/files/mmkv/mmkv.default.crc'
        for artifact in ('get_groupMe_chat', 'groupme_account'):
            paths = groupMe.__artifacts_v2__[artifact]['paths']
            self.assertTrue(any(fnmatch.fnmatch('/' + name, pattern) for pattern in paths))

    def test_groupme_owner_is_not_taken_from_another_user(self):
        self.groupme(self.root / 'data/data/com.groupme.android')
        self.tray(self.root / 'data/user/10/com.groupme.android', '11')
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual(set(column(result, 'Direction')), {''})

    # Teams

    def teams(self, folder, active):
        database(folder / 'databases/SkypeTeams.db',
                 'CREATE TABLE User (mri, objectId, displayName)', 'CREATE TABLE Conversation (conversationId, displayName)',
                 'CREATE TABLE Message (arrivalTime, userDisplayName, content, deleteTime, conversationId, messageId, '
                 '"from", messageType)',
                 "INSERT INTO User VALUES ('8:me', 'id-me', 'Owner'), ('8:other', 'id-other', 'Other')",
                 "INSERT INTO Message VALUES (1000, 'Owner', 'a', 0, 'c1', 1, '8:me', 'Text'), "
                 "(2000, NULL, 'b', 0, 'c1', 2, '8:other', 'Text'), "
                 "(3000, NULL, 'c', 0, 'c1', 3, '19:c1', 'ThreadActivity/AddMember')")
        if active:
            prefs = folder / 'shared_prefs/com.microsoft.teams_app_preferences.xml'
            prefs.parent.mkdir(parents=True)
            prefs.write_text(f'<map><string name="Active_User_global">{active}</string></map>', encoding='utf-8')

    def test_teams(self):
        self.teams(self.root / 'data/data/com.microsoft.teams', 'id-me')
        self.teams(self.root / 'data/user/10/com.microsoft.teams', 'id-other')
        result = teams.get_teams.__wrapped__(self.context)
        self.assertEqual(column(result, 'Direction'), ['Outgoing', 'Incoming', '', 'Incoming', 'Outgoing', ''])
        self.assertEqual(column(result, 'Conversation'), ['Other'] * 3 + ['Owner'] * 3)
        self.assertEqual(column(result, 'Sender Name')[1], 'Other')
        self.assertEqual(column(result, 'Android User'), ['0'] * 3 + ['10'] * 3)
        self.assertEqual(column(result, 'Conversation Key'), ['0:c1'] * 3 + ['10:c1'] * 3)

    def test_teams_without_an_active_account(self):
        self.teams(self.root / 'data/data/com.microsoft.teams', None)
        self.assertEqual(set(column(teams.get_teams.__wrapped__(self.context), 'Direction')), {''})

    # Wire

    def test_wire(self):
        app = self.root / 'data/data/com.wire'
        prefs = app / 'shared_prefs/com.wire.preferences.xml'
        prefs.parent.mkdir(parents=True)
        prefs.write_text(f'<map><string name="active_account">{SELF_ID}</string></map>', encoding='utf-8')
        database(app / 'databases' / SELF_ID,
                 'CREATE TABLE Users (_id, name)', 'CREATE TABLE Conversations (_id, name)',
                 'CREATE TABLE Likings (message_id, user_id, "action", "timestamp")',
                 'CREATE TABLE Messages (_id, conv_id, msg_type, user_id, content, time, duration)',
                 'CREATE TABLE MsgDeletion (message_id, timestamp)',
                 f"INSERT INTO Users VALUES ('{SELF_ID}', 'Owner'), ('{OTHER_ID}', 'Other')",
                 f"INSERT INTO Conversations VALUES ('{OTHER_ID}', ''), ('g1', 'Test Group')",
                 f"INSERT INTO Messages VALUES ('m1', '{OTHER_ID}', 'Text', '{SELF_ID}', '[]', 1000, NULL), "
                 f"('m2', '{OTHER_ID}', 'SuccessfulCall', '{OTHER_ID}', '[]', 2000, 85000), "
                 f"('m3', 'g1', 'StartedUsingDevice', '{SELF_ID}', '[]', 3000, NULL)",
                 "INSERT INTO MsgDeletion VALUES ('m4', 4000)")
        other = self.root / 'data/user/10/com.wire/shared_prefs/com.wire.preferences.xml'
        other.parent.mkdir(parents=True)
        other.write_text(f'<map><string name="active_account">{OTHER_ID}</string></map>', encoding='utf-8')
        result = wireMessenger.get_wire_messages.__wrapped__(self.context)
        self.assertEqual(result[2], f'{app / "databases" / SELF_ID}\n{prefs}')
        self.assertEqual(column(result, 'Direction'), ['Outgoing', 'Incoming', '', ''])
        self.assertEqual(column(result, 'Conversation'), ['Other', 'Other', 'Test Group', ''])
        self.assertEqual(column(result, 'Message Type')[3], 'Deleted')
        self.assertEqual({len(row) for row in result[1]}, {len(result[0])})

    # TextNow

    def test_textnow_thread_is_the_contact(self):
        database(self.root / 'data/data/com.enflick.android.TextNow/databases/textnow_data.db',
                 'CREATE TABLE messages (message_id, contact_value, contact_name, message_direction, message_type, '
                 'message_text, READ, DATE, attach)',
                 'CREATE TABLE groups (contact_value)', 'CREATE TABLE group_members (contact_value, member_contact_value)',
                 "INSERT INTO messages VALUES (1, '+1', 'Other', 1, 1, 'a', 1, 1000, ''), "
                 "(2, '+1', 'Other', 2, 1, 'b', 1, 2000, '')")
        result = textnow.get_textnow_messages.__wrapped__(self.context)
        self.assertEqual(column(result, 'Thread ID'), ['+1', '+1'])
        self.assertEqual(column(result, 'Conversation Key'), ['0:+1', '0:+1'])
        self.assertEqual(column(result, 'Direction'), ['Incoming', 'Outgoing'])


if __name__ == '__main__':
    unittest.main()
