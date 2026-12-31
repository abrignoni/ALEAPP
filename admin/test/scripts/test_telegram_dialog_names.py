"""Which name a Telegram dialog id gets: users, groups and secret chats share numbers.

A user, a group and a secret chat below all have the same number in their own tables. The
client keeps their dialogs apart by the sign and by bit 62, and so must the names. Every id
and name is made up.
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
NUMBER = 777123
SECRET = 0x4000000000000000 | NUMBER
NEGATIVE_SECRET = 0x4000000000000000 | 0xFFFFFFFE       # an enc_chats id of -2, an Int32
PEER_USER, PEER_CHAT, PEER_CHANNEL = 0x59511722, 0x36C6019A, 0xA2A5371E
PARTNER = 0x1FFFFFFFF - NUMBER + 1       # cut to a signed 32 bits it reads as -NUMBER
USER_NAME = 'Same Number (@user)'


def _peer(constructor, value):
    return struct.pack('<Iq', constructor, value)


def _message(from_id=b''):
    """TL_message 0x9815CEC8 with an optional from_id (flags bit 8)."""
    return (struct.pack('<IIIi', 0x9815CEC8, 1 << 8 if from_id else 0, 0, 7) + from_id
            + _peer(PEER_CHANNEL, NUMBER) + struct.pack('<i', DATE) + b'\x02hi\x00')


def _secret_message(user_id):
    """TL_message_secret, whose from_id is the user id cut to 32 bits."""
    return (struct.pack('<IIiiI', 0x555555FA, 0, 7, 0, user_id & 0xFFFFFFFF)
            + _peer(PEER_USER, 1) + struct.pack('<i', DATE) + b'\x02hi\x00')


def _service(from_id):
    return (struct.pack('<IIi', 0x2B085862, 1 << 8, 7) + from_id + _peer(PEER_CHANNEL, NUMBER)
            + struct.pack('<iI', DATE, 0x4792929B))


class TelegramDialogNames(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.path = self.root / 'data/data/org.telegram.messenger/files/cache4.db'
        self.path.parent.mkdir(parents=True)

    def tearDown(self):
        self.temp.cleanup()

    def _database(self, messages=(), users=True, groups=True, secrets=True):
        """messages: (dialog id, record), numbered from 1."""
        con = sqlite3.connect(self.path)
        con.executescript('''
            CREATE TABLE users(uid INTEGER PRIMARY KEY, name TEXT);
            CREATE TABLE dialogs(did INTEGER PRIMARY KEY, date INTEGER, unread_count INTEGER,
                                 pinned INTEGER, folder_id INTEGER);
            CREATE TABLE messages_v2(mid INTEGER, uid INTEGER, read_state INTEGER, date INTEGER,
                                     data BLOB, out INTEGER, PRIMARY KEY(mid, uid));
            CREATE TABLE channel_users_v2(did INTEGER, uid INTEGER, date INTEGER, data BLOB);
            CREATE TABLE chat_hints(did INTEGER, type INTEGER, rating REAL, date INTEGER);''')
        if users:
            con.execute('INSERT INTO users VALUES (?, ?)', (NUMBER, 'Same Number;;;user'))
        if groups:
            con.execute('CREATE TABLE chats(uid INTEGER PRIMARY KEY, name TEXT)')
            con.execute('INSERT INTO chats VALUES (?, ?)', (NUMBER, 'the group'))
        if secrets:
            con.execute('CREATE TABLE enc_chats(uid INTEGER PRIMARY KEY, user INTEGER, '
                        'name TEXT)')
            con.executemany('INSERT INTO enc_chats VALUES (?, ?, ?)',
                            [(NUMBER, PARTNER, 'Secret Peer;;;'), (-2, None, 'Other Peer;;;other')])
            con.execute('INSERT INTO users VALUES (?, ?)', (PARTNER, 'Partner;;;'))
        con.executemany('INSERT INTO messages_v2 VALUES (?, ?, 1, ?, ?, 0)',
                        [(mid, uid, DATE, record)
                         for mid, (uid, record) in enumerate(messages, start=1)])
        con.executemany('INSERT INTO dialogs VALUES (?, ?, 0, 0, 0)',
                        [(did, DATE) for did in (NUMBER, -NUMBER, SECRET, NEGATIVE_SECRET)])
        con.execute('INSERT INTO channel_users_v2 VALUES (?, ?, ?, ?)',
                    (-NUMBER, NUMBER, DATE, b''))
        con.executemany('INSERT INTO chat_hints VALUES (?, 0, 1.0, ?)',
                        [(NUMBER, DATE), (-NUMBER, DATE)])
        con.commit()
        con.close()

    def _rows(self, artifact):
        context = SimpleNamespace(
            get_files_found=lambda: [str(self.path)], get_seeker=lambda: None,
            get_relative_path=lambda path: Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(telegramAndroid, '_device_path_index', return_value={}):
            headers, rows, _ = getattr(telegramAndroid, artifact).__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_one_number_in_three_tables_gives_each_dialog_its_own_name(self):
        expected = {NUMBER: USER_NAME, -NUMBER: 'the group', SECRET: 'Secret Peer (secret chat)',
                    NEGATIVE_SECRET: 'Other Peer (@other) (secret chat)'}
        self._database([(uid, _message()) for uid in expected])
        for artifact in ('get_telegramMessages', 'get_telegramChats'):
            self.assertEqual({row['Dialog ID']: row['Chat'] for row in self._rows(artifact)},
                             expected, artifact)

    def test_a_dialog_without_its_own_row_gets_no_name_from_another_table(self):
        for missing, dialog in (('users', NUMBER), ('groups', -NUMBER), ('secrets', SECRET)):
            with self.subTest(missing):
                self.path.unlink(missing_ok=True)
                self._database([(dialog, _message())], **{missing: False})
                row = self._rows('get_telegramMessages')[0]
                self.assertEqual((row['Chat'], row['Sender']), ('', ''))
                hints = {row['Chat ID']: row['Chat'] for row in self._rows('get_telegramChatHints')}
                if dialog in hints:
                    self.assertEqual(hints[dialog], '')

    def test_the_sender_is_named_by_the_kind_of_its_peer(self):
        self._database([(-NUMBER, _message()),
                        (-NUMBER, _message(_peer(PEER_USER, NUMBER))),
                        (-NUMBER, _message(_peer(PEER_CHANNEL, NUMBER))),
                        (-NUMBER, _message(_peer(PEER_CHAT, NUMBER))),
                        (-NUMBER, _service(_peer(PEER_CHANNEL, NUMBER))),
                        (-NUMBER, _service(_peer(PEER_USER, NUMBER)))])
        group, user = (-NUMBER, 'the group'), (NUMBER, USER_NAME)
        self.assertEqual([(row['Sender ID'], row['Sender'])
                          for row in self._rows('get_telegramMessages')],
                         [group, user, group, group, group, user])

    def test_a_cut_sender_id_in_a_secret_chat_is_completed_or_left_unnamed(self):
        # Cut, the partner's id reads as the group's dialog id and the last one as the user's.
        self._database([(SECRET, _secret_message(PARTNER)),
                        (NEGATIVE_SECRET, _secret_message(PARTNER)),
                        (SECRET, _secret_message(NUMBER))])
        self.assertEqual([(row['Sender ID'], row['Sender'])
                          for row in self._rows('get_telegramMessages')],
                         [(PARTNER, 'Partner'), (-NUMBER, ''), (NUMBER, '')])

    def test_a_cut_id_that_fits_two_users_is_not_resolved(self):
        low = telegramAndroid._full_user_id  # pylint: disable=protected-access
        self.assertEqual(low(-NUMBER, (None, PARTNER)), PARTNER)
        self.assertEqual(low(-NUMBER, (PARTNER, PARTNER)), PARTNER)
        self.assertIsNone(low(-NUMBER, (PARTNER, PARTNER + (1 << 32))))

    def test_members_and_hints_keep_user_and_group_apart(self):
        self._database()
        member = self._rows('get_telegramChannelMembers')[0]
        self.assertEqual((member['Chat'], member['User']), ('the group', USER_NAME))
        self.assertEqual({row['Chat ID']: row['Chat'] for row in self._rows('get_telegramChatHints')},
                         {NUMBER: USER_NAME, -NUMBER: 'the group'})


if __name__ == '__main__':
    unittest.main()
