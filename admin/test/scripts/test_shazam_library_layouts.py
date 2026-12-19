"""Shazam Recognitions reads both library.db layouts: the one with track and artist tables, and
the older one whose tag rows keep the track as JSON. All files and values are made up."""
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import shazam  # pylint: disable=wrong-import-position

DB = 'data/data/com.shazam.android/databases/library.db'


def _current(path):
    db = sqlite3.connect(path)
    db.executescript('''
        CREATE TABLE tag (request_id TEXT, status TEXT, track_key TEXT, lat REAL, lon REAL,
                          location_name TEXT, location_city TEXT, location_country TEXT,
                          timestamp INTEGER, unread INTEGER);
        CREATE TABLE track (track_key TEXT, track_title TEXT, cover_art TEXT);
        CREATE TABLE artist (artist_id TEXT, artist_name TEXT);
        CREATE TABLE apple_artist_track (artist_adam_id TEXT, track_key TEXT);
        CREATE TABLE home_screen_announcement (id TEXT);
        INSERT INTO tag VALUES ('req-1', 'SUCCESSFUL', '111', NULL, NULL, NULL, NULL, NULL,
                                1600000000000, 0);
        INSERT INTO track VALUES ('111', 'Made Up Song', 'https://example.invalid/a.jpg');
        INSERT INTO artist VALUES ('9', 'Made Up Band');
        INSERT INTO apple_artist_track VALUES ('9', '111');
    ''')
    db.commit()
    db.close()


def _older(path):
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE tag (request_id TEXT, status TEXT, track_key TEXT, lat REAL, '
               'lon REAL, location_name TEXT, timestamp INTEGER, unread INTEGER, json TEXT)')
    db.execute('CREATE TABLE artist_track (artist_id TEXT, track_key TEXT)')
    body = json.dumps({'track': {'key': '222', 'title': 'Older Song', 'subtitle': 'Older Band',
                                 'images': {'coverart': 'https://example.invalid/b.jpg'}}})
    db.execute("INSERT INTO tag VALUES ('req-2', 'SUCCESSFUL', '222', NULL, NULL, NULL, "
               "1600000001000, 1, ?)", (body,))
    db.execute("INSERT INTO tag VALUES ('req-3', 'SUCCESSFUL', '333', NULL, NULL, NULL, "
               "1600000002000, 0, 'not json')")
    db.commit()
    db.close()


class ShazamLayouts(unittest.TestCase):
    def _run(self, build, function):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / DB
            path.parent.mkdir(parents=True)
            build(str(path))
            context = SimpleNamespace(
                get_files_found=lambda: [str(path)],
                get_relative_path=lambda p: str(pathlib.Path(p).relative_to(folder)))
            with patch.object(shazam, 'unique_files', lambda c: [str(path)]), \
                    patch.object(shazam, 'logfunc') as log:
                _headers, rows, _source = function.__wrapped__(context)
        return rows, [c.args[0] for c in log.call_args_list]

    def test_current_layout_reads_title_and_artist_from_their_tables(self):
        rows, _logged = self._run(_current, shazam.shazam_recognitions)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1:3], ('Made Up Song', 'Made Up Band'))
        self.assertEqual(rows[0][8:10], ('', ''))

    def test_older_layout_reads_the_tag_json_and_keeps_a_row_that_does_not_parse(self):
        rows, logged = self._run(_older, shazam.shazam_recognitions)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][1:3], ('Older Song', 'Older Band'))
        self.assertEqual(rows[0][13], 'https://example.invalid/b.jpg')
        self.assertEqual(rows[1][1:3], ('', ''))
        self.assertEqual(rows[1][11], '333')
        self.assertFalse(any('no such' in line for line in logged))

    def test_older_layout_logs_the_missing_tables_in_plain_words(self):
        for function in (shazam.shazam_tracks, shazam.shazam_cached_content):
            rows, logged = self._run(_older, function)
            self.assertEqual(rows, [])
            self.assertTrue(any('holds no' in line for line in logged), logged)
            self.assertFalse(any('no such' in line for line in logged), logged)


if __name__ == '__main__':
    unittest.main()
