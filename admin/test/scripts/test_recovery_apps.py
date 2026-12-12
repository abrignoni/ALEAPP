"""recoveryApps reads the storage of five "recover deleted messages" apps.

No extraction holding these apps is available, so every file is built here to the format each app's public
source writes (table and column names, JSON keys, text-log layout), with invented values. The cases are the path
patterns (with decoys), the owner's database under /data/data and /data/user/0 (read once), a second Android user
under /data/user/10 (its own rows), each of the five formats with its exact rows, and files that are not readable
(a file that is not SQLite is skipped, a broken XML file is logged by error type and skipped). Further cases:
a JSON entry that is not an object (skipped, the file's other entries kept), a message line holding ' | ' (kept
whole), a log name that only ends like a log (not read), a /data/user/0 copy that reads differently (its extra
row added once) and a parent folder named like a package (the package is the folder above the store's folder).
"""
import fnmatch
import json
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import recoveryApps as module


class RecoveryAppsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, prefix, package, folder, name):
        path = self.root / prefix / package / folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _db(self, prefix, package, schema, rows):
        path = self._path(prefix, package, 'databases', 'store.db')
        con = sqlite3.connect(path)
        con.execute(schema)
        marks = ', '.join('?' * len(rows[0]))
        table = schema.split()[2]
        con.executemany(f'INSERT INTO {table} VALUES ({marks})', rows)
        con.commit()
        con.close()
        return str(path)

    def _jimale(self, prefix, rows):
        return self._db(prefix, 'com.tiriig.whatsdeleted',
                        'CREATE TABLE Chat (user TEXT, message TEXT, dateTime, app TEXT, '
                        'isDeleted INTEGER, isGroup INTEGER)', rows)

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        return module.get_recoveryAppsMessages.__wrapped__(context)

    def test_path_patterns_are_anchored_on_the_packages(self):
        patterns = module.__artifacts_v2__['get_recoveryAppsMessages']['paths']
        matches = lambda path: any(fnmatch.fnmatch(path, pattern) for pattern in patterns)
        for path in ('/data/data/com.tiriig.whatsdeleted/databases/chat.db',
                     '/data/user/10/com.gmail.anubhavdas54.whatsdeleted/files/msgLog.txt',
                     '/data/data/com.wassaver.app/shared_prefs/wassaver_messages.xml'):
            self.assertTrue(matches(path), path)
        for path in ('/data/data/com.example.other/databases/chat.db',
                     '/data/data/com.wassaver.app/shared_prefs/backup/wassaver_messages.xml',
                     '/data/data/com.wassaver.app/shared_prefs/settings.xml'):
            self.assertFalse(matches(path), path)

    def test_jimale_owner_views_read_once_and_second_user_adds_rows(self):
        owner = [('alice', 'hello', 1_700_000_000_000, 'com.whatsapp', 1, 0),
                 ('Team', 'bob: hi all', '1700000001', 'com.whatsapp', 0, 1)]
        paths = [self._jimale('data/data', owner), self._jimale('data/user/0', owner),
                 self._jimale('data/user/10', [('carol', 'yo', 'Tue 10:00', 'org.telegram.messenger', None, 0)])]

        headers, rows, source = self._run(paths)

        self.assertEqual(headers[0], ('Timestamp (UTC)', 'datetime'))
        self.assertEqual(headers[1], 'Android User')
        self.assertEqual(headers[10:], ('Source File',))
        self.assertEqual(len(rows), 3)
        first, group, second = rows
        self.assertEqual(str(first[0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(first[1:10], ('0', '', 'com.tiriig.whatsdeleted', 'com.whatsapp', 'alice', 'alice',
                                     'hello', 'Yes', 'WhatsDeleted (jimale) Chat table'))
        self.assertEqual(group[5:9], ('Team', 'bob', 'hi all', 'No'))
        self.assertEqual(second[:9], ('', '10', 'Tue 10:00 (device local time)', 'com.tiriig.whatsdeleted',
                                      'org.telegram.messenger', 'carol', 'carol', 'yo', ''))
        self.assertEqual(source.split('\n'), [paths[0], paths[2]])

    def test_thebotbox_entries_and_bad_json_fallback(self):
        chats = json.dumps([{'message': 'one', 'time': 1_700_000_000, 'isDeleted': True}, None, 3,
                            {'message': 'two', 'time': 'yesterday'}])
        path = self._db('data/data', 'bot.box.whatsdelete',
                        'CREATE TABLE chatRooms (name TEXT, last_message TEXT, time, allChats TEXT)',
                        [('dave', 'two', 1, chats), ('erin', 'last', 1_700_000_100, '{broken'),
                         ('fay', 'only', 1_700_000_200, '[]'), ('gus', 'none', 1_700_000_300, None),
                         ('hal', None, 1_700_000_400, '[]')])
        _, rows, _ = self._run([path])
        self.assertEqual([(r[4], r[5], r[6], r[7], r[8]) for r in rows],
                         [('com.whatsapp', 'dave', 'dave', 'one', 'Yes'),
                          ('com.whatsapp', 'dave', 'dave', 'two', ''),
                          ('com.whatsapp', 'erin', 'erin', 'last', ''),
                          ('com.whatsapp', 'fay', 'fay', 'only', ''),
                          ('com.whatsapp', 'gus', 'gus', 'none', '')])
        self.assertEqual((rows[1][0], rows[1][2]), ('', 'yesterday (device local time)'))
        self.assertEqual(rows[0][9], 'WhatsDelete (TheBotBox) chatRooms.allChats')

    def test_smkhurramkhan_time_kept_as_text(self):
        path = self._db('data/data', 'com.test.recovermessages',
                        'CREATE TABLE messeges (_id INTEGER, package TEXT, username TEXT, msg TEXT, '
                        'whole_time TEXT)', [(1, 'com.whatsapp', 'frank', 'hey', '10/11/2026 09:30')])
        _, rows, _ = self._run([path])
        self.assertEqual(rows[0][:10], ('', '0', '10/11/2026 09:30 (device local time)',
                                        'com.test.recovermessages', 'com.whatsapp', 'frank', 'frank', 'hey', '',
                                        'Recover Deleted Messages (smkhurramkhan) messeges'))

    def test_text_logs_with_continuation_lines(self):
        whatsapp = self._path('data/data', 'com.gmail.anubhavdas54.whatsdeleted', 'files', 'msgLog.txt')
        whatsapp.write_text('2026-11-01 10:00 | gina: first line\nsecond line\nbring tea | or coffee\n'
                            '11/2/26, 9:05\u202fAM | gus: morning\n', encoding='utf-8')
        signal = self._path('data/data', 'com.gmail.anubhavdas54.whatsdeleted', 'files', 'signalMsgLog.txt')
        signal.write_text('2026-11-02 11:00 | hank: ciao\n', encoding='utf-8')
        other = self._path('data/data', 'com.gmail.anubhavdas54.whatsdeleted', 'files', 'backupSignalMsgLog.txt')
        other.write_text('2026-11-02 11:00 | ivan: not a log\n', encoding='utf-8')
        _, rows, source = self._run([str(whatsapp), str(signal), str(other)])
        self.assertEqual([(r[2], r[4], r[6], r[7]) for r in rows],
                         [('2026-11-01 10:00 (device local time)', 'com.whatsapp', 'gina',
                           'first line\nsecond line\nbring tea | or coffee'),
                          ('11/2/26, 9:05\u202fAM (device local time)', 'com.whatsapp', 'gus', 'morning'),
                          ('2026-11-02 11:00 (device local time)', 'org.thoughtcrime.securesms', 'hank', 'ciao')])
        self.assertEqual(rows[0][9], 'WhatsDeleted (TheCosmoNomad) text log')
        self.assertEqual(source.split('\n'), [str(whatsapp), str(signal)])

    def test_localized_day_periods_and_embedded_separators(self):
        path = self._path('data/data', 'com.gmail.anubhavdas54.whatsdeleted', 'files', 'msgLog.txt')
        path.write_text('26. 11. 2. 오후 9:05 | aria: one\u2028two\u2029three\n'
                        '2/11/26, 8:05 p. m. | pat: next\n', encoding='utf-8')
        _, rows, _ = self._run([str(path)])
        self.assertEqual([r[7] for r in rows], ['one\u2028two\u2029three', 'next'])
        self.assertEqual(rows[0][2], '26. 11. 2. 오후 9:05 (device local time)')

    def test_early_unix_times_are_not_local_text(self):
        path = self._jimale('data/data', [('x', 'early', 1_000_000_000, 'com.whatsapp', 0, 0)])
        _, rows, _ = self._run([path])
        self.assertEqual(str(rows[0][0])[:19], '2001-09-09 01:46:40')
        self.assertEqual(rows[0][2], '')

    def test_wassaver_captured_messages(self):
        items = [{'isGroup': True, 'groupName': 'Family', 'sender': 'jane', 'timestamp': 1_700_000_000_000,
                  'packageName': 'com.whatsapp', 'text': 'dinner'}, None, 'text',
                 {'isGroup': False, 'sender': 'kim', 'timestamp': 'now', 'packageName': 'com.whatsapp.w4b',
                  'text': 'ok'}]
        path = self._path('data/data', 'com.wassaver.app', 'shared_prefs', 'wassaver_messages.xml')
        text = json.dumps(items).replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')
        path.write_text(f'<map><string name="captured_messages">{text}</string></map>', encoding='utf-8')
        _, rows, _ = self._run([str(path)])
        self.assertEqual([r[4:9] for r in rows], [('com.whatsapp', 'Family', 'jane', 'dinner', ''),
                                                  ('com.whatsapp.w4b', 'kim', 'kim', 'ok', '')])
        self.assertEqual(str(rows[0][0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(rows[1][2], 'now (device local time)')

    def test_unreadable_files_are_skipped_and_logged(self):
        not_sqlite = self._path('data/data', 'com.tiriig.whatsdeleted', 'databases', 'notes.db')
        not_sqlite.write_bytes(b'plain bytes, not a database')
        broken = self._path('data/data', 'com.wassaver.app', 'shared_prefs', 'wassaver_messages.xml')
        broken.write_text('<map><string', encoding='utf-8')
        good = self._jimale('data/user/10', [('lee', 'fine', 1_700_000_000, 'com.whatsapp', 0, 0)])
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run([str(not_sqlite), str(broken), good])
        self.assertEqual([r[7] for r in rows], ['fine'])
        self.assertEqual(source, good)
        logged = [str(call) for call in log.call_args_list]
        self.assertEqual(len(logged), 1)
        self.assertTrue(logged[0].endswith("not read: ParseError')"))

    def test_a_differing_copy_adds_only_its_own_rows(self):
        shared = ('alice', 'hello', 1_700_000_000_000, 'com.whatsapp', 0, 0)
        paths = [self._jimale('data/data', [shared]),
                 self._jimale('data/user/0', [shared, ('bob', 'later', 1_700_000_100_000, 'com.whatsapp', 0, 0)])]
        _, rows, source = self._run(paths)
        self.assertEqual([r[7] for r in rows], ['hello', 'later'])
        self.assertEqual(source.split('\n'), paths)
        self.assertEqual([r[-1] for r in rows], [pathlib.Path(p).relative_to(self.root).as_posix() for p in paths])

    def test_the_package_is_the_folder_above_the_store_folder(self):
        path = self._jimale('com.wassaver.app/data/data', [('mo', 'hi', 1_700_000_000, 'com.whatsapp', 0, 0)])
        _, rows, _ = self._run([path])
        self.assertEqual(rows[0][3], 'com.tiriig.whatsdeleted')


if __name__ == '__main__':
    unittest.main()
