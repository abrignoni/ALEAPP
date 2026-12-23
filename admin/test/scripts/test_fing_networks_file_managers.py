"""Fing networks and devices, and the two file managers' scan index and recent folders.
All values here are made up."""
import json
import pathlib
import sqlite3
import struct
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from xml.sax.saxutils import escape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import fileManagerPlus as managers
from scripts.artifacts import fing


def varint(value):
    out = bytearray()
    while value > 127:
        out.append(value & 127 | 128)
        value >>= 7
    out.append(value)
    return bytes(out)


def field(number, value):
    if isinstance(value, float):
        return varint(number << 3 | 1) + struct.pack('<d', value)
    if isinstance(value, int):
        return varint(number << 3) + varint(value)
    value = value.encode() if isinstance(value, str) else value
    return varint(number << 3 | 2) + varint(len(value)) + value


def message(*fields):
    return b''.join(field(number, value) for number, value in fields)


def prefixed(data):
    return varint(len(data)) + data


NETWORK = prefixed(message((1, message((1, 'overlook fing network'))), (2, message(
    (3, 2), (4, 1700000000000), (5, 'Home'), (6, message((1, b'\x0a\x0b\x0c\x0d\x0e\x0f'))),
    (7, message((1, message((1, b'\x0a\x00\x00\x00'))), (2, 24))), (11, message((1, b'\x0a\x00\x00\x01'))),
    (18, message((1, message((1, b'\xc0\x00\x02\x01'))), (3, 'ZZ'), (8, 'City'), (11, 1.5), (12, -2.5), (15, 'Fallback'))),
    (73, message((3, 'Provider')))))))
KNOWN = prefixed(message((1, message((1, b'\x02\x00\x00\x00\x00\x00'))), (2, message((1, b'\x0a\x00\x00\x02'))),
                         (9, 1), (11, 1700000000000), (33, 0),
                         (22, message((1, 'Announced'), (6, message((1, 'one._tcp'))))),
                         (42, message((10, 'MOBILE'), (11, 'Older maker'), (12, 'Phone'), (14, 'Android'), (15, '15'))),
                         (43, message((11, 'Maker')))))
UNKNOWN = prefixed(message((1, message((1, b'\x0a\x0b\x0c\x00\x00\x01'))), (9, 7)))


def read(artifact, files):
    with tempfile.TemporaryDirectory() as root:
        paths = []
        for relative, content in files:
            path = pathlib.Path(root) / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
            paths.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: str(pathlib.Path(path).relative_to(root)))
        headers, rows, _source = artifact.__wrapped__(context)
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row)) for row in rows]


class Fing(unittest.TestCase):
    PATH = 'data/user/10/com.overlook.android.fing/app_myNetworks/wifi.fingnet'

    def test_a_network(self):
        row, = read(fing.fing_networks, [(self.PATH, NETWORK + KNOWN)])
        self.assertEqual((row['Network'], row['BSSID'], row['Public IP'], row['Internet Provider'], row['City']),
                         ('Home', '0A:0B:0C:0D:0E:0F', '192.0.2.1', 'Provider', 'City'))
        self.assertEqual((row['Subnet'], row['Gateway'], row['DNS Server'], row['Devices'], row['Android User']),
                         ('10.0.0.0/24', '10.0.0.1', '', 2, '10'))
        self.assertEqual((row['Latitude (of the public IP)'], row['Country Code']), (1.5, 'ZZ'))

    def test_devices(self):
        known, unknown = read(fing.fing_devices, [(self.PATH, NETWORK + KNOWN + UNKNOWN)])
        self.assertEqual((known['Name'], known['Type'], known['Make'], known['Model'], known['System']),
                         ('Announced', 'MOBILE', 'Maker', 'Phone', 'Android 15'))
        self.assertEqual((known['Hardware Address'], known['Last Seen'], known['State']), ('', '', 'UP'))
        self.assertEqual((known['Bonjour Services'], known['Network']), ('one._tcp', 'Home'))
        self.assertEqual((unknown['Hardware Address'], unknown['State'], unknown['Name']),
                         ('0A:0B:0C:00:00:01', 7, ''))

    def test_a_file_cut_short_keeps_the_devices_before_the_cut(self):
        with patch.object(fing, 'logfunc') as log:
            rows = read(fing.fing_devices, [(self.PATH, NETWORK + KNOWN + UNKNOWN[:-3])])
        self.assertEqual(len(rows), 1)
        self.assertIn('read up to a fault', log.call_args[0][0])


