"""Google Photos Captured Timestamp is zone-less text; Timestamp stays a UTC datetime."""
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts.googlePhotos import (  # pylint: disable=wrong-import-position
    get_googlePhotos, get_googlePhotos_remote, get_googlePhotos_shared)

UTC_MS = 1_700_000_000_000          # 2023-11-14 22:13:20 UTC
OFFSET_MS = -5 * 3_600_000          # a nonzero stored offset
CAPTURE_MS = UTC_MS + OFFSET_MS     # 2023-11-14 17:13:20 at that offset


def _build(folder):
    path = Path(folder) / 'gphotos0.db'
    with closing(sqlite3.connect(path)) as db:
        db.execute('''CREATE TABLE local_media (utc_timestamp INTEGER, filename TEXT, filepath TEXT,
            capture_timestamp INTEGER, timezone_offset INTEGER, width INTEGER, height INTEGER,
            size_bytes INTEGER, duration INTEGER, latitude REAL, longitude REAL)''')
        db.execute('''CREATE TABLE remote_media (utc_timestamp INTEGER, filename TEXT, remote_url TEXT,
            capture_timestamp INTEGER, timezone_offset INTEGER, duration INTEGER,
            latitude REAL, longitude REAL)''')
        db.execute('''CREATE TABLE shared_media (utc_timestamp INTEGER, filename TEXT, remote_url TEXT,
            size_bytes INTEGER, capture_timestamp INTEGER, timezone_offset INTEGER, upload_status INTEGER)''')
        for name, capture in (('a.jpg', CAPTURE_MS), ('b.jpg', None)):
            db.execute('INSERT INTO local_media VALUES (?,?,?,?,?,1,1,1,0,0,0)',
                       (UTC_MS, name, '/x/' + name, capture, OFFSET_MS))
            db.execute('INSERT INTO remote_media VALUES (?,?,?,?,?,0,0,0)',
                       (UTC_MS, name, 'u', capture, OFFSET_MS))
            db.execute('INSERT INTO shared_media VALUES (?,?,?,1,?,?,100)',
                       (UTC_MS, name, 'u', capture, OFFSET_MS))
        db.commit()
    return path


class GooglePhotosCapturedTimeTest(unittest.TestCase):
    def test_captured_is_zone_less_text_in_all_three_readers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = _build(folder)
            context = Mock()
            context.get_files_found.return_value = [str(path)]
            context.get_relative_path.return_value = path.name
            for reader in (get_googlePhotos, get_googlePhotos_remote, get_googlePhotos_shared):
                with self.subTest(reader=reader.__name__):
                    headers, rows, _ = reader.__wrapped__(context)
                    self.assertEqual(headers[0], ('Timestamp', 'datetime'))
                    # A plain string header is written to LAVA as a TEXT column, not a datetime.
                    self.assertEqual(headers[1], 'Captured Timestamp')
                    names = [h[0] if isinstance(h, tuple) else h for h in headers]
                    by_name = {row[names.index('File Name')]: row for row in rows}
                    self.assertEqual(by_name['a.jpg'][0],
                                     datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc))
                    self.assertEqual(by_name['a.jpg'][1], '2023-11-14 17:13:20')
                    self.assertEqual(by_name['b.jpg'][1], '')


if __name__ == '__main__':
    unittest.main()
