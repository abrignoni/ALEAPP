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
    def test_populated_collection_fields_and_title_precedence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'gphotos0.db'
            with closing(sqlite3.connect(path)) as db:
                db.execute('''CREATE TABLE collections (
                    collection_album_id INTEGER, title TEXT, title_text TEXT,
                    start INTEGER, end INTEGER, last_activity_time_ms INTEGER, last_view_time_ms INTEGER,
                    collection_media_key TEXT, cover_item_media_key TEXT, total_items INTEGER,
                    is_hidden INTEGER, is_soft_deleted INTEGER, narrative TEXT)''')
                db.execute('''INSERT INTO collections VALUES
                    (42, 'Legacy title', 'Current title', 1250, 2500, 3750, 4500,
                     'collection-key', 'cover-key', 7, 0, 1, 'Trip description')''')
                db.commit()
            context = Mock()
            context.get_files_found.return_value = [str(path)]
            context.get_relative_path.return_value = path.name
            headers, rows, source = googlePhotosCollections.__wrapped__(context)
            self.assertEqual(source, str(path))
            self.assertEqual(headers, (
                ('Last Activity', 'datetime'), ('Start', 'datetime'), ('End', 'datetime'),
                ('Last View', 'datetime'), 'Album ID', 'Collection Media Key', 'Cover Media Key',
                'Title', ('Total Items', 'number'), 'Hidden', 'Soft Deleted', 'Narrative', 'Source File'))
            self.assertEqual(rows, [(
                datetime.fromtimestamp(3.75, timezone.utc), datetime.fromtimestamp(1.25, timezone.utc),
                datetime.fromtimestamp(2.5, timezone.utc), datetime.fromtimestamp(4.5, timezone.utc),
                42, 'collection-key', 'cover-key', 'Current title', 7, 0, 1, 'Trip description', path.name)])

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