class FileManagers(unittest.TestCase):
    FOLDER = 'data/media/0/Android/data/com.alphainventor.filemanager/files'

    def test_one_row_per_folder_and_type_once_for_both_scans(self):
        line = b'\x00'.join((b'%2Fstorage%2FA%20B', b'1700000000000', b'false', b'true',
                            b'IMAGE/2/30/1700000001000/a%2Fb%20c.jpg', b'VIDEO/1/40/0/null')) + b'\n'
        empty = b'%2Fstorage%2Fempty\x001700000000000\x00false\x00null\n'
        rows = read(managers.filemanagerplus_scanned_folders, [
            (f'{self.FOLDER}/scanfile.fast', b'6\n' + line),
            (f'{self.FOLDER}/scanfile.full', b'6\n' + line + empty)])
        self.assertEqual(sorted((r['Folder'], r['File Type'], r['Files'], r['Newest File'], r['Scan File']) for r in rows), [
            ('/storage/A B', 'IMAGE', 2, 'a/b c.jpg', 'scanfile.fast, scanfile.full'),
            ('/storage/A B', 'VIDEO', 1, '', 'scanfile.fast, scanfile.full'),
            ('/storage/empty', '', '', '', 'scanfile.full')])
        self.assertEqual({r['Android User'] for r in rows}, {'0'})

    def test_the_last_folder_open_and_a_pinned_entry(self):
        xml = '<map>' + ''.join(f'<string name="{name}">{escape(json.dumps(entries))}</string>' for name, entries in (
            ('LAST_VISITED_BOOKMARKS', [{'name': 'Images', 'path': '/', 'location': 'image', 'time_millis': -5}]),
            ('ACTION_HISTORY_BOOKMARKS', [{'path': '/storage/emulated/0/Books', 'location': 'document',
                                           'time_millis': 1700000000000}]))) + '</map>'
        visited, action = read(managers.filemanagerplus_recent_folders, [
            ('data/data/com.cxinventor.file.explorer/shared_prefs/last_visited.xml', xml.encode())])
        self.assertEqual((visited['Kind of Record'], visited['Time'], visited['App']),
                         ('Last folder open', '', 'Cx File Explorer'))
        self.assertEqual((action['Kind of Record'], action['Folder']),
                         ('Folder of an action', '/storage/emulated/0/Books'))

    def test_opened_files_and_favorites(self):
        with tempfile.TemporaryDirectory() as root:
            store = pathlib.Path(root) / 'store'
            db = sqlite3.connect(store)
            db.execute('CREATE TABLE bookmarks (_id INTEGER PRIMARY KEY, type INTEGER, display_name TEXT, '
                       'location_name TEXT, location_key INTEGER, path TEXT, file_id TEXT, is_directory INTEGER, '
                       'timestamp INTEGER)')
            db.executemany('INSERT INTO bookmarks VALUES (?,?,?,?,0,?,?,?,?)', [
                (1, 2, 'Camera', 'main', '/sd/DCIM', '/sd/DCIM', 1, 1700000000000),
                (2, 3, None, 'document', '/sd/Books/a.txt', '/sd/Books/a.txt', 0, 1700000100001),
                (3, 9, None, 'main', '/sd/x', '/sd/x', 1, -1)])
            db.commit()
            db.close()
            content = store.read_bytes()
        with patch.object(managers, 'logfunc') as log:
            rows = read(managers.filemanagerplus_opened_files, [
                ('data/user/0/com.alphainventor.filemanager/databases/com.alphainventor.filemanager',
                 content[:4096] + b'\xff' * (len(content) - 4096)),
                ('data/user/10/com.cxinventor.file.explorer/databases/com.alphainventor.filemanager', content)])
        self.assertIn('could not read all of', log.call_args[0][0])
        self.assertEqual([(r['Kind of Record'], r['Item'], r['Path'], r['App'], r['Android User']) for r in rows], [
            ('History', 'File', '/sd/Books/a.txt', 'Cx File Explorer', '10'),
            ('Favorite', 'Folder', '/sd/DCIM', 'Cx File Explorer', '10'),
            (9, 'Folder', '/sd/x', 'Cx File Explorer', '10')])
        self.assertEqual((rows[1]['Favorite Name'], rows[2]['Time']), ('Camera', ''))


if __name__ == '__main__':
    unittest.main()
