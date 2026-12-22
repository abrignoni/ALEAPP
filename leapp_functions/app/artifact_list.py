"""
The artifacts lists, and those selected when it opens.
"""

import os
from collections import namedtuple
from fnmatch import fnmatchcase
from pathlib import Path
from types import SimpleNamespace

from leapp_functions import leapp
from leapp_functions.data_sources.json_files import (get_json_file_content,
                                                     save_content_to_json_file)
from scripts import plugin_loader
from scripts.modules_to_exclude import modules_to_exclude

HIDDEN = tuple(getattr(leapp, "hidden_artifacts", ()))
PROFILE_LEAPP = leapp.name.lower()
PROFILE_VERSION = 1

Artifact = namedtuple("Artifact", "name title category module default")
Profile = namedtuple("Profile", "path names unknown")


def is_hidden(name):
    """ Whether an artifact is left out of the list, from its name. """
    return any(fnmatchcase(name, pattern) for pattern in HIDDEN)


def list_artifacts(loader):
    """
    The artifacts that can be chosen, sorted by category then by title.
    Args:
        loader (PluginLoader): the artifacts found in scripts/artifacts.
    Returns:
        list of Artifact: name is the key used in profiles and by the loader, title the name
        shown, default whether it is selected when the window opens (modules_to_exclude
        holds the modules that are not).
    """
    listed = [Artifact(plugin.name, plugin.artifact_info.get("name", plugin.name), plugin.category,
                       plugin.module_name, plugin.module_name not in modules_to_exclude)
              for plugin in loader.plugins if not is_hidden(plugin.name)]
    return sorted(listed, key=lambda artifact: (artifact.category.upper(), artifact.title.upper()))


def search(listed, term):
    """ The artifacts whose category or title holds the term, case insensitive. """
    term = term.lower()
    return [artifact for artifact in listed
            if term in f"{artifact.category} {artifact.title}".lower()]


def by_title(listed):
    """ The names of the artifacts, in the alphabetical order of their titles. """
    return [artifact.name for artifact in sorted(listed, key=lambda item: item.title.upper())]


def group_by_category(listed):
    """ Category names in alphabetical order. """
    groups = {}
    for artifact in listed:
        groups.setdefault(artifact.category, []).append(artifact.name)
    return groups


def toggle(names, selected):
    """ Select every artifact named, or unselect them all when they are all selected already.
    Args:
        names (list of str): the artifacts the user acts on.
        selected (set of str): the names of the artifacts selected, changed in place.
    """
    if selected.issuperset(names):
        selected.difference_update(names)
    else:
        selected.update(names)


def read_profile(path):
    """ The names of the artifacts a profile file holds.
    Raises:
        ValueError: the file is not a profile of this LEAPP, with the message to show.
    """
    content = get_json_file_content(path)
    if not content or not isinstance(content, dict):
        raise ValueError("File was not a valid profile file: invalid format")
    if (str(content.get("leapp")).lower() != PROFILE_LEAPP
            or content.get("format_version") != PROFILE_VERSION):
        raise ValueError("File was not a valid profile file: incorrect LEAPP or version")
    names = content.get("plugins", [])
    if not isinstance(names, list) or not all(isinstance(name, str) for name in names):
        raise ValueError("File was not a valid profile file: invalid format")
    return names


def write_profile(path, artifacts):
    """ Write the names of the artifacts selected to a profile file, in the order of the list.
    Returns:
        bool: the file was written or not.
    """
    names = [artifact.name for artifact in artifacts.listed if artifact.name in artifacts.selected]
    return save_content_to_json_file(path, {"leapp": PROFILE_LEAPP, "format_version": PROFILE_VERSION,
                                            "plugins": names})


def load_profile(path, artifacts):
    """ Select the artifacts of a profile file.
    Raises:
        ValueError: see read_profile. The selection and the profile are left as they were.
    """
    names = read_profile(path)
    listed = {artifact.name for artifact in artifacts.listed}
    artifacts.profile = Profile(path, listed.intersection(names), sorted(set(names) - listed))
    artifacts.selection_memory = {}  # explicitly loading a profile replaces earlier choices
    artifacts.selected.clear()
    artifacts.selected.update(artifacts.profile.names)


def profile_artifacts(artifacts):
    """ The artifacts loaded from the profile. """
    return [artifact for artifact in artifacts.listed if artifact.name in artifacts.profile.names]


