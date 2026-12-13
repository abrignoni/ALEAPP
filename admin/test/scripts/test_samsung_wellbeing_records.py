"""Samsung Digital Wellbeing tables beyond usageEvents are reported as stored."""
import datetime
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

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
            db.executemany('INSERT INTO persistenceOne VALUES(?, ?, ?)', [(1, 'stored_key', 'stored_value'), (2, 'example_time', '1000000000000')])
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
        _headers, logs, _source = swellbeing.samsung_wellbeing_log.__wrapped__(context)
        _headers, notifications, _source = swellbeing.samsung_wellbeing_notification_summary.__wrapped__(context)
        _headers, persistent, _source = swellbeing.samsung_wellbeing_persistent_map.__wrapped__(context)

        self.assertEqual(focus_modes[0][0:4], (1, 'Study', 1000000000000, 0))
        self.assertEqual(focus_modes[0][7], 'example.one, example.two')
        self.assertEqual(logs[0][0], 8)
        self.assertEqual(logs[0][1:5], (datetime.datetime(2001, 9, 9, 1, 46, 40, tzinfo=datetime.timezone.utc),
                                        1000000000000, 'DWB', 'stored value'))
        self.assertEqual(notifications[0][0:4], (9, 1000000000000, 7, 'example.one'))
        self.assertEqual(persistent[0][0:5], ('persistenceOne', 1, 'stored_key', 'stored_value', '0'))
        self.assertEqual(persistent[1][2:4], ('example_time', '1000000000000'))
        self.assertEqual(len(persistent[1]), 6)

    def test_differing_storage_views_are_unioned(self):
        mirror_dir = self.root / 'data/user/0/com.samsung.android.forest/databases'
        mirror_dir.mkdir(parents=True)
        mirror = mirror_dir / 'dwbCommon.db'
        mirror.write_bytes(self.common.read_bytes())
        db = sqlite3.connect(mirror)
        try:
            db.execute("INSERT INTO Logging VALUES(10, 1000000000001, 'DWB', 'only in mirror')")
            db.execute("INSERT INTO focusMode VALUES(2, 'Mirror', 0, 0, 0, 0, 0)")
            db.execute('INSERT INTO notiSummary VALUES(10, 7, 1000000000001)')
            db.commit()
        finally:
            db.close()
        mirror_persistent = mirror_dir / 'persistentMapDb.db'
        mirror_persistent.write_bytes(self.persistent.read_bytes())
        db = sqlite3.connect(mirror_persistent)
        try:
            db.execute("INSERT INTO persistenceOne VALUES(3, 'mirror_key', 'mirror_value')")
            db.commit()
        finally:
            db.close()
        files = [str(self.common), str(mirror), str(self.persistent), str(mirror_persistent)]
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda path: Path(path).relative_to(self.root).as_posix())

        _headers, logs, _source = swellbeing.samsung_wellbeing_log.__wrapped__(context)
        _headers, focus_modes, _source = swellbeing.samsung_wellbeing_focus_modes.__wrapped__(context)
        _headers, notifications, _source = swellbeing.samsung_wellbeing_notification_summary.__wrapped__(context)
        _headers, persistent, _source = swellbeing.samsung_wellbeing_persistent_map.__wrapped__(context)

        # a row both copies hold is reported once; a row only the mirror holds is added
        self.assertEqual(sorted(row[0] for row in logs), [8, 10])
        self.assertEqual(sorted(row[0] for row in focus_modes), [1, 2])
        self.assertEqual(sorted(row[0] for row in notifications), [9, 10])
        self.assertEqual(sorted(row[1] for row in persistent), [1, 2, 3])

    def test_stored_zero_null_mode_and_partial_package_schema(self):
        db = sqlite3.connect(self.common)
        try:
            # untyped columns keep an integer 0; Samsung's TEXT columns would store '0'
            db.executescript('''
                DROP TABLE focusMode;
                CREATE TABLE focusMode(modeId, name, startTimeStamp, endTimeStamp, usageCount, type, isEdited);
                INSERT INTO focusMode VALUES(NULL, 0, 0, 0, 0, 0, 0);
                INSERT INTO FocusTargetApps VALUES(NULL, 'example.orphan');
                DROP TABLE Logging;
                CREATE TABLE Logging(id, timeStamp, key, value);
                INSERT INTO Logging VALUES(11, 1000000000000, 0, 0);
                DROP TABLE foundPackages;
                CREATE TABLE foundPackages(pkgId INTEGER);
                INSERT INTO foundPackages VALUES(7);
            ''')
            db.commit()
        finally:
            db.close()
        context = self._context()

        _headers, focus_modes, _source = swellbeing.samsung_wellbeing_focus_modes.__wrapped__(context)
        _headers, logs, _source = swellbeing.samsung_wellbeing_log.__wrapped__(context)
        _headers, notifications, _source = swellbeing.samsung_wellbeing_notification_summary.__wrapped__(context)

        null_mode = next(row for row in focus_modes if row[0] is None)
        self.assertEqual(null_mode[1:4], (0, 0, 0))
        self.assertEqual(null_mode[7], '')
        zero_log = next(row for row in logs if row[0] == 11)
        self.assertEqual(zero_log[3:5], (0, 0))
        self.assertEqual(notifications[0][0], 9)
        self.assertIsNone(notifications[0][3])

    def test_persistence_tables_without_an_id_keep_their_rows(self):
        db = sqlite3.connect(self.persistent)
        try:
            db.executescript('''
                CREATE TABLE persistenceNoId(name TEXT, value TEXT);
                INSERT INTO persistenceNoId VALUES('no_id_key', 'no_id_value');
                CREATE TABLE persistenceBad(name TEXT PRIMARY KEY, value TEXT) WITHOUT ROWID;
                INSERT INTO persistenceBad VALUES('bad_key', 'bad_value');
            ''')
            db.commit()
        finally:
            db.close()

        _headers, persistent, _source = swellbeing.samsung_wellbeing_persistent_map.__wrapped__(self._context())

        tables = [row[0] for row in persistent]
        self.assertIn(('persistenceBad', None, 'bad_key', 'bad_value'), [row[0:4] for row in persistent])
        self.assertIn(('persistenceNoId', 1, 'no_id_key', 'no_id_value'),
                      [row[0:4] for row in persistent])
        self.assertEqual(tables.count('persistenceOne'), 2)

    def test_an_unreadable_lookup_keeps_the_main_rows(self):
        read = swellbeing._read_columns  # pylint: disable=protected-access

        def failing_lookup(db, table, columns):
            if table in ('foundPackages', 'FocusTargetApps'):
                raise sqlite3.DatabaseError('database disk image is malformed')
            return read(db, table, columns)

        context = self._context()
        with mock.patch.object(swellbeing, '_read_columns', failing_lookup):
            _headers, notifications, _source = swellbeing.samsung_wellbeing_notification_summary.__wrapped__(context)
            _headers, focus_modes, _source = swellbeing.samsung_wellbeing_focus_modes.__wrapped__(context)

        self.assertEqual((notifications[0][0], notifications[0][3]), (9, None))
        self.assertEqual((focus_modes[0][1], focus_modes[0][7]), ('Study', ''))

    def test_a_quoted_table_name_and_an_unreadable_table(self):
        db = sqlite3.connect(self.persistent)
        try:
            db.executescript('''
                CREATE TABLE "persistence""Quoted"(id INTEGER, name TEXT, value TEXT);
                INSERT INTO "persistence""Quoted" VALUES(1, 'quoted_key', 'quoted_value');
                CREATE TABLE persistenceBroken(id INTEGER, name TEXT, value TEXT);
                INSERT INTO persistenceBroken VALUES(1, 'broken_key', 'broken_value');
            ''')
            db.commit()
        finally:
            db.close()
        opened = swellbeing.open_sqlite_db_readonly

        class BrokenTable:
            def __init__(self, path):
                self.db = opened(path)

            def execute(self, sql, *args):
                if 'persistenceBroken' in sql and sql.startswith('SELECT'):
                    raise sqlite3.DatabaseError('database disk image is malformed')
                return self.db.execute(sql, *args)

            def close(self):
                self.db.close()

        with mock.patch.object(swellbeing, 'open_sqlite_db_readonly', BrokenTable):
            _headers, persistent, _source = swellbeing.samsung_wellbeing_persistent_map.__wrapped__(self._context())

        keys = [row[2] for row in persistent]
        self.assertIn('quoted_key', keys)
        self.assertNotIn('broken_key', keys)
        self.assertIn('stored_key', keys)

    def test_names_differing_only_in_case_are_read(self):
        db = sqlite3.connect(self.common)
        try:
            db.executescript('''
                DROP TABLE Logging;
                CREATE TABLE logging(ID INTEGER, timestamp INTEGER, KEY TEXT, Value TEXT);
                INSERT INTO logging VALUES(12, 1000000000000, 'DWB', 'lower case schema');
                DROP TABLE notiSummary;
                CREATE TABLE notisummary(NOTIID INTEGER, PKGID INTEGER, TIMESTAMP INTEGER);
                INSERT INTO notisummary VALUES(13, 7, 5);
                DROP TABLE FocusTargetApps;
                CREATE TABLE focustargetapps(MODEID INTEGER, APPPKGNAME TEXT);
                INSERT INTO focustargetapps VALUES(1, 'example.lower');
                DROP TABLE focusMode;
                CREATE TABLE focusmode(MODEID INTEGER, NAME TEXT, STARTTIMESTAMP INTEGER, ENDTIMESTAMP INTEGER,
                    USAGECOUNT INTEGER, TYPE INTEGER, ISEDITED INTEGER);
                INSERT INTO focusmode VALUES(1, 'Lower', 2, 3, 4, 5, 6);
                DROP TABLE foundPackages;
                CREATE TABLE foundpackages(PKGID INTEGER, NAME TEXT);
                INSERT INTO foundpackages VALUES(7, 'example.lower.package');
            ''')
            db.commit()
        finally:
            db.close()
        db = sqlite3.connect(self.persistent)
        try:
            db.executescript('''
                CREATE TABLE PersistenceUpper(ID INTEGER, NAME TEXT, VALUE TEXT);
                INSERT INTO PersistenceUpper VALUES(4, 'upper_key', 'upper_value');
            ''')
            db.commit()
        finally:
            db.close()
        context = self._context()

        _headers, logs, _source = swellbeing.samsung_wellbeing_log.__wrapped__(context)
        _headers, notifications, _source = swellbeing.samsung_wellbeing_notification_summary.__wrapped__(context)
        _headers, focus_modes, _source = swellbeing.samsung_wellbeing_focus_modes.__wrapped__(context)
        _headers, persistent, _source = swellbeing.samsung_wellbeing_persistent_map.__wrapped__(context)

        self.assertEqual(logs[0][0], 12)
        self.assertEqual(logs[0][1:3], (datetime.datetime(2001, 9, 9, 1, 46, 40, tzinfo=datetime.timezone.utc),
                                        1000000000000))
        self.assertEqual(notifications[0][0:4], (13, 5, 7, 'example.lower.package'))
        self.assertEqual(focus_modes[0][0:8], (1, 'Lower', 2, 3, 4, 5, 6, 'example.lower'))
        self.assertIn(('PersistenceUpper', 4, 'upper_key', 'upper_value'), [row[0:4] for row in persistent])

    def test_a_copy_that_cannot_be_opened_stays_in_the_sources(self):
        mirror_dir = self.root / 'data/user/0/com.samsung.android.forest/databases'
        mirror_dir.mkdir(parents=True)
        mirror_common = mirror_dir / 'dwbCommon.db'
        mirror_persistent = mirror_dir / 'persistentMapDb.db'
        mirror_common.write_bytes(b'not a database, but different from the readable copy')
        mirror_persistent.write_bytes(b'not a database either')
        files = [str(self.common), str(mirror_common), str(self.persistent), str(mirror_persistent)]
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda path: Path(path).relative_to(self.root).as_posix())
        opened = swellbeing.open_sqlite_db_readonly

        def refuse_the_mirror(path):
            return None if '/user/0/' in Path(path).as_posix() else opened(path)

        with mock.patch.object(swellbeing, 'open_sqlite_db_readonly', refuse_the_mirror):
            for artifact in (swellbeing.samsung_wellbeing_focus_modes, swellbeing.samsung_wellbeing_log,
                             swellbeing.samsung_wellbeing_notification_summary,
                             swellbeing.samsung_wellbeing_persistent_map):
                _headers, rows, sources = artifact.__wrapped__(context)
                self.assertTrue(rows, artifact.__name__)
                self.assertIn('/user/0/', sources.replace('\\', '/'), artifact.__name__)

    def test_stored_values_are_never_replaced_by_a_blank(self):
        db = sqlite3.connect(self.common)
        try:
            db.executescript('''
                DROP TABLE Logging;
                CREATE TABLE Logging(id, timeStamp, key, value);
                INSERT INTO Logging VALUES(20, 0, 'DWB', 'zero');
                INSERT INTO Logging VALUES(21, -1, 'DWB', 'default');
                INSERT INTO Logging VALUES(22, 'not a number', 'DWB', 'text');
                DROP TABLE foundPackages;
                CREATE TABLE foundPackages(name TEXT);
                INSERT INTO foundPackages VALUES('example.one');
            ''')
            db.commit()
        finally:
            db.close()
        db = sqlite3.connect(self.persistent)
        try:
            db.executescript('''
                CREATE TABLE persistenceZero(id, name, value);
                INSERT INTO persistenceZero VALUES(0, 0, 0);
                CREATE TABLE persistenceNoValue(id INTEGER, name TEXT);
                INSERT INTO persistenceNoValue VALUES(1, 'no_value_key');
            ''')
            db.commit()
        finally:
            db.close()
        context = self._context()

        _headers, logs, _source = swellbeing.samsung_wellbeing_log.__wrapped__(context)
        _headers, notifications, _source = swellbeing.samsung_wellbeing_notification_summary.__wrapped__(context)
        _headers, persistent, _source = swellbeing.samsung_wellbeing_persistent_map.__wrapped__(context)

        self.assertEqual(sorted(row[0:3] for row in logs if row[0] in (20, 21)), [(20, '', 0), (21, '', -1)])
        self.assertIn((22, '', 'not a number'), [row[0:3] for row in logs])
        # foundPackages without a pkgId column: the notification is still reported, unnamed
        self.assertEqual((notifications[0][0], notifications[0][3]), (9, None))
        self.assertIn(('persistenceZero', 0, 0, 0), [row[0:4] for row in persistent])
        self.assertNotIn('persistenceNoValue', [row[0] for row in persistent])


if __name__ == '__main__':
    unittest.main()
