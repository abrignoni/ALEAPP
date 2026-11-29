"""Samsung WiFi Control History: rows from a made-up WifiHistory.db.

The table uses the CREATE TABLE text the Samsung framework writes (DatabaseHelperForHistory,
including the conrol_id spelling). Every value is invented.
"""
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import samsungWifiDatabases as sw  # pylint: disable=wrong-import-position

SCHEMA = ('CREATE TABLE WifiHistory(conrol_id INTEGER PRIMARY KEY AUTOINCREMENT,'
          'package_name TEXT, time_stamp LONG, enable_number INTEGER, disable_number INTEGER, '
          'first_control LONG, last_control INTEGER)')
FIRST = 1767225600000   # 2026-01-01 00:00:00 UTC, in milliseconds
LATER = 1767312000500   # 2026-01-02 00:00:00.500 UTC


class SamsungWifiControlHistoryTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        folder = Path(self.temp.name) / 'data' / 'system'
        folder.mkdir(parents=True)
        self.db = folder / 'WifiHistory.db'
        con = sqlite3.connect(self.db)
        con.execute(SCHEMA)
        con.executemany(
            'INSERT INTO WifiHistory (package_name, time_stamp, enable_number, disable_number, '
            'first_control, last_control) VALUES (?, ?, ?, ?, ?, ?)',
            [('com.android.settings', LATER, 2, 1, FIRST, 1),
             ('android', FIRST, 0, 3, FIRST, 0),
             ('com.example.caller', 0, 1, 0, 0, 7)])
        con.commit()
        con.close()
        journal = folder / 'WifiHistory.db-journal'
        journal.write_bytes(b'')
        self.files = [str(self.db), str(journal)]

    def tearDown(self):
        self.temp.cleanup()

    def run_artifact(self):
        context = SimpleNamespace(get_files_found=lambda: self.files)
        return sw.samsungWifiControlHistory.__wrapped__(context)

    def test_headers_rows_and_source(self):
        headers, rows, source = self.run_artifact()
        self.assertEqual([h[0] if isinstance(h, tuple) else h for h in headers],
                         ['Last Toggle Time', 'First Toggle Time', 'Caller', 'Last Toggle',
                          'Enable Count', 'Disable Count'])
        self.assertEqual(source, str(self.db))
        self.assertEqual(len(rows), 3)

    def test_times_counts_and_direction(self):
        rows = {row[2]: row for row in self.run_artifact()[1]}
        settings = rows['com.android.settings']
        self.assertEqual(settings[0], datetime(2026, 1, 2, tzinfo=timezone.utc))
        self.assertEqual(settings[1], datetime(2026, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(settings[3:], ('Enabled', 2, 1))
        self.assertEqual(rows['android'][3:], ('Disabled', 0, 3))

    def test_zero_times_are_blank_and_unknown_direction_is_kept(self):
        row = {row[2]: row for row in self.run_artifact()[1]}['com.example.caller']
        self.assertEqual((row[0], row[1]), ('', ''))
        self.assertEqual(row[3], 7)

    def test_every_database_read_is_named_as_a_source(self):
        second = Path(self.temp.name) / 'other' / 'data' / 'system' / 'WifiHistory.db'
        second.parent.mkdir(parents=True)
        con = sqlite3.connect(second)
        con.execute(SCHEMA)
        con.execute('INSERT INTO WifiHistory (package_name, time_stamp, enable_number, '
                    'disable_number, first_control, last_control) '
                    "VALUES ('com.example.other', ?, 1, 0, ?, 1)", (FIRST, FIRST))
        con.commit()
        con.close()
        self.files.append(str(second))
        _, rows, source = self.run_artifact()
        self.assertEqual(len(rows), 4)
        self.assertEqual(source.split('\n'), [str(self.db), str(second)])

    def test_rows_are_ordered_by_last_toggle_time(self):
        callers = [row[2] for row in self.run_artifact()[1]]
        self.assertEqual(callers, ['com.example.caller', 'android', 'com.android.settings'])


if __name__ == '__main__':
    unittest.main()
