"""Kik media files are found when a Windows seeker stages them with backslashes.

The folders and file names are the ones a public Android 14 extraction holds (pixel7a_a14);
the content ids are invented."""
import ntpath
import unittest
from unittest import mock

from scripts.artifacts import kikMessenger as module

CONTENT_ID = '00000000-0000-4000-8000-000000000001'
OTHER_ID = '00000000-0000-4000-8000-000000000002'
STAGED = 'C:\\case\\data\\Dump\\data\\'


class KikMediaWindowsPathTests(unittest.TestCase):

    def _index(self, files):
        # On a Windows host os.path is ntpath; every staged file exists
        with mock.patch.object(module.os, 'path', ntpath), \
                mock.patch.object(ntpath, 'isfile', return_value=True):
            return module._media_index(files)  # pylint: disable=protected-access

    def test_media_folders_match_on_a_backslash_staged_path(self):
        dcim = STAGED + 'media\\0\\DCIM\\Kik\\' + CONTENT_ID + '.jpg'
        chat_pics = STAGED + 'data\\kik.android\\' + OTHER_ID + '\\cache\\chatPicsBig\\' + CONTENT_ID + '.jpg'
        temp = STAGED + 'media\\0\\Android\\data\\kik.android\\cache\\temp\\kikTmpOriginalPicFile'
        unrelated = STAGED + 'media\\0\\DCIM\\Camera\\' + OTHER_ID + '.jpg'
        by_content_id, unmatched = self._index([dcim, chat_pics, temp, unrelated])
        self.assertEqual(by_content_id, {CONTENT_ID: [dcim, chat_pics]})
        self.assertEqual(unmatched, [temp])


if __name__ == '__main__':
    unittest.main()
