"""Files by Google: metadata joined to the file, file opens, text and labels, and older schemas.
All values here are made up."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import FilesByGoogle as files_google

DATABASE = 'com.google.android.apps.nbu.files/databases/files_master_database'
MASTER = """
    CREATE TABLE files_master_table (id INTEGER PRIMARY KEY, root_path, root_relative_file_path, file_name, size,
        file_date_modified_ms, mime_type, media_type, uri, is_hidden, title, parent_folder_name);
    INSERT INTO files_master_table VALUES
        (1, '/storage/emulated/0', 'DCIM/a.jpg', 'a.jpg', 5, 1700000000123, 'image/jpeg', 1, 'uri:1', 0, 'a', 'DCIM'),
        (2, '/storage/emulated/0', 'DCIM/b.jpg', 'b.jpg', 6, 0, 'image/jpeg', 1, 'uri:2', 1, 'b', 'DCIM');
"""
NEW = MASTER + """
    CREATE TABLE files_metadata_table (file_id INTEGER, latitude REAL, longitude REAL, file_hash TEXT,
        taken_date_ms INTEGER, device_description TEXT, address TEXT);
    INSERT INTO files_metadata_table VALUES (1, 10.5, -20.5, 'aa', 1600000000000, 'Camera', ' '),
        (2, 0.0, 0.0, NULL, NULL, NULL, 'Street');
    CREATE TABLE file_open_info_table (file_id INTEGER, file_open_time_stamp_ms INTEGER);
    INSERT INTO file_open_info_table VALUES (1, 1700000200000), (1, 1700000100000), (9, 1700000300000);
    CREATE TABLE files_content_table (file_id INTEGER, content TEXT, page INTEGER);
    INSERT INTO files_content_table VALUES (2, 'first', 1), (2, 'second', 1);
    CREATE TABLE file_label_table (file_id INTEGER, label TEXT, confidence FLOAT);
    INSERT INTO file_label_table VALUES (1, 'Cat', 0.86), (1, 'Dog', 0.95);
"""
OLD = MASTER + """
    CREATE TABLE files_metadata_table (file_id INTEGER, latitude REAL, longitude REAL, file_hash TEXT,
        taken_date_ms INTEGER, device_description TEXT);
    INSERT INTO files_metadata_table VALUES (1, NULL, NULL, 'bb', NULL, NULL);
"""


def read(artifact, stores):
    with tempfile.TemporaryDirectory() as root:
        files = []
        for relative, script in stores:
            path = pathlib.Path(root) / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            db = sqlite3.connect(path)
            db.executescript(script)
            db.commit()
            db.close()
            files.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda path: str(pathlib.Path(path).relative_to(root)))
        headers, rows, _source = artifact.__wrapped__(context)
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row)) for row in rows]


class FilesByGoogle(unittest.TestCase):
    def test_metadata_is_joined_and_a_zero_position_is_blank(self):
        first, second = read(files_google.fbg_master, [(f'data/user/10/{DATABASE}', NEW)])
        self.assertEqual((first['Latitude'], first['Longitude'], first['Address'], first['SHA-256']),
                         (10.5, -20.5, '', 'aa'))
        self.assertEqual(first['Date Modified'].isoformat(), '2023-11-14T22:13:20+00:00')
        self.assertEqual((second['Latitude'], second['Longitude'], second['Address']), ('', '', 'Street'))
        self.assertEqual((second['Date Modified'], second['Taken Time'], second['Hidden']), ('', '', 'Yes'))
        self.assertEqual(first['Android User'], '10')

    def test_an_older_database_lists_its_files_and_nothing_else(self):
        stores = [(f'data/data/{DATABASE}', OLD)]
        self.assertEqual([row['SHA-256'] for row in read(files_google.fbg_master, stores)], ['bb', ''])
        self.assertEqual(read(files_google.fbg_file_opens, stores), [])
        self.assertEqual(read(files_google.fbg_text_and_labels, stores), [])

    def test_a_database_with_no_metadata_table_lists_its_files(self):
        self.assertEqual(len(read(files_google.fbg_master, [(f'data/data/{DATABASE}', MASTER)])), 2)

    def test_every_open_is_listed_in_time_order_also_for_a_file_no_longer_indexed(self):
        rows = read(files_google.fbg_file_opens, [(f'data/data/{DATABASE}', NEW)])
        self.assertEqual([row['File Name'] for row in rows], ['a.jpg', 'a.jpg', None])
        self.assertLess(rows[0]['Opened'], rows[1]['Opened'])

    def test_text_and_labels_share_one_row_per_file(self):
        first, second = read(files_google.fbg_text_and_labels, [(f'data/data/{DATABASE}', NEW)])
        self.assertEqual((first['Labels'], first['Text']), ('Dog (0.95), Cat (0.86)', ''))
        self.assertEqual((second['Labels'], second['Text']), ('', 'first\nsecond'))


if __name__ == '__main__':
    unittest.main()
