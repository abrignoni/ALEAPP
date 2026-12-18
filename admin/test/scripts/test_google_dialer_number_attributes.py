"""Tests for the number_attributes columns of googleDialerAnnotatedCallLog (scripts/artifacts/googleDialer.py).

The database is built by google_dialer_fixture.py; every value is invented.
"""
import os
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from admin.test.scripts import google_dialer_fixture as fixture
from scripts.artifacts import googleDialer as module

ADDED = ('Contact Name', 'Number Label', 'Number Location', 'Contact Source', 'Spam', 'Blocked', 'Business')


class NumberAttributes(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _database(self, name='data/data', **kwargs):
        folder = self.root / name / fixture.PACKAGE / 'databases'
        folder.mkdir(parents=True)
        path = folder / 'annotated_call_log.db'
        fixture.build_database(str(path), **kwargs)
        return str(path)

    def _run(self, files):
        context = SimpleNamespace(get_files_found=lambda: files, get_report_folder=lambda: str(self.root),
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        log = []
        with mock.patch.object(module, 'logfunc', log.append):
            headers, rows, source = module.googleDialerAnnotatedCallLog.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(len(set(len(row) for row in rows) | {len(names)}), 1)
        by_number = {row[names.index('Raw Number')]: dict(zip(names, row)) for row in rows}
        return names, by_number, source, log

    def _added(self, row):
        return tuple(row[name] for name in ADDED)

    def test_columns_follow_the_numbers(self):
        names, _, _, _ = self._run([self._database()])
        self.assertEqual(tuple(names[3:10]), ADDED)

    def test_fields_are_decoded(self):
        _, rows, source, log = self._run([self._database()])
        self.assertEqual(self._added(rows['+15550000001']),
                         ('Alice Example', 'Mobile', 'Springfield, Region A', 'Personal contact', 'No', 'No', 'No'))
        self.assertEqual(self._added(rows['+15550000002']),
                         ('Example Pizza', '', 'Springfield, Region A', 'Business (People API)', 'No', 'Yes', 'Yes'))
        self.assertEqual(self._added(rows['+15550000003']),
                         ('', '', 'Shelbyville', 'CNAP', 'Yes', 'Yes', 'No'))
        self.assertEqual(rows['+15550000003']['Call Type'], 'Missed')
        self.assertTrue(source.endswith('annotated_call_log.db'))
        self.assertEqual(log, ['Google Dialer Annotated Call Log: number_attributes could not be read on 1 row(s); '
                               'their Contact Name to Business columns are blank'])

    def test_fields_not_held_are_blank(self):
        _, rows, _, _ = self._run([self._database()])
        self.assertEqual(self._added(rows['+15550000008']),
                         ('Bob', 'Work', 'Ogdenville', 'Personal contact', '', '', ''))

    def test_unknown_contact_source_is_shown_as_stored(self):
        _, rows, _, _ = self._run([self._database()])
        self.assertEqual(rows['+15550000004']['Contact Source'], 42)

    def test_empty_and_null_blobs_are_blank(self):
        _, rows, _, _ = self._run([self._database()])
        self.assertEqual(self._added(rows['+15550000005']), ('',) * 7)
        self.assertEqual(self._added(rows['+15550000006']), ('',) * 7)

    def test_a_damaged_blob_keeps_the_row_and_is_counted(self):
        _, rows, _, log = self._run([self._database()])
        damaged = rows['+15550000007']
        self.assertEqual(self._added(damaged), ('',) * 7)
        self.assertEqual(damaged['Call Type'], 'Incoming')
        self.assertEqual(len(log), 1)

    def test_fields_beyond_aosp_are_skipped(self):
        blob = fixture.number_attributes('Carol', 'Home', extra=fixture.GOOGLE_EXTRA)
        self.assertEqual(module._number_attributes(blob)[:2], ('Carol', 'Home'))  # pylint: disable=protected-access

    def test_the_last_occurrence_of_a_field_wins(self):
        blob = fixture.number_attributes('Carol', spam=False, source=1,
                                         extra=fixture.text_field(1, 'Later') + fixture.int_field(10, 1)
                                         + fixture.int_field(11, 3))
        read = module._number_attributes(blob)  # pylint: disable=protected-access
        self.assertEqual((read[0], read[3], read[4]), ('Later', 'Business (People API)', 'Yes'))

    def test_a_field_in_another_wire_type_is_not_read(self):
        # field 1 as a fixed32 of printable bytes, field 10 as a string, field 13 as a varint
        blob = b'\x0d' + b'Name' + fixture.text_field(10, 'x') + fixture.int_field(13, 5)
        read = module._number_attributes(blob)  # pylint: disable=protected-access
        self.assertEqual((read[0], read[2], read[4]), ('', '', ''))
        both = fixture.text_field(1, 'Dana') + b'\x0d' + b'Name'
        self.assertEqual(module._number_attributes(both)[0], 'Dana')  # pylint: disable=protected-access

    def test_malformed_protobufs_raise(self):
        read = module._number_attributes  # pylint: disable=protected-access
        for blob in (b'\x0a\x05abc', b'\x08', b'\x08\xff', b'\x0b', b'\x00\x01', b'\x09' + b'\x00' * 7,
                     b'\x08' + b'\xff' * 10 + b'\x01', b'\x50' + b'\x80' * 9 + b'\x02',
                     fixture.text_field(1, 'Eve') + b'\x80\x80\x80\x80\x10\x00',  # field number 2^29
                     b'\x0a\x01\xff',  # a name that is not UTF-8
                     fixture.text_field(1, 'Eve') + b'\xa3\x01',  # group 20 never closed
                     fixture.text_field(1, 'Eve') + b'\xa4\x01',  # end of group 20 without its start
                     b'\xa3\x01\xac\x01'):  # group 20 closed as group 21
            with self.subTest(blob=blob):
                with self.assertRaises(ValueError):
                    read(blob)
        with self.assertRaises(ValueError):
            read('text')

    def test_a_database_without_the_column_still_reads(self):
        _, rows, _, log = self._run([self._database(rows=fixture.ROWS[:2], with_attributes=False)])
        self.assertEqual(len(rows), 2)
        self.assertEqual(self._added(rows['+15550000001']), ('',) * 7)
        self.assertEqual(log, [])

    def test_a_ten_byte_varint_up_to_64_bits_is_read(self):
        blob = b'\x50' + b'\xff' * 9 + b'\x01'  # spam = 2**64 - 1, the widest valid varint
        self.assertEqual(module._number_attributes(blob)[4], 'Yes')  # pylint: disable=protected-access

    def test_the_largest_field_number_is_accepted(self):
        blob = fixture.text_field(1, 'Eve') + b'\xf8\xff\xff\xff\x0f\x00'  # field 2^29 - 1, varint 0
        self.assertEqual(module._number_attributes(blob)[0], 'Eve')  # pylint: disable=protected-access

    def test_a_negative_contact_source_is_shown_as_stored(self):
        read = module._number_attributes  # pylint: disable=protected-access
        minus_one = b'\x58' + b'\xff' * 9 + b'\x01'  # -1 as protobuf writes an int32 enum
        self.assertEqual(fixture.int_field(11, -1), minus_one)
        self.assertEqual(read(minus_one)[3], -1)
        self.assertEqual(read(fixture.int_field(11, 3))[3], 'Business (People API)')
        self.assertEqual(read(fixture.int_field(11, 0x80000000))[3], -(1 << 31))

    def test_a_group_is_skipped(self):
        group = (b'\xa3\x01' + fixture.text_field(1, 'inside') + b'\xab\x01' + fixture.int_field(10, 1)
                 + b'\xac\x01' + b'\xa4\x01')  # group 20 holding field 1 and a nested group 21
        blob = fixture.number_attributes('Carol', 'Home', spam=False, extra=group)
        read = module._number_attributes(blob)  # pylint: disable=protected-access
        self.assertEqual((read[0], read[1], read[4]), ('Carol', 'Home', 'No'))

    def test_a_name_that_is_not_utf8_counts_the_row_as_unreadable(self):
        rows = fixture.ROWS[:1] + ((fixture.T0 + 9, '+15550000009', 1, b'\x0a\x01\xff'),)
        _, by_number, _, log = self._run([self._database(rows=rows)])
        self.assertEqual(self._added(by_number['+15550000009']), ('',) * 7)
        self.assertEqual(log, ['Google Dialer Annotated Call Log: number_attributes could not be read on 1 row(s); '
                               'their Contact Name to Business columns are blank'])

    def test_a_value_that_is_not_a_blob_counts_the_row_as_unreadable(self):
        rows = fixture.ROWS[:1] + tuple((fixture.T0 + 10 + i, f'+1555000002{i}', 1, value)
                                        for i, value in enumerate((0, 0.0, '', 'text')))
        _, by_number, _, log = self._run([self._database(rows=rows)])
        for i in range(4):
            self.assertEqual(self._added(by_number[f'+1555000002{i}']), ('',) * 7)
        self.assertEqual(log, ['Google Dialer Annotated Call Log: number_attributes could not be read on 4 row(s); '
                               'their Contact Name to Business columns are blank'])

    def test_the_column_name_is_matched_without_case(self):
        _, rows, _, log = self._run([self._database(attributes_column='NUMBER_ATTRIBUTES')])
        self.assertEqual(self._added(rows['+15550000001'])[:2], ('Alice Example', 'Mobile'))
        self.assertEqual(len(log), 1)  # the damaged blob only

    def test_a_name_that_matches_only_with_unicode_folding_is_not_the_column(self):
        # casefold() turns the long s into s; SQLite folds only ASCII letters
        _, rows, _, _ = self._run([self._database(attributes_column='number_attribute\u017f')])
        self.assertEqual(len(rows), len(fixture.ROWS))
        self.assertEqual(self._added(rows['+15550000001']), ('',) * 7)

    def test_fixture_zip(self):
        target = self.root / 'case.zip'
        bystander = self.root / 'acl0.db'
        bystander.write_bytes(b'not the fixture')
        fixture.write_zip(str(target))
        self.assertEqual(bystander.read_bytes(), b'not the fixture')
        bystander.unlink()
        self.assertTrue(target.exists())
        self.assertEqual(sorted(os.listdir(self.root)), ['case.zip'])


if __name__ == '__main__':
    unittest.main()
