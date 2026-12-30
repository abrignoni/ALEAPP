"""The Facebook app lists: which preferences are shown, and every store read once."""
import json
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from scripts.artifacts import facebookApp

KATANA = 'data/data/com.facebook.katana/databases'


class Context:
    def __init__(self, root, files):
        self.root, self.files = Path(root), [str(f) for f in files]

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root))

    def get_seeker(self):
        return None


def build(path, script, rows=()):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript(script)
    for sql, values in rows:
        db.execute(sql, values)
    db.commit()
    db.close()
    return path


def prefs(path, values):
    return build(path, 'CREATE TABLE preferences(key TEXT, type INTEGER, value TEXT)',
                 [('INSERT INTO preferences VALUES(?,1,?)', item) for item in values.items()])


def run(root, files, name):
    headers, rows, source = getattr(facebookApp, name).__wrapped__(Context(root, files))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows], source


PREFS = {
    '/fb_android/last_login_time': '1700000000000',
    '/growth/last_coldstart_timestamp': '0',
    '/device_gmail_address': 'someone@example.com',
    '/auth/auth_device_based_login_credentials/42': json.dumps(
        {'uid': '42', 'full_name': 'A Name', 'time': 1700000100, 'nonce': 'SECRET-A', 'lop_nonce': 'SECRET-B'}),
    '/orca_accounts/saved_account/43': json.dumps({'uid': '43', 'name': 'B Name'}),
    '/orca_accounts/saved_account/44': '{cut',
    '/fbns_lite/token': 'SECRET-C',
}


class TestFacebookApp(unittest.TestCase):
    def test_preferences_show_the_selection_and_no_secret(self):
        with tempfile.TemporaryDirectory() as directory:
            path = prefs(Path(directory)/KATANA/'prefs_db', PREFS)
            with patch.object(facebookApp, 'logfunc') as log:
                rows, source = run(directory, [path], 'facebookAppPreferences')
            self.assertEqual(source, str(path))
            self.assertEqual({r['Record'] for r in rows}, {
                'Last login time', 'Device Gmail address', 'Saved login on this device', 'Saved Messenger account'})
            self.assertNotIn('SECRET', str(rows) + str(log.call_args_list))
            by_record = {r['Record']: r for r in rows}
            self.assertEqual(by_record['Last login time']['Time'].timestamp(), 1700000000)
            saved = by_record['Saved login on this device']
            self.assertEqual((saved['Time'].timestamp(), saved['Value'], saved['Facebook ID']),
                             (1700000100, 'A Name', '42'))
            self.assertEqual(log.call_count, 1)

    def test_copies_users_and_a_damaged_store(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = prefs(root/KATANA/'prefs_db', PREFS)
            same = root/'data/user/0/com.facebook.katana/databases/prefs_db'
            same.parent.mkdir(parents=True)
            shutil.copy2(first, same)
            changed = prefs(root/'data_mirror/data_ce/null/0/com.facebook.katana/databases/prefs_db',
                            {**PREFS, '/fb_android/last_login_time': '1700000999000'})
            second = prefs(root/'data/user/10/com.facebook.katana/databases/prefs_db', PREFS)
            damaged = root/'data/data/com.facebook.orca/databases/prefs_db'
            damaged.parent.mkdir(parents=True)
            damaged.write_bytes(b'not a database' * 500)
            missing = root/'data/user/11/com.facebook.orca/databases/prefs_db'
            with patch.object(facebookApp, 'logfunc'):
                rows, _source = run(root, [first, same, changed, second, damaged, missing], 'facebookAppPreferences')
            # 4 shared rows, the one that differs in the third copy, and user 10's own 4
            self.assertEqual(sum(r['Android User'] == '0' for r in rows), 5)
            self.assertEqual(sum(r['Android User'] == '10' for r in rows), 4)

    def test_rollback_copy_and_a_file_opened_alone(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            live = prefs(root/KATANA/'prefs_db', PREFS)
            rollback = prefs(root/'data/misc_ce/0/rollback/7/com.facebook.katana/databases/prefs_db',
                             {**PREFS, '/fbns_lite/last_push_time': '1700000500000'})
            with patch.object(facebookApp, 'logfunc'):
                rows, _source = run(root, [live, rollback], 'facebookAppPreferences')
                self.assertEqual(sorted(r['Record'] for r in rows if r['Android User'] == ''), ['Last push time'])
                self.assertEqual(len(rows), 5)
                alone = prefs(root/'alone/prefs_db', PREFS)
                rows, _source = run(root, [alone], 'facebookAppPreferences')
            self.assertEqual({(r['App'], r['Android User']) for r in rows}, {('', '')})
            self.assertEqual(len(rows), 4)

    def test_feed_media_and_account(self):
        with tempfile.TemporaryDirectory() as directory:
            path = build(Path(directory)/KATANA/'ssus.42.android_facebook_newsfeed_db', '''
                CREATE TABLE home_stories(fetched_at,feed_type,seen_state,dedup_key);
                INSERT INTO home_stories VALUES(1700000000000,'top_stories',0,'a');
                INSERT INTO home_stories VALUES(1700000001000,'top_stories',1,'b');
                CREATE TABLE home_stories_media(dedup_key,media_type,media_id);
                INSERT INTO home_stories_media VALUES('a','PHOTO','https://example.com/1');
                INSERT INTO home_stories_media VALUES('a','PHOTO','https://example.com/2');
                INSERT INTO home_stories_media VALUES('a','VIDEO',77);''')
            rows, _source = run(directory, [path], 'facebookAppFeedCache')
            self.assertEqual([(r['Dedup Key'], r['Media'], r['Account ID']) for r in rows],
                             [('b', '', '42'), ('a', 'PHOTO: 2, VIDEO: 1', '42')])
            self.assertEqual(rows[1]['Media Links and IDs'], 'https://example.com/1\nhttps://example.com/2\n77')


if __name__ == '__main__':
    unittest.main()
