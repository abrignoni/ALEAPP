"""allTrails reads databases/alltrails of every Android user.

The databases are synthetic, written here, so no value comes from an extraction. The cases are a
store under data/data and its data/user/0 view read once, a second Android user's store under
data/user/10, a store with none of the tables (no rows, not a source), the path patterns, a map photo
resolved to the extracted picture of its own user, a recorded path naming another user (no picture),
an older build missing three columns, a copy under a folder naming no user not used for a known user's database,
and no copy used when neither the recorded path nor the database names a user.
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import allTrails as module

PACKAGE = 'com.alltrails.alltrails'


def table(con, name, columns, rows):
    con.execute(f'CREATE TABLE {name} ({", ".join(columns)})')
    marks = ', '.join('?' * len(columns))
    con.executemany(f'INSERT INTO {name} ({", ".join(columns)}) VALUES ({marks})', rows)


class AllTrailsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, prefix):
        path = self.root / prefix / PACKAGE / 'databases' / 'alltrails'
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _database(self, prefix, user):
        path = self._path(prefix)
        # user 10 gets its own values under the same record IDs, so a row is traced to its store by value too
        lat, name, user_name = (39500000, 'Evening walk', 'walker') if user == 10 else (38500000, 'Morning hike', 'hiker')
        con = sqlite3.connect(path)
        table(con, 'trackpoints', ('_id', 'time', 'lat', 'lng', 'elevation', 'accuracy', 'speed', 'bearing',
                                   'systemtime', 'track_id', 'segment_id', 'map_id', 'connectivity'),
              [(1, 1700000000123, lat, -120200000, 100.0, 5.0, 1.5, 90.0, 1700000001000, 5, 1, 7, None)])
        table(con, 'maps', ('_id', 'created_at', 'name', 'user_id', 'type', 'activity_id', 'privacy_level',
                            'data_uid'),
              [(7, '2023-11-14T22:13:20Z', name, 1, 'track', 3, 'urn:private', 'uid-1')])
        table(con, 'lines', ('_id', 'map_id', 'line_geo_stats_id'), [(5, 7, 1)])
        table(con, 'line_geo_stats', ('_id', 'time_start', 'time_end', 'distance_total', 'elevation_gain',
                                      'elevation_loss', 'elevation_min', 'elevation_max', 'speed_average',
                                      'time_moving', 'time_total'),
              [(1, 1700000000000, 1700000100000, 150.0, 10, 5, 90, 110, 1.5, 100, 100)])
        table(con, 'users', ('_id', 'remote_id', 'user_name', 'first_name', 'last_name', 'location_id', 'pro',
                             'metric', 'review_count', 'follower_count', 'following_count', 'track_count',
                             'photo_count', 'garmin_connected', 'facebook_connected', 'referral_link', 'slug'),
              [(1, 1001, user_name, 'Alpha', 'Tester', 1, 1, 0, 2, 3, 4, 1, 1, 0, None, None, 'hiker-slug')])
        table(con, 'locations', ('_id', 'lat', 'lng', 'city', 'region', 'country_name', 'postal_code'),
              [(1, 38.5, -120.2, 'Town', 'State', 'Country', '00000')])
        local = f'/storage/emulated/{user}/Android/data/{PACKAGE}/files/Pictures/p.jpg'
        table(con, 'map_photos', ('_id', 'created_at', 'local_path', 'title', 'description', 'map_id',
                                  'location_id', 'remote_id', 'like_count'),
              [(1, '2023-11-14T22:14:00Z', local, 'View', None, 7, 1, 55, 0)])
        table(con, 'trail_photos', ('id', 'created_at', 'local_path', 'title', 'description', 'location_id',
                                    'remote_id', 'like_count'),
              [(2, '2023-11-15T08:00:00Z', None, 'Trail', None, None, 66, 1)])
        con.commit()
        con.close()
        return str(path)

    def _picture(self, user):
        path = self.root / f'data/media/{user}/Android/data/{PACKAGE}/files/Pictures/p.jpg'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b'\xff\xd8\xff\xe0' + bytes(16))
        return str(path)

    def _run(self, function, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'check_in_media', side_effect=lambda path, name: path) as media:
            headers, rows, source = function.__wrapped__(context)
        return headers, rows, source, media

    def _stores(self):
        return [self._database('data/data', 0), self._database('data/user/0', 0),
                self._database('data/user/10', 10)]

    def test_patterns_take_the_database_and_its_sidecars_only(self):
        paths = module.__artifacts_v2__['alltrails_trackpoints']['paths']
        for relative in (f'data/data/{PACKAGE}/databases/alltrails',
                         f'data/user/10/{PACKAGE}/databases/alltrails-wal'):
            self.assertTrue(any(fnmatch.fnmatch('x/' + relative, p) for p in paths), relative)
        decoy = f'data/data/{PACKAGE}/files/databases/backup/x/alltrails'
        self.assertFalse(any(fnmatch.fnmatch('x/' + decoy, p) for p in paths))

    def test_every_user_is_read_and_a_duplicate_view_once(self):
        files = self._stores()
        for function in (module.alltrails_trackpoints, module.alltrails_recorded_activities,
                         module.alltrails_user):
            headers, rows, source, _ = self._run(function, files)
            # the time column first, Android User after it; with no time column Android User first
            user = 0 if function is module.alltrails_user else 1
            self.assertEqual(headers[user], 'Android User', function.__name__)
            self.assertEqual(sorted(row[user] for row in rows), ['0', '10'], function.__name__)
            value = {module.alltrails_trackpoints: ({'0': 38.5, '10': 39.5}, 2),
                     module.alltrails_recorded_activities: ({'0': 'Morning hike', '10': 'Evening walk'}, 2),
                     module.alltrails_user: ({'0': 'hiker', '10': 'walker'}, 1)}[function]
            self.assertEqual({row[user]: row[value[1]] for row in rows}, value[0], function.__name__)
            self.assertEqual(len(source.split('\n')), 2, function.__name__)
            self.assertNotIn('/user/0/', source.replace('\\', '/'))

    def test_columns_keep_their_values_after_the_user(self):
        store = [self._database('data/user/10', 10)]
        _, rows, _, _ = self._run(module.alltrails_trackpoints, store)
        self.assertEqual(rows[0][2:4], (39.5, -120.2))
        self.assertEqual(rows[0][0].isoformat(), '2023-11-14T22:13:20.123000+00:00')
        _, rows, _, _ = self._run(module.alltrails_recorded_activities, store)
        self.assertEqual(rows[0][2:4], ('Evening walk', 'walker'))
        self.assertEqual(rows[0][-3:], (5, 'uid-1', 7))

    def test_a_store_without_the_tables_gives_no_rows_and_is_not_a_source(self):
        empty = self._path('data/user/11')
        sqlite3.connect(empty).close()
        files = [self._database('data/data', 0), str(empty)]
        for function in (module.alltrails_trackpoints, module.alltrails_recorded_activities,
                         module.alltrails_photos, module.alltrails_user):
            _, rows, source, _ = self._run(function, files)
            user = 0 if function is module.alltrails_user else 1
            self.assertEqual({row[user] for row in rows}, {'0'}, function.__name__)
            self.assertEqual(len(source.split('\n')), 1, function.__name__)
            self.assertNotIn('/user/11/', source.replace('\\', '/'), function.__name__)

    def test_an_older_build_keeps_its_rows_with_the_missing_columns_blank(self):
        # pixel3_a12's build: no maps.privacy_level, no users.referral_link, trail_photos keyed _id
        path = self._database('data/data', 0)
        con = sqlite3.connect(path)
        con.execute('ALTER TABLE maps DROP COLUMN privacy_level')
        con.execute('ALTER TABLE users DROP COLUMN referral_link')
        con.execute('ALTER TABLE trail_photos RENAME COLUMN id TO _id')
        con.commit()
        con.close()
        _, rows, _, _ = self._run(module.alltrails_recorded_activities, [path])
        self.assertEqual((rows[0][2], rows[0][16]), ('Morning hike', None))
        headers, rows, _, _ = self._run(module.alltrails_user, [path])
        self.assertEqual((rows[0][1], rows[0][headers.index('Referral Link')]), ('hiker', ''))
        _, rows, _, _ = self._run(module.alltrails_photos, [path])
        self.assertIn(('trail_photos', 2), [(row[12], row[13]) for row in rows])

    def test_photos_take_the_picture_of_their_own_user(self):
        files = self._stores() + [self._picture(0), self._picture(10)]
        headers, rows, source, media = self._run(module.alltrails_photos, files)
        self.assertEqual(headers[:2], ('Created', 'Android User'))
        by_source = sorted((row[1], row[12]) for row in rows)
        self.assertEqual(by_source, [('0', 'map_photos'), ('0', 'trail_photos'),
                                     ('10', 'map_photos'), ('10', 'trail_photos')])
        for row in rows:
            if row[12] == 'map_photos':
                self.assertIn(f'media/{row[1]}/', row[2].replace('\\', '/'))
                self.assertEqual(row[4:6], (38.5, -120.2))
            else:
                self.assertEqual(row[2], '')
        self.assertEqual(media.call_count, 2)
        self.assertEqual(len(source.split('\n')), 2)

    def test_package_export_uses_the_user_named_by_the_photo_path(self):
        store = self._database('apps', 10)
        own = self._picture(10)
        _, rows, _, _ = self._run(module.alltrails_photos, [store, self._picture(0), own])
        photo = next(row for row in rows if row[12] == 'map_photos')
        self.assertEqual(photo[1], '')
        self.assertEqual(photo[2], own)

    def test_a_path_naming_another_user_gets_no_picture(self):
        stale = self._database('data/user/10', 10)
        con = sqlite3.connect(stale)
        con.execute('UPDATE map_photos SET local_path = ?',
                    (f'/storage/emulated/0/Android/data/{PACKAGE}/files/Pictures/p.jpg',))
        con.commit()
        con.close()
        _, rows, _, media = self._run(module.alltrails_photos, [stale, self._picture(0)])
        photo = next(row for row in rows if row[12] == 'map_photos')
        self.assertEqual((photo[1], photo[2], photo[3]), ('10', '', 'p.jpg'))
        self.assertTrue(photo[14].startswith('/storage/emulated/0/'))
        self.assertEqual(media.call_count, 0)

    def test_a_copy_naming_no_user_is_not_used_for_a_known_user(self):
        stale = self._database('data/user/10', 10)
        con = sqlite3.connect(stale)
        con.execute('UPDATE map_photos SET local_path = ?', (f'/Android/data/{PACKAGE}/files/Pictures/p.jpg',))
        con.commit()
        con.close()
        unscoped = self.root / f'sdcard/Android/data/{PACKAGE}/files/Pictures/p.jpg'
        unscoped.parent.mkdir(parents=True, exist_ok=True)
        unscoped.write_bytes(b'\xff\xd8\xff\xe0' + bytes(16))
        _, rows, _, media = self._run(module.alltrails_photos, [stale, str(unscoped)])
        photo = next(row for row in rows if row[12] == 'map_photos')
        self.assertEqual((photo[1], photo[2], photo[3]), ('10', '', 'p.jpg'))
        self.assertEqual(media.call_count, 0)
        _, rows, _, media = self._run(module.alltrails_photos, [stale, str(unscoped), self._picture(10)])
        self.assertIn('media/10/', next(row for row in rows if row[12] == 'map_photos')[2].replace('\\', '/'))

    def test_no_user_from_the_path_or_the_database_uses_no_copy(self):
        # pylint: disable=protected-access
        # a lone copy of unknown ownership: the resolver before the ownership guard would have used it
        pictures = module._pictures([str(self.root / f'sdcard/Android/data/{PACKAGE}/files/Pictures/p.jpg')])
        self.assertIsNone(module._resolve_picture(pictures, f'/Android/data/{PACKAGE}/files/Pictures/p.jpg'))

    def test_user_display_name_handles_integer_name_parts(self):
        path = self._database('data/data', 0)
        con = sqlite3.connect(path)
        con.execute('DELETE FROM users')
        con.executemany(
            'INSERT INTO users (_id, remote_id, user_name, first_name, last_name, location_id, pro, '
            'metric, review_count, follower_count, following_count, track_count, photo_count, '
            'garmin_connected, facebook_connected, referral_link, slug) '
            'VALUES (?, ?, ?, ?, ?, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, NULL, ?)',
            [
                (1, 1001, 'u1', 'Jane', 1234, 'u1'),
                (2, 1002, 'u2', 5678, None, 'u2'),
                (3, 1003, 'u3', 0, 42, 'u3'),
                (4, 1004, 'u4', '', None, 'u4'),
            ],
        )
        con.commit()
        stored_types = {
            row[0]: (row[1], row[2])
            for row in con.execute('SELECT user_name, typeof(first_name), typeof(last_name) FROM users')
        }
        self.assertEqual(
            stored_types,
            {
                'u1': ('text', 'integer'),
                'u2': ('integer', 'null'),
                'u3': ('integer', 'integer'),
                'u4': ('text', 'null'),
            },
        )
        con.close()
        headers, rows, _, _ = self._run(module.alltrails_user, [path])
        name_idx = headers.index('Display Name')
        user_idx = headers.index('User Name')
        by_user = {row[user_idx]: row[name_idx] for row in rows}
        self.assertEqual(by_user, {'u1': 'Jane 1234', 'u2': '5678', 'u3': '0 42', 'u4': ''})


if __name__ == '__main__':
    unittest.main()
