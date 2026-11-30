"""sec_batterystats_history: the app database and its log copies are all read."""
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import samsungBatteryStats as module

APP = 'data/data/com.sec.android.sdhms/databases/sec_batterystats_history'
LOG = 'log/sec_batterystats_history'
MEDIA_LOG = 'media/0/log/sec_batterystats_history'


def make_database(root, relative, starts, bluetooth=True):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE APP_HISTORY(start_time, end_time, uid, power, screen_power, '
                 'fg_time, bg_time, cpu_time, wakelock_time, mobile_packet, wifi_packet, '
                 'wakeup_alarm, gps_time, audio_time, mobile_active'
                 + (', bluetooth_scan)' if bluetooth else ')'))
    con.execute('CREATE TABLE DEVICE_HISTORY(start_time, end_time, all_power, screen_power, '
                'screen_on_time, screen_off_time, screen_on_discharge, screen_off_discharge, '
                'screen_on_count, high_brightness_time, high_refresh_time)')
    con.execute('CREATE TABLE BATTERY_EVENT_HISTORY(id, update_time, event_type, event_value)')
    con.execute('CREATE TABLE SYSTEM_HISTORY(start_time, end_time, drain_type, power, used_time)')
    for start in starts:
        app = (start, start + 60000, 10001) + (1,) * 12 + ((1,) if bluetooth else ())
        con.execute(f'INSERT INTO APP_HISTORY VALUES({",".join("?" * len(app))})', app)
        con.execute('INSERT INTO DEVICE_HISTORY VALUES(?,?,1,1,1,1,1,1,1,1,1)', (start, start + 60000))
        con.execute('INSERT INTO BATTERY_EVENT_HISTORY VALUES(?,?,2,3)', (start % 1000, start))
        con.execute('INSERT INTO SYSTEM_HISTORY VALUES(?,?,4,5,6)', (start, start + 60000))
    con.commit()
    con.close()
    return path


def context(root, paths):
    return SimpleNamespace(
        get_files_found=lambda: [str(path) for path in paths],
        get_relative_path=lambda path: str(pathlib.Path(path).relative_to(root)))


ARTIFACTS = (module.sdhmsBatteryAppHistory, module.sdhmsBatteryDeviceHistory,
             module.sdhmsBatteryEventHistory, module.sdhmsBatterySystemHistory)


def run(function, ctx):
    return getattr(function, '__wrapped__', function)(ctx)


class BatteryHistoryCopies(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def test_app_database_alone_has_no_source_column(self):
        app = make_database(self.root, APP, [1700000000000, 1700000600000])
        for function in ARTIFACTS:
            headers, rows, source = run(function, context(self.root, [app]))
            self.assertNotIn('Source File', headers)
            self.assertEqual(len(rows), 2)
            self.assertEqual(source, str(app))

    def test_log_copy_adds_its_own_rows_with_their_source(self):
        app = make_database(self.root, APP, [1700000600000])
        log = make_database(self.root, LOG, [1690000000000])
        for function in ARTIFACTS:
            headers, rows, source = run(function, context(self.root, [log, app]))
            self.assertEqual(headers[-1], 'Source File')
            self.assertEqual([row[-1] for row in rows], [APP, LOG])
            self.assertEqual(source.split('\n'), [str(app), str(log)])

    def test_rows_the_log_copy_repeats_are_listed_once(self):
        app = make_database(self.root, APP, [1700000000000, 1700000600000])
        log = make_database(self.root, LOG, [1700000000000, 1690000000000])
        for function in ARTIFACTS:
            _headers, rows, _source = run(function, context(self.root, [log, app]))
            self.assertEqual([row[-1] for row in rows], [APP, APP, LOG])

    def test_identical_log_copies_add_rows_once(self):
        app = make_database(self.root, APP, [1700000600000])
        log = make_database(self.root, LOG, [1690000000000])
        media = self.root / MEDIA_LOG
        media.parent.mkdir(parents=True)
        shutil.copy2(log, media)
        for function in ARTIFACTS:
            _headers, rows, _source = run(function, context(self.root, [app, log, media]))
            self.assertEqual(len(rows), 2)

    def test_a_row_held_twice_in_one_copy_stays_twice(self):
        app = make_database(self.root, APP, [1700000600000, 1700000600000])
        log = make_database(self.root, LOG, [1700000600000])
        _headers, rows, _source = run(module.sdhmsBatterySystemHistory,
                                      context(self.root, [app, log]))
        self.assertEqual(len(rows), 2)

    def test_storage_views_of_the_app_database_collapse(self):
        app = make_database(self.root, APP, [1700000600000])
        view = self.root / 'data/user/0/com.sec.android.sdhms/databases/sec_batterystats_history'
        view.parent.mkdir(parents=True)
        shutil.copy2(app, view)
        for function in ARTIFACTS:
            headers, rows, _source = run(function, context(self.root, [view, app]))
            self.assertNotIn('Source File', headers)
            self.assertEqual(len(rows), 1)

    def test_differing_views_of_the_app_database_are_both_read(self):
        app = make_database(self.root, APP, [1700000600000])
        view = make_database(
            self.root, 'data/user/0/com.sec.android.sdhms/databases/sec_batterystats_history',
            [1700000600000, 1700001200000])
        for function in ARTIFACTS:
            _headers, rows, _source = run(function, context(self.root, [app, view]))
            self.assertEqual(len(rows), 2)

    def test_a_damaged_copy_is_logged_and_the_others_are_read(self):
        app = make_database(self.root, APP, [1700000600000])
        log = self.root / LOG
        log.parent.mkdir(parents=True)
        log.write_bytes(b'not a database' * 300)
        with patch.object(module, 'logfunc') as logged:
            for function in ARTIFACTS:
                headers, rows, _source = run(function, context(self.root, [log, app]))
                self.assertNotIn('Source File', headers)
                self.assertEqual(len(rows), 1)
                self.assertEqual(_source, str(app))
        self.assertTrue(logged.called)

    def test_an_empty_log_copy_adds_no_source_column(self):
        app = make_database(self.root, APP, [1700000600000])
        log = make_database(self.root, LOG, [])
        for function in ARTIFACTS:
            headers, rows, source = run(function, context(self.root, [app, log]))
            self.assertNotIn('Source File', headers)
            self.assertEqual(len(rows), 1)
            self.assertEqual(source.split('\n'), [str(app), str(log)])

    def test_old_schema_copy_reads_beside_new_schema(self):
        app = make_database(self.root, APP, [1700000600000])
        log = make_database(self.root, LOG, [1690000000000], bluetooth=False)
        headers, rows, _source = run(module.sdhmsBatteryAppHistory,
                                     context(self.root, [app, log]))
        bluetooth = headers.index('Bluetooth Scan')
        self.assertEqual([row[bluetooth] for row in rows], [1, ''])

    def test_rows_are_newest_first_across_copies(self):
        app = make_database(self.root, APP, [1700000000000])
        log = make_database(self.root, LOG, [1710000000000])
        _headers, rows, _source = run(module.sdhmsBatteryEventHistory,
                                      context(self.root, [app, log]))
        self.assertEqual([row[-1] for row in rows], [LOG, APP])


if __name__ == '__main__':
    unittest.main()
