"""Account databases, Android storage aliases and files without a matching row."""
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
