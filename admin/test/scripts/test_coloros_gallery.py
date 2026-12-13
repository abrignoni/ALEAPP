"""colorOSGallery reads gallery.db of the ColorOS gallery (com.coloros.gallery3d).

The tables carry the columns the module reads; every value is invented here, none comes from an
extraction. The cases are the path pattern (with a nested decoy), the owner's database under /data/data
with a byte-identical copy under /data/user/0 (read once) and a differing copy (shared rows once), a
second Android user, coordinates, missing tables and unreadable files.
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

from scripts.artifacts import colorOSGallery as module

OWNER = '''
CREATE TABLE local_media (_id INTEGER PRIMARY KEY, datetaken INTEGER, date_added INTEGER, date_modified INTEGER,
    date_recycled INTEGER, is_trashed INTEGER, _data TEXT, _original_data TEXT, _display_name TEXT, mime_type TEXT,
    _size INTEGER, duration INTEGER, is_favorite INTEGER, latitude, longitude, width INTEGER, height INTEGER,
    invalid INTEGER, _md5 TEXT, _global_id TEXT, media_id INTEGER);
CREATE TABLE scan_face (_id INTEGER PRIMARY KEY, _data TEXT, no_face INTEGER, group_id INTEGER, group_name TEXT,
    media_type INTEGER, is_recycled INTEGER, invalid INTEGER);
CREATE TABLE memories_set (_id INTEGER PRIMARY KEY, start_time INTEGER, end_time INTEGER, name TEXT, type INTEGER,
    name_type INTEGER, country TEXT, city TEXT, latitude, longitude, num_of_meta INTEGER, cover_path TEXT,
    is_deleted INTEGER);
INSERT INTO local_media VALUES (1, 1700000000000, 1700000000, 1700000000, 1700000100000, 1,
    '/storage/emulated/0/.recycle/p.jpg', '/storage/emulated/0/DCIM/p.jpg', 'p.jpg', 'image/jpeg', 100, NULL, 0,
    'NAN', 'NAN', 4000, 3000, 0, NULL, NULL, 11);
INSERT INTO scan_face VALUES (4, '/storage/emulated/0/DCIM/p.jpg', 0, 2, NULL, 1, 0, 0);
INSERT INTO memories_set VALUES (3, 1699999000000, 1700000000000, 'Weekend', 5, 1, 'Country', NULL, 0, 0, 12,
    '/storage/emulated/0/DCIM/p.jpg', 0);
'''


def utc(*parts):
    return datetime(*parts, tzinfo=timezone.utc)


class ColorOSGalleryTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, prefix):
        path = self.root / prefix / 'com.coloros.gallery3d' / 'databases' / 'gallery.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _db(self, prefix, script):
        path = self._path(prefix)
        db = sqlite3.connect(str(path))
        db.executescript(script)
        db.close()
        return str(path)

    def _context(self, paths):
        return SimpleNamespace(get_files_found=lambda: paths,
                               get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())

    def test_the_pattern_takes_the_gallery_database_only(self):
        pattern = module.__artifacts_v2__['coloros_gallery_media']['paths'][0]
        self.assertTrue(fnmatch.fnmatch('x/data/data/com.coloros.gallery3d/databases/gallery.db', pattern))
        self.assertTrue(fnmatch.fnmatch('x/data/user/10/com.coloros.gallery3d/databases/gallery.db-wal', pattern))
        self.assertFalse(fnmatch.fnmatch('x/data/data/com.coloros.gallery3d/databases/cloud.db', pattern))
        self.assertFalse(fnmatch.fnmatch('x/data/data/com.coloros.gallery3d.nested/databases/gallery.db', pattern))

    def test_media_per_user_with_the_owner_copies_read_once(self):
        owner = self._db('data/data', OWNER)
        mirror = str(self._path('data/user/0'))
        shutil.copyfile(owner, mirror)
        second = self._db('data/user/10', OWNER)
        headers, rows, source = module.coloros_gallery_media.__wrapped__(self._context([owner, mirror, second]))
        self.assertNotIn('Locked', headers)
        self.assertNotIn('coloros_gallery_search_history', module.__artifacts_v2__)
        self.assertEqual(len(headers), 22)
        self.assertEqual([row[-1] for row in rows], ['0', '10'])
        self.assertEqual(rows[0][:-1], rows[1][:-1])
        self.assertEqual(rows[0][:-1], (
            utc(2023, 11, 14, 22, 13, 20), utc(2023, 11, 14, 22, 13, 20), utc(2023, 11, 14, 22, 13, 20),
            utc(2023, 11, 14, 22, 15, 0), 1, '/storage/emulated/0/.recycle/p.jpg',
            '/storage/emulated/0/DCIM/p.jpg', 'p.jpg', 'image/jpeg', 100, '', 0, '', '', 4000, 3000, 0, '',
            '', 11, 1))
        self.assertEqual(source.splitlines(), [owner, second])

    def test_zero_and_fractional_seconds(self):
        path = self._db('data/data', OWNER + """
            UPDATE local_media SET datetaken=1700000000123, date_added=0, date_modified=NULL, date_recycled=1;
            UPDATE memories_set SET start_time='0', end_time=-1;
        """)
        context = self._context([path])
        _, media, _ = module.coloros_gallery_media.__wrapped__(context)
        _, memories, _ = module.coloros_gallery_memories.__wrapped__(context)
        self.assertEqual(media[0][:4], (utc(2023, 11, 14, 22, 13, 20, 123000), '', '', utc(1970, 1, 1, 0, 0, 0, 1000)))
        self.assertEqual(memories[0][:2], ('', utc(1969, 12, 31, 23, 59, 59, 999000)))

    def test_invalid_pairs_are_blank(self):
        path = self._db('data/data', OWNER)
        context = self._context([path])
        for pair in [('unknown', 4), (91, 0), (0, -181), (1, 'Infinity')]:
            db = sqlite3.connect(path)
            with db:
                db.execute('UPDATE local_media SET latitude=?, longitude=?', pair)
                db.execute('UPDATE memories_set SET latitude=?, longitude=?', pair)
            db.close()
            for parser in (module.coloros_gallery_media, module.coloros_gallery_memories):
                headers, rows, _ = parser.__wrapped__(context)
                start = headers.index('Latitude')
                self.assertEqual(rows[0][start:start + 2], ('', ''))

    def test_a_half_coordinate_is_blank_and_a_zero_beside_a_position_is_kept(self):
        pairs = [('NAN', 9.25), (None, 9.25), (45.5, 'NAN'), (0, 0), (0, 9.25), (45.5, 0.0), (45.5, 9.25)]
        self.assertEqual([module._place({'latitude': lat, 'longitude': lon}) for lat, lon in pairs],  # pylint: disable=protected-access
                         [('', ''), ('', ''), ('', ''), ('', ''), (0, 9.25), (45.5, 0.0), (45.5, 9.25)])

    def test_a_differing_copy_reports_the_shared_rows_once(self):
        owner = self._db('data/data', OWNER)
        mirror = self._db('data/user/0', OWNER + 'INSERT INTO scan_face (_id, group_id) VALUES (5, 9);')
        _, rows, _ = module.coloros_gallery_faces.__wrapped__(self._context([owner, mirror]))
        self.assertEqual(sorted(row[-1] for row in rows), [4, 5])

    def test_faces_memories_and_absent_tables(self):
        owner = self._db('data/data', OWNER)
        second = self._db('data/user/10', 'CREATE TABLE unrelated (id INTEGER);')
        context = self._context([owner, second])
        with mock.patch.object(module, 'logfunc') as log, mock.patch('scripts.ilapfuncs.logfunc') as helper_log:
            _, faces, faces_source = module.coloros_gallery_faces.__wrapped__(context)
            _, memories, _ = module.coloros_gallery_memories.__wrapped__(context)
            _, media, _ = module.coloros_gallery_media.__wrapped__(context)
        log.assert_not_called()
        helper_log.assert_not_called()
        self.assertEqual(len(media), 1)
        self.assertEqual(faces, [('0', '/storage/emulated/0/DCIM/p.jpg', 0, 2, '', 1, 0, 0, 4)])
        self.assertEqual(faces_source, owner)
        self.assertEqual(memories, [
            (utc(2023, 11, 14, 21, 56, 40), utc(2023, 11, 14, 22, 13, 20), 'Weekend', 5, 1, 'Country', '', '', '',
             12, '/storage/emulated/0/DCIM/p.jpg', 0, 3, '0'),
        ])

    def test_the_faces_are_off_the_timeline(self):
        self.assertEqual(module.__artifacts_v2__['coloros_gallery_faces']['output_types'], ['html', 'tsv', 'lava'])

    def test_a_file_that_is_not_a_database_is_logged_and_left_out_of_the_sources(self):
        bad = self._path('data/user/11')
        bad.write_bytes(b'not a database, just text that is long enough to fill a page header')
        good = self._db('data/data', OWNER)
        with mock.patch.object(module, 'logfunc') as log, mock.patch('scripts.ilapfuncs.logfunc') as helper_log:
            _, rows, source = module.coloros_gallery_faces.__wrapped__(self._context([str(bad), good]))
        self.assertEqual([row[-1] for row in rows], [4])
        self.assertEqual(source, good)
        self.assertEqual(sum('not a database' in str(call) for call in helper_log.call_args_list), 1)
        log.assert_not_called()


if __name__ == '__main__':
    unittest.main()
