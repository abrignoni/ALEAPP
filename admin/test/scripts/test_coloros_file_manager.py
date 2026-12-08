"""colorOSFileManager reads the databases of the ColorOS File Manager (com.coloros.filemanager).

The databases are synthetic, written here, so no value comes from an extraction. The cases are the
path patterns, the owner's databases under /data/data and /data/user/0 (read once), a second Android
user under /data/user/10 (its own rows), a database without the table (no rows, path not listed),
the label join with and without a mapped file, labels in a database without file_label_mapping (read
alone), the time column first, and the recycle bin with recycle_date as stored.
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

from scripts.artifacts import colorOSFileManager as module

PACKAGE = 'com.coloros.filemanager'

FILEMANAGER = '''
CREATE TABLE recent_files (id INTEGER PRIMARY KEY, last_modified INTEGER, display_name TEXT, absolute_path TEXT,
    relative_path TEXT, another_name TEXT, parent_date INTEGER, size INTEGER, type INTEGER, volume_name TEXT);
CREATE TABLE file_open_time (_id INTEGER PRIMARY KEY, file_open_time INTEGER, file_create_time INTEGER,
    file_path TEXT);
CREATE TABLE search_history (_id INTEGER PRIMARY KEY, search_time INTEGER, search_content TEXT, extend TEXT);
CREATE TABLE file_label (_id INTEGER PRIMARY KEY, name TEXT, view_count INTEGER, use_count INTEGER,
    pin_timestamp INTEGER, last_used_time INTEGER);
CREATE TABLE file_label_mapping (_id INTEGER PRIMARY KEY, label_id INTEGER, file_path TEXT, local_type INTEGER,
    mime_type TEXT, timestamp INTEGER, visible INTEGER);
INSERT INTO recent_files VALUES (1, 1700000000, 'a.pdf', '/storage/emulated/0/Download/a.pdf', 'Download/',
    NULL, 1699000000, 2048, 4, 'external_primary');
INSERT INTO file_open_time VALUES (3, 1700000000000, 0, '/storage/emulated/0/Download/a.pdf');
INSERT INTO search_history VALUES (1, 1700000000000, 'invoice', NULL);
INSERT INTO file_label VALUES (1, 'Work', 2, 3, 0, 1700000000000);
INSERT INTO file_label VALUES (2, 'Empty', 0, 0, 1700000002000, 1699999000000);
INSERT INTO file_label_mapping VALUES (1, 1, '/storage/emulated/0/x.txt', 1, 'text/plain', 1700000001000, 1);
'''
SECOND_USER = '''
CREATE TABLE recent_files (id INTEGER PRIMARY KEY, last_modified INTEGER, display_name TEXT, absolute_path TEXT,
    relative_path TEXT, another_name TEXT, parent_date INTEGER, size INTEGER, type INTEGER, volume_name TEXT);
INSERT INTO recent_files VALUES (7, 1700000060, 'b.jpg', '/storage/emulated/10/DCIM/b.jpg', 'DCIM/', NULL, NULL,
    10, 16, 'external_primary');
'''
RECYCLE = '''
CREATE TABLE files (_id INTEGER PRIMARY KEY, recycle_date INTEGER, date_modified INTEGER, origin_path TEXT,
    _display_name TEXT, recycle_path TEXT, _size INTEGER, mime_type TEXT, media_type INTEGER, relative_path TEXT,
    volume_name TEXT);
INSERT INTO files VALUES (1, NULL, 1699000000, NULL, NULL, '/storage/emulated/0/.FileManagerRecycler/p.jpg',
    NULL, NULL, NULL, NULL, NULL);
INSERT INTO files VALUES (2, 1698000000123, 1698000000, NULL, NULL, '/storage/emulated/0/.FileManagerRecycler/q.jpg',
    NULL, NULL, NULL, NULL, NULL);
'''
LABELS_ONLY = '''
CREATE TABLE file_label (_id INTEGER PRIMARY KEY, name TEXT, view_count INTEGER, use_count INTEGER,
    pin_timestamp INTEGER, last_used_time INTEGER);
INSERT INTO file_label VALUES (4, 'Travel', 1, 1, 0, 1700000000000);
'''


OWNER = f'data/data/{PACKAGE}/databases/internal_filemanager.db'


def utc(*parts):
    return datetime(*parts, tzinfo=timezone.utc)


class ColorOSFileManagerTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, prefix, name, script):
        path = self.root / prefix / PACKAGE / 'databases' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(str(path))
        db.executescript(script)
        db.close()
        return str(path)

    def _context(self, paths):
        return SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())

    def test_the_path_patterns(self):
        for key, database in (('coloros_fm_recent_files', 'internal_filemanager.db'),
                              ('coloros_fm_recycle_bin', 'interal_recycle.db'),
                              ('coloros_fm_labels', 'internal_filemanager.db')):
            patterns = module.__artifacts_v2__[key]['paths']
            for path, expected in ((f'/x/data/data/{PACKAGE}/databases/{database}', True),
                                   (f'/x/data/user/10/{PACKAGE}/databases/{database}-wal', True),
                                   (f'/x/data/data/com.other.app/databases/{database}', False),
                                   (f'/x/data/data/{PACKAGE}/databases/other.db', False)):
                self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)

    def test_rows_per_user_with_the_owner_views_read_once(self):
        owner = self._db('data/data', 'internal_filemanager.db', FILEMANAGER)
        mirror = self._db('data/user/0', 'internal_filemanager.db', FILEMANAGER)
        second = self._db('data/user/10', 'internal_filemanager.db', SECOND_USER)
        context = self._context([owner, mirror, second])

        headers, rows, source = module.coloros_fm_recent_files.__wrapped__(context)
        self.assertEqual(headers[:2], (('Last Modified', 'datetime'), 'Android User'))
        self.assertEqual(sorted(rows), [
            (utc(2023, 11, 14, 22, 13, 20), '0', 'a.pdf', '/storage/emulated/0/Download/a.pdf', 'Download/', '',
             1699000000, 2048, 4, 'external_primary', 1),
            (utc(2023, 11, 14, 22, 14, 20), '10', 'b.jpg', '/storage/emulated/10/DCIM/b.jpg', 'DCIM/', '', '',
             10, 16, 'external_primary', 7),
        ])
        self.assertNotIn('Source File', headers)
        self.assertEqual(sorted(source.split('\n')), sorted([owner, second]))

        # the second user's database has no file_open_time table: no rows, so its path is not listed
        _, rows, source = module.coloros_fm_file_open_times.__wrapped__(context)
        self.assertEqual(rows, [(utc(2023, 11, 14, 22, 13, 20), '0', '', '/storage/emulated/0/Download/a.pdf', 3)])
        self.assertEqual(source, owner)

        _, rows, _ = module.coloros_fm_search_history.__wrapped__(context)
        self.assertEqual(rows, [(utc(2023, 11, 14, 22, 13, 20), '0', 'invoice', '', 1)])

        headers, rows, _ = module.coloros_fm_labels.__wrapped__(context)
        self.assertEqual(headers[-1], 'Label Row ID')
        self.assertEqual(rows, [
            (utc(2023, 11, 14, 22, 13, 20), '0', '', utc(2023, 11, 14, 22, 13, 21), 'Work', 2, 3,
             '/storage/emulated/0/x.txt', 1, 'text/plain', 1, 1),
            (utc(2023, 11, 14, 21, 56, 40), '0', utc(2023, 11, 14, 22, 13, 22), '', 'Empty', 0, 0, '', '', '', '',
             2),
        ])

    def test_labels_without_a_mapping_table_are_read_alone(self):
        labels = self._db('data/data', 'internal_filemanager.db', LABELS_ONLY)
        _, rows, source = module.coloros_fm_labels.__wrapped__(self._context([labels]))
        self.assertEqual(rows, [(utc(2023, 11, 14, 22, 13, 20), '0', '', '', 'Travel', 1, 1, '', '', '', '', 4)])
        self.assertEqual(source, labels)

    def test_recycle_bin(self):
        recycle = self._db('data/data', 'interal_recycle.db', RECYCLE)
        _, rows, source = module.coloros_fm_recycle_bin.__wrapped__(self._context([recycle]))
        self.assertEqual(rows, [(utc(2023, 11, 3, 8, 26, 40), '0', '', '', '',
                                 '/storage/emulated/0/.FileManagerRecycler/p.jpg', '', '', '', '', '', 1),
                                (utc(2023, 10, 22, 18, 40), '0', 1698000000123, '', '',
                                 '/storage/emulated/0/.FileManagerRecycler/q.jpg', '', '', '', '', '', 2)])
        self.assertEqual(source, recycle)
        self.assertNotIn('coloros_fm_privacy_log', module.__artifacts_v2__)


if __name__ == '__main__':
    unittest.main()
