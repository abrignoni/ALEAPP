"""qcrilRadio reads qcril.db, qcril_backup.db and qcril_prebuilt.db of /data/vendor/radio and its iccid_<slot> files.

The databases and files are built here with the table and column names of the public images' files and invented
values. The cases are the path patterns (with a decoy), a row in the shipped copy, a row that is not, a backup row
qcril.db does not hold, a backup with no qcril.db beside it (reported in full), a shipped copy lacking a column
or not a database (not compared), a table the shipped copy lacks, a table qcril.db lacks (logged, the file left out of the
source paths), the same file passed twice and a byte-identical copy under a second root (read once), an iccid file
of three fields, one that is not (logged, reported whole), and a qcril.db that is not a database (logged by error
type and skipped).
"""
import contextlib
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import qcrilRadio as module

OPERATOR = 'CREATE TABLE qcril_operator_type_table (MCC TEXT, MNC TEXT, TYPE TEXT, PRIMARY KEY (MCC, MNC))'
MANUAL = 'CREATE TABLE qcril_manual_prov_table (ICCID TEXT PRIMARY KEY, USER_PREF INTEGER)'


class QcrilRadioTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.live = self._db('data/vendor/radio/qcril.db', [OPERATOR, MANUAL],
                             [('qcril_operator_type_table', [('001', '01', '3gpp'), ('999', '99', '3gpp2')]),
                              ('qcril_manual_prov_table', [('89000000000000000001', 1)])])
        self.prebuilt = self._db('data/vendor/radio/qcril_prebuilt.db', [OPERATOR],
                                 [('qcril_operator_type_table', [('001', '01', '3gpp')])])
        self.backup = self._db('data/vendor/radio/qcril_backup.db', [OPERATOR],
                               [('qcril_operator_type_table', [('001', '01', '3gpp'), ('888', '88', '3gpp')])])
        self.copy = str(self.root / 'second/data/vendor/radio/qcril.db')
        pathlib.Path(self.copy).parent.mkdir(parents=True)
        shutil.copyfile(self.live, self.copy)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, relative, schema, rows):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(path)) as db:
            for statement in schema:
                db.execute(statement)
            for table, values in rows:
                db.executemany(f'INSERT INTO {table} VALUES ({", ".join("?" * len(values[0]))})', values)
            db.commit()
        return str(path)

    def _file(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path)

    def _rel(self, path):
        return pathlib.Path(path).relative_to(self.root).as_posix()

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=self._rel)
        return function.__wrapped__(context)

    def _all(self):
        return [self.live, self.live, self.prebuilt, self.backup, self.copy]

    def test_the_patterns(self):
        for name, wanted, decoy in (('qcrilOperatorType', 'x/data/vendor/radio/qcril.db',
                                     'x/data/vendor/radio/other.db'),
                                    ('radioIccidFile', 'x/data/vendor/radio/iccid_0', 'x/data/vendor/radio/imsi_0')):
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(wanted, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)

    def test_operator_rows_are_marked_against_the_shipped_copy(self):
        headers, rows, source = self._run(module.qcrilOperatorType, self._all())
        self.assertEqual(headers, ('MCC', 'MNC', 'TYPE (as stored)', 'Database File', 'In qcril_prebuilt.db'))
        self.assertEqual(rows, [('001', '01', '3gpp', 'qcril.db', 'yes'),
                                ('999', '99', '3gpp2', 'qcril.db', 'no'),
                                ('888', '88', '3gpp', 'qcril_backup.db (row not in qcril.db)', 'no')])
        self.assertEqual(source.split('\n'), [self.live, self.backup, self.prebuilt])

    def test_a_table_the_shipped_copy_and_the_backup_lack(self):
        _headers, rows, source = self._run(module.qcrilManualProvisioning, self._all())
        self.assertEqual(rows, [('89000000000000000001', 1, 'qcril.db', 'table absent from qcril_prebuilt.db')])
        self.assertEqual(source, self.live)

    def test_a_table_qcril_db_lacks_is_logged_and_the_file_left_out(self):
        bare = self._db('third/data/vendor/radio/qcril.db', [OPERATOR],
                        [('qcril_operator_type_table', [('1', '2', '3')])])
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run(module.qcrilManualProvisioning, [bare])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('third/data/vendor/radio/qcril.db: no table qcril_manual_prov_table', str(log.call_args_list))

    def test_a_qcril_db_that_is_not_a_database_is_logged_by_error_type(self):
        bad = self._file('other/data/vendor/radio/qcril.db', b'not a database' * 100)
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run(module.qcrilOperatorType, [bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('other/data/vendor/radio/qcril.db not read: DatabaseError', str(log.call_args_list))

    def test_a_backup_without_qcril_db_is_reported_in_full(self):
        backup = self._db('lone/data/vendor/radio/qcril_backup.db', [OPERATOR],
                          [('qcril_operator_type_table', [('777', '77', '3gpp')])])
        _headers, rows, source = self._run(module.qcrilOperatorType, [backup])
        self.assertEqual(rows, [('777', '77', '3gpp', 'qcril_backup.db (qcril.db table not read)',
                                 'no qcril_prebuilt.db')])
        self.assertEqual(source, backup)

    def test_a_shipped_copy_lacking_a_column_or_unreadable_is_not_compared(self):
        live = self._db('fourth/data/vendor/radio/qcril.db', [OPERATOR],
                        [('qcril_operator_type_table', [('001', '01', None)])])
        self._db('fourth/data/vendor/radio/qcril_prebuilt.db',
                 ['CREATE TABLE qcril_operator_type_table (MCC TEXT, MNC TEXT)'],
                 [('qcril_operator_type_table', [('001', '01')])])
        _headers, rows, _source = self._run(module.qcrilOperatorType, [live])
        self.assertEqual(rows, [('001', '01', None, 'qcril.db', 'not compared: qcril_prebuilt.db lacks TYPE')])
        self._file('fifth/data/vendor/radio/qcril_prebuilt.db', b'not a database' * 100)
        live = self._db('fifth/data/vendor/radio/qcril.db', [OPERATOR],
                        [('qcril_operator_type_table', [('001', '01', '3gpp')])])
        with mock.patch.object(module, 'logfunc'):
            _headers, rows, _source = self._run(module.qcrilOperatorType, [live])
        self.assertEqual(rows, [('001', '01', '3gpp', 'qcril.db', 'qcril_prebuilt.db not read')])

    def test_a_live_or_backup_table_lacking_a_column_is_not_compared_and_an_unreadable_copy_is_kept(self):
        short = 'CREATE TABLE qcril_operator_type_table (MCC TEXT, MNC TEXT)'
        live = self._db('sixth/data/vendor/radio/qcril.db', [short], [('qcril_operator_type_table', [('001', '01')])])
        self._db('sixth/data/vendor/radio/qcril_prebuilt.db', [OPERATOR],
                 [('qcril_operator_type_table', [('001', '01', None)])])
        self._db('sixth/data/vendor/radio/qcril_backup.db', [OPERATOR],
                 [('qcril_operator_type_table', [('001', '01', None)])])
        _headers, rows, _source = self._run(module.qcrilOperatorType, [live])
        self.assertEqual(rows[0][3:], ('qcril.db', 'not compared: qcril.db lacks TYPE'))
        self.assertEqual(rows[1][3:], ('qcril_backup.db (not compared: qcril.db lacks TYPE)', 'yes'))
        second = self._file('seventh/data/vendor/radio/qcril.db', b'x')
        with mock.patch.object(module.filecmp, 'cmp', side_effect=OSError):
            self.assertEqual(module._distinct([self.live, second, second.replace('seventh', 'eighth')]),  # pylint: disable=protected-access
                             [self.live, second])

    def test_a_lower_case_column_is_read_and_an_identical_backup_without_qcril_db_is_kept_beside_a_paired_one(self):
        lower = self._db('lower/data/vendor/radio/qcril.db', ['CREATE TABLE qcril_operator_type_table '
                                                              '(mcc TEXT, mnc TEXT, type TEXT)'],
                         [('qcril_operator_type_table', [('002', '02', '3gpp')])])
        _headers, rows, _source = self._run(module.qcrilOperatorType, [lower])
        self.assertEqual(rows, [('002', '02', '3gpp', 'qcril.db', 'no qcril_prebuilt.db')])
        paired = self._db('paired/data/vendor/radio/qcril_backup.db', [OPERATOR],
                          [('qcril_operator_type_table', [('777', '77', '3gpp')])])
        live = self._db('paired/data/vendor/radio/qcril.db', [OPERATOR], [])
        alone = str(self.root / 'alone/data/vendor/radio/qcril_backup.db')
        pathlib.Path(alone).parent.mkdir(parents=True)
        shutil.copyfile(paired, alone)
        _headers, rows, _source = self._run(module.qcrilOperatorType, [live, paired, alone])
        self.assertEqual([row[3] for row in rows], ['qcril_backup.db (row not in qcril.db)',
                                                    'qcril_backup.db (qcril.db table not read)'])

    def test_only_an_iccid_file_named_with_a_numeric_slot_is_read(self):
        good = self._file('data/vendor/radio/iccid_0', b'89000000000000000001f,001,01\x00')
        backup = self._file('data/vendor/radio/iccid_0.bak', b'89000000000000000002f,001,01\x00')
        _headers, rows, source = self._run(module.radioIccidFile, [good, backup])
        self.assertEqual(([row[0] for row in rows], source), (['0'], good))

    def test_an_iccid_file_keeps_its_bytes_but_the_closing_nul(self):
        path = self._file('data/vendor/radio/iccid_0', b' 89f\xff,001,01\n\x00\x00')
        _headers, rows, _source = self._run(module.radioIccidFile, [path])
        self.assertEqual(rows, [('0', ' 89f\\xff', '001', '01\n')])

    def test_iccid_files(self):
        good = self._file('data/vendor/radio/iccid_0', b'89000000000000000001f,001,01\x00')
        empty = self._file('data/vendor/radio/iccid_1', b'null,null,null\x00')
        odd = self._file('data/vendor/radio/iccid_2', b'garbage\x00')
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, source = self._run(module.radioIccidFile, [good, good, empty, odd])
        self.assertEqual(headers, ('Slot (from file name)', 'ICCID (field 1, as stored)', 'Field 2 (as stored)',
                                   'Field 3 (as stored)'))
        self.assertEqual(rows, [('0', '89000000000000000001f', '001', '01'), ('1', 'null', 'null', 'null'),
                                ('2', 'garbage', '', '')])
        self.assertEqual(source.split('\n'), [good, empty, odd])
        self.assertIn('data/vendor/radio/iccid_2: not three comma-separated fields', str(log.call_args_list))


if __name__ == '__main__':
    unittest.main()
