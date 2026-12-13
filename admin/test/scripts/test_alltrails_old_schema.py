"""AllTrails reads both the current schema and the older one without optional columns."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import allTrails  # pylint: disable=wrong-import-position


def _build(root, old):
    path = pathlib.Path(root) / 'data/data/com.alltrails.alltrails/databases/alltrails'
    path.parent.mkdir(parents=True)
    db = sqlite3.connect(path)
    privacy = '' if old else ', privacy_level'
    referral = '' if old else ', referral_link'
    photo_key = '_id' if old else 'id'
    db.executescript(f'''
        CREATE TABLE maps (_id INTEGER PRIMARY KEY, created_at, name, user_id, type,
                           activity_id, data_uid{privacy});
        CREATE TABLE users (_id INTEGER PRIMARY KEY, user_name, first_name, last_name,
                            remote_id, location_id, pro, metric, review_count,
                            follower_count, following_count, track_count, photo_count,
                            garmin_connected, facebook_connected, slug{referral});
        CREATE TABLE lines (_id INTEGER PRIMARY KEY, map_id, line_geo_stats_id);
        CREATE TABLE line_geo_stats (_id INTEGER PRIMARY KEY, time_start, time_end,
                                     distance_total, elevation_gain, elevation_loss,
                                     elevation_min, elevation_max, speed_average,
                                     time_moving, time_total);
        CREATE TABLE locations (_id INTEGER PRIMARY KEY, lat, lng, city, region,
                                country_name, postal_code);
        CREATE TABLE trail_photos ({photo_key} INTEGER PRIMARY KEY, created_at, local_path,
                                   title, description, location_id, remote_id, like_count);
    ''')
    db.execute('INSERT INTO users (_id, user_name, slug) VALUES (1, ?, ?)', ('user', 'slug'))
    db.execute('INSERT INTO maps (_id, created_at, name, user_id, type, data_uid) '
               'VALUES (1, ?, ?, 1, ?, ?)', ('created', 'map', 'track', 'uid'))
    db.execute(f'INSERT INTO trail_photos ({photo_key}, created_at, remote_id, like_count) '
               'VALUES (7, ?, 3, 0)', ('created',))
    db.commit()
    db.close()
    return [str(path)]


class AllTrailsOldSchemaTest(unittest.TestCase):
    def run_all(self, old):
        with tempfile.TemporaryDirectory() as root:
            files = _build(root, old)
            context = SimpleNamespace(get_files_found=lambda: files,  # the module names each store's Android User
                                      get_relative_path=lambda path: pathlib.Path(path).relative_to(root).as_posix())
            with patch('scripts.ilapfuncs.logfunc'):
                return (allTrails.alltrails_recorded_activities.__wrapped__(context),
                        allTrails.alltrails_user.__wrapped__(context),
                        allTrails.alltrails_photos.__wrapped__(context))

    def check(self, old):
        (a_head, activities, _), (u_head, users, _), (p_head, photos, _) = self.run_all(old)
        self.assertEqual(len(activities), 1)
        self.assertEqual(activities[0][a_head.index('Name')], 'map')
        self.assertEqual(len(users), 1)
        self.assertEqual(users[0][u_head.index('User Name')], 'user')
        self.assertEqual(len(photos), 1)
        self.assertEqual(photos[0][p_head.index('Record ID')], 7)
        return activities[0][a_head.index('Privacy Level (as stored)')], \
            users[0][u_head.index('Referral Link')]

    def test_current_schema(self):
        self.check(old=False)

    def test_older_schema_without_optional_columns(self):
        privacy, referral = self.check(old=True)
        self.assertIsNone(privacy)
        self.assertEqual(referral, '')


if __name__ == '__main__':
    unittest.main()
