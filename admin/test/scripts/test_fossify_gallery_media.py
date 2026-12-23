"""Each Fossify Gallery row shows the file it names, in shared storage or in the recycle bin.
All values here are made up."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import fossifyGallery
from scripts.artifacts.storagePathViews import shared_storage_files

PACKAGES = ('org.fossify.gallery', 'com.simplemobiletools.gallery.pro')


class Media(unittest.TestCase):
    def test_a_row_gets_its_own_file_and_its_user(self):
        for package in PACKAGES:
            with self.subTest(package):
                self.check(f'data/data/{package}/')

    def check(self, app):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            database = root / app / 'databases/gallery.db'
            binned = root / app / 'files/storage/emulated/0/Pictures/b.jpg'
            for path in (database, binned):
                path.parent.mkdir(parents=True, exist_ok=True)
            binned.write_bytes(b'picture')
            # A tar input can stage d:1.jpg under a name every system can write.
            unlisted = binned.with_name('d_1.jpg')
            unlisted.write_bytes(b'other')
            db = sqlite3.connect(database)
            db.execute('CREATE TABLE media (filename, full_path, type, size, video_duration, is_favorite, '
                       'deleted_ts, date_taken, last_modified)')
            db.executemany('INSERT INTO media VALUES (?, ?, 1, 7, 0, 0, ?, 0, 0)', [
                ('b.jpg', 'recycle_bin/storage/emulated/0/Pictures/b.jpg', 1700000000000),
                ('c.jpg', 'recycle_bin/storage/emulated/0/Pictures/c.jpg', 1600000000000),
                ('a.jpg', '/storage/emulated/0/Pictures/a.jpg', 0)])
            db.commit()
            db.close()
            context = SimpleNamespace(get_files_found=lambda: [str(database), str(binned), str(unlisted)],
                                      get_relative_path=lambda p: str(
                                          pathlib.Path(p).relative_to(root)).replace('d_1', 'd:1'))
            with mock.patch.object(fossifyGallery, 'check_in_media', lambda path, _name: path), \
                    mock.patch.object(fossifyGallery, 'shared_storage_files', lambda _context, path: ['shared' + path]):
                headers, rows, _source = fossifyGallery.fossify_gallery_media.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        rows = [dict(zip(names, row)) for row in rows]
        self.assertEqual([(r['Filename'], r['Media'], r['Android User']) for r in rows], [
            ('b.jpg', str(binned), '0'), ('c.jpg', '', '0'), ('a.jpg', 'shared/storage/emulated/0/Pictures/a.jpg', '0'),
            ('d:1.jpg', str(unlisted), '0')])
        self.assertEqual(rows[-1]['Full Path'], 'recycle_bin/storage/emulated/0/Pictures/d:1.jpg')


class SharedStorage(unittest.TestCase):
    def test_a_backup_inside_shared_storage_is_a_shared_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            path = root / 'data/media/0/Download/backup/data/data/example/a.jpg'
            path.parent.mkdir(parents=True)
            path.write_bytes(b'picture')
            seeker = SimpleNamespace(search=lambda _pattern: [str(path)])
            context = SimpleNamespace(get_seeker=lambda: seeker,
                                      get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
            self.assertEqual(shared_storage_files(
                context, '/storage/emulated/0/Download/backup/data/data/example/a.jpg'), [str(path)])

    def test_a_copy_in_an_apps_own_folder_is_not_the_shared_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = [root / 'data/data/org.fossify.gallery' / 'files/storage/emulated/0/Pictures/a.jpg', root / 'data/media/0/Pictures/a.jpg']
            for path in files:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b'picture')
            seeker = SimpleNamespace(search=lambda _pattern: [str(path) for path in files])
            context = SimpleNamespace(get_seeker=lambda: seeker,
                                      get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
            self.assertEqual(shared_storage_files(context, '/storage/emulated/0/Pictures/a.jpg'), [str(files[1])])


if __name__ == '__main__':
    unittest.main()
