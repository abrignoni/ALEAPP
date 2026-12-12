"""get_wellbeing_apps reads the apps and suspensions tables of Digital Wellbeing's app_config.

The CREATE TABLE statements of apps and suspensions are the ones stored on the public image pixel7a_a14 (the
same tables on the other public images); every value is made up. The cases are the owner's store under
data/data and data/user/0 (read once), a second user's store, a package with no timer, warning or suspension
(not reported), a timer of 90 seconds, two suspension reasons, a suspension alone, a store without the
suspensions table and a damaged store.
"""
import datetime
import fnmatch
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import wellbeing

CONFIG = 'com.google.android.apps.wellbeing/databases/app_config'


def make_config(path, apps, suspensions=(), with_suspensions=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE apps (_id INTEGER PRIMARY KEY,package_name TEXT NOT NULL UNIQUE ON CONFLICT ABORT,'
               'is_system BOOLEAN DEFAULT 0,allow_suspend BOOLEAN DEFAULT 1,limit_millis INTEGER DEFAULT NULL, '
               'observer_id INTEGER UNIQUE DEFAULT NULL, last_warning_remaining_millis INTEGER DEFAULT NULL, '
               'last_warning_epoch_millis INTEGER DEFAULT NULL, last_warning_notification_id INTEGER DEFAULT NULL)')
    db.executemany('INSERT INTO apps (_id, package_name, is_system, allow_suspend, limit_millis, '
                   'last_warning_epoch_millis) VALUES (?, ?, ?, ?, ?, ?)', apps)
    if with_suspensions:
        db.execute('CREATE TABLE suspensions (_id INTEGER PRIMARY KEY,package_id INTEGER REFERENCES '
                   'apps(_id) ON UPDATE CASCADE ON DELETE CASCADE,reason INTEGER,UNIQUE(package_id,reason))')
        db.executemany('INSERT INTO suspensions (package_id, reason) VALUES (?, ?)', suspensions)
    db.commit()
    db.close()


class WellbeingApps(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.root = pathlib.Path(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def test_path_pattern_matches_app_config_and_not_temporary_app_config(self):
        paths = wellbeing.__artifacts_v2__['get_wellbeing_apps']['paths']
        self.assertTrue(any(fnmatch.fnmatch(f'extraction/data/user/10/{CONFIG}', p) for p in paths))
        decoy = f'extraction/data/data/{CONFIG}'.replace('/app_config', '/temporary_app_config')
        self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in paths))

    def test_apps_rows_per_user(self):
        owner_apps = [(1, 'com.example.zeta', 0, 1, 5400000, 1700000000000),
                      (2, 'com.example.alpha', 1, 0, 0, 0)]
        make_config(self.root / 'data/data' / CONFIG, owner_apps, [(1, 2), (1, 1)])
        make_config(self.root / 'data/user/0' / CONFIG, owner_apps, [(1, 2), (1, 1)])
        make_config(self.root / 'data/user/10' / CONFIG, [(1, 'com.example.second', 0, 1, 90000, None)])
        files = [str(self.root / relative) for relative in
                 (f'data/data/{CONFIG}', f'data/data/{CONFIG}-wal', f'data/user/0/{CONFIG}', f'data/user/10/{CONFIG}')]
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())

        headers, rows, source = wellbeing.get_wellbeing_apps.__wrapped__(context)

        self.assertEqual(headers, (('Last Timer Warning', 'datetime'), 'Android User', 'Package Name',
                                   'System App (as stored)', 'Allow Pause (as stored)', 'App Timer (minutes)',
                                   'Paused (as stored)'))
        warned = datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=datetime.timezone.utc)
        self.assertEqual(rows, [(warned, '0', 'com.example.zeta', 0, 1, 90.0, '1,2'),
                                ('', '10', 'com.example.second', 0, 1, 1.5, '')])
        self.assertEqual(source, '\n'.join([str(self.root / 'data/data' / CONFIG),
                                            str(self.root / 'data/user/10' / CONFIG)]))

    def run_on(self, relatives):
        files = [str(self.root / relative) for relative in relatives]
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        _headers, rows, source = wellbeing.get_wellbeing_apps.__wrapped__(context)
        return rows, source

    def test_a_suspension_alone_is_reported(self):
        make_config(self.root / 'data/user/0' / CONFIG, [(1, 'com.example.paused', 0, 1, None, None),
                                                         (2, 'com.example.plain', 0, 1, None, None)], [(1, 3)])
        rows, _source = self.run_on([f'data/user/0/{CONFIG}'])
        self.assertEqual(rows, [('', '0', 'com.example.paused', 0, 1, '', '3')])

    def test_store_without_suspensions_keeps_its_app_rows(self):
        make_config(self.root / 'data/user/0' / CONFIG, [(1, 'com.example.timer', 0, 1, 600000, None)],
                    with_suspensions=False)
        rows, _source = self.run_on([f'data/user/0/{CONFIG}'])
        self.assertEqual(rows, [('', '0', 'com.example.timer', 0, 1, 10.0, '')])

    def test_a_damaged_store_does_not_hide_the_others_and_is_listed(self):
        make_config(self.root / 'data/user/0' / CONFIG, [(1, 'com.example.good', 0, 1, 600000, None)])
        bad = self.root / 'data/user/10' / CONFIG
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'SQLite format 3\x00' + b'\xff' * 4080)
        rows, source = self.run_on([f'data/user/0/{CONFIG}', f'data/user/10/{CONFIG}'])
        self.assertEqual([row[2] for row in rows], ['com.example.good'])
        self.assertEqual(source.split('\n'), [str(self.root / 'data/user/0' / CONFIG), str(bad)])


if __name__ == '__main__':
    unittest.main()
