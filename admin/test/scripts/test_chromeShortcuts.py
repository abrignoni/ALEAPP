"""chromeShortcuts: Shortcuts databases of Chrome, Samsung Internet and Opera.

The databases are synthetic, written here, so no value comes from an extraction. The cases are a
Chrome database (read as before), the owner's Samsung Internet database under data/data and
data/user/0 (read once), and an Opera database of a second Android user under data/user/10, whose
profile files sit directly in app_opera.
"""
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import chromeShortcuts as module

SCHEMA = '''
CREATE TABLE omni_box_shortcuts (id VARCHAR PRIMARY KEY, text VARCHAR, fill_into_edit VARCHAR, url VARCHAR,
    contents VARCHAR, contents_class VARCHAR, description VARCHAR, description_class VARCHAR,
    transition INTEGER, type INTEGER, keyword VARCHAR, last_access_time INTEGER, number_of_hits INTEGER);
CREATE TABLE meta (key LONGVARCHAR NOT NULL UNIQUE PRIMARY KEY, value LONGVARCHAR);
INSERT INTO meta VALUES ('version', '1');
'''


def _row(text, url):
    # 13344473600000000 microseconds since 1601-01-01 is 2023-11-14 22:13:20 UTC
    return (f"INSERT INTO omni_box_shortcuts VALUES ('{text}', '{text}', '{text}', '{url}', '{text}', '', "
            f"'', '', 1, 1, NULL, 13344473600000000, 2);")


class ChromeShortcutsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, folder, text, url):
        path = self.root / folder / 'Shortcuts'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(str(path))
        db.executescript(SCHEMA + _row(text, url))
        db.close()
        return path

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix()
                                  if p else '')
        return module.chromeShortcuts.__wrapped__(context)

    def test_chrome_samsung_internet_and_opera(self):
        paths = [self._db('data/data/com.android.chrome/app_chrome/Default', 'chr', 'https://example.com/'),
                 self._db('data/data/com.sec.android.app.sbrowser/app_sbrowser/Default', 'sam',
                          'https://example.org/'),
                 self._db('data/user/0/com.sec.android.app.sbrowser/app_sbrowser/Default', 'sam',
                          'https://example.org/'),
                 self._db('data/user/10/com.opera.browser/app_opera', 'ope', 'https://example.net/')]
        headers, rows, source = self._run(paths)

        self.assertEqual(headers[-2:], ('Browser Package', 'Android User'))
        self.assertEqual(sorted((r[1], r[4], r[-2], r[-1]) for r in rows),
                         [('chr', 'https://example.com/', 'com.android.chrome', '0'),
                          ('ope', 'https://example.net/', 'com.opera.browser', '10'),
                          ('sam', 'https://example.org/', 'com.sec.android.app.sbrowser', '0')])
        self.assertEqual(str(rows[0][0]), '2023-11-14 22:13:20+00:00')
        self.assertEqual(len(source.split('\n')), 3)

    def test_patterns_match_the_three_folders_only(self):
        import fnmatch
        patterns = module.__artifacts_v2__['chromeShortcuts']['paths']
        for path, expected in (('x/data/data/com.sec.android.app.sbrowser/app_sbrowser/Default/Shortcuts', True),
                               ('x/data/user/10/com.opera.browser/app_opera/Shortcuts', True),
                               ('x/data/data/com.android.chrome/app_chrome/Default/Shortcuts', True),
                               ('x/data/data/com.example/app_webview/Default/Shortcuts', False)):
            self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)


if __name__ == '__main__':
    unittest.main()
