"""TOR Thumbnails checks in the file as found, and leaves out files that do not decode. Synthetic files."""
import pathlib
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from PIL import Image

from scripts.artifacts import torThumbs


class TorThumbsOriginalTests(unittest.TestCase):

    def test_original_is_checked_in_and_undecodable_files_are_left_out(self):
        with tempfile.TemporaryDirectory() as folder:
            good, cut, other = (pathlib.Path(folder) / name for name in ('a.0', 'b.0', 'c.0'))
            Image.effect_noise((64, 64), 50).convert('RGB').save(good, 'WEBP')
            cut.write_bytes(good.read_bytes()[:200])
            other.write_bytes(b'not an image')
            before = good.read_bytes()
            context = SimpleNamespace(get_seeker=lambda: None, get_relative_path=lambda path: path,
                                      get_files_found=lambda: [str(good), str(cut), str(other)])
            with mock.patch.object(torThumbs, 'unique_files', lambda ctx: ctx.get_files_found()), \
                    mock.patch.object(torThumbs, 'check_in_media', return_value='ref') as check_in:
                _, rows, _ = torThumbs.get_torThumbs.__wrapped__(context)
            self.assertEqual(good.read_bytes(), before)
        check_in.assert_called_once_with(str(good), 'a.0')
        self.assertEqual([row[2:4] for row in rows], [('ref', 'a.0')])


if __name__ == '__main__':
    unittest.main()
