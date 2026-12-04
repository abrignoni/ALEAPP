"""honorLogServiceEvents reads the HiView eventinfo files under log/LogService and log/UserViewer.

The files are synthetic, written here, so no value comes from an extraction. The cases are a loose
eventinfo file with a header line, the same line again inside a zip and a nested zip (one row with
Copies 2), the time zone from a persistent_properties store, no time zone (UTC left empty), the
per-id summary, and a file that starts like a zip and is not one (logged and skipped).
"""
import fnmatch
import io
import json
import pathlib
import shutil
import tempfile
import unittest
import zipfile
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import honorLogServiceEvents as module

HEADER = json.dumps({'Base': 1, 'LogVersion': '2'})
FIRST = json.dumps({'Eventid': 901, 'HappenTime': '20231114231320', 'Ms': 5, 'PKG': 'com.example.app',
                    'PNAMEID': 'p', 'PVERSIONID': 'v', 'EXTRA': {'a': 1}})
SECOND = json.dumps({'Eventid': 902, 'HappenTime': '20231115080000', 'Ms': 0, 'APP': 'com.example.other'})


def _field(number, payload):
    return bytes([number << 3 | 2, len(payload)]) + payload


def properties(zone):
    record = _field(1, b'persist.sys.timezone') + _field(2, zone.encode())
    return _field(1, record)


def zipped(name, data):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w') as archive:
        archive.writestr(name, data)
    return buffer.getvalue()


class HonorLogServiceEventsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode('utf-8'))
        return str(path)

    def _run(self, func, paths):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return func.__wrapped__(context)

    def test_the_patterns(self):
        for name in ('honorHiViewEvents', 'honorHiViewEventSummary'):
            patterns = module.__artifacts_v2__[name]['paths']
            for path in ('x/data/log/LogService/1/eventinfo_1.log', 'x/data/log/UserViewer/old.zip'):
                self.assertTrue(any(fnmatch.fnmatch(path, p) for p in patterns), (name, path))
            self.assertFalse(any(fnmatch.fnmatch('x/data/log/LogServiceBackup/eventinfo_1.log', p)
                                 for p in patterns), name)

    def _files(self, zone='Europe/Rome'):
        paths = [self._file('data/log/LogService/1/eventinfo_1.log', '\n'.join((HEADER, FIRST))),
                 self._file('data/log/UserViewer/old.zip',
                            zipped('inner.zip', zipped('eventinfo_2.log', '\n'.join((FIRST, SECOND)))))]
        if zone:
            paths.append(self._file('data/property/persistent_properties', properties(zone)))
        return paths

    def test_events_are_one_row_per_distinct_line_with_the_zone_applied(self):
        paths = self._files()
        headers, rows, source = self._run(module.honorHiViewEvents, paths)

        self.assertEqual(headers[0], ('Happen Time (UTC)', 'datetime'))
        self.assertEqual(len(rows), 2)
        first, second = rows
        self.assertEqual(str(first[0])[:23], '2023-11-14 22:13:20.005')
        self.assertEqual(first[1:9], ('2023-11-14 23:13:20.005', 'Europe/Rome', '901', 'com.example.app', 'PKG',
                                      'p', 'v', 'EXTRA={"a": 1}'))
        self.assertEqual(first[9:], (2, 'data/log/LogService/1/eventinfo_1.log'))
        self.assertEqual(second[3:6], ('902', 'com.example.other', 'APP'))
        self.assertEqual(second[10], 'data/log/UserViewer/old.zip!/inner.zip!/eventinfo_2.log')
        self.assertEqual(source.split('\n'), paths[:2])

    def test_without_a_zone_the_utc_time_is_left_empty(self):
        _, rows, _ = self._run(module.honorHiViewEvents, self._files(zone=None))
        self.assertEqual([(row[0], row[2]) for row in rows], [('', ''), ('', '')])
        self.assertEqual(rows[0][1], '2023-11-14 23:13:20.005')

    def test_summary_lists_the_fields_and_packages_of_each_id(self):
        headers, rows, _ = self._run(module.honorHiViewEventSummary, self._files())
        self.assertEqual(headers[0], ('First (UTC)', 'datetime'))
        by_id = {row[4]: row for row in rows}
        self.assertEqual(by_id['901'][2:], ('2023-11-14 23:13:20.005', '2023-11-14 23:13:20.005', '901', 1,
                                            'EXTRA, Eventid, HappenTime, Ms, PKG, PNAMEID, PVERSIONID',
                                            'com.example.app'))
        self.assertEqual(by_id['902'][5], 1)

    def test_a_file_that_is_not_a_readable_zip_is_logged_and_skipped(self):
        bad = self._file('data/log/LogService/broken.zip', b'PK\x03\x04 not a zip')
        paths = self._files() + [bad]
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(module.honorHiViewEvents, paths)
        self.assertEqual(len(rows), 2)
        self.assertNotIn(bad, source.split('\n'))
        self.assertEqual(sum('not read' in str(call) for call in log.call_args_list), 1)


if __name__ == '__main__':
    unittest.main()
