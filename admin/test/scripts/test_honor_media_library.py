"""honorMediaLibrary reads gallery_media from the HONOR gallery databases; honor_gallery_interactions reads
the per-photo counters.

No public test image holds an HONOR gallery, so the tables carry the columns the module reads and every
value is invented. The cases are the com.hihonor.medialibrary gallery.db the module read before, the
com.hihonor.photos medialibrary.db under two storage views (read once), a gallery_data.db without the
tables (no rows), a gallery_media without sourcePath and sourceFileName (reported empty), coordinates stored
as 0 and as NaN text, an expand that is not a JSON object, timestamps of 0, seconds and milliseconds, the two
counter tables, the database of each row, and empty tables (no source path).
"""
import datetime
import fnmatch
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import honorMediaLibrary as module

MEDIA = ('date_added, date_modified, datetaken, _data, title, _display_name, _size, latitude, longitude, '
         'expand, bucket_display_name, duration, resolution, hash, recycleFlag, recycledTime, sourcePath, '
         'sourceFileName')
COUNTERS = ('last_visit_time, _data, visit_count, visit_time, edit_count, share_count, zoom_big_count, '
            'visit_count_offen, is_favourite, hash')


def utc(seconds):
    return datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc)


def create(path, media=None, counters=None, columns=MEDIA):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    if media is not None:
        db.execute(f'CREATE TABLE gallery_media (_id INTEGER PRIMARY KEY, {columns})')
        count = len(columns.split(','))
        db.executemany(f'INSERT INTO gallery_media ({columns}) VALUES ({", ".join("?" * count)})',
                       [row[:count] for row in media])
    for table, rows in (counters or {}).items():
        db.execute(f'CREATE TABLE {table} (_id INTEGER PRIMARY KEY, {COUNTERS})')
        db.executemany(f'INSERT INTO {table} ({COUNTERS}) VALUES ({", ".join("?" * 10)})', rows)
    db.commit()
    db.close()


class HonorGallery(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.folder.name)
        self.public = self.root / 'data/data/com.hihonor.medialibrary/databases/gallery.db'
        self.photos = self.root / 'data/data/com.hihonor.photos/databases/medialibrary.db'
        self.photos_view = self.root / 'data/user/0/com.hihonor.photos/databases/medialibrary.db'
        self.empty = self.root / 'data/data/com.hihonor.photos/databases/gallery_data.db'
        create(self.public, [
            (1700000000, 1700000100, 1700000000123, '/storage/emulated/0/DCIM/a.jpg', 'a', 'a.jpg', 100,
             0, 0, 'not json', 'Camera', 0, '10x10', 'h1', 0, 0, None, None)],
               columns=MEDIA.rsplit(', sourcePath', 1)[0])
        photos_media = [
            (0, 1700000100, 1700000200000, '/storage/emulated/0/DCIM/b.jpg', 'b', 'b.jpg', 200,
             45.5, 9.25, '{"time_zone": "Europe/Rome"}', 'Camera', 1500, '20x20', 'h2', 2, 1700000300000,
             '/src', 'b.jpg'),
            (1700000000, 0, 0, '/storage/emulated/0/DCIM/c.jpg', 'c', 'c.jpg', 300,
             'NaN', 'NaN', '[]', 'Camera', None, None, 'h3', 0, None, None, None)]
        counters = {'browser_behaviour_daily': [(1700000000000, '/storage/emulated/0/DCIM/b.jpg', 1, 532, 3, 5, 2,
                                                 0, 0, 'h2')],
                    'browser_behaviour_collect': [(0, '/storage/emulated/0/DCIM/c.jpg', 4, 123456, 0, 0, 0, 1, 1,
                                                   'h3')]}
        create(self.photos, photos_media, counters)
        create(self.photos_view, photos_media, counters)
        create(self.empty)

    def tearDown(self):
        self.folder.cleanup()

    def run_artifact(self, function):
        files = [str(path) for path in (self.public, self.photos, self.photos_view, self.empty)]
        files.insert(1, str(self.public) + '-wal')
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        return function.__wrapped__(context)

    def test_the_path_patterns(self):
        patterns = module.__artifacts_v2__['honorMediaLibrary']['paths']
        self.assertEqual(patterns, module.__artifacts_v2__['honor_gallery_interactions']['paths'])
        for path in (self.public, self.photos, self.photos_view, self.empty):
            self.assertTrue(any(fnmatch.fnmatch(path.as_posix(), p) for p in patterns), path)
        decoy = (self.root / 'data/data/com.hihonor.photos/databases/visionAnalyse.db').as_posix()
        self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns))

    def test_media_rows(self):
        headers, rows, source = self.run_artifact(module.honorMediaLibrary)
        self.assertEqual(len(headers), 19)
        self.assertEqual(headers[-3:], ('Source File Path', 'Source File Name', 'Source DB'))
        public = 'data/data/com.hihonor.medialibrary/databases/gallery.db'
        photos = 'data/data/com.hihonor.photos/databases/medialibrary.db'
        self.assertEqual(rows, [
            (utc(1700000000), utc(1700000100), utc(1700000000), '/storage/emulated/0/DCIM/a.jpg', 'a', 'a.jpg',
             100, '', '', '', 'Camera', None, '10x10', 'h1', None, '', None, None, public),
            ('', utc(1700000100), utc(1700000200), '/storage/emulated/0/DCIM/b.jpg', 'b', 'b.jpg', 200, 45.5,
             9.25, 'Europe/Rome', 'Camera', 1500, '20x20', 'h2', 'Yes (flag = 2)', utc(1700000300), '/src',
             'b.jpg', photos),
            (utc(1700000000), '', '', '/storage/emulated/0/DCIM/c.jpg', 'c', 'c.jpg', 300, '', '', '',
             'Camera', None, None, 'h3', None, '', None, None, photos),
        ])
        self.assertEqual(source, f'{self.public}\n{self.photos}')

    def test_a_database_whose_tables_are_empty_is_not_a_source(self):
        self.empty.unlink()
        create(self.empty, [], {'browser_behaviour_daily': []})
        _, _, media_source = self.run_artifact(module.honorMediaLibrary)
        _, _, counter_source = self.run_artifact(module.honor_gallery_interactions)
        self.assertEqual(media_source.split(chr(10)), [str(self.public), str(self.photos)])
        self.assertEqual(counter_source, str(self.photos))

    def test_interaction_rows(self):
        headers, rows, source = self.run_artifact(module.honor_gallery_interactions)
        self.assertEqual(headers, (('Last Visit', 'datetime'), 'Path', 'Visits', 'Visit Time (as stored)', 'Zooms',
                                   'Edits (as stored)', 'Shares (as stored)', 'Frequent Visits (as stored)',
                                   'Favourite (as stored)', 'Hash (as stored)', 'Counter Table', 'Source File'))
        photos = 'data/data/com.hihonor.photos/databases/medialibrary.db'
        self.assertEqual(rows, [
            (utc(1700000000), '/storage/emulated/0/DCIM/b.jpg', 1, 532, 2, 3, 5, 0, 0, 'h2', 'browser_behaviour_daily',
             photos),
            ('', '/storage/emulated/0/DCIM/c.jpg', 4, 123456, 0, 0, 0, 1, 1, 'h3', 'browser_behaviour_collect',
             photos),
        ])
        self.assertEqual(source, str(self.photos))


if __name__ == '__main__':
    unittest.main()
