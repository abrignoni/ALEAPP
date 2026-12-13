"""Samsung Wi-Fi service log: rows and calculated times from made-up iwc_dump.txt files.

Every value is invented.
"""
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import samsungWifiLog  # pylint: disable=wrong-import-position

AP = '##:##:##:##:0a:0b'
START = 'SemIWCMonitor STC(0) : SW Version : MADEUP'


def _utc(*parts):
    return datetime(*parts, tzinfo=timezone.utc)


def _line(when, text, hours=-5):
    '''A log line written at when (UTC); {ts} in the text becomes when in milliseconds.'''
    local = when + timedelta(hours=hours)
    stamp = int(when.timestamp()) * 1000
    return f'[{local:%m-%d %H:%M:%S}.000] ' + text.replace('{ts}', str(stamp)) + '\n'


def _run(function, files):
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for name, lines in files.items():
            path = Path(folder) / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(''.join(lines), encoding='utf-8')
            paths.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=lambda found: found)
        _, rows, source = function.__wrapped__(context)
    return rows, sorted(source.split('\n')) == sorted(paths)


def _log(lines, name='iwc/iwc_dump.txt'):
    return _run(samsungWifiLog.samsungWifiConnectionLog, {name: lines})[0]


def _chosen(lines):
    return _run(samsungWifiLog.samsungWifiNetworksChosen, {'iwc/iwc_dump.txt': lines})[0]


class SamsungWifiLogTest(unittest.TestCase):

    def test_connection_log(self):
        when = _utc(2023, 3, 1, 12, 0, 0)
        rows = _log([
            _line(when, START),
            _line(when, f'Connecting event, timestamp ={{ts}}: , new AP:{AP}'),
            _line(when, f'SNS state, true, timestamp ={{ts}}: , edgeflag = true, NEW AP:{AP}'),
            _line(when, f'Network connected event(intermediate), timestamp ={{ts}}: , New AP:{AP}, SS:false'),
            _line(when, 'Network disconnected event(intermediate), timestamp ={ts}: , RSSI=-71'),
            _line(when, 'Foreground package,:  com.example.app(10001)'),
            _line(when, f'Auto Disconnection Event, timestamp = {{ts}}: , RSSI=-71, Old AP={AP}'),
            'a line with no time of its own\n',
            _line(when, 'Mobile Data Off, timestamp =: {ts}, edgeflag = false')])
        self.assertEqual(rows, [
            (when, 'Connecting', AP, '', '', ''), (when, 'Connected', AP, '', '', ''),
            (when, 'Disconnected', '', '', -71, 'com.example.app'),
            (when, 'Auto Disconnection', AP, '', -71, ''), (when, 'Mobile Data Off', '', '', '', '')])

    def test_wifi_off_shapes(self):
        when = _utc(2023, 3, 1, 12, 0, 0)
        rows = _log([
            _line(when, 'WIFI OFF event, timestamp ={ts}: , edgeflag = false, old AP=null, PN = null'),
            _line(when, f'WIFI OFF event, timestamp ={{ts}}: , edgeflag = false, old AP={AP}, PN = '),
            _line(when, f'WIFI OFF event, timestamp = {{ts}}: , edgeflag = true, old AP={AP}, PN: com.example.one'),
            _line(when, f'WIFI OFF event, timestamp ={{ts}}: , PN: com.example.two, old AP={AP}'),
            _line(when, f'WIFI OFF event, timestamp ={{ts}}: , Airplain mode, old AP={AP}')])
        self.assertEqual([row[1:4] for row in rows], [
            ('Wi-Fi Off', '', ''), ('Wi-Fi Off', AP, ''), ('Wi-Fi Off', AP, 'com.example.one'),
            ('Wi-Fi Off', AP, 'com.example.two'), ('Wi-Fi Off (airplane mode)', AP, '')])

    def test_older_file_first_and_a_copy_given_once(self):
        first, second = _utc(2023, 3, 1, 12, 0, 0), _utc(2023, 3, 2, 12, 0, 0)
        event = f'Connecting event, timestamp ={{ts}}: , new AP:{AP}'
        rows, sourced = _run(samsungWifiLog.samsungWifiConnectionLog, {
            'a/iwc_dump.txt': [_line(second, event)], 'a/iwc_dump_old.txt': [_line(first, event)],
            'b/iwc_dump.txt': [_line(second, event)]})
        self.assertEqual(([row[0] for row in rows], sourced), ([first, second], True))

    def test_calculated_time_takes_the_year_from_the_lines_around_it(self):
        before, asked, after = _utc(2022, 12, 31, 20, 0, 0), _utc(2023, 1, 1, 3, 0, 0), _utc(2023, 1, 2, 9, 0, 0)
        event = f'Connecting event, timestamp ={{ts}}: , new AP:{AP}'
        rows = _chosen([
            _line(before, START), _line(before, event),
            _line(asked, 'setConnectionAttemptInfo: nid=-1 byUser=true configKey="Made "up""WPA_PSK '
                         'callingUid=1000(com.android.settings) cNid=-1'),
            _line(after, event)])
        self.assertEqual(rows, [(asked, '12-31 22:00:00.000', 'Connection Requested', 'Made "up"', 'WPA_PSK',
                                 'true', 'com.android.settings', -1)])

    def test_no_calculated_time_when_the_lines_around_it_do_not_settle_it(self):
        event = f'Connecting event, timestamp ={{ts}}: , new AP:{AP}'
        asked = 'EVENT_CONNECT_NETWORK_START: , nid: 3, uid: 1000, pName: com.android.settings, current network'
        first, middle, last = _utc(2023, 3, 1, 12, 0, 0), _utc(2023, 3, 2, 12, 0, 0), _utc(2023, 3, 3, 12, 0, 0)
        for lines in (
                [_line(first, event), _line(middle, START), _line(middle, asked)],
                [_line(first, event), '\0' * 40 + _line(middle, START), _line(middle, asked)],
                [_line(first, event), _line(middle, asked), _line(last, event, hours=-4)],
                [_line(first, event), _line(middle, asked), _line(_utc(2025, 3, 3, 12, 0, 0), event)]):
            rows = _chosen(lines)
            self.assertEqual([(row[0], row[2], row[7]) for row in rows], [('', 'Connection Requested', 3)])

    def test_removals(self):
        when = _utc(2023, 3, 1, 12, 0, 0)
        rows = _chosen([
            _line(when, 'Connecting event, timestamp ={ts}: , new AP:null'),
            _line(when, 'EVENT_REMOVE_NETWORK_START: , nid: 3, uid: 1000, pName: com.android.settings'),
            _line(when, 'EVENT_REMOVE_NETWORK_START: getWifiConfiguration() failed'),
            _line(when, 'CHANGE_REASON_REMOVED: , nid: 4, pName: com.example.app ConfigKey: "Made up"SAE')])
        self.assertEqual([(row[0], *row[2:]) for row in rows], [
            (when, 'Removal Requested', '', '', '', 'com.android.settings', 3),
            (when, 'Network Removed', 'Made up', 'SAE', '', '', 4)])


if __name__ == '__main__':
    unittest.main()
