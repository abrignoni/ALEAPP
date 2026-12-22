"""The media database's files table: columns, users, storage copies, rollback snapshots and damage."""
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import emulatedSmeta

MODULE = 'com.google.android.providers.media.module/databases/external.db'
LEGACY = 'com.android.providers.media/databases/external.db'
ORIENTATIONS = [None, 0, 90, -90, 0.0, 90.5, '0', '', 'unknown', b'', b'\x00\xff', 0]


class MediaFiles(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def database(self, name, rows, columns=None):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        columns = columns or emulatedSmeta.COLUMNS
        db.execute(f'create table files({", ".join(columns)})')
        for row in rows:
            db.execute(f'insert into files({", ".join(row)}) values({", ".join("?" * len(row))})', list(row.values()))
        db.commit()
        db.close()
        return path

    def report(self):
        files = sorted(str(p) for p in self.root.rglob('*') if p.is_file())
        context = SimpleNamespace(
            get_files_found=lambda: files,
            get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        headers, rows, source = emulatedSmeta.get_emulatedSmeta_files.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertTrue(all(len(row) == len(names) for row in rows))
        return [dict(zip(names, row)) for row in rows], source

    def names(self):
        return [(r['Display Name'], r['Android User'], r['Database Copy']) for r in self.report()[0]]

    def test_values(self):
        self.database('data/data/' + MODULE, [
            {'media_type': 3, 'date_added': 0, 'date_modified': 1700000001, 'datetaken': 1700000000123,
             'date_expires': 1700000002, 'duration': 1500, 'is_trashed': 1, 'is_download': 0, 'xmp': b'<x/>\xff'},
            {'media_type': None, 'format': 0x3001}, {'media_type': 0}, {'media_type': 42}])
        rows, _ = self.report()
        self.assertEqual([r['Kind'] for r in rows], ['Video', 'Folder', 'Other', '42'])
        first = rows[0]
        self.assertEqual(first['Key Timestamp'], first['Date Modified'])
        self.assertEqual(first['Date Added'], '')
        self.assertEqual(first['Date Taken'].microsecond, 123000)
        self.assertEqual((first['Expires'].second, first['Duration (ms)']), (22, 1500))
        self.assertEqual((first['Is Trashed?'], first['In Downloads Collection?'], first['XMP']),
                         ('Yes', '', '<x/>\ufffd'))

    def test_orientation_is_reported_as_stored(self):
        self.database('data/data/' + MODULE, [{'orientation': v, 'media_type': 1} for v in ORIENTATIONS])
        got = [r['Orientation (As Stored)'] for r in self.report()[0]]
        self.assertEqual([(type(v), v) for v in got], [(type(v), v) for v in ORIENTATIONS])

    def test_legacy_folder_with_fewer_columns(self):
        self.database('data/data/' + LEGACY, [{'_id': 9, '_display_name': 'old', 'width': 7}],
                      ('_id', '_display_name', 'width', 'media_type', 'format'))
        rows, source = self.report()
        self.assertEqual((rows[0]['MediaStore ID'], rows[0]['Display Name'], rows[0]['Width'], rows[0]['XMP']),
                         (9, 'old', 7, None))
        self.assertTrue(source.endswith(LEGACY))

    def test_users_and_storage_copies(self):
        self.database('data/data/' + MODULE, [{'_display_name': 'a'}, {'_display_name': 'b'}])
        self.database('data/user/0/' + MODULE, [{'_display_name': 'b'}, {'_display_name': 'c'}])
        self.database('data/user/150/' + MODULE, [{'_display_name': 'a'}])
        self.assertEqual(sorted(self.names()), [('a', '0', ''), ('a', '150', ''), ('b', '0', ''), ('c', '0', '')])

    def test_snapshot_adds_only_what_the_live_database_lacks(self):
        self.database('data/user/10/' + MODULE, [{'_display_name': 'a'}])
        self.database('data/misc_ce/10/rollback/5/' + MODULE, [{'_display_name': 'a'}, {'_display_name': 'gone'}])
        self.assertEqual(sorted(self.names()), [('a', '10', ''), ('gone', '10', 'Rollback Snapshot')])

    def test_damaged_database_does_not_stop_the_rest(self):
        bad = self.root / 'data/data' / MODULE
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'not a database' * 100)
        self.database('data/user/10/' + MODULE, [{'_display_name': 'a'}])
        self.assertEqual(self.names(), [('a', '10', '')])

    def test_package_folder_alone(self):
        self.database(MODULE, [{'_display_name': 'a'}])
        self.assertEqual(self.names(), [('a', '', '')])

    def test_live_wal_is_read(self):
        path = self.database('live/external.db', [{'_display_name': 'a'}])
        db = sqlite3.connect(path)
        self.addCleanup(db.close)
        db.execute('pragma journal_mode=WAL')
        db.execute('pragma wal_autocheckpoint=0')
        db.execute("insert into files(_display_name) values('b')")
        db.commit()
        target = self.root / 'data/data' / MODULE
        target.parent.mkdir(parents=True)
        for suffix in ('', '-wal', '-shm'):
            shutil.copyfile(f'{path}{suffix}', f'{target}{suffix}')
        rows = [r['Display Name'] for r in self.report()[0] if r['Android User'] == '0']
        self.assertEqual(rows, ['a', 'b'])


if __name__ == '__main__':
    unittest.main()
