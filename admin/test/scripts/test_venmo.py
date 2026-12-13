"""venmo reads Venmo.xml, venmo.sqlite and mparticle.db of com.venmo.

The stores are built here with the tables and columns of the public images' stores and invented values. The
cases are the path patterns (with a decoy), the owner's stores under /data/data and /data/user/0 (read once), a
second Android user under /data/user/10 (its own rows), the exact rows of each artifact, and stores that are not
databases or lack their tables (logged by error type, left out of the source paths).
"""
import fnmatch
import json
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import venmo as module

PKG = 'com.venmo'
ACTOR = {'display_name': 'Pat Example', 'username': 'pat-example', 'id': '111'}
TARGET = {'display_name': 'Sam Example', 'username': 'sam-example', 'id': '222'}
STORY = {'id': 'pay-1', 'action': 'pay', 'status': 'settled', 'amount': '12.50', 'note': 'lunch',
         'date_created': '2023-11-14T22:13:20', 'date_completed': '2023-11-14T22:13:21',
         'actor': ACTOR, 'target': {'type': 'user', 'user': TARGET}}


def _at(*parts):
    return datetime(*parts, tzinfo=timezone.utc)


def _venmo(path):
    db = sqlite3.connect(path)
    db.executescript('''
        CREATE TABLE marvin_stories (story_id TEXT UNIQUE, story_date_created TEXT, story_date_updated TEXT, story_type TEXT,
            story_note TEXT, story_audience TEXT, story_likes_blob TEXT, story_blob TEXT,
            transaction_external_id TEXT);
        CREATE TABLE comments (comment_id TEXT, comment_story_owner TEXT, created_time INTEGER,
            comment_user_blob TEXT, comment_message TEXT, comment_mentions TEXT);
        CREATE TABLE table_person (fullname TEXT, firstname TEXT, lastname TEXT, username TEXT, external_id TEXT,
            user_id TEXT, registration_status TEXT, friend_status TEXT, is_top_friend INTEGER, blocked INTEGER,
            idenity_type TEXT, phones_list TEXT, emails_list TEXT, address_book_id TEXT,
            is_returned_from_search INTEGER, last_accessed_timestamp INTEGER, picture_url TEXT);
        CREATE TABLE transaction_search_query (position INTEGER, query TEXT);
    ''')
    db.execute('INSERT INTO marvin_stories VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)',
               ('story-1', '2023-11-14T22:13:20Z', '2023-11-14T22:20:00.250Z', 'payment', '', 'friends',
                json.dumps([{'username': 'sam-example', 'id': '222'}, {'id': '333'}]), json.dumps(STORY), 'ext-1'))
    db.execute('INSERT INTO comments VALUES (?, ?, ?, ?, ?, ?)',
               ('c-1', 'story-1', '2023-11-14T22:20:00.123456789', json.dumps(TARGET), 'thanks', '[]'))
    db.execute('INSERT INTO table_person VALUES (?, ?, ?, ?, ?, NULL, ?, ?, 1, 0, ?, ?, ?, NULL, 0, 0, NULL)',
               ('Sam Example', 'Sam', 'Example', 'sam-example', '222', 'is_user', 'friend', 'PERSONAL', '[]', '[]'))
    db.execute("INSERT INTO transaction_search_query VALUES (0, 'rent')")
    db.commit()
    db.close()


def _mparticle(path):
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE attributes (_id INTEGER PRIMARY KEY, attribute_key TEXT, attribute_value TEXT, '
               'is_list INTEGER, created_time INTEGER, mp_id INTEGER)')
    db.execute("INSERT INTO attributes VALUES (1, '$FirstName', 'Pat', 0, 1700000000123, 42)")
    db.commit()
    db.close()


class VenmoTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _app(self, prefix):
        databases = self.root / prefix / PKG / 'databases'
        databases.mkdir(parents=True)
        _venmo(str(databases / 'venmo.sqlite'))
        _mparticle(str(databases / 'mparticle.db'))
        prefs = databases.parent / 'shared_prefs' / 'Venmo.xml'
        prefs.parent.mkdir()
        prefs.write_text('<map><string name="full_name">Pat Example</string><string name="username">pat-example</string>'
                         '<string name="user_email">pat@example.org</string><string name="user_phone_number">+15550101</string>'
                         '<string name="unrelated">other</string></map>', encoding='utf-8')
        return [str(databases / 'venmo.sqlite'), str(databases / 'mparticle.db'), str(prefs)]

    def _run(self, name, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return getattr(module, name).__wrapped__(context)

    def test_the_patterns(self):
        for name in module.__artifacts_v2__:
            patterns = module.__artifacts_v2__[name]['paths']
            store = 'mparticle.db' if name == 'venmo_mparticle_attributes' else 'venmo.sqlite'
            tail = 'shared_prefs/Venmo.xml' if name == 'venmo_account' else f'databases/{store}'
            self.assertTrue(any(fnmatch.fnmatch(f'x/data/data/{PKG}/{tail}', p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(f'x/data/data/{PKG}.other/{tail}', p)
                                 for p in patterns), name)

    def test_owner_views_read_once_and_a_second_user_adds_its_rows(self):
        paths = self._app('data/data') + self._app('data/user/0') + self._app('data/user/10')
        self.assertEqual(set(module.__artifacts_v2__), {'venmo_payments', 'venmo_comments', 'venmo_people',
                                                        'venmo_mparticle_attributes', 'venmo_account'})
        for name in module.__artifacts_v2__:
            headers, rows, source = self._run(name, paths)
            self.assertEqual(len(rows), 2, name)
            users = headers.index('Android User')
            self.assertEqual(sorted({row[users] for row in rows}), ['0', '10'], name)
            store = {'venmo_mparticle_attributes': 1, 'venmo_account': 2}.get(name, 0)
            self.assertEqual(source.split('\n'), [paths[store], paths[6 + store]], name)
            self.assertTrue(all(len(row) == len(headers) for row in rows), name)

    def test_the_rows_of_one_store(self):
        paths = self._app('data/data')
        _, rows, _ = self._run('venmo_payments', paths)
        self.assertEqual(rows, [(_at(2023, 11, 14, 22, 13, 20), _at(2023, 11, 14, 22, 20, 0, 250000),
                                 _at(2023, 11, 14, 22, 13, 21), '0', 'pay', 'settled',
                                 '12.50', 'Pat Example', 'pat-example', '111', 'user', 'Sam Example', 'sam-example',
                                 '222', 'lunch', 'friends', 2, 'sam-example, 333', 1, 'payment', 'pay-1',
                                 'story-1')])

        _, rows, _ = self._run('venmo_comments', paths)
        self.assertEqual(rows, [(_at(2023, 11, 14, 22, 20, 0, 123456), '0', 'story-1', 'lunch', 'Sam Example',
                                 'sam-example', '222', 'thanks', '[]', 'c-1')])

        _, rows, _ = self._run('venmo_people', paths)
        self.assertEqual(rows, [('0', 'Sam Example', 'Sam', 'Example', 'sam-example', '222', 'is_user', 'friend',
                                 1, 0, 'PERSONAL', 0, '')])

        _, rows, _ = self._run('venmo_mparticle_attributes', paths)
        self.assertEqual(rows, [(_at(2023, 11, 14, 22, 13, 20, 123000), '0', '$FirstName', 'Pat', 0)])

    def test_account_fields_and_unreadable_preferences(self):
        paths = self._app('data/data')
        prefs = pathlib.Path(paths[2])
        _, rows, source = self._run('venmo_account', paths)
        self.assertEqual(rows, [('0', 'pat-example', 'Pat Example', 'pat@example.org', '+15550101')])
        self.assertEqual(source, str(prefs))
        prefs.write_text('<map><string name="unrelated">other</string></map>', encoding='utf-8')
        self.assertEqual(self._run('venmo_account', paths)[1:], ([], ''))
        prefs.write_text('<map>', encoding='utf-8')
        with mock.patch.object(module, 'logfunc') as log:
            self.assertEqual(self._run('venmo_account', paths)[1:], ([], ''))
        log.assert_called_once()

    def test_a_bad_store_is_logged_and_skipped(self):
        paths = self._app('data/data')
        bad = self.root / 'data/user/10' / PKG / 'databases'
        bad.mkdir(parents=True)
        (bad / 'venmo.sqlite').write_bytes(b'not a database at all, just bytes')
        (bad / 'mparticle.db').write_bytes(b'not a database at all, just bytes')
        empty = self.root / 'data/user/11' / PKG / 'databases'
        empty.mkdir(parents=True)
        for store in ('venmo.sqlite', 'mparticle.db'):
            other = sqlite3.connect(str(empty / store))
            other.execute('CREATE TABLE android_metadata (locale TEXT)')
            other.commit()
            other.close()
        paths += [str(bad / 'venmo.sqlite'), str(bad / 'mparticle.db'), str(empty / 'venmo.sqlite'),
                  str(empty / 'mparticle.db')]
        for name in module.__artifacts_v2__:
            if name == 'venmo_account':
                continue
            with mock.patch.object(module, 'logfunc') as log:
                headers, rows, source = self._run(name, paths)
            users = headers.index('Android User')
            self.assertEqual({row[users] for row in rows}, {'0'}, name)
            self.assertEqual(len(source.split('\n')), 1, name)
            self.assertEqual(log.call_count, 2, name)
            logged = [call.args[0] for call in log.call_args_list]
            self.assertTrue(any('data/user/10/' in line and 'not read: DatabaseError' in line for line in logged), name)
            self.assertTrue(any('data/user/11/' in line and 'not read: OperationalError' in line for line in logged),
                            name)


if __name__ == '__main__':
    unittest.main()
