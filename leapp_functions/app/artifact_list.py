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


def custom_artifact_folders(path, recursive=False):
    """ The folders to load custom artifacts from: path, and with recursive every folder under it
    too, top down in alphabetical order. __pycache__ and hidden folders (a name starting with
    ".") are left out, and links to folders are not followed. """
    root = Path(path)
    if not recursive:
        return [root]
    folders = []
    for folder, subfolders, _files in os.walk(root):
        subfolders[:] = sorted(name for name in subfolders
                               if name not in SKIPPED_FOLDERS and not name.startswith("."))
        folders.append(Path(folder))
    return folders


def custom_artifact_files(path, recursive=False):
    """ The artifacts a custom artifacts folder defines, {artifact key: file name}, the file name
    relative to the folder. Each folder is loaded on its own, so artifacts overriding a built-in
    one of the same key are among them.
    Raises:
        KeyError: two files of the folder, or of its subfolders with recursive, define the same
            artifact key. The loader would otherwise keep one and drop the other quietly.
    """
    root = Path(path)
    files = {}
    for folder in custom_artifact_folders(root, recursive):
        for plugin in plugin_loader.PluginLoader(plugin_paths=[folder]).plugins:
            file_name = (folder.relative_to(root) / f"{plugin.module_name}.py").as_posix()
            if plugin.name in files:
                raise KeyError(f"Duplicate artifact key '{plugin.name}' in {files[plugin.name]} "
                               f"and {file_name}")
            files[plugin.name] = file_name
    return files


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
        Exception: whatever a custom module raises on import, or a KeyError on a key repeated.
    """
    paths = [plugin_loader.PLUGINPATH]
    custom = {}
    recursive = bool(custom_path) and recursive
    if custom_path:
        # first, so that a key repeated within the custom folders is refused before the
        # loader below lets one of them override the other
        custom = custom_artifact_files(custom_path, recursive)
        paths += custom_artifact_folders(custom_path, recursive)
    loader = plugin_loader.PluginLoader(plugin_paths=paths)
    listed = list_artifacts(loader)
    return SimpleNamespace(loader=loader, listed=listed,
                           selected={artifact.name for artifact in listed if artifact.default},
                           search="", view="all", profile=None,
                           custom_path=custom_path, custom_recursive=recursive, custom=custom)


def replace_artifacts(artifacts, loaded):
    """ Put the artifacts of load_artifacts in place of those listed, in place. What was
    selected stays selected; artifacts new to the list get their default. The search, the view
    and the profile are kept, the profile showing the artifacts it names that are now listed.
    """
    before = {artifact.name for artifact in artifacts.listed}
    kept = artifacts.selected.intersection(artifact.name for artifact in loaded.listed)
    added = {artifact.name for artifact in loaded.listed
             if artifact.default and artifact.name not in before}
    artifacts.loader, artifacts.listed = loaded.loader, loaded.listed
    artifacts.custom_path, artifacts.custom = loaded.custom_path, loaded.custom
    artifacts.custom_recursive = loaded.custom_recursive
    artifacts.selected.clear()
    artifacts.selected.update(kept | added)
    profile = artifacts.profile
    if profile is not None:
        listed = {artifact.name for artifact in artifacts.listed}
        names = profile.names | set(profile.unknown)
        artifacts.profile = Profile(profile.path, listed.intersection(names), sorted(names - listed))


def custom_for_run(artifacts):
    """ The custom artifacts for crunch_artifacts: (folder, {artifact key: file name}, recursive),
    or None when no custom artifacts folder is applied. """
    if not artifacts.custom_path:
        return None
    return artifacts.custom_path, artifacts.custom, artifacts.custom_recursive
