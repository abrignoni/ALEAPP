"""Batch 7: store columns appear only when needed, and BRD token transfer records are read."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
# pylint: disable=wrong-import-position
from scripts.artifacts import breadWallet, breezyWeather, bluetoothOpp


def context(root, paths):
    return SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                           get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))


def breezy_db(root, relative, cities):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE locations (latitude, longitude, city, district, country, country_code, '
               'admin1, admin2, timezone, custom_name, current_position, list_order, weather_source, '
               'formatted_id)')
    db.execute('CREATE TABLE weathers (location_formatted_id, refresh_time, main_update_time, '
               'weather_text, weather_code)')
    db.executemany('INSERT INTO locations (city, list_order, formatted_id) VALUES (?, ?, ?)',
                   [(city, n, f'id{n}') for n, city in enumerate(cities)])
    db.commit()
    db.close()
    return path


class StoreColumnTest(unittest.TestCase):
    def test_helper_is_the_same_in_both_modules(self):
        rows = [('a', 'data/user/0/x/db'), ('b', 'data/user/10/x/db')]
        for module in (bluetoothOpp, breezyWeather):
            with self.subTest(module=module.__name__):
                helper = module._name_store  # pylint: disable=protected-access
                self.assertEqual(helper(('V', 'Source File'), rows),
                                 (('V', 'Android User'), [('a', '0'), ('b', '10')]))
                self.assertEqual(helper(('V', 'Source File'), rows[:1]), (('V',), [('a',)]))
                same_user = [('a', 'data/user_de/0/p/db'), ('b', 'data/user_de/0/q/db')]
                self.assertEqual(helper(('V', 'Source File'), same_user),
                                 (('V', 'Source File'), same_user))

    def test_breezy_locations_one_and_two_users(self):
        base = 'org.breezyweather/databases/breezyweather.db'
        with tempfile.TemporaryDirectory() as root:
            one = breezy_db(root, f'data/data/{base}', ['A'])
            headers, rows, _ = breezyWeather.breezyweather_locations.__wrapped__(context(root, [one]))
            self.assertNotIn('Source File', headers)
            self.assertEqual(len(rows), 1)
            two = breezy_db(root, f'data/user/10/{base}', ['B'])
            headers, rows, _ = breezyWeather.breezyweather_locations.__wrapped__(context(root, [one, two]))
            self.assertEqual(headers[-1], 'Android User')
            self.assertEqual(sorted(r[-1] for r in rows), ['0', '10'])


class BreadWalletTest(unittest.TestCase):
    def test_token_transfer_keys_are_read(self):
        with tempfile.TemporaryDirectory() as root:
            path = pathlib.Path(root) / 'data/data/com.breadwallet/databases/platform.db'
            path.parent.mkdir(parents=True)
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE kvStoreTable (key, version, remote_version, thetime, deleted, value)')
            db.executemany('INSERT INTO kvStoreTable VALUES (?, ?, 0, ?, 0, ?)', [
                ('txn2-' + 'a' * 64, 1, 1600000000000, b'x'),
                ('tkxf-' + 'b' * 64, 1, 1600000001000, b'yy'),
                ('wallet-info', 1, 1600000002000, b'z'),
            ])
            db.commit()
            db.close()
            headers, rows, _ = breadWallet.breadwallet_transaction_metadata.__wrapped__(context(root, [path]))
            self.assertEqual(headers[2], 'Key Suffix (after prefix)')
            self.assertEqual(sorted(r[2] for r in rows), ['a' * 64, 'b' * 64])
            self.assertEqual(sorted(r[-1][:5] for r in rows), ['tkxf-', 'txn2-'])

    def test_removed_artifacts_are_gone(self):
        self.assertEqual(sorted(breadWallet.__artifacts_v2__),
                         ['breadwallet_app_state', 'breadwallet_transaction_metadata'])


if __name__ == '__main__':
    unittest.main()
