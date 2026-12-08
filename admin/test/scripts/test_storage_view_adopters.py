"""An artifact that reads every differing storage view reports their union and survives a bad copy.

Google Cast stands in for the eight artifacts that pass keep_differing_views to
unique_files: two copies of cast.db under data/data and data/user/0 that hold different
rows give the union of their rows, a copy identical to another adds nothing, and a copy
whose query fails is logged and skipped instead of costing the artifact the rows of the
copies that read. Samsung Badge Provider, Amazon's image cache registry and the Samsung
launcher's search history stand in for the modules that moved onto it later: a SQLite
store, a store with a Source File column that differs between copies, and an XML file.
"""
import base64
import gzip
import json
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts.Spotify import spotify_playback_activity  # pylint: disable=wrong-import-position
from scripts.artifacts.amazonShopping import get_amazon_image_cache_registry, get_amazon_preferences, \
    get_amazon_webview_state  # pylint: disable=wrong-import-position
from scripts.artifacts.googleCast import googleCast  # pylint: disable=wrong-import-position
from scripts.artifacts.samsungBadgeProvider import samsungBadgeApps  # pylint: disable=wrong-import-position
from scripts.artifacts.samsungLauncher import samsungLauncherSearchHistory  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position

CAST = 'com.google.android.gms/databases/cast.db'
COLUMNS = ('last_published_timestamp_millis', 'device_id', 'capabilities', 'device_version', 'friendly_name',
           'model_name', 'receiver_metrics_id', 'service_instance_name', 'service_address', 'service_port',
           'supported_criteria', 'rcn_enabled_status', 'hotspot_bssid', 'cloud_devcie_id',
           'last_discovered_timestamp_millis', 'last_discovered_by_ble_timestamp_millis')


