"""
A custom artifacts folder (--custom_artifacts_path, --custom_artifacts_recursive and the window's
Settings): which files are loaded, each once, which repeated keys are refused, that nothing
outside the folder is reached, and the window's and the command line's loading surviving a module
that calls sys.exit().
"""

import os
import io
import ast
import json
import py_compile
import shutil
import site
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from leapp_functions.app import artifact_list
from leapp_functions.app.gui import settings
from leapp_functions.app.gui.app_state import AppState
from leapp_functions.app.gui import run
from leapp_functions.app.gui import review
from scripts import plugin_loader
from scripts.text_labels import quoted_text, single_line_text

REPO = Path(__file__).resolve().parents[3]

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


class CustomArtifactsLoaderTest(unittest.TestCase):
    """ CustomArtifactsLoader and custom_artifact_folders, over a small built-in folder. """

    def setUp(self):
        # System temp paths can contain aliases (for example macOS /var/folders).
        # Canonicalize the fixture root before creating deliberate links below it.
        self.root = str(Path(tempfile.mkdtemp()).resolve())
        self.addCleanup(shutil.rmtree, self.root, True)
        self.custom = os.path.join(self.root, "custom")
        self.built_in = os.path.join(self.root, "built_in")
        write_module(self.built_in, "builtin.py", "builtInKey")
        patcher = mock.patch.object(plugin_loader, "PLUGINPATH", Path(self.built_in))
        patcher.start()
        self.addCleanup(patcher.stop)

    def custom_files(self, recursive=False):
        """ What the loader records of the custom folder. """
        return artifact_list.CustomArtifactsLoader(self.custom, recursive).custom

    def test_flat_reads_the_folder_only(self):
        write_module(self.custom, "top.py", "customTop")
        write_module(os.path.join(self.custom, "sub"), "nested.py", "customNested")
        self.assertEqual(self.custom_files(), {"customTop": "top.py"})

    def test_recursive_reads_the_folders_under_it(self):
        write_module(self.custom, "top.py", "customTop")
        write_module(os.path.join(self.custom, "sub", "a"), "nested.py", "customNested")
        write_module(os.path.join(self.custom, ".hidden"), "hidden.py", "customHidden")
        write_module(os.path.join(self.custom, "__pycache__"), "cached.py", "customCached")
        self.assertEqual(self.custom_files(recursive=True),
                         {"customTop": "top.py", "customNested": "sub/a/nested.py"})

    def test_python_named_directories_are_traversed_not_imported(self):
        # A reserved module basename must not make a directory fail validation either.
        write_module(os.path.join(self.custom, "builtin.py"), "nested.py", "customNested")
        write_module(os.path.join(self.custom, "archive.py"), "other.py", "customOther")
        self.assertEqual(self.custom_files(), {})
        self.assertEqual(self.custom_files(recursive=True),
                         {"customNested": "builtin.py/nested.py",
                          "customOther": "archive.py/other.py"})

    def test_a_key_repeated_in_one_folder_is_refused(self):
        # refused by the shared PluginLoader itself, for files of the same folder
        write_module(self.custom, "a.py", "customSame")
        write_module(self.custom, "b.py", "customSame")
        with self.assertRaises(artifact_list.CustomArtifactError):
            self.custom_files()

    def test_a_key_repeated_across_subfolders_is_refused(self):
        # Refuse the collision before registering the second definition.
        write_module(os.path.join(self.custom, "one"), "a.py", "customSame")
        write_module(os.path.join(self.custom, "two"), "b.py", "customSame")
        with self.assertRaises(artifact_list.CustomArtifactError) as raised:
            self.custom_files(recursive=True)
        self.assertIn("one/a.py", str(raised.exception))
        self.assertIn("two/b.py", str(raised.exception))

    def test_custom_keys_cannot_override_built_in_keys(self):
        for recursive in (False, True):
            folder = os.path.join(self.custom, "sub") if recursive else self.custom
            write_module(folder, "override.py", "builtInKey")
            with self.subTest(recursive=recursive), self.assertRaises(artifact_list.CustomArtifactError) as raised:
                artifact_list.load_artifacts(self.custom, recursive)
            self.assertIn("builtInKey", str(raised.exception))
            self.assertIn("builtin.py", str(raised.exception))
            self.assertIn("override.py", str(raised.exception))

    def test_module_filename_collision_is_refused_before_import(self):
        folder = os.path.join(self.custom, "sub")
        write_module(folder, "BUILTIN.py", "differentKey")
        with open(os.path.join(folder, "BUILTIN.py"), "a", encoding="utf8") as module:
            module.write("\nraise RuntimeError('must not import')\n")
        with self.assertRaises(artifact_list.CustomArtifactError) as raised:
            self.custom_files(recursive=True)
        self.assertIn("BUILTIN.py", str(raised.exception))
        self.assertIn("builtin.py", str(raised.exception))

    def test_display_name_cannot_impersonate_built_in_artifact(self):
        write_module(self.custom, "other.py", "differentKey")
        path = Path(self.custom, "other.py")
        path.write_text(path.read_text(encoding="utf8").replace(
            'differentKey title', 'builtInKey title'), encoding="utf8")
        with self.assertRaisesRegex(artifact_list.CustomArtifactError, "Duplicate artifact name"):
            self.custom_files()

    def test_shared_loader_does_not_replace_registered_artifacts(self):
        write_module(self.custom, "mixed.py", "builtInKey")
        loader = plugin_loader.PluginLoader([Path(self.built_in)])
        original = loader["builtInKey"]
        with self.assertRaises(KeyError):
            loader._load_plugins(Path(self.custom))  # pylint: disable=protected-access
        self.assertIs(loader["builtInKey"], original)

    def test_legacy_artifact_cannot_override_a_built_in_key(self):
        os.makedirs(self.custom)
        Path(self.custom, "legacy.py").write_text(
            "def run_it(*args):\n    return (), [], ''\n"
            "__artifacts__ = {'builtInKey': ('Test', ('*/nothing',), run_it)}\n",
            encoding="utf8")
        with self.assertRaisesRegex(artifact_list.CustomArtifactError, "Duplicate artifact key 'builtInKey'"):
            self.custom_files()

    def test_metadata_format_selection_and_empty_declarations(self):
        module = SimpleNamespace(__artifacts_v2__={}, __artifacts__={'unused': ()})
        self.assertEqual(plugin_loader.artifact_definitions(module), ({}, 2))
        artifact_list.validate_custom_module(module)
        for definitions in ([], '', 0, {'bad': None}, {'': {}},
                            {'bad': {'name': 'title', 'category': 'Test', 'paths': []}}):
            with self.subTest(definitions=definitions), self.assertRaises(ValueError):
                artifact_list.validate_custom_module(SimpleNamespace(__artifacts_v2__=definitions))

    def test_helper_and_decorated_modules_remain_supported(self):
        write_module(self.custom, 'decorated.py', 'customDecorated')
        path = Path(self.custom, 'decorated.py')
        path.write_text(path.read_text(encoding='utf8') +
                        '\ncustomDecorated = run_it\ncustomDecorated.__wrapped__ = run_it\n'
                        "del __artifacts_v2__['customDecorated']['function']\n"
                        "def __dir__():\n    raise AssertionError('must not enumerate module globals')\n",
                        encoding='utf8')
        Path(self.custom, 'helper.py').write_text('CONSTANT = 42\n', encoding='utf8')
        self.assertEqual(self.custom_files(), {'customDecorated': 'decorated.py'})
        self.assertIn('customDecorated', plugin_loader.PluginLoader([Path(self.custom)]))

    def test_synthetic_decorated_key_cannot_override_the_declared_function(self):
        write_module(self.custom, 'hook.py', 'hookedKey')
        path = Path(self.custom, 'hook.py')
        path.write_text(path.read_text(encoding='utf8') +
                        "\nlookups = []\n"
                        "def synthetic(*_args):\n    return 'wrong callable'\n"
                        "synthetic.__wrapped__ = synthetic\n"
                        "def __getattr__(name):\n"
                        "    if name == 'hookedKey':\n"
                        "        lookups.append(name)\n        return synthetic\n"
                        "    raise AttributeError(name)\n", encoding='utf8')
        for custom_loader in (False, True):
            with self.subTest(custom_loader=custom_loader):
                loaded = artifact_list.CustomArtifactsLoader(self.custom) if custom_loader else \
                    plugin_loader.PluginLoader([Path(self.custom)])
                function = loaded['hookedKey'].method
                self.assertEqual(function(), ((), [], ''))
                self.assertEqual(function.__globals__['lookups'], [])

    def test_synthetic_key_cannot_mask_a_missing_or_empty_declared_function(self):
        for index, function_name in enumerate(('missing', '')):
            folder = Path(self.custom, str(index))
            write_module(folder, 'hook.py', 'hookedKey')
            path = folder / 'hook.py'
            path.write_text(path.read_text(encoding='utf8').replace(
                '"function": "run_it"', f'"function": {function_name!r}') +
                "\ndef synthetic(*_args):\n    return 'wrong callable'\n"
                "synthetic.__wrapped__ = synthetic\n"
                "def __getattr__(name):\n"
                "    if name in ('hookedKey', ''):\n        return synthetic\n"
                "    raise AttributeError(name)\n", encoding='utf8')
            with self.subTest(function=function_name), \
                    self.assertRaisesRegex(artifact_list.CustomArtifactError, 'no callable artifact function'):
                artifact_list.CustomArtifactsLoader(str(folder))

    def test_explicitly_declared_dynamic_function_remains_supported(self):
        write_module(self.custom, 'hook.py', 'hookedKey')
        path = Path(self.custom, 'hook.py')
        path.write_text(path.read_text(encoding='utf8').replace(
            '"function": "run_it"', '"function": "dynamic_run"') +
            "\ndef synthetic(*_args):\n    return 'wrong callable'\n"
            "synthetic.__wrapped__ = synthetic\n"
            "def __getattr__(name):\n"
            "    if name == 'hookedKey':\n        return synthetic\n"
            "    if name == 'dynamic_run':\n        return run_it\n"
            "    raise AttributeError(name)\n", encoding='utf8')
        loaded = artifact_list.CustomArtifactsLoader(self.custom)
        self.assertEqual(loaded['hookedKey'].method(), ((), [], ''))

    def test_registration_reuses_the_callable_checked_by_validation(self):
        write_module(self.custom, 'dynamic.py', 'hookedKey')
        path = Path(self.custom, 'dynamic.py')
        path.write_text(path.read_text(encoding='utf8').replace(
            '"function": "run_it"', '"function": "dynamic_run"') +
            "\nlookups = []\n"
            "def __getattr__(name):\n"
            "    if name == 'dynamic_run':\n"
            "        lookups.append(name)\n"
            "        return run_it if len(lookups) == 1 else None\n"
            "    raise AttributeError(name)\n", encoding='utf8')
        loaded = artifact_list.CustomArtifactsLoader(self.custom)
        function = loaded['hookedKey'].method
        self.assertEqual(function(), ((), [], ''))
        self.assertEqual(function.__globals__['lookups'], ['dynamic_run'])

    def test_registration_reuses_declarations_and_version_from_first_read(self):
        later = {
            'none': 'None',
            'empty': '{}',
            'new_key': "{'newKey': dict(first_definitions['wanted'], name='New title')}",
            'legacy_fallback': 'None',
        }
        for case, expression in later.items():
            folder = Path(self.custom, case)
            write_module(folder, 'dynamic.py', 'wanted')
            path = folder / 'dynamic.py'
            text = path.read_text(encoding='utf8').replace('__artifacts_v2__', 'first_definitions')
            text += ("\nreads = []\n"
                     "def __getattr__(name):\n"
                     "    if name == '__artifacts_v2__':\n"
                     "        reads.append(name)\n"
                     f"        return first_definitions if len(reads) == 1 else {expression}\n")
            if case == 'legacy_fallback':
                text += ("    if name == '__artifacts__':\n"
                         "        reads.append(name)\n"
                         "        return {'legacyKey': ('Legacy', ('*/other',), run_it)}\n")
            text += "    raise AttributeError(name)\n"
            path.write_text(text, encoding='utf8')
            with self.subTest(case=case):
                loaded = artifact_list.CustomArtifactsLoader(str(folder))
                self.assertEqual(loaded.custom, {'wanted': 'dynamic.py'})
                self.assertEqual(loaded['wanted'].artifact_info['name'], 'wanted title')
                self.assertEqual(loaded['wanted'].method.__globals__['reads'], ['__artifacts_v2__'])

    def test_dynamic_legacy_fallback_keeps_the_validated_format(self):
        os.makedirs(self.custom)
        path = Path(self.custom, 'dynamic.py')
        path.write_text("def run_it(*_args):\n    return 'legacy'\n"
                        "legacy_definitions = {'legacyKey': ('Legacy', ['*/original'], run_it)}\n"
                        "reads = []\n"
                        "def __getattr__(name):\n"
                        "    if name == '__artifacts_v2__':\n"
                        "        if '__artifacts__' in reads:\n            return {}\n"
                        "        reads.append(name)\n        return None\n"
                        "    if name == '__artifacts__':\n"
                        "        reads.append(name)\n        return legacy_definitions\n"
                        "    raise AttributeError(name)\n", encoding='utf8')
        loaded = artifact_list.CustomArtifactsLoader(self.custom)
        self.assertEqual(loaded.custom, {'legacyKey': 'dynamic.py'})
        self.assertEqual(loaded['legacyKey'].method(), 'legacy')
        self.assertEqual(loaded['legacyKey'].search, ['*/original'])
        self.assertEqual(loaded['legacyKey'].method.__globals__['reads'],
                         ['__artifacts_v2__', '__artifacts__'])

    def test_null_declaration_is_not_probed_again_to_classify_it(self):
        write_module(self.custom, 'valid.py', 'validCompanion')
        path = Path(self.custom, 'dynamic.py')
        path.write_text("reads = 0\n"
                        "def __getattr__(name):\n"
                        "    global reads\n"
                        "    if name == '__artifacts_v2__':\n"
                        "        reads += 1\n"
                        "        if reads == 1:\n            return None\n"
                        "    raise AttributeError(name)\n", encoding='utf8')
        with self.assertRaisesRegex(artifact_list.CustomArtifactError, 'not None'):
            artifact_list.CustomArtifactsLoader(self.custom)

    def test_function_hook_cannot_mutate_the_validated_metadata_snapshot(self):
        write_module(self.custom, 'dynamic.py', 'wanted')
        path = Path(self.custom, 'dynamic.py')
        text = path.read_text(encoding='utf8').replace('"function": "run_it"', '"function": "dynamic_run"')
        text = text.replace('("*/nothing/here.db",)', '["*/nothing/here.db"]')
        text += ("\ndef __getattr__(name):\n"
                 "    if name == 'dynamic_run':\n"
                 "        __artifacts_v2__['wanted']['name'] = 'Changed title'\n"
                 "        __artifacts_v2__['wanted']['category'] = None\n"
                 "        __artifacts_v2__['wanted']['paths'][0] = '*/changed'\n"
                 "        __artifacts_v2__['unexpected'] = dict(__artifacts_v2__['wanted'])\n"
                 "        return run_it\n"
                 "    raise AttributeError(name)\n")
        path.write_text(text, encoding='utf8')
        loaded = artifact_list.CustomArtifactsLoader(self.custom)
        self.assertEqual(loaded.custom, {'wanted': 'dynamic.py'})
        self.assertEqual(loaded['wanted'].category, 'Test custom')
        self.assertEqual(loaded['wanted'].search, ['*/nothing/here.db'])
        self.assertEqual(loaded['wanted'].artifact_info['name'], 'wanted title')

    def test_built_in_missing_function_is_skipped_before_duplicate_check(self):
        loader = plugin_loader.PluginLoader([Path(self.built_in)])
        original = loader['builtInKey']
        info = dict(original.artifact_info)
        write_module(self.custom, 'missing.py', 'builtInKey')
        path = Path(self.custom, 'missing.py')
        path.write_text(path.read_text(encoding='utf8').replace(
            '"function": "run_it"', '"function": "missing_function"'), encoding='utf8')
        with mock.patch.object(sys, 'stdout', new_callable=io.StringIO) as stdout:
            added = loader._load_plugins(Path(self.custom))  # pylint: disable=protected-access
        self.assertEqual(added, [])
        self.assertIn('No matching function', stdout.getvalue())
        self.assertIs(loader['builtInKey'], original)
        self.assertEqual(original.method.artifact_info, info)

    def test_custom_callable_metadata_failures_identify_source_and_key(self):
        write_module(self.custom, 'metadata.py', 'metadataKey')
        path = Path(self.custom, 'metadata.py')
        failures = [('run_it = len\n', AttributeError),
                    ('class Entry:\n    __slots__ = ()\n'
                     '    def __call__(self): pass\nrun_it = Entry()\n', AttributeError)]
        for error in (AttributeError, TypeError, RuntimeError, SystemExit):
            for hook in ('__setattr__(self, name, value)', '__bool__(self)'):
                failures.append(('class Entry:\n    def __call__(self): pass\n'
                                 f'    def {hook}: raise {error.__name__}(17)\n'
                                 'run_it = Entry()\n', error))
        for source, error in failures:
            path.write_text(MODULE.format(key='metadataKey') + source, encoding='utf8')
            with self.subTest(source=source), self.assertRaises(artifact_list.CustomArtifactError) as raised:
                artifact_list.CustomArtifactsLoader(self.custom)
            self.assertIn(str(path), str(raised.exception))
            self.assertIn('metadataKey', str(raised.exception))
            self.assertIsInstance(raised.exception.__cause__, error)

    def test_built_in_callable_metadata_failures_propagate_unchanged(self):
        path = Path(self.built_in, 'builtin.py')
        Path(self.custom).mkdir()
        failures = [('run_it = len\n', AttributeError),
                    ('class Entry:\n    def __call__(self): pass\n'
                     '    def __setattr__(self, name, value): raise SystemExit(17)\n'
                     'run_it = Entry()\n', SystemExit)]
        for source, error in failures:
            path.write_text(MODULE.format(key='builtInKey') + source, encoding='utf8')
            for custom in ('', self.custom):
                with self.subTest(error=error, custom=custom), self.assertRaises(error) as raised:
                    artifact_list.CustomArtifactsLoader(custom)
                self.assertNotIsInstance(raised.exception, artifact_list.CustomArtifactError)

    def test_valid_duplicate_is_rejected_before_metadata_attachment(self):
        loader = plugin_loader.PluginLoader([Path(self.built_in)])
        original = loader['builtInKey']
        info = dict(original.artifact_info)
        write_module(self.custom, 'duplicate.py', 'builtInKey')
        for key, title in (('builtInKey', 'Changed title'), ('otherKey', info['name'])):
            definition = dict(info, name=title, function='shared_function')
            module = SimpleNamespace(__artifacts_v2__={key: definition}, shared_function=original.method)
            with self.subTest(key=key), mock.patch.object(loader, '_load_module', return_value=module):
                with self.assertRaises(KeyError):
                    loader._load_plugins(Path(self.custom))  # pylint: disable=protected-access
            self.assertEqual(original.method.artifact_info, info)
            self.assertIs(loader['builtInKey'], original)

    def test_actual_decorated_attribute_keeps_precedence_over_declared_function(self):
        write_module(self.custom, 'real.py', 'realKey')
        path = Path(self.custom, 'real.py')
        path.write_text(path.read_text(encoding='utf8') +
                        "\ndef realKey(*_args):\n    return 'decorated callable'\n"
                        "realKey.__wrapped__ = run_it\n", encoding='utf8')
        loaded = artifact_list.CustomArtifactsLoader(self.custom)
        self.assertEqual(loaded['realKey'].method(), 'decorated callable')

    def test_undecorated_key_attribute_does_not_override_declared_function(self):
        write_module(self.custom, 'real.py', 'realKey')
        path = Path(self.custom, 'real.py')
        path.write_text(path.read_text(encoding='utf8') +
                        "\ndef realKey(*_args):\n    return 'wrong callable'\n", encoding='utf8')
        loaded = artifact_list.CustomArtifactsLoader(self.custom)
        self.assertEqual(loaded['realKey'].method(), ((), [], ''))

    def test_explicit_null_declarations_reject_a_folder_with_other_valid_modules(self):
        declarations = ('__artifacts_v2__ = None', '__artifacts__ = None',
                        '__artifacts_v2__ = None\n__artifacts__ = None')
        for index, declaration in enumerate(declarations):
            folder = Path(self.custom, str(index))
            write_module(folder, 'valid.py', 'validCompanion')
            path = folder / 'null.py'
            path.write_text(declaration + '\n', encoding='utf8')
            with self.subTest(declaration=declaration), \
                    self.assertRaises(artifact_list.CustomArtifactError) as raised:
                artifact_list.load_artifacts(str(folder))
            self.assertIn(str(path), str(raised.exception))
            self.assertIn('not None', str(raised.exception))

    def test_null_declarations_can_use_a_valid_fallback(self):
        for index, declarations in enumerate((
                "__artifacts_v2__ = None\n__artifacts__ = {'fallback': ('Test', ('*/nothing',), run_it)}\n",
                MODULE.format(key='fallback') + '\n__artifacts__ = None\n',
                '__artifacts_v2__ = None\n__artifacts__ = {}\n')):
            folder = Path(self.custom, str(index))
            folder.mkdir(parents=True)
            path = folder / 'fallback.py'
            path.write_text('def run_it(*_args):\n    return None\n' + declarations, encoding='utf8')
            with self.subTest(index=index):
                loaded = artifact_list.load_artifacts(str(folder))
                self.assertEqual(set(loaded.custom), set() if index == 2 else {'fallback'})

    def test_relative_root_is_captured_for_logging_before_cwd_changes(self):
        write_module(self.custom, 'relative.py', 'customRelative')
        expected_root = str(Path(self.custom).resolve())
        elsewhere = Path(self.root, 'elsewhere')
        elsewhere.mkdir()
        original_cwd = os.getcwd()
        try:
            os.chdir(self.root)
            loaded = artifact_list.load_artifacts('custom')
            self.assertEqual(loaded.custom_path, 'custom')
            os.chdir(elsewhere)
            custom = artifact_list.custom_for_run(loaded)
            self.assertEqual(custom, (expected_root, {'customRelative': 'relative.py'}, False))
            self.assertEqual(review.custom_text(loaded),
                             f'{quoted_text(expected_root)}\n1 custom artifact, 1 selected')
            active = artifact_list.load_artifacts()
            artifact_list.replace_artifacts(active, loaded)
            self.assertEqual(artifact_list.custom_for_run(active), custom)
            artifact_list.replace_artifacts(active, artifact_list.load_artifacts())
            self.assertIsNone(artifact_list.custom_for_run(active))
        finally:
            os.chdir(original_cwd)

    def test_import_namespace_distinguishes_same_named_directories(self):
        folder_a = Path(self.root, "one", "artifacts")
        folder_b = Path(self.root, "two", "artifacts")
        write_module(folder_a, "same.py", "keyA")
        write_module(folder_b, "same.py", "keyB")
        first = plugin_loader.PluginLoader.load_module_lazy(folder_a / "same.py")
        second = plugin_loader.PluginLoader.load_module_lazy(folder_b / "same.py")
        self.assertNotEqual(first.__name__, second.__name__)

    @unittest.skipUnless(os.name == "posix", "surrogate-escaped filesystem paths require POSIX")
    def test_import_from_directory_with_non_utf8_bytes(self):
        folder = os.fsdecode(os.fsencode(self.custom) + b'/non_utf8_\xff')
        write_module(folder, "custom.py", "customBytes")
        loaded = artifact_list.CustomArtifactsLoader(folder)
        self.assertEqual(loaded.custom, {"customBytes": "custom.py"})
        self.assertEqual(loaded["customBytes"].method(), ((), [], ""))

    def test_each_custom_module_is_imported_once(self):
        counter = os.path.join(self.root, "imports.txt")
        write_module(self.custom, "counted.py", "customCounted")
        with open(os.path.join(self.custom, "counted.py"), "a", encoding="utf8") as module:
            module.write(f"\nwith open({counter!r}, 'a', encoding='utf8') as seen:\n"
                         "    seen.write('imported\\n')\n")
        loaded = artifact_list.load_artifacts(self.custom, recursive=True)
        self.assertEqual(loaded.custom, {"customCounted": "counted.py"})
        self.assertEqual(Path(counter).read_text(encoding="utf8"), "imported\n")

    def test_shared_registration_returns_only_current_directory_keys(self):
        loader = plugin_loader.PluginLoader([Path(self.built_in)])
        empty = Path(self.root, 'empty')
        empty.mkdir()
        self.assertEqual(loader._load_plugins(empty), [])  # pylint: disable=protected-access
        write_module(self.custom, 'multiple.py', 'firstKey')
        path = Path(self.custom, 'multiple.py')
        path.write_text(path.read_text(encoding='utf8') +
                        "\n__artifacts_v2__['secondKey'] = dict(__artifacts_v2__['firstKey'], name='Second title')\n",
                        encoding='utf8')
        Path(self.custom, 'helper.py').write_text('CONSTANT = 1\n', encoding='utf8')
        added = loader._load_plugins(Path(self.custom))  # pylint: disable=protected-access
        self.assertEqual(set(added), {'firstKey', 'secondKey'})
        self.assertEqual(len(added), 2)
        self.assertIn('builtInKey', loader)

    def test_recursive_registration_never_scans_previously_registered_artifacts(self):
        class NoRegistryScan(dict):
            """ Fail on whole-registry work while permitting constant-time key operations. """

            def __iter__(self):
                raise AssertionError('must not iterate a global registry while loading')

            def keys(self):
                raise AssertionError('must not copy a global registry while loading')

            def items(self):
                raise AssertionError('must not scan a global registry while loading')

            def values(self):
                raise AssertionError('must not scan a global registry while loading')

            def copy(self):
                raise AssertionError('must not copy a global registry while loading')

        expected = {}
        for index in range(30):
            folder = Path(self.custom, f'module_{index}')
            key = f'custom{index}'
            write_module(folder, 'module.py', key)
            expected[key] = f'module_{index}/module.py'
            Path(self.custom, f'empty_{index}').mkdir()
        helper = Path(self.custom, 'helper')
        helper.mkdir()
        (helper / 'helper.py').write_text('CONSTANT = 1\n', encoding='utf8')
        original_load = plugin_loader.PluginLoader._load_plugins  # pylint: disable=protected-access
        registered = {}

        def guarded_registration(loader, folder):
            added = original_load(loader, folder)
            registered[folder] = added
            if folder == Path(self.built_in):
                for field in ('_plugins', '_plugin_sources', '_plugin_file_paths', '_artifact_names',
                              '_module_sources', '_validated_modules'):
                    setattr(loader, field, NoRegistryScan(getattr(loader, field)))
            return added

        with mock.patch.object(plugin_loader.PluginLoader, '_load_plugins', guarded_registration):
            loaded = artifact_list.CustomArtifactsLoader(self.custom, recursive=True)
        self.assertEqual(loaded.custom, expected)
        self.assertEqual(len(loaded), 31)
        self.assertEqual(sum(len(keys) for folder, keys in registered.items()
                             if folder != Path(self.built_in)), 30)
        self.assertEqual(registered[helper], [])
        for index in range(30):
            self.assertEqual(registered[Path(self.custom, f'empty_{index}')], [])

    def test_imports_reuse_validated_snapshots_and_rescan_on_next_apply(self):
        write_module(self.custom, 'good.py', 'goodKey')
        original_load = plugin_loader.PluginLoader._load_plugins  # pylint: disable=protected-access

        def add_after_validation(loader, folder):
            if folder == Path(self.built_in):
                write_module(self.custom, 'later.py', 'laterKey')
            return original_load(loader, folder)

        with mock.patch.object(plugin_loader.PluginLoader, '_load_plugins', add_after_validation), \
                mock.patch.object(plugin_loader, 'plugin_files', wraps=plugin_loader.plugin_files) as scan:
            loaded = artifact_list.CustomArtifactsLoader(self.custom)
        self.assertEqual(loaded.custom, {'goodKey': 'good.py'})
        self.assertEqual(scan.call_count, 2)  # one built-in scan and one custom scan
        self.assertEqual(self.custom_files(), {'goodKey': 'good.py', 'laterKey': 'later.py'})

    def test_reserved_file_added_after_validation_is_not_imported(self):
        write_module(self.custom, 'good.py', 'goodKey')
        marker = Path(self.root, 'reserved-imported.txt')
        original_load = plugin_loader.PluginLoader._load_plugins  # pylint: disable=protected-access

        def add_reserved(loader, folder):
            if folder == Path(self.built_in):
                write_module(self.custom, 'builtin.py', 'uniqueKey')
                path = Path(self.custom, 'builtin.py')
                path.write_text(path.read_text(encoding='utf8') +
                                f"\nopen({str(marker)!r}, 'w').close()\n", encoding='utf8')
            return original_load(loader, folder)

        with mock.patch.object(plugin_loader.PluginLoader, '_load_plugins', add_reserved):
            self.assertEqual(self.custom_files(), {'goodKey': 'good.py'})
        self.assertFalse(marker.exists())
        with self.assertRaisesRegex(artifact_list.CustomArtifactError, 'conflicts with built-in'):
            self.custom_files()

    def test_builtin_reservations_and_imports_use_the_same_snapshot(self):
        write_module(self.custom, 'later_builtin.py', 'customKey')
        original_load = plugin_loader.PluginLoader._load_plugins  # pylint: disable=protected-access

        def add_builtin(loader, folder):
            if folder == Path(self.built_in):
                write_module(self.built_in, 'later_builtin.py', 'lateBuiltin')
            return original_load(loader, folder)

        with mock.patch.object(plugin_loader.PluginLoader, '_load_plugins', add_builtin):
            loaded = artifact_list.CustomArtifactsLoader(self.custom)
        self.assertNotIn('lateBuiltin', loaded)
        self.assertEqual(loaded.custom, {'customKey': 'later_builtin.py'})
        with self.assertRaisesRegex(artifact_list.CustomArtifactError, 'conflicts with built-in'):
            self.custom_files()  # the next load considers the new built-in module

    def test_snapshot_file_removed_or_changed_to_directory_reports_a_load_error(self):
        original_load = plugin_loader.PluginLoader._load_plugins  # pylint: disable=protected-access
        for shape in ('missing', 'directory'):
            folder = Path(self.custom, shape)
            write_module(folder, 'good.py', 'goodKey')
            path = folder / 'good.py'

            def replace_file(loader, plugin_folder, source_path=path, source_shape=shape):
                if plugin_folder == Path(self.built_in):
                    source_path.unlink()
                    if source_shape == 'directory':
                        source_path.mkdir()
                return original_load(loader, plugin_folder)

            with self.subTest(shape=shape), \
                    mock.patch.object(plugin_loader.PluginLoader, '_load_plugins', replace_file), \
                    self.assertRaises(artifact_list.CustomArtifactError) as raised:
                artifact_list.CustomArtifactsLoader(str(folder))
            self.assertIn(str(path), str(raised.exception))

    def test_snapshot_file_changed_to_a_link_is_rejected_before_import(self):
        write_module(self.custom, 'good.py', 'goodKey')
        path = Path(self.custom, 'good.py')
        outside = Path(self.root, 'outside.py')
        marker = Path(self.root, 'outside-imported.txt')
        outside.write_text(f"open({str(marker)!r}, 'w').close()\n", encoding='utf8')
        original_load = plugin_loader.PluginLoader._load_plugins  # pylint: disable=protected-access

        def replace_file(loader, folder):
            if folder == Path(self.built_in):
                path.unlink()
                try:
                    path.symlink_to(outside)
                except (OSError, NotImplementedError):
                    self.skipTest('this system does not let the tests make a symbolic link')
            return original_load(loader, folder)

        with mock.patch.object(plugin_loader.PluginLoader, '_load_plugins', replace_file):
            with self.assertRaisesRegex(artifact_list.CustomArtifactError, 'no longer an unlinked file'):
                self.custom_files()
        self.assertFalse(marker.exists())

    def test_snapshot_parent_changed_to_a_link_is_rejected(self):
        write_module(self.custom, 'good.py', 'goodKey')
        original_load = plugin_loader.PluginLoader._load_plugins  # pylint: disable=protected-access
        original_link = plugin_loader.is_link
        changed = False

        def replace_parent(loader, folder):
            nonlocal changed
            if folder == Path(self.built_in):
                changed = True
            return original_load(loader, folder)

        def is_link(path):
            return changed and Path(path) == Path(self.custom) or original_link(path)

        with mock.patch.object(plugin_loader.PluginLoader, '_load_plugins', replace_parent), \
                mock.patch.object(plugin_loader, 'is_link', side_effect=is_link):
            with self.assertRaisesRegex(artifact_list.CustomArtifactError, 'must not be linked'):
                self.custom_files()

    @unittest.skipUnless(os.name == 'nt', 'uppercase module extensions are discovered on Windows')
    def test_actual_module_filename_is_preserved_in_metadata_and_log(self):
        import aleapp  # pylint: disable=import-outside-toplevel
        write_module(self.custom, 'Parser.PY', 'customUpper')
        loaded = artifact_list.load_artifacts(self.custom)
        self.assertEqual(loaded.custom, {'customUpper': 'Parser.PY'})
        self.assertEqual(loaded.custom_sources['customUpper'],
                         str(Path(self.custom, 'Parser.PY').resolve()))
        with mock.patch.object(aleapp, 'logfunc') as log:
            aleapp.log_custom_artifacts(artifact_list.custom_for_run(loaded), list(loaded.loader.plugins))
        self.assertIn('    "Parser.PY": "customUpper"', [call.args[0] for call in log.call_args_list])

    @unittest.skipUnless(os.name == 'nt', 'uppercase module extensions are discovered on Windows')
    def test_duplicate_diagnostics_preserve_both_actual_filenames(self):
        for duplicate_kind in ('key', 'title'):
            for recursive in (False, True):
                with self.subTest(kind=duplicate_kind, recursive=recursive):
                    folder = Path(self.custom, f'{duplicate_kind}_{recursive}')
                    first = folder / 'one' if recursive else folder
                    second = folder / 'two' if recursive else folder
                    write_module(first, 'AParser.PY', 'firstKey')
                    write_module(second, 'ZParser.PY', 'firstKey' if duplicate_kind == 'key' else 'secondKey')
                    if duplicate_kind == 'title':
                        path = second / 'ZParser.PY'
                        path.write_text(path.read_text(encoding='utf8').replace(
                            'secondKey title', 'firstKey title'), encoding='utf8')
                    with self.assertRaises(artifact_list.CustomArtifactError) as raised:
                        artifact_list.CustomArtifactsLoader(str(folder), recursive)
                    diagnostic = str(raised.exception)
                    self.assertIn((first / 'AParser.PY').as_posix(), diagnostic)
                    self.assertIn((second / 'ZParser.PY').as_posix(), diagnostic)

    @unittest.skipUnless(os.name == 'nt', 'uppercase module extensions are discovered on Windows')
    def test_built_in_uppercase_module_uses_normal_source_loading(self):
        write_module(self.built_in, 'BuiltinUpper.PY', 'builtinUpper')
        with mock.patch.object(plugin_loader.CurrentSourceLoader, 'get_code',
                               side_effect=AssertionError('built-ins must keep their normal loader')):
            loaded = plugin_loader.PluginLoader()
        self.assertIn('builtinUpper', loaded)
        self.assertEqual(loaded._plugin_file_paths['builtinUpper'].name, 'BuiltinUpper.PY')  # pylint: disable=protected-access

    def test_same_file_multiple_keys_keep_the_registered_source(self):
        write_module(self.custom, 'multiple.py', 'first')
        path = Path(self.custom, 'multiple.py')
        path.write_text(path.read_text(encoding='utf8') +
                        "\n__artifacts_v2__['second'] = dict(__artifacts_v2__['first'], name='Second title')\n",
                        encoding='utf8')
        loaded = artifact_list.CustomArtifactsLoader(self.custom)
        self.assertEqual(loaded.custom, {'first': 'multiple.py', 'second': 'multiple.py'})
        self.assertEqual(loaded.custom_sources,
                         {'first': str(path.resolve()), 'second': str(path.resolve())})

    def test_real_custom_reload_combines_profile_manual_changes_and_history(self):
        write_module(self.custom, 'wanted.py', 'wanted')
        write_module(self.custom, 'unrelated.py', 'unrelated')
        with mock.patch.object(artifact_list, 'modules_to_exclude', ['wanted']):
            active = artifact_list.load_artifacts()
            active.profile = artifact_list.Profile('case.alprofile', {'builtInKey'}, ['wanted'])
            active.selected.clear()  # manual change to the profile's existing selection
            loaded = artifact_list.load_artifacts(self.custom)
            artifact_list.replace_artifacts(active, loaded)
            self.assertEqual(active.selected, {'wanted'})
            self.assertIsNone(artifact_list.profile_for_report(active))
            active.selected.clear()
            active.selected.add('unrelated')  # choose against both profile defaults
            artifact_list.replace_artifacts(active, artifact_list.load_artifacts())
            artifact_list.replace_artifacts(active, artifact_list.load_artifacts(self.custom))
            self.assertEqual(active.selected, {'unrelated'})

    def test_reapply_uses_current_source_even_with_matching_cached_bytecode(self):
        write_module(self.custom, 'cached.py', 'customCached')
        path = Path(self.custom, 'cached.py')
        old = path.read_text(encoding='utf8').replace('return (), [], ""', 'return "old"')
        new = old.replace('return "old"', 'return "new"')
        path.write_text(old, encoding='utf8')
        py_compile.compile(str(path), doraise=True)
        stamp = path.stat()
        first = artifact_list.load_artifacts(self.custom)
        self.assertEqual(first.loader['customCached'].method(), 'old')
        path.write_text(new, encoding='utf8')
        os.utime(path, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        self.assertEqual(path.stat().st_size, stamp.st_size)
        second = artifact_list.load_artifacts(self.custom)
        self.assertEqual(second.loader['customCached'].method(), 'new')
        self.assertEqual(first.loader['customCached'].method(), 'old')

    def test_loaded_source_identity_is_not_changed_by_later_link(self):
        write_module(self.custom, 'original.py', 'shared')
        other = Path(self.root, 'other')
        write_module(other, 'other.py', 'shared')
        active = artifact_list.load_artifacts(self.custom)
        active.selected.discard('shared')
        original = Path(self.custom, 'original.py')
        frozen = str(original.resolve())
        original.unlink()
        try:
            original.symlink_to(other / 'other.py')
        except (OSError, NotImplementedError):
            self.skipTest('this system does not let the tests make a symbolic link')
        self.assertEqual(active.custom_sources['shared'], frozen)
        candidate = artifact_list.load_artifacts(str(other))
        artifact_list.replace_artifacts(active, candidate)
        self.assertIn('shared', active.selected)

    def test_built_in_folder_is_not_counted_as_custom(self):
        for folder in (self.built_in, os.path.join(self.built_in, "..", "built_in")):
            with self.subTest(folder=folder):
                loaded = artifact_list.CustomArtifactsLoader(folder)
                self.assertEqual(loaded.custom, {})
                self.assertEqual(len(loaded), 1)

    def test_recursive_custom_folder_excludes_built_in_directory(self):
        write_module(self.custom, "top.py", "customTop")
        loaded = artifact_list.CustomArtifactsLoader(self.root, recursive=True)
        self.assertEqual(loaded.custom, {"customTop": "custom/top.py"})
        self.assertEqual(len(loaded), 2)

    def test_a_folder_that_cannot_be_read_stops_the_loading(self):
        with self.assertRaises(OSError):
            artifact_list.custom_artifact_folders(os.path.join(self.root, "missing"), True)

    def test_flat_folder_enumeration_error_is_not_treated_as_empty(self):
        os.makedirs(self.custom)
        original_iterdir = Path.iterdir

        def iterdir(path):
            if path == Path(self.custom):
                raise PermissionError("custom folder cannot be listed")
            return original_iterdir(path)

        # Model glob suppressing the access error, as it can on supported Python versions.
        with mock.patch.object(Path, "iterdir", iterdir), \
                mock.patch.object(Path, "glob", return_value=iter(())):
            with self.assertRaisesRegex(artifact_list.CustomArtifactError, "cannot be listed") as raised:
                self.custom_files()
            self.assertIsInstance(raised.exception.__cause__, PermissionError)

    def test_linked_root_is_rejected_before_loading_modules(self):
        os.makedirs(self.custom)
        original = plugin_loader.is_link

        def is_link(path):
            return Path(path) == Path(self.custom) or original(path)

        with mock.patch.object(plugin_loader, "is_link", side_effect=is_link), \
                mock.patch.object(plugin_loader.PluginLoader, "load_module_lazy") as load:
            for recursive in (False, True):
                with self.subTest(recursive=recursive), self.assertRaisesRegex(artifact_list.CustomArtifactError, "linked") as raised:
                    self.custom_files(recursive)
                self.assertIn(str(Path(self.custom)), str(raised.exception))
            load.assert_not_called()

    @unittest.skipUnless(os.name == "nt", "directory junctions exist on Windows only")
    def test_junction_root_is_rejected(self):
        outside = os.path.join(self.root, "outside")
        write_module(outside, "outside.py", "customOutside")
        subprocess.run(["cmd", "/c", "mklink", "/J", self.custom, outside],
                       check=True, capture_output=True)
        for recursive in (False, True):
            with self.subTest(recursive=recursive), self.assertRaisesRegex(artifact_list.CustomArtifactError, "linked") as raised:
                self.custom_files(recursive)
            self.assertIn(str(Path(self.custom)), str(raised.exception))

    def test_linked_parent_is_rejected_before_loading_modules(self):
        nested = Path(self.custom, 'real_child')
        nested.mkdir(parents=True)
        original = plugin_loader.is_link

        def is_link(path):
            return Path(path) == Path(self.custom) or original(path)

        with mock.patch.object(plugin_loader, 'is_link', side_effect=is_link), \
                mock.patch.object(plugin_loader.PluginLoader, 'load_module_lazy') as load:
            for recursive in (False, True):
                with self.subTest(recursive=recursive), self.assertRaisesRegex(artifact_list.CustomArtifactError, 'linked') as raised:
                    artifact_list.CustomArtifactsLoader(str(nested), recursive)
                self.assertIn(str(Path(self.custom)), str(raised.exception))
            load.assert_not_called()

    @unittest.skipUnless(os.name == 'nt', 'directory junctions exist on Windows only')
    def test_junction_parent_with_real_child_is_rejected(self):
        outside = Path(self.root, 'outside', 'real_child')
        write_module(outside, 'outside.py', 'outsideKey')
        subprocess.run(['cmd', '/c', 'mklink', '/J', self.custom, str(outside.parent)],
                       check=True, capture_output=True)
        for recursive in (False, True):
            with self.subTest(recursive=recursive), self.assertRaisesRegex(artifact_list.CustomArtifactError, 'linked') as raised:
                artifact_list.CustomArtifactsLoader(str(Path(self.custom, 'real_child')), recursive)
            self.assertIn(str(Path(self.custom)), str(raised.exception))

    def test_built_in_link_discovery_is_preserved_with_and_without_custom_folder(self):
        builtin = Path(self.built_in, 'builtin.py')
        write_module(self.custom, 'extra.py', 'extraKey')
        original = plugin_loader.is_link

        def is_link(path):
            return Path(path) == builtin or original(path)

        # Model a linked built-in module on hosts without symlink privileges.
        with mock.patch.object(plugin_loader, 'is_link', side_effect=is_link):
            self.assertIn('builtInKey', plugin_loader.PluginLoader())
            self.assertIn('builtInKey', artifact_list.CustomArtifactsLoader())
            loaded = artifact_list.CustomArtifactsLoader(self.custom)
            self.assertIn('builtInKey', loaded)
            self.assertEqual(loaded.custom, {'extraKey': 'extra.py'})

    def test_a_link_to_a_folder_is_not_followed(self):
        outside = os.path.join(self.root, "outside")
        write_module(outside, "outside.py", "customOutside")
        write_module(self.custom, "top.py", "customTop")
        try:
            os.symlink(outside, os.path.join(self.custom, "link"), target_is_directory=True)
        except (OSError, NotImplementedError):
            self.skipTest("this system does not let the tests make a symbolic link")
        self.assertEqual(self.custom_files(recursive=True), {"customTop": "top.py"})

    def test_linked_module_is_not_imported_or_logged(self):
        outside = Path(self.root, "outside.py")
        marker = Path(self.root, "executed.txt")
        outside.write_text(MODULE.format(key="outsideKey") +
                           f"\nopen({str(marker)!r}, 'w').close()\n", encoding="utf8")
        write_module(self.custom, "top.py", "customTop")
        sub = Path(self.custom, "sub")
        sub.mkdir()
        try:
            # A reserved filename must be excluded from validation as well as importing.
            os.symlink(outside, Path(self.custom, "builtin.py"))
            os.symlink(outside, sub / "linked.py")
        except (OSError, NotImplementedError):
            self.skipTest("this system does not let the tests make a symbolic link")
        for recursive in (False, True):
            with self.subTest(recursive=recursive):
                self.assertEqual(self.custom_files(recursive), {"customTop": "top.py"})
        self.assertFalse(marker.exists())

    def test_reparse_module_files_are_excluded_from_validation_and_import(self):
        write_module(self.custom, "top.py", "customTop")
        linked = Path(self.custom, "builtin.py")
        linked.write_text("raise RuntimeError('must not execute')\n", encoding="utf8")
        original_lstat = os.lstat

        def file_attributes(path, *args, **kwargs):
            if Path(path) == linked:
                return SimpleNamespace(st_file_attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT)
            return original_lstat(path, *args, **kwargs)

        # Model a Windows reparse file even when symlink creation needs privileges.
        with mock.patch.object(os.path, "islink", return_value=False), \
                mock.patch.object(os, "lstat", side_effect=file_attributes):
            self.assertEqual(self.custom_files(), {"customTop": "top.py"})

    @unittest.skipUnless(os.name == "nt", "directory junctions exist on Windows only")
    def test_a_junction_is_not_followed(self):
        outside = os.path.join(self.root, "outside")
        write_module(outside, "outside.py", "customOutside")
        write_module(self.custom, "top.py", "customTop")
        subprocess.run(["cmd", "/c", "mklink", "/J", os.path.join(self.custom, "junction"), outside],
                       check=True, capture_output=True)
        self.assertEqual(self.custom_files(recursive=True), {"customTop": "top.py"})


class CommandLineTest(unittest.TestCase):
    """ aleapp.py's --custom_artifacts_path. """

    def test_relative_custom_folder_is_logged_as_captured_absolute_root(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            custom = root / 'custom'
            write_module(custom, 'root.py', 'customRoot')
            key = 'chosen\nFORGED\r\u2028key'
            (custom / 'control.py').write_text(
                "def run(*_args):\n    return None\n"
                f"__artifacts__ = {{{key!r}: ('Test', ('*/nothing',), run)}}\n", encoding='utf8')
            source = root / 'input'
            source.mkdir()
            home = root / 'home'
            home.mkdir()
            profile = root / 'case.alprofile'
            profile.write_text(json.dumps({'leapp': artifact_list.PROFILE_LEAPP, 'format_version': 1,
                                           'plugins': ['customRoot', key]}), encoding='utf8')
            env = dict(os.environ, HOME=str(home), APPDATA=str(home), XDG_CONFIG_HOME=str(home),
                       PYTHONUSERBASE=os.environ.get('PYTHONUSERBASE') or site.getuserbase())
            for recursive in (False, True):
                out = root / f'out_{recursive}'
                out.mkdir()
                command = [sys.executable, str(REPO / 'aleapp.py'), '-t', 'fs', '-i', str(source),
                           '-o', str(out), '-m', str(profile), '--custom_artifacts_path', 'custom']
                if recursive:
                    command.append('--custom_artifacts_recursive')
                with self.subTest(recursive=recursive):
                    ran = subprocess.run(command, cwd=root, env=env, stdin=subprocess.DEVNULL,
                                         capture_output=True, text=True, timeout=60, check=False)
                    self.assertEqual(ran.returncode, 0, ran.stderr)
                    self.assertIn(f'Custom artifacts folder: {quoted_text(custom)}', ran.stdout)
                    self.assertIn('"root.py": "customRoot"', ran.stdout)
                    label = single_line_text(key)
                    self.assertIn(f'"control.py": {quoted_text(key)}', ran.stdout)
                    records = ran.stdout.splitlines()
                    self.assertEqual(sum(label in line and 'artifact started at' in line for line in records), 1)
                    self.assertEqual(sum(label in line and 'artifact completed in' in line for line in records), 1)
                    self.assertFalse(any(line.startswith('FORGED') for line in records))

    def test_built_in_key_and_resource_errors_are_not_custom_argument_errors(self):
        import aleapp  # pylint: disable=import-outside-toplevel
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            custom = root / 'custom'
            custom.mkdir()
            for index, exception in enumerate((KeyError, FileNotFoundError)):
                builtin = root / f'builtin_{index}'
                builtin.mkdir()
                (builtin / 'helper.py').write_text(
                    f"raise {exception.__name__}('built-in fixture error')\n", encoding='utf8')
                for use_custom in (False, True):
                    argv = ['aleapp.py', '-t', 'fs', '-i', str(root), '-o', str(root)]
                    if use_custom:
                        argv += ['--custom_artifacts_path', str(custom)]
                    with self.subTest(error=exception.__name__, custom=use_custom), \
                            mock.patch.object(plugin_loader, 'PLUGINPATH', builtin), \
                            mock.patch.object(sys, 'argv', argv), \
                            mock.patch.object(sys, 'stderr', new_callable=io.StringIO) as stderr:
                        with self.assertRaisesRegex(exception, 'built-in fixture error'):
                            aleapp.main()
                        self.assertNotIn('--custom_artifacts_path:', stderr.getvalue())

    def test_custom_registration_error_is_an_argument_error(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            write_module(root, 'first.py', 'repeatedKey')
            write_module(root, 'second.py', 'repeatedKey')
            ran = subprocess.run([sys.executable, str(REPO / 'aleapp.py'), '-t', 'fs',
                                  '-i', str(root), '-o', str(root), '--custom_artifacts_path', str(root)],
                                 cwd=REPO, capture_output=True, text=True, check=False)
        self.assertEqual(ran.returncode, 2, ran.stderr)
        self.assertIn('--custom_artifacts_path:', ran.stderr)
        self.assertIn('first.py', ran.stderr)
        self.assertIn('second.py', ran.stderr)
        self.assertNotIn('Traceback', ran.stderr)

    def test_custom_callable_metadata_failures_are_argument_errors(self):
        failures = ('run_it = len\n',
                    'class Entry:\n    def __call__(self): pass\n'
                    '    def __setattr__(self, name, value): raise SystemExit(17)\n'
                    'run_it = Entry()\n')
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            path = root / 'metadata.py'
            for source in failures:
                path.write_text(MODULE.format(key='metadataKey') + source, encoding='utf8')
                with self.subTest(source=source):
                    ran = subprocess.run([sys.executable, str(REPO / 'aleapp.py'), '-t', 'fs',
                                          '-i', str(root), '-o', str(root),
                                          '--custom_artifacts_path', str(root)],
                                         cwd=REPO, capture_output=True, text=True, check=False)
                    self.assertEqual(ran.returncode, 2, ran.stderr)
                    self.assertIn('--custom_artifacts_path:', ran.stderr)
                    self.assertIn(str(path), ran.stderr)
                    self.assertIn('metadataKey', ran.stderr)
                    self.assertNotIn('Traceback', ran.stderr)

    def test_custom_discovery_error_is_an_argument_error(self):
        import aleapp  # pylint: disable=import-outside-toplevel
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            argv = ['aleapp.py', '-t', 'fs', '-i', str(root), '-o', str(root),
                    '--custom_artifacts_path', str(root)]
            with mock.patch.object(sys, 'argv', argv), \
                    mock.patch.object(artifact_list, 'custom_artifact_folders',
                                      side_effect=PermissionError('cannot discover custom folder')), \
                    mock.patch.object(sys, 'stderr', new_callable=io.StringIO) as stderr:
                with self.assertRaises(SystemExit) as exiting:
                    aleapp.main()
            self.assertEqual(exiting.exception.code, 2)
            self.assertIn('--custom_artifacts_path:', stderr.getvalue())
            self.assertIn('cannot discover custom folder', stderr.getvalue())

    def test_built_in_sys_exit_is_unchanged_with_custom_folder(self):
        import aleapp  # pylint: disable=import-outside-toplevel
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            builtin = root / 'built_in'
            custom = root / 'custom'
            builtin.mkdir()
            custom.mkdir()
            (builtin / 'exit_builtin.py').write_text('import sys\nsys.exit(9)\n', encoding='utf8')
            for use_custom in (False, True):
                argv = ['aleapp.py', '-t', 'fs', '-i', str(root), '-o', str(root)]
                if use_custom:
                    argv += ['--custom_artifacts_path', str(custom)]
                with self.subTest(custom=use_custom), \
                        mock.patch.object(plugin_loader, 'PLUGINPATH', builtin), \
                        mock.patch.object(sys, 'argv', argv), \
                        mock.patch.object(sys, 'stderr', new_callable=io.StringIO) as stderr:
                    with self.assertRaises(SystemExit) as exiting:
                        aleapp.main()
                    self.assertEqual(exiting.exception.code, 9)
                    self.assertNotIn('--custom_artifacts_path:', stderr.getvalue())

    def test_automatic_built_in_key_is_an_argument_error(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = str(Path(folder).resolve())
            write_module(folder, "override.py", "usagestatsVersion")
            ran = subprocess.run([sys.executable, str(REPO / "aleapp.py"), "-t", "fs",
                                  "-i", folder, "-o", folder, "--custom_artifacts_path", folder],
                                 cwd=REPO, capture_output=True, text=True, check=False)
        self.assertEqual(ran.returncode, 2, ran.stderr)
        self.assertIn("Duplicate artifact key 'usagestatsVersion'", ran.stderr)

    def test_broken_custom_modules_are_argument_errors_with_source_paths(self):
        failures = (
            "import missing_aleapp_custom_dependency\n",
            "def invalid syntax\n",
            MODULE.format(key="badFunction").replace('"function": "run_it"', '"function": "absent"'),
            MODULE.format(key="badCategory").replace('"category": "Test custom"', '"category": None'),
            "__artifacts__ = {'broken': ('Test', ('*/nothing',), None)}\n",
            '__artifacts_v2__ = None\n',
            '__artifacts__ = None\n',
        )
        with tempfile.TemporaryDirectory() as folder:
            folder = str(Path(folder).resolve())
            write_module(folder, 'valid.py', 'validCompanion')
            path = Path(folder, "broken.py")
            for content in failures:
                with self.subTest(content=content[:60]):
                    path.write_text(content, encoding="utf8")
                    ran = subprocess.run([sys.executable, str(REPO / "aleapp.py"), "-t", "fs",
                                          "-i", folder, "-o", folder,
                                          "--custom_artifacts_path", folder],
                                         cwd=REPO, capture_output=True, text=True, check=False)
                    self.assertEqual(ran.returncode, 2, ran.stderr)
                    self.assertIn(str(path), ran.stderr)
                    self.assertNotIn("Traceback", ran.stderr)

    def test_artifact_path_export_supports_custom_list_patterns(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = str(Path(folder).resolve())
            custom = Path(folder, 'custom')
            write_module(custom, 'listed.py', 'customListPatterns')
            path = custom / 'listed.py'
            path.write_text(path.read_text(encoding='utf8').replace(
                '("*/nothing/here.db",)', '["*/review_first.db", "*/review_second.db"]'),
                encoding='utf8')
            ran = subprocess.run([sys.executable, str(REPO / 'aleapp.py'), '--artifact_paths',
                                  '--custom_artifacts_path', str(custom)],
                                 cwd=folder, capture_output=True, text=True, check=False)
            self.assertEqual(ran.returncode, 0, ran.stderr)
            exported = Path(folder, 'path_list.txt').read_text(encoding='utf8').splitlines()
            self.assertIn('*/review_first.db', exported)
            self.assertIn('*/review_second.db', exported)

    def test_sys_exit_in_a_custom_module_is_an_argument_error(self):
        folder = str(Path(tempfile.mkdtemp()).resolve())
        self.addCleanup(shutil.rmtree, folder, True)
        Path(folder, "bad.py").write_text("import sys\nsys.exit(0)\n", encoding="utf8")
        ran = subprocess.run([sys.executable, str(REPO / "aleapp.py"), "-t", "fs", "-i", folder,
                              "-o", folder, "--custom_artifacts_path", folder],
                             cwd=REPO, capture_output=True, text=True, check=False)
        self.assertEqual(ran.returncode, 2, ran.stderr)
        self.assertIn("sys.exit(0)", ran.stderr)
        self.assertIn(str(Path(folder, "bad.py")), ran.stderr)

    def test_recursive_sys_exit_reports_the_nested_source(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = str(Path(folder).resolve())
            nested = Path(folder, 'nested')
            nested.mkdir()
            bad = nested / 'bad.py'
            bad.write_text('import sys\nsys.exit(7)\n', encoding='utf8')
            ran = subprocess.run([sys.executable, str(REPO / 'aleapp.py'), '-t', 'fs',
                                  '-i', folder, '-o', folder, '--custom_artifacts_path', folder,
                                  '--custom_artifacts_recursive'],
                                 cwd=REPO, capture_output=True, text=True, check=False)
        self.assertEqual(ran.returncode, 2, ran.stderr)
        self.assertIn(str(bad), ran.stderr)
        self.assertIn('sys.exit(7)', ran.stderr)
        self.assertNotIn('Traceback', ran.stderr)


class CustomArtifactsLogTest(unittest.TestCase):
    """ The log includes an automatic custom override and distinguishes selection. """

    def test_quoted_labels_round_trip_without_turning_data_into_syntax(self):
        for value in ('alpha (not selected)', 'a, b', 'quotes" and \\slashes',
                      'line\nnext', 'unicode\u202e', 'undecodable\udcff', 'tag\U000e0001'):
            with self.subTest(value=repr(value)):
                self.assertEqual(ast.literal_eval(quoted_text(value)), value)
                self.assertEqual(len(quoted_text(value).splitlines()), 1)

    def test_key_and_file_punctuation_cannot_impersonate_selection_status(self):
        import aleapp  # pylint: disable=import-outside-toplevel
        filename = 'file: "key", next.py'
        names = ('alpha', 'alpha (not selected)', 'a, b', 'say "yes"')
        custom = ('/root', dict.fromkeys(names, filename), False)
        selected = [SimpleNamespace(name=name) for name in names if name != 'alpha']
        with mock.patch.object(aleapp, 'logfunc') as log:
            aleapp.log_custom_artifacts(custom, selected)
        lines = [call.args[0] for call in log.call_args_list]
        self.assertIn('of which 3 will be run', lines[1])
        self.assertEqual(lines[2],
                         r'    "file: \"key\", next.py": "a, b", "alpha" (not selected), "alpha (not selected)", "say \"yes\""')

    def test_folder_names_cannot_impersonate_recursion_annotations(self):
        import aleapp  # pylint: disable=import-outside-toplevel
        with mock.patch.object(aleapp, 'logfunc') as log:
            aleapp.log_custom_artifacts(('/root (and the folders under it)', {}, False), [])
            first = log.call_args_list[0].args[0]
            log.reset_mock()
            aleapp.log_custom_artifacts(('/root', {}, True), [])
            second = log.call_args_list[0].args[0]
        self.assertNotEqual(first, second)
        artifacts = SimpleNamespace(custom_path='relative', custom={}, selected=set(), custom_recursive=False,
                                    loader=SimpleNamespace(custom_root='/root (recursive)'))
        first = review.custom_text(artifacts)
        artifacts.loader.custom_root = '/root'
        artifacts.custom_recursive = True
        self.assertNotEqual(first, review.custom_text(artifacts))

    def test_labels_escape_every_line_separator_and_preserve_distinctions(self):
        for separator in '\n\r\v\f\x1c\x1d\x1e\x85\u2028\u2029':
            with self.subTest(separator=repr(separator)):
                self.assertEqual(len(single_line_text('before' + separator + 'after').splitlines()), 1)
        self.assertEqual(single_line_text('line\nreturn\r tab\t'), r'line\nreturn\r tab\t')
        self.assertNotEqual(single_line_text('literal\\n'), single_line_text('literal\n'))
        self.assertEqual(single_line_text('terminal\x1b'), r'terminal\u001b')
        self.assertEqual(single_line_text('undecodable\udcff'), r'undecodable\udcff')
        self.assertEqual(single_line_text('direction\u202e'), r'direction\u202e')
        self.assertEqual(single_line_text('tag\U000e0001'), r'tag\U000e0001')
        self.assertEqual(single_line_text('café'), 'café')

    def test_custom_source_labels_cannot_create_extra_log_records(self):
        import aleapp  # pylint: disable=import-outside-toplevel
        key = 'chosen\nFORGED'
        source = 'module\r\nnext.py'
        custom = ('/root\nfolder', {key: source, 'literal\\n': source}, False)
        with mock.patch.object(aleapp, 'logfunc') as log:
            aleapp.log_custom_artifacts(custom, [SimpleNamespace(name=key)])
        lines = [call.args[0] for call in log.call_args_list]
        self.assertEqual(len(lines), 3)
        self.assertTrue(all(len(line.splitlines()) == 1 for line in lines))
        self.assertEqual(lines[0], r'  Custom artifacts folder: "/root\nfolder"')
        self.assertIn(r'"module\r\nnext.py": "chosen\nFORGED", "literal\\n" (not selected)', lines[2])
        self.assertIn('of which 1 will be run', lines[1])
        self.assertEqual(custom[1][key], source)  # escaping must not mutate source identities

    def test_review_uses_captured_root_and_keeps_source_labels_on_one_line(self):
        captured = Path('/captured\nsource')
        artifacts = SimpleNamespace(custom_path='relative', loader=SimpleNamespace(custom_root=captured),
                                    custom={'key': 'module.py'}, selected={'key'}, custom_recursive=True)
        text = review.custom_text(artifacts)
        self.assertEqual(text, f'{quoted_text(captured)} (recursive)\n1 custom artifact, 1 selected')
        self.assertEqual(len(text.splitlines()), 2)
        self.assertEqual(artifacts.custom_path, 'relative')

    def test_automatic_override_is_counted_and_labelled(self):
        import aleapp  # pylint: disable=import-outside-toplevel
        custom = ("custom", {"usagestatsVersion": "version.py", "chosen": "other.py",
                             "skipped": "other.py"}, False)
        with mock.patch.object(aleapp, "logfunc") as log:
            aleapp.log_custom_artifacts(custom, [SimpleNamespace(name="chosen")])
        lines = [call.args[0] for call in log.call_args_list]
        self.assertIn("  Custom artifacts identified: 3 in 2 file(s), of which 2 will be run", lines)
        self.assertIn('    "version.py": "usagestatsVersion" (automatic)', lines)
        self.assertIn('    "other.py": "chosen", "skipped" (not selected)', lines)


class StubApp:
    """ What SettingsControl needs of the main window, without Tk. """

    def __init__(self):
        self.app_state = SimpleNamespace(run_status="idle", artifacts_loading=False, artifacts=SimpleNamespace(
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

    def show_screen(self):
        """ No screen to build again. """

    def refresh_steps(self):
        """ No steps to show. """

    def pump(self):
        """ Run what was scheduled until nothing is left. """
        while self.pending:
            callback, args = self.pending.pop(0)
            callback(*args)


class SettingsLoadingTest(unittest.TestCase):
    """ SettingsControl's loading on a worker thread. """

    def setUp(self):
        self.root = str(Path(tempfile.mkdtemp()).resolve())
        self.addCleanup(shutil.rmtree, self.root, True)

    def relative_reload_folders(self):
        first = Path(self.root, 'first')
        second = Path(self.root, 'second')
        builtin = Path(self.root, 'built_in')
        write_module(builtin, 'builtin.py', 'builtInKey')
        write_module(first / 'custom', 'first.py', 'firstCustom')
        write_module(first / 'custom' / 'nested', 'nested.py', 'firstNested')
        write_module(second / 'custom', 'second.py', 'secondCustom')
        write_module(second / 'other', 'other.py', 'explicitOther')
        return first, second, builtin

    def test_relative_recursive_and_apply_reloads_keep_the_captured_source(self):
        first, second, builtin = self.relative_reload_folders()
        previous_cwd = os.getcwd()
        try:
            with mock.patch.object(plugin_loader, 'PLUGINPATH', builtin):
                app = StubApp()
                app.app_state.artifacts = artifact_list.load_artifacts()
                control = settings.SettingsControl(app)
                os.chdir(first)
                control.apply_custom('custom')
                control.loading.join()
                app.pump()
                os.chdir(second)
                for recursive in (True, False):
                    with self.subTest(recursive=recursive):
                        control.set_recursive(recursive)
                        control.loading.join()
                        app.pump()
                        active = app.app_state.artifacts
                        self.assertEqual(active.loader.custom_root, first / 'custom')
                        self.assertEqual(active.custom_path, 'custom')
                        self.assertEqual(active.custom_recursive, recursive)
                        self.assertEqual(set(active.custom), {'firstCustom', 'firstNested'}
                                         if recursive else {'firstCustom'})
                control.apply_custom('custom')  # the same Return/Apply entry is also a reload
                control.loading.join()
                app.pump()
                self.assertEqual(app.app_state.artifacts.loader.custom_root, first / 'custom')
                control.apply_custom('other')  # a genuinely new relative path uses current cwd
                control.loading.join()
                app.pump()
                self.assertEqual(app.app_state.artifacts.loader.custom_root, second / 'other')
                self.assertEqual(app.app_state.artifacts.custom_path, 'other')
        finally:
            os.chdir(previous_cwd)

    def test_initial_relative_apply_captures_cwd_before_starting_worker(self):
        first, second, builtin = self.relative_reload_folders()
        previous_cwd = os.getcwd()
        original_start = threading.Thread.start

        def change_cwd_then_start(worker):
            os.chdir(second)
            return original_start(worker)

        try:
            with mock.patch.object(plugin_loader, 'PLUGINPATH', builtin):
                app = StubApp()
                app.app_state.artifacts = artifact_list.load_artifacts()
                control = settings.SettingsControl(app)
                os.chdir(first)
                with mock.patch.object(threading.Thread, 'start', change_cwd_then_start):
                    control.apply_custom('custom')
                    control.loading.join()
                app.pump()
                self.assertEqual(app.app_state.artifacts.loader.custom_root, first / 'custom')
                self.assertEqual(app.app_state.artifacts.custom_path, 'custom')
                self.assertEqual(set(app.app_state.artifacts.custom), {'firstCustom'})
        finally:
            os.chdir(previous_cwd)

    def test_absolute_capture_keeps_link_components_for_validation(self):
        captured = Path(artifact_list.absolute_custom_path(os.path.join('alias', '..', 'custom')))
        self.assertTrue(captured.is_absolute())
        self.assertEqual(captured.parts[-3:], ('alias', '..', 'custom'))

    def test_initial_path_capture_error_is_reported_without_starting_worker(self):
        control = settings.SettingsControl(StubApp())
        with mock.patch.object(artifact_list, 'absolute_custom_path', side_effect=OSError('cwd unavailable')), \
                mock.patch.object(settings.messagebox, 'showerror') as error, \
                mock.patch.object(threading.Thread, 'start') as start:
            control.apply_custom('new')
        error.assert_called_once()
        self.assertIn('cwd unavailable', error.call_args.args[1])
        start.assert_not_called()
        self.assertIsNone(control.loading)
        self.assertFalse(control.app.app_state.artifacts_loading)

    def test_built_in_exit_is_not_reported_as_a_custom_module_exit(self):
        first, _second, builtin = self.relative_reload_folders()
        with mock.patch.object(plugin_loader, 'PLUGINPATH', builtin):
            app = StubApp()
            app.app_state.artifacts = artifact_list.load_artifacts()
            original_loader = app.app_state.artifacts.loader
            (builtin / 'exit_builtin.py').write_text('import sys\nsys.exit(9)\n', encoding='utf8')
            control = settings.SettingsControl(app)
            with mock.patch.object(settings.messagebox, 'showerror') as error:
                control.apply_custom(str(first / 'custom'))
                control.loading.join()
                app.pump()
        error.assert_called_once()
        self.assertIn('Artifact loading ended with sys.exit(9)', error.call_args.args[1])
        self.assertNotIn('custom module', error.call_args.args[1])
        self.assertIs(app.app_state.artifacts.loader, original_loader)
        self.assertFalse(app.app_state.artifacts_loading)

    def test_relative_reload_errors_preserve_display_path_and_applied_mode(self):
        first, second, builtin = self.relative_reload_folders()
        previous_cwd = os.getcwd()
        try:
            with mock.patch.object(plugin_loader, 'PLUGINPATH', builtin):
                app = StubApp()
                app.app_state.artifacts = artifact_list.load_artifacts()
                control = settings.SettingsControl(app)
                os.chdir(first)
                control.apply_custom('custom')
                control.loading.join()
                app.pump()
                active = app.app_state.artifacts
                original_loader = active.loader
                os.chdir(second)
                actual_isdir = os.path.isdir

                def unavailable(path):
                    return False if Path(path) == first / 'custom' else actual_isdir(path)

                with mock.patch.object(os.path, 'isdir', side_effect=unavailable), \
                        mock.patch.object(settings.messagebox, 'showerror') as error:
                    control.set_recursive(True)
                error.assert_called_once()
                self.assertIn(str(first / 'custom'), error.call_args.args[1])
                self.assertFalse(control.recursive)
                self.assertIsNone(control.loading)
                bad = first / 'custom' / 'nested' / 'bad.py'
                bad.write_text('__artifacts_v2__ = None\n', encoding='utf8')
                with mock.patch.object(settings.messagebox, 'showerror') as error:
                    control.set_recursive(True)
                    control.loading.join()
                    app.pump()
                error.assert_called_once()
                self.assertIn(str(bad), error.call_args.args[1])
                self.assertIs(active.loader, original_loader)
                self.assertEqual(active.custom_path, 'custom')
                self.assertFalse(active.custom_recursive)
                self.assertFalse(control.recursive)
                self.assertFalse(app.app_state.artifacts_loading)
        finally:
            os.chdir(previous_cwd)

    def test_collision_preserves_active_artifacts_and_selections(self):
        built_in = Path(self.root, "built_in")
        custom = Path(self.root, "custom")
        write_module(built_in, "builtin.py", "builtInKey")
        write_module(custom, "mixed.py", "builtInKey")
        # A valid definition precedes the collision in this same module. None of the
        # candidate loader's artifacts may become active when the load fails.
        path = custom / "mixed.py"
        text = path.read_text(encoding="utf8")
        text += ("\n__artifacts_v2__ = {'newKey': dict(__artifacts_v2__['builtInKey'], "
                 "name='new title'), **__artifacts_v2__}\n")
        path.write_text(text, encoding="utf8")
        with mock.patch.object(plugin_loader, "PLUGINPATH", built_in):
            app = StubApp()
            app.app_state.artifacts = artifact_list.load_artifacts()
            active = app.app_state.artifacts
            loader = active.loader
            selected = set(active.selected)
            control = settings.SettingsControl(app)
            with mock.patch.object(settings.messagebox, "showerror") as showerror:
                control.apply_custom(str(custom))
                control.loading.join()
                app.pump()
        self.assertIsNone(control.loading)
        showerror.assert_called_once()
        self.assertIs(active.loader, loader)
        self.assertEqual(active.selected, selected)
        self.assertEqual(active.custom_path, "")
        self.assertNotIn("newKey", active.loader)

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
        self.assertIn(str(Path(self.root, 'bad.py')), showerror.call_args.args[1])
        self.assertEqual(control.app.app_state.artifacts.custom_path, "")

    def test_recursive_sys_exit_reports_nested_source_in_settings(self):
        nested = Path(self.root, 'nested')
        nested.mkdir()
        bad = nested / 'bad.py'
        bad.write_text("import sys\nsys.exit('stopped')\n", encoding='utf8')
        control = settings.SettingsControl(StubApp())
        control.set_recursive(True)
        with mock.patch.object(settings.messagebox, 'showerror') as error:
            control.apply_custom(self.root)
            control.loading.join()
            control.app.pump()
        error.assert_called_once()
        self.assertIn(str(bad), error.call_args.args[1])
        self.assertIn("sys.exit('stopped')", error.call_args.args[1])
        self.assertIsNone(control.loading)
        self.assertFalse(control.app.app_state.artifacts_loading)
        self.assertEqual(control.app.app_state.artifacts.custom_path, '')

    def test_unreadable_folder_reports_error_and_keeps_active_artifacts(self):
        app = StubApp()
        active = app.app_state.artifacts
        control = settings.SettingsControl(app)
        with mock.patch.object(Path, "iterdir", side_effect=PermissionError("cannot list folder")), \
                mock.patch.object(Path, "glob", return_value=iter(())), \
                mock.patch.object(settings.messagebox, "showerror") as error, \
                mock.patch.object(settings.messagebox, "showwarning") as warning:
            control.apply_custom(self.root)
            control.loading.join()
            app.pump()
        error.assert_called_once()
        self.assertIn("cannot list folder", error.call_args.args[1])
        warning.assert_not_called()
        self.assertIsNone(control.loading)
        self.assertIs(app.app_state.artifacts, active)
        self.assertEqual(active.custom_path, "")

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

    def test_recursive_on_a_folder_gone_shows_what_is_applied(self):
        gone = os.path.join(self.root, "gone")
        app = StubApp()
        app.app_state.artifacts.custom_path = gone
        app.app_state.artifacts.loader = SimpleNamespace(custom_root=Path(gone))
        control = settings.SettingsControl(app)
        with mock.patch.object(settings.messagebox, "showerror") as showerror:
            control.set_recursive(True)
        showerror.assert_called_once()
        self.assertIsNone(control.loading)
        self.assertFalse(control.recursive)

    def test_recursive_keeps_the_folder_typed(self):
        # with a folder applied and another typed, the box loads the applied one again and the
        # field is left as typed
        app = StubApp()
        app.app_state.artifacts.custom_path = self.root
        app.app_state.artifacts.loader = SimpleNamespace(custom_root=Path(self.root))
        control = settings.SettingsControl(app)
        loaded = SimpleNamespace(custom={"customTop": "top.py"})
        with mock.patch.object(settings.artifact_list, "load_artifacts", return_value=loaded), \
                mock.patch.object(settings.artifact_list, "replace_artifacts") as replace, \
                mock.patch.object(control, "refresh_window") as refresh:
            control.set_recursive(True)
            control.loading.join()
            app.pump()
        replace.assert_called_once_with(app.app_state.artifacts, loaded)
        self.assertEqual(refresh.call_args, mock.call(applied=False))

    def test_thread_start_failure_restores_state(self):
        app = StubApp()
        app.app_state.artifacts.custom_path = self.root
        app.app_state.artifacts.loader = SimpleNamespace(custom_root=Path(self.root))
        control = settings.SettingsControl(app)
        with mock.patch.object(settings.threading.Thread, "start", side_effect=RuntimeError("no thread")), \
                mock.patch.object(settings.messagebox, "showerror") as error:
            control.set_recursive(True)
        self.assertIsNone(control.loading)
        self.assertFalse(app.app_state.artifacts_loading)
        self.assertFalse(control.recursive)
        error.assert_called_once()

    def test_closing_settings_does_not_allow_run_while_loading(self):
        app = StubApp()
        # Use the actual readiness rule while keeping source validation out of this test.
        state = app.app_state
        state.missing_for = lambda step: AppState.missing_for(state, step)
        state.missing_for_source = lambda: ""
        state.missing_for_output = lambda: ""
        state.missing_for_secrets = lambda: ""
        state.artifacts.selected = {"builtInKey"}
        control = settings.SettingsControl(app)  # window=None represents closed Settings
        release = threading.Event()
        loaded = SimpleNamespace(custom={"newKey": "new.py"})

        def load(*_args):
            if not release.wait(5):
                raise RuntimeError("test did not release worker")
            return loaded

        with mock.patch.object(settings.artifact_list, "load_artifacts", side_effect=load), \
                mock.patch.object(settings.artifact_list, "replace_artifacts"), \
                mock.patch.object(run, "RunWorker") as worker, \
                mock.patch.object(run, "build_request") as request:
            control.apply_custom(self.root)
            try:
                self.assertEqual(state.missing_for("run"), "Artifacts are still loading.")
                run.RunControl(app, mock.Mock()).start()
                worker.assert_not_called()
                request.assert_not_called()
                control.set_recursive(True)  # even a stale checkbox callback cannot change it
                self.assertFalse(control.recursive)
            finally:
                release.set()
                control.loading.join(5)
            app.pump()
        self.assertFalse(state.artifacts_loading)
        self.assertEqual(state.missing_for("run"), "")

    def test_return_during_recursive_load_preserves_requested_mode(self):
        app = StubApp()
        app.app_state.artifacts.custom_path = self.root
        app.app_state.artifacts.loader = SimpleNamespace(custom_root=Path(self.root))
        control = settings.SettingsControl(app)
        release = threading.Event()
        started = threading.Event()
        loaded = SimpleNamespace(custom={"customTop": "top.py"}, custom_recursive=True)

        def load(_path, _recursive):
            started.set()
            if not release.wait(5):
                raise RuntimeError("test did not release worker")
            return loaded

        def replace(artifacts, candidate):
            artifacts.custom_recursive = candidate.custom_recursive

        with mock.patch.object(settings.artifact_list, "load_artifacts", side_effect=load) as loading, \
                mock.patch.object(settings.artifact_list, "replace_artifacts", side_effect=replace), \
                mock.patch.object(control, "refresh_window") as refresh:
            control.set_recursive(True)
            worker = control.loading
            try:
                self.assertTrue(started.wait(5))
                refresh.reset_mock()
                control.apply_custom(self.root)  # Return binding while Recursive reloads
                self.assertIs(control.loading, worker)
                self.assertTrue(control.recursive)
                refresh.assert_not_called()
                loading.assert_called_once_with(self.root, True)
            finally:
                release.set()
                worker.join(5)
            app.pump()
        self.assertIsNone(control.loading)
        self.assertTrue(control.recursive)
        self.assertTrue(app.app_state.artifacts.custom_recursive)

    def test_spaces_only_stand_for_no_folder(self):
        control = settings.SettingsControl(StubApp())
        with mock.patch.object(settings.artifact_list, "load_artifacts") as load:
            control.apply_custom("   ")
            control.loading.join()
        load.assert_called_once_with("", False)


class ProfileReloadTest(unittest.TestCase):
    """ Profiles remain exact selections across apply, recursive reload and clear. """

    def state(self, names, selected, profile):
        listed = [artifact_list.Artifact(key, key, "Test", key, default)
                  for key, default in names]
        return SimpleNamespace(listed=listed, selected=set(selected), profile=profile,
                               search="retained", view="selected", loader=None,
                               custom_path="", custom={}, custom_recursive=False)

    def source_state(self, folder, filename='module.py', selected=False, profile=None):
        state = self.state([('builtIn', True), ('shared', True)],
                           {'builtIn', 'shared'} if selected else {'builtIn'}, profile)
        state.custom_path = str(folder)
        state.custom = {'shared': filename}
        state.custom_sources = {'shared': str((Path(folder) / filename).resolve())}
        return state

    def test_different_custom_sources_do_not_inherit_choices_for_same_key(self):
        for clear_first in (False, True):
            for profiled in (False, True):
                with self.subTest(clear=clear_first, profile=profiled):
                    profile = artifact_list.Profile('case.alprofile', {'builtIn', 'shared'}, []) \
                        if profiled else None
                    active = self.source_state(REPO / 'source_a', profile=profile)
                    if clear_first:
                        artifact_list.replace_artifacts(active, self.state([('builtIn', True)], set(), None))
                    artifact_list.replace_artifacts(active, self.source_state(REPO / 'source_b'))
                    self.assertEqual(active.selected, {'builtIn', 'shared'})
                    artifact_list.replace_artifacts(active, self.source_state(REPO / 'source_a'))
                    self.assertEqual(active.selected, {'builtIn'})

    def test_changed_source_file_in_same_folder_gets_its_default(self):
        active = self.source_state(REPO / 'source_a', 'first.py')
        artifact_list.replace_artifacts(active, self.source_state(REPO / 'source_a', 'second.py'))
        self.assertIn('shared', active.selected)
        artifact_list.replace_artifacts(active, self.source_state(REPO / 'source_a', 'first.py'))
        self.assertNotIn('shared', active.selected)

    def test_equivalent_source_paths_preserve_choices(self):
        active = self.source_state(REPO / 'source_a')
        artifact_list.replace_artifacts(active, self.source_state(REPO / 'other' / '..' / 'source_a'))
        self.assertNotIn('shared', active.selected)

    def test_manual_selection_does_not_transfer_to_another_source(self):
        active = self.source_state(REPO / 'source_a', selected=True)
        other = self.source_state(REPO / 'source_b')
        other.listed = [artifact._replace(default=False) if artifact.name == 'shared' else artifact
                        for artifact in other.listed]
        artifact_list.replace_artifacts(active, other)
        self.assertNotIn('shared', active.selected)
        artifact_list.replace_artifacts(active, self.source_state(REPO / 'source_a'))
        self.assertIn('shared', active.selected)

    def test_profile_selects_newly_available_keys_without_unrelated_defaults(self):
        profile = artifact_list.Profile("case.alprofile", {"builtIn"}, ["wanted"])
        active = self.state([("builtIn", True)], {"builtIn"}, profile)
        loaded = self.state([("builtIn", True), ("wanted", False), ("unrelated", True)], set(), None)
        artifact_list.replace_artifacts(active, loaded)
        self.assertEqual(active.selected, {"builtIn", "wanted"})
        self.assertEqual(active.profile.unknown, [])
        self.assertEqual(artifact_list.profile_for_report(active), "case.alprofile")
        self.assertEqual((active.search, active.view), ("retained", "selected"))
        cleared = self.state([("builtIn", True)], set(), None)
        artifact_list.replace_artifacts(active, cleared)
        self.assertEqual(active.selected, {"builtIn"})
        self.assertEqual(active.profile.unknown, ["wanted"])
        artifact_list.replace_artifacts(active, loaded)
        self.assertEqual(active.selected, {"builtIn", "wanted"})

    def test_profile_initializes_new_keys_after_manual_changes(self):
        for wanted_default in (False, True):
            for unrelated_default in (False, True):
                with self.subTest(wanted=wanted_default, unrelated=unrelated_default):
                    profile = artifact_list.Profile('case.alprofile', {'keep', 'unticked'}, ['wanted'])
                    active = self.state([('keep', True), ('unticked', True), ('manual', False)],
                                        {'keep', 'manual'}, profile)
                    loaded = self.state([('keep', True), ('unticked', True), ('manual', False),
                                         ('wanted', wanted_default), ('unrelated', unrelated_default)],
                                        set(), None)
                    artifact_list.replace_artifacts(active, loaded)
                    self.assertEqual(active.selected, {'keep', 'manual', 'wanted'})
                    self.assertEqual(active.profile.unknown, [])
                    self.assertIsNone(artifact_list.profile_for_report(active))

    def test_source_history_overrides_profile_initialization_for_returning_keys(self):
        profile = artifact_list.Profile('case.alprofile', {'keep'}, ['wanted'])
        active = self.state([('keep', True)], {'keep'}, profile)
        active.selection_memory = {(None, 'wanted'): False, (None, 'unrelated'): True}
        loaded = self.state([('keep', True), ('wanted', True), ('unrelated', False)], set(), None)
        artifact_list.replace_artifacts(active, loaded)
        self.assertEqual(active.selected, {'keep', 'unrelated'})
        self.assertEqual(active.profile.unknown, [])
        self.assertIsNone(artifact_list.profile_for_report(active))

    def test_manual_changes_to_profile_selection_are_preserved(self):
        profile = artifact_list.Profile("case.alprofile", {"one", "two"}, [])
        active = self.state([("one", True), ("two", True)], {"one"}, profile)
        loaded = self.state([("one", True), ("two", True)], set(), None)
        artifact_list.replace_artifacts(active, loaded)
        self.assertEqual(active.selected, {"one"})
        self.assertIsNone(artifact_list.profile_for_report(active))

    def test_manual_deselection_survives_clear_and_reapply(self):
        profile = artifact_list.Profile('case.alprofile', {'builtIn', 'custom'}, [])
        active = self.state([('builtIn', True), ('custom', True)], {'builtIn'}, profile)
        cleared = self.state([('builtIn', True)], set(), None)
        loaded = self.state([('builtIn', True), ('custom', True)], set(), None)
        for _ in range(2):
            artifact_list.replace_artifacts(active, cleared)
            artifact_list.replace_artifacts(active, loaded)
            self.assertEqual(active.selected, {'builtIn'})
            self.assertIsNone(artifact_list.profile_for_report(active))

    def test_manual_selection_outside_profile_survives_clear_and_reapply(self):
        profile = artifact_list.Profile('case.alprofile', {'builtIn'}, [])
        active = self.state([('builtIn', True), ('custom', False)], {'builtIn', 'custom'}, profile)
        artifact_list.replace_artifacts(active, self.state([('builtIn', True)], set(), None))
        artifact_list.replace_artifacts(active, self.state(
            [('builtIn', True), ('custom', False)], set(), None))
        self.assertEqual(active.selected, {'builtIn', 'custom'})

    def test_explicit_profile_load_resets_remembered_deselection(self):
        profile = artifact_list.Profile('case.alprofile', {'builtIn', 'custom'}, [])
        active = self.state([('builtIn', True), ('custom', True)], {'builtIn'}, profile)
        artifact_list.replace_artifacts(active, self.state([('builtIn', True)], set(), None))
        with mock.patch.object(artifact_list, 'read_profile', return_value=['builtIn', 'custom']):
            artifact_list.load_profile('new.alprofile', active)
        artifact_list.replace_artifacts(active, self.state(
            [('builtIn', True), ('custom', True)], set(), None))
        self.assertEqual(active.selected, {'builtIn', 'custom'})
        self.assertEqual(artifact_list.profile_for_report(active), 'new.alprofile')


if __name__ == "__main__":
    unittest.main()
