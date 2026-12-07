"""huarenjie reads the account tables of foa.db of com.huarenjie.gj.

Every store is built here with the tables and columns seen on a private sample, and every value is an invented
example. The cases are the path pattern (decoys beside it), the owner's store under /data/data and /data/user/0
(read once when the copies read alike, both read with the shared rows once when they differ), a second Android
user under /data/user/10 (its own rows), the exact rows of both tables (the pwd column never reported), a stored 0
kept as 0, a store holding one of the two tables, and stores that are not databases or hold neither table (logged
by error type and skipped).
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import huarenjie as module

PKG = 'com.huarenjie.gj'


def _foa(path, tables=('UserCurrEntity', 'OaUsercurr'), extra=()):
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE HttpResp (url TEXT, body TEXT)')
    if 'UserCurrEntity' in tables:
        db.execute('CREATE TABLE UserCurrEntity (_id INTEGER PRIMARY KEY, uid TEXT, phone TEXT, nick TEXT, data TEXT)')
        db.execute("INSERT INTO UserCurrEntity VALUES (1, 'u-1', '5550100', 'nick-1', '{\"vip\": 0}')")
        for row in extra:
            db.execute('INSERT INTO UserCurrEntity (uid, phone, nick, data) VALUES (?, ?, ?, ?)', row)
    if 'OaUsercurr' in tables:
        db.execute('CREATE TABLE OaUsercurr (_id INTEGER PRIMARY KEY, uid TEXT, phone TEXT, pwd TEXT, data TEXT)')
        db.execute("INSERT INTO OaUsercurr VALUES (1, 'u-1', NULL, 'secret-hash', NULL)")
    db.commit()
    db.close()


class HuarenjieTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _app(self, prefix, **kwargs):
        databases = self.root / prefix / PKG / 'databases'
        databases.mkdir(parents=True)
        _foa(str(databases / 'foa.db'), **kwargs)
        return [str(databases / 'foa.db')]

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        return module.huarenjie_account.__wrapped__(context)

    def test_path_pattern_is_anchored_on_the_package(self):
        pattern = module.__artifacts_v2__['huarenjie_account']['paths'][0]
        self.assertTrue(fnmatch.fnmatch(f'/data/data/{PKG}/databases/foa.db', pattern))
        self.assertTrue(fnmatch.fnmatch(f'/data/user/10/{PKG}/databases/foa.db-wal', pattern))
        self.assertFalse(fnmatch.fnmatch('/data/data/com.example.other/databases/foa.db', pattern))
        self.assertFalse(fnmatch.fnmatch(f'/data/data/{PKG}/files/databases/foa.db', pattern))

    def test_owner_views_read_once_and_a_second_user_adds_its_rows(self):
        paths = self._app('data/data') + self._app('data/user/0') + self._app('data/user/10')
        headers, rows, source = self._run(paths)
        self.assertEqual([row[0] for row in rows], ['0', '0', '10', '10'])
        self.assertEqual(source.split('\n'), [paths[0], paths[2]])
        self.assertTrue(all(len(row) == len(headers) for row in rows))

    def test_the_rows_of_one_store(self):
        paths = self._app('data/data')
        headers, rows, _ = self._run(paths)
        self.assertEqual(headers, ('Android User', 'UID', 'Phone', 'Nickname', 'Table', 'Data'))
        self.assertEqual(rows, [('0', 'u-1', '5550100', 'nick-1', 'UserCurrEntity', '{"vip": 0}'),
                                ('0', 'u-1', '', '', 'OaUsercurr', '')])
        self.assertFalse(any('secret-hash' in str(row) for row in rows))

    def test_differing_owner_copies_are_both_read_and_shared_rows_reported_once(self):
        paths = self._app('data/data') + self._app('data/user/0', extra=[('u-2', 0, None, None)])
        _, rows, source = self._run(paths)
        self.assertEqual(rows, [('0', 'u-1', '5550100', 'nick-1', 'UserCurrEntity', '{"vip": 0}'),
                                ('0', 'u-1', '', '', 'OaUsercurr', ''),
                                ('0', 'u-2', '0', '', 'UserCurrEntity', '')])
        self.assertEqual(source.split('\n'), paths)

    def test_a_store_with_one_table(self):
        paths = self._app('data/data', tables=('OaUsercurr',))
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, _ = self._run(paths)
        self.assertEqual(rows, [('0', 'u-1', '', '', 'OaUsercurr', '')])
        log.assert_not_called()

    def test_a_bad_store_is_logged_and_skipped(self):
        paths = self._app('data/data') + self._app('data/user/11', tables=())
        bad = self.root / 'data/user/10' / PKG / 'databases'
        bad.mkdir(parents=True)
        (bad / 'foa.db').write_bytes(b'not a database at all, just bytes')
        paths.append(str(bad / 'foa.db'))
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(paths)
        self.assertEqual({row[0] for row in rows}, {'0'})
        self.assertEqual(len(source.split('\n')), 3)
        self.assertEqual(log.call_count, 2)
        self.assertEqual(sorted(call.args[0].rsplit(' ', 1)[-1] for call in log.call_args_list),
                         ['DatabaseError', 'OperationalError'])


if __name__ == '__main__':
    unittest.main()
