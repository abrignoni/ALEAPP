"""bootBuildRecords reads the per-boot fingerprint and kernel copies of /data/misc/recovery.

The files are synthetic, written here, so no value comes from an extraction. The cases are a record whose
two copies agree, one whose copies differ, a copy without its partner, the same file passed twice (read
once), a copy under a second root (its own row and partner), a file with another suffix (not read), the
patterns, a partner present on disk but not among the inputs (not compared), a time recorded with no zone, and a file that cannot be read (logged and skipped).
"""
import datetime
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import bootBuildRecords as module

FINGERPRINT = b'example/device/device:12/SP1A.000000.001/1:user/release-keys\n'
RECOVERY = 'data/misc/recovery/'


class BootBuildRecordsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path)

    def _rel(self, path):
        return pathlib.Path(path).relative_to(self.root).as_posix()

    def _run(self, paths, infos=None):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=self._rel,
                                  get_seeker=lambda: SimpleNamespace(file_infos=infos or {}))
        return module.bootBuildRecords.__wrapped__(context)

    def test_records(self):
        version = self._file(RECOVERY + 'proc/version', b'Linux version 4.9.270 (build@host)\n')
        version_1 = self._file(RECOVERY + 'proc/version.1', b'Linux version 4.9.200 (build@host)\n')
        fingerprint = self._file(RECOVERY + 'ro.build.fingerprint', FINGERPRINT)
        fingerprint_1 = self._file(RECOVERY + 'ro.build.fingerprint.1', FINGERPRINT)
        backup = self._file(RECOVERY + 'ro.build.fingerprint.bak', b'not a boot record\n')
        orphan = self._file('other/' + RECOVERY + 'proc/version', b'Linux version 5.10.0\n')
        second = self._file('second/' + RECOVERY + 'ro.build.fingerprint', FINGERPRINT)
        infos = {fingerprint: SimpleNamespace(times=SimpleNamespace(modified=1_700_000_000)),
                 version: SimpleNamespace(times=SimpleNamespace(modified=None,
                                                                modified_no_zone='2023-11-14 23:13:20'))}
        paths = [fingerprint, fingerprint, fingerprint_1, version, version_1, backup, orphan, second]
        headers, rows, source = self._run(paths, infos)
        self.assertEqual(headers, (('File Time (modified, UTC)', 'datetime'), 'Modified (no zone, as stored)',
                                   'Record', 'Copy', 'Value', 'Same as Other Copy'))
        when = datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=datetime.timezone.utc)
        value = FINGERPRINT.decode().rstrip()
        self.assertEqual(rows, [
            ('', '2023-11-14 23:13:20', 'proc/version', 'current', 'Linux version 4.9.270 (build@host)', 'no'),
            ('', '', 'proc/version', 'previous (.1)', 'Linux version 4.9.200 (build@host)', 'no'),
            (when, '', 'ro.build.fingerprint', 'current', value, 'yes'),
            ('', '', 'ro.build.fingerprint', 'previous (.1)', value, 'yes'),
            ('', '', 'proc/version', 'current', 'Linux version 5.10.0', ''),
            ('', '', 'ro.build.fingerprint', 'current', value, '')])
        self.assertEqual(source.split('\n'), [version, version_1, fingerprint, fingerprint_1, orphan, second])

    def test_patterns_take_the_four_names_only(self):
        patterns = module.__artifacts_v2__['bootBuildRecords']['paths']
        for name in ('ro.build.fingerprint', 'ro.build.fingerprint.1', 'proc/version', 'proc/version.1'):
            self.assertTrue(any(fnmatch.fnmatch('x/' + RECOVERY + name, p) for p in patterns), name)
        for name in ('ro.build.fingerprint.bak', 'proc/version.2'):
            self.assertFalse(any(fnmatch.fnmatch('x/' + RECOVERY + name, p) for p in patterns), name)

    def test_a_partner_on_disk_but_not_among_the_inputs_is_not_compared(self):
        fingerprint = self._file(RECOVERY + 'ro.build.fingerprint', FINGERPRINT)
        self._file(RECOVERY + 'ro.build.fingerprint.1', FINGERPRINT)
        _headers, rows, source = self._run([fingerprint])
        self.assertEqual([(row[2], row[3], row[5]) for row in rows], [('ro.build.fingerprint', 'current', '')])
        self.assertEqual(source, fingerprint)

    def test_an_unreadable_file_is_logged_and_skipped(self):
        fingerprint = self._file(RECOVERY + 'ro.build.fingerprint', FINGERPRINT)
        with mock.patch.object(module, 'open', side_effect=OSError('denied'), create=True), \
                mock.patch.object(module, 'logfunc') as logged:
            _headers, rows, source = self._run([fingerprint])
        self.assertEqual((rows, source), ([], ''))
        self.assertEqual(sum('not read' in str(call) for call in logged.call_args_list), 1)


    def test_copies_differing_only_in_trailing_white_space_are_the_same(self):
        fingerprint = self._file(RECOVERY + 'ro.build.fingerprint', FINGERPRINT)
        fingerprint_1 = self._file(RECOVERY + 'ro.build.fingerprint.1', FINGERPRINT.rstrip() + b' \n\n')
        _headers, rows, _source = self._run([fingerprint, fingerprint_1])
        self.assertEqual([row[5] for row in rows], ['yes', 'yes'])

    def test_a_recovery_folder_under_shared_storage_is_not_read(self):
        shared = self._file('data/media/0/misc/recovery/ro.build.fingerprint', FINGERPRINT)
        userdata = self._file('userdata/misc/recovery/ro.build.fingerprint', FINGERPRINT)
        _headers, rows, source = self._run([shared, userdata])
        self.assertEqual((len(rows), source), (1, userdata))

    def test_the_folder_is_checked_within_the_input_not_on_the_staged_path(self):
        # an input of the data partition itself, in a folder not named data: misc/recovery at its root
        root = self._file('misc/recovery/ro.build.fingerprint', FINGERPRINT)
        _headers, rows, source = self._run([root])
        self.assertEqual((len(rows), source), (1, root))

if __name__ == '__main__':
    unittest.main()
