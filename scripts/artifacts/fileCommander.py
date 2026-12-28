__artifacts_v2__ = {
    "file_commander_recycle_bin": {
        "name": "File Commander Recycle Bin",
        "description": "Entries in File Commander's recycle bin store (TrashBin.db), with the original name and location recorded for each",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss_v17": "File Commander 10.7.54240 | 1 row",
        },
        "notes": ("One row per row of trash_entries in com.mobisystems.fileman/databases/TrashBin.db, "
                  "joined to trash_folders on trash_folder_id, which supplies the folder parts of Trash "
                  "Path (built). On the tested device the file sent to the Recycle Bin was stored under a "
                  "new name: Original Name, Original Location and Name In Trash are the columns "
                  "original_name, original_location and name_in_trash. On the tested device a file with "
                  "the Name In Trash value was present in the app's trash folder. That mapping is one the "
                  "store recorded, not a match on size or time. Trash Path (built) is built by the parser "
                  "from root_path, relative_path and Name In Trash, joined with slashes; trailing slashes "
                  "on the two folder parts are removed. The parser does not check that a file exists at "
                  "that path. If an entry has no matching trash_folders row, the value holds only a slash "
                  "and the name; that case was not exercised. Entry ID is trash_entries._id as stored, "
                  "and within each TrashBin.db rows are listed by it, smallest first. Whether a larger id "
                  "means a later deletion was not established: only one entry was present on the tested "
                  "device. Measured on the tested device by creating a file, deleting it through the app "
                  "to the Recycle Bin: the row named the original path under Download, the file was "
                  "present in the app's trash folder under a new name, and the image's build record "
                  "states that its bytes and modification time were unchanged. The original file is no "
                  "longer on the image, so this cannot be measured again from it. In the schema read from "
                  "the tested install, neither table has a time column, so a row does not say when the "
                  "deletion happened. Whether a delete that bypasses the Recycle Bin writes a row here "
                  "was not established."),
        "paths": ('*/com.mobisystems.fileman/databases/TrashBin.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "trash-2",
    },
    "file_commander_favorites": {
        "name": "File Commander Bookmarks",
        "description": "Rows of the bookmarks table in File Commander's bookmarks.db",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss_v17": "File Commander 10.7.54240 | 0 rows",
        },
        "notes": (("One row per row of the bookmarks table in "
                   "com.mobisystems.fileman/databases/bookmarks.db. The table declares a column named time "
                   "as INTEGER. Time (as stored) is that integer as the store holds it, not converted: "
                   "neither its unit nor what it marks is established, because no row was available on the "
                   "tested device and the app's code was not read for this. Within each bookmarks.db, rows "
                   "are listed from the largest stored time value to the smallest. Rows with no time value "
                   "come last. This produced no rows on the tested device: the bookmarks table was empty. "
                   "The image's build record states that on the tested install the Favorites feature "
                   "required the paid tier, and no favorite was added. That the Favorites action is what "
                   "writes this table was not established: no populated row was available and the app's "
                   "code was not read for this. On the tested install the database and the empty bookmarks "
                   "table were present; what causes the app to create them was not established. An empty "
                   "result therefore does not show that no favorite or bookmark was ever set in the app. "
                   "The columns are reported as the store holds them, with one change: a NULL in Time, "
                   "Name, URI or Extension is shown as an empty cell. No populated example was available "
                   "to check the columns against. Header names follow the column names; what each flag "
                   "means and the unit of Size were not established.")),
        "paths": ('*/com.mobisystems.fileman/databases/bookmarks.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "star",
    },
}

import os

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records
from scripts.artifacts.storagePathViews import android_user, unique_files

TRASH_DB = 'databases/TrashBin.db'
BOOKMARKS_DB = 'databases/bookmarks.db'


def _files(context, suffix):
    """Storage-view collapsed files whose path ends in suffix, directories excluded."""
    out = []
    for found in unique_files(context):
        path = str(found).replace('\\', '/')
        if path.endswith(suffix) and not os.path.isdir(found):
            out.append(found)
    return out


def _join(root, relative, name):
    """Rebuild the on-disk location of a trashed file from the parts the store holds."""
    root = (root or '').rstrip('/')
    relative = (relative or '')
    if relative and not relative.startswith('/'):
        relative = '/' + relative
    relative = relative.rstrip('/')
    if not name:
        return f'{root}{relative}'
    return f'{root}{relative}/{name}'


@artifact_processor
def file_commander_recycle_bin(context):
    query = '''SELECT e._id, e.original_name, e.original_location, e.name_in_trash,
                      f.root_path, f.relative_path
               FROM trash_entries e
               LEFT JOIN trash_folders f ON f._id = e.trash_folder_id
               ORDER BY e._id'''
    data_list = []
    sources = []
    for db_path in _files(context, TRASH_DB):
        records = get_sqlite_db_records(db_path, query)
        for r in records:
            data_list.append((r[0], r[1] or '', r[2] or '', r[3] or '',
                              _join(r[4], r[5], r[3]),
                              android_user(context.get_relative_path(db_path))))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = (
        ('Entry ID', 'number'), 'Original Name', 'Original Location', 'Name In Trash',
        'Trash Path (built)', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def file_commander_favorites(context):
    query = '''SELECT time, name, uri, ext, isDir, size, isShared, isSynced,
                      isAvailableOffline, is_user_deleted
               FROM bookmarks ORDER BY time DESC'''
    data_list = []
    sources = []
    for db_path in _files(context, BOOKMARKS_DB):
        records = get_sqlite_db_records(db_path, query)
        for r in records:
            data_list.append(('' if r[0] is None else r[0], r[1] or '', r[2] or '', r[3] or '', r[4], r[5],
                              r[6], r[7], r[8], r[9], android_user(context.get_relative_path(db_path))))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = (
        'Time (as stored)', 'Name', 'URI', 'Extension', 'Is Directory', 'Size',
        'Is Shared', 'Is Synced', 'Available Offline', 'User Deleted', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
