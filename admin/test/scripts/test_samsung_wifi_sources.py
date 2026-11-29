"""Samsung WiFi Config Store DB and WiFi Geofence: every database read is named as a source.

Two made-up copies of each store, as when one input holds two phones or an old data
partition beside the live one. Every value is invented.
"""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import samsungWifiDatabases as sw  # pylint: disable=wrong-import-position

CONFIG_SCHEMA = ('CREATE TABLE configs(_ID INTEGER PRIMARY KEY, CREATION_TIME TEXT, '
                 'CONFIG_KEY TEXT, NETWORK_SCORE INTEGER, CAPTIVE_PORTAL INTEGER, '
                 'LOCK_DOWN INTEGER, NO_INTERNET_ACCESS_EXPECTED INTEGER, '
                 'NETWORK_DISABLE_REASON INTEGER)')
GEOFENCE_SCHEMA = ('CREATE TABLE geofence_wifi(_id INTEGER PRIMARY KEY, time TEXT, '
                   'time_major TEXT, config_key TEXT, bssid TEXT, latitude REAL, '
                   'longitude REAL, latitude_major REAL, longitude_major REAL, '
                   'location_id INTEGER, network_id INTEGER)')


class SamsungWifiSourcesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def make(self, folder, name, schema, insert, rows):
        path = self.root / folder / 'data' / 'system' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute(schema)
        con.executemany(insert, rows)
        con.commit()
        con.close()
        return str(path)

    def config(self, folder, keys):
        return self.make(folder, 'WifiConfigStore.db', CONFIG_SCHEMA,
                         'INSERT INTO configs (CREATION_TIME, CONFIG_KEY, NETWORK_SCORE, '
                         'CAPTIVE_PORTAL, LOCK_DOWN, NO_INTERNET_ACCESS_EXPECTED, '
                         'NETWORK_DISABLE_REASON) VALUES (?, ?, 0, 0, 0, 0, 0)',
                         [('1767225600000', key) for key in keys])

    def geofence(self, folder, keys):
        return self.make(folder, 'wifigeofence.db', GEOFENCE_SCHEMA,
                         'INSERT INTO geofence_wifi (time, time_major, config_key, bssid, '
                         'latitude, longitude, latitude_major, longitude_major, location_id, '
                         "network_id) VALUES ('0', '0', ?, '00:00:00:00:00:00', 1.5, 2.5, "
                         '1000.0, 1000.0, 1, 1)',
                         [(key,) for key in keys])

    @staticmethod
    def run_artifact(function, files):
        context = SimpleNamespace(get_files_found=lambda: files)
        return function.__wrapped__(context)

    def test_config_store_names_both_copies(self):
        first = self.config('one', ['"net-a"WPA_PSK'])
        second = self.config('two', ['"net-b"WPA_PSK', '"net-c"NONE'])
        _, rows, source = self.run_artifact(sw.samsungWifiConfigStoreDb,
                                            [first, first + '-journal', second])
        self.assertEqual(len(rows), 3)
        self.assertEqual(source.split('\n'), [first, second])

    def test_geofence_names_both_copies(self):
        first = self.geofence('one', ['"net-a"WPA_PSK'])
        second = self.geofence('two', ['"net-b"WPA_PSK'])
        _, rows, source = self.run_artifact(sw.samsungWifiGeofence, [first, second])
        self.assertEqual(len(rows), 2)
        self.assertEqual(source.split('\n'), [first, second])

    def test_a_copy_with_no_rows_is_still_named(self):
        first = self.config('one', ['"net-a"WPA_PSK'])
        empty = self.config('two', [])
        _, rows, source = self.run_artifact(sw.samsungWifiConfigStoreDb, [first, empty])
        self.assertEqual(len(rows), 1)
        self.assertEqual(source.split('\n'), [first, empty])

    def test_no_database_gives_no_source(self):
        _, rows, source = self.run_artifact(sw.samsungWifiGeofence, [])
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
