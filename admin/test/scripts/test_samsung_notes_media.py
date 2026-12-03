"""Samsung Notes takes the media of a note whose sdoc.db is under data/data.

The sdoc table has the columns the module reads, with invented values; the media files are
written here. check_in_media is replaced by a stub that returns the file name, since the test has
no report folder.
"""
import fnmatch
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import SamsungNotes as module

APP = 'com.samsung.android.app.notes'


class SamsungNotesMedia(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.folder.name)
        self.db = self.root / f'data/data/{APP}/databases/sdoc.db'
        self.db.parent.mkdir(parents=True)
        db = sqlite3.connect(self.db)
        db.execute('CREATE TABLE sdoc (createdAt INTEGER, lastModifiedAt INTEGER, title TEXT, content TEXT, '
                   'isDeleted INTEGER, recycle_bin_time_moved INTEGER, firstOpendAt INTEGER, '
                   'secondOpenedAt INTEGER, lastOpenedAt INTEGER, filePath TEXT)')
        db.execute("INSERT INTO sdoc VALUES (1700000000000, 0, 'T', 'C', 0, 0, 0, 0, 0, '/made/up/note1')")
        db.commit()
        db.close()
        self.media = []
        for name in ('a.jpg', 'b.dat'):
            path = self.root / f'data/data/{APP}/SDocData/note1/media/{name}'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'x')
            self.media.append(path)

    def tearDown(self):
        self.folder.cleanup()

    def test_the_media_path_matches_under_data_data(self):
        relative = f'data/data/{APP}/SDocData/note1/media/a.jpg'
        self.assertTrue(any(fnmatch.fnmatch(relative, p) for p in module.__artifacts_v2__['snotes']['paths']))

    def test_a_data_data_database_takes_its_media(self):
        files = [str(self.db)] + [str(path) for path in self.media]
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'check_in_media', side_effect=lambda path, name: name):
            _headers, rows, _source = module.snotes.__wrapped__(context)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][9], 'a.jpg')
        self.assertEqual(rows[0][10], '0')


if __name__ == '__main__':
    unittest.main()
