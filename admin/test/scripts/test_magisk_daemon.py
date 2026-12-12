"""Database layouts, provenance and recorded times for the Magisk reports."""
import contextlib
import datetime
import fnmatch
import hashlib
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import magiskDaemon as module

LOG = (b'11-20 10:00:01.123  1234  1234 I : Magisk 23.0(23000) daemon started\n\x00'
       b'11-20 10:00:02.000  1234  1240 I : ** post-fs-data mode running\n\x00'
       b'\n\x00'
       b'not a daemon line\n\x00')
CANARY = b'MAGISK_VER="e66b0bf3"\nMAGISK_VER_CODE=20425\n'
LOGCAT = (b'--------- beginning of main\n'
          b'09-11 23:11:03.660   870   870 I Magisk  : Magisk e66b0bf3(20425) daemon started\n')


class MagiskDaemonTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, relative, statements):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(path)) as db:
            for statement in statements:
                db.execute(statement)
            db.commit()
        return str(path)

    def _file(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path)

    def _run(self, function, paths, infos=None):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix(),
                                  get_seeker=lambda: SimpleNamespace(file_infos=infos or {}))
        return function.__wrapped__(context)

    def _older(self):
        return self._db('data/adb/magisk.db', [
            'CREATE TABLE policies (uid INT, package_name TEXT, policy INT, until INT, logging INT, '
            'notification INT, PRIMARY KEY(uid))',
            "INSERT INTO policies VALUES (10123, 'com.example.root', 2, 0, 1, 1)",
            'CREATE TABLE settings (key TEXT, value INT, PRIMARY KEY(key))',
            "INSERT INTO settings VALUES ('magiskhide', 1)",
            'CREATE TABLE strings (key TEXT, value TEXT, PRIMARY KEY(key))',
            "INSERT INTO strings VALUES ('requester', 'com.example.manager')"])

    def test_the_patterns(self):
        cases = {'magisk_policies': ('x/data/adb/magisk.db', 'x/data/adb/magisk_old.db'),
                 'magisk_log': ('x/data/cache/magisk.log.bak', 'x/data/cache/magiskx.log'),
                 'magisk_files': ('x/data/adb/magisk/util_functions.sh', 'x/data/adb/magiskx/util_functions.sh')}
        for name, (match, decoy) in cases.items():
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(match, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)
        self.assertNotIn('magisk_hidelist', module.__artifacts_v2__)

    def test_policies_with_and_without_package_name(self):
        older = self._older()
        newer = self._db('second/data/adb/magisk.db', [
            'CREATE TABLE policies (uid INT PRIMARY KEY, policy INT, until INT, logging INT, notification INT)',
            'INSERT INTO policies VALUES (10200, 1, 1700000000, 0, 0)'])
        headers, rows, source = self._run(module.magisk_policies, [older, older, newer])
        self.assertEqual(headers, ('UID (as stored)', 'Package', 'Policy', 'Policy (as stored)', 'Until (as stored)',
                                   'Logging (as stored)', 'Notification (as stored)', 'Source File'))
        self.assertEqual(rows, [(10123, 'com.example.root', 'allow', 2, 0, 1, 1, 'data/adb/magisk.db'),
                                (10200, '', 'deny', 1, 1700000000, 0, 0, 'second/data/adb/magisk.db')])
        self.assertEqual(source.split('\n'), [older, newer])

    def test_single_contributing_store_and_no_undated_timeline(self):
        other = self._db('empty/data/adb/magisk.db', ['CREATE TABLE policies(uid INT, policy INT)'])
        path = self._older()
        headers, rows, source = self._run(module.magisk_policies, [path, other])
        self.assertNotIn('Source File', headers)
        self.assertEqual((len(rows), source), (1, path))
        for key in ('magisk_policies', 'magisk_settings', 'magisk_log'):
            self.assertEqual(module.__artifacts_v2__[key]['output_types'], ['html', 'tsv', 'lava'])

    def test_lists_report_only_fields_present_in_the_table(self):
        for name in ('hidelist', 'denylist'):
            path = self._db(name + '/data/adb/magisk.db', [
                f'CREATE TABLE {name}(package_name TEXT, process TEXT)',
                f"INSERT INTO {name} VALUES ('com.example', 'com.example:worker')"])
            _, rows, source = self._run(module.magisk_lists, [path])
            self.assertEqual(rows, [(name, 'com.example', 'com.example:worker')])
            self.assertEqual(source, path)

    def test_settings_and_strings(self):
        older = self._older()
        _headers, rows, _source = self._run(module.magisk_settings, [older])
        self.assertEqual(rows, [('settings', 'magiskhide', 1), ('strings', 'requester', 'com.example.manager')])

    def test_a_database_without_the_tables_and_one_that_is_not_a_database_are_logged(self):
        empty = self._db('data/adb/magisk.db', ['CREATE TABLE other (x)'])
        bad = self._file('second/data/adb/magisk.db', b'not a database' * 100)
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run(module.magisk_policies, [empty, bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertEqual(sum('none of the tables' in str(call) for call in log.call_args_list), 1)
        self.assertEqual(sum('DatabaseError' in str(call) or 'not opened' in str(call)
                             for call in log.call_args_list), 1)

    def test_log_lines(self):
        log = self._file('data/cache/magisk.log', LOG)
        copy = self._file('second/data/cache/magisk.log', LOG)
        older = self._file('third/data/cache/magisk.log.bak', LOGCAT)
        _headers, rows, source = self._run(module.magisk_log, [log, log, copy, older])
        self.assertEqual(rows[:3], rows[3:6])
        self.assertEqual(rows[:3] + rows[6:], [
            ('11-20 10:00:01.123', 'I', 1234, 1234, 'Magisk 23.0(23000) daemon started', 'magisk.log', 1),
            ('11-20 10:00:02.000', 'I', 1234, 1240, '** post-fs-data mode running', 'magisk.log', 2),
            ('', '', '', '', 'not a daemon line', 'magisk.log', 3),
            ('', '', '', '', '--------- beginning of main', 'magisk.log.bak', 1),
            ('09-11 23:11:03.660', 'I', 870, 870, 'Magisk e66b0bf3(20425) daemon started', 'magisk.log.bak', 2)])
        self.assertEqual(source.split('\n'), [log, copy, older])

    def test_only_system_cache_and_evidence_relative_paths(self):
        bad = self._file('data/user/0/com.example/cache/magisk.log', b'example')
        nested = self._file('data/user/0/com.example/files/data/cache/magisk.log', b'example')
        copied = self._file('data/cache/nested/magisk.log', b'example')
        for folder in ('data', 'userdata', 'partition/data', ''):
            path = self._file((folder + '/' if folder else '') + 'cache/magisk.log', b'record')
            _, rows, source = self._run(module.magisk_log, [bad, nested, copied, path])
            self.assertEqual((len(rows), source), (1, path))
        outer = self.root
        self.root = outer / 'adb/magisk/report'
        try:
            path = self._file('data/adb/magisk/util_functions.sh', b"MAGISK_VER='23.0'\n")
            _, rows, _ = self._run(module.magisk_files, [path])
            self.assertEqual((rows[0][2], rows[0][5]), ('util_functions.sh', '23.0'))
        finally:
            self.root = outer

    def test_installation_files(self):
        script = b"MAGISK_VER='23.0'\nMAGISK_VER_CODE=23000\n"
        util = self._file('data/adb/magisk/util_functions.sh', script)
        binary = self._file('data/adb/magisk/chromeos/futility', b'\x7fELF')
        copy = self._file('second/data/adb/magisk/util_functions.sh', script)
        canary = self._file('third/data/adb/magisk/util_functions.sh', CANARY)
        infos = {util: SimpleNamespace(times=SimpleNamespace(modified=1_700_000_000)),
                 binary: SimpleNamespace(times=SimpleNamespace(modified=None, modified_no_zone='1981-01-01 01:01:02'))}
        headers, rows, source = self._run(module.magisk_files, [util, util, binary, copy, canary], infos)
        self.assertEqual(headers[:2], (('Modified (file time, UTC)', 'datetime'),
                                       'Modified (file time, no zone, as recorded)'))
        when = datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=datetime.timezone.utc)
        self.assertEqual(rows, [
            ('', '1981-01-01 01:01:02', 'chromeos/futility', 4, hashlib.sha256(b'\x7fELF').hexdigest(), '', ''),
            (when, '', 'util_functions.sh', len(script), hashlib.sha256(script).hexdigest(), '23.0', 23000),
            ('', '', 'util_functions.sh', len(script), hashlib.sha256(script).hexdigest(), '23.0', 23000),
            ('', '', 'util_functions.sh', len(CANARY), hashlib.sha256(CANARY).hexdigest(), 'e66b0bf3', 20425)])
        self.assertEqual(source.split('\n'), [util, binary, copy, canary])


if __name__ == '__main__':
    unittest.main()
