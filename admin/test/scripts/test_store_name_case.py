"""samsungSmartThings and chromeCookies read their store under the name's real case.

SmartThings names its database QcDb.db and Opera for Android names its cookie
database app_opera/cookies. Both artifacts once matched only QcDB.db and Cookies.
Every database here is synthetic, written below; expected values are written out.
"""
import datetime
import fnmatch
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import chromeCookies, samsungSmartThings  # pylint: disable=wrong-import-position

SMARTTHINGS = 'com.samsung.android.oneconnect/databases'
OPERA = 'com.opera.browser/app_opera'


def webkit(*parts):
    """Microseconds since 1601-01-01 UTC, the way Chromium stores a time."""
    when = datetime.datetime(*parts, tzinfo=datetime.timezone.utc)
    return (when - datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc)) // datetime.timedelta(microseconds=1)


def matches(patterns, path):
    # Android evidence is matched with its case kept, so fnmatchcase is the seeker's test here
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


class StoreNameCaseTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, relative, schema, rows):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.executescript(schema)
        for statement, values in rows:
            db.execute(statement, values)
        db.commit()
        db.close()
        return str(path)

    def _context(self, paths):
        return SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())

    def _devices(self, relative, names):
        return self._write(
            relative,
            'CREATE TABLE devices(_id INTEGER PRIMARY KEY AUTOINCREMENT, netType INTEGER, deviceType TEXT, '
            'deviceName TEXT, wifiP2pMac TEXT, btMac TEXT, bleMac TEXT, timeStamp INTEGER);',
            [('INSERT INTO devices(netType, deviceType, deviceName, timeStamp) VALUES (?, ?, ?, ?)',
              (1, 'TV', name, 1700000000000)) for name in names])

    def test_smartthings_paths_take_both_spellings_and_their_sidecars(self):
        patterns = samsungSmartThings.__artifacts_v2__['get_samsungSmartThings']['paths']
        for name, expected in (('QcDb.db', True), ('QcDB.db', True), ('QcDb.db-wal', True),
                               ('qcdb.db', False), ('Other.db', False)):
            self.assertEqual(matches(patterns, f'/x/data/data/{SMARTTHINGS}/{name}'), expected, name)

    def test_smartthings_reads_qcdb_and_skips_its_sidecar(self):
        db = self._devices(f'data/data/{SMARTTHINGS}/QcDb.db', ['Living room TV'])
        sidecar = self.root / f'data/data/{SMARTTHINGS}/QcDb.db-wal'
        sidecar.write_bytes(b'')
        _, rows, source = samsungSmartThings.get_samsungSmartThings.__wrapped__(
            self._context([db, str(sidecar)]))
        self.assertEqual([row[1] for row in rows], ['Living room TV'])
        self.assertEqual(source, db)

    def test_smartthings_keeps_rows_only_another_storage_view_holds(self):
        first = self._devices(f'data/data/{SMARTTHINGS}/QcDb.db', ['Living room TV'])
        second = self._devices(f'data/user/0/{SMARTTHINGS}/QcDb.db', ['Living room TV', 'Buds'])
        _, rows, _ = samsungSmartThings.get_samsungSmartThings.__wrapped__(self._context([first, second]))
        self.assertEqual(sorted(row[1] for row in rows), ['Buds', 'Living room TV'])

    def test_cookies_paths_take_operas_lowercase_name(self):
        patterns = chromeCookies.__artifacts_v2__['get_chromeCookies']['paths']
        for relative, expected in ((f'{OPERA}/cookies', True), (f'{OPERA}/Cookies', True),
                                   (f'{OPERA}/cookies-journal', True),
                                   ('com.android.chrome/app_chrome/Default/cookies', False)):
            self.assertEqual(matches(patterns, f'/x/data/data/{relative}'), expected, relative)

    def test_cookies_reads_operas_lowercase_file_and_skips_its_journal(self):
        db = self._write(
            f'data/data/{OPERA}/cookies',
            'CREATE TABLE cookies(creation_utc INTEGER, host_key TEXT, name TEXT, value TEXT, path TEXT, '
            'expires_utc INTEGER, last_access_utc INTEGER);',
            [('INSERT INTO cookies VALUES (?, ?, ?, ?, ?, ?, ?)',
              (13283206990892652, '.example.org', 'id', 'v', '/', 0, 13283206990892652))])
        journal = self.root / f'data/data/{OPERA}/cookies-journal'
        journal.write_bytes(b'')
        _, rows, source = chromeCookies.get_chromeCookies.__wrapped__(self._context([db, str(journal)]))
        self.assertEqual([(row[1], row[2], row[-2]) for row in rows], [('.example.org', 'id', 'Opera')])
        self.assertEqual(source, db)

        self.assertEqual(rows[0][4], '')

    def test_cookies_report_the_length_of_an_encrypted_value(self):
        # 2021-02-03 04:05:06, 2022-03-04 05:06:07 and 2023-04-05 06:07:08 UTC, in microseconds since 1601
        created, expires, accessed = (webkit(2021, 2, 3, 4, 5, 6), webkit(2022, 3, 4, 5, 6, 7),
                                      webkit(2023, 4, 5, 6, 7, 8))
        db = self._write(
            'data/data/com.android.chrome/app_chrome/Default/Cookies',
            'CREATE TABLE cookies(creation_utc INTEGER, host_key TEXT, name TEXT, value TEXT, path TEXT, '
            'expires_utc INTEGER, last_access_utc INTEGER, encrypted_value BLOB);',
            [('INSERT INTO cookies VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
              (created, '.example.org', 'sid', '', '/a', expires, accessed, b'v10' + bytes(29))),
             ('INSERT INTO cookies VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
              (created, '.example.org', 'plain', 'v', '/b', expires, accessed, b''))])
        headers, rows, _ = chromeCookies.get_chromeCookies.__wrapped__(self._context([db]))
        self.assertEqual(list(headers), [('Last Access Date', 'datetime'), 'Host', 'Name', 'Value',
                                         ('Encrypted Value Bytes', 'number'), ('Created Date', 'datetime'),
                                         ('Expiration Date', 'datetime'), 'Path', 'Top-Level Site', 'Browser Name',
                                         'Android User'])
        utc = datetime.timezone.utc
        self.assertEqual(sorted(rows, key=lambda row: row[2]), [
            (datetime.datetime(2023, 4, 5, 6, 7, 8, tzinfo=utc), '.example.org', 'plain', 'v', '',
             datetime.datetime(2021, 2, 3, 4, 5, 6, tzinfo=utc), datetime.datetime(2022, 3, 4, 5, 6, 7, tzinfo=utc),
             '/b', '', 'Chrome', '0'),
            (datetime.datetime(2023, 4, 5, 6, 7, 8, tzinfo=utc), '.example.org', 'sid', '', 32,
             datetime.datetime(2021, 2, 3, 4, 5, 6, tzinfo=utc), datetime.datetime(2022, 3, 4, 5, 6, 7, tzinfo=utc),
             '/a', '', 'Chrome', '0')])


if __name__ == '__main__':
    unittest.main()
