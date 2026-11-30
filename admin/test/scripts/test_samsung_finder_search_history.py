"""Samsung Finder - History Words: rows from a made-up Indexing.db.

The table uses the CREATE TABLE text in Finder's IndexDbOpenHelper. Every value is invented.
"""
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import samsungFinderSearchHistory as sf  # pylint: disable=wrong-import-position

SCHEMA = ('CREATE TABLE IF NOT EXISTS history_word_data ( _id INTEGER PRIMARY KEY '
          'AUTOINCREMENT, word TEXT, time LONG );')
FIRST = 1767225600000   # 2026-01-01 00:00:00 UTC, in milliseconds
LATER = 1767312000500   # 2026-01-02 00:00:00.500 UTC


def make_db(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute(SCHEMA)
    con.executemany('INSERT INTO history_word_data (word, time) VALUES (?, ?)', rows)
    con.commit()
    con.close()


def finder_db(root, *parts):
    return Path(root).joinpath(*parts, 'com.samsung.android.app.galaxyfinder', 'databases',
                               'Indexing.db')


class SamsungFinderSearchHistoryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = finder_db(self.temp.name, 'data', 'data')
        make_db(self.db, [('alpha', FIRST), ('beta', LATER), ('gamma', 0)])
        journal = Path(str(self.db) + '-journal')
        journal.write_bytes(b'')
        self.files = [str(self.db), str(journal)]

    def tearDown(self):
        self.temp.cleanup()

    def run_artifact(self):
        context = SimpleNamespace(get_files_found=lambda: self.files,
                                  get_relative_path=lambda path: path)
        return sf.samsungFinderSearchHistory.__wrapped__(context)

    def test_headers_and_source(self):
        headers, rows, source = self.run_artifact()
        self.assertEqual([h[0] if isinstance(h, tuple) else h for h in headers],
                         ['Last Added', 'Word', 'Android User'])
        self.assertEqual(source, str(self.db))
        self.assertEqual(len(rows), 3)

    def test_newest_first_with_times_in_utc_seconds(self):
        rows = self.run_artifact()[1]
        self.assertEqual(rows[0], (datetime(2026, 1, 2, tzinfo=timezone.utc), 'beta', '0'))
        self.assertEqual(rows[1], (datetime(2026, 1, 1, tzinfo=timezone.utc), 'alpha', '0'))

    def test_a_zero_time_is_blank_and_the_word_is_kept(self):
        self.assertEqual(self.run_artifact()[1][2], ('', 'gamma', '0'))

    def test_a_low_millisecond_value_is_read_as_milliseconds(self):
        searched = sf._searched  # pylint: disable=protected-access
        self.assertEqual(searched(86400999), datetime(1970, 1, 2, tzinfo=timezone.utc))
        self.assertEqual(searched('not a number'), '')

    def test_a_second_users_database_is_read_with_its_user(self):
        second = finder_db(self.temp.name, 'data', 'user', '10')
        make_db(second, [('work', FIRST)])
        self.files.append(str(second))
        _, found, source = self.run_artifact()
        rows = {r[1]: r for r in found}
        self.assertEqual(source.split('\n'), [str(self.db), str(second)])
        self.assertEqual(rows['work'][2], '10')
        self.assertEqual(rows['alpha'][2], '0')

    def test_differing_data_data_and_user_0_copies_are_both_read(self):
        mirror = finder_db(self.temp.name, 'data', 'user', '0')
        make_db(mirror, [('alpha', FIRST), ('only in mirror', LATER)])
        self.files.append(str(mirror))
        words = [r[1] for r in self.run_artifact()[1]]
        self.assertEqual(words.count('alpha'), 1)
        self.assertIn('only in mirror', words)

    def test_a_damaged_copy_keeps_the_other_users_rows(self):
        damaged = finder_db(self.temp.name, 'data', 'user', '10')
        damaged.parent.mkdir(parents=True)
        damaged.write_bytes(b'not a database' * 400)
        self.files.insert(0, str(damaged))
        _, rows, source = self.run_artifact()
        self.assertEqual(sorted(r[1] for r in rows), ['alpha', 'beta', 'gamma'])
        self.assertIn(str(damaged), source.split('\n'))

    def test_copies_differing_below_the_second_are_both_kept(self):
        mirror = finder_db(self.temp.name, 'data', 'user', '0')
        make_db(mirror, [('alpha', FIRST + 400), ('beta', LATER), ('gamma', 0)])
        self.files.append(str(mirror))
        words = [r[1] for r in self.run_artifact()[1]]
        self.assertEqual(words.count('alpha'), 2)
        self.assertEqual(words.count('beta'), 1)

    def test_a_database_without_the_table_gives_no_rows_and_is_named(self):
        empty = finder_db(self.temp.name, 'other', 'data', 'data')
        empty.parent.mkdir(parents=True)
        con = sqlite3.connect(empty)
        con.execute('CREATE TABLE raw_data (_id INTEGER PRIMARY KEY)')
        con.commit()
        con.close()
        self.files = [str(empty)]
        _, rows, source = self.run_artifact()
        self.assertEqual(rows, [])
        self.assertEqual(source, str(empty))


if __name__ == '__main__':
    unittest.main()
