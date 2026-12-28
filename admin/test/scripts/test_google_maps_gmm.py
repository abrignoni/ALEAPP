"""googleMapsGmm reads each directions URL of a gmm_storage_table record.

gmm_storage_table has the schema of the public test images and every value is invented. The
cases are a URL with a one-byte length followed by another field (which the earlier reading,
taking the length from the tag byte, ran into), a URL whose start is a place name and which the
record holds twice, a URL longer than 127 bytes (a two-byte length) whose destination falls back
to !2d/!1d, a /dir/ inside a full https URL (not a string field of its own: reported and logged), a record
that is a Java serialization stream whose 1024-byte blocks split a URL, as on the public images, with a
short last block, a block run that does not end at 0x78 (still read whole), and the data/data and
data/user/0 views read once.
"""
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import googleMapsGmm as module

PACKAGE = 'com.google.android.apps.maps'
SCHEMA = ('CREATE TABLE gmm_storage_table (_key_pri TEXT, _key_sec TEXT,_data BLOB,'
          'PRIMARY KEY(_key_pri, _key_sec))')


def varint(value):
    out = bytearray()
    while True:
        byte = value & 0x7f
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def field(text):
    """A protobuf string field, tag 12 (0x62), holding text."""
    raw = text.encode()
    return b'\x62' + varint(len(raw)) + raw


def block(chunk):
    """A block-data header and its bytes: 0x77 and a one-byte length for a short block, else 0x7A and a
    four-byte length."""
    if len(chunk) < 256:
        return b'\x77' + bytes([len(chunk)]) + chunk
    return b'\x7a' + len(chunk).to_bytes(4, 'big') + chunk


def java_stream(payload):
    """A Java serialization stream holding payload as block data: 1024-byte blocks, the last one short
    (0x77), then 0x78, after a short block and an object."""
    blocks = b''.join(block(chunk) for chunk in (payload[i:i + 1024] for i in range(0, len(payload), 1024)))
    return b'\xac\xed\x00\x05\x77\x04abcd\x73\x72\x00\x01x' + blocks + b'\x78'


FIRST = '/dir/40.1,-73.2/41.5,-74.0/data=!4m2!4m1!3e0'
SECOND = '/dir/Main+Street/42.0,-75.0/@42.5,-75.5,10z/data=!3m1'
LONG = '/dir/1.0,2.0/' + 'A' * 130 + '/data=!4m5!2d3.5!1d4.5'
SPLIT = '/dir/44.1234567,-77.1234567/45.7654321,-78.7654321/data=!4m2!4m1!3e0'
# The URL's text starts 1000 bytes in, so the boundary at 1024 falls inside the first position
SPLIT_RECORD = java_stream(b'\x0a' + varint(997) + b'x' * 997 + field(SPLIT) + b'\x10\x01')


class GoogleMapsGmmTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _database(self, prefix):
        path = self.root / prefix / PACKAGE / 'databases' / 'gmm_storage.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute(SCHEMA)
        full_url = b'https://www.google.com/maps/dir/1,2/3,4'
        con.executemany('INSERT INTO gmm_storage_table (rowid, _key_pri, _key_sec, _data) VALUES (?, ?, ?, ?)', [
            (1, 'bundled', 'a', b'\x0a\x03abc' + field(FIRST) + b'\x10\x01'),
            (2, 'uri', 'b', field(SECOND) + b'\x18\x02' + field(SECOND)),
            (3, 'bundled', 'c', field(LONG)),
            (4, 'bundled', 'd', b'\x0a' + varint(len(full_url)) + full_url),
            (5, 'bundled', 'e', b'no directions here'),
            (6, 'uri', 'f', SPLIT_RECORD),
        ])
        con.commit()
        con.close()
        return path

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            result = module.get_googleMapsGmm.__wrapped__(context)
        return result, log

    def test_each_url_with_its_positions(self):
        self.assertNotIn(field(SPLIT), SPLIT_RECORD)  # the block header falls inside the URL
        database = self._database('data/data')
        (headers, rows, source), log = self._run([database, self._database('data/user/0')])

        self.assertEqual(headers, ('Directions URL', 'First Route Point Latitude', 'First Route Point Longitude',
                                   'To Latitude', 'To Longitude',
                                   'Row ID', 'Type', 'Android User'))
        self.assertEqual(rows, [
            ('https://google.com/maps' + FIRST, '40.1', '-73.2', '41.5', '-74.0', 1, 'bundled', '0'),
            ('https://google.com/maps' + SECOND, '', '', '42.0', '-75.0', 2, 'uri', '0'),
            ('https://google.com/maps' + LONG, '1.0', '2.0', '3.5', '4.5', 3, 'bundled', '0'),
            # a /dir/ inside a longer URL is not a field of its own: read from /dir/ to the first control byte
            ('https://google.com/maps/dir/1,2/3,4', '1', '2', '3', '4', 4, 'bundled', '0'),
            ('https://google.com/maps' + SPLIT, '44.1234567', '-77.1234567', '45.7654321', '-78.7654321', 6, 'uri', '0'),
        ])
        self.assertEqual(source, str(database))
        self.assertTrue(any('1 /dir/ string(s)' in str(call) for call in log.call_args_list))

    def test_a_block_run_that_does_not_end_at_0x78_still_reads_whole(self):
        short = java_stream(b'y' * 1030)
        self.assertEqual(short[-9:-8], b'\x77')  # the last block is short
        self.assertEqual(module._unblock(short), short[:15] + b'y' * 1030 + b'\x78')  # pylint: disable=protected-access
        broken = SPLIT_RECORD[:-1] + b'\x73'
        self.assertIn(field(SPLIT), module._unblock(broken))  # pylint: disable=protected-access
        self.assertEqual(module._unblock(b'plain'), b'plain')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
