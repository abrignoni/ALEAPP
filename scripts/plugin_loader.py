"""
Plugin loader module for dynamically loading and managing artifact plugins.

Provides functionality to discover and load modules from the artifacts directory.
It supports both v1 and v2 artifact formats and manages theit metadata through
the PluginSpec dataclass.

Classes:
    PluginSpec: A frozen dataclass containing artifact metadata including name, module name,
                category, search paths, callable method, and artifact information.
    PluginLoader: Main class for loading and managing artifacts. Discovers Python files in
                  the artifacts directory, extracts artifact definitions, and provides access
                  to loaded artifacts.

Constants:
    PLUGINPATH: Default path to the artifacts directory, resolved relative to this file's
                location for PyInstaller compatibility.

"""

import pathlib
import dataclasses
import typing
import importlib.util
import importlib.machinery
import hashlib
import os
import stat

# PLUGINPATH = pathlib.Path("./scripts/artifacts")
# a bit long-winded to make compatible with PyInstaller
PLUGINPATH = pathlib.Path(__file__).resolve().parent / pathlib.Path("artifacts")


def is_link(path):
    """ Detect symbolic links and Windows reparse points without following their targets. """
    if os.path.islink(path):
        return True
    attributes = getattr(os.lstat(path), 'st_file_attributes', 0)
    return bool(attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def plugin_files(folder, exclude_links=False):
    """ Select module files, optionally excluding links; propagate enumeration errors. """
    # glob can suppress directory access errors, making an unreadable folder look empty.
    for path in folder.iterdir():
        if (path.match('*.py') and path.name != '__init__.py'
                and (not exclude_links or not is_link(path)) and path.is_file()):
            yield path


def read_artifact_definitions(module):
    """ Read each declaration at most once, retaining absent-versus-null information. """
    missing = object()
    definitions = getattr(module, '__artifacts_v2__', missing)
    if definitions is not missing and definitions is not None:
        return definitions, 2, ('__artifacts_v2__',)
    legacy = getattr(module, '__artifacts__', missing)
    declared = tuple(name for name, value in (('__artifacts_v2__', definitions), ('__artifacts__', legacy))
                     if value is not missing)
    return (None if legacy is missing else legacy), 1, declared


def artifact_definitions(module):
    """ Select a metadata format consistently, including empty v2 declarations. """
    definitions, version, _declared = read_artifact_definitions(module)
    return definitions, version


def artifact_function(module, name, artifact):
    """ Prefer a real decorated attribute, then the explicitly declared function name. """
    # Looking up an undeclared artifact key through getattr could synthesize a wrapped
    # callable via a module hook and override the function requested by its metadata.
    function = vars(module).get(name) if isinstance(name, str) else None
    if callable(function) and hasattr(function, '__wrapped__'):
        return function
    function_name = artifact.get('function')
    return getattr(module, function_name, None) if function_name else None


class CurrentSourceLoader(importlib.machinery.SourceFileLoader):
    """ Compile current source bytes without reading or writing timestamp-based bytecode. """

    def get_code(self, fullname):
        path = self.get_filename(fullname)
        return self.source_to_code(self.get_data(path), path)


@dataclasses.dataclass(frozen=True)
class PluginSpec:
    """
    Specification class for artifact metadata and configuration.
    This class stores essential information about an artifact including its identification,
    categorization, search criteria, execution method, and details.
    Attributes:
        name (str): The name of the artifact.
        module_name (str): The Python module name where the artifact is defined.
        category (str): The category this artifact belongs to.
        search (str): Search pattern used to identify relevant files.
        method (Callable): The callable function that executes the artifact's main logic.
        artifact_info (dict): Dictionary containing metadata and information about artifacts.
    """

    name: str
    module_name: str
    category: str
    search: str
    method: typing.Callable  # to do: define callable signature
    artifact_info: dict  # Add this line to include artifact_info


class PluginLoader:
    """
    A class responsible for dynamically loading and managing artifacts from Python files.
    The PluginLoader scans a specified directory for Python files containing artifact definitions
    and loads them lazily. It supports two versions of artifact definitions:
    - Version 2 (__artifacts_v2__): Dictionary-based with detailed metadata
    - Version 1 (__artifacts__): Tuple-based (category, search, func)
    Attributes:
        _plugin_path (pathlib.Path): The directory path containing LEAPPs module.
        _plugins (dict[str, PluginSpec]): Dictionary mapping artifact names to their specifications.
    Args:
        plugin_path (typing.Optional[pathlib.Path]): Optional path to LEAPPs module directory.
            If not provided, defaults to PLUGINPATH.
    Raises:
        KeyError: If duplicate artifact keys or display names are found, including across
            directories. Later directories cannot override artifacts already registered.
    """

    def __init__(self, plugin_paths: typing.Optional[typing.List[pathlib.Path]] = None):
        self._plugin_paths = plugin_paths or [PLUGINPATH]
        self._plugins: dict[str, PluginSpec] = {}
        self._artifact_names = {}
        self._plugin_sources = {}
        self._plugin_file_paths = {}
        for path in self._plugin_paths:
            self._load_plugins(path)

    @staticmethod
    def load_module_lazy(path: pathlib.Path, fresh_source=False):
        """
        Lazily loads a Python module from a file path.
        This function creates a module specification from the given file path and uses
        LazyLoader to defer the execution of the module until its attributes are accessed.
        This can improve startup performance when loading many plugins.
        Args:
            path (pathlib.Path): The file path to the Python module to be loaded.
                The module name will be derived from the file stem (filename without extension).
            fresh_source (bool): Execute current source immediately, bypassing bytecode caches.
        Returns:
            module: The loaded module object. The module's code is executed lazily upon
                first attribute access.
        """

        # A directory's basename is not unique. Keep imports from different trees separate.
        namespace = hashlib.sha256(os.fsencode(path.parent.resolve())).hexdigest()
        module_name = f"leapp_plugins_{namespace}.{path.stem}"
        # Discovery already selected Python source; do not infer its loader from a
        # case-sensitive suffix check that rejects .PY files accepted on Windows.
        loader_class = CurrentSourceLoader if fresh_source else importlib.machinery.SourceFileLoader
        source_loader = loader_class(module_name, str(path))
        spec = importlib.util.spec_from_file_location(module_name, path, loader=source_loader)
        if fresh_source:
            # Custom Apply must read the source even when size and timestamp match a pyc.
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
        loader = importlib.util.LazyLoader(spec.loader)
        spec.loader = loader
        mod = importlib.util.module_from_spec(spec)
        loader.exec_module(mod)
        return mod

    def _load_module(self, path):
        """ Load a module, allowing specialized loaders to validate its declarations. """
        return self.load_module_lazy(path)

    def _plugin_files(self, folder):
        """ Preserve built-in discovery; specialized loaders can restrict custom files. """
        return plugin_files(folder)

    def _artifact_function(self, module, name, artifact, source_path):
        """ Resolve an entry point; validated custom loaders can reuse their checked callable. """
        function = artifact_function(module, name, artifact)
        if function is None:
            print(f"Warning: No matching function found for artifact '{name}' in module '{source_path.stem}'")
        return function

    def _artifact_definitions(self, module, _source_path):
        """ Read declarations, allowing validated custom loaders to reuse a snapshot. """
        return artifact_definitions(module)

    def _attach_artifact_info(self, function, artifact_info, _name, _source_path):
        """ Attach v2 metadata; specialized loaders can identify custom assignment failures. """
        if function:
            function.artifact_info = artifact_info

    def _load_plugins(self, plugin_path: pathlib.Path):
        """ Register a directory and return only the artifact keys added by this call. """
        registered = []
        for py_file in self._plugin_files(plugin_path):
            mod = self._load_module(py_file)
            mod_artifacts, version = self._artifact_definitions(mod, py_file)
            if mod_artifacts is None:
                continue  # no artifacts defined in this plugin

            for name, artifact in mod_artifacts.items():
                if version == 2:
                    category = artifact.get('category')
                    search = artifact.get('paths')
                    artifact_name = artifact.get('name')
                    func = self._artifact_function(mod, name, artifact, py_file)
                    # A built-in without a usable entry point is skipped; custom modules
                    # are validated before registration using the same resolver.
                    if func is None:
                        continue

                    # Store the entire artifact dictionary as artifact_info
                    artifact_info = artifact
                else:
                    # 4. If no v2, then use v1
                    artifact_name = name
                    category, search, func = artifact
                    artifact_info = {'category': category, 'paths': search}

                # Preserve the built-in missing-function skip above, but reject all usable
                # collisions before attaching metadata or changing any registry.
                if name in self._plugins:
                    previous = self._plugin_file_paths[name]
                    raise KeyError(f"Duplicate artifact key '{name}' in {previous.as_posix()} "
                                   f"and {py_file.as_posix()}")

                # Display names must remain unambiguous across directories too.
                if artifact_name in self._artifact_names:
                    prev_file, prev_path = self._artifact_names[artifact_name]
                    raise KeyError(f"Duplicate artifact name '{artifact_name}' in "
                                   f"{(prev_path / prev_file).as_posix()} and {py_file.as_posix()}")

                if version == 2:
                    self._attach_artifact_info(func, artifact_info, name, py_file)
                self._artifact_names[artifact_name] = (py_file.name, plugin_path)
                self._plugin_sources[name] = plugin_path
                self._plugin_file_paths[name] = py_file

                # Add artifact_info to PluginSpec
                self._plugins[name] = PluginSpec(name, py_file.stem, category, search, func, artifact_info)
                registered.append(name)
        return registered

    @property
    def plugins(self) -> typing.Iterable[PluginSpec]:
        """
        Yields all loaded artifacts specifications.
        This method provides an iterable access to all artifacts that have been
        loaded and stored in the internal _plugins dictionary.
        Yields
        ------
        PluginSpec
            Individual plugin specification objects from the internal plugins collection.
        """

        yield from self._plugins.values()

    def __getitem__(self, item: str) -> PluginSpec:
        return self._plugins[item]

    def __contains__(self, item):
        return item in self._plugins

    def __len__(self):
        return len(self._plugins)
