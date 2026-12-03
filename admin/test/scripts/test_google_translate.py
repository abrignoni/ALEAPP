"""google_translate_history reads TRANSLATE_HISTORY_ENTRIES from portable_geller_<account>.db.

The tables copy the schema seen on a private sample (geller_key_table with text sync_status,
delete_status and deletion_sync_status, an integer num_times_used and a NOT NULL data_id;
geller_data_table with _id and a blob); every row and blob is invented here. The cases are the
owner's database under /data/data and /data/user/0 (read once), a second Android user under
/data/user/10 (its own rows), a settings row (left out), a blob that is not a protobuf and a key
row whose payload row is missing (both kept with empty texts), a -wal sidecar (not read as a
database), a database without the status columns (blank cells), a database without the tables
(path listed, no rows) and the path pattern.
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import googleTranslate

DB = 'com.google.android.apps.translate/databases/portable_geller_{}.db'
KEY_TABLE = ('CREATE TABLE geller_key_table (data_type TEXT NOT NULL, key TEXT NOT NULL, '
             'timestamp_micro INTEGER NOT NULL, sync_status TEXT, delete_status TEXT, num_times_used INTEGER, '
             'deletion_sync_status TEXT, data_id INTEGER NOT NULL, '
             'FOREIGN KEY (data_id) REFERENCES geller_data_table (_id) ON DELETE CASCADE)')
OLD_KEY_TABLE = ('CREATE TABLE geller_key_table (data_type TEXT NOT NULL, key TEXT NOT NULL, '
                 'timestamp_micro INTEGER NOT NULL, data_id INTEGER NOT NULL)')
HEADERS = (('Entry Timestamp', 'datetime'), 'Android User', 'Language A', 'Text A', 'Language B', 'Text B',
           'Account', 'Delete Status (as stored)', 'Sync Status (as stored)', 'Deletion Sync Status (as stored)',
           'Times Used (as stored)')


def _varint(value):
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        out.append(byte | (0x80 if value else 0))
        if not value:
            return bytes(out)


def _field(number, data):
    """A length-delimited protobuf field (wire type 2)."""
    return _varint(number << 3 | 2) + _varint(len(data)) + data


def entry(text_a, text_b, lang_a, lang_b):
    inner = (_field(2, text_a.encode()) + _field(3, text_b.encode())
             + _field(4, lang_a.encode()) + _field(5, lang_b.encode()))
    return _field(133, _field(1, inner))


class GoogleTranslateHistoryTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, prefix, account, rows, key_table=KEY_TABLE):
        """rows: (data_type, micro, sync, delete, times, deletion_sync, blob); blob None leaves no payload row."""
        path = self.root / prefix / DB.format(account)
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE geller_data_table (_id INTEGER PRIMARY KEY, data BLOB NOT NULL)')
        con.execute(key_table)
        old = key_table == OLD_KEY_TABLE
        for number, (data_type, micro, sync, delete, times, deletion_sync, blob) in enumerate(rows, 1):
            if blob is not None:
                con.execute('INSERT INTO geller_data_table VALUES (?, ?)', (number, blob))
            if old:
                con.execute('INSERT INTO geller_key_table VALUES (?, ?, ?, ?)', (data_type, 'k', micro, number))
            else:
                con.execute('INSERT INTO geller_key_table VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                            (data_type, 'k', micro, sync, delete, times, deletion_sync, number))
        con.commit()
        con.close()
        return str(path)

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return googleTranslate.google_translate_history.__wrapped__(context)

    def test_rows_per_user_with_the_owner_views_read_once(self):
        owner_rows = [('TRANSLATE_HISTORY_ENTRIES', 1_700_000_000_000_000, 'SYNCED', 'DELETION_PROCESSED', 0, None,
                       entry('ciao', 'hello', 'it', 'en')),
                      ('GELLER_CONFIG', 1_700_000_000_500_000, 'SYNCED', None, 0, None, b'\x08\x01')]
        owner = self._db('data/data', 'acc', owner_rows)
        alias = self._db('data/user/0', 'acc', owner_rows)
        second = self._db('data/user/10', 'other', [
            ('TRANSLATE_HISTORY_ENTRIES', 1_700_000_100_000_000, None, None, 2, None, entry('hola', 'hi', 'es', 'en'))])
        wal = pathlib.Path(owner + '-wal')
        wal.write_bytes(b'')

        headers, rows, source = self._run([owner, alias, str(wal), second])

        self.assertEqual(headers, HEADERS)
        self.assertEqual([(row[1],) + row[2:] for row in rows],
                         [('0', 'it', 'ciao', 'en', 'hello', 'acc', 'DELETION_PROCESSED', 'SYNCED', '', 0),
                          ('10', 'es', 'hola', 'en', 'hi', 'other', '', '', '', 2)])
        self.assertEqual(str(rows[0][0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(sorted(source.split('\n')), sorted([owner, second]))

    def test_an_undecodable_blob_and_a_missing_payload_keep_their_rows(self):
        path = self._db('data/data', 'acc', [
            ('TRANSLATE_HISTORY_ENTRIES', 1_700_000_000_000_000, 'SYNCED', None, 0, None, b'\xff\xff\xff'),
            ('TRANSLATE_HISTORY_ENTRIES', 1_700_000_200_000_000, 'SYNCED', None, 0, None, None)])
        _, rows, source = self._run([path])
        self.assertEqual([row[1:] for row in rows],
                         [('0', '', '', '', '', 'acc', '', 'SYNCED', '', 0)] * 2)
        self.assertEqual(str(rows[1][0])[:19], '2023-11-14 22:16:40')
        self.assertEqual(source, path)

    def test_a_database_without_the_status_columns_gives_blank_cells(self):
        path = self._db('data/data', 'acc', [('TRANSLATE_HISTORY_ENTRIES', 1_700_000_000_000_000, None, None, None,
                                               None, entry('ciao', 'hello', 'it', 'en'))], OLD_KEY_TABLE)
        _, rows, _ = self._run([path])
        self.assertEqual([row[1:] for row in rows], [('0', 'it', 'ciao', 'en', 'hello', 'acc', '', '', '', '')])

    def test_a_database_without_the_tables_reports_its_path_and_no_rows(self):
        path = self.root / 'data/data' / DB.format('empty')
        path.parent.mkdir(parents=True, exist_ok=True)
        sqlite3.connect(path).close()
        _, rows, source = self._run([str(path)])
        self.assertEqual(rows, [])
        self.assertEqual(source, str(path))

    def test_a_database_in_a_subfolder_of_databases_is_not_read(self):
        path = self.root / 'data/data/com.google.android.apps.translate/databases/old/portable_geller_a.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        sqlite3.connect(path).close()
        _, rows, source = self._run([str(path)])
        self.assertEqual((rows, source), ([], ''))

    def test_the_path_pattern(self):
        patterns = googleTranslate.__artifacts_v2__['google_translate_history']['paths']
        for path, expected in (('/x/data/data/' + DB.format('a'), True),
                               ('/x/data/user/10/' + DB.format('a') + '-wal', True),
                               ('/x/data/data/com.other.app/databases/portable_geller_a.db', False),
                               ('/x/data/data/com.google.android.apps.translate/databases/historydb_sql', False)):
            self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)


if __name__ == '__main__':
    unittest.main()
