import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts.googlePhotos import googlePhotosCollections


class TestGooglePhotosCollections(unittest.TestCase):
    def test_empty_collection_range_and_legacy_title(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'gphotos0.db'
            with closing(sqlite3.connect(path)) as db:
                db.execute('CREATE TABLE collections(title TEXT, total_items INTEGER, '
                           'start INTEGER, end INTEGER, last_activity_time_ms INTEGER)')
                db.execute("INSERT INTO collections VALUES ('Empty album', 0, 0, 0, 1500)")
                db.commit()
            context = Mock()
            context.get_files_found.return_value = [str(path)]
            context.get_relative_path.return_value = path.name
            headers, rows, source = googlePhotosCollections.__wrapped__(context)
            self.assertEqual(source, str(path))
            self.assertEqual(len(rows), 1)
            record = dict(zip((h[0] if isinstance(h, tuple) else h for h in headers), rows[0]))
            self.assertEqual(record['Title'], 'Empty album')
            self.assertEqual(record['Total Items'], 0)
            self.assertEqual(record['Last Activity'], datetime.fromtimestamp(1.5, timezone.utc))
            for field in ('Start', 'End', 'Last View'):
                self.assertIsNone(record[field])
