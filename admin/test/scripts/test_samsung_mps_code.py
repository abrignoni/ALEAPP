"""samsungMpsCode reports every readable mps_code.dat, including one that is not three letters."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

# pylint: disable=wrong-import-position
from scripts.artifacts import samsungMpsCode


class _Context:
    def __init__(self, root):
        self.root = root

    def get_files_found(self):
        return [str(p) for p in Path(self.root).rglob("mps_code.dat")]

    def get_relative_path(self, path):
        return os.path.relpath(path, self.root).replace("\\", "/")


class SamsungMpsCodeTest(unittest.TestCase):

    def _rows(self, files):
        with tempfile.TemporaryDirectory() as root, mock.patch.object(samsungMpsCode, "logfunc") as log:
            for name, content in files.items():
                path = Path(root, name)
                path.parent.mkdir(parents=True)
                path.write_bytes(content)
            function = samsungMpsCode.get_samsung_mps_code
            _, rows, sources = getattr(function, "__wrapped__", function)(_Context(root))
            return rows, log.call_count, len(sources.split("\n")) if sources else 0

    def test_copies_that_differ_are_both_reported(self):
        rows, logged, sources = self._rows({"efs/imei/mps_code.dat": b"ZZZ_", "mnt/vendor/efs/mps_code.dat": b"YYY\x00\n"})
        self.assertEqual(rows, [("ZZZ_", "efs/imei/mps_code.dat"), ("YYY", "mnt/vendor/efs/mps_code.dat")])
        self.assertEqual((logged, sources), (0, 2))

    def test_content_without_a_row_is_logged_and_still_a_source(self):
        rows, logged, sources = self._rows({"a/efs/mps_code.dat": b"", "b/efs/mps_code.dat": b"\xff\x00\x01",
                                   "c/efs/mps_code.dat": b"Z" * 33})
        self.assertEqual(rows, [])
        self.assertEqual((logged, sources), (3, 3))


if __name__ == "__main__":
    unittest.main()
