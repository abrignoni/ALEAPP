"""The Instagram Direct artifacts read direct.db of Instagram and of Threads from Instagram (com.instagram.threadsapp).

The tables carry the columns of the public images' direct.db (messages, threads, session), with invented values.
The cases are the path patterns of the three artifacts (with a decoy package), and the App column on the
message, call event and thread rows of each package, with the Direction each store's own session table gives,
and an Instagram store under a folder named com.instagram.threadsapp higher up (still Instagram: the package is
the folder above databases).
"""
import fnmatch
import json
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import instagram as module

SCHEMA = '''
CREATE TABLE threads (_id INTEGER PRIMARY KEY, user_id TEXT, thread_id TEXT, recipient_ids TEXT,
    last_activity_time INTEGER, is_permitted INTEGER, thread_info TEXT);
CREATE TABLE messages (_id INTEGER PRIMARY KEY, user_id TEXT, server_item_id TEXT, client_item_id TEXT,
    thread_id TEXT, recipient_ids TEXT, timestamp INTEGER, message_type TEXT, text TEXT, message TEXT);
CREATE TABLE session (user_id TEXT, value TEXT);
'''


class InstagramThreadsAppTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, package, own, other, text, under=''):
        path = self.root / under / 'data/data' / package / 'databases' / 'direct.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.executescript(SCHEMA)
        info = json.dumps({'thread_title': f'{package} chat',
                           'recipients': [{'pk': other, 'username': f'user{other}'}]})
        db.execute('INSERT INTO session VALUES (?, ?)', (own, '{}'))
        db.execute("INSERT INTO threads VALUES (1, ?, 't1', '', 1700000000000000, 1, ?)", (own, info))
        db.execute("INSERT INTO messages VALUES (1, ?, 's1', 'c1', 't1', '', 1700000000000000, 'text', ?, ?)",
                   (own, text, json.dumps({'user_id': other, 'item_id': 'i1'})))
        db.execute("INSERT INTO messages VALUES (2, ?, 's2', 'c2', 't1', '', 1700000001000000, "
                   "'video_call_event', NULL, ?)",
                   (own, json.dumps({'user_id': own, 'video_call_event': {'action': 'call_started'}})))
        db.commit()
        db.close()
        return str(path)

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return function.__wrapped__(context)

    def test_the_patterns_take_both_packages(self):
        for name in ('instagramDirectMessages', 'instagramDirectCalls', 'instagramDirectThreads'):
            patterns = module.__artifacts_v2__[name]['paths']
            for package in ('com.instagram.android', 'com.instagram.threadsapp'):
                self.assertTrue(any(fnmatch.fnmatch(f'x/data/data/{package}/databases/direct.db', p)
                                    for p in patterns), (name, package))
            self.assertFalse(any(fnmatch.fnmatch('x/data/data/com.instagram.threadsapp.decoy/databases/direct.db', p)
                                 for p in patterns), name)

    def test_each_row_names_its_app(self):
        paths = [self._db('com.instagram.android', '100', '200', 'hello'),
                 self._db('com.instagram.threadsapp', '300', '400', 'hi')]
        headers, rows, _ = self._run(module.instagramDirectMessages, paths)
        app, direction, message = headers.index('App'), headers.index('Direction'), headers.index('Message')
        self.assertEqual(sorted((row[app], row[direction], row[message]) for row in rows),
                         [('com.instagram.android', 'Incoming', 'hello'),
                          ('com.instagram.threadsapp', 'Incoming', 'hi')])
        headers, rows, _ = self._run(module.instagramDirectCalls, paths)
        self.assertEqual(sorted((row[headers.index('App')], row[headers.index('Direction')]) for row in rows),
                         [('com.instagram.android', 'Outgoing'), ('com.instagram.threadsapp', 'Outgoing')])
        headers, rows, _ = self._run(module.instagramDirectThreads, paths)
        self.assertEqual(sorted((row[headers.index('App')], row[headers.index('Thread Title')]) for row in rows),
                         [('com.instagram.android', 'com.instagram.android chat'),
                          ('com.instagram.threadsapp', 'com.instagram.threadsapp chat')])

    def test_a_folder_of_the_threads_name_higher_up_does_not_make_instagram_threads(self):
        path = self._db('com.instagram.android', '100', '200', 'hello', under='export/com.instagram.threadsapp')
        headers, rows, _ = self._run(module.instagramDirectMessages, [path])
        self.assertEqual([row[headers.index('App')] for row in rows], ['com.instagram.android'])


if __name__ == '__main__':
    unittest.main()
