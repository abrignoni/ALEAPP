"""syncAccounts reads /data/system/sync/status and /data/system/sync/stats, named from the accounts.xml beside them.

The files are protobuf and XML built here with the messages, field numbers and elements of the public images'
files and invented values. The cases are the path patterns (with a decoy), two records (one whose authority is
in accounts.xml, one that is not; accounts.xml then among the source paths), their events, an accounts.xml in
another folder (not used), two days of statistics, the same file passed twice and a
byte-identical copy under data_mirror (read once), and a status and a stats file that are not protobuf (logged by
error type, left out of the source paths).
"""
import datetime
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import syncAccounts as module

UTC = datetime.timezone.utc
ACCOUNTS = ("<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n<accounts version=\"3\">"
            "<authority id=\"5\" account=\"user@example.com\" user=\"0\" type=\"com.example\" "
            "authority=\"com.example.provider\" enabled=\"true\" /></accounts>")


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


def num(field, value):
    return varint(field << 3) + varint(value)


def msg(field, body):
    if isinstance(body, str):
        body = body.encode()
    return varint(field << 3 | 2) + varint(len(body)) + body


def packed(field, values):
    return msg(field, b''.join(varint(v) for v in values))


RECORD_A = b''.join((
    num(2, 5), num(3, 1_700_000_000_000), num(4, 3), num(5, 1_700_000_100_000), msg(7, 'io-error'),
    num(8, 1_700_000_050_000), num(9, 1), packed(11, [1_700_000_200_000]),
    msg(12, num(1, 1_700_000_000_000) + msg(2, 'success Source=USER Elapsed=3s')),
    msg(12, num(1, 1_700_000_100_000) + msg(2, 'io-error Source=OTHER Elapsed=1s')),
    num(13, 1_699_920_000_000),
    msg(14, num(1, 4000) + num(2, 3) + num(3, 1) + num(5, 1) + num(8, 2)),
    msg(15, num(2, 1)),
    packed(17, [0, 0, 0, 1_700_000_000_000, 0, 0]),
    num(18, 1_700_000_100_000), num(18, -1),
    num(30, 7)))
RECORD_B = num(2, 99)
STATUS = msg(1, RECORD_A) + msg(1, RECORD_B) + num(2, 1)
STATS = msg(1, num(1, 19676) + num(2, 5) + num(3, 1200) + num(4, 1) + num(5, 300)) + msg(1, num(1, 19677))


def stamp(*parts):
    return datetime.datetime(*parts, tzinfo=UTC)


class SyncStatusTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, str):
            path.write_text(content, encoding='utf-8')
        else:
            path.write_bytes(content)
        return str(path)

    def _tree(self):
        status = self._file('data/system/sync/status', STATUS)
        accounts = self._file('data/system/sync/accounts.xml', ACCOUNTS)
        stats = self._file('data/system/sync/stats', STATS)
        mirror = self._file('data_mirror/system/sync/status', STATUS)
        return status, accounts, stats, mirror

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return function.__wrapped__(context)

    def test_the_patterns(self):
        for name, file_name in (('syncStatusAuthorities', 'status'), ('syncEvents', 'status'),
                                ('syncStatistics', 'stats')):
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(f'x/data/system/sync/{file_name}', p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(f'x/data/system/sync/{file_name}.bin', p) for p in patterns), name)
        self.assertEqual(module.__artifacts_v2__['syncStatistics']['output_types'], ['html', 'tsv', 'lava'])

    def test_status_rows(self):
        status, accounts, _stats, mirror = self._tree()
        headers, rows, source = self._run(module.syncStatusAuthorities, [status, status, accounts, mirror])
        self.assertEqual(headers[0], ('Last Success Time', 'datetime'))
        self.assertEqual(len(headers), 26)
        self.assertEqual(rows, [
            (stamp(2023, 11, 14, 22, 13, 20), stamp(2023, 11, 14, 22, 15), stamp(2023, 11, 14, 22, 14, 10),
             stamp(2023, 11, 14), '0', 'user@example.com', 'com.example', 'com.example.provider', 5, 'USER',
             'OTHER', 'io-error', 'true', 'false', '2023-11-14T22:16:40.000+00:00', 2, 3, 1, 0, 4000,
             'OTHER=1; USER=2', 'syncs=1; failures=0; cancels=0; elapsed=0', '',
             'USER: 2023-11-14T22:13:20.000+00:00', 'OTHER: 2023-11-14T22:15:00.000+00:00; LOCAL: -1', '30=7'),
            ('', '', '', '', '', '', '', '', 99, 'OTHER', 'OTHER', '', 'false', 'false', '', 0, 0, 0, 0, 0, '',
             '', '', '', '', '')])
        self.assertEqual(source.split('\n'), [status, accounts])

    def test_event_rows(self):
        status, accounts, _stats, _mirror = self._tree()
        _headers, rows, source = self._run(module.syncEvents, [status, accounts])
        account = ('0', 'user@example.com', 'com.example', 'com.example.provider', 5)
        self.assertEqual(rows, [
            (stamp(2023, 11, 14, 22, 13, 20),) + account + ('success', 'USER', 'success Source=USER Elapsed=3s'),
            (stamp(2023, 11, 14, 22, 15),) + account + ('io-error', 'OTHER', 'io-error Source=OTHER Elapsed=1s')])
        self.assertEqual(source.split('\n'), [status, accounts])

    def test_an_accounts_xml_in_another_folder_is_not_used(self):
        status = self._file('a/data/system/sync/status', STATUS)
        accounts = self._file('b/data/system/sync/accounts.xml', ACCOUNTS)
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run(module.syncStatusAuthorities, [status, accounts])
        self.assertEqual([row[4:8] for row in rows], [('', '', '', '')] * 2)
        self.assertEqual(source, status)
        self.assertIn('no accounts.xml beside a/data/system/sync/status', str(log.call_args_list))

    def test_statistics_rows(self):
        _status, _accounts, stats, _mirror = self._tree()
        _headers, rows, source = self._run(module.syncStatistics, [stats])
        self.assertEqual(rows, [('2023-11-14', 19676, 5, 1200, 1, 300), ('2023-11-15', 19677, 0, 0, 0, 0)])
        self.assertEqual(source, stats)

    def test_a_data_mirror_file_alone_is_read_and_a_wrong_wire_type_is_not_accepted(self):
        mirror = self._file('data_mirror/system/sync/stats', STATS)
        _headers, rows, _source = self._run(module.syncStatistics, [mirror])
        self.assertEqual(len(rows), 2)
        wrong = self._file('data/system/sync/stats', msg(1, num(1, 19676) + msg(2, b'\x05')))
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run(module.syncStatistics, [wrong])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('does not parse: ValueError', str(log.call_args_list))

    def test_the_last_source_token_and_only_varint_repeated_times(self):
        text = 'success Source=LOCAL note Source=USER Elapsed=3s'
        status = self._file('data/system/sync/status', msg(1, num(2, 5) + msg(12, num(1, 1_700_000_000_000)
                                                                              + msg(2, text))))
        _headers, rows, _source = self._run(module.syncEvents, [status])
        self.assertEqual(rows[0][7], 'USER')
        fixed = varint(11 << 3 | 1) + (1_700_000_200_000).to_bytes(8, 'little')
        bad = self._file('data_mirror/system/sync/status', msg(1, num(2, 5) + fixed))
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run(module.syncStatusAuthorities, [bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('does not parse: ValueError', str(log.call_args_list))

    def test_a_scalar_status_field_in_fixed64_is_not_a_time(self):
        scalar = varint(3 << 3 | 1) + (1_700_000_200_000).to_bytes(8, 'little')
        bad = self._file('data/system/sync/status', msg(1, num(2, 5) + scalar))
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run(module.syncStatusAuthorities, [bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('does not parse: ValueError', str(log.call_args_list))

    def test_a_file_that_is_not_a_protobuf_is_logged_and_left_out(self):
        bad = self._file('data/system/sync/status', b'\x07\x01')
        bad_stats = self._file('data/system/sync/stats', b'\x0a\x09')
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run(module.syncStatusAuthorities, [bad])
            _headers, day_rows, day_source = self._run(module.syncStatistics, [bad_stats])
        self.assertEqual((rows, source, day_rows, day_source), ([], '', [], ''))
        logged = str(log.call_args_list)
        self.assertIn('data/system/sync/status does not parse: ValueError', logged)
        self.assertIn('data/system/sync/stats does not parse: ValueError', logged)


if __name__ == '__main__':
    unittest.main()
