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
from unittest import mock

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

    def _prefs(self, app, username, root='data/data'):
        path = self.root / root / app / 'shared_prefs' / f'{app}_preferences.xml'
        path.parent.mkdir(parents=True, exist_ok=True)
        current = json.dumps({'pk': '100', 'username': username})
        saved = json.dumps([{'user_info': {'id': '200', 'username': username + '_saved'}}])
        path.write_text(f'<map><string name="current">{current}</string>'
                        f'<string name="user_access_map">{saved}</string></map>', encoding='utf-8')
        return str(path)

    def test_matching_preferences_only_and_separate_conversations(self):
        apps = ('com.instagram.android', 'com.instagram.threadsapp')
        paths = []
        for app in apps:
            db = self._db(app, '100', '200', 'hello')
            with sqlite3.connect(db) as conn:
                conn.execute('UPDATE threads SET thread_info = ?', (json.dumps({'thread_title': 'Same title'}),))
            conn.close()
            paths.extend([db, self._prefs(app, app)])
        for artifact in (module.instagramDirectMessages, module.instagramDirectCalls):
            headers, rows, sources = self._run(artifact, paths)
            self.assertEqual(set(sources.splitlines()), set(paths))
            for row in rows:
                app = row[headers.index('App')]
                suffix = '_saved' if artifact == module.instagramDirectMessages else ''
                self.assertEqual(row[headers.index('Sender Username')], app + suffix)
                if artifact == module.instagramDirectMessages:
                    self.assertEqual(row[headers.index('Thread')], 'Same title')
                    self.assertEqual(row[headers.index('Conversation Key')], f'0:{app}/100/t1')
        headers, rows, sources = self._run(module.instagramAccounts, paths)
        self.assertEqual(len(rows), 4)
        self.assertEqual(set(sources.splitlines()), set(paths[1::2]))
        self.assertEqual({r[headers.index('App')] for r in rows}, set(apps))

    def test_one_thread_of_two_android_users_is_two_conversations(self):
        app = 'com.instagram.android'
        paths = [self._db(app, '100', '200', 'first'), self._db(app, '200', '100', 'second', under='user10')]
        moved = self.root / 'data/user/10' / app / 'databases' / 'direct.db'
        moved.parent.mkdir(parents=True)
        pathlib.Path(paths[1]).rename(moved)
        headers, rows, _ = self._run(module.instagramDirectMessages, [paths[0], str(moved)])
        self.assertEqual({row[headers.index('Message')]: row[headers.index('Conversation Key')] for row in rows},
                         {'first': f'0:{app}/100/t1', 'second': f'10:{app}/200/t1'})

    def test_two_accounts_in_one_store_keep_their_own_direction_names_and_conversation(self):
        app = 'com.instagram.android'
        path = self._db(app, '100', '200', 'first')
        with sqlite3.connect(path) as db:
            # The second account holds the same thread, seen from the other side.
            db.execute("INSERT INTO session VALUES ('200', '{}')")
            db.execute("INSERT INTO threads VALUES (2, '200', 't1', '', 1700000000000000, 1, ?)",
                       (json.dumps({'thread_title': 'other side', 'recipients': [{'pk': '100', 'username': 'user100'}]}),))
            db.execute("INSERT INTO messages VALUES (3, '200', 's3', 'c3', 't1', '', 1700000002000000, 'text', 'second', ?)",
                       (json.dumps({'user_id': '200'}),))
            db.execute("INSERT INTO messages VALUES (4, NULL, 's4', 'c4', 't1', '', 1700000003000000, 'text', 'unowned', ?)",
                       (json.dumps({'user_id': '200'}),))
        db.close()
        headers, rows, _ = self._run(module.instagramDirectMessages, [path])
        rows = {row[headers.index('Message')]: dict(zip(headers[1:], row[1:])) for row in rows}
        self.assertEqual([(rows[m]['Account ID'], rows[m]['Direction'], rows[m]['Thread'], rows[m]['Conversation Key'])
                          for m in ('first', 'second', 'unowned')],
                         [('100', 'Incoming', f'{app} chat', f'0:{app}/100/t1'),
                          ('200', 'Outgoing', 'other side', f'0:{app}/200/t1'),
                          ('', '', '', f'0:{app}//t1')])
        headers, rows, _ = self._run(module.instagramDirectThreads, [path])
        self.assertEqual(sorted(row[headers.index('Account ID')] for row in rows), ['100', '200'])

    def test_a_store_without_the_user_column_uses_the_only_session_account(self):
        app = 'com.instagram.android'
        path = self._db(app, '100', '200', 'hello')
        with sqlite3.connect(path) as db:
            for table in ('messages', 'threads'):
                db.execute(f'ALTER TABLE {table} RENAME COLUMN user_id TO something_else')
        db.close()
        headers, rows, _ = self._run(module.instagramDirectMessages, [path])
        self.assertEqual([(row[headers.index('Account ID')], row[headers.index('Direction')],
                           row[headers.index('Thread')]) for row in rows], [('100', 'Incoming', f'{app} chat')])

    def _contacts(self, extra):
        path = self.root / 'data/data/com.instagram.android/databases/ig_msys_database_1'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.executescript("""CREATE TABLE contacts (id INTEGER, name TEXT, first_name TEXT, last_name TEXT, username TEXT,
            phone_number TEXT, email_address TEXT, is_messenger_user INTEGER, contact_type INTEGER,
            blocked_by_viewer_status INTEGER, blocked_since_timestamp_ms INTEGER, work_company_name TEXT,
            work_job_title TEXT, profile_picture_url TEXT);
            INSERT INTO contacts (id, name) VALUES (5, 'A Name'), (6, 'No Info');""" + extra)
        db.commit()
        db.close()
        headers, rows, _ = self._run(module.instagramContacts, [str(path)])
        return [tuple(row[headers.index(h)] for h in ('Name', 'Secondary Name (as stored)', 'Instagram ID',
                                                      'Follow Status (as stored)')) for row in rows]

    def test_contacts_carry_the_instagram_id_and_survive_an_older_schema(self):
        self.assertEqual(self._contacts(''), [('A Name', '', '', ''), ('No Info', '', '', '')])
        (self.root / 'data/data/com.instagram.android/databases/ig_msys_database_1').unlink()
        self.assertEqual(self._contacts("""ALTER TABLE contacts ADD COLUMN secondary_name TEXT;
            UPDATE contacts SET secondary_name = 'handle' WHERE id = 5;
            CREATE TABLE ig_contact_info (contact_id INTEGER, ig_id TEXT, ig_follow_status INTEGER);
            INSERT INTO ig_contact_info VALUES (5, '777', 4);"""),
                         [('A Name', 'handle', '777', 4), ('No Info', '', '', '')])

    def test_time_in_app_reads_a_differing_copy_and_reports_shared_rows_once(self):
        paths = []
        for root, count in (('data/data', 1), ('data_mirror/data_ce/null/0', 2)):
            path = self.root / root / 'com.instagram.android/databases/time_in_app_9.db'
            path.parent.mkdir(parents=True)
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE intervals (seq_num INTEGER, start_walltime INTEGER, end_walltime INTEGER, '
                       'start_event INTEGER, end_event INTEGER)')
            for number in range(count):
                db.execute('INSERT INTO intervals VALUES (?, ?, ?, 1, 2)', (number, 1700000000 + number, 1700000009))
            db.commit()
            db.close()
            paths.append(str(path))
        headers, rows, sources = self._run(module.instagramTimeInApp, paths)
        self.assertEqual([row[headers.index('Sequence Number')] for row in rows], [0, 1])
        self.assertEqual(sources.splitlines(), paths)

    def test_threads_never_borrows_a_name_from_instagram_or_another_profile(self):
        app = 'com.instagram.threadsapp'
        db = self._db(app, '100', '200', 'hi')
        wrong = [self._prefs('com.instagram.android', 'wrong'), self._prefs(app, 'other', 'data/user/10')]
        headers, rows, sources = self._run(module.instagramDirectCalls, [db] + wrong)
        self.assertEqual(rows[0][headers.index('Sender Username')], '')
        self.assertEqual(sources, db)
        right = self._prefs(app, 'right', 'data/user/0')
        headers, rows, sources = self._run(module.instagramDirectCalls, [db, right] + wrong)
        self.assertEqual(rows[0][headers.index('Sender Username')], 'right')
        self.assertEqual(set(sources.splitlines()), {db, right})
        headers, rows, sources = self._run(module.instagramDirectMessages, [db, right] + wrong)
        self.assertEqual(rows[0][headers.index('Sender Username')], 'user200')
        self.assertEqual(sources, db)

    def test_unknown_package_stays_blank(self):
        db = self._db('com.instagram.threadsapp.decoy', '100', '200', 'hi')
        for artifact in (module.instagramDirectMessages, module.instagramDirectCalls, module.instagramDirectThreads):
            headers, rows, _ = self._run(artifact, [db])
            self.assertEqual(rows[0][headers.index('App')], '')

    def test_preferences_paths_and_conversation_settings(self):
        for name in ('instagramDirectMessages', 'instagramDirectCalls', 'instagramAccounts'):
            patterns = module.__artifacts_v2__[name]['paths']
            for app in ('com.instagram.android', 'com.instagram.threadsapp'):
                candidate = f'root/data/data/{app}/shared_prefs/{app}_preferences.xml'
                self.assertTrue(any(fnmatch.fnmatch(candidate, p) for p in patterns))
        view = module.__artifacts_v2__['instagramDirectMessages']['data_views']['conversation']
        self.assertEqual(view['conversationDiscriminatorColumn'], 'Conversation Key')
        self.assertEqual(view['conversationLabelColumn'], 'Thread')

    def test_unreadable_preferences_do_not_lose_a_database(self):
        app = 'com.instagram.threadsapp'
        db = self._db(app, '100', '200', 'hi')
        missing = self._prefs(app, 'missing')
        pathlib.Path(missing).unlink()
        with mock.patch.object(module, 'logfunc') as logged:
            _, rows, _ = self._run(module.instagramDirectCalls, [db, missing])
        self.assertEqual(len(rows), 1)
        self.assertTrue(logged.called)


if __name__ == '__main__':
    unittest.main()
