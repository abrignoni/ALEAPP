"""App Ops History (history XML): field values from made-up interval files.

The files follow the tag layout HistoricalRegistry writes on Android 13 (history > ops > uid >
pkg > ftr > op > st). Every value is invented. The expected offsets and times are the ones the
module computes from the file names, beg, end and ov; they guard that arithmetic against change.
"""
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import appOpsHistoryXml as ah  # pylint: disable=wrong-import-position

REFERENCE = 1767225600  # 2026-01-01 00:00:00 UTC, in seconds
BASE = 900000
TOP_SELF_PROXIED = (200 << 31) | 0x1 | 0x8 | 0x40


def history(begin, end, overflow=0, code=26, key=TOP_SELF_PROXIED):
    return (f'<?xml version="1.0" encoding="utf-8"?>\n<history ver="1" ov="{overflow}">'
            f'<ops beg="{begin}" end="{end}"><uid na="10001"><pkg na="com.example.app">'
            f'<ftr na="tag"><op na="{code}"><st na="{key}" ac="3" rc="1" du="120"/></op></ftr>'
            f'</pkg></uid></ops></history>')


class AppOpsHistoryXmlTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name) / 'data' / 'system' / 'appops' / 'history'
        self.folder.mkdir(parents=True)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, text):
        path = self.folder / f'{name}.xml'
        path.write_text(text)
        return name, str(path)

    def rows(self, files, num_ops=121, modified=REFERENCE, no_zone=None):
        shortest = min(files, key=lambda item: (len(str(item[0])), item[0]))[1]
        times = SimpleNamespace(modified=modified, modified_no_zone=no_zone)
        seeker = SimpleNamespace(file_infos={shortest: SimpleNamespace(times=times)})
        return ah._folder_rows(seeker, files, num_ops)  # pylint: disable=protected-access

    def test_offsets_add_the_name_and_the_earlier_overflow(self):
        files = [self.write(BASE, history(0, 900000, overflow=5000)),
                 self.write(BASE * 11, history(0, 9000000))]
        rows = self.rows(files)
        reference = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.assertEqual(len(rows), 2)
        first, second = rows[0], rows[1]
        self.assertEqual((first[14], first[15]), (900000, 0))
        self.assertEqual((first[0], first[1], first[2]),
                         (reference - timedelta(milliseconds=900000), reference, reference))
        # 5000 of ov from the first file plus the name difference 9900000 - 900000.
        self.assertEqual((second[14], second[15]), (18005000, 9005000))
        self.assertEqual((second[0], second[1]), (reference - timedelta(milliseconds=18005000),
                                                  reference - timedelta(milliseconds=9005000)))

    def test_state_key_package_and_counts(self):
        row = self.rows([self.write(BASE, history(0, 900000))])[0]
        self.assertEqual(row[4:14], ('com.example.app', '10001', 'CAMERA', '26', 'tag', 'TOP',
                                     'SELF | TRUSTED_PROXIED | 64', '3', '1', '120'))

    def test_a_code_at_or_above_the_release_count_is_not_named(self):
        files = [self.write(BASE, history(0, 900000, code=120))]
        self.assertEqual(self.rows(files, num_ops=121)[0][6:8], (ah.APP_OP_NAMES[120], '120'))
        self.assertEqual(self.rows(files, num_ops=116)[0][6:8], ('', '120'))
        self.assertEqual(self.rows(files, num_ops=120)[0][6:8], ('', '120'))

    def test_an_unreadable_file_blanks_the_files_after_it(self):
        files = [self.write(BASE, history(0, 900000)),
                 self.write(BASE * 11, 'not xml'),
                 self.write(BASE * 111, history(0, 90000000))]
        rows = self.rows(files)
        self.assertEqual(len(rows), 2)
        self.assertEqual((rows[0][14], rows[0][15]), (900000, 0))
        self.assertEqual(rows[1][0:3], ('', '', rows[0][2]))
        self.assertEqual((rows[1][14], rows[1][15]), ('', ''))

    def test_a_reading_with_no_zone_gives_no_times(self):
        files = [self.write(BASE, history(0, 900000))]
        row = self.rows(files, modified=None, no_zone='2026-01-01 00:00:00')[0]
        self.assertEqual(row[0:4], ('', '', '', '2026-01-01 00:00:00'))
        self.assertEqual((row[14], row[15]), (900000, 0))

    def test_history_file_and_stored_values_are_kept_without_offsets(self):
        files = [self.write(BASE, history(0, 900000)),
                 self.write(BASE * 11, 'not xml'),
                 self.write(BASE * 111, history(1000, 90000000))]
        rows = self.rows(files)
        self.assertEqual(rows[0][16:19], ('900000.xml', 0, 900000))
        self.assertEqual(rows[1][14:19], ('', '', '99900000.xml', 1000, 90000000))

    def test_summary_adds_up_per_package_uid_and_op(self):
        files = [self.write(BASE, history(0, 900000, overflow=5000)),
                 self.write(BASE * 11, history(0, 9000000, key=(500 << 31) | 0x1))]
        rows = self.rows(files)
        summary = ah._summary_rows(ah.HISTORY_HEADERS, rows)  # pylint: disable=protected-access
        reference = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.assertEqual(summary, [(
            reference - timedelta(milliseconds=18005000), reference,
            'com.example.app', '10001', 'CAMERA', '26', 2, 6, 2, 240,
            'TOP, FOREGROUND', 'SELF | TRUSTED_PROXIED | 64, SELF', 'tag', '900000.xml, 9900000.xml')])

    def test_summary_reads_columns_by_header_name(self):
        rows = self.rows([self.write(BASE, history(0, 900000))])
        # a column added before the others moves every position; the summary does not change
        headers = (('Extra', 'datetime'),) + ah.HISTORY_HEADERS
        moved = ah._summary_rows(headers, [('x',) + row for row in rows])  # pylint: disable=protected-access
        self.assertEqual(moved, ah._summary_rows(ah.HISTORY_HEADERS, rows))  # pylint: disable=protected-access

    def test_summary_keeps_folders_apart_and_blank_sums_blank(self):
        files = [self.write(BASE, history(0, 900000).replace(' rc="1" du="120"', ''))]
        rows = self.rows(files)
        both = [row + ('a',) for row in rows] + [row + ('b',) for row in rows]
        headers = ah.HISTORY_HEADERS + ('Source Folder',)
        summary = ah._summary_rows(headers, both)  # pylint: disable=protected-access
        self.assertEqual([(row[-1], row[6:10]) for row in summary],
                         [('a', (1, 3, '', '')), ('b', (1, 3, '', ''))])

    def test_two_copies_of_a_folder_that_differ_are_summed_each_on_its_own(self):
        root = Path(self.temp.name)
        copy = root / 'copy' / 'data' / 'system' / 'appops' / 'history'
        copy.mkdir(parents=True)
        _name, first = self.write(BASE, history(0, 900000))
        second = copy / f'{BASE}.xml'
        second.write_text(history(0, 900000).replace('ac="3"', 'ac="5"'))
        times = SimpleNamespace(modified=REFERENCE, modified_no_zone=None)
        infos = {first: SimpleNamespace(times=times), str(second): SimpleNamespace(times=times)}
        context = SimpleNamespace(get_files_found=lambda: [first, str(second)],
                                  get_relative_path=lambda path: Path(path).relative_to(root).as_posix(),
                                  get_seeker=lambda: SimpleNamespace(file_infos=infos))
        headers, summary, _source = ah.app_ops_history_xml_summary.__wrapped__(context)
        self.assertEqual(headers[-1], 'Source Folder')
        self.assertEqual(sorted((row[-1], row[6], row[7]) for row in summary),
                         [('copy/data/system/appops/history', 1, 5), ('data/system/appops/history', 1, 3)])


    def test_the_release_file_that_named_the_codes_is_a_source(self):
        root = Path(self.temp.name)
        _name, first = self.write(BASE, history(0, 900000))
        prop = root / 'data' / 'system' / 'build.prop'
        prop.write_text('ro.build.version.sdk=33\n')
        times = SimpleNamespace(modified=REFERENCE, modified_no_zone=None)
        for found, expected in (([first, str(prop)], [f'data/system/appops/history/{BASE}.xml', 'data/system/build.prop']),
                                ([first], [f'data/system/appops/history/{BASE}.xml'])):
            context = SimpleNamespace(get_files_found=lambda found=found: found,
                                      get_relative_path=lambda path: Path(path).relative_to(root).as_posix(),
                                      get_seeker=lambda: SimpleNamespace(file_infos={first: SimpleNamespace(times=times)}))
            _headers, _rows, source = ah.app_ops_history_xml.__wrapped__(context)
            self.assertEqual(source.split('\n'), expected)

    def test_a_stored_beg_that_is_not_a_number_is_kept_as_text(self):
        rows = self.rows([self.write(BASE, history('x1', 900000))])
        self.assertEqual(rows[0][14:19], ('', '', '900000.xml', 'x1', 900000))


if __name__ == '__main__':
    unittest.main()
