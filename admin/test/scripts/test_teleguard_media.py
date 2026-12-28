"""TeleGuard message media: the two metadata layouts that list a message's files, and which copy is shown."""
import json
import pathlib
import tempfile
import unittest
from unittest import mock

from scripts.artifacts import teleguard as module

FIRST = '11111111-1111-11ee-8111-111111111111'
SECOND = '22222222-2222-11ee-8222-222222222222'


class TeleguardMediaTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.images = pathlib.Path(folder.name) / 'cache/images'
        (self.images / 'thumb').mkdir(parents=True)

    def _add(self, name):
        path = self.images / name
        path.write_bytes(b'x')
        return str(path)

    def _media(self, metadata, files):
        rows = []
        message = (None, None, 'MEDIA', 'a', 'b', '', metadata, '', 0, 'chat')
        with mock.patch.object(module, 'check_in_media', side_effect=lambda path, name: path):
            module._collect_messages([message], files, 'a', rows)  # pylint: disable=protected-access
        return rows[0][5]

    def test_media_files_list_is_read(self):
        files = [self._add(f'{FIRST}.jpg'), self._add(f'{SECOND}.png')]
        metadata = json.dumps({'mediaFiles': [{'id': FIRST, 'name': 'a.jpg'}, {'id': SECOND, 'name': 'b.png'}]})
        self.assertEqual(self._media(metadata, files), files)

    def test_a_file_in_both_layouts_is_shown_once(self):
        full = self._add(f'{FIRST}.jpg')
        metadata = json.dumps({'files': {FIRST: 'a.jpg'}, 'mediaFiles': [{'id': FIRST}]})
        self.assertEqual(self._media(metadata, [full]), full)

    def test_the_thumb_copy_is_shown_only_when_it_is_the_only_one(self):
        thumb, full = self._add(f'thumb/{FIRST}.jpg'), self._add(f'{FIRST}.jpg')
        metadata = json.dumps({'mediaFiles': [{'id': FIRST}]})
        self.assertEqual(self._media(metadata, [thumb, full]), full)
        self.assertEqual(self._media(metadata, [thumb]), thumb)

    def test_metadata_of_another_shape_lists_nothing(self):
        for metadata in ('', '[]', 'null', '{', '{"files": null, "mediaFiles": null}',
                         '{"files": [], "mediaFiles": ["x", {"id": null}, {"id": 5}, {}]}'):
            with self.subTest(metadata=metadata):
                self.assertEqual(module._media_ids(metadata), [])  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
