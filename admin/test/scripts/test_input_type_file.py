"""
-t file reads one file, and the window offers it as "Read as a single file", as in the other
LEAPPs. Before, neither the command line nor the window offered it.
"""

import json
import os
import pathlib
import site
import subprocess
import sys
import tempfile
import unittest

from leapp_functions.app import input_type

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
LINE = 'com.example.app 10100 0 /data/user/0/com.example.app default:targetSdkVersion=33 3003 1 0 @null\n'


class TestInputTypeFile(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        root = pathlib.Path(self.temp.name)
        self.source, self.output, self.home = root / 'in', root / 'out', root / 'home'
        for folder in (self.source, self.output, self.home):
            folder.mkdir()
        self.log = self.source / 'packages.list'
        self.log.write_text(LINE, encoding='utf-8')
        self.profile = root / 'only.alprofile'
        self.profile.write_text(json.dumps({'leapp': 'aleapp', 'format_version': 1,
                                            'plugins': ['get_packageGplinks']}), encoding='utf-8')

    def tearDown(self):
        self.temp.cleanup()

    def run_tool(self, source):
        # The home folder and the folders history is kept in (APPDATA on Windows, XDG_CONFIG_HOME
        # on Linux) are private so the run cannot touch the examiner's history; the user site
        # folder is pinned first, since it is found from the home folder.
        environment = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                           APPDATA=str(self.home), XDG_CONFIG_HOME=str(self.home),
                           PYTHONUSERBASE=site.getuserbase())
        return subprocess.run(
            [sys.executable, str(REPO_ROOT / 'aleapp.py'), '-t', 'file', '-i', str(source),
             '-o', str(self.output), '-m', str(self.profile)],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300, check=False,
            start_new_session=True, env=environment)

    def test_a_single_file_is_read(self):
        result = self.run_tool(self.log)
        self.assertEqual(result.returncode, 0, result.stderr[-2000:])
        self.assertIn('Found 1 record for packageGplinks', result.stdout)

    def test_the_window_offers_a_single_file(self):
        self.assertIn('file', input_type.SUPPORTED)
        self.assertEqual(input_type.detect([str(self.log)], single_file=True).kind, 'file')

    def test_a_folder_is_refused(self):
        result = self.run_tool(self.source)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('is not a file', result.stdout + result.stderr)
        self.assertEqual(os.listdir(self.output), [])


if __name__ == '__main__':
    unittest.main()
