"""Package manager records in plain text, XML and Android binary XML."""
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from admin.test.scripts.reset_boot_setup_fixture import AbxWriter
from scripts.artifacts import packageManagerLogs as module

LOG = ('garbage first\n'
       '11/14/23 10:13 PM: No settings file; creating initial state\n'
       '11/14/23 22:14: Adding duplicate shared id: 1000\n'
       '  continued\n'
       '\n'
       '2023-11-14 22:15:01.080: Adding duplicate app id: 10100\n')
WATCHDOG = ('<package-watchdog version="1"><observer name="rescue-party-observer">'
            '<package name="com.example.a" duration="172800000" health-check-duration="9223372036854775807" '
            'passed-health-check="true" mitigation-calls="-5000,-100" extra="x"/></observer>'
            '<observer name="rollback-observer" odd="1"><package name="com.example.b" duration="1" '
            'health-check-duration="2" passed-health-check="false" mitigation-calls=""><child k="v">t</child></package>'
            '</observer><stray a="b"><inner>x</inner></stray></package-watchdog>')


class PackageManagerLogsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return str(path)

    def _run(self, func, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            return func.__wrapped__(context), str(log.call_args_list)

    def test_the_patterns(self):
        for name, file_name in (('packageManagerCriticalLog', 'uiderrors.txt'),
                                ('packageWatchdog', 'package-watchdog.xml')):
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(f'x/data/system/{file_name}', p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(f'x/data/system/{file_name}.bak', p) for p in patterns), name)
            app = f'x/data/user/0/com.example/files/system/{file_name}'  # same name in an app's own folder
            self.assertFalse(any(fnmatch.fnmatch(app, p) for p in patterns), name)
            for folder in ('root/system', 'root/partition/userdata/system'):
                self.assertTrue(any(fnmatch.fnmatch(f'{folder}/{file_name}', p) for p in patterns), name)
            self.assertEqual(module.__artifacts_v2__[name]['output_types'], ['html', 'tsv', 'lava'])

    def test_log_entries_in_both_time_forms_with_a_file_listed_twice_read_once(self):
        path = self._file('data/system/uiderrors.txt', LOG)
        (headers, rows, source), logged = self._run(module.packageManagerCriticalLog, [path, path])
        self.assertEqual(headers, ('Time (as stored)', 'Kind', 'Message', 'Line'))
        self.assertEqual(rows, [
            ('', 'garbage first', 'garbage first', 1),
            ('11/14/23 10:13 PM', 'No settings file; creating initial state',
             'No settings file; creating initial state', 2),
            ('11/14/23 22:14', 'Adding duplicate shared id', 'Adding duplicate shared id: 1000\n  continued', 3),
            ('2023-11-14 22:15:01.080', 'Adding duplicate app id', 'Adding duplicate app id: 10100', 6)])
        self.assertEqual(source, path)
        self.assertNotIn('blank lines', logged)

    def test_watchdog_reports_observed_fields_and_separates_observer_counts(self):
        path = self._file('data/system/package-watchdog.xml', WATCHDOG.replace('odd="1"', 'mitigation-count="3"'))
        (headers, rows, source), _ = self._run(module.packageWatchdog, [path])
        self.assertEqual(headers[0], 'Observer')
        self.assertNotIn('Version', headers)
        self.assertEqual(rows, [
            ('rescue-party-observer', 'com.example.a', '172800000', '9223372036854775807', 'true', '-5000,-100', 2, ''),
            ('rollback-observer', 'com.example.b', '1', '2', 'false', '', 0, '3')])
        self.assertEqual(source, path)

    def test_binary_watchdog_includes_observer_only_count(self):
        writer = AbxWriter()
        writer.out.append(0x10)
        writer.start('package-watchdog')
        writer.attribute('version', '1')
        writer.start('observer')
        writer.attribute('name', 'one')
        writer.attribute('mitigation-count', '7')
        writer.end('observer')
        writer.start('observer')
        writer.attribute('name', 'two')
        writer.start('package')
        writer.attribute('name', 'com.example')
        writer.attribute('duration', '100')
        writer.end('package')
        writer.end('observer')
        writer.end('package-watchdog')
        writer.out.append(0x11)
        path = self.root / 'package-watchdog.xml'
        path.write_bytes(writer.out)
        (_, rows, source), _ = self._run(module.packageWatchdog, [str(path)])
        self.assertEqual(rows, [('one', '', '', '', '', '', '', '7'),
                                ('two', 'com.example', '100', '', '', '', '', '')])
        self.assertEqual(source, str(path))

    def test_a_watchdog_file_that_does_not_parse_is_logged_and_left_out(self):
        bad = self._file('data/system/package-watchdog.xml', '<package-watchdog version="1">')
        (_, rows, source), logged = self._run(module.packageWatchdog, [bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('data/system/package-watchdog.xml not read: ParseError', logged)

    def test_unexpected_root_utf16_absent_calls_and_unicode_line_separators(self):
        odd = self._file('data/system/package-watchdog.xml',
                         '<other><observer name="o"><package name="p"/></observer></other>')
        (_, rows, _), _ = self._run(module.packageWatchdog, [odd])
        self.assertEqual(rows, [])
        absent = self._file('data/system/a/package-watchdog.xml',
                            '<package-watchdog version="1"><observer name="o"><package name="p"/>'
                            '<package name="q" mitigation-calls=""/></observer></package-watchdog>')
        (_, rows, _), _ = self._run(module.packageWatchdog, [absent])
        self.assertEqual([r[6] for r in rows], ['', 0])
        utf16 = self.root / 'data/system/b/package-watchdog.xml'
        utf16.parent.mkdir(parents=True)
        utf16.write_bytes('<package-watchdog version="1"><observer name="o"><package name="p"/></observer>'
                          '</package-watchdog>'.encode('utf-16'))
        (_, rows, _), _ = self._run(module.packageWatchdog, [str(utf16)])
        self.assertEqual(rows[0][1], 'p')
        rows = module.parse_log('11/14/23 22:14: a\u2028b\x0bc\x0cd\r\n')
        self.assertEqual(rows, [('11/14/23 22:14', 'a\u2028b\x0bc\x0cd', 1)])

    def test_unknown_encoding_is_logged_and_only_named_package_rows_are_reported(self):
        text = self._file('data/system/a/package-watchdog.xml',
                          '<package-watchdog version="1"><observer name="o"><package name="p">loose text'
                          '<child/></package></observer></package-watchdog>')
        enc = self._file('data/system/b/package-watchdog.xml', '<?xml version="1.0" encoding="x-invented"?><a/>')
        (_, rows, source), logged = self._run(module.packageWatchdog, [enc, text])
        self.assertEqual(rows, [('o', 'p', '', '', '', '', '', '')])
        self.assertEqual(source, text)
        self.assertIn('b/package-watchdog.xml not read: LookupError', logged)


    def test_changed_locale_does_not_borrow_time_or_line(self):
        rows = module.parse_log('11/14/23 22:14: first\n\n  more\n14 Nov 2023 22:15: second')
        self.assertEqual(rows, [('11/14/23 22:14', 'first\n\n  more', 1), ('', '14 Nov 2023 22:15: second', 4)])


    def test_continuations_follow_a_localized_entry_and_keep_version_numbers(self):
        for stamp in ('14 Nov 2023 22:15', '14. 11. 2023. 22:15', '14\u200f/11\u200f/2023، 10:15 م',
                      '2023-11-14 22 h 15', '22:15 14/11/23'):
            text = f'11/14/23 22:14: first\n{stamp}: second\n  details\nVersion 1.23: incompatible'
            self.assertEqual(module.parse_log(text), [
                ('11/14/23 22:14', 'first', 1), ('', f'{stamp}: second\n  details\nVersion 1.23: incompatible', 2)])
        self.assertEqual(module.parse_log('11/14/23 22:14: first\nVersion 1.23: incompatible'),
                         [('11/14/23 22:14', 'first\nVersion 1.23: incompatible', 1)])


    def test_kind_uses_the_message_in_both_date_formats(self):
        raw = '14. 11. 2023. 22:15: Adding duplicate app id: 8'
        path = self._file('data/system/uiderrors.txt', '11/14/23 22:14: Adding duplicate app id: 7\n'
                          + raw + '\n\n  details\n11/14/23 22:16: 14 Nov 2023 22:15: literal')
        (_, rows, _), _ = self._run(module.packageManagerCriticalLog, [path])
        self.assertEqual(rows[0][1], 'Adding duplicate app id')
        self.assertEqual(rows[1], ('', 'Adding duplicate app id', raw + '\n\n  details', 2))
        self.assertEqual(rows[2][1], '14 Nov 2023 22:15')


if __name__ == '__main__':
    unittest.main()
