"""Google Drive items, their stored files, accounts and Android users."""
import json
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import Cello  # pylint: disable=wrong-import-position

APP = 'com.google.android.apps.docs'
CREATED = 1700000000000


def write_database(path, items, blob_keys=()):
    """items: (id, title). blob_keys: (item id, blobKey)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE items(stable_id INTEGER PRIMARY KEY, created_date, title, modified_date, '
               'shared_with_me_date, modified_by_me_date, viewed_by_me_date, mime_type, quota_bytes, '
               'is_folder, is_owner, trashed)')
    db.execute('CREATE TABLE item_properties(item_stable_id, key, value)')
    db.executemany("INSERT INTO items VALUES (?,?,?,0,0,0,0,'image/png',1,0,1,0)",
                   [(number, CREATED, title) for number, title in items])
    db.executemany('INSERT INTO item_properties VALUES (?,?,?)',
                   [(number, f'{APP}:content_metadata_{key}', json.dumps({'blobKey': key}))
                    for number, key in blob_keys])
    db.commit()
    db.close()
    return path


def write_blob(path, data=b'blob'):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


class CelloTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def run_artifact(self, files):
        context = SimpleNamespace(
            get_files_found=lambda: [str(path) for path in files],
            get_relative_path=lambda path: str(pathlib.Path(path).relative_to(self.root)))
        with mock.patch.object(Cello, 'check_in_media',
                               lambda path, name='': str(pathlib.Path(path).relative_to(self.root))), \
                mock.patch.object(Cello, 'logfunc'):
            headers, rows, source = Cello.get_Cello.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        self.assertTrue(all(len(row) == len(names) for row in rows))
        return [dict(zip(names, row)) for row in rows], source.split('\n') if source else []

    def test_accounts_users_and_stored_files(self):
        owner = self.root / 'data/data' / APP
        second = self.root / 'data/user/10' / APP
        files = [
            write_database(owner / 'app_cello/a@example/cello.db', [(1, 'one'), (2, 'two')],
                           [(1, '0_one_blob'), (2, '0_two_blob'), (2, '0_more_blob'), (9, '0_gone_blob')]),
            write_database(owner / 'app_cello/b@example/cello.db', []),
            write_database(second / 'app_cello/c@example/cello.db', [(1, 'three')], [(1, '0_one_blob')]),
            write_blob(owner / 'cache/shiny_blobs/blobs/0_one_blob'),
            write_blob(owner / 'files/shiny_blobs/blobs/0_two_blob'),
            write_blob(owner / 'cache/shiny_blobs/blobs/0_more_blob'),
            write_blob(owner / 'cache/shiny_blobs/blobs/0_unnamed_blob')]
        rows, sources = self.run_artifact(files)
        base = f'data/data/{APP}'
        self.assertEqual(
            [(row['File Name'], row['Stored File'], row['Account'], row['Android User']) for row in rows],
            [('one', f'{base}/cache/shiny_blobs/blobs/0_one_blob', 'a@example', '0'),
             ('two', [f'{base}/files/shiny_blobs/blobs/0_two_blob',
                      f'{base}/cache/shiny_blobs/blobs/0_more_blob'], 'a@example', '0'),
             ('three', '', 'c@example', '10'),
             ('', f'{base}/cache/shiny_blobs/blobs/0_unnamed_blob', '', '0')])
        self.assertEqual(sources, [str(files[0]), str(files[1]), str(files[2]), str(files[6])])

    def test_differing_storage_copies_share_rows_and_files(self):
        first = write_database(self.root / 'data/data' / APP / 'app_cello/a@example/cello.db',
                               [(1, 'one'), (2, 'two')], [(1, '0_one_blob')])
        other = write_database(self.root / 'data_mirror/data_ce/null/0' / APP / 'app_cello/a@example/cello.db',
                               [(1, 'one'), (3, 'three')], [(1, '0_one_blob')])
        blob = write_blob(self.root / 'data/data' / APP / 'cache/shiny_blobs/blobs/0_one_blob')
        rows, _ = self.run_artifact([first, other, blob])
        self.assertEqual([row['File Name'] for row in rows], ['one', 'two', 'three'])
        self.assertTrue(rows[0]['Stored File'])

    def test_the_app_folder_can_be_the_first_of_the_extraction(self):
        rows, _ = self.run_artifact([
            write_database(self.root / APP / 'app_cello/a@example/cello.db', [(1, 'one')], [(1, '0_one_blob')]),
            write_blob(self.root / APP / 'cache/shiny_blobs/blobs/0_one_blob')])
        self.assertEqual([(row['File Name'], bool(row['Stored File'])) for row in rows], [('one', True)])

    def test_files_of_one_name_are_all_shown_when_they_differ(self):
        app = self.root / 'data/data' / APP
        folders = [app / name / 'shiny_blobs/blobs' for name in ('cache', 'files')]
        files = [write_database(app / 'app_cello/a@example/cello.db', [(1, 'one')], [(1, '0_one_blob')])]
        for folder, data in zip(folders, (b'first', b'other')):
            files += [write_blob(folder / '0_one_blob', data), write_blob(folder / '0_alone_blob', data),
                      write_blob(folder / '0_same_blob')]
        rows, _ = self.run_artifact(files)
        self.assertEqual(len(rows[0]['Stored File']), 2)
        self.assertEqual([row['Stored File'].rsplit('/', 1)[-1] for row in rows[1:]],
                         ['0_alone_blob', '0_alone_blob', '0_same_blob'])

    def test_a_stored_file_that_was_not_staged_stops_nothing(self):
        app = self.root / 'data/data' / APP
        name = 'shiny_blobs/blobs/0_one_blob'
        database = write_database(app / 'app_cello/a@example/cello.db', [(1, 'one')], [(1, '0_one_blob')])
        good = write_blob(app / 'cache' / name)
        for files in ([database, good, app / 'files' / name], [database, app / 'files' / name, good]):
            rows, _ = self.run_artifact(files)
            self.assertEqual([(row['File Name'], row['Stored File']) for row in rows],
                             [('one', str(good.relative_to(self.root)))])

    def test_a_rollback_copy_finds_the_live_file(self):
        copy = write_database(self.root / 'data/misc_ce/0/rollback/5' / APP / 'app_cello/a@example/cello.db',
                              [(1, 'old')], [(1, '0_one_blob')])
        blob = write_blob(self.root / 'data/data' / APP / 'cache/shiny_blobs/blobs/0_one_blob')
        rows, _ = self.run_artifact([copy, blob])
        self.assertEqual(len(rows), 1)
        self.assertTrue(rows[0]['Stored File'])

    def test_a_damaged_database_does_not_stop_the_others(self):
        damaged = self.root / 'data/data' / APP / 'app_cello/a@example/cello.db'
        damaged.parent.mkdir(parents=True)
        damaged.write_bytes(b'SQLite format 3\x00' + b'\xff' * 5000)
        good = write_database(self.root / 'data/data' / APP / 'app_cello/b@example/cello.db', [(1, 'one')])
        rows, _ = self.run_artifact([damaged, good])
        self.assertEqual([row['File Name'] for row in rows], ['one'])

    def test_a_database_opened_alone(self):
        path = write_database(self.root / 'cello.db', [(1, 'one')])
        shutil.copy(path, self.root / 'other.db')
        rows, _ = self.run_artifact([path, self.root / 'other.db'])
        self.assertEqual([(row['File Name'], row['Account'], row['Android User']) for row in rows],
                         [('one', '', '')])


if __name__ == '__main__':
    unittest.main()
