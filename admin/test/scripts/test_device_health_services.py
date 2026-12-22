"""Device Health Services: named states, stored offsets, every Android user, and versions without a table.

Every value is invented.
"""
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import deviceHealthServices_AppUsage as usage  # pylint: disable=wrong-import-position
from scripts.artifacts import deviceHealthServices_Battery as battery  # pylint: disable=wrong-import-position
from scripts.artifacts import deviceHealthServices_Events as events  # pylint: disable=wrong-import-position

PACKAGE = 'com.google.android.apps.turbo'
STATES = [f'CREATE TABLE {name}(timestamp_millis, state, timezone)'
          for name in ('screen_events', 'airplane_events', 'dnd_events')]


class DeviceHealthTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def database(self, relative, *statements, view='data/data'):
        path = self.root / view / PACKAGE / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        for statement in statements:
            db.execute(statement)
        db.commit()
        db.close()
        return path

    def rows(self, function, *paths):
        context = SimpleNamespace(get_files_found=lambda: [str(path) for path in paths],
                                  get_relative_path=lambda path: str(Path(path).relative_to(self.root)))
        headers, rows, _source = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_states_are_named_and_an_unknown_one_is_kept(self):
        path = self.database(
            'databases/battery_event.db', *STATES, 'INSERT INTO screen_events VALUES (1700000003000, 1, -14400000)',
            'INSERT INTO airplane_events VALUES (1700000002000, 0, 19800000)', 'INSERT INTO dnd_events VALUES (1700000001000, 7, NULL)')
        rows = self.rows(events.deviceHealthStateChanges, path)
        self.assertEqual([(row['Setting'], row['State'], row['UTC Offset']) for row in rows], [
            ('Do Not Disturb', 7, ''), ('Airplane mode', 'Off', '+05:30'), ('Screen', 'On', '-04:00')])
        self.assertEqual(rows[2]['Timestamp'], datetime(2023, 11, 14, 22, 13, 23, tzinfo=timezone.utc))

    def test_copies_that_differ_and_a_second_user(self):
        paths = [self.database('databases/battery_event.db', *STATES,
                               *(f'INSERT INTO screen_events VALUES ({1700000000000 + time}, 1, 0)' for time in times), view=view)
                 for view, times in (('data/data', (1000,)), ('data/user/0', (1000, 2000)), ('data/user/10', (1000,)))]
        rows = self.rows(events.deviceHealthStateChanges, *paths)
        self.assertEqual(sorted((row['Timestamp'].second, row['Android User']) for row in rows),
                         [(21, '0'), (21, '10'), (22, '0')])

    def test_a_version_without_the_sample_table_is_not_an_error(self):
        path = self.database('databases/turbo_db', 'CREATE TABLE Temperature(timestamp)')
        with mock.patch.object(events, 'logfunc') as log:
            self.assertEqual(self.rows(events.deviceHealthForegroundScreens, path), [])
        log.assert_not_called()

    def test_charge_types_and_battery_saver_are_named(self):
        path = self.database(
            'databases/turbo.db',
            'CREATE TABLE battery_event(timestamp_millis, battery_level, charge_type, battery_saver, timezone)',
            "INSERT INTO battery_event VALUES (1000, 50, 0, 2, 'UTC')",
            "INSERT INTO battery_event VALUES (2000, 51, 3, 1, 'UTC')",
            "INSERT INTO battery_event VALUES (3000, 52, 9, 3, 'UTC')")
        rows = self.rows(battery.Turbo_Battery, path)
        self.assertEqual([(row['Charge Type'], row['Battery Saver']) for row in rows],
                         [('Not plugged in', 'Off'), ('Wireless', 'On'), (9, 3)])

    def test_a_time_that_cannot_be_read_loses_only_itself(self):
        path = self.root / 'data/user/10' / PACKAGE / 'shared_prefs/app_usage_stats.xml'
        path.parent.mkdir(parents=True)
        path.write_text('<map><set name="app_usage_stats"><string>one.app#1000,bad,2000</string>'
                        '<string>nothing</string></set></map>', encoding='utf-8')
        rows = self.rows(usage.get_Turbo_AppUsage, path)
        self.assertEqual([(row['Timestamp'].second, row['Package Name'], row['Android User']) for row in rows],
                         [(1, 'one.app', '10'), (2, 'one.app', '10')])


if __name__ == '__main__':
    unittest.main()
