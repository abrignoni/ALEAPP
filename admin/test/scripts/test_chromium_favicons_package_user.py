"""Chromium Favicons reports the Android user before Browser and the browser package after it.

The favicons, favicon_bitmaps and icon_mapping tables use column names and types of Chromium's Favicons
database; every value is made up. The cases are the owner's Chrome database under /data/data and its
byte-identical /data/user/0 copy (read once) and a Samsung Internet database of a second Android user under
/data/user/10. The other columns keep their names, order and values.
"""
import pathlib
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import chromiumFavicons as module

SCHEMA = '''
CREATE TABLE favicons (id INTEGER PRIMARY KEY, url LONGVARCHAR NOT NULL, icon_type INTEGER DEFAULT 1);
CREATE TABLE favicon_bitmaps (id INTEGER PRIMARY KEY, icon_id INTEGER NOT NULL, last_updated INTEGER DEFAULT 0,
    image_data BLOB, width INTEGER DEFAULT 0, height INTEGER DEFAULT 0, last_requested INTEGER NOT NULL DEFAULT 0);
CREATE TABLE icon_mapping (id INTEGER PRIMARY KEY, page_url LONGVARCHAR NOT NULL, icon_id INTEGER);
INSERT INTO favicons VALUES (1, 'https://example.org/favicon.ico', 1);
INSERT INTO favicon_bitmaps VALUES (1, 1, 13344473600000000, X'6963', 16, 16, 0);
INSERT INTO icon_mapping VALUES (1, 'https://example.org/', 1);
'''


class PackageAndUser(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.root = pathlib.Path(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def _db(self, folder, script=SCHEMA):
        path = self.root / folder / 'Favicons'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(str(path))
        db.executescript(script)
        db.close()
        return str(path)

    def test_user_before_browser_and_package_after_it(self):
        owner = self._db('data/data/com.android.chrome/app_chrome/Default')
        copy = self._db('data/user/0/com.android.chrome/app_chrome/Default')
        second = self._db('data/user/10/com.sec.android.app.sbrowser/app_sbrowser/Default',
                          SCHEMA.replace('https://example.org/', 'https://example.com/'))
        context = SimpleNamespace(get_files_found=lambda: [owner, copy, second],
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'check_in_embedded_media', return_value='media-ref'):
            headers, rows, _source = module.chromiumFavicons.__wrapped__(context)

        names = tuple(h[0] if isinstance(h, tuple) else h for h in headers)
        self.assertEqual(names, ('Last Updated', 'Last Requested', 'Page URL', 'In History', 'Icon URL', 'Icon Type',
                                 'Sizes', 'Icon', 'Page URL Type', 'Android User', 'Browser', 'Browser Package'))
        self.assertEqual(len(rows), 2)  # the /data/user/0 copy has the same bytes and is read once
        self.assertEqual(sorted(row[2:3] + row[9:] for row in rows), [
            ('https://example.com/', '10', 'Browser', 'com.sec.android.app.sbrowser'),
            ('https://example.org/', '0', 'Chrome', 'com.android.chrome')])

    def _report(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'check_in_embedded_media', return_value='media-ref'):
            _, rows, sources = module.chromiumFavicons.__wrapped__(context)
        return rows, sources.splitlines()

    def test_identical_bytes_stay_separate_across_users_and_packages(self):
        owner = self._db('data/data/com.android.chrome/app_chrome/Default')
        alias = self._db('data/user/0/com.android.chrome/app_chrome/Default')
        second = self._db('data_mirror/data_ce/null/10/com.android.chrome/app_chrome/Default')
        beta = self._db('data/data/com.android.chrome.beta/app_chrome/Default')
        paths = [alias, second, beta, owner]
        self.assertEqual(len({pathlib.Path(p).read_bytes() for p in paths}), 1)
        rows, sources = self._report(paths)
        self.assertCountEqual([row[9:] for row in rows], [
            ('0', 'Chrome', 'com.android.chrome'),
            ('10', 'Chrome', 'com.android.chrome'),
            ('0', 'Chrome', 'com.android.chrome.beta')])
        self.assertCountEqual(sources, [owner, second, beta])

    def test_differing_views_keep_new_mappings_and_count_shared_ones_once(self):
        owner = self._db('data/data/com.android.chrome/app_chrome/Default')
        alias = self._db('data/user/0/com.android.chrome/app_chrome/Default',
                         SCHEMA + "INSERT INTO icon_mapping VALUES (2, 'https://example.org/second', 1);")
        rows, sources = self._report([owner, alias])
        self.assertCountEqual([row[2] for row in rows], ['https://example.org/', 'https://example.org/second'])
        self.assertCountEqual(sources, [owner, alias])


if __name__ == '__main__':
    unittest.main()
