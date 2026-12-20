"""A cache-database that is not a SQLite file is logged as not queryable, gives no rows and is closed."""
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from scripts.artifacts import GarminActivities, GarminChart, GarminDailies, GarminSleep, GarminSPo2, GarminWeight
from admin.test.scripts.test_history_doclist_all_sources import Context

MODULES = [(GarminActivities, 'get_garmin_activities', 'Garmin Activities'),
           (GarminChart, 'get_garmin_chart', 'Garmin Chart'),
           (GarminDailies, 'get_garmin_dailies', 'Garmin Dailies'),
           (GarminSleep, 'get_garmin_sleep', 'Garmin Sleep'),
           (GarminSPo2, 'get_garmin_spo2', 'Garmin SpO2'),
           (GarminWeight, 'get_garmin_weight', 'Garmin Weight')]


def tracking_opener(opener, opened):
    """Wrap an opener so the test can check the connection it returned was closed."""
    def open_and_track(source):
        db = opener(source)
        opened.append(db)
        return db
    return open_and_track


class TestGarminCacheDbUnreadable(unittest.TestCase):
    def test_not_a_database_is_logged_and_closed(self):
        for module, function, label in MODULES:
            with self.subTest(module=module.__name__), tempfile.TemporaryDirectory() as root:
                path = Path(root) / 'cache-database'
                path.write_bytes(b'not a sqlite database' * 64)
                opened = []
                open_and_track = tracking_opener(module.open_sqlite_db_readonly, opened)
                with patch.object(module, 'logfunc') as log, \
                        patch.object(module, 'open_sqlite_db_readonly', side_effect=open_and_track):
                    _, rows, _ = getattr(module, function).__wrapped__(Context(root, [str(path)]))
                self.assertEqual(rows, [])
                self.assertTrue(any(f'{label}: could not query' in str(call) for call in log.call_args_list))
                with self.assertRaises(sqlite3.ProgrammingError):
                    opened[0].execute('SELECT 1')


if __name__ == '__main__':
    unittest.main()
