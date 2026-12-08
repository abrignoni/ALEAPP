"""chatgpt: the storage views of the app folder read once.

The files are synthetic, written here, so no value comes from an extraction. The cases are the
same cached picture and the same conversations database under both data/data and data/user/0
(read once), a file that is not a picture (not listed, as before), and a second Android user's
database (kept).
"""
import json
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from PIL import Image

from scripts.artifacts import chatgpt as module

PACKAGE = 'com.openai.chatgpt'


class ChatGPTTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _context(self, paths):
        return SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                               get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix()
                               if p else '')

    def _cache_file(self, prefix, name, content=None):
        path = self.root / prefix / PACKAGE / 'cache' / 'files' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if content is None:
            Image.new('RGB', (4, 4), (255, 0, 0)).save(path, 'PNG')
        else:
            path.write_bytes(content)
        return path

    def _database(self, prefix):
        path = self.root / prefix / PACKAGE / 'databases' / 'user-abc_conversations.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE DBConversation (id TEXT, conversation TEXT)')
        con.execute('INSERT INTO DBConversation VALUES (?, ?)', ('row-1', json.dumps({
            'id': 'conv-1', 'remote_id': 'remote-1', 'creation_date': '2024-01-02T03:04:05Z',
            'modification_date': '2024-01-02T04:05:06Z', 'title': 'Synthetic title',
            'moderation_results': None, 'gizmo_id': None, 'has_title': True})))
        con.commit()
        con.close()
        return path

    def test_cached_picture_under_two_views_is_listed_once(self):
        paths = [self._cache_file('data/data', 'a.png'),
                 self._cache_file('data/data', 'd.bin', b'not a picture'),
                 self._cache_file('data/user/0', 'a.png')]
        with mock.patch.object(module, 'check_in_media', side_effect=lambda path, name: 'media-' + name):
            headers, rows, source = module.get_chatgpt_media.__wrapped__(self._context(paths))

        self.assertEqual(headers, (('Thumbnail', 'media'), 'Filename', 'Location'))
        cache = f'data/data/{PACKAGE}/cache/files'
        self.assertEqual(rows, [('media-a.png', 'a.png', f'{cache}/a.png')])
        self.assertEqual(source, f'data/data/{PACKAGE}/cache')

    def test_conversations_database_under_two_views_is_read_once(self):
        paths = [self._database('data/data'), self._database('data/user/0')]
        headers, rows, source = module.get_chatgpt.__wrapped__(self._context(paths))

        self.assertEqual(headers[:3], (('Creation Date', 'datetime'), ('Modification Date', 'datetime'), 'Account'))
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row[2], 'user-abc')
        self.assertEqual(str(row[0]), '2024-01-02 03:04:05+00:00')
        self.assertEqual(row[3], 'Synthetic title')
        self.assertEqual(row[6:9], ('row-1', 'conv-1', 'remote-1'))
        self.assertEqual(source, f'data/data/{PACKAGE}/databases/user-abc_conversations.db')

    def test_a_second_android_user_keeps_its_own_rows(self):
        paths = [self._database('data/data'), self._database('data/user/10')]
        _, rows, _ = module.get_chatgpt.__wrapped__(self._context(paths))
        self.assertEqual(len(rows), 2)


if __name__ == '__main__':
    unittest.main()
