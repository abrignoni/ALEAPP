"""playProtectApks and playProtectInstallAttempts read verify_apps.db.

The tables are built with the schema of the store on the public images (data BLOB and a pk text key;
installation_attempts also has a sha256 text column), the rows are synthetic, so no value comes from
an extraction. The cases are the path pattern, the owner's database under /data/data and /data/user/0
(one row each), a second Android user under /data/user/10 (its own rows), the joins on the APK
SHA-256, an attempt for an APK with no apk_info record, a database without some tables (no rows from
them, path still listed), a blob that is not a protobuf (its row kept with the SHA-256 from pk), blobs
without a hash field (never joined to each other), a verdict record without an apk_info record
(counted in the log).
"""
import fnmatch
import hashlib
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import playProtectVerifyApps as module

DB = 'com.android.vending/databases/verify_apps.db'
SCHEMA = {
    'apk_info': 'CREATE TABLE apk_info (data BLOB, pk TEXT PRIMARY KEY)',
    'package_installation_state': 'CREATE TABLE package_installation_state (data BLOB, pk TEXT PRIMARY KEY)',
    'package_verdict_cache': 'CREATE TABLE package_verdict_cache (data BLOB, pk TEXT PRIMARY KEY)',
    'installation_attempts': 'CREATE TABLE installation_attempts (pk TEXT PRIMARY KEY, data BLOB, sha256 TEXT)',
}


def _varint(value):
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        out.append(byte | (0x80 if value else 0))
        if not value:
            return bytes(out)


def b(number, data):
    return _varint(number << 3 | 2) + _varint(len(data)) + data


def i(number, value):
    return _varint(number << 3) + _varint(value)


SHA_A = hashlib.sha256(b'a').digest()
SHA_B = hashlib.sha256(b'b').digest()
SHA_X = hashlib.sha256(b'x').digest()
SHA_V = hashlib.sha256(b'v').digest()


def owner_tables():
    return {
        'apk_info': [(SHA_A.hex(), b(1, SHA_A) + b(2, b'com.example.a') + i(3, 42) + b(4, b'App A')),
                     (SHA_B.hex(), b(1, SHA_B) + b(2, b'com.example.b') + i(3, 7))],
        'package_installation_state': [('com.example.a', b(1, b'com.example.a') + i(2, 1_700_000_000_000) + b(3, SHA_A))],
        'package_verdict_cache': [(SHA_A.hex(), b(1, SHA_A) + i(2, 1_700_000_100_000) + i(3, 1) + i(8, 2) + i(18, 3))],
        'installation_attempts': [
            (f'{SHA_A.hex()}, 1700000200000', b(1, SHA_A) + i(2, 1_700_000_200_000) + i(3, 4) + i(4, 5) + i(7, 6) + i(8, 7), SHA_A.hex()),
            (f'{SHA_X.hex()}, 1700000300000', b(1, SHA_X) + i(2, 1_700_000_300_000), SHA_X.hex())],
    }


class PlayProtectTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, prefix, tables, names=tuple(SCHEMA)):
        path = self.root / prefix / DB
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        for table in names:
            con.execute(SCHEMA[table])
            for row in tables.get(table, []):
                if table == 'installation_attempts':
                    con.execute('INSERT INTO installation_attempts (pk, data, sha256) VALUES (?, ?, ?)', row)
                else:
                    con.execute(f'INSERT INTO {table} (pk, data) VALUES (?, ?)', row)
        con.commit()
        con.close()
        return str(path)

    def _context(self, paths):
        return SimpleNamespace(get_files_found=lambda: paths,
                               get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())

    def _paths(self):
        owner = self._db('data/data', owner_tables())
        alias = self._db('data/user/0', owner_tables())
        second = self._db('data/user/10', {'apk_info': [(SHA_B.hex(), b(1, SHA_B) + b(2, b'com.example.b') + i(3, 8))]},
                          names=('apk_info',))
        return owner, alias, second

    def test_the_path_pattern(self):
        for key in ('playProtectApks', 'playProtectInstallAttempts'):
            patterns = module.__artifacts_v2__[key]['paths']
            for path, expected in ((f'/x/data/data/{DB}', True), (f'/x/data/user/10/{DB}-wal', True),
                                   (f'/x/data/data/{DB}.bak', False),
                                   ('/x/data/data/com.other.app/databases/verify_apps.db', False),
                                   ('/x/data/data/com.android.vending/databases/library.db', False)):
                self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)

    def test_apk_records_join_state_and_verdict_per_user(self):
        owner, alias, second = self._paths()
        headers, rows, source = module.playProtectApks.__wrapped__(self._context([owner, alias, second]))
        self.assertEqual((headers[0], headers[1], headers[5], headers[-1]),
                         (('package_installation_state Time', 'datetime'), ('package_verdict_cache Time', 'datetime'),
                          ('APK SHA-256', 'hash'), 'Android User'))
        self.assertEqual(len(rows), 3)
        a = next(row for row in rows if row[2] == 'com.example.a')
        self.assertEqual(str(a[0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(a[3:6], ('App A', '42', SHA_A.hex()))
        self.assertEqual(str(a[1])[:19], '2023-11-14 22:15:00')
        self.assertEqual(a[6:], ('1', '2', '3', '0'))
        self.assertEqual(sorted((row[-1], row[2], row[4]) for row in rows if row[2] == 'com.example.b'),
                         [('0', 'com.example.b', '7'), ('10', 'com.example.b', '8')])
        self.assertEqual(next(row for row in rows if row[4] == '7')[3], '')
        # the /data/user/0 view reads the same as /data/data, so unique_files drops it
        self.assertEqual(sorted(source.split('\n')), sorted([owner, second]))

    def test_install_attempts_name_the_apk_when_it_is_known(self):
        owner, alias, second = self._paths()
        headers, rows, source = module.playProtectInstallAttempts.__wrapped__(self._context([owner, alias, second]))
        self.assertEqual((headers[0], headers[-1]), (('Time', 'datetime'), 'Android User'))
        self.assertEqual([(row[1], row[2], row[3], row[4:]) for row in rows],
                         [('com.example.a', 'App A', SHA_A.hex(), ('4', '5', '6', '7', '0')),
                          ('', '', SHA_X.hex(), ('', '', '', '', '0'))])
        # the second user's database has no installation_attempts table: no rows, so it is not listed
        self.assertEqual(source.split('\n'), [owner])

    def test_a_blob_that_is_not_a_protobuf_keeps_its_row(self):
        tables = owner_tables()
        tables['apk_info'].append((SHA_X.hex(), b'\xff\xff\xff\xff'))
        path = self._db('data/data', tables)
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = module.playProtectApks.__wrapped__(self._context([path]))
        self.assertEqual(len(rows), 3)
        self.assertIn(('', '', '', SHA_X.hex()), [row[2:6] for row in rows])
        self.assertEqual(source, path)
        self.assertTrue(any('apk_info blob not decoded' in str(call) for call in log.call_args_list))

    def test_records_without_a_hash_are_never_joined_and_orphans_are_logged(self):
        tables = {
            'apk_info': [('not-a-hash', b(2, b'com.example.nohash') + i(3, 1))],
            'package_installation_state': [('com.example.c', b(1, b'com.example.c') + i(2, 1_700_000_000_000))],
            'package_verdict_cache': [('', i(2, 1_700_000_100_000)), (SHA_V.hex(), b(1, SHA_V) + i(2, 1_700_000_100_000))],
            'installation_attempts': [('k', i(2, 1_700_000_200_000), None)],
        }
        path = self._db('data/data', tables)
        with mock.patch.object(module, 'logfunc') as log:
            _, apks, _ = module.playProtectApks.__wrapped__(self._context([path]))
            _, attempts, _ = module.playProtectInstallAttempts.__wrapped__(self._context([path]))
        self.assertEqual([(row[0], row[2], row[5], row[1]) for row in apks], [('', 'com.example.nohash', 'not-a-hash', '')])
        self.assertEqual([(row[1], row[3]) for row in attempts], [('', '')])
        self.assertTrue(any('1 state or verdict records' in str(call) for call in log.call_args_list))


if __name__ == '__main__':
    unittest.main()
