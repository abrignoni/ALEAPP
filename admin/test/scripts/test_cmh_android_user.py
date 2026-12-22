"""All five CMH artifacts name the Android user of every row and read copies that differ.

Every value is invented.
"""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import cmh, cmhTags  # pylint: disable=wrong-import-position

STORE = 'com.samsung.cmh/databases/cmh.db'


def database(path, titles):
    path.parent.mkdir(parents=True)
    con = sqlite3.connect(path)
    con.executescript('''
        CREATE TABLE files (_id, media_type, sec_media_id, datetaken, date_added, date_modified, title,
                            bucket_display_name, latitude, longitude, uri, _data);
        CREATE TABLE location_view (_id, address_text);
        CREATE TABLE tags (tags_id, tag_data, tag_display_name);
        CREATE TABLE tag_map (_id, fk_file_id, fk_tag_id, scene_score, scene_qr_barcode_info);
        CREATE TABLE ocr_tag (fk_file_id, image_ocr_tag, tag_added_date, version);
        CREATE TABLE usertag (user_tag_data, fk_sec_media_id, timestamp);
        INSERT INTO tags VALUES (1, 'label', 'Scene');''')
    for number, title in enumerate(titles, 1):
        con.execute('INSERT INTO files VALUES (?, 1, ?, 1000, 1, 1, ?, NULL, NULL, NULL, NULL, ?)',
                    (number, number, title, f'/storage/{title}.jpg'))
        con.execute("INSERT INTO tag_map VALUES (?, ?, 1, 0.9, 'code')", (number, number))
        con.execute("INSERT INTO ocr_tag VALUES (?, 'words', 1000, 'v')", (number,))
        con.execute("INSERT INTO usertag VALUES ('mine', ?, 1000)", (number,))
    con.commit()
    con.close()


class AndroidUser(unittest.TestCase):
    def test_users_views_and_differing_copies(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            copies = {'data/data': ['a'], 'data/user/0': ['a', 'b'], 'data/user/10': ['a']}
            for view, titles in copies.items():
                database(root / view / STORE, titles)
            files = [str(root / view / STORE) for view in copies]
            context = SimpleNamespace(get_files_found=lambda: files,
                                      get_relative_path=lambda path: str(Path(path).relative_to(root)))
            for function in (cmh.get_cmh, cmhTags.cmh_scene_tags, cmhTags.cmh_ocr_text,
                             cmhTags.cmh_qr_barcodes, cmhTags.cmh_user_tags):
                with self.subTest(artifact=function.__name__):
                    headers, rows, _source = function.__wrapped__(context)
                    names = [header[0] if isinstance(header, tuple) else header for header in headers]
                    found = [(row[names.index('Title')], row[names.index('Android User')]) for row in rows]
                    self.assertEqual(sorted(found), [('a', '0'), ('a', '10'), ('b', '0')])


if __name__ == '__main__':
    unittest.main()
