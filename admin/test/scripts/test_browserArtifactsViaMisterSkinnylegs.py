"""browserArtifactsViaMisterSkinnylegs runs a mister_skinnylegs plugin once per Chromium profile.

ccl_chromium_cache indexes a simple cache by opening each of its stream 0 files
(<16 hex digits>_0). Before the reader commit pinned in requirements-msl-lock.txt, a single file
it could not open raised ValueError for the whole cache, so the profile was skipped for the
plugin. The caches here are synthetic, written in a temporary folder: two readable stream 0 files
(a header and a key, no streams), one that is 24 zero bytes and one that is 3 bytes long. The
plugin is replaced by a stand-in that indexes the cache with the real ccl_chromium_cache and
returns one row per cache key.
"""
# pylint: disable=protected-access
import datetime
import pathlib
import shutil
import struct
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import browserArtifactsViaMisterSkinnylegs as module
from scripts.context import Context
from scripts.search_files import FileSeekerDir

try:
    from ccl_chromium_reader import ccl_chromium_cache
except ImportError:
    ccl_chromium_cache = None
try:
    from ccl_chromium_reader import download_common
except ImportError:
    download_common = None

SIMPLE_INITIAL_MAGIC = 0xfcfb6d1ba7725c30
GOOD = {'0123456789abcdef_0': 'https://a.example/', '0123456789abcde1_0': 'https://b.example/'}
BAD = {'fedcba9876543210_0': b'\x00' * 24, 'fedcba987654321f_0': b'\x30\x5c\x72'}


def _stand_in(**kwargs):
    """What a cache-reading plugin does first: index the cache, here returning its keys."""
    cache = ccl_chromium_cache.ChromiumSimpleFileCache(kwargs['cache_path'])
    return SimpleNamespace(result=[{'url': key} for key in sorted(cache.keys())])


