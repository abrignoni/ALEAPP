"""Samsung media provider scene table: OCR text and labels, joined to files on _id.
All values here are made up."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import samsungMediaProvider  # noqa: E402

SCENE_FULL = ('CREATE TABLE scene (_id INTEGER PRIMARY KEY, sec_media_id INTEGER, scene_type INTEGER, '
              'scene_name TEXT, parent_name TEXT, is_subscene INTEGER, scene_score REAL, ocr_tags TEXT, '
              'scene_qr_barcode_info TEXT)')


def run(artifact, scene_sql, scene_rows, extra=(), files_rows=((1, 1700000000000, 1700000000, 'a.jpg', '/storage/a.jpg', 'image/jpeg'),)):
    with tempfile.TemporaryDirectory() as folder:
        base = pathlib.Path(folder) / 'data' / 'data' / 'com.samsung.android.providers.media' / 'databases'
        base.mkdir(parents=True)
        path = base / 'media.db'
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE files (_id INTEGER PRIMARY KEY, datetaken INTEGER, date_added INTEGER, '
                   '_display_name TEXT, _data TEXT, mime_type TEXT)')
        db.executemany('INSERT INTO files VALUES (?, ?, ?, ?, ?, ?)', files_rows)
        if scene_sql:
            db.execute(scene_sql)
            for row in scene_rows:
                cols = ', '.join(row)
                db.execute(f'INSERT INTO scene ({cols}) VALUES ({", ".join("?" * len(row))})', tuple(row.values()))
        for statement in extra:
            db.execute(statement)
        db.commit()
        db.close()
        context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                  get_relative_path=lambda p: 'media.db')
        headers, rows, _source = getattr(samsungMediaProvider, artifact).__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    for row in rows:
        assert len(row) == len(names), (len(row), len(names))
    return [dict(zip(names, row)) for row in rows]


class SceneOcrText(unittest.TestCase):
    def test_separator_shown_and_file_joined_on_id(self):
        rows = run('samsungMediaSceneOcrText', SCENE_FULL,
                   [{'sec_media_id': 1, 'scene_type': 3, 'ocr_tags': 'alpha\x1fbeta'},
                    {'sec_media_id': 1, 'scene_type': 1, 'scene_name': 'label'}])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Recognised Text'], 'alpha | beta')
        self.assertEqual(rows[0]['Scene Type (as stored)'], 3)
        self.assertEqual(rows[0]['Path'], '/storage/a.jpg')
        self.assertEqual(rows[0]['Source DB Path'], 'media.db')

    def test_row_without_file_is_kept(self):
        rows = run('samsungMediaSceneOcrText', SCENE_FULL,
                   [{'sec_media_id': 99, 'scene_type': 3, 'ocr_tags': 'gamma'}])
        self.assertEqual(rows[0]['Sec Media ID'], 99)
        self.assertIsNone(rows[0]['Path'])

    def test_no_scene_table_or_column(self):
        self.assertEqual(run('samsungMediaSceneOcrText', None, []), [])
        self.assertEqual(run('samsungMediaSceneOcrText',
                             'CREATE TABLE scene (sec_media_id INTEGER, scene_name TEXT)', []), [])


class SceneLabels(unittest.TestCase):
    def test_labels_as_stored(self):
        rows = run('samsungMediaSceneLabels', SCENE_FULL,
                   [{'sec_media_id': 1, 'scene_type': 1, 'scene_name': 'label', 'parent_name': 'parent',
                     'is_subscene': 1, 'scene_score': 0.75},
                    {'sec_media_id': 1, 'scene_type': 3, 'ocr_tags': 'text'}])
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual((row['Scene Name'], row['Parent Name'], row['Is Subscene (as stored)'],
                          row['Scene Score (as stored)'], row['Scene Type (as stored)']),
                         ('label', 'parent', 1, 0.75, 1))
        self.assertEqual(row['Display Name'], 'a.jpg')

    def test_missing_optional_columns_are_empty(self):
        rows = run('samsungMediaSceneLabels',
                   'CREATE TABLE scene (sec_media_id INTEGER, scene_name TEXT)',
                   [{'sec_media_id': 1, 'scene_name': 'label'}])
        self.assertEqual(rows[0]['Scene Name'], 'label')
        self.assertIsNone(rows[0]['Parent Name'])


class SceneQrBarcode(unittest.TestCase):
    def test_value_as_stored_with_its_label(self):
        rows = run('samsungMediaSceneQrBarcode', SCENE_FULL,
                   [{'sec_media_id': 1, 'scene_type': 1, 'scene_name': 'label', 'scene_qr_barcode_info': 'value'},
                    {'sec_media_id': 1, 'scene_type': 1, 'scene_name': 'other'}])
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]['QR/Barcode Info (as stored)'], rows[0]['Scene Name']), ('value', 'label'))
        self.assertEqual(rows[0]['Path'], '/storage/a.jpg')


class UserTags(unittest.TestCase):
    def test_tag_joined_on_files_id_with_millisecond_time(self):
        rows = run('samsungMediaUserTags', None, [],
                   extra=['CREATE TABLE usertag (_id INTEGER PRIMARY KEY, sec_media_id INTEGER, tag TEXT, timestamp INTEGER)',
                          "INSERT INTO usertag VALUES (1, 1, 'tag', 1700000000000)",
                          "INSERT INTO usertag VALUES (2, 99, 'other', NULL)"])
        self.assertEqual(len(rows), 2)
        by_tag = {r['Tag']: r for r in rows}
        self.assertEqual(by_tag['tag']['Path'], '/storage/a.jpg')
        self.assertEqual(by_tag['tag']['Tag Timestamp'].year, 2023)
        self.assertIsNone(by_tag['other']['Path'])


if __name__ == '__main__':
    unittest.main()
