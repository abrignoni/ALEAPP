"""Pre-reboot data in standalone Android files. Each example is invented.

The package, permission and log fixtures are adapted from G33KF's three prereboot tests.
"""
import fnmatch
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts import dumpstate_reader as reader
from scripts.artifacts import preReboot as device

PREREBOOT = (
    'Database versions:\n'
    '  Internal:\n'
    '    sdkVersion=31 databaseVersion=3\n'
    '\n'
    'Packages:\n'
    '  Package [example.alpha] (1a2b3c4):\n'
    '    userId=10100\n'
    '    codePath=/data/app/example.alpha-1\n'
    '    versionCode=7 minSdk=26 targetSdk=31\n'
    '    versionName=1.7\n'
    '    flags=[ HAS_CODE ALLOW_CLEAR_USER_DATA ]\n'
    '    timeStamp=2026-11-01 10:00:05\n'
    '    firstInstallTime=2026-10-01 08:30:00\n'
    '    lastUpdateTime=2026-11-01 10:00:00\n'
    '    installerPackageName=example.store\n'
    '    User 0: ceDataInode=11 installed=true hidden=false suspended=false stopped=false enabled=0\n'
    '  Package [example.beta] (5d6e7f8):\n'
    '    userId=10101\n'
    '    codePath=/data/app/example.beta-1\n'
    '    versionCode=2 minSdk=26 targetSdk=31\n'
    '    versionName=0.2\n'
    '    flags=[ HAS_CODE ]\n'
    '    timeStamp=2026-11-02 11:00:05\n'
    '    firstInstallTime=2026-11-02 11:00:00\n'
    '    lastUpdateTime=2026-11-02 11:00:00\n'
    '    User 0: ceDataInode=12 installed=false hidden=false suspended=false stopped=true enabled=0\n'
    '\n'
    'Hidden system packages:\n'
    '  Package [example.gamma] (9a0b1c2):\n'
    '    userId=1000\n'
    '    codePath=/system/app/Gamma\n'
    '    versionCode=1 minSdk=26 targetSdk=31\n'
    '    versionName=1.0\n'
    '    flags=[ SYSTEM HAS_CODE ]\n'
    '    timeStamp=2026-01-05 00:00:00\n'
    '    firstInstallTime=2026-01-05 00:00:00\n'
    '    lastUpdateTime=2026-01-05 00:00:00\n'
    '    User 0: ceDataInode=13 installed=true hidden=false suspended=false stopped=false enabled=0\n')

