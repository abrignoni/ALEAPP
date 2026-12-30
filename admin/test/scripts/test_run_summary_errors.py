"""The window names every artifact that failed, also one that is not in its list. The names are made up."""
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from leapp_functions.app import artifact_list  # pylint: disable=wrong-import-position
from leapp_functions.app.run_worker import run_summary  # pylint: disable=wrong-import-position


class RunSummary(unittest.TestCase):
    """What the window says at the end of a run."""

    def test_errors_of_artifacts_in_the_list_and_not_in_it(self):
        modules = [{'module_name': module, 'artifact_name': artifact, 'module_status': status}
                   for module, artifact, status in (('one', 'chats', 'Error'), ('one', 'hidden', 'Error'),
                                                    ('one', 'calls', 'Complete'), ('one', 'unseen', 'Complete'),
                                                    ('two', '', 'Error'), ('two', 'notes', 'No files found'))]
        plugins = [SimpleNamespace(name=name, artifact_info={'name': name.title()}) for name in ('chats', 'calls', 'notes')]
        with mock.patch.object(artifact_list, 'HIDDEN', ('hidden', 'unseen')):
            summary = run_summary(modules, plugins)
        self.assertEqual((summary.with_files, summary.without_files, summary.errors), (1, 1, ['Chats', 'hidden', 'two']))


if __name__ == '__main__':
    unittest.main()
