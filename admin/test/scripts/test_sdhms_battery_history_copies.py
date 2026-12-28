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



ONE_UI_9_APP = ('start_time, end_time, uid, power, screen_power, screen_time, p0_top_time, '
                'p1_fgs_time, p2_fg_time, p3_bg_time, p4_ts_time, p5_hw_time, '
                'p6_cached_time, cpu_time, wakelock_time, mobile_packet, wifi_packet, '
                'wakeup_alarm, gps_time, audio_time, mobile_active, bluetooth_scan, sync_time')


class AppHistoryLayouts(unittest.TestCase):
    '''One UI 9 replaced fg_time/bg_time with screen_time and p0..p6.'''

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def rows(self, paths):
        headers, rows, _source = run(module.sdhmsBatteryAppHistory, context(self.root, paths))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def make_one_ui_9(self, relative, start):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute(f'CREATE TABLE APP_HISTORY({ONE_UI_9_APP})')
        names = [name.strip() for name in ONE_UI_9_APP.split(',')]
        values = dict(zip(names, range(100, 100 + len(names))))
        values.update(start_time=start, end_time=start + 60000, uid=10305)
        con.execute(f'INSERT INTO APP_HISTORY({ONE_UI_9_APP}) '
                    f'VALUES({",".join("?" * len(names))})', [values[n] for n in names])
        con.commit()
        con.close()
        return path, values

    def test_one_ui_9_layout_is_read(self):
        path, values = self.make_one_ui_9(APP, 1_700_000_000_000)
        row = self.rows([path])[0]
        self.assertEqual(row['UID'], 10305)
        self.assertEqual((row['Foreground Time'], row['Background Time']), ('', ''))
        self.assertEqual(row['Screen Time'], values['screen_time'])
        self.assertEqual(row['p0_top_time'], values['p0_top_time'])
        self.assertEqual(row['p5_hw_time'], values['p5_hw_time'])
        self.assertEqual(row['p6_cached_time'], values['p6_cached_time'])
        self.assertEqual(row['Bluetooth Scan'], values['bluetooth_scan'])
        self.assertEqual(row['Sync Time'], values['sync_time'])

    def test_one_ui_8_5_layout_leaves_new_columns_empty(self):
        path = make_database(self.root, APP, [1_700_000_000_000])
        con = sqlite3.connect(path)
        con.execute('ALTER TABLE APP_HISTORY ADD COLUMN sync_time')
        con.execute('UPDATE APP_HISTORY SET sync_time = 0')
        con.commit()
        con.close()
        row = self.rows([path])[0]
        self.assertEqual((row['Foreground Time'], row['Background Time']), (1, 1))
        self.assertEqual((row['Screen Time'], row['p0_top_time']), ('', ''))
        # a stored zero stays 0; only a column the database lacks is blank
        self.assertEqual(row['Sync Time'], 0)

    def test_layout_without_sync_time_leaves_it_empty(self):
        path = make_database(self.root, APP, [1_700_000_000_000])
        self.assertEqual(self.rows([path])[0]['Sync Time'], '')

    def test_both_layouts_in_one_run(self):
        old = make_database(self.root, APP, [1_700_000_000_000])
        new, values = self.make_one_ui_9(LOG, 1_700_000_100_000)
        rows = self.rows([old, new])
        self.assertEqual(len(rows), 2)
        # newest first: the One UI 9 copy
        self.assertEqual(rows[0]['p0_top_time'], values['p0_top_time'])
        self.assertEqual(rows[1]['p0_top_time'], '')


if __name__ == '__main__':
    unittest.main()
