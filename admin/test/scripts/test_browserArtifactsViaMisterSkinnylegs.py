"""browserArtifactsViaMisterSkinnylegs runs a mister_skinnylegs plugin once per Chromium profile.

ccl_chromium_cache indexes a simple cache by opening each of its stream 0 files
(<16 hex digits>_0), and a single file it cannot open raises ValueError for the whole cache,
so the profile used to be skipped for the plugin. The caches here are synthetic, written in a
temporary folder: two readable stream 0 files (a header and a key, no streams), one that is 24
zero bytes and one that is 3 bytes long. The plugin is replaced by a stand-in that indexes the
cache with the real ccl_chromium_cache and returns one row per cache key.
"""
# pylint: disable=protected-access
import pathlib
import shutil
import struct
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import browserArtifactsViaMisterSkinnylegs as module

SIMPLE_INITIAL_MAGIC = 0xfcfb6d1ba7725c30
GOOD = {'0123456789abcdef_0': 'https://a.example/', '0123456789abcde1_0': 'https://b.example/'}
BAD = {'fedcba9876543210_0': b'\x00' * 24, 'fedcba987654321f_0': b'\x30\x5c\x72'}


def _stand_in(**kwargs):
    """What a cache-reading plugin does first: index the cache, here returning its keys."""
    cache = module.ccl_chromium_cache.ChromiumSimpleFileCache(kwargs['cache_path'])
    return SimpleNamespace(result=[{'url': key} for key in sorted(cache.keys())])


@unittest.skipUnless(module._MSL_AVAILABLE, 'mister_skinnylegs is not installed')
class SimpleCacheWithUnopenableFilesTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.package = self.root / 'data' / 'data' / 'com.android.chrome'
        self.profile = self.package / 'app_chrome' / 'Default'
        self.profile.mkdir(parents=True)
        (self.profile / 'Web Data').write_bytes(b'')
        self.cache = self.package / 'cache' / 'Cache' / 'Cache_Data'
        self.cache.mkdir(parents=True)
        for name, key in GOOD.items():
            raw = key.encode('latin-1')
            (self.cache / name).write_bytes(struct.pack('<QIIII', SIMPLE_INITIAL_MAGIC, 5, len(raw), 0, 0) + raw)
        module._unreadable_cache_files.clear()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _add_bad_files(self):
        for name, data in BAD.items():
            (self.cache / name).write_bytes(data)

    def _context(self):
        cache_files = [str(path) for path in self.cache.iterdir()]
        seeker = SimpleNamespace(
            search=lambda pattern: cache_files if pathlib.Path(pattern).parent.name == 'Cache_Data' else [])
        return SimpleNamespace(
            get_files_found=lambda: [str(self.profile / 'Web Data')],
            get_relative_path=str,
            get_seeker=lambda: seeker,
            get_output_params=lambda: None)

    def _history(self, stand_in=_stand_in):
        spec = SimpleNamespace(name='History', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs', SimpleNamespace(run_plugin_on_path=stand_in)), \
                mock.patch.dict(module._SPEC_LOOKUP, {'History': spec}), \
                mock.patch.object(module, 'logfunc') as log:
            result = module.history_msl_plugin.__wrapped__(self._context())
        return result, [str(call.args[0]) for call in log.call_args_list]

    def test_a_readable_cache_gives_its_rows_as_before(self):
        (headers, rows, source), _ = self._history()
        self.assertEqual(headers, ['Profile Path', 'url'])
        self.assertEqual(rows, [(str(self.profile), 'https://a.example/'), (str(self.profile), 'https://b.example/')])
        self.assertEqual(source, str(self.profile))

    def test_unopenable_cache_files_are_named_and_left_out(self):
        self._add_bad_files()
        with self.assertRaises(ValueError):  # what the public module met: the cache cannot be indexed
            module.ccl_chromium_cache.ChromiumSimpleFileCache(self.cache)

        (headers, rows, source), log = self._history()

        self.assertEqual(headers, ['Profile Path', 'url'])
        self.assertEqual(rows, [(str(self.profile), 'https://a.example/'), (str(self.profile), 'https://b.example/')])
        self.assertEqual(source, str(self.profile))
        self.assertIn(f'2 file(s) of the cache at {self.cache} cannot be opened and are left out: '
                      'fedcba9876543210_0, fedcba987654321f_0', log)
        self.assertFalse(any('skipping' in line for line in log))
        # the file name pattern of ccl_chromium_cache is put back after the run
        pattern = module.ccl_chromium_cache.ChromiumSimpleFileCache._STREAM_0_1_FILENAME_PATTERN
        self.assertNotIsInstance(pattern, module._FileNamePatternWithout)
        self.assertIsNotNone(pattern.match('fedcba9876543210_0'))

    def test_the_cache_is_scanned_once_per_run(self):
        self._add_bad_files()
        _, first = self._history()
        _, second = self._history()
        self.assertEqual(sum('cannot be opened' in line for line in first + second), 1)

    def test_a_value_error_with_a_readable_cache_is_still_logged_and_skipped(self):
        def failing(**_kwargs):
            raise ValueError('plugin failure')

        (headers, rows, source), log = self._history(failing)
        self.assertEqual((headers, rows, source), (['Profile Path'], [], ''))
        self.assertIn(f'Error from History running against {self.profile}: plugin failure, skipping', log)
        self.assertFalse(any('cannot be opened' in line for line in log))


if __name__ == '__main__':
    unittest.main()