def profile_for_report(artifacts):
    """ The path of the profile loaded or None. """
    profile = artifacts.profile
    return profile.path if profile and artifacts.selected == profile.names else None


def run_order(artifacts):
    """ The plugins of the selected artifacts. """
    return [plugin for plugin in sorted(artifacts.loader.plugins, key=lambda item: item.category.upper())
            if plugin.name in artifacts.selected]


SKIPPED_FOLDERS = ("__pycache__",)


class CustomArtifactError(ValueError):
    """ Custom discovery, import, validation or registration failed. """


ValidatedArtifacts = namedtuple('ValidatedArtifacts', 'definitions version functions')


def _copy_custom_definitions(definitions, version):
    """ Detach declaration mappings and mutable search paths before resolving entry points. """
    copied = {}
    for key, definition in definitions.items():
        if version == 2 and isinstance(definition, dict):
            definition = dict(definition)
            if isinstance(definition.get('paths'), list):
                definition['paths'] = list(definition['paths'])
        elif version == 1 and isinstance(definition, (tuple, list)) and len(definition) == 3:
            category, paths, function = definition
            definition = (category, list(paths) if isinstance(paths, list) else paths, function)
        copied[key] = definition
    return copied


def validate_custom_module(module):
    """ Return a single checked declaration/version/function snapshot for registration. """
    functions = {}
    definitions, version, declared = plugin_loader.read_artifact_definitions(module)
    if definitions is None:
        if declared:
            raise ValueError(f"{', '.join(declared)}: artifact definitions must be a dictionary, not None")
        return ValidatedArtifacts(None, version, functions)  # helper module
    if not isinstance(definitions, dict):
        raise ValueError("artifact definitions must be a dictionary")
    definitions = _copy_custom_definitions(definitions, version)
    for key, definition in definitions.items():
        if not isinstance(key, str) or not key.strip():
            raise ValueError("artifact keys must be nonempty strings")
        if version == 2:
            if not isinstance(definition, dict):
                raise ValueError(f"{key}: artifact metadata must be a dictionary")
            title, category, paths = (definition.get(field) for field in ('name', 'category', 'paths'))
            function = plugin_loader.artifact_function(module, key, definition)
        else:
            title = key
            if not isinstance(definition, (tuple, list)) or len(definition) != 3:
                raise ValueError(f"{key}: legacy artifacts need category, paths and function")
            category, paths, function = definition
        if not all(isinstance(value, str) and value.strip() for value in (title, category)):
            raise ValueError(f"{key}: name and category must be nonempty strings")
        if not isinstance(paths, (str, tuple, list)) or not paths or not all(
                isinstance(path, str) and path for path in ([paths] if isinstance(paths, str) else paths)):
            raise ValueError(f"{key}: paths must contain nonempty strings")
        if not callable(function):
            raise ValueError(f"{key}: no callable artifact function found")
        functions[key] = function
    return ValidatedArtifacts(definitions, version, functions)


def raise_error(error):
    """ os.walk's onerror: a folder that cannot be read stops the loading rather than being left
    out quietly. """
    raise error


def absolute_custom_path(path):
    """ Capture cwd for a relative argument without resolving away link or '..' components. """
    root = Path(path)
    if root.is_absolute():
        return str(root)
    base = Path(os.path.abspath(root.drive + '.')) if root.drive else Path.cwd()
    return str(base / root)


def custom_artifact_folders(path, recursive=False):
    """ The folders to load custom artifacts from: path, and with recursive every folder under it
    too, top down in alphabetical order. __pycache__ and hidden folders (a name starting with
    ".") are left out, and neither links nor junctions are followed, so nothing outside path is
    loaded.
    Raises:
        OSError: the root is linked or, with recursive, a folder under path cannot be read.
    """
    root = Path(path)
    # Do not resolve first: that would erase the aliases this policy must reject.
    absolute = root.absolute()
    component = Path(absolute.anchor)
    for part in absolute.parts[1:]:
        component /= part
        if plugin_loader.is_link(component):
            raise OSError(f"Custom artifacts folder must not be linked: {component}")
    if not recursive:
        return [root]
    folders = []
    for folder, subfolders, _files in os.walk(root, onerror=raise_error):
        subfolders[:] = sorted(name for name in subfolders
                               if name not in SKIPPED_FOLDERS and not name.startswith(".")
                               and not plugin_loader.is_link(os.path.join(folder, name)))
        folders.append(Path(folder))
    return folders


