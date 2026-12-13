"""spotify_search_history reads the history table of Spotify's main-search-database.

Every value is invented. The two table layouts are the ones seen on public images: the newer one
with artist_uris and is_verified, and the older one (user_version 2) without them. The cases are
one user's database under two storage spellings (read once), a second Android user on the older
layout (its own rows, blank Artist URIs and Verified), a decoy package with the same file (not
matched by the paths), the time conversion and order, and a database with no history table.
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import Spotify as module

PKG = 'com.spotify.music'
NEW = ('CREATE TABLE history (uri TEXT NOT NULL, title TEXT NOT NULL, subtitle TEXT, '
       'image_uri TEXT, video_image_uri TEXT, type TEXT NOT NULL, explicit INTEGER, '
       'preview_id TEXT, mogef19 INTEGER, disabled INTEGER, artist_uris TEXT, '
       'timestamp INTEGER NOT NULL, has_video INTEGER, is_verified INTEGER, PRIMARY KEY(uri))')
OLD = ('CREATE TABLE history (uri TEXT NOT NULL, title TEXT NOT NULL, subtitle TEXT, '
       'image_uri TEXT, type TEXT NOT NULL, explicit INTEGER, preview_id TEXT, mogef19 INTEGER, '
       'disabled INTEGER, timestamp INTEGER NOT NULL, PRIMARY KEY(uri))')

MS_OLDER = 1700000000000  # 2023-11-14 22:13:20 UTC
MS_NEWER = 1700000600500  # 2023-11-14 22:23:20.500 UTC


class SpotifySearchHistoryTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, prefix, schema, rows, package=PKG, version=6):
        path = self.root / prefix / package / 'databases' / 'main-search-database'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute(schema)
        db.execute(f'PRAGMA user_version = {version}')
        for row in rows:
            db.execute(f"INSERT INTO history ({', '.join(row)}) VALUES "
                       f"({', '.join('?' for _ in row)})", tuple(row.values()))
        db.commit()
        db.close()
        return str(path)

    def _run(self, paths):
        context = SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            result = module.spotify_search_history.__wrapped__(context)
        return result, log

    def _matched(self, paths):
        globs = module.__artifacts_v2__['spotify_search_history']['paths']
        return [p for p in paths if any(fnmatch.fnmatch(p, g) for g in globs)]

    def test_paths_take_the_database_and_its_sidecars_only_for_spotify(self):
        globs = module.__artifacts_v2__['spotify_search_history']['paths']
        for name in ('main-search-database', 'main-search-database-wal'):
            self.assertTrue(any(fnmatch.fnmatch(f'x/data/data/{PKG}/databases/{name}', g)
                                for g in globs), name)
        self.assertFalse(any(fnmatch.fnmatch('x/data/data/com.fake.music/databases/'
                                             'main-search-database', g) for g in globs))

    def test_two_views_read_once_second_user_and_decoy(self):
        new_rows = [
            {'uri': 'spotify:artist:AAA', 'title': 'Artist A', 'subtitle': 'Artist',
             'type': 'ARTIST', 'explicit': 0, 'artist_uris': '[]', 'timestamp': MS_OLDER,
             'is_verified': 1},
            {'uri': 'spotify:album:BBB', 'title': 'Album B', 'subtitle': 'Album',
             'type': 'ALBUM', 'explicit': 1, 'artist_uris': '["spotify:artist:AAA"]',
             'timestamp': MS_NEWER, 'is_verified': 0},
        ]
        old_rows = [{'uri': 'spotify:playlist:CCC', 'title': 'List C', 'subtitle': 'Playlist',
                     'type': 'PLAYLIST', 'explicit': None, 'timestamp': MS_OLDER}]
        paths = [
            self._db('data/data', NEW, new_rows),
            self._db('data/user/0', NEW, new_rows),
            self._db('data/user/10', OLD, old_rows, version=2),
            self._db('data/data', NEW, new_rows, package='com.fake.music'),
        ]
        (headers, rows, sources), _log = self._run(self._matched(paths))
        self.assertEqual(len(headers), 9)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0][0], datetime(2023, 11, 14, 22, 23, 20, 500000, tzinfo=timezone.utc))
        self.assertEqual(rows[0][1:], ('Album B', 'Album', 'ALBUM', 'spotify:album:BBB',
                                       '["spotify:artist:AAA"]', 1, 0, '0'))
        second_user = [r for r in rows if r[8] == '10']
        self.assertEqual(len(second_user), 1)
        self.assertEqual(second_user[0][1], 'List C')
        self.assertIsNone(second_user[0][5])
        self.assertIsNone(second_user[0][7])
        self.assertNotIn('com.fake.music', sources)
        self.assertEqual(len(sources.split('\n')), 2)

    def test_differing_copies_of_one_database_report_shared_rows_once(self):
        shared = {'uri': 'spotify:artist:AAA', 'title': 'Artist A', 'type': 'ARTIST',
                  'timestamp': MS_OLDER}
        extra = {'uri': 'spotify:track:DDD', 'title': 'Track D', 'type': 'TRACK',
                 'timestamp': MS_NEWER}
        paths = [self._db('data/data', NEW, [shared]),
                 self._db('data/user/0', NEW, [shared, extra])]
        (_headers, rows, _sources), _log = self._run(self._matched(paths))
        self.assertEqual(sorted(r[1] for r in rows), ['Artist A', 'Track D'])

    def test_database_without_history_table_logs_and_gives_no_rows(self):
        path = self.root / 'data/data' / PKG / 'databases' / 'main-search-database'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE other (x INTEGER)')
        db.commit()
        db.close()
        (_headers, rows, sources), log = self._run([str(path)])
        self.assertEqual(rows, [])
        self.assertEqual(sources, '')
        self.assertTrue(any('no history table' in str(c) for c in log.call_args_list))


if __name__ == '__main__':
    unittest.main()
