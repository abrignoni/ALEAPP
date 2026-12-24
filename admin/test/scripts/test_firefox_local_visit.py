"""Firefox history says whether a visit was added on the device or by sync. All values are made up."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import firefox


class FirefoxLocalVisit(unittest.TestCase):
    def test_local_and_synced_visits(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'data/data/org.mozilla.firefox/files/places.sqlite'
            path.parent.mkdir(parents=True)
            db = sqlite3.connect(path)
            db.executescript("""
                CREATE TABLE moz_places (id INTEGER PRIMARY KEY, url TEXT, title TEXT, typed INTEGER);
                CREATE TABLE moz_historyvisits (id INTEGER PRIMARY KEY, is_local INTEGER NOT NULL,
                    place_id INTEGER, visit_date INTEGER, visit_type INTEGER);
                INSERT INTO moz_places VALUES (1, 'https://a.example/', 'A', 0);
                INSERT INTO moz_historyvisits VALUES (1, 1, 1, 1700000000000, 1), (2, 0, 1, 1700000001000, 1),
                    (3, 7, 1, 1700000002000, 1);
            """)
            db.commit()
            db.close()
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_relative_path=lambda name: str(pathlib.Path(name).relative_to(folder)))
            headers, rows, _source = firefox.get_firefox_visits.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        self.assertEqual([row[names.index('Local Visit')] for row in rows], ['Yes', 'No', 7])
        self.assertEqual([row[names.index('Typed')] for row in rows], ['No'] * 3)


if __name__ == '__main__':
    unittest.main()
