"""abxread decodes the strings Android writes, at any stored length, and damaged text does not lose the file."""
import base64
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts import ilapfuncs  # pylint: disable=wrong-import-position

PAIR = b'\xed\xa0\xbd\xed\xb8\x80'  # U+1F600 as two 3-byte surrogates
HALF = PAIR[:3]
TEXT, TEXT_INTERNED = b'\x2f', b'\x3f'


def string(data):
    return struct.pack('>H', len(data)) + data


def interned(data):
    return b'\xff\xff' + string(data)


def abx(*attributes, text=b''):
    """One <r> element: attributes are (token, name, the bytes after the name)."""
    body = b''.join(token + interned(name) + value for token, name, value in attributes)
    if text:
        body += b'\x24' + string(text)
    return b'ABX\x00\x10\x32' + interned(b'r') + body + b'\x33\x00\x00\x11'


class AbxStrings(unittest.TestCase):
    def read(self, data):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'settings.xml'
            path.write_bytes(data)
            with patch.object(ilapfuncs, 'logfunc') as log:
                root = ilapfuncs.abxread(str(path), False).getroot()
        return root, [call.args[0] for call in log.call_args_list]

    def value(self, stored):
        root, log = self.read(abx((TEXT, b'v', string(stored)), (TEXT, b'after', string(b'kept'))))
        self.assertEqual(root.get('after'), 'kept')
        return root.get('v'), log

    def assert_clean(self, stored, expected):
        self.assertEqual(self.value(stored), (expected, []))

    def assert_replaced(self, stored, expected):
        value, log = self.value(stored)
        self.assertEqual(value, expected)
        value.encode('utf-8')  # what every report and database writer does
        self.assertEqual(len(log), 1)
        self.assertIn('settings.xml', log[0])
        self.assertIn('1 stored string(s)', log[0])

    def test_ordinary_utf8_is_unchanged(self):
        for text in ('', 'plain', 'café', '€', '\U0001F600', 'a\U0001F600b', '\x00', '�'):
            with self.subTest(text=ascii(text)):
                self.assert_clean(text.encode('utf-8'), text)

    def test_two_byte_nul(self):
        self.assert_clean(b'a\xc0\x80b', 'a\x00b')

    def test_surrogate_pair_is_one_character(self):
        self.assert_clean(b'a' + PAIR + b'b', 'a\U0001F600b')
        self.assert_clean(PAIR * 2 + b'\xc0\x80' + 'café\U0001F600'.encode('utf-8'),
                          '\U0001F600\U0001F600\x00café\U0001F600')
        for high, low, expected in ((b'\xed\xa0\x80', b'\xed\xb0\x80', 0x10000), (b'\xed\xaf\xbf', b'\xed\xbf\xbf', 0x10FFFF)):
            self.assert_clean(high + low, chr(expected))

    def test_half_a_pair_is_replaced_and_logged(self):
        self.assert_replaced(b'cut' + HALF, 'cut�')
        self.assert_replaced(PAIR[3:] + HALF, '��')
        self.assert_replaced(HALF + PAIR, '�\U0001F600')

    def test_damaged_bytes_are_replaced_and_the_rest_is_kept(self):
        self.assert_replaced(b'a\xffb', 'a�b')
        self.assert_replaced(b'end\xf0\x9f\x98', 'end�')
        self.assert_replaced(b'\xff' + PAIR + b'\xc0\x80' + 'café'.encode('utf-8'), '�\U0001F600\x00café')

    def test_one_log_line_per_file_without_the_stored_text(self):
        root, log = self.read(abx((TEXT, b'one', string(b'secret\xff')), (TEXT, b'two', string(b'hidden\xfe')),
                                  (TEXT, b'three', string(b'fine'))))
        self.assertEqual(root.attrib, {'one': 'secret�', 'two': 'hidden�', 'three': 'fine'})
        self.assertEqual(len(log), 1)
        self.assertIn('2 stored string(s)', log[0])
        for word in ('secret', 'hidden', 'fine'):
            self.assertNotIn(word, log[0])

    def test_interned_strings_and_element_text(self):
        # The interned table holds 'r', 'a', the value and 'b', so reference 2 is the value.
        root, log = self.read(abx((TEXT_INTERNED, b'a', interned(b'x' + PAIR)), (TEXT_INTERNED, b'b', b'\x00\x02'),
                                  text=b'n\xc0\x80' + PAIR))
        self.assertEqual(root.attrib, {'a': 'x\U0001F600', 'b': 'x\U0001F600'})
        self.assertEqual(root.text, 'n\x00\U0001F600')
        self.assertEqual(log, [])

    def test_strings_up_to_the_16_bit_limit(self):
        for size in (32767, 32768, 65535):
            with self.subTest(size=size):
                self.assert_clean(b'x' * size, 'x' * size)

    def test_byte_values_up_to_the_16_bit_limit(self):
        for size in (32767, 32768, 65535):
            data = bytes(i % 251 for i in range(size))
            with self.subTest(size=size):
                root, _log = self.read(abx((b'\x4f', b'hex', string(data)), (b'\x5f', b'b64', string(data)),
                                           (TEXT, b'after', string(b'kept'))))
                self.assertEqual(bytes.fromhex(root.get('hex')), data)
                self.assertEqual(base64.b64decode(root.get('b64')), data)
                self.assertEqual(root.get('after'), 'kept')

    def test_interned_references_above_32767(self):
        # 'r' is reference 0, so attribute n is reference n. Later values point back by reference.
        names = [f'n{n}'.encode() for n in range(1, 40001)]
        body = b''.join(b'\xcf' + interned(name) for name in names)
        for reference in (5, 32767, 32768, 40000):
            body += TEXT_INTERNED + interned(f'r{reference}'.encode()) + struct.pack('>H', reference)
        root, _log = self.read(b'ABX\x00\x10\x32' + interned(b'r') + body + b'\x33\x00\x00\x11')
        for reference in (5, 32767, 32768, 40000):
            self.assertEqual(root.get(f'r{reference}'), f'n{reference}')


if __name__ == '__main__':
    unittest.main()
