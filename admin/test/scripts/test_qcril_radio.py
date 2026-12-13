"""Qualcomm radio reports tested with synthetic SQLite stores and slot files."""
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

MANUAL = 'CREATE TABLE qcril_manual_prov_table (ICCID TEXT PRIMARY KEY, USER_PREF INTEGER)'


class QcrilRadioTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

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

    def _manual(self, relative, rows, schema=MANUAL):
        return self._db(relative, [schema], [('qcril_manual_prov_table', rows)])

    def test_radio_folder_and_sidecars(self):
        self.assertNotIn('qcrilOperatorType', module.__artifacts_v2__)
        for name, leaf in (('qcrilManualProvisioning', 'qcril.db'), ('qcrilManualProvisioning', 'qcril_backup.db'),
                           ('radioIccidFile', 'iccid_0')):
            patterns = module.__artifacts_v2__[name]['paths']
            for root in ('data', 'userdata'):
                for suffix in (('', '-wal', '-shm', '-journal') if leaf.endswith('.db') else ('',)):
                    self.assertTrue(any(fnmatch.fnmatch(f'{root}/vendor/radio/{leaf}{suffix}', p) for p in patterns))
            self.assertFalse(any(fnmatch.fnmatch('userdata/vendor/radio/qcril_prebuilt.db', p) for p in patterns))

    def test_backup_rows_and_source_paths(self):
        live = self._manual('data/vendor/radio/qcril.db', [('001', 1)])
        backup = self._manual('data/vendor/radio/qcril_backup.db', [('001', 1), ('002', 0)])
        other = self._manual('userdata/vendor/radio/qcril.db', [('001', 1)])
        decoy = self._manual('data/vendor/radio/qcril_old/qcril.db', [('003', 1)])
        headers, rows, sources = self._run(module.qcrilManualProvisioning, [live, live, backup, other, decoy])
        self.assertEqual(headers, ('ICCID', 'USER_PREF (as stored)', 'Source File'))
        self.assertEqual(rows, [('001', 1, self._rel(live)), ('002', 0, self._rel(backup)),
                                ('001', 1, self._rel(other))])
        self.assertEqual(sources.splitlines(), [live, backup, other])

    def test_backup_belongs_to_its_own_store(self):
        live = self._manual('vendor/radio/qcril.db', [('001', 1)])
        elsewhere = self._manual('second/vendor/radio/qcril_backup.db', [('002', 1)])
        _, rows, sources = self._run(module.qcrilManualProvisioning, [live, elsewhere])
        self.assertEqual(rows, [('001', 1, self._rel(live))])
        self.assertEqual(sources, live)

    def test_absent_pref_is_not_stored_null(self):
        live = self._manual('data/vendor/radio/qcril.db', [('001',)],
                            'CREATE TABLE qcril_manual_prov_table (iccid TEXT)')
        backup = self._manual('data/vendor/radio/qcril_backup.db', [('001', None)], MANUAL.lower())
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, sources = self._run(module.qcrilManualProvisioning, [live, backup])
        self.assertEqual(len(rows), 2)
        self.assertEqual(sources.splitlines(), [live, backup])
        self.assertIn('USER_PREF', str(log.call_args_list))

    def test_no_match_claim_when_both_lack_a_preference(self):
        schema = 'CREATE TABLE qcril_manual_prov_table (ICCID TEXT)'
        live = self._manual('data/vendor/radio/qcril.db', [('001',)], schema)
        backup = self._manual('data/vendor/radio/qcril_backup.db', [('001',)], schema)
        with mock.patch.object(module, 'logfunc'):
            _, rows, _ = self._run(module.qcrilManualProvisioning, [live, backup])
        self.assertEqual([row[-1] for row in rows], [self._rel(live), self._rel(backup)])

    def test_bad_live_does_not_hide_readable_rows(self):
        live = self._file('data/vendor/radio/qcril.db', b'bad database')
        backup = self._manual('data/vendor/radio/qcril_backup.db', [('002', 0)])
        other = self._manual('userdata/vendor/radio/qcril.db', [('001', 1)])
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, sources = self._run(module.qcrilManualProvisioning, [live, backup, other])
        self.assertEqual(rows, [('002', 0, self._rel(backup)), ('001', 1, self._rel(other))])
        self.assertEqual(sources.splitlines(), [backup, other])
        self.assertIn('DatabaseError', str(log.call_args_list))

    def test_iccid_slot_paths_and_literal_nulls(self):
        paths = [self._file(f'{root}/vendor/radio/iccid_0', b'null,null,null\x00') for root in ('data', 'userdata')]
        archive = self._file('data/vendor/radio/iccid_archive/iccid_0', b'old,001,01\x00')
        backup = self._file('data/vendor/radio/iccid_0.bak', b'old,001,01\x00')
        headers, rows, sources = self._run(module.radioIccidFile, [*paths, paths[0], archive, backup])
        self.assertEqual(headers[-1], 'Source File')
        self.assertEqual(rows, [('0', 'null', 'null', 'null', self._rel(path)) for path in paths])
        self.assertEqual(sources.splitlines(), paths)

    def test_iccid_bytes_and_text_remain_distinct(self):
        raw = self._file('vendor/radio/iccid_1', b' 89f\xff,001,01\n\x00')
        literal = self._file('vendor/radio/iccid_2', b' 89f\\xff,001,01\n\x00')
        odd = self._file('vendor/radio/iccid_3', b'garbage\x00')
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, _ = self._run(module.radioIccidFile, [raw, literal, odd])
        self.assertEqual([row[1:4] for row in rows], [(' 89f\\xff', '001', '01\n'), (' 89f\\\\xff', '001', '01\n'),
                                                    ('garbage', '', '')])
        self.assertIn('not three comma-separated fields', str(log.call_args_list))


if __name__ == '__main__':
    unittest.main()
