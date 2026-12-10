"""updateEngine reads the update_engine preferences and its log files.

The files are built here with the names and line format of the public images' files and invented values. The cases
are the path patterns (with a decoy), the three known keys and an unknown one, the same file passed twice and a
byte-identical copy under a second root with the same recorded file time (read once; with another time both are
read), a file time recorded in UTC and one recorded with no zone, log lines with and without a severity and one
that does not match (numbered as in the file, after a blank line), the per-file summary with its exit code and
offset, an empty log file (left out of the source paths), and a file that cannot be read (logged by error type and
skipped).
"""
import datetime
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import updateEngine as module

LOG = (b'[1114/171320.123456] [INFO:main.cc(55)] A/B Update Engine starting\n'
       b'[1114/171321.000000] library line\n'
       b'\n'
       b'[1114/181500.000000] [ERROR:boot_control.cc(9)] slot not found\n'
       b'[1114/181501.000000] [INFO:main.cc(70)] A/B Update Engine terminating with exit code 0\n'
       b'garbage line\n')
NAME = 'update_engine.20231114-171320'


class UpdateEngineTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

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

    def test_the_patterns(self):
        for name, wanted, decoy in (('updateEnginePrefs', 'x/data/misc/update_engine/prefs/boot-id',
                                     'x/data/misc/update_engine/boot-id'),
                                    ('updateEngineLog', f'x/data/misc/update_engine_log/{NAME}',
                                     'x/data/misc/update_engine_log/other.log')):
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(wanted, p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(decoy, p) for p in patterns), name)
        self.assertEqual(module.__artifacts_v2__['updateEngineLog']['output_types'], ['html', 'tsv', 'lava'])

    def test_preferences(self):
        prefs = 'data/misc/update_engine/prefs/'
        boot = self._file(prefs + 'boot-id', b'00000000-0000-4000-8000-000000000001')
        slot = self._file(prefs + 'previous-slot', b'0')
        other = self._file(prefs + 'other-key', b'x')
        copy = self._file('second/' + prefs + 'previous-slot', b'0')
        infos = {boot: SimpleNamespace(times=SimpleNamespace(modified=1_700_000_000)),
                 other: SimpleNamespace(times=SimpleNamespace(modified=None, modified_no_zone='2023-11-14 23:13:20'))}
        headers, rows, source = self._run(module.updateEnginePrefs, [boot, boot, slot, other, copy], infos)
        self.assertEqual(headers, (('File Time (modified, UTC)', 'datetime'),
                                   'File Time (modified, no zone, as recorded)', 'Key', 'Value (as stored)',
                                   'AOSP Meaning (update_engine)'))
        when = datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=datetime.timezone.utc)
        boot_meaning = 'kPrefsBootId: boot id (/proc/sys/kernel/random/boot_id) when the keys were last saved'
        slot_meaning = ('kPrefsPreviousSlot: current boot slot (boot_control GetCurrentSlot) when the keys were '
                        'last saved')
        self.assertEqual(rows, [
            (when, '', 'boot-id', '00000000-0000-4000-8000-000000000001', boot_meaning),
            ('', '2023-11-14 23:13:20', 'other-key', 'x', ''),
            ('', '', 'previous-slot', '0', slot_meaning)])
        self.assertEqual(source.split('\n'), [boot, other, slot])

    def test_log_lines(self):
        log = self._file(f'data/misc/update_engine_log/{NAME}', LOG)
        copy = self._file(f'second/data/misc/update_engine_log/{NAME}', LOG)
        empty = self._file('data/misc/update_engine_log/update_engine.20231115-080000', b'\n')
        _headers, rows, source = self._run(module.updateEngineLog, [log, copy, empty])
        self.assertEqual(rows, [
            ('1114/171320.123456', 'INFO', 'main.cc(55)', 'A/B Update Engine starting', NAME, 1),
            ('1114/171321.000000', '', '', 'library line', NAME, 2),
            ('1114/181500.000000', 'ERROR', 'boot_control.cc(9)', 'slot not found', NAME, 4),
            ('1114/181501.000000', 'INFO', 'main.cc(70)', 'A/B Update Engine terminating with exit code 0', NAME, 5),
            ('', '', '', 'garbage line', NAME, 6)])
        self.assertEqual(source, log)
        # the same bytes with another recorded file time is another file: both are read
        infos = {copy: SimpleNamespace(times=SimpleNamespace(modified=1_700_000_000))}
        _headers, rows, source = self._run(module.updateEngineLog, [log, copy], infos)
        self.assertEqual((len(rows), source.split('\n')), (10, [log, copy]))

    def test_a_line_separator_inside_a_message_does_not_split_the_line_and_crlf_is_removed(self):
        text = '[1114/171320.123456] [INFO:main.cc(55)] a\u2028b\x0bc\r\n[1114/171321.000000] next\r\n'
        log = self._file(f'data/misc/update_engine_log/{NAME}', text.encode())
        _headers, rows, _source = self._run(module.updateEngineLog, [log])
        self.assertEqual([(row[3], row[5]) for row in rows], [('a\u2028b\x0bc', 1), ('next', 2)])

    def test_log_files(self):
        log = self._file(f'data/misc/update_engine_log/{NAME}', LOG)
        infos = {log: SimpleNamespace(times=SimpleNamespace(modified=1_700_003_701))}
        _headers, rows, _source = self._run(module.updateEngineLogFiles, [log], infos)
        when = datetime.datetime(2023, 11, 14, 23, 15, 1, tzinfo=datetime.timezone.utc)
        self.assertEqual(rows, [(when, '', '20231114-171320', '1114/171320.123456', '1114/181501.000000', '+5:00:00',
                                 5, '0', 1, NAME)])

    def test_log_files_are_in_file_name_order_across_roots(self):
        newer = self._file('a/data/misc/update_engine_log/update_engine.20231115-080000', LOG)
        older = self._file('b/data/misc/update_engine_log/update_engine.20231114-171320', LOG.replace(b'0\n', b'1\n'))
        _headers, rows, _source = self._run(module.updateEngineLogFiles, [newer, older])
        self.assertEqual([row[-1] for row in rows], ['update_engine.20231114-171320', 'update_engine.20231115-080000'])

    def test_exit_code_names_and_year_rule(self):
        text = (b'[1114/171320.000000] [INFO:main.cc(55)] A/B Update Engine terminating with exit code -3\n'
                b'[1114/171321.000000] [INFO:x.cc(1)] child process terminating with exit code 1 (retrying)\n')
        folder = 'data/misc/update_engine_log/'
        log = self._file(folder + NAME, text)
        compressed = self._file(folder + 'update_engine.20231114-171320.gz', b'\x1f\x8b\x00')
        backward = self._file(folder + 'update_engine.20231101-000100', b'[1031/230000.000000] late\n')
        rollover = self._file(folder + 'update_engine.20231231-235900', b'[0101/000100.000000] new year\n')
        infos = {p: SimpleNamespace(times=SimpleNamespace(modified=1_700_003_701))
                 for p in (log, compressed, backward, rollover)}
        with mock.patch.object(module, 'logfunc') as logged:
            _h, rows, _s = self._run(module.updateEngineLogFiles, [log, compressed, backward, rollover], infos)
            _h, line_rows, _s = self._run(module.updateEngineLog, [compressed])
        by_name = {row[-1]: row for row in rows}
        self.assertEqual(sorted(by_name), ['update_engine.20231101-000100', NAME, 'update_engine.20231231-235900'])
        self.assertEqual(by_name[NAME][7], '-3')
        self.assertEqual(by_name['update_engine.20231101-000100'][5], '')
        self.assertNotEqual(by_name['update_engine.20231231-235900'][5], '')
        self.assertEqual(line_rows, [])
        self.assertIn('update_engine.20231114-171320.gz: name has no start time', str(logged.call_args_list))

    def test_a_file_time_with_no_zone_gives_no_offset(self):
        log = self._file(f'data/misc/update_engine_log/{NAME}', LOG)
        infos = {log: SimpleNamespace(times=SimpleNamespace(modified=None, modified_no_zone='2023-11-14 23:15:01'))}
        _headers, rows, _source = self._run(module.updateEngineLogFiles, [log], infos)
        self.assertEqual(rows[0][:2], ('', '2023-11-14 23:15:01'))
        self.assertEqual(rows[0][5], '')

    def test_an_unreadable_file_is_logged_by_error_type(self):
        log = self._file(f'data/misc/update_engine_log/{NAME}', LOG)
        with mock.patch.object(module, 'open', side_effect=PermissionError('denied'), create=True), \
                mock.patch.object(module, 'logfunc') as logged:
            _headers, rows, source = self._run(module.updateEngineLog, [log])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn(f'data/misc/update_engine_log/{NAME} not read: PermissionError', str(logged.call_args_list))


if __name__ == '__main__':
    unittest.main()
