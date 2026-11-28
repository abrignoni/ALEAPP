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


if __name__ == '__main__':
    unittest.main()
