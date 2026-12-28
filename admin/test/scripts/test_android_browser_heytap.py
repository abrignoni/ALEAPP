"""androidBrowser reads browser2.db of the AOSP Browser and of the HeyTap browser (com.heytap.browser).

The tables carry the BrowserProvider2 columns the module reads, with invented values; the HeyTap history
has its extra iflow_source column and its bookmarks table lacks account_type, as a vendor build can. The
cases are the path patterns (with a decoy package), the App column on the rows of each package (taken from
the folder right above databases, so a nested copy is named by its own package), byte-identical databases of
the two packages both read, byte-identical databases of two roots with no Android user in the path both read,
and a missing column read as empty with the rows kept.
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from contextlib import closing
from types import SimpleNamespace

from scripts.artifacts import androidBrowser as module

AOSP = '''
CREATE TABLE history (_id INTEGER PRIMARY KEY, title TEXT, url TEXT, created INTEGER, date INTEGER,
    visits INTEGER, user_entered INTEGER);
CREATE TABLE bookmarks (_id INTEGER PRIMARY KEY, title TEXT, url TEXT, folder INTEGER, parent INTEGER,
    deleted INTEGER, account_name TEXT, account_type TEXT, created INTEGER, modified INTEGER);
CREATE TABLE searches (_id INTEGER PRIMARY KEY, search TEXT, date INTEGER);
INSERT INTO history VALUES (1, 'Example', 'https://example.org/', 0, 1700000000000, 1, 0);
INSERT INTO bookmarks VALUES (1, 'Bookmarks', NULL, 1, NULL, 0, NULL, NULL, 1700000000000, 0);
INSERT INTO searches VALUES (1, 'aosp words', 1700000000000);
'''
HEYTAP = '''
CREATE TABLE history (_id INTEGER PRIMARY KEY, title TEXT, url TEXT, created INTEGER, date INTEGER,
    visits INTEGER, user_entered INTEGER, type INTEGER, iflow_source TEXT);
CREATE TABLE bookmarks (_id INTEGER PRIMARY KEY, title TEXT, url TEXT, folder INTEGER, parent INTEGER,
    deleted INTEGER, account_name TEXT, created INTEGER, modified INTEGER);
CREATE TABLE searches (_id INTEGER PRIMARY KEY, search TEXT, date INTEGER);
INSERT INTO history VALUES (7, 'News', 'https://example.net/', 0, 1700000100000, 3, 0, 0, '');
INSERT INTO bookmarks VALUES (2, 'Folder', NULL, 1, NULL, 0, NULL, 1700000100000, 0);
INSERT INTO bookmarks VALUES (3, 'Site', 'https://example.com/', 0, 2, 0, NULL, 1700000200000, 1700000200000);
INSERT INTO searches VALUES (4, 'heytap words', 1700000100000);
'''


class AndroidBrowserHeyTapTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, package, script, parent='data/data'):
        path = self.root / parent / package / 'databases' / 'browser2.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.executescript(script)
        db.close()
        return str(path)

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return function.__wrapped__(context)

    def test_the_patterns_take_both_packages(self):
        for name in ('androidBrowserHistory', 'androidBrowserBookmarks', 'androidBrowserSearches'):
            patterns = module.__artifacts_v2__[name]['paths']
            for package in ('com.android.browser', 'com.heytap.browser'):
                self.assertTrue(any(fnmatch.fnmatch(f'x/data/data/{package}/databases/browser2.db', p)
                                    for p in patterns), (name, package))
            self.assertFalse(any(fnmatch.fnmatch('x/data/data/com.heytap.browser.decoy/databases/browser2.db', p)
                                 for p in patterns), name)

    def test_the_app_is_the_folder_above_databases_and_equal_bytes_of_two_apps_are_both_read(self):
        nested = self._db('com.android.browser', AOSP, 'export/com.heytap.browser/data/data')
        twin = self._db('com.heytap.browser', AOSP)
        headers, rows, source = self._run(module.androidBrowserSearches, [nested, twin])
        self.assertEqual(sorted(row[headers.index('App')] for row in rows),
                         ['com.android.browser', 'com.heytap.browser'])
        self.assertEqual(sorted(source.split('\n')), sorted([nested, twin]))

    def test_equal_bytes_in_two_roots_without_an_android_user_are_both_read(self):
        first = self._db('com.heytap.browser', HEYTAP, 'export_a')
        second = self._db('com.heytap.browser', HEYTAP, 'export_b')
        headers, rows, source = self._run(module.androidBrowserSearches, [first, second])
        self.assertEqual([(row[headers.index('Android User')], row[headers.index('Search')]) for row in rows],
                         [('', 'heytap words'), ('', 'heytap words')])
        self.assertEqual(sorted(source.split('\n')), sorted([first, second]))

    def test_each_row_names_its_app(self):
        paths = [self._db('com.android.browser', AOSP), self._db('com.heytap.browser', HEYTAP)]
        headers, rows, _ = self._run(module.androidBrowserHistory, paths)
        app, url = headers.index('App'), headers.index('URL')
        self.assertEqual(sorted((row[app], row[url]) for row in rows),
                         [('com.android.browser', 'https://example.org/'), ('com.heytap.browser', 'https://example.net/')])
        headers, rows, _ = self._run(module.androidBrowserSearches, paths)
        app, search = headers.index('App'), headers.index('Search')
        self.assertEqual(sorted((row[app], row[search]) for row in rows),
                         [('com.android.browser', 'aosp words'), ('com.heytap.browser', 'heytap words')])

    def test_bookmarks_without_account_type_keep_their_rows(self):
        paths = [self._db('com.heytap.browser', HEYTAP)]
        headers, rows, _ = self._run(module.androidBrowserBookmarks, paths)
        self.assertEqual([(row[headers.index('Title')], row[headers.index('Parent Folder')],
                           row[headers.index('Account Type')]) for row in rows],
                         [('Folder', '', ''), ('Site', 'Folder', '')])

    def test_owner_aliases_count_once_and_the_second_user_keeps_the_same_bytes(self):
        roots = ('data/data', 'data/user/0', 'data_mirror/data_ce/null/0', 'data/user/10')
        paths = [self._db('com.heytap.browser', HEYTAP, root) for root in roots]
        self.assertEqual(len({pathlib.Path(p).read_bytes() for p in paths}), 1)
        headers, rows, sources = self._run(module.androidBrowserSearches, paths)
        self.assertCountEqual([str(r[headers.index('Android User')]) for r in rows], ['0', '10'])
        self.assertCountEqual(sources.splitlines(), [paths[0], paths[3]])

    def _wal_copy(self, root, term):
        path = self._db('com.heytap.browser', HEYTAP, root)
        with closing(sqlite3.connect(path)) as db:
            db.execute('PRAGMA journal_mode=WAL')
            db.execute('INSERT INTO searches VALUES (5, ?, 1700000200000)', (term,))
            db.commit()
            # Copy the committed database and its log before the connection closes and checkpoints.
            copy = self.root / 'case' / pathlib.Path(path).relative_to(self.root)
            copy.parent.mkdir(parents=True)
            for suffix in ('', '-wal', '-shm'):
                shutil.copyfile(path + suffix, str(copy) + suffix)
        return str(copy)

    def test_two_exports_keep_both_logs_for_identical_main_files(self):
        paths = [self._wal_copy('a/data/data', 'first'), self._wal_copy('b/data/data', 'second')]
        self.assertEqual(pathlib.Path(paths[0]).read_bytes(), pathlib.Path(paths[1]).read_bytes())
        headers, rows, sources = self._run(module.androidBrowserSearches, paths)
        self.assertCountEqual([r[headers.index('Search')] for r in rows],
                              ['heytap words', 'first', 'heytap words', 'second'])
        self.assertCountEqual(sources.splitlines(), paths)

    def test_two_views_with_different_logs_share_one_common_row(self):
        paths = [self._wal_copy('data/data', 'first'), self._wal_copy('data/user/0', 'second')]
        self.assertEqual(pathlib.Path(paths[0]).read_bytes(), pathlib.Path(paths[1]).read_bytes())
        headers, rows, sources = self._run(module.androidBrowserSearches, paths)
        self.assertCountEqual([r[headers.index('Search')] for r in rows], ['heytap words', 'first', 'second'])
        self.assertCountEqual(sources.splitlines(), paths)


if __name__ == '__main__':
    unittest.main()
