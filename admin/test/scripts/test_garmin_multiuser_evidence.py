"""Garmin multi-user reads and the Facebook record keeps token value and device GUID out."""
import json
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from scripts.artifacts import GarminFacebook, GarminJson
from admin.test.scripts.test_history_doclist_all_sources import Context

PKG = 'com.garmin.android.apps.connectmobile'


class TestGarminFacebookEvidence(unittest.TestCase):
    def test_token_value_and_device_guid_stay_out_of_the_rows(self):
        secret_token = 'EAAG0SECRETtokenVALUE0123456789abcdefSECRET'
        secret_guid = 'XZ-SECRET-anonymousAppDeviceGUID-9999'
        token = {"token_string": secret_token, "user_id": "100001234567",
                 "expires_at": 1700000000000, "last_refresh": 1690000000000,
                 "data_access_expiration_time": 1705000000}
        profile = {"id": "100001234567", "name": "Test User", "first_name": "Test"}
        xml = (
            "<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n<map>\n"
            f'  <string name="com.facebook.AccessTokenManager.CachedAccessToken">'
            f'{json.dumps(token)}</string>\n'
            f'  <string name="com.facebook.ProfileManager.CachedProfile">'
            f'{json.dumps(profile)}</string>\n'
            f'  <string name="com.facebook.internal.AnalyticsEvents.anonymousAppDeviceGUID">'
            f'{secret_guid}</string>\n</map>\n')
        with tempfile.TemporaryDirectory() as root:
            p = Path(root, f'data/data/{PKG}/shared_prefs/com.facebook.AccessTokenManager.xml')
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(xml, encoding='utf-8')
            rows = GarminFacebook.get_garminFB.__wrapped__(Context(root, [str(p)]))[1]
            names = {n for n, _ in rows}
            values = [str(v) for _, v in rows]
            # identity and the account id are reported
            self.assertIn(('user_id', '100001234567'), rows)
            self.assertIn(('name', 'Test User'), rows)
            self.assertIn(('id', '100001234567'), rows)
            # the three times are converted to UTC
            self.assertTrue(any(isinstance(v, str) and v.endswith('UTC') for v in values))
            # the token value, the token key, and the device GUID never reach a row
            self.assertNotIn('token_string', names)
            for secret in (secret_token, secret_guid):
                self.assertFalse(any(secret in v for v in values), secret)


class TestGarminJsonMultiUser(unittest.TestCase):
    @staticmethod
    def _make_db(path):
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE json (_id INTEGER, saved_timestamp INTEGER, '
                    'concept_name TEXT, cached_val TEXT)')
        con.executemany('INSERT INTO json VALUES (?,?,?,?)', [
            (1, 1700000000000, 'USER_SETTINGS', '{"units":"metric"}'),
            (2, 1700000000000, 'ALL_DEVICES', '{"numOfDevices":639}'),
            (3, 1700000000000, 'INTELLIGENT_ROLES', '{"profileBasedIndicators":{}}'),
        ])
        con.commit()
        con.close()

    def test_every_user_once_and_catalogue_concepts_excluded(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root)
            user0 = base / f'data/data/{PKG}/databases/gcm_cache.db'
            self._make_db(user0)
            view0 = base / f'data/user/0/{PKG}/databases/gcm_cache.db'
            view0.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(user0, view0)  # storage view of user 0, must collapse
            user10 = base / f'data/user/10/{PKG}/databases/gcm_cache.db'
            self._make_db(user10)
            files = [str(user0), str(view0), str(user10)]
            rows = GarminJson.get_garmin_json.__wrapped__(Context(root, files))[1]
            concepts = [r[2] for r in rows]
            users = {r[4] for r in rows}
            # the server catalogue and indicator concepts are not reported
            self.assertNotIn('ALL_DEVICES', concepts)
            self.assertNotIn('INTELLIGENT_ROLES', concepts)
            # one USER_SETTINGS row per user; the duplicate storage view collapsed
            self.assertEqual(concepts.count('USER_SETTINGS'), 2)
            self.assertEqual(users, {'0', '10'})


if __name__ == '__main__':
    unittest.main()
