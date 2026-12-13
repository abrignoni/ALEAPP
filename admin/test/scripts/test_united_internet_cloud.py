"""WEB.DE / GMX / 1&1 cloud artifacts: rows from made-up resources and transfer databases.

The tables follow the columns of the apps' online storage databases. Every value is invented.
"""
import fnmatch
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import unitedInternetCloud as uic  # pylint: disable=wrong-import-position

RESOURCE_INFO = ("CREATE TABLE resource_info (_id INTEGER PRIMARY KEY AUTOINCREMENT, creationMillis "
                 "BIGINTEGER, contentETag TEXT,metaETag TEXT,modificationMillis BIGINTEGER,name TEXT,"
                 "name_normalized TEXT,resourceURI TEXT UNIQUE,resourceType TEXT,size BIGINTEGER,"
                 "version INTEGER,synced_etag TEXT,keep_offline SHORTINT DEFAULT 0,sort_order TEXT,"
                 "display_mode INTEGER,headerETag TEXT,mimetype TEXT,description TEXT,malware TEXT)")
CONTAINER = ("CREATE TABLE resource_container (resource_container_id INTEGER PRIMARY KEY "
             "AUTOINCREMENT, child_id BIGINTEGER,parent_id TEXT, UNIQUE (parent_id , child_id))")
EXIF = ("CREATE TABLE resource_exif (resource_exif_id INTEGER PRIMARY KEY AUTOINCREMENT, resource_id "
        "TEXT NOT NULL, exif_tag_hex TEXT NOT NULL, exif_value TEXT, UNIQUE(resource_id , "
        "exif_tag_hex) ON CONFLICT REPLACE)")
UPLOADS = ("CREATE TABLE upload_queue (_id INTEGER PRIMARY KEY AUTOINCREMENT, account STRING NOT NULL,"
           "status INTEGER NOT NULL,failureType TEXT,failureCounter INTEGER NOT NULL,name TEXT NOT "
           "NULL,size BIGINTEGER NOT NULL,dataUri TEXT NOT NULL,parentKey TEXT NOT NULL,"
           "conflictResolution INTEGER,cacheDataUri TEXT,resourceKey TEXT,uploadUrl TEXT,checksum "
           "TEXT,is_new_file INTEGER NOT NULL,media_id INTEGER NOT NULL,date_taken INTEGER,file_type "
           "INTEGER NOT NULL,shareOwnerId TEXT,shareHash TEXT,sharePin TEXT, device_folder_name TEXT)")
FOLDERS = ("CREATE TABLE Folders (id BIGINTEGER UNIQUE,name TEXT NOT NULL,path TEXT,last_photo_id "
           "BIGINTEGER NOT NULL,last_video_id BIGINTEGER NOT NULL,is_enabled BOOLEAN,"
           "include_subfolders BOOLEAN, size_bytes BIGINTEGER DEFAULT 0)")
T0 = 1767225600000  # 2026-01-01 00:00:00 UTC, in milliseconds
ACCOUNT = '11111111-2222-3333-4444-555555555555'


class UnitedInternetCloudTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name, 'data', 'data', 'de.web.mobile.android.mail', 'databases')
        base.mkdir(parents=True)
        self.resources = base / f'{ACCOUNT}_resources.db'
        con = sqlite3.connect(self.resources)
        for statement in (RESOURCE_INFO, CONTAINER, EXIF):
            con.execute(statement)
        con.executemany('INSERT INTO resource_info (creationMillis, modificationMillis, name, '
                        'resourceURI, resourceType, size, mimetype, keep_offline) '
                        'VALUES (?,?,?,?,?,?,?,?)', [
                            (T0, T0 + 1000, 'Photos', 'res/1', 'container', 0, None, 0),
                            (T0 + 5000, T0 + 6000, 'pic.jpg', 'res/2', 'file', 1234, 'image/jpeg', 0),
                            (0, 0, 'orphan.txt', 'res/3', 'file', 5, 'text/plain', 1)])
        con.executemany('INSERT INTO resource_container (child_id, parent_id) VALUES (?, ?)',
                        [('res/2', 'res/1')])
        con.executemany('INSERT INTO resource_exif (resource_id, exif_tag_hex, exif_value) '
                        'VALUES (?,?,?)', [('res/2', '10F', 'MakerCo'), ('res/2', '110', 'Cam 1'),
                                           ('res/2', 'height', '100')])
        con.commit()
        con.close()
        self.transfer = base / 'transfer.db'
        con = sqlite3.connect(self.transfer)
        con.execute(UPLOADS)
        con.execute(FOLDERS)
        con.executemany('INSERT INTO upload_queue (account, status, failureCounter, name, size, '
                        'dataUri, parentKey, is_new_file, media_id, date_taken, file_type, '
                        'device_folder_name) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)', [
                            (ACCOUNT, 4, 0, 'a.jpg', 10, 'content://media/external/images/media/7',
                             'autobackup', 0, 7, T0, 1, 'Camera'),
                            (ACCOUNT, 5, 0, 'b.pdf', 20, 'content://provider/b', 'res/1', 1, -1, -1,
                             2, None),
                            (ACCOUNT, 9, 0, 'c.mp4', 30, 'content://media/external/video/media/8',
                             'autobackup', 0, 8, T0 + 1, 0, 'Camera')])
        con.executemany('INSERT INTO Folders VALUES (?,?,?,?,?,?,?,?)',
                        [(-123, 'Camera', 'DCIM/Camera/', -1, -1, 1, 0, 0)])
        con.commit()
        con.close()

    def tearDown(self):
        self.temp.cleanup()

    def run_artifact(self, name, files):
        context = SimpleNamespace(get_files_found=lambda: [str(f) for f in files],
                                  get_relative_path=str)
        headers, rows, source = getattr(uic, name).__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, r)) for r in rows], source

    def test_files_with_parent_and_exif(self):
        rows, source = self.run_artifact('unitedInternetCloudFiles', [self.resources])
        self.assertEqual(source, str(self.resources))
        by_name = {r['Name']: r for r in rows}
        pic = by_name['pic.jpg']
        self.assertEqual(pic['Created'], datetime(2026, 1, 1, 0, 0, 5, tzinfo=timezone.utc))
        self.assertEqual((pic['Parent Folder'], pic['Parent ID']), ('Photos', 'res/1'))
        self.assertEqual(pic['EXIF'], 'Make=MakerCo; Model=Cam 1; height=100')
        self.assertEqual((pic['App'], pic['Account Store']),
                         ('de.web.mobile.android.mail', ACCOUNT))
        self.assertEqual(by_name['orphan.txt']['Created'], '')
        self.assertEqual(by_name['orphan.txt']['Parent Folder'], '')
        self.assertEqual([r['Name'] for r in rows], ['pic.jpg', 'Photos', 'orphan.txt'])

    def test_uploads_name_status_and_source(self):
        rows, _source = self.run_artifact('unitedInternetCloudUploads', [self.transfer])
        by_name = {r['Name']: r for r in rows}
        self.assertEqual(by_name['a.jpg']['Status'], 'Cancelled (4)')
        self.assertEqual(by_name['a.jpg']['Source'], 'Automatic backup, photo (1)')
        self.assertEqual(by_name['a.jpg']['Date Taken'], datetime(2026, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(by_name['a.jpg']['Device Folder'], 'Camera')
        self.assertEqual(by_name['b.pdf']['Source'], 'Manual upload (2)')
        self.assertEqual(by_name['b.pdf']['Date Taken'], '')
        self.assertEqual(by_name['c.mp4']['Source'], 'Automatic backup, video (0)')
        self.assertEqual(by_name['c.mp4']['Status'], 9)

    def test_backup_folders(self):
        rows, _source = self.run_artifact('unitedInternetCloudBackupFolders', [self.transfer])
        self.assertEqual(rows, [{'Folder Name': 'Camera', 'Path': 'DCIM/Camera/', 'Enabled': 1,
                                 'Include Subfolders': 0, 'Size (bytes)': 0, 'Bucket ID': -123,
                                 'App': 'de.web.mobile.android.mail', 'Android User': '0'}])

    def test_older_transfer_db_without_the_newer_columns(self):
        con = sqlite3.connect(self.transfer)
        con.execute('ALTER TABLE upload_queue DROP COLUMN device_folder_name')
        con.execute('ALTER TABLE Folders DROP COLUMN size_bytes')
        con.commit()
        con.close()
        uploads, _source = self.run_artifact('unitedInternetCloudUploads', [self.transfer])
        self.assertEqual(sorted(r['Name'] for r in uploads), ['a.jpg', 'b.pdf', 'c.mp4'])
        self.assertEqual({r['Device Folder'] for r in uploads}, {''})
        folders, _source = self.run_artifact('unitedInternetCloudBackupFolders', [self.transfer])
        self.assertEqual([(r['Folder Name'], r['Size (bytes)']) for r in folders], [('Camera', '')])

    def test_declared_paths_match_every_package_and_sidecar(self):
        for package in ('de.web.mobile.android.mail', 'de.gmx.mobile.android.mail',
                        'de.eue.mobile.android.mail'):
            for key, name in (('unitedInternetCloudFiles', f'{ACCOUNT}_resources.db'),
                              ('unitedInternetCloudUploads', 'transfer.db'),
                              ('unitedInternetCloudBackupFolders', 'transfer.db')):
                patterns = uic.__artifacts_v2__[key]['paths']
                for suffix in ('', '-wal', '-journal'):
                    path = f'root/data/data/{package}/databases/{name}{suffix}'
                    self.assertTrue(any(fnmatch.fnmatchcase(path, p) for p in patterns),
                                    (key, path))

    def test_a_second_user_keeps_its_rows_apart(self):
        second = Path(self.temp.name, 'data', 'user', '10', 'de.web.mobile.android.mail',
                      'databases', 'transfer.db')
        second.parent.mkdir(parents=True)
        second.write_bytes(self.transfer.read_bytes())
        rows, _source = self.run_artifact('unitedInternetCloudBackupFolders',
                                          [self.transfer, second])
        self.assertEqual(sorted(r['Android User'] for r in rows), ['0', '10'])

    def test_another_package_is_not_read(self):
        other = Path(self.temp.name, 'data', 'data', 'de.example.mail', 'databases', 'transfer.db')
        other.parent.mkdir(parents=True)
        other.write_bytes(self.transfer.read_bytes())
        rows, source = self.run_artifact('unitedInternetCloudUploads', [other])
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