class TestStorageViewAdopters(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.data = pathlib.Path(self.tmpdir) / 'data'
        Context.clear()
        Context.set_report_folder(self.tmpdir)
        Context.set_data_folder(str(self.data))

    def tearDown(self):
        Context.clear()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _cast(self, view, devices, table=True, times=1700000000000):
        path = self.data / view / CAST
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        if table:
            db.execute(f'CREATE TABLE DeviceInfo ({", ".join(COLUMNS)})')
            for device in devices:
                db.execute(f'INSERT INTO DeviceInfo VALUES ({", ".join("?" * len(COLUMNS))})',
                           (times, device) + ('',) * (len(COLUMNS) - 4) + (times, times))
        else:
            db.execute('CREATE TABLE other (x)')
        db.commit()
        db.close()
        return str(path)

    def _run(self, files):
        Context.set_files_found(files)
        _headers, rows, source = googleCast.__wrapped__(Context)
        return sorted(row[1] for row in rows), source

    def test_differing_copies_give_the_union(self):
        files = [self._cast('Dump/data/data', ['A', 'B']), self._cast('Dump/data/user/0', ['A', 'C'])]
        devices, source = self._run(files)
        self.assertEqual(devices, ['A', 'B', 'C'])
        self.assertEqual(len(source.split('\n')), 2)

    def test_an_identical_copy_adds_nothing(self):
        files = [self._cast('Dump/data/data', ['A', 'B']), self._cast('Dump/data/user/0', ['A', 'B'])]
        devices, source = self._run(files)
        self.assertEqual(devices, ['A', 'B'])
        self.assertEqual(len(source.split('\n')), 1)

    def test_a_copy_whose_query_fails_does_not_cost_the_other_copys_rows(self):
        files = [self._cast('Dump/data/data', ['A', 'B']), self._cast('Dump/data/user/0', [], table=False)]
        devices, _source = self._run(files)
        self.assertEqual(devices, ['A', 'B'])

    def test_a_copy_with_zero_times_does_not_cost_the_rows(self):
        files = [self._cast('Dump/data/data', ['A']), self._cast('Dump/data/user/0', ['B'], times=0)]
        devices, _source = self._run(files)
        self.assertEqual(devices, ['A', 'B'])

    def test_a_spotify_copy_that_is_not_a_database_does_not_cost_the_good_copys_rows(self):
        good = self.data / 'Dump/data/data/com.spotify.music/databases/event-sender.db'
        good.parent.mkdir(parents=True)
        db = sqlite3.connect(good)
        db.execute('CREATE TABLE Events (id INTEGER, eventName TEXT, fragments BLOB)')
        db.commit()
        db.close()
        bad = self.data / 'Dump/data/user/0/com.spotify.music/databases/event-sender.db'
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'not a database' * 100)
        Context.set_files_found([str(good), str(bad)])
        _headers, rows, source = spotify_playback_activity.__wrapped__(Context)
        self.assertEqual(rows, [])
        self.assertIn('data/data', source)

    def _db(self, view, relative, schema, insert, rows):
        path = self.data / view / relative
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        db.execute(schema)
        db.executemany(insert, rows)
        db.commit()
        db.close()
        return str(path)

    def _badge(self, view, packages):
        return self._db(view, 'com.sec.android.provider.badge/databases/badge.db',
                        'CREATE TABLE apps (package, class, badgecount, hidden, extraData)',
                        'INSERT INTO apps VALUES (?, ?, 1, 0, NULL)', [(p, p + '.Main') for p in packages])

    def test_badge_copies_that_differ_give_the_union_and_name_both_sources(self):
        files = [self._badge('Dump/data/data', ['a', 'b']), self._badge('Dump/data/user/0', ['a', 'c'])]
        Context.set_files_found(files)
        _headers, rows, source = samsungBadgeApps.__wrapped__(Context)
        self.assertEqual(sorted(row[0] for row in rows), ['a', 'b', 'c'])
        self.assertEqual(len(source.split('\n')), 2)

    def test_badge_identical_copy_adds_nothing(self):
        files = [self._badge('Dump/data/data', ['a', 'b']), self._badge('Dump/data/user/0', ['a', 'b'])]
        Context.set_files_found(files)
        _headers, rows, source = samsungBadgeApps.__wrapped__(Context)
        self.assertEqual(sorted(row[0] for row in rows), ['a', 'b'])
        self.assertEqual(len(source.split('\n')), 1)

    def test_badge_second_android_user_is_not_merged_into_the_first(self):
        files = [self._badge('Dump/data/data', ['a']), self._badge('Dump/data/user/10', ['a'])]
        Context.set_files_found(files)
        _headers, rows, _source = samsungBadgeApps.__wrapped__(Context)
        self.assertEqual([row[0] for row in rows], ['a', 'a'])

    def test_amazon_shared_row_is_reported_once_despite_its_source_file(self):
        def cache(view, urls):
            return self._db(view, 'com.amazon.mShop.android.shopping/databases/ssnapImageCacheRegistry.db',
                            'CREATE TABLE FileCacheRegistry (url, featureName, size, filePath, lastAccessed, '
                            'expiryDate, lastModified, numHits)',
                            "INSERT INTO FileCacheRegistry VALUES (?, 'f', 1, 'p', 1700000000000, 0, 0, 1)",
                            [(u,) for u in urls])
        files = [cache('Dump/data/data', ['u1', 'u2']), cache('Dump/data/user/0', ['u1', 'u3'])]
        Context.set_files_found(files)
        _headers, rows, source = get_amazon_image_cache_registry.__wrapped__(Context)
        self.assertEqual(sorted(row[3] for row in rows), ['u1', 'u2', 'u3'])
        self.assertEqual(len(source.split('\n')), 2)

    def test_amazon_growth_metrics_file_is_read_once(self):
        # Its name also ends in DataStore.xml, which once read it a second time.
        path = self.data / 'Dump/data/data/com.amazon.mShop.android.shopping/shared_prefs/MobileGrowthMetricsDataStore.xml'
        path.parent.mkdir(parents=True)
        path.write_text('<map><long name="k" value="1" /></map>', encoding='utf-8')
        Context.set_files_found([str(path)])
        _headers, rows, source = get_amazon_preferences.__wrapped__(Context)
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, str(path))

    def test_launcher_search_history_copies_that_differ_give_the_union(self):
        def prefs(view, keywords):
            path = self.data / view / 'com.sec.android.app.launcher/shared_prefs/pref_search_history.xml'
            path.parent.mkdir(parents=True)
            value = json.dumps(keywords).replace('"', '&quot;')
            path.write_text(f'<map><string name="pref_search_history">{value}</string></map>', encoding='utf-8')
            return str(path)
        files = [prefs('Dump/data/data', ['x', 'y']), prefs('Dump/data/user/0', ['x', 'z'])]
        Context.set_files_found(files)
        _headers, rows, _source = samsungLauncherSearchHistory.__wrapped__(Context)
        self.assertEqual(sorted((row[0], row[1]) for row in rows), [(1, 'x'), (2, 'y'), (2, 'z')])

    def test_badge_damaged_copy_does_not_cost_the_good_copys_rows(self):
        good = self._badge('Dump/data/data', ['a', 'b'])
        bad = self.data / 'Dump/data/user/0/com.sec.android.provider.badge/databases/badge.db'
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'SQLite format 3\x00' + b'\xff' * 4080)
        Context.set_files_found([good, str(bad)])
        _headers, rows, _source = samsungBadgeApps.__wrapped__(Context)
        self.assertEqual(sorted(row[0] for row in rows), ['a', 'b'])

    def test_badge_copy_with_no_rows_is_still_a_source(self):
        files = [self._badge('Dump/data/data', ['a']), self._badge('Dump/data/user/0', [])]
        Context.set_files_found(files)
        _headers, rows, source = samsungBadgeApps.__wrapped__(Context)
        self.assertEqual([row[0] for row in rows], ['a'])
        self.assertEqual(source.split('\n'), files)

    def test_amazon_truncated_state_copy_does_not_cost_the_good_copys_rows(self):
        name = 'com.amazon.mShop.android.shopping/app_mashWebViewState/1700000000123MASHWebFragment1'
        good = self.data / 'Dump/data/data' / name
        good.parent.mkdir(parents=True)
        good.write_bytes(base64.b64encode(gzip.compress(b'\x00https://example.test/one\x00', mtime=0)))
        bad = self.data / 'Dump/data/user/0' / name
        bad.parent.mkdir(parents=True)
        bad.write_bytes(base64.b64encode(gzip.compress(b'\x00https://example.test/two\x00', mtime=0)[:20]))
        Context.set_files_found([str(good), str(bad)])
        _headers, rows, _source = get_amazon_webview_state.__wrapped__(Context)
        self.assertEqual([row[5] for row in rows], ['https://example.test/one'])


if __name__ == '__main__':
    unittest.main()
