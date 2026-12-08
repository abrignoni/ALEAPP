"""
A command line run that stops exits non-zero, so a script or CI job that runs aleapp.py can
tell. Before, a refused profile or case data file, a raw image that could not be opened and a
run that crunch_artifacts reported as failed all exited 0.
"""

import copy
import os
import pathlib
import site
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import aleapp

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]


def keep_run_state(test, module):
    """ main() points the run log and the context at its output folder. Put them back, or every
    later test in the same process logs into a folder that no longer exists. """
    params = module.OutputParameters
    prefix = 'screen_output_file_path'
    saved = {name: getattr(params, name) for name in dir(params) if name.startswith(prefix)}
    # Every class attribute, copied, since main() sets several and some are dicts and lists
    context = module.Context
    saved_context = {name: copy.copy(value) for name, value in vars(context).items()
                     if not name.startswith('__') and not callable(value)
                     and not isinstance(value, (staticmethod, classmethod))}

    def restore():
        for name in [name for name in dir(params) if name.startswith(prefix)]:
            if name in saved:
                setattr(params, name, saved[name])
            else:
                delattr(params, name)
        for name, value in saved_context.items():
            setattr(context, name, value)

    test.addCleanup(restore)


class TestExitCodeOnRefusal(unittest.TestCase):
    """ A refusal says why, writes nothing and exits 1. """

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        root = pathlib.Path(self.temp.name)
        self.source, self.output, self.home = root / 'in', root / 'out', root / 'home'
        for folder in (self.source, self.output, self.home):
            folder.mkdir()
        (self.source / 'file.txt').write_text('x', encoding='utf-8')
        self.not_json = self.home / 'not_json'
        self.not_json.write_text('not json', encoding='utf-8')

    def tearDown(self):
        self.temp.cleanup()

    def run_tool(self, *extra):
        # HOME is private so the run cannot touch the examiner's history; the user site folder
        # is pinned first, since it is found from HOME.
        environment = dict(os.environ, HOME=str(self.home), PYTHONUSERBASE=site.getuserbase())
        return subprocess.run(
            [sys.executable, str(REPO_ROOT / 'aleapp.py'), '-t', 'fs',
             '-i', str(self.source), '-o', str(self.output), *extra],
            stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=300, check=False,
            start_new_session=True, env=environment)

    def assert_refused(self, result):
        transcript = result.stdout + result.stderr
        self.assertEqual(result.returncode, 1, transcript)
        self.assertIn('not a valid', transcript)
        self.assertNotIn('Traceback', transcript)
        self.assertEqual(list(self.output.iterdir()), [], 'a refused run left a case folder')

    def test_a_profile_that_is_not_one(self):
        self.assert_refused(self.run_tool('-m', str(self.not_json)))

    def test_a_case_data_file_that_is_not_one(self):
        self.assert_refused(self.run_tool('-d', str(self.not_json)))

    def test_a_failed_run_exits_one(self):
        argv = ['aleapp.py', '-t', 'fs', '-i', str(self.source), '-o', str(self.output)]
        keep_run_state(self, aleapp)
        with mock.patch.object(sys, 'argv', argv), \
                mock.patch.object(aleapp, 'crunch_artifacts', return_value=False), \
                mock.patch.object(aleapp, 'history'), \
                mock.patch.object(aleapp, 'initialize_lava'), \
                mock.patch.object(aleapp, 'lava_finalize_output'), \
                self.assertRaises(SystemExit) as stopped:
            aleapp.main()
        self.assertEqual(stopped.exception.code, 1)


if __name__ == '__main__':
    unittest.main()
