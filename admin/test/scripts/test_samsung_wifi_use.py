"""Samsung Wi-Fi access points and networks left: rows from made-up qtables.json and RCL.json files.

Every value is invented.
"""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import samsungWifiUse  # pylint: disable=wrong-import-position

ONE = 1_700_000_000_123
TWO = ONE + 60_000
ONE_UTC = datetime(2023, 11, 14, 22, 13, 20, 123000, tzinfo=timezone.utc)
TWO_UTC = datetime(2023, 11, 14, 22, 14, 20, 123000, tzinfo=timezone.utc)


def _run(function, name, content):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding='utf-8')
        context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                  get_relative_path=lambda found: Path(found).name)
        with mock.patch.object(samsungWifiUse, 'logfunc') as log:
            _, rows, source = function.__wrapped__(context)
    return rows, source == str(path), [call.args[0] for call in log.call_args_list]


def _points(content):
    return _run(samsungWifiUse.samsungWifiAccessPoints, 'qtables.json', content)


def _left(content):
    return _run(samsungWifiUse.samsungWifiNetworksLeft, 'RCL.json', content)


class SamsungWifiUseTest(unittest.TestCase):

    def test_access_points(self):
        rows, sourced, logged = _points({
            'candidateApList': {'02:00:00:00:00:0a': {'firstAdded': ONE, 'lastAccessed': TWO},
                                '02:00:00:00:00:0D': {'firstAdded': ONE, 'lastAccessed': ONE}},
            'coreApList': {'00:00:00:00:00:0b': {'firstAdded': TWO, 'lastAccessed': TWO}},
            'probationApList': {},
            'bssidPerSsidList': {'"Made "up""WPA_PSK': [0x02000000000a, 0x0b], '"Second"NONE': [0x02000000000c],
                                 '"Third"SAE': [0x02000000000a]}})
        self.assertEqual((sourced, logged), (True, []))
        self.assertEqual(rows, [
            (TWO_UTC, ONE_UTC, 'Made "up"', 'WPA_PSK', '02:00:00:00:00:0a', 'Candidate'),
            (TWO_UTC, TWO_UTC, 'Made "up"', 'WPA_PSK', '00:00:00:00:00:0b', 'Core'),
            (TWO_UTC, ONE_UTC, 'Third', 'SAE', '02:00:00:00:00:0a', 'Candidate'),
            (ONE_UTC, ONE_UTC, '', '', '02:00:00:00:00:0d', 'Candidate'),
            ('', '', 'Second', 'NONE', '02:00:00:00:00:0c', '')])

    def test_networks_left(self):
        rows, sourced, logged = _left({'rcl_list': [
            {'network_Key': '"One"WPA_PSK', 'last_updated_time': TWO,
             'hitmap': [{'frequency': 2412, 'hit_time': ONE}, {'frequency': 5180, 'hit_time': TWO},
                        {'frequency': 5200, 'hit_time': 0}]},
            {'network_Key': 'unquoted', 'last_updated_time': ONE, 'hitmap': []}]})
        self.assertEqual((sourced, logged), (True, []))
        self.assertEqual(rows, [(ONE_UTC, 'One', 'WPA_PSK', 2412), (TWO_UTC, 'One', 'WPA_PSK', 5180),
                                (ONE_UTC, 'unquoted', '', '')])

    def test_damaged_and_unexpected_content(self):
        for run in (_points, _left):
            rows, _, logged = run('{"cut": [')
            self.assertEqual((rows, len(logged)), ([], 1))
            rows, _, logged = run([])
            self.assertEqual((rows, len(logged)), ([], 1))
            self.assertEqual(run({})[0], [])
        self.assertEqual(_points({'candidateApList': {'02:00:00:00:00:0a': None},
                                  'bssidPerSsidList': {'"A"NONE': None, '"B"NONE': ['text', -1]}})[0],
                         [('', '', 'B', 'NONE', 'text', ''), ('', '', 'B', 'NONE', '-1', ''),
                          ('', '', '', '', '02:00:00:00:00:0a', 'Candidate')])
        self.assertEqual(_left({'rcl_list': [None, {'hitmap': [None, {'hit_time': 10 ** 30}]}]})[0], [])


if __name__ == '__main__':
    unittest.main()
