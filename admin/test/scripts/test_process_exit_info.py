"""processExitInfo reads data/system/procexitstore/procexitinfo off the protobuf wire format.

The file is built here with the messages and field numbers of the public images' procexitinfo and invented
values. The cases are the path pattern (with a decoy), two records of one package under two Android users
(Package UID 10100 and 1010100), a negative int32, a field number the messages do not define (kept in Unknown
Fields), a file listed twice (read once), the summary per package and container uid, a time out of range (blank, logged), and a file
cut short (logged by error type, left out of the source paths).
"""
import datetime
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import processExitInfo as module


def varint(value):
    value &= (1 << 64) - 1
    out = bytearray()
    while True:
        byte = value & 0x7f
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def field(number, value):
    if isinstance(value, int):
        return varint(number << 3) + varint(value)
    raw = value.encode() if isinstance(value, str) else value
    return varint(number << 3 | 2) + varint(len(raw)) + raw


RECORD_A = b''.join((field(1, 1234), field(2, 10100), field(3, 10100), field(4, 10100),
                     field(5, 'com.example.app'), field(7, 3), field(8, 3), field(10, 400), field(11, 1000),
                     field(12, 2000), field(13, 1_700_000_000_000), field(14, 'empty #17'), field(20, 1)))
RECORD_B = b''.join((field(1, 99), field(2, 1010100), field(3, 1010100), field(4, 1010100),
                     field(5, 'com.example.app:remote'), field(7, 4), field(9, -1), field(10, 100),
                     field(13, 1_700_000_100_000), field(15, b'\x01\x02')))
STORE = field(1, 1_700_000_200_000) + field(2, field(1, 'com.example.app')
                                            + field(2, field(1, 10100) + field(2, RECORD_A))
                                            + field(2, field(1, 1010100) + field(2, RECORD_B)))


def utc(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc)


class ProcessExitInfoTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path)

    def _run(self, func, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            return func.__wrapped__(context), log

    def test_the_pattern(self):
        for name in ('processExitRecords', 'processExitByPackage'):
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch('x/data/system/procexitstore/procexitinfo', p) for p in patterns))
            self.assertFalse(any(fnmatch.fnmatch('x/data/system/procexitstore/procexitinfo.bak', p)
                                 for p in patterns))

    def test_records_of_two_users_with_a_file_listed_twice_read_once(self):
        path = self._file('data/system/procexitstore/procexitinfo', STORE)
        (headers, rows, source), _ = self._run(module.processExitRecords, [path, path])

        self.assertEqual(headers[:4], (('Exit Time', 'datetime'), 'Android User', 'Package', 'Process'))
        self.assertEqual(len(headers), 23)
        self.assertEqual(rows, [
            (utc(1_700_000_000_000), 0, 'com.example.app', 'com.example.app', 1234, 3, 'REASON_LOW_MEMORY', 3,
             'SUBREASON_TOO_MANY_EMPTY', 400, 'IMPORTANCE_CACHED', 0, 'empty #17', 1000, 2000, 10100, 10100,
             10100, 10100, 0, '', '', 'field 20 (wire 0) x1'),
            (utc(1_700_000_100_000), 10, 'com.example.app', 'com.example.app:remote', 99, 4, 'REASON_CRASH', 0,
             'SUBREASON_UNKNOWN', 100, 'IMPORTANCE_FOREGROUND', -1, '', 0, 0, 1010100, 1010100, 1010100, 1010100,
             0, '0102', '', '')])
        self.assertEqual(source, path)

    def test_summary_per_package_and_container_uid(self):
        path = self._file('data/system/procexitstore/procexitinfo', STORE)
        (_, rows, _), _ = self._run(module.processExitByPackage, [path])
        self.assertEqual(rows, [
            (utc(1_700_000_000_000), utc(1_700_000_000_000), 'com.example.app', 10100, 1,
             'REASON_LOW_MEMORY 1', 'com.example.app', '0'),
            (utc(1_700_000_100_000), utc(1_700_000_100_000), 'com.example.app', 1010100, 1,
             'REASON_CRASH 1', 'com.example.app:remote', '10')])

    def test_a_file_cut_short_is_logged_and_skipped(self):
        bad = self._file('data/system/procexitstore/procexitinfo', STORE[:-5])
        (_, rows, source), log = self._run(module.processExitRecords, [bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('data/system/procexitstore/procexitinfo not read: ValueError', str(log.call_args_list))

    def test_an_out_of_range_time_is_left_blank_and_logged(self):
        record = field(5, 'com.example.app') + field(13, 10 ** 18)
        store = field(1, 10 ** 18) + field(2, field(1, 'com.example.app')
                                           + field(2, field(1, 10100) + field(2, record)))
        path = self._file('data/system/procexitstore/procexitinfo', store)
        (_, rows, _), log = self._run(module.processExitRecords, [path])
        self.assertEqual(rows[0][0], '')
        self.assertIn('out of range', str(log.call_args_list))


    def test_a_malformed_record_is_logged_and_its_siblings_kept_and_exit_bounds_skip_a_bad_time(self):
        late = field(5, 'com.example.app') + field(13, 1_700_000_000_000)
        early = field(5, 'com.example.app') + field(13, 1_600_000_000_000)
        bad_time = field(5, 'com.example.app') + field(13, 10 ** 18)
        user = (field(1, 10100) + field(2, b'') + field(2, bad_time) + field(2, late) + field(2, early))
        path = self._file('data/system/procexitstore/procexitinfo',
                          field(2, field(1, 'com.example.app') + field(2, user)))
        (_, rows, source), log = self._run(module.processExitRecords, [path])
        self.assertEqual(len(rows), 3)
        self.assertEqual(source, path)
        self.assertIn('procexitinfo record 1 not read: ValueError', str(log.call_args_list))
        (_, rows, _), _ = self._run(module.processExitByPackage, [path])
        self.assertEqual((rows[0][0], rows[0][1], rows[0][4]), (utc(1_700_000_000_000), utc(1_600_000_000_000), 3))

    def test_a_malformed_package_or_user_message_is_logged_and_its_siblings_kept(self):
        good = field(1, 10100) + field(2, RECORD_A)
        store = (field(2, field(1, 'com.example.bad') + field(2, b'\x08'))
                 + field(2, b'\x0a\x05ab')
                 + field(2, field(1, 'com.example.app') + field(2, b'\x08') + field(2, good)))
        path = self._file('data/system/procexitstore/procexitinfo', store)
        (_, rows, source), log = self._run(module.processExitRecords, [path])
        self.assertEqual([(r[2], r[4]) for r in rows], [('com.example.app', 1234)])
        self.assertEqual(source, path)
        self.assertIn('a Package message not read: ValueError', str(log.call_args_list))
        self.assertIn('a User message not read: ValueError', str(log.call_args_list))


if __name__ == '__main__':
    unittest.main()
