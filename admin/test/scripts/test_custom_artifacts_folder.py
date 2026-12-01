"""
A custom artifacts folder (--custom_artifacts_path, --custom_artifacts_recursive and the window's
Settings): which files are loaded, which repeated keys are refused, and the window's loading
surviving a module that ends its thread.
"""

import os
import shutil
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from leapp_functions.app import artifact_list
from leapp_functions.app.gui import settings

MODULE = '''
__artifacts_v2__ = {{
    "{key}": {{
        "name": "{key} title",
        "description": "test",
        "author": "@test",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Test custom",
        "notes": "",
        "paths": ("*/nothing/here.db",),
        "output_types": "none",
        "function": "run_it",
    }}
}}


def run_it(*_args):
    return (), [], ""
'''


def write_module(folder, file_name, key):
    """ A custom artifact module defining one artifact key. """
    os.makedirs(folder, exist_ok=True)
    Path(folder, file_name).write_text(MODULE.format(key=key), encoding="utf8")


class CustomArtifactFilesTest(unittest.TestCase):
    """ custom_artifact_files and custom_artifact_folders. """

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)

    def test_flat_reads_the_folder_only(self):
        write_module(self.root, "top.py", "customTop")
        write_module(os.path.join(self.root, "sub"), "nested.py", "customNested")
        self.assertEqual(artifact_list.custom_artifact_files(self.root), {"customTop": "top.py"})

    def test_recursive_reads_the_folders_under_it(self):
        write_module(self.root, "top.py", "customTop")
        write_module(os.path.join(self.root, "sub", "a"), "nested.py", "customNested")
        write_module(os.path.join(self.root, ".hidden"), "hidden.py", "customHidden")
        write_module(os.path.join(self.root, "__pycache__"), "cached.py", "customCached")
        self.assertEqual(artifact_list.custom_artifact_files(self.root, recursive=True),
                         {"customTop": "top.py", "customNested": "sub/a/nested.py"})

    def test_a_key_repeated_in_one_folder_is_refused(self):
        # refused by the shared PluginLoader itself, for files of the same folder
        write_module(self.root, "a.py", "customSame")
        write_module(self.root, "b.py", "customSame")
        with self.assertRaises(KeyError):
            artifact_list.custom_artifact_files(self.root)

    def test_a_key_repeated_across_subfolders_is_refused(self):
        # the loader lets a later folder override a key; between custom folders that would drop
        # a module quietly, so custom_artifact_files refuses it
        write_module(os.path.join(self.root, "one"), "a.py", "customSame")
        write_module(os.path.join(self.root, "two"), "b.py", "customSame")
        with self.assertRaises(KeyError) as raised:
            artifact_list.custom_artifact_files(self.root, recursive=True)
        self.assertIn("one/a.py", str(raised.exception))
        self.assertIn("two/b.py", str(raised.exception))

    def test_a_custom_key_still_overrides_a_built_in_one(self):
        write_module(self.root, "override.py", "usagestatsVersion")
        loaded = artifact_list.load_artifacts(self.root)
        self.assertEqual(loaded.custom, {"usagestatsVersion": "override.py"})
        self.assertEqual(loaded.loader["usagestatsVersion"].module_name, "override")


class StubApp:
    """ What SettingsControl needs of the main window, without Tk. """

    def __init__(self):
        self.app_state = SimpleNamespace(run_status="idle", artifacts=SimpleNamespace(
            custom_path="", custom_recursive=False, custom={}))
        self.pending = []

    def bind(self, *_args):
        """ No events without Tk. """

    def after(self, _delay, callback, *args):
        """ Kept, and run by pump(). """
        self.pending.append((callback, args))

    def winfo_children(self):
        """ No window above this one. """
        return []

    def pump(self):
        """ Run what was scheduled until nothing is left. """
        while self.pending:
            callback, args = self.pending.pop(0)
            callback(*args)


class SettingsLoadingTest(unittest.TestCase):
    """ SettingsControl's loading on a worker thread. """

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root, True)

    def test_sys_exit_in_a_custom_module_is_shown_as_an_error(self):
        Path(self.root, "bad.py").write_text("import sys\nsys.exit(3)\n", encoding="utf8")
        control = settings.SettingsControl(StubApp())
        with mock.patch.object(settings.messagebox, "showerror") as showerror:
            control.apply_custom(self.root)
            control.loading.join()
            control.app.pump()
        self.assertIsNone(control.loading)
        showerror.assert_called_once()
        self.assertIn("sys.exit(3)", showerror.call_args.args[1])
        self.assertEqual(control.app.app_state.artifacts.custom_path, "")

    def test_a_folder_name_ending_with_a_space_is_used_as_given(self):
        folder = self.root + os.sep + "spaced "
        try:
            os.makedirs(folder)
        except OSError:
            self.skipTest("this file system does not keep a space at the end of a name")
        if not os.path.isdir(folder) or os.path.isdir(folder.rstrip()):
            self.skipTest("this file system does not keep a space at the end of a name")
        control = settings.SettingsControl(StubApp())
        with mock.patch.object(settings.artifact_list, "load_artifacts") as load, \
                mock.patch.object(settings.messagebox, "showerror") as showerror:
            control.apply_custom(folder)
            control.loading.join()
        showerror.assert_not_called()
        load.assert_called_once_with(folder, False)

    def test_spaces_only_stand_for_no_folder(self):
        control = settings.SettingsControl(StubApp())
        with mock.patch.object(settings.artifact_list, "load_artifacts") as load:
            control.apply_custom("   ")
            control.loading.join()
        load.assert_called_once_with("", False)


if __name__ == "__main__":
    unittest.main()
