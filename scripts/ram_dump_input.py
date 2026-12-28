"""
A phone's RAM dump given as the input (-t ram, or "RAM dump" in the window).

The dump is read where it is: data/ gets a link to it, not a copy, so the report names it
by its file name and an 8 to 12 GB dump is not copied before it is read. Where a link
cannot be made (Windows without the right to make one), it is copied, and the log says so.
Only the artifacts made for RAM dumps are handed it: they name it with a pattern under
ANDROID_RAM_DUMP/. Every other pattern finds nothing.

The path such an artifact is handed is the evidence itself, not a copy: it must open it
read-only (scripts/android_memory opens it with mmap.ACCESS_READ).
"""

import os
from shutil import copy2

from scripts.ilapfuncs import logfunc
from scripts.search_files import FileInfo, FileSeekerFile

RAM_DUMP_PREFIX = 'ANDROID_RAM_DUMP/'


class FileSeekerRamDump(FileSeekerFile):
    """The dump, for the patterns of the RAM dump artifacts, whatever its extension."""

    def __init__(self, file_path, data_folder):
        FileSeekerFile.__init__(self, file_path, data_folder)
        self.linked = None                  # True once the dump is linked, False once copied

    def search(self, filepattern, return_on_first_hit=False, force=False):
        if filepattern in self.searched and not force:
            return self.searched[filepattern]
        found = []
        if self.single_file_basename and filepattern.startswith(RAM_DUMP_PREFIX):
            staged = self._stage()
            if staged:
                found = [staged]
        self.searched[filepattern] = found
        return found

    def _stage(self):
        source = self.single_file_abs_path
        if source in self.copied:
            return self.copied[source]
        dest = self._unique_data_path(os.path.join(self.data_folder, self.single_file_basename), source,
                                      hash_source=self.single_file_basename)
        try:
            os.makedirs(os.path.dirname(dest) or self.data_folder, exist_ok=True)
            try:
                os.symlink(source, dest)
                self.linked = True
            except (OSError, NotImplementedError) as ex:
                logfunc(f'RAM dump: could not link {self.single_file_basename} into the report ({ex}); '
                        'copying it instead')
                copy2(source, dest)
                self.linked = False
        except OSError as ex:
            self._say_not_staged(source, f'RAM dump: could not stage {self.single_file_basename}: {ex}')
            return None
        # The file name is all that places this input in the evidence; the folder it sits in
        # is the examiner's, not the device's. Its times are those of the examiner's copy, so
        # none are recorded (0, as for a media item with no staged file).
        self.file_infos[dest] = FileInfo(self.single_file_basename, 0, 0)
        self.copied[source] = dest
        logfunc(f'RAM dump: {self.single_file_basename} is read in place, through a link in the report\'s data folder'
                if self.linked else f'RAM dump: {self.single_file_basename} is read from a copy in the report\'s data folder')
        return dest
