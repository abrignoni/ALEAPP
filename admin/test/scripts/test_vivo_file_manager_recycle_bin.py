"""vivoFileManagerRecycleBin reads the vivo file manager's recycle bin (.vivoFileRecycleBin/fm_recycle.db).

Every database and file is synthetic, written by vivo_recycle_bin_fixture.py, so no value comes from an
extraction. The cases: the path pattern (the bin's database and its sidecars, not the recycled files, not the
vivo gallery's .vivoRecycleBin); the owner's database under two shared storage spellings read once, keyed by
(user, path below the storage root), and a second user's read on its own; copies that differ keeping each
copy's own rows; a copy of a bin under another user; a pull of /sdcard; only a database directly in the bin
folder read; the recycled files neither read nor listed; the source list holding the databases that gave rows,
a rolled-back journal and their folders; a database without the table or with fewer columns; a table
WITHOUT ROWID; the read going
through scripts/sqlite_journal.py; dates; and log lines naming the relative path only.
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

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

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
                               ('/x/storage/emulated/0/.vivoFileRecycleBin/a/b.jpg', False),
                               ('/x/data/media/0/Android/data/com.vivo.gallery/files/internal/.vivoRecycleBin/'
                                'databases/x.db', False),
                               ('/x/data/media/0/fm_recycle.db', False)):
            self.assertEqual(any(fnmatch.fnmatchcase(path, p) for p in patterns), expected, path)

    def test_rows_users_and_sources(self):
        written = fixture.build_tree(str(self.root))
        headers, rows, source = self._run()
        self.assertEqual(headers[0], ('Date Added', 'datetime'))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        self.assertNotIn('Media', names)
        self.assertNotIn('In fm_recycle.db', names)
        self.assertNotIn('Source File', names)
        by_id = {row[column(headers, 'Row ID')]: row for row in rows}
        # the owner's two spellings give one set of rows; the second user adds one; the decoy adds none
        self.assertEqual(len(rows), 4)
        self.assertEqual(sorted(by_id), [1, 2, 3, 7])
        self.assertEqual(by_id[1], (T0, '0', '/storage/emulated/0/DCIM/Example/example_photo.jpg', 'example_photo.jpg',
                                    len(fixture.png_bytes()), 0, 1,
                                    '/storage/emulated/0/.vivoFileRecycleBin/example_photo.jpg', fixture.T0, 1))
        self.assertEqual(by_id[7][column(headers, 'Android User')], '10')
        # the databases that gave rows and their folders; the second spelling gave no row of its own
        self.assertEqual(source.split('\n'), [written['owner'], os.path.dirname(written['owner']),
                                              written['second'], os.path.dirname(written['second'])])

    def test_recycled_files_are_not_read(self):
        fixture.build_tree(str(self.root))
        with mock.patch('builtins.open', wraps=open) as opened:
            _, _, source = self._run()
        touched = [str(call.args[0]) for call in opened.call_args_list if call.args]
        for name in fixture.OWNER_FILES:
            self.assertFalse(any(path.endswith(name) for path in touched), name)
            self.assertFalse(any(path.endswith(name) for path in source.split('\n')), name)

    def test_copies_that_differ_keep_each_copy_rows(self):
        first = self.root / 'data/media/0' / fixture.BIN / 'fm_recycle.db'
        other = self.root / 'storage/emulated/0' / fixture.BIN / 'fm_recycle.db'
        shared = fixture.owner_rows()[0]
        fixture.write_database(str(first), [shared])
        fixture.write_database(str(other), [shared, fixture.owner_rows()[2]])
        headers, rows, source = self._run()
        self.assertEqual(sorted(row[column(headers, 'Row ID')] for row in rows), [1, 3])
        self.assertEqual(source.split('\n'), [str(first), str(first.parent), str(other), str(other.parent)])

    def test_the_same_path_under_two_users_is_two_keys(self):
        # As the CI second-tenant leg does: user 0's bin copied under user 11, rows identical.
        fixture.build_tree(str(self.root))
        shutil.copytree(self.root / 'data/media/0' / fixture.BIN, self.root / 'data/media/11' / fixture.BIN)
        headers, rows, _ = self._run()
        user = column(headers, 'Android User')
        self.assertEqual(sorted(row[column(headers, 'Row ID')] for row in rows if row[user] == '11'), [1, 2, 3])
        self.assertEqual(len(rows), 7)

    def test_a_pull_of_sdcard(self):
        database = self.root / 'sdcard' / fixture.BIN / 'fm_recycle.db'
        fixture.write_database(str(database), fixture.owner_rows()[:1])
        headers, rows, _ = self._run()
        (row,) = rows
        self.assertEqual(row[column(headers, 'Android User')], '')

    def test_only_the_database_in_the_bin_folder_is_read(self):
        nested = self.root / 'data/media/0' / fixture.BIN / 'example_folder' / 'fm_recycle.db'
        fixture.write_database(str(nested), fixture.owner_rows())
        _, rows, source = self._run()
        self.assertEqual((rows, source), ([], ''))

    def test_a_rolled_back_journal_is_a_source(self):
        built = self.root / 'built.db'
        fixture.write_database(str(built), fixture.owner_rows())
        con = sqlite3.connect(str(built))
        con.execute('CREATE TABLE pad (x)')
        con.executemany('INSERT INTO pad VALUES (?)', [('p' * 200,)] * 2000)
        con.commit()
        con.isolation_level = None
        con.execute('PRAGMA cache_size=1')
        con.execute('BEGIN IMMEDIATE')
        con.execute("UPDATE pad SET x = 'q' || x")
        con.execute('DELETE FROM recycle_files WHERE _id = 3')
        database = self.root / 'data/media/0' / fixture.BIN / 'fm_recycle.db'
        database.parent.mkdir(parents=True)
        shutil.copyfile(built, database)
        shutil.copyfile(f'{built}-journal', f'{database}-journal')
        con.execute('COMMIT')
        con.close()
        built.unlink()
        headers, rows, source = self._run()
        self.assertEqual(sorted(row[column(headers, 'Row ID')] for row in rows), [1, 2, 3])
        self.assertEqual(source.split('\n'), [str(database), f'{database}-journal', str(database.parent)])

    def test_no_table_and_fewer_columns(self):
        empty = self.root / 'data/media/0' / fixture.BIN / 'fm_recycle.db'
        empty.parent.mkdir(parents=True)
        sqlite3.connect(str(empty)).execute('CREATE TABLE other (x)').connection.close()
        _, rows, source = self._run()
        self.assertEqual((rows, source), ([], ''))  # gave no rows, so not a source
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

    def test_a_table_without_rowid(self):
        path = self.root / 'data/media/0' / fixture.BIN / 'fm_recycle.db'
        path.parent.mkdir(parents=True)
        fixture.write_database(str(path), [(7, 'b.txt', T0.timestamp() * 1000), (3, 'a.txt', T0.timestamp() * 1000)],
                               schema='CREATE TABLE recycle_files (_id INTEGER PRIMARY KEY, name, date_added) '
                                      'WITHOUT ROWID')
        headers, rows, _ = self._run()
        self.assertEqual([row[column(headers, 'Name')] for row in rows], ['a.txt', 'b.txt'])

        path.unlink()
        fixture.write_database(str(path), [('b.txt',), ('a.txt',)],
                               schema='CREATE TABLE recycle_files (name PRIMARY KEY) WITHOUT ROWID')
        headers, rows, _ = self._run()
        self.assertEqual(sorted(row[column(headers, 'Name')] for row in rows), ['a.txt', 'b.txt'])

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
        self.assertEqual((rows, source), ([], ''))
        self.assertTrue(self.logged)
        for line in self.logged:
            self.assertNotIn(str(self.root), line)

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
