"""A 0, 0 pair that Joplin, OsmAnd or Wikipedia stores for no place is left blank. All values are made up."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import joplin, osmand, wikipedia

JOPLIN = """
    CREATE TABLE folders (id TEXT, title TEXT, parent_id TEXT);
    CREATE TABLE notes (id TEXT, parent_id TEXT, title TEXT, body TEXT, created_time INT, updated_time INT,
        latitude NUMERIC, longitude NUMERIC, altitude NUMERIC, is_todo INT, todo_due INT, todo_completed INT,
        deleted_time INT, source_url TEXT, author TEXT, markup_language INT, encryption_applied INT);
    INSERT INTO notes (id, updated_time, latitude, longitude, altitude) VALUES
        ('a', 3, 0, 0, 0), ('b', 2, 0, 7.5, 0), ('c', 1, 1.5, 0, 12);
"""
WIKIPEDIA = """
    CREATE TABLE HistoryEntry (timestamp INT, displayTitle TEXT, apiTitle TEXT, lang TEXT, authority TEXT,
        source INT, namespace TEXT);
    CREATE TABLE PageImage (lang TEXT, namespace TEXT, apiTitle TEXT, imageName TEXT, description TEXT,
        timeSpentSec INT, geoLat REAL, geoLon REAL);
    INSERT INTO HistoryEntry VALUES (4, 'a', 'a', 'en', '', 1, ''), (3, 'b', 'b', 'en', '', 1, ''),
        (2, 'c', 'c', 'en', '', 1, ''), (1, 'd', 'd', 'en', '', 1, '');
    INSERT INTO PageImage VALUES ('en', '', 'a', '', '', 0, 0.0, 0.0), ('en', '', 'b', '', '', 0, 0.0, 7.5),
        ('en', '', 'c', '', '', 0, 1.5, 0.0);
"""

OSMAND = """
    CREATE TABLE history_recents (time INT, name TEXT, latitude DOUBLE, longitude DOUBLE, source TEXT);
    INSERT INTO history_recents VALUES (3, 'poi_type#a', 0, 0, 'SEARCH'), (2, 'address#b', 0, 7.5, 'SEARCH'),
        (1, 'address#c', 1.5, 0, 'SEARCH');
"""


class ZeroCoordinates(unittest.TestCase):
    def read(self, artifact, relative, script, columns):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'data/data' / relative
            path.parent.mkdir(parents=True)
            db = sqlite3.connect(path)
            db.executescript(script)
            db.close()
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_relative_path=lambda name: str(pathlib.Path(name).relative_to(folder)))
            headers, rows, _source = artifact.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [tuple(row[names.index(column)] for column in columns) for row in rows]

    def test_joplin(self):
        self.assertEqual(self.read(joplin.joplin_notes, 'net.cozic.joplin/databases/joplin.sqlite', JOPLIN,
                                   ('Latitude', 'Longitude', 'Altitude')),
                         [('', '', ''), (0, 7.5, 0), (1.5, 0, 12)])

    def test_osmand(self):
        self.assertEqual(self.read(osmand.osmand_search_history, 'net.osmand.plus/databases/search_history', OSMAND,
                                   ('Latitude', 'Longitude')),
                         [('', ''), (0.0, 7.5), (1.5, 0.0)])

    def test_wikipedia(self):
        self.assertEqual(self.read(wikipedia.wikipedia_reading_history, 'org.wikipedia/databases/wikipedia.db',
                                   WIKIPEDIA, ('Latitude', 'Longitude')),
                         [('', ''), (0.0, 7.5), (1.5, 0.0), ('', '')])


if __name__ == '__main__':
    unittest.main()
