"""Account databases, Android storage aliases and files without a matching row."""
import datetime
import hashlib
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import googlePhotos


class GooglePhotosLockedFolderTest(unittest.TestCase):
    def test_media_stays_with_its_user_and_matching_record(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            package = 'com.google.android.apps.photos'
            app = root / 'data/data' / package
            files = app / 'files/mars_files'
            files.mkdir(parents=True)
            photo = files / 'photo.jpg'
            photo.write_bytes(b'matching file')
            other = root / 'data/user/10' / package / 'files/mars_files/photo.jpg'
            other.parent.mkdir(parents=True)
            other.write_bytes(b'another user')
            path = app / 'databases/gphotos0.db'
            path.parent.mkdir()
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE account_local_locked_media (_id, filename, private_file_path, fingerprint_hex)')
            address = f'/data/user/0/{package}/files/mars_files/photo.jpg'
            db.executemany('INSERT INTO account_local_locked_media VALUES (?, ?, ?, ?)', [
                (1, photo.name, address, hashlib.sha1(photo.read_bytes()).hexdigest()),
                (2, photo.name, address.replace('user/0', 'user/10'), None),
                (3, photo.name, address, '0' * 40),
                (4, photo.name, address.replace('/data/user/0', '/elsewhere'), None),
            ])
            db.execute('CREATE TABLE remote_locked_media (_id, filename, media_key)')
            db.execute("INSERT INTO remote_locked_media VALUES (5, 'photo.jpg', 'remote-key')")
            db.commit()
            db.close()
            context = SimpleNamespace(get_files_found=lambda: [str(path), str(photo), str(other)],
                                      get_relative_path=lambda p: Path(p).relative_to(root).as_posix())
            with patch.object(googlePhotos, 'check_in_media', side_effect=lambda p, _: str(p)):
                headers, data, _ = googlePhotos.googlePhotosLockedFolder.__wrapped__(context)
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            self.assertTrue(all(len(row) == len(names) for row in data))
            rows = {r['Record ID']: r for r in (dict(zip(names, row)) for row in data)}
            self.assertEqual(len(data), 6)
            self.assertEqual(rows[1]['Media'], str(photo))
            self.assertTrue(all(rows[i]['Media'] is None for i in (2, 3, 4, 5)))
            self.assertEqual(rows[5]['Media Key'], 'remote-key')
            self.assertEqual(rows[None]['Record Source'], 'File in mars_files')
            self.assertEqual(rows[None]['Media'], str(other))

    def test_snapshot_links_identical_media_and_preserves_typed_fields(self):
        package = 'com.google.android.apps.photos'
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = []
            for snapshot, app in [(False, root/'data/data'/package),
                                  (True, root/'data/misc_ce/0/rollback/8'/package)]:
                database = app/'databases/gphotos0.db'
                database.parent.mkdir(parents=True)
                photo = app/'files/mars_files/photo.jpg'
                photo.parent.mkdir(parents=True)
                photo.write_bytes(b'identical photo')
                files.extend([str(database), str(photo)])
                with sqlite3.connect(database) as db:
                    for table in ('account_local_locked_media', 'remote_locked_media'):
                        db.execute(f'CREATE TABLE {table} (utc_timestamp, added_timestamp, first_backup_timestamp, '
                                   'server_creation_timestamp, capture_timestamp, timezone_offset, private_file_path, '
                                   'original_file_location, remote_url, latitude, longitude, width, height, size_bytes, '
                                   'fingerprint_hex, _id)')
                    if snapshot:
                        for i, table in enumerate(('account_local_locked_media', 'remote_locked_media'), 1):
                            db.execute(f'INSERT INTO {table} VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                                       (1000*i, 2000*i, 3000*i, 4000*i, 7201000*i, 7200000*i,
                                        f'/data/user/0/{package}/files/mars_files/photo.jpg', f'/original/{i}.jpg',
                                        f'https://example.invalid/{i}', 12.25*i, -31.5*i, 10*i, 20*i, 30*i,
                                        hashlib.sha1(photo.read_bytes()).hexdigest(), i))
                db.close()
            context = SimpleNamespace(get_files_found=lambda: files,
                                      get_relative_path=lambda p: Path(p).relative_to(root).as_posix())
            with patch.object(googlePhotos, 'check_in_media', side_effect=lambda p, _: str(p)):
                headers, rows, _ = googlePhotos.googlePhotosLockedFolder.__wrapped__(context)
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            by_id = {r['Record ID']: r for r in (dict(zip(names, row)) for row in rows)}
            self.assertEqual(set(by_id), {1, 2})
            types = dict(h for h in headers if isinstance(h, tuple))
            for field in ('Width', 'Height', 'Size (bytes)'):
                self.assertEqual(types[field], 'number')
            self.assertEqual((types['Latitude'], types['Longitude']), ('latitude', 'longitude'))
            for i, row in by_id.items():
                self.assertIn('/rollback/8/', row['Source File'])
                self.assertEqual(row['Media'], files[1])
                self.assertEqual(row['Record Source'], ('account_local_locked_media','remote_locked_media')[i-1])
                for seconds, header in enumerate(('Captured UTC','Added','First Backup','Server Creation'), 1):
                    self.assertEqual(row[header], datetime.datetime.fromtimestamp(seconds*i, datetime.timezone.utc))
                self.assertEqual((row['Capture Timestamp (stored ms)'], row['Timezone Offset (ms)']),
                                 (7201000*i, 7200000*i))
                self.assertEqual((row['Latitude'], row['Longitude']), (12.25*i, -31.5*i))
                self.assertEqual((row['Width'], row['Height'], row['Size (bytes)']), (10*i, 20*i, 30*i))
                self.assertEqual(row['Private Path'], f'/data/user/0/{package}/files/mars_files/photo.jpg')
                self.assertEqual((row['Original Location'], row['Remote URL']),
                                 (f'/original/{i}.jpg', f'https://example.invalid/{i}'))
