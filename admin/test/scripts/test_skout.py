"""skout reads the messages and users of every Android user's skoutDatabase.

skoutMessagesTable and skoutUsersTable have the column names, order and types stored on pixel3_a11 and
pixel3_a12; every value is made up. The cases are a sender and a recipient with a users row, a sender with
none (left blank, not named the local user), a user whose lastMessageTimestamp is 0 (left blank, not 1970),
the data/data and data/user/0 views read once and a second Android user.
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
        self.assertEqual(headers[:7], (('Timestamp', 'datetime'), 'User', 'Message', 'Type', 'Picture URL',
                                       'Gift URL', 'Thread ID'))
        self.assertEqual(headers[-1], 'Android User')
        self.assertEqual(rows, [
            (datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC), 'alpha', 'hi', 'text', None, None, 7, 11, 12,
             'beta', 'local', 640, 480, 2048, 1, 0, 0, 1, '0'),
            (datetime.datetime(2023, 11, 14, 22, 14, 20, tzinfo=UTC), None, 'who', 'text', None,
             'http://example.invalid/g', 7, 99, 11, 'alpha', None, None, None, None, 1, 1, 1, 2, '0'),
        ])
        self.assertEqual(source, self.files[0])

    def test_users(self):
        headers, rows, source = module.get_skout_users.__wrapped__(self.context)
        self.assertEqual(headers, (('Last Message Timestamp', 'datetime'), 'User', 'Picture URL', 'User ID',
                                   'Last Message ID', 'Android User'))
        alpha = (datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC), 'alpha', 'http://example.invalid/a.jpg',
                 11, 2)
        self.assertEqual(rows, [('', 'beta', None, 12, None, '0'), alpha + ('0',),
                                ('', 'beta', None, 12, None, '10'), alpha + ('10',)])
        self.assertEqual(source, '\n'.join([self.files[0], self.files[2]]))


if __name__ == '__main__':
    unittest.main()
