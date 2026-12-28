"""Android sync status and events from synthetic protobuf records and sibling XML."""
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


RECORD_A = b''.join((
    num(2, 5), num(3, 1_700_000_000_000), num(4, 3), num(5, 1_700_000_100_000), msg(7, 'io-error'),
    num(8, 1_700_000_050_000), num(9, 1),
    msg(12, num(1, 1_700_000_000_000) + msg(2, 'success Source=USER Elapsed=3s')),
    msg(12, num(1, 1_700_000_100_000) + msg(2, 'io-error Source=OTHER Elapsed=1s')),
    msg(14, num(1, 4000) + num(2, 3)),
    num(30, 7)))
RECORD_B = num(2, 99) + num(6, -1)
STATUS = msg(1, RECORD_A) + msg(1, RECORD_B) + num(2, 1)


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
        return status, accounts

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return function.__wrapped__(context)

    def test_the_patterns(self):
        self.assertNotIn('syncStatistics', module.__artifacts_v2__)
        for name in ('syncStatusAuthorities', 'syncEvents'):
            patterns = module.__artifacts_v2__[name]['paths']
            for leaf in ('status', 'accounts.xml'):
                self.assertTrue(any(fnmatch.fnmatch(f'x/data/system/sync/{leaf}', p) for p in patterns))
            for leaf in ('status.bin', 'stats', 'stats.bin'):
                self.assertFalse(any(fnmatch.fnmatch(f'x/data/system/sync/{leaf}', p) for p in patterns))
        self.assertEqual(module.__artifacts_v2__['syncStatusAuthorities']['output_types'], ['html', 'tsv', 'lava'])

    def test_status_rows(self):
        status, accounts = self._tree()
        headers, rows, source = self._run(module.syncStatusAuthorities, [status, status, accounts])
        self.assertEqual(headers[0], ('Last Success Time', 'datetime'))
        self.assertEqual(len(headers), 12)
        self.assertEqual(rows, [
            (stamp(2023, 11, 14, 22, 13, 20), stamp(2023, 11, 14, 22, 15), stamp(2023, 11, 14, 22, 14, 10),
             '0', 'user@example.com', 'com.example', 'com.example.provider', 5, 'USER', 'OTHER', 'io-error', 'true'),
            ('', '', '', '', '', '', '', 99, '', '', '', 'false')])
        self.assertEqual(source.splitlines(), [status, accounts])

    def test_event_rows(self):
        status, accounts = self._tree()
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
        self.assertEqual([row[3:7] for row in rows], [('', '', '', '')] * 2)
        self.assertEqual(source, status)
        self.assertIn('no accounts.xml beside a/data/system/sync/status', str(log.call_args_list))

    def test_sync_folder_at_the_partition_root(self):
        status = self._file('system/sync/status', STATUS)
        accounts = self._file('system/sync/accounts.xml', ACCOUNTS)
        decoy = self._file('filesystem/sync/status', STATUS)
        for artifact in (module.syncStatusAuthorities, module.syncEvents):
            _, rows, sources = self._run(artifact, [status, accounts, decoy])
            self.assertEqual(len(rows), 2)
            self.assertEqual(sources.splitlines(), [status, accounts])

    def test_first_source_before_request_extras(self):
        text = 'success Source=USER Elapsed=3s Reason=Periodic Extras=[note=some Source=LOCAL ]'
        event = num(1, 1_700_000_000_000) + msg(2, text)
        status = self._file('data/system/sync/status', msg(1, num(2, 5) + msg(12, event)))
        _, rows, _ = self._run(module.syncEvents, [status])
        self.assertEqual(rows[0][6:], ('success', 'USER', text))

    def test_identical_status_in_two_stores_uses_both_sibling_files(self):
        status, accounts = self._tree()
        second = self._file('second/data/system/sync/status', STATUS)
        xml = self._file('second/data/system/sync/accounts.xml', ACCOUNTS.replace('user@', 'second@'))
        for artifact, column in ((module.syncStatusAuthorities, 4), (module.syncEvents, 2)):
            _, rows, paths = self._run(artifact, [status, accounts, second, xml])
            self.assertEqual(len(rows), 4)
            self.assertEqual([rows[i][column] for i in (0, 2)], ['user@example.com', 'second@example.com'])
            self.assertEqual(paths.splitlines(), [status, accounts, second, xml])

    def test_mirror_only_and_empty_store(self):
        status = self._file('data_mirror/system/sync/status', STATUS)
        empty = self._file('empty/system/sync/status', b'')
        _, rows, paths = self._run(module.syncStatusAuthorities, [status, empty])
        self.assertEqual(len(rows), 2)
        self.assertEqual(paths, status)

    def test_a_bad_event_does_not_supply_a_time_or_hide_a_second_store(self):
        good, accounts = self._tree()
        bad_time = b'\x09' + (1_700_000_000_000).to_bytes(8, 'little')
        overflow = b'\x08' + b'\x85' + b'\x80' * 8 + b'\x02'
        for value in (bad_time, overflow):
            bad = self._file('bad/system/sync/status', msg(1, msg(12, value + msg(2, 'success Source=USER'))))
            with mock.patch.object(module, 'logfunc') as log:
                _, rows, sources = self._run(module.syncEvents, [bad, good, accounts])
            self.assertEqual(len(rows), 2)
            self.assertEqual(sources.splitlines(), [good, accounts])
            self.assertIn('bad/system/sync/status does not parse', str(log.call_args_list))

    def test_a_bad_read_is_logged_and_other_stores_survive(self):
        good, accounts = self._tree()
        missing = str(self.root / 'missing/system/sync/status')
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, sources = self._run(module.syncStatusAuthorities, [missing, good, accounts])
        self.assertEqual(len(rows), 2)
        self.assertEqual(sources.splitlines(), [good, accounts])
        self.assertIn('missing/system/sync/status not read: FileNotFoundError', str(log.call_args_list))


if __name__ == '__main__':
    unittest.main()
