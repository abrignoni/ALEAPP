"""Time-zone fields can be present under several Samsung log keys."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts.swellbeing import samsung_wellbeing_timezone


class SamsungTimezoneTest(unittest.TestCase):
    def test_logged_fields_and_empty_previous_zone(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'dwbCommon.db'
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE Logging(timeStamp INTEGER, key TEXT, value TEXT)')
            db.executemany('INSERT INTO Logging VALUES(1000000000000, ?, ?)', [
                ('DWB', 'prevTimezone(  ), newTimezone( UTC ), now( 1 )'),
                ('UsageDataManager::timeZoneChanged()', 'prevTimezone(UTC), newTimezone(Asia/Tokyo)'),
                ('DWB', 'unrelated: newTimezone(UTC)'),
                ('DWB', 'prevTimezone(UTC), newTimezone(broken'),
            ])
            db.commit()
            db.close()
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_relative_path=lambda _: 'data/data/example/databases/dwbCommon.db')
            _, rows, _ = samsung_wellbeing_timezone.__wrapped__(context)
            self.assertCountEqual([(r[1], r[2], r[3]) for r in rows], [
                ('', 'UTC', 'DWB'), ('UTC', 'Asia/Tokyo', 'UsageDataManager::timeZoneChanged()'),
            ])
