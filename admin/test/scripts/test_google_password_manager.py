"""googlePasswordManager reads the password_index of Google Play services' chromesync.data_store.

The tables carry the columns the module reads, with invented values. The cases are the path pattern
(with a decoy), the owner's database under /data/data with a byte copy under /data/user/0 (one set of
rows), a second Android user under /data/user/10, a database without sync_entities (its rows kept, the
sync columns empty), a sync_entities table without is_deleted_locally (the rows read without the join,
logged), and a database without password_index (logged by error type, left out of the
source paths).
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import googlePasswordManager as module


class GooglePasswordManagerTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, prefix):
        path = self.root / prefix / 'com.google.android.gms' / 'databases' / 'chromesync.data_store'
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _db(self, prefix, index_rows, sync_rows, index=True, sync=True):
        path = self._path(prefix)
        db = sqlite3.connect(path)
        if index:
            db.execute('CREATE TABLE password_index (account TEXT, id TEXT, idx_origin TEXT, '
                       'idx_signon_realm TEXT, idx_username TEXT)')
            db.executemany('INSERT INTO password_index VALUES (?, ?, ?, ?, ?)', index_rows)
        if sync:
            db.execute('CREATE TABLE sync_entities (account TEXT, id TEXT, is_deleted_locally INTEGER)')
            db.executemany('INSERT INTO sync_entities VALUES (?, ?, ?)', sync_rows)
        if not index and not sync:
            db.execute('CREATE TABLE other (x)')
        db.commit()
        db.close()
        return str(path)

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return module.google_password_manager.__wrapped__(context)

    def test_the_pattern(self):
        pattern = module.__artifacts_v2__['google_password_manager']['paths'][0]
        self.assertTrue(fnmatch.fnmatch('x/data/data/com.google.android.gms/databases/chromesync.data_store', pattern))
        self.assertFalse(fnmatch.fnmatch('x/data/data/com.google.android.gms.decoy/databases/chromesync.data_store',
                                         pattern))

    def test_rows_per_user_with_sync_state(self):
        owner = self._db('data/data', [
            ('acct1', 'e1', 'https://example.org/', 'https://example.org/', 'user.a'),
            ('acct1', 'e2', 'android://hash@com.example.app/', 'android://hash@com.example.app/', None)],
            [('acct1', 'e1', 0)])
        mirror = str(self._path('data/user/0'))
        shutil.copyfile(owner, mirror)
        second = self._db('data/user/10', [('acct2', 'e9', 'https://example.net/', 'https://example.net/', 'b')],
                          [('acct2', 'e9', 1)])
        headers, rows, source = self._run([owner, mirror, second])
        self.assertEqual(headers[0], 'Android User')
        self.assertEqual(rows, [
            ('0', 'android://hash@com.example.app/', '', 'android://hash@com.example.app/', 'acct1', 'No', '', 'e2'),
            ('0', 'https://example.org/', 'user.a', 'https://example.org/', 'acct1', 'Yes', 0, 'e1'),
            ('10', 'https://example.net/', 'b', 'https://example.net/', 'acct2', 'Yes', 1, 'e9'),
        ])
        self.assertEqual(source, f'{owner}\n{second}')

    def test_a_null_account_has_an_unknown_sync_state(self):
        path = self._db('data/data', [(None, 'e1', 'https://example.org/', 'https://example.org/', 'u')],
                        [(None, 'e1', 0)])
        _, rows, _ = self._run([path])
        self.assertEqual(rows, [('0', 'https://example.org/', 'u', 'https://example.org/', '', '', '', 'e1')])

    def test_a_null_id_has_an_unknown_sync_state(self):
        path = self._db('data/data', [('acct1', None, 'https://example.org/', 'https://example.org/', 'u')],
                        [('acct1', None, 0)])
        _, rows, _ = self._run([path])
        self.assertEqual(rows, [('0', 'https://example.org/', 'u', 'https://example.org/', 'acct1', '', '', '')])

    def test_a_database_without_sync_entities_keeps_its_rows(self):
        path = self._db('data/data', [('acct1', 'e1', 'https://example.org/', 'https://example.org/', 'u')], [],
                        sync=False)
        _, rows, source = self._run([path])
        self.assertEqual(rows, [('0', 'https://example.org/', 'u', 'https://example.org/', 'acct1', '', '', 'e1')])
        self.assertEqual(source, path)

    def test_a_sync_table_without_the_joined_columns_keeps_the_rows(self):
        path = self._db('data/data', [('acct1', 'e1', 'https://example.org/', 'https://example.org/', 'u')], [],
                        sync=False)
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE sync_entities (account TEXT, id TEXT)')
        db.commit()
        db.close()
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run([path])
        self.assertEqual(rows, [('0', 'https://example.org/', 'u', 'https://example.org/', 'acct1', '', '', 'e1')])
        self.assertEqual(source, path)
        self.assertEqual(sum('sync_entities not joined: OperationalError' in str(call)
                             for call in log.call_args_list), 1)

    def test_a_database_without_password_index_is_logged_and_left_out(self):
        bad = self._db('data/user/11', [], [], index=False, sync=False)
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run([bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertEqual(sum('not read: OperationalError' in str(call) for call in log.call_args_list), 1)

    def test_off_the_timeline(self):
        self.assertEqual(module.__artifacts_v2__['google_password_manager']['output_types'], ['html', 'tsv', 'lava'])


if __name__ == '__main__':
    unittest.main()
