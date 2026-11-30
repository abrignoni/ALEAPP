"""Samsung Finder - App Launches: rows from a made-up Application.db.

The tables use the CREATE TABLE text of Finder's ApplicationsDatabase (Room) and of the
older open helper. Every value is invented.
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

ROOM_LAUNCH = ('CREATE TABLE IF NOT EXISTS `launch_app_info` (`_id` INTEGER PRIMARY KEY '
               'AUTOINCREMENT NOT NULL, `package` TEXT, `class` TEXT, `user` INTEGER NOT NULL, '
               '`launch_time` INTEGER NOT NULL)')
OLD_LAUNCH = ('CREATE TABLE launch_app_info ( _id INTEGER PRIMARY KEY AUTOINCREMENT, '
              'package TEXT, class TEXT, user INTEGER, launch_time LONG )')
PACKAGE_LIST = ('CREATE TABLE IF NOT EXISTS `package_list` (`_id` INTEGER PRIMARY KEY '
                'AUTOINCREMENT NOT NULL, `package` TEXT, `class` TEXT, `user` INTEGER NOT NULL, '
                '`name` TEXT COLLATE LOCALIZED, `consonant` TEXT COLLATE LOCALIZED)')
FIRST = 1767225600000   # 2026-01-01 00:00:00 UTC, in milliseconds
LATER = 1767312000500   # 2026-01-02 00:00:00.500 UTC


def make_db(path, launches, packages, launch_schema=ROOM_LAUNCH):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    # The app's LOCALIZED collation exists only on the writer, as on a device.
    con.create_collation('LOCALIZED', lambda a, b: (a > b) - (a < b))
    con.execute(launch_schema)
    con.execute(PACKAGE_LIST)
    con.executemany('INSERT INTO launch_app_info (package, class, user, launch_time) '
                    'VALUES (?, ?, ?, ?)', launches)
    con.executemany('INSERT INTO package_list (package, class, user, name) VALUES (?, ?, ?, ?)',
                    packages)
    con.commit()
    con.close()


def finder_db(root, *parts):
    return Path(root).joinpath(*parts, 'com.samsung.android.app.galaxyfinder', 'databases',
                               'Application.db')


LAUNCHES = [('com.example.one', 'com.example.one.Main', 0, FIRST),
            ('com.example.two', 'com.example.two.Main', 0, LATER),
            ('com.example.one', 'com.example.one.Main', 0, LATER + 1000),
            ('com.example.gone', 'com.example.gone.Main', 0, FIRST - 1000)]
PACKAGES = [('com.example.one', 'com.example.one.Main', 0, 'One'),
            ('com.example.one', 'com.example.one.Main', 0, 'One'),
            ('com.example.two', 'com.example.two.Main', 0, 'Two')]


class SamsungFinderAppLaunchesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = finder_db(self.temp.name, 'data', 'data')
        make_db(self.db, LAUNCHES, PACKAGES)
        wal = Path(str(self.db) + '-wal')
        wal.write_bytes(b'')
        self.files = [str(self.db), str(wal)]

    def tearDown(self):
        self.temp.cleanup()

    def run_artifact(self):
        context = SimpleNamespace(get_files_found=lambda: self.files,
                                  get_relative_path=lambda path: path)
        return sf.samsungFinderAppLaunches.__wrapped__(context)

    def test_headers_and_source(self):
        headers, rows, source = self.run_artifact()
        self.assertEqual([h[0] if isinstance(h, tuple) else h for h in headers],
                         ['Launch Time', 'App Name', 'Package', 'Activity Class', 'App User ID',
                          'Android User'])
        self.assertEqual(source, str(self.db))
        self.assertEqual(len(rows), 4)

    def test_every_opening_is_a_row_newest_first_in_utc_seconds(self):
        rows = self.run_artifact()[1]
        self.assertEqual(rows[0], (datetime(2026, 1, 2, 0, 0, 1, tzinfo=timezone.utc), 'One',
                                   'com.example.one', 'com.example.one.Main', 0, '0'))
        self.assertEqual(rows[1][:3], (datetime(2026, 1, 2, tzinfo=timezone.utc), 'Two',
                                       'com.example.two'))
        self.assertEqual(rows[2][:2], (datetime(2026, 1, 1, tzinfo=timezone.utc), 'One'))

    def test_a_duplicate_package_list_key_does_not_add_rows(self):
        rows = self.run_artifact()[1]
        self.assertEqual(sum(1 for row in rows if row[2] == 'com.example.one'), 2)

    def test_an_app_missing_from_package_list_has_a_blank_name(self):
        rows = self.run_artifact()[1]
        self.assertEqual(rows[3][1:3], ('', 'com.example.gone'))

    def test_differing_names_for_one_key_are_joined(self):
        self.db.unlink()
        make_db(self.db, LAUNCHES[:1], PACKAGES[:1] + [('com.example.one', 'com.example.one.Main',
                                                        0, 'Uno')])
        self.assertEqual(self.run_artifact()[1][0][1], 'One | Uno')

    def test_the_older_schema_with_a_null_user_is_read(self):
        self.db.unlink()
        make_db(self.db, [('com.example.one', 'com.example.one.Main', None, FIRST)], PACKAGES,
                launch_schema=OLD_LAUNCH)
        rows = self.run_artifact()[1]
        self.assertEqual(rows, [(datetime(2026, 1, 1, tzinfo=timezone.utc), '',
                                 'com.example.one', 'com.example.one.Main', '', '0')])

    def test_a_missing_package_list_leaves_names_blank(self):
        con = sqlite3.connect(self.db)
        con.execute('DROP TABLE package_list')
        con.commit()
        con.close()
        rows = self.run_artifact()[1]
        self.assertEqual(len(rows), 4)
        self.assertEqual({row[1] for row in rows}, {''})

    def test_a_second_users_database_is_read_with_its_user(self):
        second = finder_db(self.temp.name, 'data', 'user', '10')
        make_db(second, [('com.example.work', 'com.example.work.Main', 10, LATER + 5000)], [])
        self.files.append(str(second))
        _, rows, source = self.run_artifact()
        self.assertEqual(source.split('\n'), [str(self.db), str(second)])
        self.assertEqual(rows[0][2], 'com.example.work')  # newest first across copies
        work = [row for row in rows if row[2] == 'com.example.work']
        self.assertEqual([(row[4], row[5]) for row in work], [(10, '10')])

    def test_two_views_of_user_0_share_rows_once(self):
        other = finder_db(self.temp.name, 'data', 'user', '0')
        make_db(other, LAUNCHES + [('com.example.three', 'com.example.three.Main', 0, FIRST)],
                PACKAGES)
        self.files.append(str(other))
        rows = self.run_artifact()[1]
        self.assertEqual(len(rows), 5)
        self.assertEqual(sum(1 for row in rows if row[2] == 'com.example.three'), 1)

    def test_a_file_that_is_not_a_database_gives_no_rows(self):
        self.db.write_bytes(b'not a database' * 100)
        _, rows, source = self.run_artifact()
        self.assertEqual(rows, [])
        self.assertEqual(source, str(self.db))

    def test_a_launch_two_views_share_is_listed_once_when_names_differ(self):
        other = finder_db(self.temp.name, 'data', 'user', '0')
        make_db(other, LAUNCHES, [('com.example.one', 'com.example.one.Main', 0, 'Renamed')])
        self.files.append(str(other))
        rows = self.run_artifact()[1]
        self.assertEqual(len(rows), 4)
        self.assertNotIn('Renamed', {row[1] for row in rows})  # the first copy's names

    def test_an_error_while_reading_rows_skips_only_that_copy(self):
        second = finder_db(self.temp.name, 'data', 'user', '10')
        make_db(second, [('com.example.work', 'com.example.work.Main', 10, FIRST)], [])
        self.files.append(str(second))
        real = sf.get_sqlite_db_records

        def failing(path, query, *args):
            if 'user/10' not in str(path).replace('\\', '/'):
                return real(path, query, *args)

            def rows():
                raise sqlite3.DatabaseError('database disk image is malformed')
                yield  # pylint: disable=unreachable
            return rows()
        sf.get_sqlite_db_records = failing
        try:
            rows = self.run_artifact()[1]
        finally:
            sf.get_sqlite_db_records = real
        self.assertEqual(len(rows), 4)
        self.assertNotIn('com.example.work', {row[2] for row in rows})

    def test_an_error_while_reading_names_keeps_the_launches(self):
        real = sf.get_sqlite_db_records

        def failing(path, query, *args):
            if 'package_list' not in query:
                return real(path, query, *args)

            def rows():
                yield ('com.example.one', 'com.example.one.Main', 0, 'One')
                raise sqlite3.DatabaseError('database disk image is malformed')
            return rows()
        sf.get_sqlite_db_records = failing
        try:
            rows = self.run_artifact()[1]
        finally:
            sf.get_sqlite_db_records = real
        self.assertEqual(len(rows), 4)
        self.assertEqual({row[1] for row in rows}, {''})

if __name__ == '__main__':
    unittest.main()
