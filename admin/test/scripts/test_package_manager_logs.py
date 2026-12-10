"""packageManagerLogs reads data/system/uiderrors.txt and data/system/package-watchdog.xml.

The files take the line forms and elements of the public images' files, with invented values. The cases are the
path patterns (with a decoy), log entries in the month/day/year form and in the year-month-day form with
milliseconds, a continuation line, a line before any entry and a blank line not kept, a file listed twice (read
once), a plain XML watchdog file with an unknown attribute, an unknown observer attribute, a nested element and
an unknown element, and a watchdog file that does not parse (logged by error type, left out of the source paths).
"""
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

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
            self.assertEqual(module.__artifacts_v2__[name]['output_types'], ['html', 'tsv', 'lava'])

    def test_log_entries_in_both_time_forms_with_a_file_listed_twice_read_once(self):
        path = self._file('data/system/uiderrors.txt', LOG)
        (headers, rows, source), logged = self._run(module.packageManagerCriticalLog, [path, path])
        self.assertEqual(headers, ('Time (as stored)', 'Kind', 'Message', 'Lines', 'Line'))
        self.assertEqual(rows, [
            ('', 'garbage first', 'garbage first', 1, 1),
            ('11/14/23 10:13 PM', 'No settings file; creating initial state',
             'No settings file; creating initial state', 1, 2),
            ('11/14/23 22:14', 'Adding duplicate shared id', 'Adding duplicate shared id: 1000\n  continued', 2, 3),
            ('2023-11-14 22:15:01.080', 'Adding duplicate app id', 'Adding duplicate app id: 10100', 1, 6)])
        self.assertEqual(source, path)
        self.assertIn('6 lines, 4 rows, 1 blank lines not kept', logged)

    def test_watchdog_rows_keep_what_the_source_does_not_name(self):
        path = self._file('data/system/package-watchdog.xml', WATCHDOG)
        (headers, rows, source), _ = self._run(module.packageWatchdog, [path])
        self.assertEqual(headers[0], 'Version')
        self.assertEqual(rows, [
            ('1', 'rescue-party-observer', 'com.example.a', '172800000', '9223372036854775807', 'true',
             '-5000,-100', 2, '{"extra": "x"}'),
            ('1', 'rollback-observer', '', '', '', '', '', '', '<observer> {"odd": "1"}'),
            ('1', 'rollback-observer', 'com.example.b', '1', '2', 'false', '', 0, '<child k="v">t</child>'),
            ('1', '', '', '', '', '', '', '', '<stray a="b"><inner>x</inner></stray>')])
        self.assertEqual(source, path)

    def test_a_watchdog_file_that_does_not_parse_is_logged_and_left_out(self):
        bad = self._file('data/system/package-watchdog.xml', '<package-watchdog version="1">')
        (_, rows, source), logged = self._run(module.packageWatchdog, [bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('data/system/package-watchdog.xml not read: ParseError', logged)

    def test_unexpected_root_utf16_absent_calls_and_unicode_line_separators(self):
        odd = self._file('data/system/package-watchdog.xml',
                         '<other><observer name="o"><package name="p"/></observer></other>')
        (_, rows, _), _ = self._run(module.packageWatchdog, [odd])
        self.assertEqual(rows, [('', '', '', '', '', '', '', '',
                                 '<other><observer name="o"><package name="p" /></observer></other>')])
        absent = self._file('data/system/a/package-watchdog.xml',
                            '<package-watchdog version="1"><observer name="o"><package name="p"/>'
                            '<package name="q" mitigation-calls=""/></observer></package-watchdog>')
        (_, rows, _), _ = self._run(module.packageWatchdog, [absent])
        self.assertEqual([r[7] for r in rows], ['', 0])
        utf16 = self.root / 'data/system/b/package-watchdog.xml'
        utf16.parent.mkdir(parents=True)
        utf16.write_bytes('<package-watchdog version="1"><observer name="o"><package name="p"/></observer>'
                          '</package-watchdog>'.encode('utf-16'))
        (_, rows, _), _ = self._run(module.packageWatchdog, [str(utf16)])
        self.assertEqual(rows[0][2], 'p')
        rows, count, _ = module.parse_log('11/14/23 22:14: a\u2028b\x0bc\x0cd\r\n')
        self.assertEqual((rows, count), ([('11/14/23 22:14', 'a\u2028b\x0bc\x0cd', 1, 1)], 1))

    def test_package_text_is_kept_and_an_unknown_encoding_is_logged_not_raised(self):
        text = self._file('data/system/a/package-watchdog.xml',
                          '<package-watchdog version="1"><observer name="o"><package name="p">loose text'
                          '<child/></package></observer></package-watchdog>')
        enc = self._file('data/system/b/package-watchdog.xml', '<?xml version="1.0" encoding="x-invented"?><a/>')
        (_, rows, source), logged = self._run(module.packageWatchdog, [enc, text])
        self.assertEqual([r[8] for r in rows], ['loose text; <child />'])
        self.assertEqual(source, text)
        self.assertIn('b/package-watchdog.xml not read: LookupError', logged)


if __name__ == '__main__':
    unittest.main()
