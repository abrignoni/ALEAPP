"""Google app podcast artifacts, run over protobuf files and a cache database built here.

Every file and blob is written by this test from the field layout the module reads, so
nothing in them came from a device and the expected rows are worked out from what was
written.
"""
from datetime import datetime, timezone
import fnmatch
from pathlib import Path
import sqlite3
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import googleQuickSearchboxPodcasts as module  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position

PACKAGE = 'com.google.android.googlequicksearchbox'
STORE = 'files/podcasts/local_proto_storage'
PLAYER = 'files/velour/feature_data/wernicke_player'
CREATE = ('CREATE TABLE cache_table(request_data BLOB PRIMARY KEY, response_data BLOB NOT NULL, '
          'write_ms INTEGER NOT NULL, access_ms INTEGER NOT NULL, invalid_flag INTEGER NOT NULL DEFAULT 0)')


def varint(value):
    out = bytearray()
    while True:
        out.append((value & 0x7f) | (0x80 if value > 0x7f else 0))
        value >>= 7
        if not value:
            return bytes(out)


def number(field, value):
    return varint(field << 3) + varint(value)


def block(field, payload):
    if isinstance(payload, str):
        payload = payload.encode('utf-8')
    return varint(field << 3 | 2) + varint(len(payload)) + payload


def fixed32(field, value):
    return varint(field << 3 | 5) + struct.pack('<f', value)


def episode(title, duration, published, episode_id, show=None, feed='https://feed.example/rss'):
    out = (block(1, title) + block(3, f'https://audio.example/{episode_id}.m4a') + number(5, duration)
           + number(7, published) + block(11, episode_id) + block(27, feed))
    if show is not None:
        out += block(20, block(1, show) + block(7, feed))
    return out


def favorites(*shows):
    return b''.join(block(3, block(1, title) + block(4, 'https://feed.example/rss') + block(9, author)
                              + block(10, 'https://show.example/') + block(15, inner))
                    for title, author, inner in shows)


def downloads(*records):
    return b''.join(block(1, number(1, 3) + block(2, block(7, inner)) + block(6, local) + number(7, size)
                              + number(8, later) + number(10, first))
                    for inner, local, size, first, later in records)


def queue(*episode_ids):
    entries = b''.join(block(1, block(2, 'https://feed.example/rss') + block(3, 'cluster') + block(4, episode_id))
                       for episode_id in episode_ids)
    return entries + number(2, len(episode_ids)) + number(3, 0)


def progress(show, *entries):
    inner = b''.join(block(2, block(1, episode_id) + number(2, position) + number(3, 0) + number(5, time_ms)
                              + fixed32(6, fraction))
                     for episode_id, position, time_ms, fraction in entries)
    return block(1, block(1, 'cluster') + inner + block(4, block(1, show))) + number(3, 1700000000000)


def account_data(name):
    account = block(1, 'x') + block(2, 'Display') + block(3, name) + block(7, 'google')
    return number(1, 4) + block(2, number(1, 3) + block(2, number(1, 3) + block(2, account)) + number(3, 1))


def cached_episode(episode_id, title, duration, show):
    request = block(2, block(1, block(1, 'https://feed.example/rss') + block(3, episode_id)))
    inner = block(1, title) + number(5, duration) + block(20, block(1, show))
    return request, block(2, block(1, number(1, 1) + block(2, inner)))


def utc(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc)


class PodcastTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / 'data'
        self.files = []
        Context.clear()
        Context.set_data_folder(str(self.root))
        Context.set_report_folder(str(Path(folder.name)))
        self.addCleanup(Context.set_data_folder, None)
        self.addCleanup(Context.clear)
        quiet = patch.object(module, 'logfunc')
        self.logged = quiet.start()
        self.addCleanup(quiet.stop)

    def put(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.files.append(str(path))
        return str(path)

    def database(self, relative, rows):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(str(path))
        connection.execute(CREATE)
        connection.executemany('INSERT INTO cache_table VALUES (?, ?, ?, ?, 0)', rows)
        connection.commit()
        connection.close()
        self.files.append(str(path))
        return str(path)

    def run_artifact(self, function):
        Context.set_files_found(list(self.files))
        return function.__wrapped__(Context)

    def build(self, view='data/data', account='owner@example.com'):
        base = f'{view}/{PACKAGE}'
        self.put(f'{base}/{STORE}/{account}_favorites', favorites(
            ('Alpha Show', 'Alpha Author', episode('Alpha One', 3725, 1700000000, 'ep-a1')),
            ('Beta Show', 'Beta Author', episode('Beta One', 61, 1700100000, 'ep-b1'))))
        self.put(f'{base}/{PLAYER}/download_info', downloads(
            (episode('Gamma One', 1800, 1690000000, 'ep-g1', show='Gamma Show'),
             'file:/storage/emulated/0/Podcasts/1.m4a', 1234567, 1700200000000, 1700200005000)))
        self.put(f'{base}/{STORE}/settings', block(4, episode('Delta One', 1625, 1680000000, 'ep-d1', show='Delta Show')))
        self.put(f'{base}/{STORE}/{account}_episode-queue', queue('ep-d1', 'ep-none', 'ep-c1'))
        self.put(f'{base}/{PLAYER}/{account}progress', progress(
            'Delta Show', ('ep-d1', 1334048, 1700300000000, 0.8206), ('ep-none', 61000, 1700250000000, 1.0)))
        self.put(f'{base}/files/AccountData.pb', account_data(account))
        request, response = cached_episode('ep-c1', 'Cached One', 13916, 'Cache Show')
        self.database(f'{base}/cache/accounts/3/SqliteKeyValueCache_EpisodeDataCache.db',
                      [(request, response, 1700000500000, 1700000500000)])

    def test_library(self):
        self.build()
        headers, rows, sources = self.run_artifact(module.quicksearch_podcast_library)
        self.assertEqual(len(headers), 12)
        self.assertEqual([(row[0], row[1], row[2], row[3], row[4], row[5], row[10]) for row in rows], [
            (utc(1700100000), 'Beta Show', 'Beta Author', 'Beta One', 61, '0:01:01', 'owner@example.com'),
            (utc(1700000000), 'Alpha Show', 'Alpha Author', 'Alpha One', 3725, '1:02:05', 'owner@example.com'),
        ])
        self.assertEqual([Path(path).name for path in sources.split('\n')], ['owner@example.com_favorites'])

    def test_downloads(self):
        self.build()
        _headers, rows, _sources = self.run_artifact(module.quicksearch_podcast_downloads)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual((row[0], row[1], row[3], row[4], row[5], row[6], row[7], row[8]), (
            utc(1700200000), utc(1700200005), 'Gamma Show', 'Gamma One', 1800, '0:30:00',
            'file:/storage/emulated/0/Podcasts/1.m4a', 1234567))

    def test_queue_titles_come_from_other_files_and_the_cache(self):
        self.build()
        _headers, rows, sources = self.run_artifact(module.quicksearch_podcast_queue)
        self.assertEqual([(row[0], row[1], row[2], row[4], row[5], row[7]) for row in rows], [
            (1, 'Delta One', 1625, 'Delta Show', 'ep-d1', f'{STORE}/settings'),
            (2, '', '', '', 'ep-none', ''),
            (3, 'Cached One', 13916, 'Cache Show', 'ep-c1', 'cache/accounts/3/EpisodeDataCache'),
        ])
        self.assertEqual(sorted(Path(path).name for path in sources.split('\n')), [
            'AccountData.pb', 'SqliteKeyValueCache_EpisodeDataCache.db', 'owner@example.com_episode-queue', 'settings'])

    def test_progress_position_keeps_the_milliseconds(self):
        self.build()
        headers, rows, _sources = self.run_artifact(module.quicksearch_podcast_progress)
        self.assertEqual(len(headers), 10)
        self.assertEqual([row[:6] for row in rows], [
            (utc(1700300000), 'Delta One', 'Delta Show', '0:22:14.048', '0:27:05', 0.8206),
            (utc(1700250000), '', 'Delta Show', '0:01:01.000', '', 1.0),
        ])

    def test_second_view_collapses_and_second_user_adds_rows(self):
        self.build('data/data')
        self.build('data/user/0')
        self.build('data/user/10', account='guest@example.com')
        _headers, rows, _sources = self.run_artifact(module.quicksearch_podcast_queue)
        self.assertEqual([(row[5], row[8], row[9]) for row in rows], [
            ('ep-d1', 'owner@example.com', '0'), ('ep-none', 'owner@example.com', '0'),
            ('ep-c1', 'owner@example.com', '0'),
            ('ep-d1', 'guest@example.com', '10'), ('ep-none', 'guest@example.com', '10'),
            ('ep-c1', 'guest@example.com', '10'),
        ])

    def test_unreadable_file_is_logged_and_gives_no_row(self):
        self.put(f'data/data/{PACKAGE}/{STORE}/owner@example.com_favorites', b'\x1a\x7f')
        _headers, rows, sources = self.run_artifact(module.quicksearch_podcast_library)
        self.assertEqual((rows, sources), ([], ''))
        self.assertEqual(self.logged.call_count, 1)

    def test_queue_and_library_stay_out_of_the_timeline(self):
        for name in ('quicksearch_podcast_library', 'quicksearch_podcast_queue'):
            self.assertEqual(module.__artifacts_v2__[name]['output_types'], ['html', 'tsv', 'lava'])

    def test_declared_paths_match_the_app_and_not_a_decoy(self):
        self.build()
        decoy = str(self.root / f'data/data/com.example.decoy/{STORE}/owner@example.com_favorites')
        for name, artifact in module.__artifacts_v2__.items():
            matched = [path for path in self.files + [decoy]
                       if any(fnmatch.fnmatchcase('root/' + Path(path).relative_to(self.root).as_posix(), pattern)
                              for pattern in artifact['paths'])]
            self.assertNotIn(decoy, matched, name)
            self.assertTrue(matched, name)


if __name__ == '__main__':
    unittest.main()
