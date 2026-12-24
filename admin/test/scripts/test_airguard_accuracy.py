"""AirGuard shows the accuracy of the stored location, and older layouts still read. All values are made up."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import airGuard

DEVICE = """
    CREATE TABLE device (address TEXT, lastSeen TEXT, deviceType TEXT, firstDiscovery TEXT, lastNotificationSent TEXT);
    INSERT INTO device VALUES ('aa', 'seen', 'TAG', 'first', NULL);
"""


class AirGuardAccuracy(unittest.TestCase):
    def read(self, script):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'attd_db'
            db = sqlite3.connect(path)
            db.executescript(DEVICE + script)
            db.close()
            headers, rows, _source = airGuard.get_airGuard.__wrapped__(
                SimpleNamespace(get_files_found=lambda: [str(path)]))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return dict(zip(names, rows[0]))

    def check(self, row, accuracy):
        self.assertEqual((row['Latitude'], row['Longitude'], row['Accuracy (as stored)']), (1.5, 2.5, accuracy))
        self.assertEqual((row['Signal Strength (RSSI)'], row['Device Type'], row['Device First Discovery']),
                         (-60, 'TAG', 'first'))

    def test_location_table(self):
        self.check(self.read("""
            CREATE TABLE beacon (receivedAt TEXT, deviceAddress TEXT, rssi INT, locationId INT);
            CREATE TABLE location (locationId INT, latitude REAL, longitude REAL, accuracy REAL);
            INSERT INTO beacon VALUES ('got', 'aa', -60, 1); INSERT INTO location VALUES (1, 1.5, 2.5, 12.0);
        """), 12.0)

    def test_location_table_without_accuracy(self):
        self.check(self.read("""
            CREATE TABLE beacon (receivedAt TEXT, deviceAddress TEXT, rssi INT, locationId INT);
            CREATE TABLE location (locationId INT, latitude REAL, longitude REAL);
            INSERT INTO beacon VALUES ('got', 'aa', -60, 1); INSERT INTO location VALUES (1, 1.5, 2.5);
        """), None)

    def test_beacon_table(self):
        self.check(self.read("""
            CREATE TABLE beacon (receivedAt TEXT, deviceAddress TEXT, rssi INT, latitude REAL, longitude REAL);
            INSERT INTO beacon VALUES ('got', 'aa', -60, 1.5, 2.5);
        """), None)


if __name__ == '__main__':
    unittest.main()
