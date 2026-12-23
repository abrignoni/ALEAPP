"""CCleaner photo rows carry their duplicate sets and the Android user."""
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import ccleaner  # pylint: disable=wrong-import-position


class PhotoAnalysisTest(unittest.TestCase):
    def test_duplicate_sets_and_users(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            paths = []
            for prefix in ('data/data', 'data/user/10'):
                path = root / prefix / 'com.piriform.ccleaner/databases/PhotoAnalyzerDb.db'
                path.parent.mkdir(parents=True)
                db = sqlite3.connect(path)
                db.execute('CREATE TABLE MediaDbItem(id INTEGER, date, path, width, height, orientation, '
                           'facesCount, dark, blurry, score, isBad, wasAnalyzedForDuplicates)')
                db.executemany('INSERT INTO MediaDbItem VALUES (?,?,?,1,1,0,0,0,0,0,0,1)',
                               [(1, 3000, '/a'), (2, 2000, '/b'), (3, 1000, '/c')])
                if prefix == 'data/data':
                    db.execute('CREATE TABLE DuplicatesSet(id, time, photos)')
                    db.executemany('INSERT INTO DuplicatesSet VALUES (?,5,?)',
                                   [(1, json.dumps({'1': '/a', '2': '/b'})),
                                    (2, json.dumps({'2': '/b', '9': '/gone'})), (3, '{broken')])
                db.commit()
                db.close()
                paths.append(str(path))
            context = SimpleNamespace(get_files_found=lambda: paths,
                                      get_relative_path=lambda path: str(pathlib.Path(path).relative_to(root)))
            headers, rows, source = ccleaner.ccleaner_photo_analysis.__wrapped__(context)
            self.assertEqual(headers[-2:], ('Duplicate Set', 'Android User'))
            self.assertTrue(all(len(row) == len(headers) for row in rows))
            self.assertEqual([(row[1], *row[-2:]) for row in rows],
                             [('/a', '1', '0'), ('/b', '1, 2', '0'), ('/c', '', '0'), ('/gone', '2', '0'),
                              ('/a', '', '10'), ('/b', '', '10'), ('/c', '', '10')])
            self.assertEqual(source, '\n'.join(paths))

    def test_a_damaged_set_table_keeps_the_photos(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            path = root / 'PhotoAnalyzerDb.db'
            context = SimpleNamespace(get_relative_path=lambda path: str(pathlib.Path(path).relative_to(root)))
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE MediaDbItem(id)')
            db.execute('CREATE TABLE DuplicatesSet(id, photos)')
            db.execute('INSERT INTO MediaDbItem VALUES (1)')
            db.execute("INSERT INTO DuplicatesSet VALUES (1, '{}')")
            page = db.execute("SELECT rootpage FROM sqlite_master WHERE name = 'DuplicatesSet'").fetchone()[0]
            size = db.execute('PRAGMA page_size').fetchone()[0]
            db.commit()
            db.close()
            data = bytearray(path.read_bytes())
            data[(page - 1) * size:page * size] = b'\xff' * size
            path.write_bytes(data)
            records = ccleaner._records  # pylint: disable=protected-access
            self.assertEqual(records(context, str(path), 'SELECT id, photos FROM DuplicatesSet'), [])
            self.assertEqual(records(context, str(path), 'SELECT id FROM MediaDbItem'), [(1,)])


if __name__ == '__main__':
    unittest.main()
