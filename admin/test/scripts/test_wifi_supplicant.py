"""wifiSupplicant reads wpa_supplicant.conf and p2p_supplicant.conf.

The files are built here with the keys and layout of the public images' files and invented values. The cases are
the path patterns (with a decoy), global settings, a line with no '=', a blob block, two network blocks, an
unterminated cred block (logged once), a file time recorded in UTC and one with no zone, the same file passed twice
(read once), identical files under different paths (each read), a
trailing comment after a closing brace, and a listed file that cannot be read (logged by error
type and skipped).
"""
import datetime
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import wifiSupplicant as module

CONF = '\n'.join((
    'ctrl_interface=wlan0',
    'update_config=1',
    '# comment',
    'network={',
    '\tssid="Home Net"',
    '\tpsk="passphrase1"',
    '\tkey_mgmt=WPA-PSK',
    '\tpriority=3',
    '\tdisabled=1',
    '\tid_str="x"',
    '}',
    'network={',
    '\tssid=486f6d65',
    '\tmode=2',
    '}',
    'blob-base64-cert={',
    'QUJD',
    'REVG',
    '}',
    'lone_line',
    'cred={',
    '\trealm="example.com"',
)) + '\n'
P2P = 'device_name=Phone\np2p_device_persistent_mac_addr=02:00:00:00:00:01\n'
WHEN = datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=datetime.timezone.utc)
READING = '2023-11-14 23:13:20'


class WifiSupplicantTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.wpa = self._file('data/vendor/wifi/wpa/wpa_supplicant.conf', CONF)
        self.p2p = self._file('data/vendor/wifi/wpa/p2p_supplicant.conf', P2P)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return str(path)

    def _run(self, paths):
        infos = {self.wpa: SimpleNamespace(times=SimpleNamespace(modified=1_700_000_000)),
                 self.p2p: SimpleNamespace(times=SimpleNamespace(modified=None, modified_no_zone=READING))}
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix(),
                                  get_seeker=lambda: SimpleNamespace(file_infos=infos))
        return module.wifiSupplicantConfig.__wrapped__(context)

    def test_the_patterns(self):
        patterns = module.__artifacts_v2__['wifiSupplicantConfig']['paths']
        for wanted in ('x/data/vendor/wifi/wpa/wpa_supplicant.conf', 'x/data/vendor/wifi/wpa/p2p_supplicant.conf'):
            self.assertTrue(any(fnmatch.fnmatch(wanted, p) for p in patterns), wanted)
        self.assertFalse(any(fnmatch.fnmatch('x/data/vendor/wifi/wpa/wpa_supplicant.conf.bak', p) for p in patterns))
        self.assertFalse(any(fnmatch.fnmatch('x/data/media/0/backup/vendor/wifi/wpa/wpa_supplicant.conf', p)
                             for p in patterns))

    def test_rows(self):
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, source = self._run([self.wpa, self.wpa, self.p2p])
        self.assertEqual(headers, (('File Time (modified, UTC)', 'datetime'),
                                   'File Time (modified, no zone, as recorded)', 'Configuration File', 'Block',
                                   'Key', 'Value (as stored)', 'Line'))
        wpa = (WHEN, '', 'wpa_supplicant.conf')
        first, second, cred = 'network (line 4)', 'network (line 12)', 'cred (line 21) (unterminated)'
        self.assertEqual(rows, [
            wpa + ('', 'ctrl_interface', 'wlan0', 1),
            wpa + ('', 'update_config', '1', 2),
            wpa + (first, 'ssid', '"Home Net"', 5),
            wpa + (first, 'psk', '"passphrase1"', 6),
            wpa + (first, 'key_mgmt', 'WPA-PSK', 7),
            wpa + (first, 'priority', '3', 8),
            wpa + (first, 'disabled', '1', 9),
            wpa + (first, 'id_str', '"x"', 10),
            wpa + (second, 'ssid', '486f6d65', 13),
            wpa + (second, 'mode', '2', 14),
            wpa + ('', 'blob-base64-cert', 'QUJDREVG', 16),
            wpa + ('', '', 'lone_line', 20),
            wpa + (cred, 'realm', '"example.com"', 22),
            ('', READING, 'p2p_supplicant.conf', '', 'device_name', 'Phone', 1),
            ('', READING, 'p2p_supplicant.conf', '', 'p2p_device_persistent_mac_addr', '02:00:00:00:00:01', 2)])
        self.assertEqual(source.split('\n'), [self.wpa, self.p2p])
        logged = [str(call) for call in log.call_args_list]
        self.assertEqual(len(logged), 1)
        self.assertIn('data/vendor/wifi/wpa/wpa_supplicant.conf: cred (line 21) not closed', logged[0])

    def test_a_line_separator_inside_a_value_and_an_opener_with_no_body_after_it(self):
        self.assertEqual(module.parse('network={\n\tssid="a\u2028b"\n}\n'),
                         [(2, 'network (line 1)', 'ssid', '"a\u2028b"')])
        self.assertEqual(module.parse('x=1\nnetwork={\n# only a comment\n'),
                         [(1, '', 'x', '1'), (2, 'network (line 2) (unterminated)', '', '')])
        path = self._file('cut/data/vendor/wifi/wpa/wpa_supplicant.conf', 'network={\n')
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run([path])
        self.assertEqual((len(rows), source), (1, path))
        self.assertIn('network (line 1) not closed', str(log.call_args_list))

    def test_a_trailing_comment_does_not_hide_a_delimiter(self):
        text = '\n'.join(('network={ # first', '\tssid="a # b"', '} # saved network', 'priority=2 # x'))
        self.assertEqual(module.parse(text), [(2, 'network (line 1)', 'ssid', '"a # b"'), (4, '', 'priority', '2')])

    def test_identical_files_under_different_paths_are_each_read(self):
        legacy = self._file('data/misc/wifi/wpa_supplicant.conf', CONF)
        _headers, rows, source = self._run([self.wpa, legacy])
        self.assertEqual(sorted(source.split('\n')), sorted([legacy, self.wpa]))
        self.assertEqual(len(rows), 26)

    def test_a_file_that_cannot_be_read_is_logged_by_error_type(self):
        missing = str(self.root / 'data/misc/wifi/wpa_supplicant.conf')
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run([missing, self.p2p])
        self.assertEqual([row[4] for row in rows], ['device_name', 'p2p_device_persistent_mac_addr'])
        self.assertEqual(source, self.p2p)
        self.assertIn('data/misc/wifi/wpa_supplicant.conf not read: FileNotFoundError', str(log.call_args_list))


if __name__ == '__main__':
    unittest.main()
