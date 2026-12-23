"""gv_db.dat backup decode, cross-store row merge, and numeric PIN recovery.

These build synthetic inputs (no evidence bytes). The backup object is built with the
whole-payload continuous XOR layout the real gv_db.dat uses (check byte set), so the round
trip exercises the same recovery path as a real backup.
"""
# pylint: disable=protected-access
import hashlib
import json
import os
import sqlite3
import struct
import tempfile
import unittest

from Crypto.Cipher import DES

from scripts.artifacts import galleryVault


def _wrap(data):
    pad = 8 - len(data) % 8
    return DES.new(b'tianxiaw', DES.MODE_ECB).encrypt(data + bytes([pad]) * pad)


def _object(plain, key=b'abcd', check=1):
    """A vault object. check != 0 is the backup layout: the relocated block and the tail
    are one continuous XOR stream."""
    block = min(4, len(plain))
    if check:
        stream = bytes(key[i % len(key)] ^ (i & 0xFF) for i in range(len(plain)))
        encrypted = bytes(x ^ stream[i] for i, x in enumerate(plain))
        head, tail = encrypted[:block], encrypted[block:]
    else:
        head = bytes(x ^ key[i % len(key)] ^ (i & 0xFF) for i, x in enumerate(plain[:block]))
        tail = plain[block:]
    wrapped = _wrap(key)
    metadata = _wrap(json.dumps({'name': 'galleryvault.db', 'uuid': 'bk'}).encode())
    return (b'X' * block + tail + b'>>tyfs>>' + head
            + struct.pack('>QQB', block, len(plain), check) + wrapped
            + struct.pack('>Q', len(wrapped)) + metadata
            + struct.pack('>Q', len(metadata)) + b'\x00\x01<<tyfs<<')


def _sqlite_bytes():
    handle, path = tempfile.mkstemp(suffix='.db')
    os.close(handle)
    conn = sqlite3.connect(path)
    conn.execute('CREATE TABLE t (x TEXT)')
    conn.execute("INSERT INTO t VALUES ('hi')")
    conn.commit()
    conn.close()
    with open(path, 'rb') as database:
        data = database.read()
    os.unlink(path)
    return data


class BackupDecodeTest(unittest.TestCase):
    def test_gv_db_round_trip(self):
        plain = _sqlite_bytes()
        handle, path = tempfile.mkstemp(suffix='.dat')
        os.write(handle, _object(plain, check=1))
        os.close(handle)
        try:
            out = galleryVault._decode_backup_db(path)
            self.assertIsNotNone(out)
            try:
                conn = sqlite3.connect(out)
                self.assertEqual(conn.execute('pragma integrity_check').fetchone()[0], 'ok')
                self.assertEqual(conn.execute('SELECT x FROM t').fetchone()[0], 'hi')
                conn.close()
            finally:
                os.unlink(out)
        finally:
            os.unlink(path)

    def test_undecodable_backup_returns_none(self):
        handle, path = tempfile.mkstemp(suffix='.dat')
        os.write(handle, b'this is not a vault object at all')
        os.close(handle)
        try:
            self.assertIsNone(galleryVault._decode_backup_db(path))
        finally:
            os.unlink(path)


class MergeRowsTest(unittest.TestCase):
    def test_identical_rows_across_stores_merge(self):
        items = [('0', 'App database', (1, 'a')),
                 ('0', 'Vault backup', (1, 'a')),
                 ('0', 'App database', (2, 'b'))]
        self.assertEqual(galleryVault._merge_rows(items),
                         [('0', 'App database; Vault backup', (1, 'a')),
                          ('0', 'App database', (2, 'b'))])

    def test_distinct_rows_in_one_store_are_kept(self):
        items = [('0', 'App database', (1, 'a')), ('0', 'App database', (2, 'a'))]
        self.assertEqual(len(galleryVault._merge_rows(items)), 2)

    def test_same_record_different_user_not_merged(self):
        items = [('0', 'App database', (1, 'a')), ('10', 'Vault backup', (1, 'a'))]
        self.assertEqual(len(galleryVault._merge_rows(items)), 2)


class PinRecoveryTest(unittest.TestCase):
    def test_recovers_made_up_numeric_pin(self):
        pin = b'4071'
        self.assertEqual(
            galleryVault._recover_numeric_pin(hashlib.sha1(pin).hexdigest(),
                                              hashlib.md5(pin).hexdigest()),
            '4071')

    def test_recovers_leading_zero_pin(self):
        pin = b'007'
        self.assertEqual(
            galleryVault._recover_numeric_pin(hashlib.sha1(pin).hexdigest(),
                                              hashlib.md5(pin).hexdigest()),
            '007')

    def test_non_numeric_pin_not_recovered(self):
        pin = b'ab12'
        self.assertEqual(
            galleryVault._recover_numeric_pin(hashlib.sha1(pin).hexdigest(),
                                              hashlib.md5(pin).hexdigest(),
                                              max_length=4),
            '')

    def test_blank_halves_return_empty(self):
        self.assertEqual(galleryVault._recover_numeric_pin('', ''), '')


if __name__ == '__main__':
    unittest.main()
