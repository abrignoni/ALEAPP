"""bluetoothGatt: one row per GATT database of a folder.

Every input here is synthetic: version 6 files written below with the layout of AOSP
bta_gattc_db_storage.cc and database.h (android-14.0.0_r1), and seeker records with example
times. Expected values are written out, never read back from the code under test.
"""
import fnmatch
from datetime import datetime, timezone
import pathlib
import struct
import sys
import tempfile
import unittest
from types import SimpleNamespace

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import bluetoothGatt  # pylint: disable=wrong-import-position
from scripts.search_files import FileInfo, StagedTimes  # pylint: disable=wrong-import-position

FOLDER = 'data/misc/bluetooth'
BASE = bytes.fromhex('00001000800000805f9b34fb')  # Bluetooth base UUID 00000000-0000-1000-8000-00805F9B34FB, bytes 4 to 15


def uuid16(value):
    return b'\0\0' + value.to_bytes(2, 'big') + BASE


def service(handle, value, end):
    return struct.pack('<H', handle) + uuid16(0x2800) + value + struct.pack('<HH', end, 0)


def characteristic(handle, value):
    return struct.pack('<H', handle) + uuid16(0x2803) + bytes([0x12, 0]) + struct.pack('<H', handle + 1) + value


def database(*records, version=6):
    return struct.pack('<HH', version, len(records)) + b''.join(records)


HEART = database(service(1, uuid16(0x180D), 3), characteristic(2, uuid16(0x2A37)),
                 service(4, uuid16(0x180F), 6), characteristic(5, uuid16(0x2A19)))
VENDOR = database(service(1, bytes(range(16)), 1))


class BluetoothGattTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        self.source, self.paths = '', []

    def tearDown(self):
        self._tmp.cleanup()

    def _run(self, files, times=None):
        """Rows of the files written under FOLDER (a name may hold a subfolder); times: name -> StagedTimes."""
        paths, infos = [], {}
        for name, data in files.items():
            path = self.root / FOLDER / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            paths.append(str(path))
            if times and name in times:
                infos[str(path)] = FileInfo(name, 0, 0, times=times[name])
        context = SimpleNamespace(
            get_files_found=lambda: paths, get_seeker=lambda: SimpleNamespace(file_infos=infos),
            get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        headers, rows, self.source = bluetoothGatt.bluetoothGatt.__wrapped__(context)
        self.paths = paths
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return sorted((dict(zip(names, row)) for row in rows), key=lambda r: r['Database Hash (from file name)'])

    def test_paths_match_the_two_names_and_not_a_nested_folder(self):
        patterns = bluetoothGatt.__artifacts_v2__['bluetoothGatt']['paths']
        for path, expected in (('/x/data/misc/bluetooth/gatt_cache_aabbccddeeff', True),
                               ('/x/data/misc/bluetooth/gatt_hash_0123456789ABCDEF0123456789ABCDEF', True),
                               ('/x/data/misc/bluetooth/sub/gatt_cache_aabbccddeeff', False),
                               ('/x/data/misc/bluedroid/bt_config.conf', False)):
            self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)

    def test_hash_file_and_its_address_link_are_one_row(self):
        rows = self._run({'gatt_hash_00112233445566778899AABBCCDDEEFF': HEART, 'gatt_cache_a1b2c3d4e5f6': HEART})
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['Remote Device Addresses (from file names)'], 'A1:B2:C3:D4:E5:F6')
        self.assertEqual(row['Database Hash (from file name)'], '00112233445566778899AABBCCDDEEFF')
        self.assertEqual(row['Services'], '0x180D Heart Rate; 0x180F Battery')
        self.assertEqual((row['Service Count'], row['Characteristic Count'], row['Attribute Count'],
                          row['Decoded']), (2, 2, 4, 'yes'))

    def test_hash_only_and_cache_only_files_each_give_a_row(self):
        rows = self._run({'gatt_hash_' + 'F' * 32: VENDOR, 'gatt_cache_010203040506': HEART})
        self.assertEqual([(r['Remote Device Addresses (from file names)'], r['Database Hash (from file name)'],
                           r['Services']) for r in rows],
                         [('01:02:03:04:05:06', '', '0x180D Heart Rate; 0x180F Battery'),
                          ('', 'F' * 32, '00010203-0405-0607-0809-0a0b0c0d0e0f')])

    def test_other_version_and_wrong_size_are_reported_not_decoded(self):
        rows = self._run({'gatt_cache_aaaaaaaaaaaa': database(service(1, uuid16(0x1800), 1), version=5),
                          'gatt_hash_' + 'E' * 32: HEART[:-1]})
        self.assertEqual(sorted(r['Decoded'] for r in rows),
                         ['not decoded: count 4 needs 156 bytes, the file has 155', 'not decoded: version 5'])
        self.assertEqual({r['Services'] for r in rows}, {''})

    def test_no_file_time_without_a_seeker_record(self):
        rows = self._run({'gatt_cache_aabbccddeeff': HEART})
        self.assertEqual((rows[0]['File Modified'], rows[0]['File Modified (no zone, as stored)']), ('', ''))

    def test_a_row_takes_the_latest_recorded_time_of_its_files(self):
        rows = self._run({'gatt_hash_00112233445566778899AABBCCDDEEFF': HEART, 'gatt_cache_a1b2c3d4e5f6': HEART,
                          'gatt_cache_010203040506': VENDOR},
                         times={'gatt_hash_00112233445566778899AABBCCDDEEFF': StagedTimes(modified=1717261200),
                                'gatt_cache_a1b2c3d4e5f6': StagedTimes(modified=1717264800),
                                'gatt_cache_010203040506': StagedTimes(modified_no_zone='2024-06-01 12:00:00')})
        by_hash = {r['Database Hash (from file name)']: r for r in rows}
        heart = by_hash['00112233445566778899AABBCCDDEEFF']
        self.assertEqual((heart['File Modified'], heart['File Modified (no zone, as stored)']),
                         (datetime(2024, 6, 1, 18, 0, tzinfo=timezone.utc), ''))
        vendor = by_hash['']
        self.assertEqual((vendor['File Modified'], vendor['File Modified (no zone, as stored)']),
                         ('', '2024-06-01 12:00:00'))

    def test_a_utc_time_and_a_reading_with_no_zone_fill_their_own_columns(self):
        rows = self._run({'gatt_hash_00112233445566778899AABBCCDDEEFF': HEART, 'gatt_cache_a1b2c3d4e5f6': HEART},
                         times={'gatt_hash_00112233445566778899AABBCCDDEEFF': StagedTimes(modified=1717261200),
                                'gatt_cache_a1b2c3d4e5f6': StagedTimes(modified_no_zone='2024-06-01 12:00:00')})
        self.assertEqual((rows[0]['File Modified'], rows[0]['File Modified (no zone, as stored)']),
                         (datetime(2024, 6, 1, 17, 0, tzinfo=timezone.utc), '2024-06-01 12:00:00'))

    def test_a_file_below_a_folder_named_like_a_cache_file_is_not_read(self):
        rows = self._run({'gatt_cache_aabbccddeeff/gatt_cache_010203040506': HEART})
        self.assertEqual((rows, self.source), ([], ''))

    def test_sources_are_the_staged_paths(self):
        self._run({'gatt_hash_' + 'E' * 32: HEART, 'gatt_cache_aabbccddeeff': HEART})
        self.assertEqual(sorted(self.source.split('\n')), sorted(self.paths))

    def test_only_the_exact_names_are_read(self):
        rows = self._run({'gatt_cache_aabbccddeeff.bak': HEART, 'gatt_cache_aabbccddeeff.tmp': HEART,
                          'gatt_hash_EE': HEART, 'gatt_cache_010203040506': VENDOR})
        self.assertEqual([r['Remote Device Addresses (from file names)'] for r in rows], ['01:02:03:04:05:06'])
        self.assertEqual(self.source.split('\n'), [p for p in self.paths if p.endswith('gatt_cache_010203040506')])


if __name__ == '__main__':
    unittest.main()
