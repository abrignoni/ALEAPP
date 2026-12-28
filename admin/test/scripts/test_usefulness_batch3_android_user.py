"""Android User separates two users' copies of one app store."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts.androidauto import extract_android_auto  # pylint: disable=wrong-import-position
from scripts.artifacts.appicons import appIcons  # pylint: disable=wrong-import-position
from admin.test.scripts.test_appicons_source_profiles import copy_to, make_database  # pylint: disable=wrong-import-position

CAR_COLUMNS = ('connectiontime INTEGER, manufacturer TEXT, model TEXT, modelyear TEXT, '
               'bluetoothaddress TEXT, wifissid TEXT, wifibssid TEXT, wifipassword TEXT, '
               'headUnitMake TEXT, headUnitModel TEXT, headUnitSoftwareVersion TEXT, '
               'vehicleidclient TEXT')


def context(root, paths):
    return SimpleNamespace(get_files_found=lambda: list(map(str, paths)),
                           get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))


class AndroidUserColumnTest(unittest.TestCase):
    def test_app_icons_rows_carry_each_copys_user(self):
        with tempfile.TemporaryDirectory() as root:
            main, _ = make_database(root)
            user10 = copy_to(main, root, 'data/user/10')
            with patch('scripts.artifacts.appicons.check_in_embedded_media', side_effect=lambda p, d, n: n):
                headers, rows, _ = appIcons.__wrapped__(context(root, [main, user10]))
            self.assertEqual(headers[-1], 'Android User')
            self.assertNotIn('Source File', headers)
            users = [row[-1] for row in rows]
            self.assertEqual(sorted(set(users)), ['0', '10'])
            self.assertEqual(users.count('0'), users.count('10'))

    def test_android_auto_rows_carry_each_copys_user(self):
        with tempfile.TemporaryDirectory() as root:
            paths = []
            for prefix, model in (('data/data', 'A'), ('data/user/10', 'B')):
                path = pathlib.Path(root) / prefix / 'com.google.android.projection.gearhead/databases/carservicedata.db'
                path.parent.mkdir(parents=True)
                con = sqlite3.connect(path)
                con.execute(f'CREATE TABLE allowedcars({CAR_COLUMNS})')
                con.execute(f'CREATE TABLE rejectedcars({CAR_COLUMNS})')
                con.execute('INSERT INTO allowedcars(connectiontime, model) VALUES (1700000000000, ?)', (model,))
                con.commit()
                con.close()
                paths.append(path)
            headers, rows, _ = extract_android_auto.__wrapped__(context(root, paths))
            self.assertEqual(headers[-1], 'Android User')
            self.assertEqual(sorted((row[2], row[-1]) for row in rows), [('A', '0'), ('B', '10')])


if __name__ == '__main__':
    unittest.main()
