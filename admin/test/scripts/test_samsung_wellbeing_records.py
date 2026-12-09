"""Samsung Digital Wellbeing tables beyond usageEvents are reported as stored."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import swellbeing


class SamsungWellbeingRecordsTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.root = Path(self.directory.name)
        db_dir = self.root / 'data/data/com.samsung.android.forest/databases'
        db_dir.mkdir(parents=True)
        self.common = db_dir / 'dwbCommon.db'
        self.persistent = db_dir / 'persistentMapDb.db'

        db = sqlite3.connect(self.common)
        try:
            db.executescript('''
                CREATE TABLE focusMode(modeId INTEGER, name TEXT, startTimeStamp INTEGER,
                    endTimeStamp INTEGER, usageCount INTEGER, type INTEGER, isEdited INTEGER);
                CREATE TABLE FocusTargetApps(modeId INTEGER, appPkgName TEXT);
                CREATE TABLE foundPackages(pkgId INTEGER, name TEXT, categoryId INTEGER,
                    isCategoryFixed INTEGER);
                CREATE TABLE Logging(id INTEGER, timeStamp INTEGER, key TEXT, value TEXT);
                CREATE TABLE notiSummary(notiId INTEGER, pkgId INTEGER, timeStamp INTEGER);
            ''')
            db.execute("INSERT INTO focusMode VALUES(1, 'Study', 1000000000000, 0, 3, 10, 1)")
            db.executemany('INSERT INTO FocusTargetApps VALUES(1, ?)', [('example.one',), ('example.two',)])
            db.execute("INSERT INTO foundPackages VALUES(7, 'example.one', -1, 0)")
            db.execute("INSERT INTO Logging VALUES(8, 1000000000000, 'DWB', 'stored value')")
            db.execute('INSERT INTO notiSummary VALUES(9, 7, 1000000000000)')
            db.commit()
        finally:
            db.close()
        db = sqlite3.connect(self.persistent)
        try:
            db.executescript('''
                CREATE TABLE persistenceOne(id INTEGER, name TEXT, value TEXT);
                CREATE TABLE android_metadata(locale TEXT);
            ''')
            db.executemany('INSERT INTO persistenceOne VALUES(?, ?, ?)', [(1, 'stored_key', 'stored_value'), (2, 'boot_time', '1000000000000'), (3, 'start_time', '900')])
            db.commit()
        finally:
            db.close()

    def tearDown(self):
        self.directory.cleanup()

    def _context(self):
        files = [str(self.common), str(self.persistent)]
        return SimpleNamespace(get_files_found=lambda: files,
                               get_relative_path=lambda path: Path(path).relative_to(self.root).as_posix())

    def test_additional_wellbeing_records(self):
        context = self._context()
        _headers, focus_modes, _source = swellbeing.samsung_wellbeing_focus_modes.__wrapped__(context)
        _headers, packages, _source = swellbeing.samsung_wellbeing_packages.__wrapped__(context)
        _headers, logs, _source = swellbeing.samsung_wellbeing_log.__wrapped__(context)
        _headers, notifications, _source = swellbeing.samsung_wellbeing_notification_summary.__wrapped__(context)
        _headers, persistent, _source = swellbeing.samsung_wellbeing_persistent_map.__wrapped__(context)

        self.assertEqual(focus_modes[0][0:2], (1, 'Study'))
        self.assertEqual(focus_modes[0][7], 'example.one, example.two')
        self.assertEqual(packages[0][0:4], (7, 'example.one', -1, 0))
        self.assertEqual(logs[0][0], 8)
        self.assertEqual(logs[0][3], 'stored value')
        self.assertEqual(notifications[0][0:4], (9, notifications[0][1], 7, 'example.one'))
        self.assertEqual(persistent[0][0:5], ('persistenceOne', 1, 'stored_key', 'stored_value', ''))
        self.assertEqual(persistent[1][2], 'boot_time')
        self.assertEqual(persistent[1][4].year, 2001)
        self.assertEqual(persistent[2][4], '')

    def test_differing_storage_views_are_unioned(self):
        mirror_dir = self.root / 'data/user/0/com.samsung.android.forest/databases'
        mirror_dir.mkdir(parents=True)
        mirror = mirror_dir / 'dwbCommon.db'
        mirror.write_bytes(self.common.read_bytes())
        db = sqlite3.connect(mirror)
        try:
            db.execute("INSERT INTO Logging VALUES(10, 1000000000001, 'DWB', 'only in mirror')")
            db.commit()
        finally:
            db.close()
        files = [str(self.common), str(mirror)]
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda path: Path(path).relative_to(self.root).as_posix())

        _headers, logs, _source = swellbeing.samsung_wellbeing_log.__wrapped__(context)

        self.assertEqual(sorted(row[0] for row in logs), [8, 10])


if __name__ == '__main__':
    unittest.main()
