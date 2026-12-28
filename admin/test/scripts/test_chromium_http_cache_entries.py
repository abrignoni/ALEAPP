"""HTTP Cache Entries reads a body by its place in the file, and names the Android user.

Newer Chromium writes 0 in the stream_size of the stream 1 EOF record; older entries hold the size.
"""
import pathlib
import struct
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
# pylint: disable=wrong-import-position
from admin.test.scripts.test_sdhms_stat_sources import context
from scripts.artifacts import chromiumHttpCache as cache, chromiumNotifications

PNG = b'\x89PNG\r\n\x1a\n' + bytes(range(64))
URL = 'https://site.example/a.png'
FOLDER = 'com.android.chrome/cache/Cache/Cache_Data'
NAME = '0123456789abcdef'


def entry(body, *, recorded, sha=False):
    """A Simple Cache _0 file holding body, with recorded as the stream 1 EOF record's stream_size."""
    key = f'1/0/{URL}'.encode()
    return (struct.pack('<QIIII', 0xfcfb6d1ba7725c30, 5, len(key), 0, 0) + key + body
            + struct.pack('<QIIII', 0xf4fa6f45970d41d8, 1, 0, recorded, 0) + (bytes(32) if sha else b'')
            + struct.pack('<QIIII', 0xf4fa6f45970d41d8, 2 if sha else 0, 0, 0, 0))


class HttpCacheEntries(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def write(self, relative, data):
        path = self.root / relative / f'{NAME}_0'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def rows(self, files):
        saved = []
        with mock.patch.object(cache, 'check_in_embedded_media',
                               side_effect=lambda _path, data, name, **_kw: saved.append(bytes(data)) or name):
            headers, rows, _ = cache.chromiumCacheEntries.__wrapped__(context(self.root, files))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows], saved

    def test_the_body_is_read_whatever_size_its_record_holds(self):
        for recorded in (0, len(PNG)):
            for sha in (False, True):
                with self.subTest(recorded=recorded, sha=sha):
                    path = self.write(f'data/data/{FOLDER}', entry(PNG, recorded=recorded, sha=sha))
                    (row,), saved = self.rows([path])
                    self.assertEqual((row['Body Bytes'], row['Cached Media'], row['URL']),
                                     (len(PNG), f'{NAME}.png', URL))
                    self.assertEqual(saved, [PNG])

    def test_an_empty_body_stays_empty(self):
        (row,), saved = self.rows([self.write(f'data/data/{FOLDER}', entry(b'', recorded=0))])
        self.assertEqual((row['Body Bytes'], row['Cached Media'], saved), (0, '', []))

    def test_each_android_user_is_named_and_a_damaged_or_missing_file_is_passed_over(self):
        good = [self.write(f'{place}/{FOLDER}', entry(PNG, recorded=0))
                for place in ('data/data', 'data/user/10')]
        damaged = self.write(f'data/user/11/{FOLDER}', b'\0' * 200)
        missing = self.root / f'data/user/12/{FOLDER}' / f'{NAME}_0'
        rows, _ = self.rows([damaged, missing, *good])
        self.assertEqual([row['Android User'] for row in rows], ['0', '10'])

    def test_a_notification_picture_comes_from_such_an_entry(self):
        path = self.write(f'data/data/{FOLDER}', entry(PNG, recorded=0))
        found = chromiumNotifications._cached_image(  # pylint: disable=protected-access
            URL, 'https://site.example', {URL: [('', str(path))]})
        self.assertEqual(found, (PNG, 'image/png', '.png', str(path)))


if __name__ == '__main__':
    unittest.main()