@unittest.skipUnless(module._MSL_AVAILABLE and ccl_chromium_cache, 'mister_skinnylegs is not installed')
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

    def test_a_readable_cache_gives_its_rows(self):
        (headers, rows, source), _ = self._history()
        self.assertEqual(headers, ['Profile Path', 'url'])
        self.assertEqual(rows, [(str(self.profile), 'https://a.example/'), (str(self.profile), 'https://b.example/')])
        self.assertEqual(source, str(self.profile))

    def test_unopenable_cache_files_cost_only_their_own_entries(self):
        self._add_bad_files()
        (headers, rows, source), log = self._history()

        self.assertEqual(headers, ['Profile Path', 'url'])
        self.assertEqual(rows, [(str(self.profile), 'https://a.example/'), (str(self.profile), 'https://b.example/')])
        self.assertEqual(source, str(self.profile))
        self.assertFalse(any('skipping' in line for line in log))
        # the reader names each file it left out, and the case log carries that with the plugin and profile
        for name in BAD:
            self.assertTrue(any(name in line and f'History running against {self.profile}' in line
                                for line in log), name)

    def test_a_value_error_is_still_logged_and_skipped(self):
        def failing(**_kwargs):
            raise ValueError('plugin failure')

        (headers, rows, source), log = self._history(failing)
        self.assertEqual((headers, rows, source), (['Profile Path'], [], ''))
        self.assertIn(f'Error from History running against {self.profile}: plugin failure, skipping', log)

    def test_a_type_error_costs_only_its_own_profile(self):
        # mister_skinnylegs 482e7b3 raises TypeError from google_plugin.decode_base64_protobuf_strings
        # when a gs_lp value ends inside a varint field (abrignoni/ALEAPP#2566)
        other = self.root / 'data' / 'data' / 'com.example.browser' / 'app_chrome' / 'Default'
        other.mkdir(parents=True)
        (other / 'Web Data').write_bytes(b'')

        def cut_gs_lp(**kwargs):
            if pathlib.Path(kwargs['profile_path']) == self.profile:
                raise TypeError("'<=' not supported between instances of 'int' and 'NoneType'")
            return SimpleNamespace(result=[{'url': 'https://c.example/'}])

        context = self._context()
        context.get_files_found = lambda: [str(self.profile / 'Web Data'), str(other / 'Web Data')]
        spec = SimpleNamespace(name='History', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs', SimpleNamespace(run_plugin_on_path=cut_gs_lp)), \
                mock.patch.dict(module._SPEC_LOOKUP, {'History': spec}), \
                mock.patch.object(module, 'logfunc') as log:
            headers, rows, _ = module.history_msl_plugin.__wrapped__(context)
        log = [str(call.args[0]) for call in log.call_args_list]

        self.assertEqual(headers, ['Profile Path', 'url'])
        self.assertEqual(rows, [(str(other), 'https://c.example/')])
        self.assertTrue(any(line.startswith(f'Error from History running against {self.profile}: ')
                            and line.endswith(', skipping') for line in log), log)


@unittest.skipUnless(module._MSL_AVAILABLE and ccl_chromium_cache, 'mister_skinnylegs is not installed')
class TypedTimeColumnTests(SimpleCacheWithUnopenableFilesTests):
    """History visit times come back from the reader with no zone and are typed as UTC."""

    def test_visit_time_is_typed_utc_and_a_stored_zero_is_empty(self):
        rows_in = [
            {'url': 'https://a.example/', 'visit time': datetime.datetime(2026, 12, 9, 15, 4, 5, 6)},
            {'url': 'https://b.example/', 'visit time': datetime.datetime(1601, 1, 1)},
            {'visit time': 'N/A', 'url': 'https://c.example/'},
        ]
        (headers, rows, _), _ = self._history(lambda **_k: SimpleNamespace(result=rows_in))
        self.assertEqual(headers, [('visit time', 'datetime'), 'Profile Path', 'url'])
        self.assertEqual([r[0] for r in rows],
                         [datetime.datetime(2026, 12, 9, 15, 4, 5, 6, tzinfo=datetime.timezone.utc), None, None])

    def test_untyped_plugin_keeps_its_values(self):
        rows_in = [{'visit time': datetime.datetime(2026, 12, 9)}]
        spec = SimpleNamespace(name='Localstorage', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs',
                               SimpleNamespace(run_plugin_on_path=lambda **_k: SimpleNamespace(result=rows_in))), \
                mock.patch.dict(module._SPEC_LOOKUP, {'Localstorage': spec}), mock.patch.object(module, 'logfunc'):
            headers, rows, _ = module.localstorage_msl_plugin.__wrapped__(self._context())
        self.assertEqual(headers, ['Profile Path', 'visit time'])
        self.assertEqual(rows[0][1], datetime.datetime(2026, 12, 9))


class RobloxSortIndexTests(SimpleCacheWithUnopenableFilesTests):
    """The Roblox plugin decodes sort_index as Unix milliseconds; the stored number is reported."""

    def _conversations(self, rows_in):
        spec = SimpleNamespace(name='Roblox Chat Conversations', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs',
                               SimpleNamespace(run_plugin_on_path=lambda **_k: SimpleNamespace(result=rows_in))), \
                mock.patch.dict(module._SPEC_LOOKUP, {'Roblox Chat Conversations': spec}), \
                mock.patch.object(module, 'logfunc'):
            return module.roblox_chat_conversations_msl_plugin.__wrapped__(self._context())

    def test_sort_index_is_reported_as_stored(self):
        epoch = datetime.datetime(1970, 1, 1)
        rows_in = [
            {'conversation id': 'a', 'last activity': epoch + datetime.timedelta(milliseconds=1734470000123)},
            {'conversation id': 'b', 'last activity': epoch + datetime.timedelta(milliseconds=1.5)},
            {'conversation id': 'c', 'last activity': None},
        ]
        headers, rows, _ = self._conversations(rows_in)
        self.assertEqual(headers, ['Profile Path', 'conversation id', 'sort index (as stored)'])
        self.assertEqual([r[2] for r in rows], [1734470000123, 1.5, None])
        self.assertIsInstance(rows[0][2], int)


class _Proto:
    """The few protobuf accessors Download.from_pb reads, over a nested dict."""

    def __init__(self, value):
        self.value = value

    def only(self, name):
        return _Proto(self.value[name])

    def __getitem__(self, name):
        return [_Proto(v) for v in self.value[name]]


def _download_record(path_bytes, char_count):
    """A shared_proto_db download record whose target path is a pickled string of these bytes."""
    padded = path_bytes + b'\x00' * (-len(path_bytes) % 4)
    in_progress = {'target_path': struct.pack('<II', 4 + len(padded), char_count) + padded,
                   'hash': b'', 'url_chain': [], 'tab_url': '', 'tab_url_referrer': '', 'mime_type': '',
                   'original_mime_type': '', 'total_bytes': 0, 'start_time': 0, 'end_time': 0}
    return _Proto({'download_info': {'guid': 'g', 'in_progress_info': in_progress}})


@unittest.skipUnless(download_common, 'ccl_chromium_reader is not installed')
class PinnedReaderDownloadPathTests(unittest.TestCase):
    """The pinned reader decodes a path Chromium on Android pickled as UTF-8 bytes, which the
    module then reports unchanged. A path whose count fits neither length, or whose bytes do not decode, comes back
    as Latin-1 with a warning."""

    def _path(self, path_bytes, char_count):
        return download_common.Download.from_pb('f', 7, _download_record(path_bytes, char_count)).target_path

    def test_utf8_paths_are_read_as_utf8(self):
        for path in ('content://media/external/downloads/18', '/storage/emulated/0/Download/a.png',
                     '/storage/emulated/0/Download/caf\u00e9.pdf', '/storage/emulated/0/Download/\u0645\u0644\u0641.pdf'):
            data = path.encode('utf-8')
            self.assertEqual(self._path(data, len(data)), path)

    def test_utf16_paths_are_read_as_utf16(self):
        path = 'C:\\Users\\a\\Downloads\\b.zip'
        self.assertEqual(self._path(path.encode('utf-16-le'), len(path)), path)

    def test_undecodable_path_falls_back_to_latin1_and_warns(self):
        data = b'\xff\xfe\xfd'
        with self.assertLogs('ccl_chromium_reader', 'WARNING') as logs:
            self.assertEqual(self._path(data, len(data)), '\xff\xfe\xfd\x00')
        self.assertIn('seq no: 7', logs.output[0])


@unittest.skipUnless(module._MSL_AVAILABLE and ccl_chromium_cache, 'mister_skinnylegs is not installed')
class DownloadsLocationTests(SimpleCacheWithUnopenableFilesTests):
    """The Downloads plugin's location reaches the report as the reader returned it."""

    def _downloads(self, rows_in):
        spec = SimpleNamespace(name='Downloads', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs',
                               SimpleNamespace(run_plugin_on_path=lambda **_k: SimpleNamespace(result=rows_in))), \
                mock.patch.dict(module._SPEC_LOOKUP, {'Downloads': spec}), mock.patch.object(module, 'logfunc'):
            return module.downloads_msl_plugin.__wrapped__(self._context())

    def test_leveldb_and_history_paths_pass_through_unchanged(self):
        paths = ['content://media/external/downloads/18', '/storage/emulated/0/Download/caf\u00e9 r\u00e9sum\u00e9.pdf',
                 '/storage/emulated/0/Download/a.png']
        rows_in = [
            {'record location': 'Leveldb Seq: 273', 'download location': paths[0]},
            {'record location': 'Leveldb Seq: 274', 'download location': paths[1]},
            {'record location': 'SQLite Rowid: 10', 'download location': paths[2]},
        ]
        headers, rows, _ = self._downloads(rows_in)
        column = headers.index('download location')
        self.assertEqual([r[column] for r in rows], paths)

    @unittest.skipUnless(download_common, 'ccl_chromium_reader is not installed')
    def test_a_latin1_fallback_warning_reaches_the_case_log(self):
        def plugin(**_k):
            path = download_common.Download.from_pb('f', 7, _download_record(b'\xff\xfe\xfd', 3)).target_path
            return SimpleNamespace(result=[{'record location': 'Leveldb Seq: 7', 'download location': path}])

        spec = SimpleNamespace(name='Downloads', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs', SimpleNamespace(run_plugin_on_path=plugin)), \
                mock.patch.dict(module._SPEC_LOOKUP, {'Downloads': spec}), \
                mock.patch.object(module, 'logfunc') as logfunc:
            _, rows, _ = module.downloads_msl_plugin.__wrapped__(self._context())
        self.assertEqual(len(rows), 1)
        logged = [c.args[0] for c in logfunc.call_args_list if 'latin-1' in c.args[0]]
        self.assertEqual(len(logged), 1)
        self.assertIn('seq no: 7', logged[0])


@unittest.skipUnless(module._MSL_AVAILABLE and ccl_chromium_cache, 'mister_skinnylegs is not installed')
class GoogleSearchTermTests(SimpleCacheWithUnopenableFilesTests):
    """A Google searches row with no term in any of its term columns is dropped; one term keeps it."""

    def _searches(self, rows_in):
        spec = SimpleNamespace(name='Google searches', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs',
                               SimpleNamespace(run_plugin_on_path=lambda **_k: SimpleNamespace(result=rows_in))), \
                mock.patch.dict(module._SPEC_LOOKUP, {'Google searches': spec}), mock.patch.object(module, 'logfunc'):
            return module.google_searches_msl_plugin.__wrapped__(self._context())

    def test_rows_without_any_term_are_dropped(self):
        empty = {'source': 'History', 'search term': None, 'original search term (oq)': None}
        rows_in = [
            dict(empty),
            dict(empty, **{'search term': 'a'}),
            dict(empty, **{'original search term (oq)': 'b'}),
            dict(empty, **{'ai mode follow-up query (mq)': 'c'}),
            dict(empty, **{'decoded search term (gs_lp)': 'd'}),
            dict(empty, **{'decoded search term (gs_lcp)': 'e'}),
            dict(empty, **{'ai mode': True, 'udm vertical code': '50'}),
        ]
        _, rows, _ = self._searches(rows_in)
        self.assertEqual(len(rows), 5)

    def test_sxsrf_timestamp_is_typed_utc(self):
        stamp = datetime.datetime(2026, 12, 17, 1, 2, 3)
        headers, rows, _ = self._searches([{'search term': 'a', 'sxsrf timestamp': stamp}])
        self.assertIn(('sxsrf timestamp', 'datetime'), headers)
        column = headers.index(('sxsrf timestamp', 'datetime'))
        self.assertEqual(rows[0][column], stamp.replace(tzinfo=datetime.timezone.utc))


@unittest.skipUnless(module._MSL_AVAILABLE, 'mister_skinnylegs is not installed')
class SharedProtoDbStagingTests(unittest.TestCase):
    """process() asks the seeker for the profile's shared_proto_db before the plugin runs.

    The Downloads plugin reads shared_proto_db from the staged profile folder, and the seeker
    stages only what a pattern names. This runs process() with a real FileSeekerDir over a
    synthetic extraction and records, from inside the plugin, which shared_proto_db files are
    in the staged profile folder at that moment.
    """

    DB_FILES = ('000003.log', 'CURRENT', 'MANIFEST-000001')

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.extraction = self.root / 'extraction'
        self.data_folder = self.root / 'report' / 'data'
        self.data_folder.mkdir(parents=True)
        profile = self.extraction / 'data' / 'data' / 'com.android.chrome' / 'app_chrome' / 'Default'
        (profile / 'shared_proto_db').mkdir(parents=True)
        (profile / 'Web Data').write_bytes(b'')
        for name in self.DB_FILES:
            (profile / 'shared_proto_db' / name).write_bytes(name.encode())
        Context.set_data_folder(str(self.data_folder))
        with mock.patch('scripts.search_files.logfunc'):
            self.seeker = FileSeekerDir(str(self.extraction), str(self.data_folder))

    def tearDown(self):
        Context.set_data_folder(None)
        shutil.rmtree(self.root, ignore_errors=True)

    def test_shared_proto_db_is_staged_before_the_plugin_runs(self):
        seen = []

        def plugin(**kwargs):
            db = pathlib.Path(kwargs['profile_path']) / 'shared_proto_db'
            seen.append(sorted(p.name for p in db.iterdir()) if db.is_dir() else [])
            return SimpleNamespace(result=[])

        with mock.patch('scripts.search_files.logfunc'):
            web_data = self.seeker.search('*/app_chrome/Default/Web Data')
        self.assertEqual(len(web_data), 1)
        context = SimpleNamespace(
            get_files_found=lambda: web_data,
            get_relative_path=Context.get_relative_path,
            get_seeker=lambda: self.seeker,
            get_output_params=lambda: None)
        spec = SimpleNamespace(name='Downloads', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs', SimpleNamespace(run_plugin_on_path=plugin)), \
                mock.patch.dict(module._SPEC_LOOKUP, {'Downloads': spec}), \
                mock.patch.object(module, 'logfunc'), mock.patch('scripts.search_files.logfunc'):
            module.downloads_msl_plugin.__wrapped__(context)
        self.assertEqual(seen, [sorted(self.DB_FILES)])

    def test_the_check_fails_when_shared_proto_db_is_not_searched(self):
        """Control: without the shared_proto_db search the plugin sees no shared_proto_db."""
        real_search = self.seeker.search
        seen = []

        def search(pattern, *args, **kwargs):
            if 'shared_proto_db' in pattern:
                return []
            return real_search(pattern, *args, **kwargs)

        def plugin(**kwargs):
            seen.append((pathlib.Path(kwargs['profile_path']) / 'shared_proto_db').is_dir())
            return SimpleNamespace(result=[])

        with mock.patch('scripts.search_files.logfunc'):
            web_data = real_search('*/app_chrome/Default/Web Data')
        context = SimpleNamespace(
            get_files_found=lambda: web_data,
            get_relative_path=Context.get_relative_path,
            get_seeker=lambda: SimpleNamespace(search=search),
            get_output_params=lambda: None)
        spec = SimpleNamespace(name='Downloads', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs', SimpleNamespace(run_plugin_on_path=plugin)), \
                mock.patch.dict(module._SPEC_LOOKUP, {'Downloads': spec}), \
                mock.patch.object(module, 'logfunc'), mock.patch('scripts.search_files.logfunc'):
            module.downloads_msl_plugin.__wrapped__(context)
        self.assertEqual(seen, [False])


@unittest.skipUnless(module._MSL_AVAILABLE, 'mister_skinnylegs is not installed')
class ProfileDiscoveryTests(unittest.TestCase):
    """The artifact's own patterns find each profile folder named Default once.

    A synthetic extraction holds a Chrome profile with Web Data and History, an app WebView
    profile with no Web Data whose Local Storage is under data/data and whose Session Storage
    is only under data/user/0, and a folder named Default outside any app_ folder.
    """

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.extraction = self.root / 'extraction'
        self.data_folder = self.root / 'report' / 'data'
        self.data_folder.mkdir(parents=True)
        files = (
            'data/data/com.android.chrome/app_chrome/Default/Web Data',
            'data/data/com.android.chrome/app_chrome/Default/History',
            'data/data/com.example.app/app_webview/Default/Local Storage/leveldb/CURRENT',
            'data/user/0/com.example.app/app_webview/Default/Session Storage/CURRENT',
            'data/data/com.example.other/files/Default/History',
        )
        for name in files:
            path = self.extraction / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'x')
        Context.set_data_folder(str(self.data_folder))
        with mock.patch('scripts.search_files.logfunc'):
            self.seeker = FileSeekerDir(str(self.extraction), str(self.data_folder))

    def tearDown(self):
        Context.set_data_folder(None)
        shutil.rmtree(self.root, ignore_errors=True)

    def _profiles_run(self):
        found = []
        with mock.patch('scripts.search_files.logfunc'):
            paths = module.__artifacts_v2__['history_msl_plugin']['paths']
            for pattern in ((paths,) if isinstance(paths, str) else paths):
                found.extend(self.seeker.search(pattern))
        seen = []

        def plugin(**kwargs):
            seen.append(Context.get_relative_path(str(kwargs['profile_path'])).replace('\\', '/'))
            return SimpleNamespace(result=[])

        context = SimpleNamespace(
            get_files_found=lambda: found,
            get_relative_path=Context.get_relative_path,
            get_seeker=lambda: self.seeker,
            get_output_params=lambda: None)
        spec = SimpleNamespace(name='History', media_field_names=[])
        with mock.patch.object(module, 'MisterSkinnylegs', SimpleNamespace(run_plugin_on_path=plugin)), \
                mock.patch.dict(module._SPEC_LOOKUP, {'History': spec}), \
                mock.patch.object(module, 'logfunc'), mock.patch('scripts.search_files.logfunc'):
            module.history_msl_plugin.__wrapped__(context)
        return seen

    def test_each_profile_is_run_once(self):
        seen = self._profiles_run()
        self.assertEqual(len(seen), 2, seen)
        self.assertTrue(any(p.endswith('data/data/com.android.chrome/app_chrome/Default') for p in seen), seen)
        self.assertTrue(any(p.endswith('data/data/com.example.app/app_webview/Default') for p in seen), seen)

    def test_a_webview_profile_without_web_data_is_found(self):
        self.assertTrue(any('app_webview' in p for p in self._profiles_run()))

    def test_a_default_folder_outside_app_folders_is_not_read(self):
        self.assertFalse(any('com.example.other' in p for p in self._profiles_run()))


if __name__ == '__main__':
    unittest.main()
