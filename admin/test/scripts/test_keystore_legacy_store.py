"""Keystore Legacy Store lists the entries of vpnprofilestore.sqlite by owner, alias and entry size.

The table layout is copied from the public images pixel3_a12, pixel7a_a14, samsunga53_a14, userb2_a13 and
hickman_a13, where vpnprofilestore.sqlite holds the profiles table with no row; every value is an invented example.
The cases are the path pattern, two profiles of two owners (a fixed AID owner and an app owner of Android user 10
named from packages.list, one alias with an invalid UTF-8 byte), the same file passed twice and a -wal companion
(read once, through the database), a file that is not a database (logged by error type and skipped), and a
database without the profiles table and without a packages.list beside it (both logged, the database kept in the
sources).
"""
import contextlib
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import androidKeystore as module
from scripts.ilapfuncs import check_output_types


class KeystoreLegacyStoreTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.db = self.root / 'data/misc/keystore/vpnprofilestore.sqlite'
        self.db.parent.mkdir(parents=True)
        with contextlib.closing(sqlite3.connect(self.db)) as db:
            db.execute('''CREATE TABLE profiles (
                     owner INTEGER,
                     alias BLOB,
                     profile BLOB,
                     UNIQUE(owner, alias))''')
            db.executemany('INSERT INTO profiles (owner, alias, profile) VALUES (?, ?, ?)',
                           [(1010123, b'office', b'0123456789'), (1000, b'home\xff', b'abc'),
                            (1000, b'text', 'é')])  # a TEXT profile: 2 bytes, 1 character
            db.commit()
        self.wal = self.root / 'data/misc/keystore/vpnprofilestore.sqlite-wal'
        self.wal.write_bytes(b'')
        self.packages = self.root / 'data/system/packages.list'
        self.packages.parent.mkdir(parents=True)
        self.packages.write_text('com.example.vpn 10123 0 /data/user/0/com.example.vpn default 3003\n')

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    @staticmethod
    def _run(paths):
        context = SimpleNamespace(get_files_found=lambda: paths)
        return module.androidKeystoreLegacyStore.__wrapped__(context)

    def test_path_pattern(self):
        pattern = module.__artifacts_v2__['androidKeystoreLegacyStore']['paths'][0]
        self.assertTrue(fnmatch.fnmatch('/data/misc/keystore/vpnprofilestore.sqlite-wal', pattern))
        self.assertFalse(fnmatch.fnmatch('/data/misc/keystore/persistent.sqlite', pattern))

    def test_undated_entries_keep_user_ids_out_of_the_timeline(self):
        outputs = module.__artifacts_v2__['androidKeystoreLegacyStore']['output_types']
        self.assertFalse(check_output_types('timeline', outputs))
        for export in ('html', 'tsv', 'lava'):
            self.assertTrue(check_output_types(export, outputs))

    def test_only_the_store_in_the_keystore_folder_contributes(self):
        backup = self.db.parent / 'vpnprofilestore.sqlite-backup' / self.db.name
        backup.parent.mkdir()
        with contextlib.closing(sqlite3.connect(backup)) as db:
            db.execute('CREATE TABLE profiles (owner INTEGER, alias BLOB, profile BLOB)')
            db.execute('INSERT INTO profiles VALUES (1000, ?, zeroblob(1))', (b'backup',))
            db.commit()
        _, rows, source = self._run([str(p) for p in (backup, self.db, self.wal, self.packages)])
        self.assertEqual(source, str(self.db))
        self.assertEqual(len(rows), 3)

    def test_profiles(self):
        path = str(self.db)
        headers, rows, source = self._run([path, path, str(self.wal), str(self.packages)])
        self.assertEqual(headers, ('Android User', 'Owner UID', 'Owner', 'Alias', 'Entry Size (bytes)'))
        self.assertEqual(rows, [(0, 1000, 'AID system', 'home�', 3), (0, 1000, 'AID system', 'text', 2),
                                (10, 1010123, 'com.example.vpn', 'office', 10)])
        self.assertEqual(source, path)

    def test_a_file_that_is_not_a_database_is_logged_and_skipped(self):
        bad = self.root / 'other/data/misc/keystore/vpnprofilestore.sqlite'
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'not a database' * 100)
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run([str(bad)])
        self.assertEqual((rows, source), ([], ''))
        self.assertEqual([c.args[0].rsplit(' ', 1)[-1] for c in log.call_args_list], ['named', 'DatabaseError'])

    def test_a_database_without_the_table_is_logged_and_kept_in_the_sources(self):
        other = self.root / 'other/data/misc/keystore/vpnprofilestore.sqlite'
        other.parent.mkdir(parents=True)
        with contextlib.closing(sqlite3.connect(other)) as db:
            db.execute('CREATE TABLE android_metadata (locale TEXT)')
            db.commit()
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run([str(other)])
        self.assertEqual((rows, source), ([], str(other)))
        self.assertEqual([c.args[0] for c in log.call_args_list],
                         [f'Keystore Legacy Store: no packages.list beside {other}; app owners not named',
                          f'Keystore Legacy Store: no profiles table in {other}'])


if __name__ == '__main__':
    unittest.main()
