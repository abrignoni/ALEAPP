# pylint: disable=protected-access,no-member
"""Stored usagestats times are offsets from the file's begin time, added with their sign.

Synthetic stores only. Each reader (XML, version 1 protobuf, version 2 protobuf) gets the same
cases: a positive offset, a small negative offset (a time shortly before the begin time), minus
the begin time (Android 10's form of a time never set) and a value below that.
"""
import datetime
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import usagestats as parser
import scripts.artifacts.usagestats_pb.usagestatsservice_pb2 as v1
import scripts.artifacts.usagestats_pb.usagestatsservice_v2_pb2 as v2

BEGIN = 1700000000000  # 2023-11-14 22:13:20 UTC
CASES = {  # package: (stored offset, expected rendered time or '')
    'com.example.positive': (5000, datetime.datetime(2023, 11, 14, 22, 13, 25)),
    'com.example.small': (-1187, datetime.datetime(2023, 11, 14, 22, 13, 18)),
    'com.example.unset': (-BEGIN, ''),
    'com.example.below': (-BEGIN - 3796, ''),
}
CONFIG_OFFSET, CONFIG_TIME = -1, datetime.datetime(2023, 11, 14, 22, 13, 19)


def _utc(value):
    return value.replace(tzinfo=datetime.timezone.utc) if value else ''


class IntervalTimeTest(unittest.TestCase):
    def test_helper(self):
        self.assertEqual(parser._interval_time(5000, BEGIN), BEGIN + 5000)
        self.assertEqual(parser._interval_time(-1187, BEGIN), BEGIN - 1187)
        self.assertEqual(parser._interval_time('-1187', BEGIN), BEGIN - 1187)
        self.assertEqual(parser._interval_time(-BEGIN, BEGIN), '')
        self.assertEqual(parser._interval_time(-BEGIN - 1, BEGIN), '')
        self.assertEqual(parser._interval_time('', BEGIN), '')
        self.assertEqual(parser._interval_time(None, BEGIN), '')


class ReaderTimeTest(unittest.TestCase):
    def _run(self, folder, version):
        with patch.object(parser, 'logfunc'):
            return parser.process_usagestats(str(folder), 0, version)

    def _check(self, rows, field_index=1):
        by_kind = {}
        for row in rows:
            by_kind.setdefault(row[2], []).append(row)
        packages = {row[11]: row for row in by_kind['packages']}
        events = {row[11]: row for row in by_kind['event-log']}
        for name, (_, expected) in CASES.items():
            self.assertEqual(packages[name][field_index], _utc(expected), ('packages', name))
            self.assertEqual(events[name][1], _utc(expected), ('event-log', name))
        self.assertEqual([row[1] for row in by_kind['configurations']], [_utc(CONFIG_TIME)])

    def test_xml(self):
        packages = ''.join(
            f'<package package="{name}" lastTimeActive="{offset}" timeActive="0" '
            f'lastTimeVisible="{offset}" />' for name, (offset, _) in CASES.items())
        events = ''.join(
            f'<event package="{name}" time="{offset}" type="1" />'
            for name, (offset, _) in CASES.items())
        xml = (f'<usagestats version="1" endTime="1000"><packages>{packages}</packages>'
               f'<configurations><config lastTimeActive="{CONFIG_OFFSET}" timeActive="0" />'
               f'</configurations><event-log>{events}</event-log></usagestats>')
        with tempfile.TemporaryDirectory() as directory:
            daily = pathlib.Path(directory) / 'daily'
            daily.mkdir()
            (daily / str(BEGIN)).write_text(xml)
            rows = self._run(directory, 1)
        self._check(rows)
        self._check(rows, field_index=7)  # Last Time Visible

    def test_protobuf_v1(self):
        stats = v1.IntervalStatsProto()
        stats.stringpool.strings.extend(CASES)
        for index, (offset, _) in enumerate(CASES.values(), start=1):
            package = stats.packages.add(package_index=index, last_time_active_ms=offset)
            package.last_time_visible_ms = offset
            stats.event_log.add(package_index=index, time_ms=offset, type=1)
        stats.configurations.add(last_time_active_ms=CONFIG_OFFSET)
        with tempfile.TemporaryDirectory() as directory:
            daily = pathlib.Path(directory) / 'daily'
            daily.mkdir()
            (daily / str(BEGIN)).write_bytes(stats.SerializeToString())
            rows = self._run(directory, 1)
        self._check(rows)
        self._check(rows, field_index=7)

    def test_protobuf_v2(self):
        mappings = v2.ObfuscatedPackagesProto()
        stats = v2.IntervalStatsObfuscatedProto()
        for token, (name, (offset, _)) in enumerate(CASES.items(), start=1):
            mappings.packages_map.add(package_token=token, strings=[name])
            package = stats.packages.add(package_token=token, last_time_active_ms=offset)
            package.last_time_visible_ms = offset
            stats.event_log.add(package_token=token, time_ms=offset, type=1)
        stats.configurations.add(last_time_active_ms=CONFIG_OFFSET)
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            (root / 'mappings').write_bytes(mappings.SerializeToString())
            (root / 'daily').mkdir()
            (root / 'daily' / str(BEGIN)).write_bytes(stats.SerializeToString())
            rows = self._run(directory, 2)
        self._check(rows)
        self._check(rows, field_index=7)


if __name__ == '__main__':
    unittest.main()