PERMISSIONS = '''Database versions:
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

SYSTEM = ('--------- beginning of system\n'
           '12-07 20:26:45.620  1655  3622 W ExampleTag: invented message one\n'
           '12-07 20:26:45.625  1655  1669 I Other  : invented message two\n'
           '12-07 20:26:48.267  1011  1011 E ThirdTag: invented message three\n')

PATH = 'Dump/data/misc/prereboot/package'


class Context:
    def __init__(self, root, files):
        self.root = Path(root)
        self.files = list(map(str, files))

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace('\\', '/')


class PrerebootTests(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.work, ignore_errors=True)
        reader.clear_cache()
        self.addCleanup(reader.clear_cache)

    def stage(self, name, text=PREREBOOT):
        path = Path(self.work) / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode('utf-8'))
        return path

    def run_artifact(self, function, *paths):
        with mock.patch.object(device, 'logfunc') as log:
            result = function.__wrapped__(Context(self.work, paths))
        return result, [call.args[0] for call in log.call_args_list]

    def test_patterns(self):
        for key, metadata in device.__artifacts_v2__.items():
            name = 'system' if key == 'prereboot_system_log' else 'package'
            pattern, = metadata['paths']
            self.assertEqual(pattern, '*/misc/prereboot/' + name)
            for prefix in ('root/', 'root/data/', 'root/partition/'):
                path = prefix + 'misc/prereboot/' + name
                self.assertTrue(fnmatch.fnmatch(path, pattern))
                self.assertFalse(fnmatch.fnmatch(path + '.bak', pattern))

    def test_packages_from_the_prereboot_file(self):
        path = self.stage(PATH)
        (headers, rows, source), log = self.run_artifact(device.prereboot_packages, path)
        self.assertEqual(log, [])
        self.assertEqual(source, str(path))
        self.assertEqual([row[:2] for row in rows], [('example.alpha', 'Packages'), ('example.beta', 'Packages'),
                                                     ('example.gamma', 'Hidden system packages')])
        first = dict(zip(headers, rows[0]))
        self.assertEqual((first['App ID'], first['Version Code'], first['Version Name'], first['Installer'],
                          first['Users Installed'], first['Source File']),
                         (10100, 7, '1.7', 'example.store', '0', PATH))
        self.assertEqual(rows[1][headers.index('Users Installed')], '')
        # Source Line is the line of the Package header in the file itself
        lines = PREREBOOT.split('\n')
        for row in rows:
            self.assertIn('Package [%s]' % row[0], lines[row[headers.index('Source Line')] - 1])

    def test_times_have_no_utc_because_the_file_has_no_zone(self):
        path = self.stage(PATH)
        (headers, rows, _source), _log = self.run_artifact(device.prereboot_package_times, path)
        self.assertEqual(len(rows), 9)
        self.assertEqual(headers[0], 'Time As Printed')
        self.assertTrue(all(row[headers.index('Time Note')] == 'no time zone in the report: no UTC value' for row in rows))
        alpha = [dict(zip(headers, row)) for row in rows if row[1] == 'example.alpha']
        self.assertEqual({(item['Event'], item['Time As Printed']) for item in alpha},
                         {('timeStamp', '2026-11-01 10:00:05'), ('firstInstallTime', '2026-10-01 08:30:00'),
                          ('lastUpdateTime', '2026-11-01 10:00:00')})
        lines = PREREBOOT.split('\n')
        for item in alpha:
            self.assertTrue(lines[item['Source Line'] - 1].strip().startswith(item['Event']))

    def test_permissions_trace_to_the_headerless_file(self):
        path = self.stage(PATH, PERMISSIONS)
        for func, expected, column in ((device.prereboot_package_permissions, 5, 'Permission'),
                                      (device.prereboot_permission_definitions, 2, 'Permission')):
            (headers, rows, source), _ = self.run_artifact(func, path)
            self.assertEqual(source, str(path))
            self.assertEqual(len(rows), expected)
            for row in rows:
                self.assertIn(row[headers.index(column)], PERMISSIONS.splitlines()[row[-2] - 1])
                self.assertEqual(row[-1], PATH)

    def test_system_log_keeps_line_numbers_with_and_without_a_buffer_marker(self):
        for skip in (0, 1):
            text = '\n'.join(SYSTEM.splitlines()[skip:])
            path = self.stage(f'{skip}/misc/prereboot/system', text)
            (headers, rows, _), _ = self.run_artifact(device.prereboot_system_log, path)
            self.assertEqual(headers[0], 'Time As Printed')
            self.assertEqual([r[-2] for r in rows], [2 - skip, 3 - skip, 4 - skip])
            for row in rows:
                self.assertIn(row[headers.index('Message')], text.splitlines()[row[-2] - 1])
                self.assertEqual(row[headers.index('UID')], '')

    def test_shared_parser_retains_both_paths_for_independent_identical_dumps(self):
        first = self.stage(PATH)
        second = self.stage('Other/misc/prereboot/package')
        with mock.patch.object(reader, 'scan_lines', wraps=reader.scan_lines) as scan:
            (_, rows, sources), _ = self.run_artifact(device.prereboot_packages, first, second, first)
            self.run_artifact(device.prereboot_package_times, first, second)
            self.assertEqual(scan.call_count, 1)
        self.assertEqual(len(rows), 6)
        self.assertEqual(set(sources.splitlines()), {str(first), str(second)})
        self.assertEqual({r[-1] for r in rows}, {PATH, 'Other/misc/prereboot/package'})

    def test_unreadable_copy_does_not_hide_the_next_source(self):
        first = self.stage(PATH)
        second = self.stage('Other/misc/prereboot/package')
        original = reader._open_binary  # pylint: disable=protected-access

        def fail_first(source):
            if source.path == str(first):
                raise OSError('read failed')
            return original(source)

        with mock.patch.object(reader, '_open_binary', side_effect=fail_first):
            (_, rows, sources), messages = self.run_artifact(device.prereboot_packages, first, second)
        self.assertEqual(len(rows), 3)
        self.assertEqual(sources, str(second))
        self.assertTrue(any(PATH in m and 'OSError' in m for m in messages))
        (_, rows, _), _ = self.run_artifact(device.prereboot_packages, first)
        self.assertEqual(len(rows), 3)

    def test_bare_sections_do_not_leak_to_the_full_report_cache(self):
        path = self.stage(PATH, '\ufeff' + PREREBOOT)
        source = reader.Source(str(path), '')
        self.assertFalse(reader.read_report(source).packages)
        (_, rows, _), _ = self.run_artifact(device.prereboot_packages, path)
        self.assertEqual(len(rows), 3)
        self.assertFalse(reader.read_report(source).packages)


if __name__ == '__main__':
    unittest.main()
