"""Hiya artifacts: rows from a made-up Hiya.db.

The tables use the CREATE TABLE text HiyaService 2.13.3 writes. Every value is invented.
"""
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import hiya  # pylint: disable=wrong-import-position

SCHEMA = [
    "CREATE TABLE `caller_ids` (`_id` INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, "
    "`entity_type` TEXT, `phone_number` TEXT NOT NULL, `reputation_level` TEXT, "
    "`display_name` TEXT, `display_location` TEXT, `display_image_url` TEXT, "
    "`attribution_image` TEXT, `attribution_url` TEXT, `attribution_name` TEXT, "
    "`profile_tag` TEXT, `display_line_type` TEXT, `entity_expired_time_millis` INTEGER, "
    "`source_type` TEXT, `last_access_time_millis` INTEGER, `profile_icon_type` TEXT, "
    "`reputation_category_id` INTEGER, `category_name` TEXT, `display_category_name` TEXT, "
    "`line_type_id` TEXT, `display_detail` TEXT, `display_description` TEXT, "
    "`language_tag` TEXT, `display_background_url` TEXT, `display_background_assettype` TEXT)",
    "CREATE TABLE `postevent_data` (`_id` INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, "
    "`type` TEXT NOT NULL, `direction` TEXT NOT NULL, `phone_number` TEXT NOT NULL, "
    "`country_hint` TEXT NOT NULL, `duration` INTEGER NOT NULL, `is_missed` INTEGER NOT NULL, "
    "`is_blocked` INTEGER NOT NULL, `is_contact` INTEGER NOT NULL, `timestamp` INTEGER NOT NULL, "
    "`profile_tag` TEXT NOT NULL, `block_reason` INTEGER NOT NULL)",
]

T0 = 1_700_000_000_000


def make_db(path, events, lookups):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    for statement in SCHEMA:
        con.execute(statement)
    for number, tag, when in events:
        con.execute("INSERT INTO postevent_data (type, direction, phone_number, country_hint, "
                    "duration, is_missed, is_blocked, is_contact, timestamp, profile_tag, "
                    "block_reason) VALUES ('PHONE_CALL', 'INCOMING', ?, 'XX', 12, 0, 0, 0, ?, ?, 0)",
                    (number, when, tag))
    for key, tag, name, source, accessed in lookups:
        con.execute("INSERT INTO caller_ids (entity_type, phone_number, reputation_level, "
                    "display_name, profile_tag, entity_expired_time_millis, source_type, "
                    "last_access_time_millis) VALUES ('UNKNOWN', ?, 'SPAM', ?, ?, ?, ?, ?)",
                    (key, name, tag, accessed + 86_400_000, source, accessed))
    con.commit()
    con.close()


class HiyaTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.files = []

    def tearDown(self):
        shutil.rmtree(self.root)

    def add(self, rel, events, lookups):
        path = self.root / rel / 'databases' / 'Hiya.db'
        make_db(path, events, lookups)
        self.files.append(str(path))
        return path

    def run_artifact(self, name):
        context = SimpleNamespace(get_files_found=lambda: self.files,
                                  get_relative_path=str)
        return getattr(hiya, name).__wrapped__(context)

    def test_event_takes_the_lookup_with_its_profile_tag(self):
        self.add('data/data/com.hiya.star',
                 [('+100', 'tagA', T0), ('+200', '', T0 + 1000), ('+300', 'tagZ', T0 + 2000)],
                 [('900', 'tagA', 'Older name', 'EVENT_PROFILE', T0 - 5000),
                  ('900', 'tagA', 'Newer name', 'EVENT_PROFILE', T0 - 10),
                  ('901', '', 'Untagged', 'EVENT_PROFILE', T0)])
        _, rows, _ = self.run_artifact('hiyaCallEvents')
        self.assertEqual([r[3] for r in rows], ['+100', '+200', '+300'])
        self.assertEqual([r[10] for r in rows], ['Newer name', '', ''])
        self.assertEqual(rows[0][11], 'SPAM')
        self.assertEqual(rows[0][0].year, 2023)
        self.assertEqual(rows[0][4], 12)

    def test_event_ignores_a_non_lookup_row_with_its_tag(self):
        self.add('data/data/com.hiya.star', [('+100', 'tagA', T0)],
                 [('900', 'tagA', 'Looked up', 'EVENT_PROFILE', T0 - 50),
                  ('901', 'tagA', 'Override', 'LOCAL_OVERRIDE', T0)])
        _, rows, _ = self.run_artifact('hiyaCallEvents')
        self.assertEqual(rows[0][10], 'Looked up')

    def test_profile_cache_rows_are_not_lookups(self):
        self.add('data/data/com.hiya.star', [],
                 [('900', 't1', 'Looked up', 'EVENT_PROFILE', T0),
                  ('901', 't2', 'Downloaded', 'PROFILE_CACHE', T0)])
        _, rows, _ = self.run_artifact('hiyaCallerIdLookups')
        self.assertEqual([r[2] for r in rows], ['Looked up'])
        self.assertEqual(rows[0][-3:], ('EVENT_PROFILE', '900', '0'))

    def test_second_user_adds_rows_and_a_second_storage_view_does_not(self):
        one = [('+100', 'a', T0)]
        self.add('data/data/com.hiya.star', one, [('9', 'a', 'N', 'EVENT_PROFILE', T0)])
        self.add('data/user/0/com.hiya.star', one, [('9', 'a', 'N', 'EVENT_PROFILE', T0)])
        self.add('data/user/10/com.hiya.star', one + [('+200', 'b', T0 + 1)],
                 [('9', 'a', 'N', 'EVENT_PROFILE', T0)])
        _, rows, source = self.run_artifact('hiyaCallEvents')
        self.assertEqual(len(rows), 3)
        self.assertEqual(sorted(r[-1] for r in rows), ['0', '10', '10'])
        self.assertEqual(len(source.split('\n')), 2)

    def test_a_differing_storage_copy_adds_only_its_extra_rows(self):
        lookup = [('9', 'a', 'N', 'EVENT_PROFILE', T0)]
        self.add('data/data/com.hiya.star', [('+100', 'a', T0)], lookup)
        self.add('data/user/0/com.hiya.star', [('+100', 'a', T0), ('+300', '', T0 + 5)], lookup)
        _, rows, _ = self.run_artifact('hiyaCallEvents')
        self.assertEqual(sorted(r[3] for r in rows), ['+100', '+300'])
        _, rows, _ = self.run_artifact('hiyaCallerIdLookups')
        self.assertEqual(len(rows), 1)

    def test_sidecars_are_not_opened_as_stores(self):
        path = self.add('data/data/com.hiya.star', [('+1', '', T0)], [])
        wal = Path(str(path) + '-wal')
        wal.write_bytes(b'')
        self.files.append(str(wal))
        _, rows, source = self.run_artifact('hiyaCallEvents')
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, str(path))


if __name__ == '__main__':
    unittest.main()
