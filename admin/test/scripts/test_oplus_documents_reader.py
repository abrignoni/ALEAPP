"""oplusDocumentsReader reads the databases of the OPPO document viewer (andes.oplus.documentsreader).

The tables carry the columns the module reads, as named on a private sample;
the column types and every value are invented. The cases are the path patterns (with a decoy package), the
owner's database under data/data and data/user/0 (a row both views share reported once), a second Android user
under data/user/10 whose oppo_office.db lacks word_open_info (logged by error type, its file_open_info rows still
reported), a readable database without a target table, and a file that is not a database (logged by error type,
left out of the source paths).
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import oplusDocumentsReader as module

PACKAGE = 'andes.oplus.documentsreader'
RECENT = '''
CREATE TABLE recent_open_files (_id INTEGER PRIMARY KEY, file_open_time INTEGER, file_create_time INTEGER,
    _display_name TEXT, file_ext TEXT, file_path TEXT);
INSERT INTO recent_open_files VALUES (1, 1700000000000, 1699999000000, 'a.pdf', 'pdf',
    '/storage/emulated/0/Documents/a.pdf');
INSERT INTO recent_open_files VALUES (2, 1700000100000, 0, 'b.pdf', 'pdf', '/storage/emulated/0/Documents/b.pdf');
'''
OFFICE = '''
CREATE TABLE file_operation (_id INTEGER PRIMARY KEY, operation_time INTEGER, operation_type TEXT, file_path TEXT);
CREATE TABLE file_open_info (_id INTEGER PRIMARY KEY, file_name TEXT, page INTEGER, scroll_y INTEGER);
CREATE TABLE word_open_info (_id INTEGER PRIMARY KEY, file_name TEXT, is_open INTEGER, scroll_y INTEGER);
INSERT INTO file_operation VALUES (1, 1700000000000, 'open', '/storage/emulated/0/Documents/a.pdf');
INSERT INTO file_open_info VALUES (1, '/storage/emulated/0/Documents/a.pdf', 3, 120);
INSERT INTO word_open_info VALUES (2, '/storage/emulated/0/Documents/c.docx', 1, 40);
'''
OFFICE_SECOND = '''
CREATE TABLE file_operation (_id INTEGER PRIMARY KEY, operation_time INTEGER, operation_type TEXT, file_path TEXT);
CREATE TABLE file_open_info (_id INTEGER PRIMARY KEY, file_name TEXT, page INTEGER, scroll_y INTEGER);
INSERT INTO file_open_info VALUES (1, '/storage/emulated/10/b.pdf', 1, 0);
'''


def utc(*parts):
    return datetime(*parts, tzinfo=timezone.utc)


class OplusDocumentsReaderTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, prefix, name, script):
        path = self.root / prefix / PACKAGE / 'databases' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(str(path))
        db.executescript(script)
        db.close()
        return str(path)

    def _run(self, func, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            return func.__wrapped__(context), str(log.call_args_list)

    def test_the_patterns(self):
        for name, database in (('oplus_docs_recent', 'file-recent.db'), ('oplus_docs_operations', 'oppo_office.db'),
                               ('oplus_docs_reading_positions', 'oppo_office.db')):
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(f'x/data/data/{PACKAGE}/databases/{database}', p)
                                for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(f'x/data/data/{PACKAGE}.other/databases/{database}', p)
                                 for p in patterns), name)

    def test_differing_mirror_adds_only_its_new_row(self):
        owner = self._db('data/data', 'file-recent.db', RECENT)
        mirror = self._db('data_mirror/data_ce/null/0', 'file-recent.db', RECENT +
                          "INSERT INTO recent_open_files VALUES (3, 1700000200000, 0, 'c', '', '/c');")
        (headers, rows, source), _ = self._run(module.oplus_docs_recent, [owner, mirror])
        self.assertEqual(headers[:3], (('File Opened', 'datetime'), ('File Created', 'datetime'), 'Android User'))
        self.assertEqual([r[-1] for r in rows], [2, 1, 3])
        self.assertEqual(rows[1][:3], (utc(2023, 11, 14, 22, 13, 20), utc(2023, 11, 14, 21, 56, 40), '0'))
        self.assertEqual(rows[0][1], '')
        self.assertEqual(source.splitlines(), [owner, mirror])

    def test_readable_sources_with_empty_or_absent_tables(self):
        empty = self._db('data/data', 'oppo_office.db', OFFICE_SECOND)
        missing = self._db('data/user/10', 'oppo_office.db', 'CREATE TABLE other (id INTEGER);')
        (_, rows, source), logged = self._run(module.oplus_docs_operations, [empty, missing])
        self.assertEqual(rows, [])
        self.assertEqual(source.splitlines(), [empty, missing])
        self.assertIn('file_operation', logged)

    def test_operations_and_positions_per_user(self):
        owner = self._db('data/data', 'oppo_office.db', OFFICE)
        mirror = self._db('data/user/0', 'oppo_office.db', OFFICE)
        second = self._db('data/user/10', 'oppo_office.db', OFFICE_SECOND)
        (_, rows, source), _ = self._run(module.oplus_docs_operations, [owner, mirror, second])
        self.assertEqual(rows, [(utc(2023, 11, 14, 22, 13, 20), '0', 'open', '/storage/emulated/0/Documents/a.pdf',
                                 1)])
        self.assertEqual(source.splitlines(), [owner, second])

        (headers, rows, source), logged = self._run(module.oplus_docs_reading_positions, [owner, mirror, second])
        self.assertEqual(headers[:2], ('Android User', 'Table'))
        self.assertEqual(rows, [('0', 'file_open_info', '/storage/emulated/0/Documents/a.pdf', 3, 120, '', 1),
                                ('10', 'file_open_info', '/storage/emulated/10/b.pdf', 1, 0, '', 1),
                                ('0', 'word_open_info', '/storage/emulated/0/Documents/c.docx', '', 40, 1, 2)])
        sources = source.split('\n')
        self.assertEqual(len(sources), 2)
        self.assertIn(sources[0], (owner, mirror))
        self.assertEqual(sources[1], second)
        self.assertIn('word_open_info', logged)
        self.assertIn('data/user/10/andes.oplus.documentsreader/databases/oppo_office.db', logged)
        self.assertEqual(module.__artifacts_v2__['oplus_docs_reading_positions']['output_types'],
                         ['html', 'tsv', 'lava'])

    def test_a_file_that_is_not_a_database_is_logged_and_left_out(self):
        bad = self.root / 'data/user/11' / PACKAGE / 'databases/file-recent.db'
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'not a database, just text that is long enough to fill a page header')
        good = self._db('data/data', 'file-recent.db', RECENT)
        (_, rows, source), logged = self._run(module.oplus_docs_recent, [str(bad), good])
        self.assertEqual([row[3] for row in rows], ['b.pdf', 'a.pdf'])
        self.assertEqual(source, good)
        self.assertIn('not read: DatabaseError', logged)


if __name__ == '__main__':
    unittest.main()
