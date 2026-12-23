"""Length observations must not imply content verification."""
import json
import struct
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from Crypto.Cipher import DES
from scripts.artifacts import galleryVault


def wrap(data):
    size = 8 - len(data) % 8
    return DES.new(b'tianxiaw', DES.MODE_ECB).encrypt(data + bytes([size]) * size)


def object_bytes(plain, size, key=b'abcd', check=0):
    block = min(4, len(plain))
    if key and check:
        # A check-byte object is XOR encrypted across the whole payload under one
        # continuous keystream: the relocated block and the tail share the index.
        stream = bytes(key[i % len(key)] ^ (i & 0xFF) for i in range(len(plain)))
        encrypted = bytes(x ^ stream[i] for i, x in enumerate(plain))
        head = encrypted[:block]
        tail = encrypted[block:]
    elif key:
        # A check-byte-clear object encrypts only the relocated first block; the tail
        # after the decoy is stored in clear.
        head = bytes(x ^ key[i % len(key)] ^ (i & 0xFF) for i, x in enumerate(plain[:block]))
        tail = plain[block:]
    else:
        head = b''
        tail = plain[block:]
    wrapped = wrap(key)
    metadata = wrap(json.dumps({'name': 'sample.png', 'uuid': 'fixture'}).encode())
    return (b'X' * block + tail + b'>>tyfs>>' + head
            + struct.pack('>QQB', block, size, check) + wrapped
            + struct.pack('>Q', len(wrapped)) + metadata
            + struct.pack('>Q', len(metadata)) + b'\x00\x01<<tyfs<<')


class TestGalleryVaultLengthStatus(unittest.TestCase):
    def test_declared_bytes_cap_short_zero_and_unused_check(self):
        plain = b'\x89PNG\r\n\x1a\n' + b'known payload'
        cases = [(len(plain), b'abcd', 0), (len(plain), b'abcd', 255),
                 (len(plain) + 9, b'abcd', 0), (len(plain) - 3, b'abcd', 0),
                 (0, b'abcd', 0), (9, b'', 0)]
        with tempfile.TemporaryDirectory() as tmp:
            paths = []
            for i, (size, key, check) in enumerate(cases):
                path = Path(tmp) / str(i)
                path.write_bytes(object_bytes(plain if key else b'', size, key, check))
                paths.append(path)
            paths.append(paths[0])
            context = SimpleNamespace(get_files_found=lambda: paths,
                                      get_relative_path=lambda p: Path(p).name)
            captured = []
            with patch.object(galleryVault, 'check_in_embedded_media',
                              side_effect=lambda source, data, name, **kw:
                              captured.append(data) or 'media'):
                headers, rows, _ = galleryVault.galleryvault_vault_files.__wrapped__(context)
            self.assertEqual(len(headers), 13)
            self.assertEqual(headers[12], 'Check Byte (as stored)')
            self.assertEqual([rows[0][12], rows[1][12]], [0, 255])
            self.assertTrue(all(len(r) == 13 for r in rows))
            self.assertEqual(len(rows), 7)
            # The check-byte-clear object (row 0) and the check-byte-set object (row 1)
            # both rebuild the same payload, each under its own layout.
            self.assertEqual(captured, [plain, plain, plain, plain[:-3], plain])
            self.assertEqual(rows[0][4], rows[1][4])
            self.assertIn('equals stored size', rows[0][4])
            self.assertIn('capped to stored size; content not verified', rows[3][4])
            self.assertIn('of ' + str(len(plain) + 9) + ' bytes', rows[2][4])
            self.assertEqual([r[4] for r in rows[4:6]], ['No nonempty rebuilt bytes'] * 2)
            self.assertEqual(rows[0], rows[-1])
