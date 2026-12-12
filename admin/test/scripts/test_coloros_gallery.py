"""colorOSGallery reads gallery.db of the ColorOS gallery (com.coloros.gallery3d).

The tables carry the columns the module reads; every value is invented here, none comes from an
extraction. The cases are the path pattern (with a nested decoy), the owner's database under /data/data
with a byte-identical copy under /data/user/0 (read once) and a differing copy (shared rows once), a
second Android user under /data/user/10 with the older local_media schema and no locked_pictures (its own
rows, missing columns empty), a locked_pictures table without media_id (no row marked locked),
coordinates that are not a position (NAN, 0, one side missing), and a file that is not a
database (logged by its error type and left out of the source paths).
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
CREATE TABLE locked_pictures (media_id INTEGER);
CREATE TABLE scan_face (_id INTEGER PRIMARY KEY, _data TEXT, no_face INTEGER, group_id INTEGER, group_name TEXT,
    media_type INTEGER, is_recycled INTEGER, invalid INTEGER);
CREATE TABLE memories_set (_id INTEGER PRIMARY KEY, start_time INTEGER, end_time INTEGER, name TEXT, type INTEGER,
    name_type INTEGER, country TEXT, city TEXT, latitude, longitude, num_of_meta INTEGER, cover_path TEXT,
    is_deleted INTEGER);
CREATE TABLE search_history (_id INTEGER PRIMARY KEY, date INTEGER, query TEXT, display1 TEXT);
INSERT INTO local_media VALUES (1, 1700000000000, 1700000000, 1700000000, 1700000100000, 1,
    '/storage/emulated/0/.recycle/p.jpg', '/storage/emulated/0/DCIM/p.jpg', 'p.jpg', 'image/jpeg', 100, NULL, 0,
    'NAN', 'NAN', 4000, 3000, 0, NULL, NULL, 11);
INSERT INTO locked_pictures VALUES (11);
INSERT INTO scan_face VALUES (4, '/storage/emulated/0/DCIM/p.jpg', 0, 2, NULL, 1, 0, 0);
INSERT INTO memories_set VALUES (3, 1699999000000, 1700000000000, 'Weekend', 5, 1, 'Country', NULL, 0, 0, 12,
    '/storage/emulated/0/DCIM/p.jpg', 0);
INSERT INTO search_history VALUES (1, 1700000000000, 'beach', 'Beach');
'''
OLDER = '''
CREATE TABLE local_media (_id INTEGER PRIMARY KEY, datetaken INTEGER, date_added INTEGER, date_modified INTEGER,
    _data TEXT, _display_name TEXT, mime_type TEXT, _size INTEGER, duration INTEGER, is_favorite INTEGER, latitude,
    longitude, width INTEGER, height INTEGER, invalid INTEGER, media_id INTEGER);
INSERT INTO local_media VALUES (2, 1700000200000, 1700000200, 0, '/storage/emulated/10/DCIM/q.mp4', 'q.mp4',
    'video/mp4', 5, 1000, 1, 45.5, 9.25, 1920, 1080, 0, 21);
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
        second = self._db('data/user/10', OLDER)

        headers, rows, source = module.coloros_gallery_media.__wrapped__(self._context([owner, mirror, second]))

        self.assertEqual(len(headers), 23)
        self.assertEqual(rows, [
            (utc(2023, 11, 14, 22, 13, 20), utc(2023, 11, 14, 22, 13, 20), utc(2023, 11, 14, 22, 13, 20),
             utc(2023, 11, 14, 22, 15, 0), 1, '/storage/emulated/0/.recycle/p.jpg',
             '/storage/emulated/0/DCIM/p.jpg', 'p.jpg', 'image/jpeg', 100, '', 0, '', '', 4000, 3000, 'yes', 0, '',
             '', 11, 1, '0'),
            (utc(2023, 11, 14, 22, 16, 40), utc(2023, 11, 14, 22, 16, 40), '', '', '',
             '/storage/emulated/10/DCIM/q.mp4', '', 'q.mp4', 'video/mp4', 5, 1000, 1, 45.5, 9.25, 1920, 1080, '', 0,
             '', '', 21, 2, '10'),
        ])
        self.assertEqual(source, f'{owner}\n{second}')

    def test_a_zero_time_stored_as_text_is_blank(self):
        self.assertEqual((module._unix('0'), module._unix(b'0'), module._unix(0), module._unix(None)),  # pylint: disable=protected-access
                         ('', '', '', ''))

    def test_a_half_coordinate_is_blank_and_a_zero_beside_a_position_is_kept(self):
        pairs = [('NAN', 9.25), (None, 9.25), (45.5, 'NAN'), (0, 0), (0, 9.25), (45.5, 0.0), (45.5, 9.25)]
        self.assertEqual([module._place({'latitude': lat, 'longitude': lon}) for lat, lon in pairs],  # pylint: disable=protected-access
                         [('', ''), ('', ''), ('', ''), ('', ''), (0, 9.25), (45.5, 0.0), (45.5, 9.25)])

    def test_a_locked_table_without_media_id_marks_no_row(self):
        path = self._db('data/data', OWNER.replace('CREATE TABLE locked_pictures (media_id INTEGER);',
                                                   'CREATE TABLE locked_pictures (other INTEGER);'))
        headers, rows, _ = module.coloros_gallery_media.__wrapped__(self._context([path]))
        self.assertEqual([row[headers.index('Locked')] for row in rows], [''])

    def test_a_local_media_without_media_id_marks_no_row(self):
        path = self._db('data/data', OLDER.replace(', media_id INTEGER)', ')').replace(', 0, 21);', ', 0);')
                        + 'CREATE TABLE locked_pictures (media_id INTEGER);')
        headers, rows, _ = module.coloros_gallery_media.__wrapped__(self._context([path]))
        self.assertEqual([row[headers.index('Locked')] for row in rows], [''])

    def test_a_differing_copy_reports_the_shared_rows_once(self):
        owner = self._db('data/data', OWNER)
        mirror = self._db('data/user/0', OWNER + "INSERT INTO search_history VALUES (2, 1700000300000, 'park', 'Park');")
        _, rows, _ = module.coloros_gallery_search_history.__wrapped__(self._context([owner, mirror]))
        self.assertEqual(sorted(row[2] for row in rows), ['beach', 'park'])

    def test_faces_memories_and_searches(self):
        owner = self._db('data/data', OWNER)
        second = self._db('data/user/10', OLDER)
        context = self._context([owner, second])
        with mock.patch.object(module, 'logfunc') as log:
            _, faces, faces_source = module.coloros_gallery_faces.__wrapped__(context)
            _, memories, _ = module.coloros_gallery_memories.__wrapped__(context)
            _, searches, _ = module.coloros_gallery_search_history.__wrapped__(context)
        self.assertEqual(faces, [('0', '/storage/emulated/0/DCIM/p.jpg', 0, 2, '', 1, 0, 0, 4)])
        self.assertEqual(faces_source, owner)
        self.assertEqual(memories, [
            (utc(2023, 11, 14, 21, 56, 40), utc(2023, 11, 14, 22, 13, 20), 'Weekend', 5, 1, 'Country', '', '', '',
             12, '/storage/emulated/0/DCIM/p.jpg', 0, 3, '0'),
        ])
        self.assertEqual(searches, [(utc(2023, 11, 14, 22, 13, 20), '0', 'beach', 'Beach', 1)])
        # the older database has none of the three tables
        self.assertEqual(sum('not read: OperationalError' in str(call) for call in log.call_args_list), 3)

    def test_the_faces_are_off_the_timeline(self):
        self.assertEqual(module.__artifacts_v2__['coloros_gallery_faces']['output_types'], ['html', 'tsv', 'lava'])

    def test_a_file_that_is_not_a_database_is_logged_and_left_out_of_the_sources(self):
        bad = self._path('data/user/11')
        bad.write_bytes(b'not a database, just text that is long enough to fill a page header')
        good = self._db('data/data', OWNER)
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = module.coloros_gallery_search_history.__wrapped__(self._context([str(bad), good]))
        self.assertEqual([row[2] for row in rows], ['beach'])
        self.assertEqual(source, good)
        self.assertEqual(sum('not read: DatabaseError' in str(call) for call in log.call_args_list), 1)


if __name__ == '__main__':
    unittest.main()