class CustomArtifactsLoader(plugin_loader.PluginLoader):
    """ The loader of the built-in artifacts and of those of a custom artifacts folder, each
    module imported once. While it loads, it records the file of each custom artifact and refuses
    an artifact key that two custom files define.
    Attributes:
        custom (dict): {artifact key: file name} of the custom artifacts, the file name relative
            to the custom artifacts folder.
        custom_root (Path): validated absolute root captured for source attribution and run logs,
            or None when no custom folder was supplied.
    Raises:
        CustomArtifactError: custom discovery, import, validation or registration failed.
        Exception: built-in loading errors propagate unchanged.
    """

    def __init__(self, custom_path="", recursive=False):
        self.custom = {}
        self.custom_sources = {}
        self._module_sources = {}
        self._validated_modules = {}
        self._custom_files = {}
        self.custom_root = None
        built_in = plugin_loader.PLUGINPATH.resolve()
        try:
            folders = custom_artifact_folders(custom_path, recursive) if custom_path else []
            # Freeze the validated root before importing code or handing state to the GUI.
            # Keep the original argument separately for the editable Settings field.
            self.custom_root = Path(custom_path).resolve() if custom_path else None
            folders = [folder.resolve() for folder in folders]
            folders = [folder for folder in folders if folder != built_in]
        except OSError as error:
            raise CustomArtifactError(f"{custom_path}: {type(error).__name__}: {error}") from error
        # Reserve filenames even for built-in modules without registered artifacts. Check
        # before importing any custom code, including files in recursive subfolders.
        self._builtin_files = tuple(plugin_loader.plugin_files(plugin_loader.PLUGINPATH))
        reserved = {path.stem.casefold(): path for path in self._builtin_files}
        for folder in folders:
            try:
                files = tuple(plugin_loader.plugin_files(folder, exclude_links=True))
                for path in files:
                    previous = reserved.get(path.stem.casefold())
                    if previous is not None:
                        raise CustomArtifactError(f"Custom module {path.as_posix()} conflicts with built-in "
                                                  f"module {previous.as_posix()}")
                self._custom_files[folder] = files
            except OSError as error:
                raise CustomArtifactError(f"{folder}: {type(error).__name__}: {error}") from error
        self.custom_folders = set(folders)
        super().__init__(plugin_paths=[plugin_loader.PLUGINPATH, *folders])

    def _load_plugins(self, plugin_path):
        """ Record sources only for the keys registered by this directory. """
        if plugin_path not in self.custom_folders:
            return super()._load_plugins(plugin_path)
        try:
            registered = super()._load_plugins(plugin_path)
        except (KeyError, OSError) as error:
            raise CustomArtifactError(f"{plugin_path}: {type(error).__name__}: {error}") from error
        for name in registered:
            module_path = self._plugin_file_paths[name]
            self.custom[name] = module_path.relative_to(self.custom_root).as_posix()
            self.custom_sources[name] = self._module_sources[module_path]
        return registered

    def _plugin_files(self, folder):
        """ Import exactly the files used for validation, without rescanning directories. """
        return iter(self._custom_files[folder] if folder in self.custom_folders else self._builtin_files)

    def _artifact_function(self, module, name, artifact, source_path):
        """ Register the callable that validation checked, without invoking module hooks again. """
        if source_path.parent in self.custom_folders:
            return self._validated_modules[source_path].functions[name]
        return super()._artifact_function(module, name, artifact, source_path)

    def _artifact_definitions(self, module, _source_path):
        """ Use the declarations and format already checked when the module was imported. """
        if _source_path.parent in self.custom_folders:
            validated = self._validated_modules[_source_path]
            return validated.definitions, validated.version
        return super()._artifact_definitions(module, _source_path)

    def _attach_artifact_info(self, function, artifact_info, _name, _source_path):
        """ Report custom callable metadata failures without changing built-in handling. """
        if _source_path.parent not in self.custom_folders:
            return super()._attach_artifact_info(function, artifact_info, _name, _source_path)
        try:
            return super()._attach_artifact_info(function, artifact_info, _name, _source_path)
        except SystemExit as error:
            raise CustomArtifactError(
                f"{_source_path}: {_name}: callable metadata assignment called sys.exit({error.code!r})") from error
        except Exception as error:
            raise CustomArtifactError(
                f"{_source_path}: {_name}: callable metadata assignment failed: "
                f"{type(error).__name__}: {error}") from error

    def _load_module(self, path):
        """ Import once; custom failures identify the source file for both CLI and Settings. """
        if path.parent not in self.custom_folders:
            return super()._load_module(path)
        try:
            custom_artifact_folders(path.parent)  # check ancestors again before import
            if plugin_loader.is_link(path) or not path.is_file():
                raise OSError(f"Validated custom module is no longer an unlinked file: {path}")
            source = str(path.resolve())
            module = self.load_module_lazy(path, fresh_source=True)
            self._validated_modules[path] = validate_custom_module(module)
            self._module_sources[path] = source
            return module
        except SystemExit as error:
            raise CustomArtifactError(
                f"{path}: a custom module called sys.exit({error.code!r}) on import") from error
        except Exception as error:
            raise CustomArtifactError(f"{path}: {type(error).__name__}: {error}") from error


