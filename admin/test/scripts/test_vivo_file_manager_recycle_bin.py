"""vivoFileManagerRecycleBin reads the vivo file manager's recycle bin (.vivoFileRecycleBin/fm_recycle.db).

Every database and file is synthetic, written by vivo_recycle_bin_fixture.py, so no value comes from an
extraction. The cases: the path pattern (the bin, not the vivo gallery's .vivoRecycleBin); the owner's
database under two shared storage spellings read once and a second user's read on its own; a recycled file
shown as media by content; a row whose file is absent; a file no row names getting its own row, and a file
inside a recycled folder getting none; files matched under the user of the database's folder (a path
naming another user, a pull of /sdcard); membership blank when no database can tell; copies that differ keeping each copy's own rows; a database without
the table or with fewer columns; the read going through scripts/sqlite_journal.py; dates; and log lines
naming the relative path only.
"""
import fnmatch
import os
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))

import vivo_recycle_bin_fixture as fixture  # pylint: disable=wrong-import-position

from scripts.artifacts import vivoFileManagerRecycleBin as module  # pylint: disable=wrong-import-position

T0 = datetime(2026, 1, 1, tzinfo=timezone.utc)


def column(headers, name):
    return [index for index, header in enumerate(headers)
            if (header[0] if isinstance(header, tuple) else header) == name][0]


class VivoRecycleBinTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.logged = []
        patcher = mock.patch.object(module, 'logfunc', self.logged.append)
        patcher.start()
        self.addCleanup(patcher.stop)
        media = mock.patch.object(module, 'check_in_media', side_effect=self._check_in)
        self.check_in = media.start()
        self.addCleanup(media.stop)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    @staticmethod
    def _check_in(path, name=''):
        with open(path, 'rb') as handle:
            head = handle.read(8)
        return f'media:{name}:png' if head.startswith(b'\x89PNG') else f'media:{name}'

    def _files(self):
        return sorted(str(path) for path in self.root.rglob('*') if path.is_file())

    def _context(self, files=None):
        files = self._files() if files is None else files
        return SimpleNamespace(
            get_files_found=lambda: files,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())

    def _run(self, files=None):
        return module.vivo_file_manager_recycle_bin.__wrapped__(self._context(files))

    def test_the_path_pattern(self):
        patterns = module.__artifacts_v2__['vivo_file_manager_recycle_bin']['paths']
        for path, expected in (('/x/data/media/0/.vivoFileRecycleBin/fm_recycle.db', True),
                               ('/x/data/media/0/.vivoFileRecycleBin/fm_recycle.db-journal', True),
                               ('/x/storage/emulated/0/.vivoFileRecycleBin/a/b.jpg', True),
                               ('/x/data/media/0/Android/data/com.vivo.gallery/files/internal/.vivoRecycleBin/'
                                'databases/x.db', False),
                               ('/x/data/media/0/fm_recycle.db', False)):
            self.assertEqual(any(fnmatch.fnmatchcase(path, p) for p in patterns), expected, path)

    def test_rows_media_orphans_and_users(self):
        written = fixture.build_tree(str(self.root))
        headers, rows, source = self._run()
        self.assertEqual(headers[0], ('Date Added', 'datetime'))
        self.assertEqual(headers[1], ('Media', 'media'))
        self.assertNotIn('Source File', headers)
        user, recycle, media, in_db = (column(headers, name) for name in
                                       ('Android User', 'Recycle Path', 'Media', 'In fm_recycle.db'))
        by_id = {row[column(headers, 'Row ID')]: row for row in rows if row[in_db] == 'Yes'}
        # the owner's two spellings give one set of rows; the second user adds one; the decoy adds none
        self.assertEqual(sorted(by_id), [1, 2, 3, 7])
        self.assertEqual(len([row for row in rows if row[in_db] == 'Yes']), 4)
        photo = by_id[1]
        self.assertEqual(photo[:3], (T0, 'media:example_photo.jpg:png', '0'))
        self.assertEqual(photo[3:10], (
            '/storage/emulated/0/DCIM/Example/example_photo.jpg', 'example_photo.jpg', len(fixture.png_bytes()), 0,
            1, '/storage/emulated/0/.vivoFileRecycleBin/example_photo.jpg', fixture.T0))
        self.assertEqual(by_id[2][media], '')  # a recycled folder is not itself a file
        self.assertEqual(by_id[3][media], '')  # its file is not in the extraction
        self.assertEqual(by_id[7][user], '10')
        orphans = [row for row in rows if row[in_db] == 'No']
        self.assertEqual(len(orphans), 1)  # stray_file.txt; example_folder/inside.txt belongs to row 2
        self.assertEqual(orphans[0][:3], ('', 'media:stray_file.txt', '0'))
        self.assertTrue(orphans[0][recycle].endswith('.vivoFileRecycleBin/stray_file.txt'))
        self.assertFalse(orphans[0][recycle].startswith(str(self.root)))
        sources = source.split('\n')
        for label in ('owner', 'owner_view', 'second'):
            self.assertIn(written[label], sources)
        self.assertNotIn(written['decoy'], sources)

    def test_copies_that_differ_keep_each_copy_rows(self):
        first = self.root / 'data/media/0' / fixture.BIN / 'fm_recycle.db'
        other = self.root / 'storage/emulated/0' / fixture.BIN / 'fm_recycle.db'
        shared = fixture.owner_rows()[0]
        fixture.write_database(str(first), [shared])
        fixture.write_database(str(other), [shared, fixture.owner_rows()[2]])
        headers, rows, _ = self._run()
        self.assertEqual(sorted(row[column(headers, 'Row ID')] for row in rows), [1, 3])

    def test_no_table_and_fewer_columns(self):
        empty = self.root / 'data/media/0' / fixture.BIN / 'fm_recycle.db'
        empty.parent.mkdir(parents=True)
        sqlite3.connect(str(empty)).execute('CREATE TABLE other (x)').connection.close()
        _, rows, source = self._run()
        self.assertEqual(rows, [])
        self.assertEqual(source, str(empty))  # examined, so still a source
        self.assertTrue(any('has no recycle_files table' in line for line in self.logged))

        empty.unlink()
        fixture.write_database(str(empty), [(5, 'old.txt', T0.timestamp() * 1000)],
                               schema='CREATE TABLE recycle_files (_id, name, date_added)')
        headers, rows, _ = self._run()
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row[column(headers, 'Name')], 'old.txt')
        self.assertEqual(row[column(headers, 'Original Path')], '')
        self.assertEqual(row[column(headers, 'Recycle Path')], '')
        self.assertEqual(row[0], T0)

    def test_reads_through_the_shared_journal_reader(self):
        database = self.root / 'data/media/0' / fixture.BIN / 'fm_recycle.db'
        fixture.write_database(str(database), fixture.owner_rows()[:1])
        with mock.patch.object(module, 'read_sqlite_with_rollback',
                               wraps=module.read_sqlite_with_rollback) as reader:
            _, rows, _ = self._run()
        self.assertEqual(len(rows), 1)
        self.assertEqual(reader.call_args.args[0], str(database))
        self.assertIn('data/media/0/.vivoFileRecycleBin/fm_recycle.db', reader.call_args.args[2])

    def test_an_unreadable_database_is_logged_by_relative_path(self):
        database = self.root / 'data/media/0' / fixture.BIN / 'fm_recycle.db'
        database.parent.mkdir(parents=True)
        database.write_bytes(b'SQLite format 3\x00' + b'\xff' * 200)
        _, rows, source = self._run()
        self.assertEqual(rows, [])
        self.assertEqual(source, str(database))
        self.assertTrue(self.logged)
        for line in self.logged:
            self.assertNotIn(str(self.root), line)

    def _bin(self, prefix, rows=None, files=(), schema=fixture.SCHEMA):
        base = self.root / prefix / fixture.BIN
        base.mkdir(parents=True, exist_ok=True)
        if rows is not None:
            fixture.write_database(str(base / 'fm_recycle.db'), rows, schema=schema)
        for relative in files:
            target = base / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(fixture.png_bytes())
        return base

    def test_files_are_matched_under_the_database_folder_user(self):
        # User 0's database names a path in user 10's storage; user 10's file is not attached to it.
        self._bin('data/media/0', [(1, '/storage/emulated/10/.vivoFileRecycleBin/x.jpg', '/storage/emulated/10/x.jpg',
                                    'x.jpg', 1, fixture.T0, 69, 0)])
        self._bin('data/media/10', files=('x.jpg',))
        headers, rows, _ = self._run()
        media, user, in_db = (column(headers, name) for name in ('Media', 'Android User', 'In fm_recycle.db'))
        listed = [row for row in rows if row[in_db] == 'Yes']
        others = [row for row in rows if row[in_db] != 'Yes']
        self.assertEqual([(row[user], row[media]) for row in listed], [('0', '')])
        self.assertEqual([(row[user], row[media]) for row in others], [('10', 'media:x.jpg:png')])
        self.assertEqual(others[0][in_db], '')  # user 10's bin has no database: membership cannot be told

    def test_a_copy_of_a_bin_under_another_user_matches_its_own_files(self):
        # As the CI second-tenant leg does: user 0's bin copied under user 11, recycle paths still naming user 0.
        fixture.build_tree(str(self.root))
        shutil.copytree(self.root / 'data/media/0' / fixture.BIN, self.root / 'data/media/11' / fixture.BIN)
        headers, rows, _ = self._run()
        user, media, in_db = (column(headers, name) for name in ('Android User', 'Media', 'In fm_recycle.db'))
        eleven = [row for row in rows if row[user] == '11']
        self.assertEqual(sorted((row[in_db], row[media]) for row in eleven),
                         [('No', 'media:stray_file.txt'), ('Yes', ''), ('Yes', ''), ('Yes', 'media:example_photo.jpg:png')])
        self.assertEqual(len(rows), 5 + len(eleven))

    def test_a_pull_of_sdcard_matches_its_own_files(self):
        self._bin('sdcard', [(1, '/sdcard/.vivoFileRecycleBin/a.jpg', '/sdcard/DCIM/a.jpg', 'a.jpg', 1, fixture.T0,
                              69, 0)], files=('a.jpg',))
        headers, rows, _ = self._run()
        (row,) = rows
        self.assertEqual((row[column(headers, 'Media')], row[column(headers, 'In fm_recycle.db')]),
                         ('media:a.jpg:png', 'Yes'))

    def test_membership_is_blank_when_the_database_cannot_tell(self):
        self._bin('data/media/0', files=('a.jpg',))                       # no database
        broken = self._bin('data/media/11', files=('b.jpg',))
        (broken / 'fm_recycle.db').write_bytes(b'SQLite format 3\x00' + b'\xff' * 200)  # unreadable
        self._bin('data/media/12', [(1, 'c.jpg', fixture.T0)], files=('d.jpg',),
                  schema='CREATE TABLE recycle_files (_id, name, date_added)')  # no recycle_path
        headers, rows, _ = self._run()
        status = {row[column(headers, 'Android User')]: row[column(headers, 'In fm_recycle.db')] for row in rows
                  if row[column(headers, 'Row ID')] == ''}
        self.assertEqual(status, {'0': '', '11': '', '12': ''})

    def test_dates(self):
        for value, expected in ((fixture.T0, T0), (0, ''), (-5, ''), (None, ''), ('1767225600000', ''),
                                (True, ''), (float('nan'), ''), (float('inf'), ''), (10 ** 30, '')):
            self.assertEqual(module._ms_to_utc(value), expected, value)  # pylint: disable=protected-access

    def test_storage_places(self):
        place = module._storage_place  # pylint: disable=protected-access
        self.assertEqual(place('data/media/0/.vivoFileRecycleBin/a.jpg'), ('0', '.vivoFileRecycleBin/a.jpg'))
        self.assertEqual(place('Dump/mnt/runtime/write/emulated/0/.vivoFileRecycleBin/a.jpg'),
                         ('0', '.vivoFileRecycleBin/a.jpg'))
        self.assertEqual(place('/storage/emulated/10/x'), ('10', 'x'))
        self.assertEqual(place('sdcard/.vivoFileRecycleBin/a'), ('', 'sdcard/.vivoFileRecycleBin/a'))


if __name__ == '__main__':
    unittest.main()
