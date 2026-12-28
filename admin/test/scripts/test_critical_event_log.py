"""Critical Event Log: rows from made-up critical_event_log.pb files.

The messages are built with the field numbers of Android's critical_event_log.proto.
Every value is invented.
"""
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import criticalEventLog  # pylint: disable=wrong-import-position

WALL = 1_700_000_000_123
WALL_UTC = datetime(2023, 11, 14, 22, 13, 20, 123000, tzinfo=timezone.utc)


def _varint(value):
    value &= (1 << 64) - 1
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        out.append(byte | (0x80 if value else 0))
        if not value:
            return bytes(out)


def _number(field, value):
    return _varint(field << 3) + _varint(value)


def _bytes(field, value):
    value = value.encode() if isinstance(value, str) else value
    return _varint(field << 3 | 2) + _varint(len(value)) + value


def _log(*events):
    return b''.join(_bytes(1, event) for event in events)


def _run(data):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / 'data' / 'misc' / 'critical-events' / 'critical_event_log.pb'
        path.parent.mkdir(parents=True)
        path.write_bytes(data)
        context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                  get_relative_path=lambda found: Path(found).name)
        with mock.patch.object(criticalEventLog, 'logfunc') as log:
            headers, rows, source = criticalEventLog.critical_event_log.__wrapped__(context)
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    assert source == str(path)
    return [dict(zip(names, row)) for row in rows], [call.args[0] for call in log.call_args_list]


class CriticalEventLogTest(unittest.TestCase):

    def test_anr_and_java_crash(self):
        anr = _bytes(1, 'made-up subject') + _bytes(2, 'com.example.one') + _number(3, 4321) \
            + _number(4, 10123) + _number(5, 1)
        crash = _bytes(1, 'java.lang.Example') + _bytes(2, 'system_server') + _number(3, -1) \
            + _number(4, -1) + _number(5, 3)
        rows, logged = _run(_log(_number(1, WALL) + _bytes(4, anr), _number(1, WALL) + _bytes(5, crash)))
        self.assertEqual(logged, [])
        self.assertEqual(rows[0], {
            'Timestamp': WALL_UTC, 'Uptime (ms)': '', 'Event': 'anr', 'Process': 'com.example.one',
            'Detail': 'made-up subject', 'UID': 10123, 'PID': 4321, 'Process Class': 'DATA_APP',
            'Additional Fields': '', 'Log Position': 1})
        self.assertEqual((rows[1]['Event'], rows[1]['Detail'], rows[1]['UID'], rows[1]['PID'],
                          rows[1]['Process Class'], rows[1]['Log Position']),
                         ('java_crash', 'java.lang.Example', -1, -1, 'SYSTEM_SERVER', 2))

    def test_native_crash_has_its_own_field_numbers(self):
        crash = _bytes(1, 'com.example.two') + _number(2, 77) + _number(3, 10200) + _number(4, 2)
        rows, _ = _run(_log(_number(1, WALL) + _bytes(6, crash)))
        self.assertEqual((rows[0]['Event'], rows[0]['Process'], rows[0]['PID'], rows[0]['UID'],
                          rows[0]['Process Class'], rows[0]['Detail']),
                         ('native_crash', 'com.example.two', 77, 10200, 'SYSTEM_APP', ''))

    def test_uptime_is_never_shown_as_a_date(self):
        rows, _ = _run(_log(_number(1, WALL) + _bytes(8, b''),
                            _number(1, 24_760) + _bytes(8, b''),
                            _number(1, 25_723) + _bytes(7, _number(1, 1))))
        self.assertEqual([(row['Timestamp'], row['Uptime (ms)'], row['Event'], row['Additional Fields'])
                          for row in rows],
                         [(WALL_UTC, '', 'install_packages', ''),
                          ('', 24_760, 'install_packages', ''),
                          ('', 25_723, 'system_server_started', 'start_count: 1')])

    def test_events_without_tested_rows(self):
        rows, _ = _run(_log(_number(1, WALL) + _bytes(2, _bytes(1, 'made-up') + _bytes(2, 'a-uuid')),
                            _number(1, WALL) + _bytes(3, _bytes(1, 'half')),
                            _number(1, WALL) + _bytes(9, _number(1, 10300)),
                            _number(1, WALL) + _bytes(12, b'')))
        self.assertEqual([(row['Event'], row['Detail'], row['UID'], row['Additional Fields'])
                          for row in rows],
                         [('watchdog', 'made-up', '', 'uuid: a-uuid'), ('half_watchdog', 'half', '', ''),
                          ('excessive_binder_calls', '', 10300, ''),
                          ('field 12 (not in the proto read)', '', '', '')])

    def test_one_damaged_entry_keeps_the_rest(self):
        rows, logged = _run(_log(_number(1, WALL) + _bytes(8, b''), _number(1, WALL) + b'\x22\x7f\x01',
                                 _number(1, WALL) + _bytes(7, b'')))
        self.assertEqual([row['Log Position'] for row in rows], [1, 3])
        self.assertEqual(len(logged), 1)
        self.assertIn('entry 2', logged[0])

    def test_entry_ending_in_a_cut_off_fixed_width_field_keeps_the_rest(self):
        for cut_off in (b'\x55\x01', b'\x51\x01'):  # fixed32 and fixed64, one byte of each
            with self.subTest(cut_off=cut_off):
                rows, logged = _run(_log(_number(1, WALL) + _bytes(8, b''), cut_off,
                                         _number(1, WALL) + _bytes(7, b'')))
                self.assertEqual([row['Log Position'] for row in rows], [1, 3])
                self.assertEqual(len(logged), 1)
                self.assertIn('entry 2', logged[0])

    def test_unreadable_and_empty_files(self):
        rows, logged = _run(_log(_number(1, WALL) + _bytes(8, b''))[:-3])
        self.assertEqual(rows, [])
        self.assertEqual(len(logged), 1)
        self.assertEqual(_run(b''), ([], []))


if __name__ == '__main__':
    unittest.main()
