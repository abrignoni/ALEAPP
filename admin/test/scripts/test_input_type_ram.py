"""
A RAM dump of a phone is its own input type (-t ram, "RAM dump" in the window). It is read in
place, through a link in the report's data folder, and only by the artifacts made for RAM dumps.
"""

import os
import pathlib
import struct
import tempfile
import unittest
from unittest import mock

from leapp_functions.app import input_type
from scripts import ram_dump_input

PAGES = 64
KERNEL_PAGE = struct.pack('<512Q', *([0xFFFFFF8008123450] * 8 + [0] * 504))     # 8 kernel addresses
DISK_PAGE = b'\x01' * 4096                                                       # data, no addresses


def write_image(path, page, head=b''):
    with open(path, 'wb') as out:
        for _ in range(PAGES):
            out.write(page)
        out.seek(0)
        out.write(head)


@mock.patch.multiple(input_type, RAM_MIN_SIZE=PAGES * 4096, RAM_SAMPLE_PAGES=PAGES, RAM_MIN_ADDRESSES=100)
class TestDetectRamDump(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.path = os.path.join(self.temp.name, 'dump.bin')

    def tearDown(self):
        self.temp.cleanup()

    def kind(self, supported=frozenset({'raw', 'ram'})):
        return input_type.detect([self.path], supported=supported).kind

    def test_a_file_full_of_kernel_addresses_is_a_ram_dump(self):
        write_image(self.path, KERNEL_PAGE)
        self.assertEqual('ram', self.kind())

    def test_a_dump_whose_name_is_not_a_disk_image_name_is_found(self):
        for name in ('dump.mem', 'dump.dmp', 'dump'):
            self.path = os.path.join(self.temp.name, name)
            write_image(self.path, KERNEL_PAGE)
            self.assertEqual('ram', self.kind(), name)
            write_image(self.path, DISK_PAGE)
            self.assertEqual('', self.kind(), name)

    def test_a_disk_image_stays_a_disk_image(self):
        write_image(self.path, DISK_PAGE)
        self.assertEqual('raw', self.kind())

    def test_a_partition_table_makes_it_a_disk_image(self):
        write_image(self.path, KERNEL_PAGE, head=bytes(510) + b'\x55\xaa')
        self.assertEqual('raw', self.kind())
        write_image(self.path, KERNEL_PAGE, head=bytes(512) + b'EFI PART')
        self.assertEqual('raw', self.kind())

    def test_a_small_file_is_not_a_ram_dump(self):
        with open(self.path, 'wb') as out:
            out.write(KERNEL_PAGE * (PAGES - 1))
        self.assertEqual('raw', self.kind())

    def test_only_a_leapp_that_reads_ram_dumps_looks(self):
        write_image(self.path, KERNEL_PAGE)
        self.assertEqual('raw', self.kind(frozenset({'raw'})))


class TestRamDumpSeeker(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        root = pathlib.Path(self.temp.name)
        self.dump = root / 'evidence' / 'phone.raw'
        self.dump.parent.mkdir()
        self.dump.write_bytes(KERNEL_PAGE)
        self.data = root / 'report' / 'data'
        self.seeker = ram_dump_input.FileSeekerRamDump(str(self.dump), str(self.data))

    def tearDown(self):
        self.temp.cleanup()

    def test_the_dump_is_linked_whatever_its_extension(self):
        found = self.seeker.search('ANDROID_RAM_DUMP/*.bin')
        if not self.seeker.linked:
            self.skipTest('this host cannot make a link')
        self.assertEqual([os.path.join(str(self.data), 'phone.raw')], found)
        self.assertTrue(os.path.islink(found[0]))
        self.assertTrue(os.path.samefile(found[0], self.dump))
        self.assertEqual('phone.raw', self.seeker.file_infos[found[0]].source_path)
        self.assertEqual(found, self.seeker.search('ANDROID_RAM_DUMP/*.raw'))

    def test_no_other_artifact_is_handed_the_dump(self):
        for pattern in ('*', '**/*.bin', '*/phone.raw', 'phone.raw'):
            self.assertEqual([], self.seeker.search(pattern))
        self.assertFalse(self.data.exists() and any(self.data.iterdir()))

    def test_it_is_copied_where_no_link_can_be_made(self):
        with mock.patch.object(ram_dump_input.os, 'symlink', side_effect=OSError('not allowed')):
            found = self.seeker.search('ANDROID_RAM_DUMP/*.bin')
        self.assertFalse(self.seeker.linked)
        self.assertFalse(os.path.islink(found[0]))
        self.assertEqual(KERNEL_PAGE, pathlib.Path(found[0]).read_bytes())


if __name__ == '__main__':
    unittest.main()