def load_artifacts(custom_path="", recursive=False):
    """ Load every artifact module once, with those of a custom artifacts folder added, as the
    command line's --custom_artifacts_path (and --custom_artifacts_recursive) does.
    Args:
        custom_path (str): the custom artifacts folder, "" for the built-in artifacts only.
        recursive (bool): load the custom artifacts of the folders under custom_path too.
    Returns:
        SimpleNamespace: loader; listed, the artifacts that can be
        chosen; selected, the names of those selected by default; search, the text searched;
        view, how the list is shown; profile, the Profile loaded; custom_path, the custom
        artifacts folder; custom_recursive, whether its subfolders were loaded; custom, the
        artifacts it defines, {artifact key: file name}.
    Raises:
        Exception: see CustomArtifactsLoader.
    """
    recursive = bool(custom_path) and recursive
    loader = CustomArtifactsLoader(custom_path, recursive)
    listed = list_artifacts(loader)
    return SimpleNamespace(loader=loader, listed=listed,
                           selected={artifact.name for artifact in listed if artifact.default},
                           search="", view="all", profile=None, selection_memory={},
                           custom_path=custom_path, custom_recursive=recursive,
                           custom=loader.custom, custom_sources=loader.custom_sources)


def selection_identity(artifacts, name):
    """ Remember custom choices by resolved source and key, not by a reusable key alone. """
    if name in artifacts.custom:
        return artifacts.custom_sources[name], name
    return None, name


def replace_artifacts(artifacts, loaded):
    """ Put the artifacts of load_artifacts in place of those listed, in place. What was
    selected stays selected for unchanged sources. New sources use profile membership when a
    profile is loaded, otherwise module defaults; remembered source choices override both.
    The search, view and profile are kept, with profile membership rematched to the new list.
    """
    before = {artifact.name: selection_identity(artifacts, artifact.name)
              for artifact in artifacts.listed}
    after = {artifact.name: selection_identity(loaded, artifact.name) for artifact in loaded.listed}
    unchanged = {name for name, identity in after.items() if before.get(name) == identity}
    memory = getattr(artifacts, 'selection_memory', {})
    memory.update({identity: name in artifacts.selected for name, identity in before.items()})
    artifacts.selection_memory = memory
    profile = artifacts.profile
    requested = profile.names | set(profile.unknown) if profile is not None else None
    kept = artifacts.selected.intersection(unchanged)
    added = {artifact.name for artifact in loaded.listed
             if artifact.name not in unchanged
             and (artifact.name in requested if requested is not None else artifact.default)}
    artifacts.loader, artifacts.listed = loaded.loader, loaded.listed
    artifacts.custom_path, artifacts.custom = loaded.custom_path, loaded.custom
    artifacts.custom_sources = getattr(loaded, 'custom_sources', {})
    artifacts.custom_recursive = loaded.custom_recursive
    artifacts.selected.clear()
    artifacts.selected.update(kept | added)
    if profile is not None:
        listed = {artifact.name for artifact in artifacts.listed}
        artifacts.profile = Profile(profile.path, listed.intersection(requested), sorted(requested - listed))
    # Returning sources recover their last choice even when it differs from the profile.
    for name, identity in after.items():
        if name not in unchanged and identity in memory:
            if memory[identity]:
                artifacts.selected.add(name)
            else:
                artifacts.selected.discard(name)


def custom_for_run(artifacts):
    """ The custom artifacts for crunch_artifacts: (captured absolute folder, source files,
    recursive), or None when no custom artifacts folder is applied. """
    if not artifacts.custom_path:
        return None
    return str(artifacts.loader.custom_root), artifacts.custom, artifacts.custom_recursive
