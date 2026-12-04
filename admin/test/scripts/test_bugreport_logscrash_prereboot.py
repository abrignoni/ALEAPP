"""Pre-reboot system log (data/misc/prereboot/system) read by bugreport_system_log.

The prereboot text below is synthetic: the structure (logcat -d -b system lines without a uid column and the
'beginning of system' marker) is copied from the real file, the records are invented.
"""
import fnmatch
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from admin.test.scripts import bugreport_fixture as base
from scripts import dumpstate_reader as reader
from scripts.artifacts import bugreportLogsCrash as artifacts

PREBOOT = ('--------- beginning of system\n'
           '12-07 20:26:45.620  1655  3622 W ExampleTag: invented message one\n'
           '12-07 20:26:45.625  1655  1669 I Other  : invented message two\n'
           '12-07 20:26:48.267  1011  1011 E ThirdTag: invented message three\n')
BUGREPORT = (base.BANNER.format(report='2026-11-02 10:15:30') + '\n' + base.properties('a16', 'Europe/Paris', 'reboot,x,1790000000')
             + '------ SYSTEM LOG (logcat -v threadtime -v uid -d *:v) ------\n'
             '--------- beginning of system\n'
             '11-01 21:05:02.250 10201  2201  2260 D ExampleChat: invented bug report line\n'
             '------ 0.001s was the duration of \'SYSTEM LOG\' ------\n')


class Context:
    def __init__(self, root, files):
        self.root = Path(root)
        self.files = list(map(str, files))

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace(os.sep, '/')


class PrerebootSystemLogTests(unittest.TestCase):
    def setUp(self):
        self.work = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.work, True)

    def stage(self, name, text):
        """Write a staged file and return its path."""
        path = self.work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return path

    def run_artifact(self, *paths):
        """Run the system log artifact on the staged files."""
        return artifacts.bugreport_system_log.__wrapped__(Context(self.work, paths))

    def test_path_pattern_matches_the_file_and_not_a_decoy(self):
        """Path pattern matches the file and not a decoy."""
        patterns = artifacts.__artifacts_v2__['bugreport_system_log']['paths']
        self.assertTrue(any(fnmatch.fnmatch('/x/Dump/data/misc/prereboot/system', p) for p in patterns))
        self.assertFalse(any(fnmatch.fnmatch('/x/Dump/data/misc/prereboot/system_old', p) for p in patterns))
        for name in ('bugreport_event_log', 'bugreport_kernel_log'):
            self.assertNotIn('*/data/misc/prereboot/system', artifacts.__artifacts_v2__[name]['paths'])

    def test_rows_of_the_prereboot_file(self):
        """Rows of the prereboot file."""
        path = self.stage('Dump/data/misc/prereboot/system', PREBOOT)
        headers, rows, source_path = self.run_artifact(path)
        self.assertEqual(len(rows), 3)
        self.assertTrue(all(len(row) == len(headers) for row in rows))
        self.assertEqual(rows[0][:8], (None, '12-07 20:26:45.620', '', 1655, 3622, 'W', 'ExampleTag', 'invented message one'))
        self.assertEqual((rows[0][8], rows[0][9], rows[0][11]), ('system', 'SYSTEM LOG', 'Dump/data/misc/prereboot/system'))
        self.assertEqual(source_path, str(path))

    def test_bug_report_and_prereboot_file_together(self):
        """Bug report and prereboot file together."""
        text = self.stage('Dump/dumpstate.txt', BUGREPORT)
        pre = self.stage('Dump/data/misc/prereboot/system', PREBOOT)
        _headers, rows, _source = self.run_artifact(text, pre)
        self.assertEqual({row[11] for row in rows}, {'Dump/dumpstate.txt', 'Dump/data/misc/prereboot/system'})
        self.assertEqual(len([row for row in rows if row[11] == 'Dump/dumpstate.txt']), 1)
        self.assertEqual(len(rows), 4)

    def test_identical_copies_are_read_once(self):
        """Identical copies are read once."""
        one = self.stage('Dump/data/misc/prereboot/system', PREBOOT)
        two = self.stage('Other/data/misc/prereboot/system', PREBOOT)
        _headers, rows, _source = self.run_artifact(one, two)
        self.assertEqual(len(rows), 3)

    def test_copy_is_read_when_the_first_one_failed_to_parse(self):
        """A digest is kept only after the file was parsed."""
        one = self.stage('Dump/data/misc/prereboot/system', PREBOOT)
        two = self.stage('Other/data/misc/prereboot/system', PREBOOT)
        real = artifacts._prereboot_report  # pylint: disable=protected-access
        with mock.patch.object(artifacts, '_prereboot_report', side_effect=[OSError('x'), real(two)]):
            _headers, rows, _source = self.run_artifact(one, two)
        self.assertEqual(len(rows), 3)

    def test_prereboot_file_is_not_logged_as_a_missing_banner(self):
        """Prereboot file is not logged as a missing banner."""
        pre = self.stage('Dump/data/misc/prereboot/system', PREBOOT)
        messages = []
        with mock.patch.object(artifacts, 'logfunc', messages.append), mock.patch.object(reader, 'say_once', lambda log, m: log(m)):
            self.run_artifact(pre)
        self.assertFalse([m for m in messages if 'banner' in m or 'dumpstate' in m])

    def test_unreadable_file_is_logged_by_type_name(self):
        """Unreadable file is logged by type name."""
        pre = self.stage('Dump/data/misc/prereboot/system', PREBOOT)
        messages = []
        with mock.patch.object(artifacts, 'logfunc', messages.append), mock.patch('builtins.open', side_effect=PermissionError('secret path')):
            _headers, rows, _source = self.run_artifact(pre)
        self.assertEqual(rows, [])
        self.assertEqual(messages, ['Pre-reboot system log Dump/data/misc/prereboot/system: could not read it (PermissionError)'])


if __name__ == '__main__':
    unittest.main()
