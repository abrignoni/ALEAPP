"""bugreportPermissions reads data/misc/prereboot/package with the parser of the package service section.

The text is built here with the layout of the real file (no section header line, no system properties) and invented
values: two packages, a hidden system package, a shared user and a Permissions: table of two entries.
"""
# pylint: disable=protected-access
import fnmatch
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from admin.test.scripts import bugreport_permissions_fixture as fixture
from scripts import dumpstate_reader as reader
from scripts.artifacts import bugreportPermissions as artifacts

PREREBOOT = '''Database versions:
  Internal:
    sdkVersion=31 databaseVersion=3
  External:
    sdkVersion=31 databaseVersion=3

Permissions:
  Permission [android.permission.EXAMPLE_ONE] (1a2b3c):
    sourcePackage=android
    uid=1000 gids=[] type=0 prot=signature|privileged
    perm=PermissionInfo{abc123 android.permission.EXAMPLE_ONE}
    flags=0x0
  Permission [com.example.app.permission.SYNC] (4d5e6f):
    sourcePackage=com.example.app
    uid=10100 gids=[] type=0 prot=signature
    perm=PermissionInfo{abc124 com.example.app.permission.SYNC}
    flags=0x0

Packages:
  Package [com.example.app] (abc001):
    userId=10100
    pkg=Package{abc002 com.example.app}
    install permissions:
      android.permission.INTERNET: granted=true
    User 0: ceDataInode=1 installed=true
      runtime permissions:
        android.permission.CAMERA: granted=false, flags=[ USER_SENSITIVE_WHEN_GRANTED]
  Package [com.example.other] (abc003):
    userId=10101
    install permissions:
      android.permission.VIBRATE: granted=true
    User 0: ceDataInode=2 installed=true
      runtime permissions:

Hidden system packages:
  Package [com.example.old] (abc004):
    userId=10102
    install permissions:
      android.permission.WAKE_LOCK: granted=true

Shared users:
  SharedUser [android.uid.example] (abc005):
    userId=1000
    install permissions:
      android.permission.WRITE_SECURE_SETTINGS: granted=true
'''


class Context:
    def __init__(self, root, files):
        self.root = Path(root)
        self.files = list(map(str, files))

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace(os.sep, '/')


class PrerebootTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.root = Path(self.tmp)
        reader.clear_cache()
        self.addCleanup(reader.clear_cache)

    def write(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode('utf-8'))
        return path

    def rows(self, function, files):
        headers, rows, _source = function.__wrapped__(Context(self.root, files))
        return headers, rows

    def test_path_pattern_with_a_decoy(self):
        for name in ('bugreport_package_permissions', 'bugreport_permission_definitions'):
            patterns = artifacts.__artifacts_v2__[name]['paths']
            self.assertIn('*/data/misc/prereboot/package', patterns)
        for name in ('bugreport_appops_modes', 'bugreport_appops_accesses', 'bugreport_role_holders', 'bugreport_permission_grants'):
            self.assertNotIn('*/data/misc/prereboot/package', artifacts.__artifacts_v2__[name]['paths'])
        pattern = artifacts.PREREBOOT_PACKAGE
        self.assertTrue(fnmatch.fnmatchcase('/x/data/misc/prereboot/package', pattern))
        self.assertFalse(fnmatch.fnmatchcase('/x/data/misc/prereboot/package.bak', pattern))
        self.assertFalse(fnmatch.fnmatchcase('/x/data/misc/prereboot/rollback', pattern))

    def test_package_permissions_of_the_file(self):
        path = self.write('Dump/data/misc/prereboot/package', PREREBOOT)
        headers, rows = self.rows(artifacts.bugreport_package_permissions, [path])
        self.assertEqual(headers[-1], 'Source File')
        table = {(row[0], row[1], row[3], row[5]): row for row in rows}
        self.assertEqual(len(rows), 5)
        self.assertEqual(table[('com.example.app', 'Package', 'runtime', 'android.permission.CAMERA')][6], 'false')
        self.assertIn(('com.example.old', 'Hidden system package', 'install', 'android.permission.WAKE_LOCK'), table)
        self.assertIn(('android.uid.example', 'Shared user', 'install', 'android.permission.WRITE_SECURE_SETTINGS'), table)
        self.assertEqual({row[-1] for row in rows}, {'Dump/data/misc/prereboot/package'})

    def test_permission_definitions_of_the_file(self):
        path = self.write('Dump/data/misc/prereboot/package', PREREBOOT)
        _headers, rows = self.rows(artifacts.bugreport_permission_definitions, [path])
        self.assertEqual([(row[0], row[1], row[2], row[5]) for row in rows],
                         [('android.permission.EXAMPLE_ONE', 'android', '1000', 'signature|privileged'),
                          ('com.example.app.permission.SYNC', 'com.example.app', '10100', 'signature')])

    def test_source_line_is_the_line_of_the_file(self):
        path = self.write('Dump/data/misc/prereboot/package', PREREBOOT)
        _headers, rows = self.rows(artifacts.bugreport_permission_definitions, [path])
        lines = PREREBOOT.split('\n')
        self.assertEqual(lines[rows[0][-2] - 1].strip(), 'Permission [android.permission.EXAMPLE_ONE] (1a2b3c):')

    def test_identical_copy_is_read_once(self):
        first = self.write('A/data/misc/prereboot/package', PREREBOOT)
        second = self.write('B/data/misc/prereboot/package', PREREBOOT)
        _headers, rows = self.rows(artifacts.bugreport_permission_definitions, [first, second])
        self.assertEqual(len(rows), 2)
        third = self.write('C/data/misc/prereboot/package', PREREBOOT + 'Queries:\n')
        _headers, rows = self.rows(artifacts.bugreport_permission_definitions, [first, second, third])
        self.assertEqual(len(rows), 4)

    def test_bug_report_and_prereboot_file_together(self):
        bug = self.write('Case/dumpstate.txt', fixture.build_report('a15'))
        pre = self.write('Dump/data/misc/prereboot/package', PREREBOOT)
        for function, expected in ((artifacts.bugreport_permission_definitions, 2), (artifacts.bugreport_package_permissions, 5)):
            _headers, rows = self.rows(function, [bug, pre])
            labels = {row[-1] for row in rows}
            self.assertEqual(labels, {'Case/dumpstate.txt', 'Dump/data/misc/prereboot/package'})
            self.assertEqual(sum(1 for row in rows if row[-1].startswith('Dump/')), expected)
        _headers, rows = self.rows(artifacts.bugreport_appops_modes, [bug, pre])
        self.assertEqual({row[-1] for row in rows}, {'Case/dumpstate.txt'})

    def test_unreadable_file_is_logged_by_type_name(self):
        path = self.write('Dump/data/misc/prereboot/package', PREREBOOT)
        messages = []
        with mock.patch.object(artifacts, 'logfunc', messages.append), mock.patch('builtins.open', side_effect=PermissionError('secret')):
            _headers, rows = self.rows(artifacts.bugreport_permission_definitions, [path])
        self.assertEqual(rows, [])
        self.assertEqual(messages, ['Prereboot package dump Dump/data/misc/prereboot/package: not read (PermissionError)'])


if __name__ == '__main__':
    unittest.main()
