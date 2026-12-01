"""AccuWeather rows say which user and which copy (live or a rollback snapshot) they came from."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import accuWeather  # noqa: E402  pylint: disable=wrong-import-position

TAIL = 'com.accuweather.android/files/datastore/SETTINGS_LOCATION_PREFERENCES.preferences_pb'


class UserAndCopy(unittest.TestCase):

    def test_live_under_data_data(self):
        self.assertEqual(accuWeather._user_and_copy('data/data/' + TAIL), ('0', 'live'))  # pylint: disable=protected-access

    def test_live_second_user(self):
        self.assertEqual(accuWeather._user_and_copy('data/user/10/' + TAIL), ('10', 'live'))  # pylint: disable=protected-access

    def test_rollback_snapshot(self):
        self.assertEqual(accuWeather._user_and_copy('data/misc_ce/10/rollback/123/' + TAIL),  # pylint: disable=protected-access
                         ('10', 'rollback 123'))

    def test_two_snapshots_differ(self):
        first = accuWeather._user_and_copy('data/misc_ce/0/rollback/1/' + TAIL)  # pylint: disable=protected-access
        second = accuWeather._user_and_copy('data/misc_ce/0/rollback/2/' + TAIL)  # pylint: disable=protected-access
        self.assertNotEqual(first, second)


if __name__ == '__main__':
    unittest.main()
