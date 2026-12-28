"""Screen Lock Type reads each user's current protector, the one sp-handle names.

The byte order and file extensions are those of Android 14's SyntheticPasswordManager; every
protector ID and value is invented.
"""
import sqlite3
import struct
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.artifacts import screenLockType as module

WEAVER = b'\x01\x00\x00\x00\x07'


class ScreenLockTypeTests(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.files = []

    def write(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.files.append(str(path))

    def protector(self, user, protector_id, lock_type=None, weaver=None, folder='data/'):
        stem = f'{folder}system_de/{user}/spblob/{protector_id & 0xFFFFFFFFFFFFFFFF:016x}'
        self.write(stem + '.spblob', b'\x03\x00')
        if lock_type is not None:
            self.write(stem + '.pwd', struct.pack('>i', lock_type) + b'\x0b\x03\x01')
        if weaver is not None:
            self.write(stem + '.weaver', weaver)

    def handles(self, rows, folder='data/'):
        path = self.root / folder / 'system/locksettings.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE locksettings (_id INTEGER PRIMARY KEY, name TEXT, user INTEGER, value TEXT)')
        db.executemany("INSERT INTO locksettings (name, user, value) VALUES ('sp-handle', ?, ?)", rows)
        db.commit()
        db.close()
        self.files.append(str(path))

    def run_artifact(self, separator='/'):
        context = mock.Mock()
        context.get_files_found.return_value = self.files
        context.get_relative_path.side_effect = (
            lambda path: Path(path).relative_to(self.root).as_posix().replace('/', separator))
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, sources = module.screenLockType.__wrapped__(context)
        self.assertEqual(headers, ('User ID', 'Lock Type', 'Uses Weaver'))
        return rows, sources.split('\n') if sources else [], [call.args[0] for call in log.call_args_list]

    def test_the_current_protector_of_each_user(self):
        self.protector(0, -5, 3, WEAVER)  # a negative handle names an unsigned file name
        self.protector(0, 4, 1)           # an older protector
        self.protector(10, 6, 4)
        self.protector(150, 7, 1, WEAVER)
        self.handles([(0, '-5'), (10, '6'), (150, '7')])
        expected = [(0, 'PIN', 'Yes'), (10, 'Password', 'No'), (150, 'Pattern', 'Yes')]
        for separator in ('/', '\\'):
            with self.subTest(separator=separator):
                rows, sources, log = self.run_artifact(separator)
                self.assertEqual(rows, expected)
                self.assertEqual(log, [])
                self.assertFalse([path for path in sources if '0000000000000004' in path])

    def test_the_lock_type_values(self):
        for value, label in ((-1, 'None'), (2, 'Password or PIN'), (9, '9'), (0x00020003, 'PIN'), (None, 'None')):
            with self.subTest(value=value):
                self.setUp()
                self.protector(0, 5, value)
                self.handles([(0, '5')])
                self.assertEqual(self.run_artifact()[0], [(0, label, 'No')])

    def test_damaged_files(self):
        self.protector(0, 5, 3, b'\x01\x00')
        Path(self.files[1]).write_bytes(b'\x00')
        self.handles([(0, '5')])
        self.assertEqual(self.run_artifact()[0], [(0, 'Not readable (.pwd file is cut short)', 'No')])

    def test_an_unknown_current_protector_gives_no_row(self):
        self.protector(0, 5, 3)   # sp-handle names another protector
        self.protector(10, 6, 3)  # no sp-handle
        self.handles([(0, '8')])
        rows, _sources, log = self.run_artifact()
        self.assertEqual(rows, [])
        self.assertEqual(len(log), 2)

    def test_two_data_folders_are_not_mixed(self):
        self.protector(0, 5, 3, folder='one/data/')
        self.protector(0, 5, 1, folder='two/data/')
        self.handles([(0, '5')], folder='one/data/')
        self.assertEqual(self.run_artifact()[0], [(0, 'PIN', 'No')])


if __name__ == '__main__':
    unittest.main()
