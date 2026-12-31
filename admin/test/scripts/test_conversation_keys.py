"""Conversations that share a name or a number stay apart in the conversation view.

Every id, name and number is made up.
"""
import os
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import burner, burnerMessages, houseparty, slack, tinder  # noqa: E402

DATE = 1700000000000


def _table(names, rows):
    return {'column_names': names, 'row_count': len(rows),
            'columns': {j: [row[j] for row in rows] for j in range(len(names))}}


class ConversationKeys(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = pathlib.Path(temp.name)

    def _make(self, path, script):
        path = pathlib.Path(os.path.normpath(self.root / 'data/data' / path))
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.executescript(script)
        db.close()

    def _conversations(self, module, artifact):
        """{(key, label): messages} the way the view groups the rows, and the rows."""
        files = [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]
        context = SimpleNamespace(
            get_files_found=lambda: files, get_seeker=lambda: None,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        headers, rows, _ = getattr(module, artifact).__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        view = module.__artifacts_v2__[artifact]['data_views']['conversation']
        rows = [dict(zip(names, row, strict=True)) for row in rows]
        groups = {}
        for row in rows:
            key = (row[view['conversationDiscriminatorColumn']], row[view['conversationLabelColumn']])
            groups.setdefault(key, []).append(row[view['textColumn']])
        for column in view.get('extraColumns', []):
            self.assertIn(column, names)
        return groups

    def test_two_tinder_matches_with_one_name(self):
        self._make('com.tinder/databases/tinder-3.db', f'''
            CREATE TABLE message (id, match_id, to_id, from_id, text, sent_date, is_liked, type,
                                  delivery_status, is_seen, raw_message_data);
            CREATE TABLE `match` (id, person_id);
            CREATE TABLE match_person (id, name);
            INSERT INTO match_person VALUES ('p1', 'Sam'), ('p2', 'Sam');
            INSERT INTO `match` VALUES ('m1', 'p1'), ('m2', 'p2');
            INSERT INTO message VALUES
                ('1', 'm1', 'me', 'p1', 'one', {DATE}, 0, 't', 's', 0, ''),
                ('2', 'm2', 'p2', 'me', 'two', {DATE}, 0, 't', 's', 0, ''),
                ('3', 'm1', 'p1', 'me', 'three', {DATE + 1}, 0, 't', 's', 0, '');''')
        self.assertEqual(self._conversations(tinder, 'tinderMessages'),
                         {('m1', 'Sam'): ['one', 'three'], ('m2', 'Sam'): ['two']})

    def test_two_houseparty_accounts_with_one_name(self):
        note = ['sentAt', 'senderId', 'recipientId', 'content', 'id']
        notes = [('', 'a', 'me', 'one', '1'), ('', 'me', 'b', 'two', '2'), ('', 'me', 'a', 'three', '3')]
        store = str(self.root / 'data/data/com.herzick.houseparty/files/default.realm')
        for account, expected in (
                ([('me',)], {('0:a', 'Sam'): ['one', 'three'], ('0:b', 'Sam'): ['two']}),
                ([], {('0:a / me', 'Sam / me'): ['one', 'three'], ('0:b / me', 'Sam / me'): ['two']})):
            tables = {'class_RealmUser': _table(['id'], account),
                      'class_RealmPublicUser': _table(['id', 'userName'], [('a', 'Sam'), ('b', 'Sam')]),
                      'class_RealmNote': _table(note, notes)}
            with mock.patch.object(houseparty, '_stores', return_value=[(store, tables)]):
                self.assertEqual(self._conversations(houseparty, 'housepartyMessages'), expected)

    def test_one_person_on_two_burner_numbers(self):
        self._make('com.adhoclabs.burner/databases/burners.db', f'''
            CREATE TABLE burners (burner_id, phone_number_id);
            CREATE TABLE contacts (phone_number, name);
            CREATE TABLE messages (date_created, direction, contact_phone_number, message, message_type,
                                   state, send_status, asset_url, voice_url, duration, burner_id);
            INSERT INTO burners VALUES ('b1', '+15550101'), ('b2', '+15550102');
            INSERT INTO messages VALUES
                ({DATE}, 1, '+15550199', 'one', 2, 1, 0, NULL, NULL, 0, 'b1'),
                ({DATE + 1}, 1, '+15550199', 'two', 2, 1, 0, NULL, NULL, 0, 'b2'),
                ({DATE + 2}, 2, '+15550199', 'three', 2, 1, 0, NULL, NULL, 0, 'b1'),
                ({DATE + 3}, 1, '+15550199', 'no burner id', 2, 1, 0, NULL, NULL, 0, NULL),
                ({DATE + 4}, 1, NULL, 'no number', 2, 1, 0, NULL, NULL, 0, 'b1');''')
        self.assertEqual(self._conversations(burner, 'get_burner_communications'),
                         {('0:b1:+15550199', '+15550199'): ['one', 'three'],
                          ('0:b2:+15550199', '+15550199'): ['two'],
                          ('0::+15550199', '+15550199'): ['no burner id'],
                          ('0:b1:', None): ['no number']})

    def test_one_contact_on_two_burner_numbers_in_the_newer_store(self):
        self._make('com.adhoclabs.burner/databases/com.adhoclabs.burner.messages.db', f'''
            CREATE TABLE DbMessage (id, burnerId, contactId, dateCreated, direction, type, state, isRead,
                                    mediaUrl, text);
            CREATE TABLE DbVoicemail (id, audioUrl, duration, transcription);
            INSERT INTO DbMessage VALUES
                ('1', 'b1', '+15550199', {DATE}, 'Inbound', 'Text', NULL, 1, NULL, 'one'),
                ('2', 'b2', '+15550199', {DATE + 1}, 'Inbound', 'Text', NULL, 1, NULL, 'two');''')
        self.assertEqual(self._conversations(burnerMessages, 'get_burnerMessages'),
                         {('0:b1:+15550199', '+15550199'): ['one'],
                          ('0:b2:+15550199', '+15550199'): ['two']})

    def test_one_channel_name_in_two_slack_workspaces(self):
        for team, text in (('T1', 'one'), ('T2', 'two')):
            self._make(f'com.Slack/databases/org_{team}', f'''
                CREATE TABLE messages (ts, channel_id, user_id, subtype, message_json, thread_ts);
                CREATE TABLE conversation (conversation_id, name_or_user, type);
                INSERT INTO conversation VALUES ('C1', 'general', 'PUBLIC');
                INSERT INTO messages VALUES ('1700000000.1', 'C1', 'U1', NULL, '{{"text": "{text}"}}', NULL);''')
        self.assertEqual(self._conversations(slack, 'slack_messages'),
                         {('0:T1:C1', 'general'): ['one'], ('0:T2:C1', 'general'): ['two']})

    def test_two_android_users_with_the_same_ids(self):
        for user in (0, 10):
            folder = f'../user/{user}/com.adhoclabs.burner/databases'
            self._make(f'{folder}/burners.db', f'''
                CREATE TABLE burners (burner_id, phone_number_id);
                CREATE TABLE contacts (phone_number, name);
                CREATE TABLE messages (date_created, direction, contact_phone_number, message, message_type,
                                       state, send_status, asset_url, voice_url, duration, burner_id);
                INSERT INTO messages VALUES
                    ({DATE}, 1, '+15550199', 'user {user}', 2, 1, 0, NULL, NULL, 0, 'b1');''')
            self._make(f'{folder}/com.adhoclabs.burner.messages.db', f'''
                CREATE TABLE DbMessage (id, burnerId, contactId, dateCreated, direction, type, state, isRead,
                                        mediaUrl, text);
                CREATE TABLE DbVoicemail (id, audioUrl, duration, transcription);
                INSERT INTO DbMessage VALUES
                    ('1', 'b1', '+15550199', {DATE}, 'Inbound', 'Text', NULL, 1, NULL, 'user {user}');''')
        expected = {('0:b1:+15550199', '+15550199'): ['user 0'], ('10:b1:+15550199', '+15550199'): ['user 10']}
        self.assertEqual(self._conversations(burner, 'get_burner_communications'), expected)
        self.assertEqual(self._conversations(burnerMessages, 'get_burnerMessages'), expected)

        stores = []
        for user in (0, 10):
            note = _table(['senderId', 'recipientId', 'content'], [('a', 'me', f'user {user}')])
            stores.append((str(self.root / f'data/user/{user}/com.herzick.houseparty/files/default.realm'),
                           {'class_RealmUser': _table(['id'], [('me',)]), 'class_RealmNote': note}))
        with mock.patch.object(houseparty, '_stores', return_value=stores):
            self.assertEqual(self._conversations(houseparty, 'housepartyMessages'),
                             {('0:a', 'a'): ['user 0'], ('10:a', 'a'): ['user 10']})

    def test_raw_image_snapshots_of_two_users_in_one_slack_workspace(self):
        for user, snapshot in ((0, 7), (10, 9)):
            self._make(f'../../lba0/misc_ce/{user}/rollback/{snapshot}/com.Slack/databases/org_T1', f'''
                CREATE TABLE messages (ts, channel_id, user_id, subtype, message_json, thread_ts);
                CREATE TABLE conversation (conversation_id, name_or_user, type);
                INSERT INTO messages VALUES
                    ('1700000000.1', 'C1', 'U1', NULL, '{{"text": "user {user}"}}', NULL);''')
        self.assertEqual(self._conversations(slack, 'slack_messages'),
                         {('lba0/misc_ce/0/rollback/7/com.Slack/databases:T1:C1', 'C1'): ['user 0'],
                          ('lba0/misc_ce/10/rollback/9/com.Slack/databases:T1:C1', 'C1'): ['user 10']})


if __name__ == '__main__':
    unittest.main()
