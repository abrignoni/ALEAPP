"""Google Photos cache/trash media resolves within one Android user, never across users
or through an empty (rollback-snapshot) owner."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts.googlePhotos import (  # pylint: disable=wrong-import-position
    _media_by_user_and_name, _media_for)


class _Ctx:
    def get_relative_path(self, path):
        return path


PHOTOS = 'com.google.android.apps.photos'
# Two live users hold a glide_cache file with the same name; two rollback snapshots
# (one per user) hold another shared name.
FILES = [
    f'data/data/{PHOTOS}/cache/glide_cache/AAA',                 # live user 0
    f'data/user/10/{PHOTOS}/cache/glide_cache/AAA',              # live user 10, same name
    f'data/misc_ce/0/rollback/5/{PHOTOS}/cache/glide_cache/BBB',   # snapshot user 0
    f'data/misc_ce/10/rollback/5/{PHOTOS}/cache/glide_cache/BBB',  # snapshot user 10, same name
    f'data/data/{PHOTOS}/databases/local_trash.db',             # a db, not media
]


class TestMediaIndex(unittest.TestCase):
    def setUp(self):
        self.index = _media_by_user_and_name(FILES, _Ctx())

    def test_live_users_keep_their_own_file(self):
        self.assertEqual(self.index[('0', 'AAA')], f'data/data/{PHOTOS}/cache/glide_cache/AAA')
        self.assertEqual(self.index[('10', 'AAA')], f'data/user/10/{PHOTOS}/cache/glide_cache/AAA')
        # same file name, two users, two different files
        self.assertNotEqual(self.index[('0', 'AAA')], self.index[('10', 'AAA')])

    def test_snapshot_files_are_not_indexed(self):
        # android_user() returns '' for a rollback-snapshot path; such files must not
        # become a match target, or the empty owner would group both users together.
        self.assertFalse([k for k in self.index if k[0] == ''])
        self.assertNotIn(('0', 'BBB'), self.index)
        self.assertNotIn(('10', 'BBB'), self.index)

    def test_db_file_is_skipped(self):
        self.assertFalse([k for k in self.index if k[1] == 'local_trash.db'])

    def test_empty_owner_resolves_nothing(self):
        # a database read from a snapshot (owner '') must resolve no media
        self.assertEqual(_media_for(self.index, '', 'BBB'), '')

    def test_empty_or_missing_name_resolves_nothing(self):
        self.assertEqual(_media_for(self.index, '0', ''), '')
        self.assertEqual(_media_for(self.index, '0', 'MISSING'), '')


if __name__ == '__main__':
    unittest.main()
