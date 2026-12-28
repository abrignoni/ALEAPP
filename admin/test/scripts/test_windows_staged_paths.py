"""Paths as Windows runs hand them to the modules: backslashes and the extended-length prefix.

Path.as_uri() drops the \\\\?\\ prefix on Python 3.14, so SQLite cannot open a path over 260
characters, and earlier versions write 'file://%3F/C%3A/...', which SQLite refuses. The modules
tested here use ilapfuncs.get_sqlite_db_path, which keeps the prefix.
"""
# pylint: disable=protected-access
import contextlib
import os
import sqlite3
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import ilapfuncs  # noqa: E402
from scripts.android_memory import page_cache  # noqa: E402
from scripts.artifacts import firefoxAddons, graphicsStats, samsungSecureStores, wireMessenger  # noqa: E402

EXTENDED = '\\\\?\\C:\\cases\\one#two\\a.sqlite'
EXTENDED_URI = 'file:%5C%5C%3F%5CC:%5Ccases%5Cone%23two%5Ca.sqlite'


def varint(value):
    out = bytearray()
    while value > 127:
        out.append(value & 127 | 128)
        value >>= 7
    out.append(value)
    return bytes(out)


class GraphicsStatsDay(unittest.TestCase):
    def day_for(self, separator):
        package = b'com.example'
        record = (b'\x01\x00\x00\x00' + varint(graphicsStats.F_PACKAGE << 3 | 2)
                  + varint(len(package)) + package)
        path = separator.join(('X:', 'graphicsstats', '1725235200000', 'com.example', '30', 'total'))
        context = types.SimpleNamespace(get_files_found=lambda: [path],
                                        get_relative_path=lambda p: p)
        with (mock.patch.object(graphicsStats, 'open', mock.mock_open(read_data=record), create=True),
              mock.patch.object(graphicsStats.os.path, 'basename', lambda p: p.replace('\\', '/').split('/')[-1])):
            _headers, rows, _source = graphicsStats.graphics_stats.__wrapped__(context)
        return str(rows[0][0])

    def test_day_is_read_from_either_separator(self):
        self.assertEqual(self.day_for('/'), '2024-09-02')
        self.assertEqual(self.day_for('\\'), '2024-09-02')


class SqliteUris(unittest.TestCase):
    def assert_opens(self, module, read):
        opened = []

        def connect(database, **_kwargs):
            opened.append(database)
            raise sqlite3.OperationalError('stop here')

        with (mock.patch.object(ilapfuncs, 'is_platform_windows', lambda: True),
              mock.patch.object(module.os.path, 'abspath', lambda p: p),
              mock.patch.object(module.sqlite3, 'connect', connect),
              contextlib.suppress(sqlite3.OperationalError)):
            read()
        self.assertEqual(opened, [EXTENDED_URI + '?mode=ro'])

    def test_samsung_and_wire_decrypted_copies(self):
        self.assert_opens(samsungSecureStores, lambda: samsungSecureStores._rows(EXTENDED, 't', ['a'], 'a'))
        self.assert_opens(wireMessenger, lambda: wireMessenger._wire_rows(EXTENDED, 'SELECT 1'))

    def test_rebuilt_memory_dump_copies(self):
        opened = []

        def connect(database, **_kwargs):
            opened.append(database)
            raise sqlite3.OperationalError('stop here')

        with (mock.patch.object(ilapfuncs, 'is_platform_windows', lambda: True),
              mock.patch.object(sqlite3, 'connect', connect)):
            page_cache._check(EXTENDED[4:])
        self.assertEqual(opened, [EXTENDED_URI + '?mode=ro'])

    def test_firefox_reader_path(self):
        reader_path = firefoxAddons._ReaderPath(EXTENDED)
        with mock.patch.object(ilapfuncs, 'is_platform_windows', lambda: True):
            self.assertEqual(reader_path.as_uri(), EXTENDED_URI)

    def test_firefox_reader_path_survives_glob_and_opens(self):
        """The reader globs the folder it is given and opens what glob returns."""
        with tempfile.TemporaryDirectory() as folder:
            idb = os.path.join(folder, 'a#b^userContextId=1', 'idb')
            os.makedirs(idb)
            db = sqlite3.connect(os.path.join(idb, 'one.sqlite'))
            db.execute('CREATE TABLE t (a)')
            db.commit()
            db.close()
            found = list(firefoxAddons._ReaderPath(idb).glob('*.sqlite'))
            self.assertEqual([type(p) for p in found], [firefoxAddons._ReaderPath])
            db = sqlite3.connect(found[0].absolute().as_uri() + '?mode=ro', uri=True)
            self.assertEqual(db.execute('SELECT name FROM sqlite_master').fetchall(), [('t',)])
            db.close()


if __name__ == '__main__':
    unittest.main()
