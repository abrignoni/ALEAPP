"""bugreportDevice reads data/misc/prereboot/package with the package parser of the bug report.

The prereboot text is built here with the layout of the package service dump of a public Android 12 image
(Packages and Hidden system packages parts, the per-package time lines, the User lines) and invented values:
three packages under example.*, fixed times. The cases are the path patterns with decoys, exact rows with the
line numbers of the file, no UTC (the file has no time zone), a file with identical bytes at a second path
(read once, and read when the first copy failed to parse), a bug report and a prereboot file read together, a file that cannot be read (logged by type name,
without the path), and no log line for a prereboot file as a text without a banner.
"""
import fnmatch
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from admin.test.scripts import bugreport_fixture as fixture
from scripts import dumpstate_reader as reader
from scripts.artifacts import bugreportDevice as device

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

    def test_path_patterns_with_decoys(self):
        for name in ('bugreport_packages', 'bugreport_package_times'):
            self.assertIn(device.PREREBOOT_PACKAGE, device.__artifacts_v2__[name]['paths'])
        for name in ('bugreport_device_facts', 'bugreport_device_identifiers', 'bugreport_sections'):
            self.assertNotIn(device.PREREBOOT_PACKAGE, device.__artifacts_v2__[name]['paths'])
        self.assertTrue(fnmatch.fnmatch('/x/Dump/data/misc/prereboot/package', device.PREREBOOT_PACKAGE))
        for decoy in ('/x/Dump/data/misc/prereboot/system', '/x/Dump/data/misc/prereboot/package.bak',
                      '/x/Dump/data/misc/prereboot/package/other', '/x/Dump/data/misc/package'):
            self.assertFalse(fnmatch.fnmatch(decoy, device.PREREBOOT_PACKAGE), decoy)

    def test_packages_from_the_prereboot_file(self):
        path = self.stage(PATH)
        (headers, rows, source), log = self.run_artifact(device.bugreport_packages, path)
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
        (headers, rows, _source), _log = self.run_artifact(device.bugreport_package_times, path)
        self.assertEqual(len(rows), 9)
        self.assertTrue(all(row[0] is None for row in rows))
        self.assertTrue(all(row[headers.index('Time Note')] == 'no time zone in the report: no UTC value' for row in rows))
        alpha = [dict(zip(headers, row)) for row in rows if row[2] == 'example.alpha']
        self.assertEqual({(item['Event'], item['Time As Printed']) for item in alpha},
                         {('timeStamp', '2026-11-01 10:00:05'), ('firstInstallTime', '2026-10-01 08:30:00'),
                          ('lastUpdateTime', '2026-11-01 10:00:00')})
        lines = PREREBOOT.split('\n')
        for item in alpha:
            self.assertTrue(lines[item['Source Line'] - 1].strip().startswith(item['Event']))

    def test_identical_copy_is_read_once(self):
        first = self.stage(PATH)
        second = self.stage('Other/data/misc/prereboot/package')
        (_headers, rows, _source), log = self.run_artifact(device.bugreport_packages, first, second)
        self.assertEqual(len(rows), 3)
        self.assertEqual(len(log), 1)
        self.assertIn('read once', log[0])

    def test_copy_is_read_when_the_first_one_failed_to_parse(self):
        first = self.stage(PATH)
        second = self.stage('Other/data/misc/prereboot/package')
        real = device._prereboot_report  # pylint: disable=protected-access
        with mock.patch.object(device, '_prereboot_report', side_effect=[OSError('x'), real(second)]):
            (_headers, rows, _source), log = self.run_artifact(device.bugreport_packages, first, second)
        self.assertEqual(len(rows), 3)
        self.assertEqual(len(log), 1)
        self.assertIn('not read (OSError)', log[0])

    def test_bug_report_and_prereboot_file_together(self):
        report = self.stage('Dump/dumpstate.txt', fixture.build_report('a16'))
        path = self.stage(PATH)
        (_h, alone, _s), _log = self.run_artifact(device.bugreport_packages, report)
        (headers, both, _s), _log = self.run_artifact(device.bugreport_packages, report, path)
        self.assertTrue(alone)
        self.assertEqual(len(both), len(alone) + 3)
        labels = {row[headers.index('Source File')] for row in both}
        self.assertEqual(labels, {'Dump/dumpstate.txt', PATH})
        (_h, times, _s), _log = self.run_artifact(device.bugreport_package_times, report, path)
        self.assertEqual({row[-1] for row in times}, {'Dump/dumpstate.txt', PATH})

    def test_unreadable_file_is_logged_by_type_name_without_the_path(self):
        (Path(self.work) / PATH).mkdir(parents=True)          # a folder where the file should be
        (_h, rows, _s), log = self.run_artifact(device.bugreport_packages, Path(self.work) / PATH)
        self.assertEqual(rows, [])
        self.assertTrue(any('not read (' in line and 'Error)' in line for line in log))
        self.assertFalse(any(self.work in line for line in log))

    def test_prereboot_file_is_not_logged_as_a_text_without_a_banner(self):
        path = self.stage(PATH)
        _result, log = self.run_artifact(device.bugreport_package_times, path)
        self.assertEqual(log, [])
        self.assertEqual(reader.find_sources([str(path)])[0], [])     # the bug report reader alone would leave it out


if __name__ == '__main__':
    unittest.main()
