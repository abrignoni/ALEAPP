"""Inventory tests using generated files in the published folder structure."""
import fnmatch
import os
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import secretCalculatorPhotoVault as module
from scripts.search_files import FileInfo, FileSeekerDir, staged_times

PKG = 'com.photovault.secret.calculator'
FOLDER = 'files/calculator_encrypted_DoNotDelete/'


class SecretCalculatorPhotoVaultTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, prefix, relative, data):
        path = self.root / prefix / PKG / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path)

    def _run(self, paths, file_infos=None, seeker=None):
        seeker = seeker or SimpleNamespace()
        seeker.file_infos = file_infos or {}
        context = SimpleNamespace(get_files_found=lambda: paths, get_seeker=lambda: seeker,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log, mock.patch('builtins.open', side_effect=AssertionError):
            result = module.secretcalcphotovault.__wrapped__(context)
        return result, log

    def test_paths_are_anchored_on_the_package(self):
        files = module.__artifacts_v2__['secretcalcphotovault']['paths'][0]
        self.assertEqual(list(module.__artifacts_v2__), ['secretcalcphotovault'])
        self.assertTrue(fnmatch.fnmatch(f'/data/data/{PKG}/{FOLDER}a1', files))
        self.assertFalse(fnmatch.fnmatch(f'/data/data/other.app/{FOLDER}a1', files))

    def test_encrypted_files_listed_once_per_user(self):
        paths = [self._file('data/data', FOLDER + 'a1', bytes(40)),
                 self._file('data/user/0', FOLDER + 'a1', bytes(40)),
                 self._file('data/user/10', FOLDER + 'b2', bytes(7)),
                 self._file('data/user/10', FOLDER + 'c3', bytes(3))]
        infos = {paths[0]: SimpleNamespace(times=SimpleNamespace(modified=1_700_000_000, modified_no_zone='')),
                 paths[2]: SimpleNamespace(times=SimpleNamespace(modified=0, modified_no_zone='2023-11-14 23:13:20'))}

        (headers, rows, source), _ = self._run(paths, infos)

        self.assertEqual(headers, (('File Modified Time', 'datetime'), 'File Modified (no zone, as stored)',
                                   'Android User', 'File Name', 'Stored Size', 'Stored File'))
        rows = sorted(rows, key=lambda row: row[3])
        self.assertEqual([row[1:5] for row in rows], [('', '0', 'a1', 40), ('2023-11-14 23:13:20', '10', 'b2', 7),
                                                      ('', '10', 'c3', 3)])
        self.assertEqual(str(rows[0][0])[:19], '2023-11-14 22:13:20')
        self.assertEqual((rows[1][0], rows[2][0]), ('', ''))
        self.assertEqual(len(source.split('\n')), 3)
        self.assertNotIn('/user/0/', source.replace('\\', '/'))

    def test_rollback_and_live_paths_remain_separate_without_opening_files(self):
        paths = [self._file(prefix, FOLDER + 'same', bytes(5))
                 for prefix in ('data/data', 'data/misc_ce/0/rollback/7')]
        (_, rows, source), _ = self._run(paths)
        self.assertEqual(source.splitlines(), paths)
        self.assertEqual([r[2] for r in rows], ['0', '0'])
        self.assertIn('rollback/7/', rows[1][-1])

    def test_missing_alias_logged_and_staged_link_omitted(self):
        paths = [self._file(prefix, FOLDER + 'file', b'')
                 for prefix in ('data/data', 'data/user/0', 'data/user/10')]
        pathlib.Path(paths[0]).unlink()
        (_, rows, source), log = self._run(paths, {paths[2]: SimpleNamespace(kind='link')})
        log.assert_called_once()
        self.assertIn('FileNotFoundError', log.call_args[0][0])
        self.assertEqual(source, paths[1])
        self.assertEqual([r[4] for r in rows], [0])

    def test_epoch_is_distinct_from_missing_or_unzoned_times(self):
        paths = [self._file(prefix, FOLDER + 'item', b'')
                 for prefix in ('data/data', 'data/user/0', 'data/user/10', 'data/user/11')]
        infos = {paths[0]: FileInfo('item', 0, 0, times=staged_times(0, zero_is_unset=False)),
                 paths[1]: FileInfo('item', 0, 1700000000, times=staged_times(1700000000)),
                 paths[2]: FileInfo('item', 0, 0, times=staged_times(0)),
                 paths[3]: FileInfo('item', 0, 0, times=staged_times(0, modified_no_zone='2023-11-14 23:13:20'))}
        (_, rows, source), _ = self._run(paths, infos)
        self.assertEqual(source.splitlines(), paths)
        self.assertEqual(rows[0][0].timestamp(), 0)
        self.assertEqual(rows[1][0].timestamp(), 1700000000)
        self.assertEqual(rows[2][:2], ('', ''))
        self.assertEqual(rows[3][:2], ('', '2023-11-14 23:13:20'))

    def test_folder_stat_can_record_epoch(self):
        path = self._file('data/data', FOLDER + 'epoch', b'')
        (_, rows, _), _ = self._run([path], {path: FileInfo('epoch', 0, 0)}, mock.Mock(spec=FileSeekerDir))
        self.assertEqual(str(rows[0][0]), '1970-01-01 00:00:00+00:00')

    @unittest.skipUnless(os.sep == '/', 'Backslash is a path separator on Windows')
    def test_literal_backslash_and_subfolder_are_distinct(self):
        paths = [self._file('data/data', FOLDER + name, b'') for name in (r'a\b', 'a/b')]
        (_, rows, source), _ = self._run(paths)
        self.assertEqual(source.splitlines(), paths)
        self.assertEqual([row[3] for row in rows], [r'a\b', 'b'])
        self.assertEqual([row[-1] for row in rows],
                         [pathlib.Path(p).relative_to(self.root).as_posix() for p in paths])

    def test_views_with_different_recorded_times_and_invalid_time(self):
        paths = [self._file(prefix, FOLDER + 'same', bytes(5))
                 for prefix in ('data/data', 'data/user/0', 'data/user/10')]
        infos = {p: SimpleNamespace(modification_date=t)
                 for p, t in zip(paths, (1700000000.25, 1700000001, float('inf')))}
        (_, rows, source), log = self._run(paths, infos)
        self.assertEqual(source.splitlines(), paths)
        self.assertEqual(rows[0][0].microsecond, 250000)
        self.assertEqual(rows[1][0].second, 21)
        self.assertEqual(rows[2][:2], ('', ''))
        log.assert_called_once()


if __name__ == '__main__':
    unittest.main()
