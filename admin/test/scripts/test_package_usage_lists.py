"""packageUsageLists reads package-usage.list, package-dcl.list and diskstats_cache.json.

The files take the line forms and keys of the public images' files, with invented values. The cases are the
path patterns (with a decoy), a version 1 usage file (a 0 time left out, a line with the wrong number of times
read by position), a file listed twice (read once), a dynamic code loading file with two loaders, an escaped
path, a second Android user's record and a malformed line, disk stats arrays of unequal length, a U+2028 inside a package name
(kept whole) and a size field that is not a list (logged, the next file still read), and files
without the version 1 header, with a wrong header or that are not JSON (logged by error type, left out of the
source paths).
"""
import datetime
import fnmatch
import json
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import packageUsageLists as module

UTC = datetime.timezone.utc
WHEN = datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC)


class PackageUsageListsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return str(path)

    def _run(self, func, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            return func.__wrapped__(context), str(log.call_args_list)

    def test_the_patterns(self):
        for name, file_name in (('packageUsage', 'package-usage.list'), ('packageDynamicCode', 'package-dcl.list'),
                                ('packageDiskStats', 'diskstats_cache.json')):
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(f'x/data/system/{file_name}', p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(f'x/data/system/{file_name}.bak', p) for p in patterns), name)
        self.assertEqual(module.__artifacts_v2__['packageDynamicCode']['output_types'], ['html', 'tsv', 'lava'])

    def test_package_usage_rows_with_a_file_listed_twice_read_once(self):
        path = self._file('data/system/package-usage.list',
                          'PACKAGE_USAGE__VERSION_1\n'
                          'com.example.one 1700000000000 0 0 0 0 0 0 5000\n'
                          'com.example.two 1000 x\n')
        (headers, rows, source), logged = self._run(module.packageUsage, [path, path])
        self.assertEqual(headers[0], ('Last Use', 'datetime'))
        self.assertEqual(rows, [(WHEN, 'com.example.one', 'activity', 0),
                                (datetime.datetime(1970, 1, 1, 0, 0, 5, tzinfo=UTC), 'com.example.one',
                                 'instrumentation', 7),
                                (datetime.datetime(1970, 1, 1, 0, 0, 1, tzinfo=UTC), 'com.example.two', 'activity',
                                 0)])
        self.assertEqual(source, path)
        self.assertIn('read by position', logged)
        self.assertIn('not a positive integer', logged)

    def test_dynamic_code_rows_per_loader_and_user(self):
        path = self._file('data/system/package-dcl.list',
                          'DCL1\nP:com.example.owner\n'
                          'D:0:com.example.owner,com.example.other:/data/app/dir\\\\x.dex\n'
                          'N:10:com.example.owner:/data/lib.so\n'
                          'D:0::/data/file.dex\n'
                          'not a record\n')
        (headers, rows, source), logged = self._run(module.packageDynamicCode, [path])
        self.assertEqual(headers, ('Android User', 'Owning Package', 'File Type', 'Loading Package', 'File Path'))
        self.assertEqual(rows, [('0', 'com.example.owner', 'D (dex)', 'com.example.owner', '/data/app/dir\\x.dex'),
                                ('0', 'com.example.owner', 'D (dex)', 'com.example.other', '/data/app/dir\\x.dex'),
                                ('10', 'com.example.owner', 'N (native)', 'com.example.owner', '/data/lib.so')])
        self.assertEqual(source, path)
        self.assertIn('malformed, skipped', logged)
        self.assertIn('line 5: no loading package, skipped', logged)

    def test_disk_stats_rows_up_to_the_shortest_array(self):
        path = self._file('data/system/diskstats_cache.json', json.dumps({
            'queryTime': 1_700_000_000_000, 'packageNames': ['com.example.a', 'com.example.b'],
            'appSizes': [1, 2], 'appDataSizes': [3, 4], 'cacheSizes': [5]}))
        (_, rows, _), logged = self._run(module.packageDiskStats, [path])
        self.assertEqual(rows, [(WHEN, 'com.example.a', 1, 3, 5)])
        self.assertIn('unequal length', logged)

    def test_disk_stats_a_line_separator_inside_a_name_and_a_field_that_is_not_a_list(self):
        path = self._file('data/system/diskstats_cache.json', json.dumps({
            'queryTime': 1_700_000_000_000, 'packageNames': ['com.example.a b'], 'appSizes': [1],
            'appDataSizes': [3], 'cacheSizes': [5]}, ensure_ascii=False))
        (_, rows, _), _ = self._run(module.packageDiskStats, [path])
        self.assertEqual(rows, [(WHEN, 'com.example.a b', 1, 3, 5)])
        bad = self._file('e/system/diskstats_cache.json', json.dumps({'packageNames': None, 'appSizes': 1}))
        good = self._file('f/system/diskstats_cache.json', json.dumps({
            'packageNames': ['com.example.a'], 'appSizes': [1], 'appDataSizes': [3], 'cacheSizes': [5]}))
        (_, rows, source), logged = self._run(module.packageDiskStats, [bad, good])
        self.assertEqual((rows, source), ([('', 'com.example.a', 1, 3, 5)], good))
        self.assertIn('e/system/diskstats_cache.json not read: packageNames or a size field is not a list', logged)

    def test_a_query_time_that_is_not_an_integer_and_a_record_with_no_owner_or_path_are_not_rows(self):
        for value in (True, 1.5):
            path = self._file('data/system/diskstats_cache.json', json.dumps({
                'queryTime': value, 'packageNames': ['com.example.a'], 'appSizes': [1], 'appDataSizes': [3],
                'cacheSizes': [5]}))
            (_, rows, _), _ = self._run(module.packageDiskStats, [path])
            self.assertEqual(rows, [('', 'com.example.a', 1, 3, 5)])
        path = self._file('data/system/package-dcl.list',
                          'DCL1\nP:\nD:0:com.example.a:/data/x.dex\nP:com.example.owner\nD:0:com.example.a:\n')
        (_, rows, source), logged = self._run(module.packageDynamicCode, [path])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('line 3: malformed, skipped', logged)
        self.assertIn('line 5: malformed, skipped', logged)

    def test_files_with_a_wrong_header_or_not_json_are_logged_and_skipped(self):
        usage = self._file('a/system/package-usage.list', 'PACKAGE_USAGE__VERSION_9\nx 1\n')
        version0 = self._file('d/system/package-usage.list', 'com.example.one 1700000000000\n')
        dcl = self._file('b/system/package-dcl.list', 'DCL9\n')
        disk = self._file('c/system/diskstats_cache.json', '{not json')
        for func, path, message in ((module.packageUsage, usage, 'not read'),
                                    (module.packageUsage, version0, 'not read'),
                                    (module.packageDynamicCode, dcl, 'not read'),
                                    (module.packageDiskStats, disk,
                                     'c/system/diskstats_cache.json not read: JSONDecodeError')):
            (_, rows, source), logged = self._run(func, [path])
            self.assertEqual((rows, source), ([], ''))
            self.assertIn(message, logged)


if __name__ == '__main__':
    unittest.main()
