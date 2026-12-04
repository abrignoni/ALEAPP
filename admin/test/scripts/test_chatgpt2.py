"""chatgpt2: every Android user's conversations database read, each storage view once.

The databases are synthetic, written here, so no value comes from an extraction. The cases
are one database under both data/data and data/user/0 (read once), a second Android user's
database under data/user/10 (read, with its own Account and Android User), and the widened
path pattern.
"""
import fnmatch
import json
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import chatgpt2 as module

PACKAGE = 'com.openai.chatgpt'


class ChatGPT2Tests(unittest.TestCase):

    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _context(self, paths):
        return SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                               get_relative_path=lambda p: Path(p).relative_to(self.root).as_posix()
                               if p else '')

    def _database(self, prefix, account, text):
        name = f'{account}_conversations.db' if account else 'conversations.db'
        path = self.root / prefix / PACKAGE / 'databases' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE DBConversation (id TEXT PRIMARY KEY, conversation TEXT)')
        con.execute('CREATE TABLE DBMessageChunk (messageId TEXT, chunkIndex INTEGER, chunk BLOB, '
                    'PRIMARY KEY(messageId, chunkIndex))')
        con.execute('INSERT INTO DBConversation VALUES (?, ?)', ('conv-1', json.dumps({'title': 'Title'})))
        message = json.dumps({'role': 'User', 'conversation_id': 'conv-1',
                              'created_date': '2026-01-01T00:00:00Z', 'content': {'content': text}})
        con.execute('INSERT INTO DBMessageChunk VALUES (?, ?, ?)', ('m-1', 0, message.encode('utf-8')))
        con.commit()
        con.close()
        return path

    def test_two_views_read_once_and_a_second_user_kept(self):
        paths = [self._database('data/data', 'user-abc', 'owner text'),
                 self._database('data/user/0', 'user-abc', 'owner text'),
                 self._database('data/user/10', 'user-xyz', 'second user text')]
        headers, (rows, _), source = module.get_chatpgt2.__wrapped__(self._context(paths))

        self.assertEqual(headers[-2:], ('Account', 'Android User'))
        owner = f'data/data/{PACKAGE}/databases/user-abc_conversations.db'
        second = f'data/user/10/{PACKAGE}/databases/user-xyz_conversations.db'
        self.assertEqual([(r[2], r[3], r[4], r[8], r[9]) for r in rows],
                         [('User', 'Title', 'owner text', 'user-abc', '0'),
                          ('User', 'Title', 'second user text', 'user-xyz', '10')])
        self.assertEqual(source, f'{paths[0]}\n{paths[2]}')
        self.assertEqual([Path(p).relative_to(self.root).as_posix() for p in source.split('\n')], [owner, second])

    def test_pattern_matches_every_android_user(self):
        pattern = module.__artifacts_v2__['get_chatpgt2']['paths'][0]
        for path in (f'x/data/data/{PACKAGE}/databases/user-abc_conversations.db',
                     f'x/data/user/10/{PACKAGE}/databases/user-abc_conversations.db'):
            self.assertTrue(fnmatch.fnmatch(path, pattern), path)
        self.assertTrue(fnmatch.fnmatch(f'x/data/data/{PACKAGE}/databases/conversations.db', pattern))

    def test_a_database_with_no_account_prefix_is_read_with_a_blank_account(self):
        paths = [self._database('data/data', '', 'legacy text')]
        _, (rows, _), _ = module.get_chatpgt2.__wrapped__(self._context(paths))
        self.assertEqual([(r[4], r[8], r[9]) for r in rows], [('legacy text', '', '0')])

    def test_a_database_that_gave_no_rows_is_not_in_the_source_paths(self):
        empty = self._database('data/data', 'user-abc', 'text')
        con = sqlite3.connect(empty)
        con.execute('DELETE FROM DBMessageChunk')
        con.commit()
        con.close()
        _, (rows, _), source = module.get_chatpgt2.__wrapped__(self._context([empty]))
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
