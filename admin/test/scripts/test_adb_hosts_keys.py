"""adb_hosts reports every key line of adb_keys with its key and split comment."""
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import adb_hosts  # noqa: E402  pylint: disable=wrong-import-position


class Lines(unittest.TestCase):

    def test_key_comment_and_shapes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'data' / 'misc' / 'adb' / 'adb_keys'
            path.parent.mkdir(parents=True)
            path.write_text('KEYA user@host\nKEYB  nocomment\nKEYC\n\n', encoding='utf-8')
            context = SimpleNamespace(get_files_found=lambda: [str(path)])
            headers, rows, source = adb_hosts.adb_hosts.__wrapped__(context)
        self.assertEqual(headers, ('Username', 'Hostname', 'ADB Public Key'))
        self.assertEqual(rows, [('user', 'host', 'KEYA'), ('nocomment', '', 'KEYB'), ('', '', 'KEYC')])
        self.assertEqual(source, str(path))


if __name__ == '__main__':
    unittest.main()
