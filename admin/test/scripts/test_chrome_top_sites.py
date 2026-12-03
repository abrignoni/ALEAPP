"""chromeTopSites reads the top_sites table of Chromium's Top Sites database.

The databases are synthetic, written here, so no value comes from an extraction. The cases are
a table with the redirects column (the public behaviour, unchanged), a table without it (rows
with a blank Redirects, where before no row came out), a database without the table (logged, no rows,
its path still among the source paths) and a second file that cannot be opened (listed among the
source paths with no rows, the first file's rows kept).
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import chromeTopSites as module


class ChromeTopSitesTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, package, schema, rows):
        path = self.root / 'data' / 'data' / package / 'app_chrome' / 'Default' / 'Top Sites'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute(schema)
        if rows:
            marks = ', '.join('?' * len(rows[0]))
            db.executemany(f'INSERT INTO top_sites VALUES ({marks})', rows)
        db.commit()
        db.close()
        return str(path)

    def _run(self, paths):
        context = SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return module.get_chromeTopSites.__wrapped__(context)

    def test_the_path_patterns(self):
        patterns = module.__artifacts_v2__['get_chromeTopSites']['paths']
        for path, expected in (('/x/data/data/com.android.chrome/app_chrome/Default/Top Sites', True),
                               ('/x/data/data/com.android.chrome/app_chrome/Default/Top Sites-journal', True),
                               ('/x/data/data/com.sec.android.app.sbrowser/app_sbrowser/Default/Top Sites', True),
                               ('/x/data/data/com.android.chrome/app_chrome/Profile 1/Top Sites', False),
                               ('/x/data/data/com.android.chrome/app_chrome/Default/History', False)):
            self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)

    def test_with_and_without_the_redirects_column(self):
        old = self._db('com.android.chrome',
                       'CREATE TABLE top_sites (url LONGVARCHAR PRIMARY KEY, url_rank INTEGER, '
                       'title LONGVARCHAR, redirects LONGVARCHAR)',
                       [('https://b.example/', 1, 'B', 'https://b.example/ https://b2.example/'),
                        ('https://a.example/', 0, 'A', 'https://a.example/')])
        new = self._db('com.brave.browser',
                       'CREATE TABLE top_sites (url LONGVARCHAR PRIMARY KEY, url_rank INTEGER, title LONGVARCHAR)',
                       [('https://d.example/', 1, 'D'), ('https://c.example/', 0, 'C')])

        headers, rows, source = self._run([old, new])

        self.assertEqual(headers, ['URL', 'Rank', 'Title', 'Redirects', 'Browser Name'])
        self.assertEqual(rows, [
            ('https://a.example/', 0, 'A', 'https://a.example/', 'Chrome'),
            ('https://b.example/', 1, 'B', 'https://b.example/ https://b2.example/', 'Chrome'),
            ('https://c.example/', 0, 'C', None, 'Brave'),
            ('https://d.example/', 1, 'D', None, 'Brave'),
        ])
        self.assertEqual(source, '\n'.join([old, new]))

    def test_a_database_without_the_table_is_logged_and_gives_no_rows(self):
        other = self._db('com.android.chrome', 'CREATE TABLE meta (key LONGVARCHAR, value LONGVARCHAR)', [])
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run([other])
        self.assertEqual(rows, [])
        self.assertEqual(source, other)
        self.assertTrue(any('Unable to read data/data/com.android.chrome/app_chrome/Default/Top Sites' in str(call)
                            for call in log.call_args_list))


    def test_a_second_file_that_cannot_be_opened_keeps_the_first_files_rows(self):
        first = self._db('com.android.chrome',
                         'CREATE TABLE top_sites (url LONGVARCHAR PRIMARY KEY, url_rank INTEGER, title LONGVARCHAR)',
                         [('https://a.example/', 0, 'A')])
        # a folder named Top Sites: SQLite cannot open it, so open_sqlite_db_readonly returns None
        second = self.root / 'data' / 'data' / 'com.brave.browser' / 'app_chrome' / 'Default' / 'Top Sites'
        second.mkdir(parents=True)
        _, rows, source = self._run([first, str(second)])
        self.assertEqual(rows, [('https://a.example/', 0, 'A', None, 'Chrome')])
        self.assertEqual(source.split('\n'), [first, str(second)])


if __name__ == '__main__':
    unittest.main()
