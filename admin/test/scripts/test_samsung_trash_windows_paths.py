"""Samsung Trash finds the trashed file when a Windows seeker stages it with backslashes.

The trashes table is the one in the trash.db of a public Android 14 extraction (samsunga53_a14);
every value is invented."""
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import SamsungTrash as module

TRASHES = ('CREATE TABLE `trashes` (`_data` TEXT NOT NULL, `original_path` TEXT NOT NULL, '
           '`_id` INTEGER PRIMARY KEY AUTOINCREMENT, `media_id` INTEGER, `sec_media_id` INTEGER, '
           '`is_cloud` INTEGER, `parent` INTEGER NOT NULL, `volume_name` TEXT, `title` TEXT, '
           '`title_hash` TEXT, `_display_name` TEXT, `_size` INTEGER, `mime_type` TEXT, '
           '`media_type` INTEGER NOT NULL, `datetaken` INTEGER, `date_expires` INTEGER NOT NULL, '
           '`date_deleted` INTEGER NOT NULL, `generation_modified` INTEGER, `owner_package_name` TEXT, '
           '`width` INTEGER, `height` INTEGER, `duration` INTEGER, `orientation_tag` INTEGER, '
           '`orientation` INTEGER, `recordingtype` INTEGER, `is_drm` INTEGER, `device_unique_id` TEXT, '
           '`user_id` INTEGER, `delete_package_name` TEXT, `cloud_server_id` TEXT, `extra` TEXT)')
TRASHED = '/storage/emulated/0/Android/.Trash/com.example.gallery/a1b2c3d4-example/1700000000000/.!%#@$/IMG_0001.jpg'


class SamsungTrashWindowsPathTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        db = self.root / 'trash.db'
        con = sqlite3.connect(db)
        con.execute(TRASHES)
        con.execute('INSERT INTO trashes (_data, original_path, parent, title, _display_name, _size, mime_type, '
                    'media_type, date_expires, date_deleted, user_id, delete_package_name, extra) '
                    'VALUES (?, ?, 0, ?, ?, 10, ?, 1, ?, ?, 0, ?, ?)',
                    (TRASHED, '/storage/emulated/0/DCIM/Camera/IMG_0001.jpg', 'IMG_0001', 'IMG_0001.jpg',
                     'image/jpeg', 1702592000000, 1700000000000, 'com.example.gallery', '{}'))
        con.commit()
        con.close()
        self.db = str(db)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_a_backslash_staged_trash_file_fills_the_media_column(self):
        staged = ('C:\\case\\data\\Dump\\data\\media\\0\\Android\\.Trash\\com.example.gallery\\'
                  'a1b2c3d4-example\\1700000000000\\.!%#@$\\IMG_0001.jpg')
        context = SimpleNamespace(get_files_found=lambda: [self.db, staged],
                                  get_relative_path=lambda path: 'data/com.samsung.android.providers.trash/databases/trash.db')
        with mock.patch.object(module, 'check_in_media', return_value='media-ref') as check_in:
            headers, rows, _ = module.samsungTrash.__wrapped__(context)
        self.assertEqual(check_in.call_args.args[0], staged)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][headers.index(('Media', 'media'))], 'media-ref')


if __name__ == '__main__':
    unittest.main()
