"""Google Maps visited tiles: rows from a made-up offline.db.

The table uses the CREATE TABLE text the Maps app writes. Every value is invented.
"""
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import googleMapsVisitedTiles as mod

SCHEMA = ('CREATE TABLE visited_tiles (account_id TEXT, storage_id TEXT, tile_coordinate INT, '
          'location_timestamp INT, interaction_timestamp INT, '
          'PRIMARY KEY (account_id, storage_id, tile_coordinate) )')
REL = 'data/data/com.google.android.apps.maps/files/offlinedatabase/offline.db'


def encode(x, y, zoom=12):
    packed = 0
    for bit in range(zoom):
        packed |= ((x >> bit) & 1) << (2 * bit) | ((y >> bit) & 1) << (2 * bit + 1)
    value = (packed << (64 - 2 * zoom)) | zoom
    return value - (1 << 64) if value >= 1 << 63 else value


class VisitedTilesTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def db(self, rows, rel=REL, schema=SCHEMA):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute(schema)
        con.executemany('INSERT INTO visited_tiles VALUES (?, ?, ?, ?, ?)', rows)
        con.commit()
        con.close()
        return str(path)

    @staticmethod
    def run_artifact(files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=str)
        return mod.googleMapsVisitedTiles.__wrapped__(context)

    def test_decode_round_trip_and_geometry(self):
        self.assertEqual(mod.decode_tile(encode(1151, 1611)), (12, 1151, 1611))
        self.assertEqual(mod.decode_tile(encode(4000, 3000)), (12, 4000, 3000), 'negative stored value')
        self.assertLess(encode(4000, 3000), 0)
        lat, lon, edges = mod.tile_geometry(12, 2048, 2048)
        self.assertEqual((lat, lon), (-0.043945, 0.043945))
        north, south, west, east = (float(v) for v in edges.split(', '))
        self.assertTrue(north > lat > south and west < lon < east)
        self.assertEqual((west, north), (0.0, 0.0))

    def test_other_zoom_or_stray_bits_are_not_decoded(self):
        self.assertIsNone(mod.decode_tile(encode(5, 5, zoom=10)))
        self.assertIsNone(mod.decode_tile(encode(5, 5) | (1 << 20)))
        self.assertIsNone(mod.decode_tile(None))

    def test_rows_in_time_order(self):
        files = [self.db([('123', '', encode(1151, 1611), 1700000200000, None),
                          ('123', '', encode(1150, 1612), 1700000100000, 1700000150000),
                          ('123', '', encode(5, 5, zoom=10), 1700000300000, None)])]
        headers, rows, source = self.run_artifact(files)
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual([r[0].timestamp() for r in rows], [1700000100, 1700000200, 1700000300])
        first, second, third = rows
        self.assertEqual(first[1].timestamp(), 1700000150)
        self.assertEqual(second[1], '')
        self.assertEqual((first[5], first[6], first[8], first[9]), (1150, 1612, '123', '0'))
        self.assertEqual(second[7], str(encode(1151, 1611)))
        self.assertEqual(third[2:7], ('', '', '', '', ''), 'undecoded zoom leaves the tile blank')
        self.assertEqual(source, files[0])

    def test_storage_views_collapse(self):
        rows = [('123', '', encode(1151, 1611), 1700000000000, None)]
        a = self.db(rows)
        b = self.db(rows, 'data/user/0/com.google.android.apps.maps/files/offlinedatabase/offline.db')
        _, out, _ = self.run_artifact([a, b])
        self.assertEqual(len(out), 1)

    def test_damaged_copy_does_not_lose_the_others(self):
        good = self.db([('123', '', encode(1151, 1611), 1700000000000, None)])
        bad = self.db([('9', '', encode(1, 1), 1700000000000, None)] * 1,
                      'data/user/10/com.google.android.apps.maps/files/offlinedatabase/offline.db')
        con = sqlite3.connect(bad)
        con.executemany('INSERT INTO visited_tiles VALUES (?, ?, ?, ?, ?)',
                        [('9', 'x' * 200, encode(i % 4096, i // 4096), i, None) for i in range(400)])
        con.commit()
        con.close()
        data = bytearray(Path(bad).read_bytes())
        for page in range(2, len(data) // 4096):
            data[4096 * page:4096 * page + 12] = b'\xff' * 12
        Path(bad).write_bytes(bytes(data))
        _, rows, source = self.run_artifact([good, bad])
        self.assertEqual([r[8] for r in rows], ['123'])
        self.assertEqual(source, good)

    def test_missing_table_gives_no_rows(self):
        path = self.root / REL
        path.parent.mkdir(parents=True)
        sqlite3.connect(path).execute('CREATE TABLE regions (x)').connection.close()
        _, rows, source = self.run_artifact([str(path)])
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
