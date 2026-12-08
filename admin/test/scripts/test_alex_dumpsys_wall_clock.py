"""Zone-less dumpsys times stay text, as dumped, in the ALEX readers."""
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import alex_live_data  # pylint: disable=wrong-import-position

DUMPSYS = """DUMP OF SERVICE usagestats:
 time="2026-11-25 01:15:37" type=DEVICE_SHUTDOWN package=android flags=0x0
 time="٢٠٢٦-١١-٢٥ ٠١:١٦:٠٢" type=ACTIVITY_RESUMED package=com.example.app class=Main
 In-memory yearly stats
  package=com.example.app totalTimeUsed="00:05" lastTimeUsed="1969-12-31 19:00:00" lastTimeComponentUsed="2026-11-25 20:34:45" appLaunchCount=2
--------- 0.001s was the duration of dumpsys usagestats, ending at: 2026-11-25 20:37:02
DUMP OF SERVICE wifi:
Configured networks
 ID: 0 SSID: "TestNet" BSSID: null HIDDEN: false
  lastConnected: 2026-11-25T20:34:51.588
  allowAutojoin=true
WifiConfigManager
--------- 0.001s was the duration of dumpsys wifi, ending at: 2026-11-25 20:37:02
"""


class AlexDumpsysWallClockTest(unittest.TestCase):
    def run_artifact(self, function):
        with tempfile.TemporaryDirectory() as directory:
            path = pathlib.Path(directory) / 'extra' / 'dumpsys_1795657022.txt'
            path.parent.mkdir()
            path.write_text(DUMPSYS, encoding='utf-8')
            context = SimpleNamespace(get_files_found=lambda: [str(path)])
            with patch('scripts.artifacts.alex_live_data.logfunc'):
                return function.__wrapped__(context)

    def test_usagestats_event_times_are_text_as_dumped(self):
        headers, rows, _ = self.run_artifact(alex_live_data.alex_live_usagestats_events)
        self.assertEqual(headers[0], 'Time')
        self.assertEqual([row[0] for row in rows], ['2026-11-25 01:15:37', '2026-11-25 01:16:02'])

    def test_usagestats_yearly_times_are_text_as_dumped(self):
        headers, rows, _ = self.run_artifact(alex_live_data.alex_live_usagestats_yearly)
        self.assertTrue(all(isinstance(header, str) for header in headers))
        self.assertEqual(rows, [('com.example.app', '00:05', '1969-12-31 19:00:00',
                                 '2026-11-25 20:34:45', '2')])

    def test_wifi_last_connected_is_text_with_fraction(self):
        headers, rows, _ = self.run_artifact(alex_live_data.alex_live_wifi_conf_net)
        self.assertEqual(headers[2], 'Last Connected')
        self.assertEqual(rows[0][2], '2026-11-25T20:34:51.588')


if __name__ == '__main__':
    unittest.main()
