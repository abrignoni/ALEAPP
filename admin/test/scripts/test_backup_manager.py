"""backupManager reads fb-schedule, the pending journals, processed and backup_enabled of the backup manager.

The files are synthetic, written here, so no value comes from an extraction. The cases are the user 0
folder (/data/backup) and a second Android user's folder (/data/system_ce/10/backup), a file listed
twice (read once), a schedule entry of 0 (no time), a journal with a repeat and a truncated tail, the
processed journal in its order, an empty backup_enabled file, a time recorded with no zone, an input whose
root is the data partition (backup/ at its top), a file of the
same name under shared storage (logged, not read), a schedule of another version and a truncated one
(logged, left out of the source paths), and the path patterns.
"""
import datetime
import fnmatch
import pathlib
import shutil
import struct
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import backupManager as module

UTC = datetime.timezone.utc


def utf(text):
    raw = text.encode('utf-8')
    return struct.pack('>H', len(raw)) + raw


def schedule(entries, version=1):
    return struct.pack('>ii', version, len(entries)) + b''.join(utf(name) + struct.pack('>q', ms)
                                                                for name, ms in entries)


class BackupManagerTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path)

    def _rel(self, path):
        return pathlib.Path(path).relative_to(self.root).as_posix()

    def _run(self, func, paths, times=None):
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=self._rel,
                                  get_seeker=lambda: SimpleNamespace(file_infos=times or {}))
        return func.__wrapped__(context)

    def test_patterns_take_the_backup_manager_files(self):
        expected = {'backupFullSchedule': 'data/backup/fb-schedule',
                    'backupPending': 'data/system_ce/10/backup/pending/journal123.tmp',
                    'backupEverBackedUp': 'data/backup/processed',
                    'backupEnabled': 'data/system_ce/10/backup/backup_enabled'}
        for name, relative in expected.items():
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch('x/' + relative, p) for p in patterns), name)
        self.assertFalse(any(fnmatch.fnmatch('x/data/backup/processed.bak', p)
                             for p in module.__artifacts_v2__['backupEverBackedUp']['paths']))

    def test_schedule_rows_per_user_with_a_file_listed_twice_read_once(self):
        owner = self._file('data/backup/fb-schedule',
                           schedule([('com.example.one', 1_700_000_000_000), ('com.example.two', 0)]))
        second = self._file('data/system_ce/10/backup/fb-schedule', schedule([('com.example.one', 1_000)]))
        headers, rows, source = self._run(module.backupFullSchedule, [owner, owner, second])

        self.assertEqual(headers, (('Time (UTC)', 'datetime'), 'Number (as stored)', 'Android User', 'Package'))
        self.assertEqual(rows, [
            (datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC), 1_700_000_000_000, '0', 'com.example.one'),
            ('', 0, '0', 'com.example.two'),
            (datetime.datetime(1970, 1, 1, 0, 0, 1, tzinfo=UTC), 1_000, '10', 'com.example.one')])
        self.assertEqual(source, f'{self._rel(owner)}\n{self._rel(second)}')

    def test_a_file_outside_the_backup_manager_folders_is_logged_and_not_read(self):
        shared = self._file('data/media/0/backup/backup_enabled', b'\x01')
        nested = self._file('data/media/0/export/data/backup/backup_enabled', b'\x01')
        app = self._file('data/data/com.example.app/files/backup/fb-schedule', schedule([('com.example.one', 5)]))
        with mock.patch.object(module, 'logfunc') as log:
            _, enabled_rows, enabled_source = self._run(module.backupEnabled, [shared, nested])
            _, schedule_rows, schedule_source = self._run(module.backupFullSchedule, [app])
        self.assertEqual((enabled_rows, enabled_source, schedule_rows, schedule_source), ([], '', [], ''))
        self.assertEqual(sum('is not under' in str(call) for call in log.call_args_list), 3)

    def test_an_input_whose_root_is_the_data_partition_is_read(self):
        owner = self._file('backup/backup_enabled', b'\x01')
        second = self._file('system_ce/10/backup/backup_enabled', b'\x00')
        _, rows, source = self._run(module.backupEnabled, [owner, second])
        self.assertEqual(rows, [('', '', '0', 'yes', 1), ('', '', '10', 'no', 0)])
        self.assertEqual(source, f'{self._rel(owner)}\n{self._rel(second)}')

    def test_report_folder_with_a_line_break_keeps_the_journal_and_its_source(self):
        relative = 'backup/pending/journal1234.tmp'
        path = str(self.root / 'report\nfolder' / relative)
        with mock.patch.object(self, '_rel', return_value=relative), \
                mock.patch('builtins.open', mock.mock_open(read_data=utf('com.example.one'))):
            _, rows, source = self._run(module.backupPending, [path])
        self.assertEqual([row[4] for row in rows], ['com.example.one'])
        self.assertEqual(source.splitlines(), [relative])

    def test_line_break_in_a_source_path_is_logged_and_other_journals_are_read(self):
        # Supply the seeker's paths directly so the case runs on Windows too.
        relatives = ['backup/pending/journal12\n34.tmp', 'backup/pending/journal12\r34.tmp',
                     'backup/pending/journal1234.tmp']
        paths = [str(self.root / relative) for relative in relatives]
        with mock.patch('builtins.open', mock.mock_open(read_data=utf('com.example.one'))) as opened, \
                mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(module.backupPending, paths)
        self.assertEqual(source, self._rel(paths[2]))
        self.assertEqual([row[3:] for row in rows], [('journal1234.tmp', 'com.example.one', 1)])
        opened.assert_called_once_with(paths[2], 'rb')
        self.assertEqual([call.args[0] for call in log.call_args_list], [
            f'Backup Manager - Pending Journals: {relative!r} not read: source path contains a line break'
            for relative in relatives[:2]
        ])

    def test_pending_journal_counts_repeats_and_logs_a_truncated_tail(self):
        journal = self._file('data/backup/pending/journal123.tmp',
                             utf('com.example.one') + utf('@pm@') + utf('com.example.one') + b'\x00\x09abc')
        times = {journal: SimpleNamespace(times=SimpleNamespace(modified=1_700_000_000))}
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, source = self._run(module.backupPending, [journal], times)
        when = datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC)
        self.assertEqual(headers[:3], (('File Time (modified, UTC)', 'datetime'), 'Modified (no zone, as stored)',
                                       'Android User'))
        self.assertEqual(rows, [(when, '', '0', 'journal123.tmp', 'com.example.one', 2),
                                (when, '', '0', 'journal123.tmp', '@pm@', 1)])
        self.assertEqual(source, self._rel(journal))
        self.assertIn('ends inside an entry', str(log.call_args_list))

    def test_processed_journal_keeps_its_order_and_a_time_with_no_zone(self):
        processed = self._file('data/system_ce/10/backup/processed',
                               utf('com.example.two') + utf('com.example.one') + b'\x00')
        times = {processed: SimpleNamespace(times=SimpleNamespace(modified=None,
                                                                  modified_no_zone='2023-11-14 23:13:20'))}
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(module.backupEverBackedUp, [processed], times)
        self.assertEqual(rows, [('', '2023-11-14 23:13:20', '10', 1, 'com.example.two'),
                                ('', '2023-11-14 23:13:20', '10', 2, 'com.example.one')])
        self.assertEqual(source, self._rel(processed))
        self.assertIn('ends inside an entry', str(log.call_args_list))

    def test_enabled_state_and_an_empty_file(self):
        enabled = self._file('data/backup/backup_enabled', b'\x01')
        empty = self._file('data/system_ce/10/backup/backup_enabled', b'')
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, _ = self._run(module.backupEnabled, [enabled, empty])
        self.assertEqual(rows, [('', '', '0', 'yes', 1), ('', '', '10', 'yes (empty file)', '')])
        self.assertIn('is empty', str(log.call_args_list))

    def test_an_out_of_range_file_time_is_left_blank(self):
        enabled = self._file('data/backup/backup_enabled', b'\x00')
        times = {enabled: SimpleNamespace(times=SimpleNamespace(modified=1e300))}
        _, rows, _ = self._run(module.backupEnabled, [enabled], times)
        self.assertEqual(rows, [('', '', '0', 'no', 0)])

    def test_a_schedule_of_another_version_is_logged_and_left_out_of_the_sources(self):
        bad = self._file('data/backup/fb-schedule', schedule([('com.example.one', 5)], version=2))
        truncated = self._file('data/system_ce/11/backup/fb-schedule', schedule([('com.example.one', 5)])[:-3])
        negative = self._file('data/system_ce/12/backup/fb-schedule', struct.pack('>ii', 1, -1))
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(module.backupFullSchedule, [bad, truncated, negative])
        self.assertEqual((rows, source), ([], ''))
        logged = str(log.call_args_list)
        self.assertEqual(sum('not read' in str(call) for call in log.call_args_list), 3)
        for reason in ('version 2, not 1', 'ends after 0 of 1 entries', 'negative entry count -1'):
            self.assertIn(reason, logged)



if __name__ == '__main__':
    unittest.main()
