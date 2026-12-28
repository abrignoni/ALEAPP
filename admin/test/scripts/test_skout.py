"""skout reads the messages and users of every Android user's skoutDatabase.

skoutMessagesTable and skoutUsersTable have the column names, order and types stored on pixel3_a11 and
pixel3_a12; every value is made up. The cases are a sender and a recipient with a users row, a sender with
none (left blank, not named the local user), a user whose lastMessageTimestamp is 0 (left blank, not 1970),
the data/data and data/user/0 views read once, a second Android user, an older database without the media
columns, a second storage view whose content differs, a damaged copy and a timestamp under one second.
"""
import datetime
import pathlib
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import skout as module

UTC = datetime.timezone.utc
MESSAGES = ('CREATE TABLE skoutMessagesTable (messageID INTEGER, timestamp INTEGER, fromUserID INTEGER, '
            'toUserID INTEGER, chatId INTEGER, type TEXT, message TEXT, addedFrom INTEGER, chatRequest INTEGER, '
            'pictureUrl TEXT, giftUrl TEXT, messageOrdered INTEGER, mediaSource TEXT, mediaWidth INTEGER, '
            'mediaHeight INTEGER, mediaFileSize INTEGER)')
USERS = ('CREATE TABLE skoutUsersTable (userId INTEGER, userName STRING, picUrl STRING, userLastMessageId INTEGER, '
         'lastMessageTimestamp INTEGER)')


class SkoutTests(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.root = pathlib.Path(self.folder.name)
        self.files = []
        for prefix in ('data/data', 'data/user/0', 'data/user/10'):
            path = self.root / prefix / 'com.skout.android/databases/skoutDatabase'
            path.parent.mkdir(parents=True)
            con = sqlite3.connect(path)
            con.execute(MESSAGES)
            con.execute(USERS)
            con.executemany('INSERT INTO skoutUsersTable VALUES (?, ?, ?, ?, ?)', [
                (11, 'alpha', 'http://example.invalid/a.jpg', 2, 1700000000123), (12, 'beta', None, None, 0)])
            if prefix != 'data/user/10':
                con.executemany('INSERT INTO skoutMessagesTable VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', [
                    (1, 1700000000999, 11, 12, 7, 'text', 'hi', 1, 0, None, None, 0, 'local', 640, 480, 2048),
                    (2, 1700000060000, 99, 11, 7, 'text', 'who', 1, 1, None, 'http://example.invalid/g', 1,
                     None, None, None, None)])
            con.commit()
            con.close()
            self.files.append(str(path))
        self.context = SimpleNamespace(
            get_files_found=lambda: self.files,
            get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())

    def tearDown(self):
        self.folder.cleanup()

    def test_messages(self):
        headers, rows, source = module.get_skout_messages.__wrapped__(self.context)
        self.assertEqual(headers[:9], (('Timestamp', 'datetime'), 'From User ID', 'Message', 'User', 'Type',
                                       'Picture URL', 'Gift URL', 'Thread ID', 'Conversation Key'))
        self.assertEqual(headers[-2:], ('Android User', 'Source File'))
        self.assertEqual([row[:-1] for row in rows], [
            (datetime.datetime(2023, 11, 14, 22, 13, 20, 999000, tzinfo=UTC), 11, 'hi', 'alpha', 'text', None, None, 7, '0:7',
             12,
             'beta', 'local', 640, 480, 2048, 1, 0, 0, 1, '0'),
            (datetime.datetime(2023, 11, 14, 22, 14, 20, tzinfo=UTC), 99, 'who', None, 'text', None,
             'http://example.invalid/g', 7, '0:7', 11, 'alpha', None, None, None, None, 1, 1, 1, 2, '0'),
        ])
        self.assertEqual(source, '\n'.join([self.files[0], self.files[2]]))

    def test_user_timestamp_notes_match_the_export_precision(self):
        notes = module.__artifacts_v2__['get_skout_users']['notes']
        self.assertIn('kept to the millisecond', notes)

    def test_users(self):
        headers, rows, source = module.get_skout_users.__wrapped__(self.context)
        self.assertEqual(headers, (('Last Message Timestamp', 'datetime'), 'User', 'Picture URL', 'User ID',
                                   'Last Message ID', 'Android User', 'Source File'))
        self.assertEqual([row[-1] for row in rows],
                         [self.context.get_relative_path(path) for path in (self.files[0], self.files[2]) for _ in range(2)])
        alpha = (datetime.datetime(2023, 11, 14, 22, 13, 20, 123000, tzinfo=UTC), 'alpha', 'http://example.invalid/a.jpg',
                 11, 2)
        self.assertEqual([row[:-1] for row in rows], [('', 'beta', None, 12, None, '0'), alpha + ('0',),
                                ('', 'beta', None, 12, None, '10'), alpha + ('10',)])
        self.assertEqual(source, '\n'.join([self.files[0], self.files[2]]))

    def add(self, prefix, create_messages, rows):
        path = self.root / prefix / 'com.skout.android/databases/skoutDatabase'
        path.parent.mkdir(parents=True)
        con = sqlite3.connect(path)
        con.execute(create_messages)
        con.execute(USERS)
        for row in rows:
            con.execute(f'INSERT INTO skoutMessagesTable VALUES ({", ".join("?" * len(row))})', row)
        con.commit()
        con.close()
        self.files.append(str(path))
        return path

    def test_older_database_keeps_its_rows(self):
        older = ('CREATE TABLE skoutMessagesTable (messageID INTEGER, timestamp INTEGER, fromUserID INTEGER, '
                 'toUserID INTEGER, chatId INTEGER, type TEXT, message TEXT, pictureUrl TEXT, giftUrl TEXT)')
        self.add('data/user/11', older, [(5, 1700000000000, 13, 14, 9, 'text', 'old', None, None)])
        _headers, rows, _source = module.get_skout_messages.__wrapped__(self.context)
        old = [row[:-1] for row in rows if row[-2] == '11']
        self.assertEqual(old, [(datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC), 13, 'old', None, 'text',
                                None, None, 9, '11:9', 14, None, None, None, None, None, None, None, None, 5, '11')])

    def test_differing_storage_view_is_read_too(self):
        self.add('data_mirror/data_ce/null/0', MESSAGES,
                 [(3, 1700000120000, 11, 12, 7, 'text', 'only in the mirror', 1, 0, None, None, 0, None, None,
                   None, None)])
        _headers, rows, source = module.get_skout_messages.__wrapped__(self.context)
        self.assertEqual([row[2] for row in rows if row[-2] == '0'], ['hi', 'who', 'only in the mirror'])
        self.assertIn(self.files[-1], source.split('\n'))
        self.assertEqual(rows[-1][-1], self.context.get_relative_path(self.files[-1]))
        self.assertEqual(rows[0][-1], self.context.get_relative_path(self.files[0]))

    def test_damaged_copy_is_skipped_and_the_others_are_read(self):
        bad = self.root / 'data/user/12/com.skout.android/databases/skoutDatabase'
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'SQLite format 3\x00' + b'\xff' * 4080)
        self.files.append(str(bad))
        _headers, rows, _source = module.get_skout_messages.__wrapped__(self.context)
        self.assertEqual(len(rows), 2)

    def test_milliseconds_are_kept_and_zero_is_blank(self):
        self.assertEqual(module._ms_to_utc(999), datetime.datetime(1970, 1, 1, 0, 0, 0, 999000, tzinfo=UTC))  # pylint: disable=protected-access
        self.assertEqual(module._ms_to_utc(0), '')  # pylint: disable=protected-access
        self.assertEqual(module._ms_to_utc(None), '')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
