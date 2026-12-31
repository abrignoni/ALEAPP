"""The conversation view of Telegram - Messages, on constructed databases.

No image in the artifact's sample_data has messages in two databases, so what keeps two
accounts and two Android users apart is checked here. Every id and name is made up.
"""
import sqlite3
import struct
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import telegramAndroid

DATE = 1700000000
PEER_ID = 4444400002
PACKAGE = 'org.telegram.messenger'
VIEW = telegramAndroid.__artifacts_v2__['get_telegramMessages']['data_views']['conversation']


def _u32(value):
    return struct.pack('<I', value)


def _text_message(text):
    """TL_message 0x9815CEC8 with no optional field ahead of its text."""
    raw = text.encode('utf-8')
    field = bytes([len(raw)]) + raw
    field += b'\x00' * (-len(field) % 4)
    return (_u32(0x9815CEC8) + _u32(0) + _u32(0) + _u32(7)
            + _u32(0x59511722) + struct.pack('<q', PEER_ID) + _u32(DATE) + field)


SERVICE = (_u32(0x2B085862) + _u32(0) + _u32(9) + _u32(0x59511722) + struct.pack('<q', PEER_ID)
           + _u32(DATE) + _u32(0x4792929B))


def _database(path, rows):
    """rows: (mid, uid, out, record)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE dialogs(did INTEGER PRIMARY KEY)')
    con.execute('CREATE TABLE users(uid INTEGER PRIMARY KEY, name TEXT)')
    con.execute('CREATE TABLE chats(uid INTEGER PRIMARY KEY, name TEXT)')
    con.execute('CREATE TABLE messages_v2(mid INTEGER, uid INTEGER, read_state INTEGER, '
                'date INTEGER, data BLOB, out INTEGER, PRIMARY KEY(mid, uid))')
    con.execute('INSERT INTO users VALUES (?, ?)', (PEER_ID, 'Other Person;;;other'))
    con.executemany('INSERT INTO messages_v2 VALUES (?, ?, 1, ?, ?, ?)',
                    [(mid, uid, DATE, record, out) for mid, uid, out, record in rows])
    con.commit()
    con.close()


class TelegramConversationView(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def _rows(self):
        """The artifact's rows as {column name: value}, and its column names."""
        found = sorted(str(path) for path in self.root.rglob('*') if path.is_file())
        context = SimpleNamespace(
            get_files_found=lambda: found, get_seeker=lambda: None,
            get_relative_path=lambda path: Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(telegramAndroid, '_device_path_index', return_value={}):
            headers, rows, _ = telegramAndroid.get_telegramMessages.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows], names

    def test_one_dialog_of_two_accounts_and_two_users_is_four_conversations(self):
        folders = {f'data/data/{PACKAGE}/files': f'0:{PACKAGE}:files',
                   f'data/data/{PACKAGE}/files/account1': f'0:{PACKAGE}:account1',
                   f'data/user/10/{PACKAGE}/files': f'10:{PACKAGE}:files',
                   f'data/data/{PACKAGE}.web/files': f'0:{PACKAGE}.web:files'}
        for number, folder in enumerate(folders):
            _database(self.root / folder / 'cache4.db',
                      [(number + 1, PEER_ID, 0, _text_message(folder))])
        # A second view of user 0's storage is the same database, so it adds nothing.
        _database(self.root / f'data/user/0/{PACKAGE}/files/cache4.db',
                  [(1, PEER_ID, 0, _text_message(f'data/data/{PACKAGE}/files'))])
        rows, _ = self._rows()
        self.assertEqual({row['Message']: row['Conversation Key'] for row in rows},
                         {folder: f'{key}:{PEER_ID}' for folder, key in folders.items()})
        self.assertEqual(len(rows), len(folders))

    def test_the_key_is_there_with_one_database(self):
        _database(self.root / f'data/data/{PACKAGE}/files/cache4.db',
                  [(1, PEER_ID, 0, _text_message('in')), (2, PEER_ID, 1, _text_message('out'))])
        rows, names = self._rows()
        self.assertNotIn('Source File', names)
        self.assertEqual({row['Conversation Key'] for row in rows}, {f'0:{PACKAGE}:files:{PEER_ID}'})
        self.assertEqual([row['Direction'] == VIEW['directionSentValue'] for row in rows],
                         [False, True])

    def test_an_unknown_location_is_named_without_the_staging_folder(self):
        _database(self.root / f'copies/one/{PACKAGE}/files/cache4.db',
                  [(1, PEER_ID, 0, _text_message('in'))])
        rows, _ = self._rows()
        self.assertEqual(rows[0]['Conversation Key'], f'copies/one:{PACKAGE}:files:{PEER_ID}')

    def test_rows_that_hold_no_text_of_a_person_are_marked(self):
        _database(self.root / f'data/data/{PACKAGE}/files/cache4.db', [
            (1, PEER_ID, 0, _text_message('hello')),
            (2, PEER_ID, 0, _text_message('')),
            (3, PEER_ID, 0, SERVICE),
            (4, PEER_ID, 0, _u32(0xDEADBEEF) + b'\x00' * 16),
            (5, PEER_ID, 0, _u32(0x90A6CA84) + _u32(0) + _u32(7)),
            (6, PEER_ID, 0, _u32(0x9815CEC8) + _u32(0)),
            (7, PEER_ID, 0, None),
            (8, PEER_ID, 0, _text_message('a day off').replace(_u32(DATE), _u32(DATE - 86400))),
        ])
        with mock.patch.object(telegramAndroid, 'logfunc'):
            rows, _ = self._rows()
        self.assertEqual([row['Message Note'] for row in rows], [
            '', 'No text read', 'Service message', 'Unrecognised record', 'Empty record',
            'Record not decoded', 'No text read', 'Text not recovered'])
        self.assertEqual([row['Message'] for row in rows][:2], ['hello', ''])

    def test_the_view_names_columns_the_artifact_returns(self):
        _, names = self._rows()
        for key, value in VIEW.items():
            if key == 'directionSentValue':
                continue
            for name in value if isinstance(value, list) else [value]:
                self.assertIn(name, names, key)


if __name__ == '__main__':
    unittest.main()
