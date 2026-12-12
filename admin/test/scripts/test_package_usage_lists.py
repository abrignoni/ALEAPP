"""Invented records follow the three package stores listed in sample_data."""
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
        for artifact in ('packageDynamicCode', 'packageDiskStats'):
            self.assertEqual(module.__artifacts_v2__[artifact]['output_types'], ['html', 'tsv', 'lava'])

    def test_package_usage_rows_with_a_file_listed_twice_read_once(self):
        path = self._file('data/system/package-usage.list',
                          'PACKAGE_USAGE__VERSION_1\n'
                          'com.example.one 1700000000000 0 0 0 0 0 0 5000\n'
                          'com.example.two 0 0 0 0 0 0 0 0 1700000000000\n')
        (headers, rows, source), _ = self._run(module.packageUsage, [path, path])
        self.assertEqual(headers, (('Last Use', 'datetime'), 'Package', 'Reason'))
        self.assertEqual(rows, [(WHEN, 'com.example.one', 'activity'),
                                (datetime.datetime(1970, 1, 1, 0, 0, 5, tzinfo=UTC), 'com.example.one',
                                 'instrumentation'),
                                (WHEN, 'com.example.two', 'index 8')])
        self.assertEqual(source, path)

    def test_headerless_usage_keeps_first_pair_and_leaves_reason_blank(self):
        path = self._file('data/system/package-usage.list',
                          'com.example.one 1700000000000\ncom.example.two 0\ncom.example.three 1700000000000\n')
        (_, rows, source), _ = self._run(module.packageUsage, [path])
        self.assertEqual(rows, [(WHEN, 'com.example.one', ''), (WHEN, 'com.example.three', '')])
        self.assertEqual(source, path)

    def test_a_missing_header_or_unknown_version_cannot_turn_multiple_times_into_pairs(self):
        for text in ('com.example.one 1700000000000\ncom.example.two 10 0 0 0 0 0 0 0\n',
                     'PACKAGE_USAGE__VERSION_9 1000\ncom.example.one 1700000000000\n',
                     'PACKAGE_USAGE__VERSION 1\ncom.example.one 1700000000000\n'):
            with self.subTest(text=text):
                path = self._file('data/system/package-usage.list', text)
                (_, rows, source), logged = self._run(module.packageUsage, [path])
                self.assertEqual((rows, source), ([], ''))
                self.assertIn('not read', logged)

    def test_dynamic_code_rows_per_loader_and_user(self):
        path = self._file('data/system/package-dcl.list',
                          'DCL1\nP:com.example.owner\n'
                          'D:0:com.example.owner,com.example.other:/data/app/dir\\\\x.dex\n'
                          'N:10:com.example.owner:/data/lib.so\n'
                          'not a record\n')
        (headers, rows, source), logged = self._run(module.packageDynamicCode, [path])
        self.assertEqual(headers, ('Android User', 'Owning Package', 'File Type', 'Loading Package', 'File Path'))
        self.assertEqual(rows, [('0', 'com.example.owner', 'D (dex)', 'com.example.owner', '/data/app/dir\\x.dex'),
                                ('0', 'com.example.owner', 'D (dex)', 'com.example.other', '/data/app/dir\\x.dex'),
                                ('10', 'com.example.owner', 'N (native)', 'com.example.owner', '/data/lib.so')])
        self.assertEqual(source, path)
        self.assertIn('malformed, skipped', logged)

    def test_disk_stats_query_and_sizes(self):
        path = self._file('data/system/diskstats_cache.json', json.dumps({
            'queryTime': 1_700_000_000_000, 'packageNames': ['com.example.a', 'com.example.b'],
            'appSizes': [1, 2], 'appDataSizes': [3, 4], 'cacheSizes': [5, 6]}))
        (_, rows, source), _ = self._run(module.packageDiskStats, [path])
        self.assertEqual(rows, [(WHEN, 'com.example.a', 1, 3, 5), (WHEN, 'com.example.b', 2, 4, 6)])
        self.assertEqual(source, path)

    def test_files_with_a_wrong_header_or_not_json_are_logged_and_skipped(self):
        usage = self._file('a/system/package-usage.list', 'PACKAGE_USAGE__VERSION_9\nx 1\n')
        dcl = self._file('b/system/package-dcl.list', 'DCL9\n')
        disk = self._file('c/system/diskstats_cache.json', '{not json')
        for func, path, message in ((module.packageUsage, usage, 'not read'),
                                    (module.packageDynamicCode, dcl, 'not read'),
                                    (module.packageDiskStats, disk,
                                     'c/system/diskstats_cache.json stopped after 0 rows: JSONDecodeError')):
            (_, rows, source), logged = self._run(func, [path])
            self.assertEqual((rows, source), ([], ''))
            self.assertIn(message, logged)


if __name__ == '__main__':
    unittest.main()
