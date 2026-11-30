"""Android Developer Verifier - App Install Metadata: rows from a made-up app_install_metadata.db.

The table uses the CREATE TABLE text read from the store. The metadata blobs are built in
the nesting seen on real images (outer field 1 is base64 text of an inner message whose
field 2 holds the package name and a 32-byte digest). Every value is invented.
"""
import base64
import hashlib
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import developerVerifierInstalls as pp  # pylint: disable=wrong-import-position
from scripts.blackboxprotobuf import encode_message  # pylint: disable=wrong-import-position

SCHEMA = ('CREATE TABLE `AppInstallMetadata` (`session_id` INTEGER NOT NULL, '
          '`metadata` BLOB NOT NULL, `created_at` INTEGER NOT NULL, PRIMARY KEY(`session_id`))')
FIRST = 1767225600000   # 2026-01-01 00:00:00 UTC, in milliseconds
LATER = 1767312000500   # 2026-01-02 00:00:00.500 UTC

INNER_TYPE = {
    '1': {'name': '', 'type': 'int'},
    '2': {'name': '', 'type': 'message', 'message_typedef': {
        '1': {'name': '', 'type': 'bytes'},
        '2': {'name': '', 'type': 'bytes'},
        '3': {'name': '', 'type': 'message', 'message_typedef': {'1': {'name': '', 'type': 'int'},
                                                     '2': {'name': '', 'type': 'int'}}},
    }},
}
OUTER_TYPE = {'1': {'name': '', 'type': 'bytes'}, '2': {'name': '', 'type': 'int'}, '5': {'name': '', 'type': 'int'}}


def blob(package, digest):
    inner = encode_message({'1': 1, '2': {'1': package, '2': digest,
                                          '3': {'1': 1767200000, '2': 5}}}, INNER_TYPE)
    return encode_message({'1': base64.b64encode(inner), '2': 0, '5': 0}, OUTER_TYPE)


DIGEST_A = hashlib.sha256(b'certificate a').digest()
DIGEST_B = hashlib.sha256(b'certificate b').digest()


def make_db(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute(SCHEMA)
    con.executemany('INSERT INTO AppInstallMetadata VALUES (?, ?, ?)', rows)
    con.commit()
    con.close()


class DeveloperVerifierInstallsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = (Path(self.temp.name) / 'data' / 'data' / 'com.google.android.verifier'
                   / 'databases' / 'app_install_metadata.db')
        make_db(self.db, [
            (123456789, blob(b'com.example.later', DIGEST_B), LATER),
            (987654321, blob(b'com.example.first', DIGEST_A), FIRST),
            (55, b'not a protobuf at all', LATER + 1000),
        ])
        journal = Path(str(self.db) + '-journal')
        journal.write_bytes(b'')
        self.files = [str(self.db), str(journal)]

    def tearDown(self):
        self.temp.cleanup()

    def run_artifact(self):
        context = SimpleNamespace(get_files_found=lambda: self.files,
                                  get_relative_path=lambda path: path)
        return pp.developerVerifierInstalls.__wrapped__(context)

    def test_headers_and_source(self):
        headers, rows, source = self.run_artifact()
        self.assertEqual([h[0] if isinstance(h, tuple) else h for h in headers],
                         ['Created', 'Package Name', 'Signing Certificate SHA-256',
                          'Session ID', 'Android User'])
        self.assertEqual(source, str(self.db))
        self.assertEqual(len(rows), 3)

    def test_package_digest_time_and_session(self):
        rows = self.run_artifact()[1]
        self.assertEqual(rows[0], (datetime(2026, 1, 1, tzinfo=timezone.utc),
                                   'com.example.first', DIGEST_A.hex(), 987654321, '0'))
        self.assertEqual(rows[1][1:], ('com.example.later', DIGEST_B.hex(), 123456789, '0'))

    def test_rows_are_ordered_by_created_at(self):
        rows = self.run_artifact()[1]
        self.assertEqual([r[3] for r in rows], [987654321, 123456789, 55])

    def test_undecodable_metadata_keeps_the_row_with_empty_fields(self):
        row = self.run_artifact()[1][2]
        self.assertEqual(row[1:], ('', '', 55, '0'))
        self.assertNotEqual(row[0], '')

    def test_a_second_users_database_is_read_with_its_user(self):
        second = (Path(self.temp.name) / 'data' / 'user' / '10'
                  / 'com.google.android.verifier' / 'databases' / 'app_install_metadata.db')
        make_db(second, [(7, blob(b'com.example.work', DIGEST_B), FIRST)])
        self.files.append(str(second))
        rows = {r[1]: r for r in self.run_artifact()[1]}
        self.assertEqual(rows['com.example.work'][4], '10')
        self.assertEqual(rows['com.example.first'][4], '0')

    def test_a_truncated_fixed_width_field_keeps_the_other_rows(self):
        con = sqlite3.connect(self.db)
        con.execute('INSERT INTO AppInstallMetadata VALUES (?, ?, ?)', (66, b'\x15\x00', FIRST))
        con.commit()
        con.close()
        rows = {r[3]: r for r in self.run_artifact()[1]}
        self.assertEqual(rows[66][1:3], ('', ''))
        self.assertEqual(rows[987654321][1], 'com.example.first')

    def test_a_low_millisecond_value_is_read_as_milliseconds(self):
        created = pp._created  # pylint: disable=protected-access
        self.assertEqual(created(86400000), datetime(1970, 1, 2, tzinfo=timezone.utc))
        self.assertEqual(created(86400999), datetime(1970, 1, 2, tzinfo=timezone.utc))
        self.assertEqual(created(0), '')

    def test_differing_data_data_and_user_0_copies_are_both_read(self):
        mirror = (Path(self.temp.name) / 'data' / 'user' / '0'
                  / 'com.google.android.verifier' / 'databases' / 'app_install_metadata.db')
        make_db(mirror, [
            (987654321, blob(b'com.example.first', DIGEST_A), FIRST),
            (4242, blob(b'com.example.only.in.mirror', DIGEST_B), LATER),
        ])
        self.files.append(str(mirror))
        rows = self.run_artifact()[1]
        packages = [r[1] for r in rows]
        self.assertEqual(packages.count('com.example.first'), 1)
        self.assertIn('com.example.only.in.mirror', packages)

    def test_every_database_read_is_named_as_a_source(self):
        second = (Path(self.temp.name) / 'other' / 'data' / 'data'
                  / 'com.google.android.verifier' / 'databases' / 'app_install_metadata.db')
        make_db(second, [(1, blob(b'com.example.other', DIGEST_A), FIRST)])
        self.files.append(str(second))
        _, rows, source = self.run_artifact()
        self.assertEqual(source.split('\n'), [str(self.db), str(second)])
        self.assertIn('com.example.other', [r[1] for r in rows])


if __name__ == '__main__':
    unittest.main()
