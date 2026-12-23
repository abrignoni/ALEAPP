__artifacts_v2__ = {
    "filemanagerplus_recent_folders": {
        "name": "Cx File Explorer and File Manager+ Recent Folders",
        "description": "Folders last open in these file managers, and folders where a file was opened, cut "
                       "or copied, with the time",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss_v16": "Cx File Explorer 2.7.8 and File Manager+ 3.8.3 | 8 rows",
            "emu_a15_oss_v17": "Cx File Explorer 2.7.8 and File Manager+ 3.8.3 | 8 rows",
        },
        "notes": "One row per entry in shared_prefs/last_visited.xml. Kind of Record says which of "
                 "the two lists it comes from, and the meaning of each is from the code of both "
                 "apps (File Manager+ 3.8.3 and Cx File Explorer 2.7.8). Last folder open is the "
                 "folder last open in each location of the app, such as Images or Downloads; the "
                 "app keeps one per location and updates its time. Folder of an action is the "
                 "folder that was open when a file was opened from it, when files in it were cut "
                 "or copied, or when another of the app's file operations was started there; which "
                 "of these it was is not recorded. The app keeps the last nine folders, one entry "
                 "each with its latest time, and this file does not hold the name of the file: "
                 "Opened Files and Favorites has it for File Manager+. Time is the phone's clock "
                 "when the entry was written, in Unix milliseconds, shown as UTC. An entry the "
                 "person pinned has no time. When File Manager+ loads the Last folder open list it "
                 "drops entries older than one hour, and Cx File Explorer those older than three "
                 "days, unless pinned. A path of / is the top of a location, not of the phone's "
                 "storage.",
        "paths": ('*/com.cxinventor.file.explorer/shared_prefs/last_visited.xml',
                  '*/com.alphainventor.filemanager/shared_prefs/last_visited.xml'),
        "output_types": "standard",
        "artifact_icon": "folder",
    },
    "filemanagerplus_opened_files": {
        "name": "Cx File Explorer and File Manager+ Opened Files and Favorites",
        "description": "Files opened from File Manager+ and the folders they were in, and the "
                       "favorites of both file managers, with the time",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss_v16": "Cx File Explorer 2.7.8 and File Manager+ 3.8.3 | 8 rows",
            "emu_a15_oss_v17": "Cx File Explorer 2.7.8 and File Manager+ 3.8.3 | 8 rows",
        },
        "notes": "One row per row of the bookmarks table. Kind of Record is from the code of both "
                 "apps (File Manager+ 3.8.3 and Cx File Explorer 2.7.8): type 2 is a favorite and "
                 "type 3 is the history; any other type is shown as stored. File Manager+ writes a "
                 "history row for a file when the file is opened from the app, and one for the "
                 "folder it was opened from. It also writes the folder's row when files in the "
                 "folder are cut or copied, or when another of the app's file operations is "
                 "started there, and which of these it was is not recorded. Each file or folder "
                 "has one history row, whose time moves to the latest use, so earlier uses are not "
                 "listed. It keeps up to 200 history rows and removes the oldest, and writes them "
                 "only while its show_history setting is on, which is the default. In Cx File "
                 "Explorer 2.7.8 nothing in the code turns the history on, and on the tested "
                 "images it held favorites only. A missing row does not show that a file was not "
                 "opened. The history says the app was asked to open the file, not how long it was "
                 "open or in which app. Time is the phone's clock in Unix milliseconds, shown as "
                 "UTC: for a history row the use, for a favorite when it was added. The code of "
                 "both apps adds DCIM (named Camera), Movies, Music and a backups folder as "
                 "favorites when first set up, so those are not a person's choice. On the tested "
                 "images the first three were present and the backups folder was not. Whether a "
                 "row remains after its file is removed was not tested.",
        "paths": ('*/com.cxinventor.file.explorer/databases/com.alphainventor.filemanager*',
                  '*/com.alphainventor.filemanager/databases/com.alphainventor.filemanager*'),
        "output_types": "standard",
        "artifact_icon": "file-text",
    },
    "filemanagerplus_thumbnails": {
        "name": "Cx File Explorer and File Manager+ Cached Thumbnails",
        "description": "Thumbnail images recovered from these file managers' cache",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss_v16": "Cx File Explorer 2.7.8 and File Manager+ 3.8.3 | 29 rows",
            "emu_a15_oss_v17": "Cx File Explorer 2.7.8 and File Manager+ 3.8.3 | 0 rows",
        },
        "notes": "One row per cached thumbnail under "
                 "Android/data/<package>/cache/thumbnail336x336/ on shared storage. Cx File "
                 "Explorer and File Manager+ use the same folder layout, so both are read here and "
                 "the App column is taken from the package segment of the path. The cached file is "
                 "reported as stored and its format is not tested by this module. A cached "
                 "thumbnail shows the app made a thumbnail for some item; whether it was displayed "
                 "to a person is not established. It can outlive the file it was made from: on the "
                 "tested device one whose source was no longer anywhere on shared storage was "
                 "still cached. The app also prunes: deleting a source image and then running the "
                 "app removed that file's thumbnail. An absent thumbnail supports no conclusion "
                 "either way. Kind is taken from the containing directory: dir_image, dir_video or "
                 "dir_audio. Any other directory gives a blank Kind. On emu_a15_oss_v16, 10 of the "
                 "29 rows were in dir_image and 19 in a directory named local. The cache file name "
                 "does not reverse to a path and no path is claimed here. File times are not "
                 "reported, because what a cache file's modification time marks was not tested. "
                 "Android User is the user whose shared storage holds the file.",
        "paths": ('*/Android/data/com.cxinventor.file.explorer/cache/thumbnail*/*/*',
                  '*/Android/data/com.alphainventor.filemanager/cache/thumbnail*/*/*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "image",
    },
    "filemanagerplus_scanned_folders": {
        "name": "Cx File Explorer and File Manager+ Scanned Folders",
        "description": "Folders in these file managers' scan index, with how many files of each type they held "
                       "and the newest file",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss_v16": "Cx File Explorer 2.7.8 and File Manager+ 3.8.3 | 90 rows",
            "emu_a15_oss_v17": "Cx File Explorer 2.7.8 and File Manager+ 3.8.3 | 91 rows",
        },
        "notes": "One row for each folder and file type in the app's scan index, the scanfile "
                 "files in Android/data/<package>/files/ on shared storage. Fields are named from "
                 "the code of both apps (File Manager+ 3.8.3 and Cx File Explorer 2.7.8), which "
                 "write the same format. For each folder the app writes its path, the folder's own "
                 "modified time, whether it holds a .nomedia and a .hidden file, and one summary "
                 "for each type of file it found: the type, how many files, their total size, and "
                 "the time and name of the newest one whose name does not start with a dot. A "
                 "folder with several types gives several rows, and one with none gives one row "
                 "with the file columns blank. The two flags are shown as stored and can read "
                 "null. Folder Modified is the folder's time at the scan, not the time of the "
                 "scan, which is not recorded. The app scans by itself: a row is not proof a "
                 "person opened the folder. Newest File and its time come from the index, so they "
                 "can name a file that has since been removed. Whether a record remains after its "
                 "folder is removed was not tested. A line that does not match this format is "
                 "skipped and the run log says how many. The app keeps a full and a fast index, "
                 "and one more pair for an SD card. The code also names scanfile_new.full, which "
                 "was not on the tested images. The same row in several of them is listed once, "
                 "and Scan File names each one it is in. App is taken from the package segment of "
                 "the path, and Android User from the shared storage that holds the index.",
        "paths": ('*/Android/data/com.cxinventor.file.explorer/files/scanfile*',
                  '*/Android/data/com.alphainventor.filemanager/files/scanfile*'),
        "output_types": "standard",
        "artifact_icon": "folder",
    },
}

import json
import os
import re
import sqlite3
import urllib.parse
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import (artifact_processor, check_in_media, convert_unix_ts_to_utc,
                               get_sqlite_db_records, logfunc)
from scripts.artifacts.storagePathViews import android_user, unique_files

APPS = {
    'com.cxinventor.file.explorer': 'Cx File Explorer',
    'com.alphainventor.filemanager': 'File Manager+',
}
RECENT_LISTS = {
    'LAST_VISITED_BOOKMARKS': 'Last folder open',
    'ACTION_HISTORY_BOOKMARKS': 'Folder of an action',
}
BOOKMARK_TYPES = {2: 'Favorite', 3: 'History'}
KINDS = {'dir_image': 'Image', 'dir_video': 'Video', 'dir_audio': 'Audio'}


def _app_of(path):
    """The app name from the package segment of the path, blank when no package matches.

    Keyed on a whole path segment so a package name appearing as a substring elsewhere
    cannot claim the row; the two apps share a database file name, so the segment is the
    only safe anchor.
    """
    segments = path.split('/')
    for package, name in APPS.items():
        if package in segments:
            return name
    return ''


def _files(context, test):
    return [str(f).replace('\\', '/') for f in unique_files(context)
            if test(str(f).replace('\\', '/'))]


def _shared_user(context, path):
    """The Android user of a path on shared storage: media/<user>/Android or emulated/<user>/Android."""
    match = re.search(r'/(?:media|emulated)/(\d+)/Android/data/', f'/{context.get_relative_path(path)}'.replace('\\', '/'))
    return match.group(1) if match else ''


def _ms(value):
    try:
        value = int(value)
        return convert_unix_ts_to_utc(value / 1000) if value > 0 else ''
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _summary(raw):
    """(type, count, total size, newest file's time, newest file's name) of TYPE/COUNT/SIZE/MODIFIED/NAME."""
    parts = raw.decode('utf-8', 'replace').split('/', 4)
    if len(parts) < 5 or not all(part.isdigit() for part in parts[1:4]):
        return None
    # The app writes the name "null" when every file of the type has a name starting with a dot
    name = '' if parts[4] == 'null' and parts[3] == '0' else urllib.parse.unquote(parts[4])
    return parts[0], int(parts[1]), int(parts[2]), _ms(parts[3]), name


@artifact_processor
def filemanagerplus_thumbnails(context):
    data_list = []
    sources = []
    for path in _files(context, lambda p: '/cache/thumbnail' in p and _app_of(p)):
        if os.path.isdir(path):
            continue
        name = os.path.basename(path)
        kind = KINDS.get(os.path.basename(os.path.dirname(path)), '')
        media = check_in_media(path, name)
        data_list.append((
            _app_of(path), kind, name, media or '', _shared_user(context, path)))
        if path not in sources:
            sources.append(path)

    data_headers = ('App', 'Kind', 'Cache Name', ('Thumbnail', 'media'), 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def filemanagerplus_scanned_folders(context):
    rows = {}
    sources = []
    skipped = 0
    for path in _files(context, lambda p: '/files/scanfile' in p and _app_of(p)):
        if os.path.isdir(path):
            continue
        try:
            with open(path, 'rb') as handle:
                raw = handle.read()
        except OSError as error:
            logfunc(f'File Manager: could not read {os.path.basename(path)}: {error}')
            continue
        sources.append(path)
        # The first line is a short header; each line after it is one folder whose
        # fields are separated by NUL, not by whitespace.
        for record in raw.split(b'\n')[1:]:
            if not record.strip(b'\x00'):
                continue
            parts = record.split(b'\x00')
            summaries = [_summary(part) for part in parts[4:] if part]
            if len(parts) < 4 or not parts[1].isdigit() or None in summaries:
                skipped += 1
                continue
            for summary in summaries or [('', '', '', '', '')]:
                row = (_ms(parts[1]), _app_of(path),
                       urllib.parse.unquote(parts[0].decode('utf-8', 'replace')), *summary,
                       parts[2].decode('utf-8', 'replace'), parts[3].decode('utf-8', 'replace'),
                       _shared_user(context, path))
                names = rows.setdefault(row, [])
                if os.path.basename(path) not in names:
                    names.append(os.path.basename(path))

    if skipped:
        logfunc(f'File Manager: {skipped} scan record(s) did not match the expected shape')
    data_list = [(*row[:-1], ', '.join(sorted(names)), row[-1]) for row, names in rows.items()]
    data_list.sort(key=lambda row: str(row[0]), reverse=True)
    data_headers = (
        ('Folder Modified', 'datetime'), 'App', 'Folder', 'File Type', 'Files', 'Total Size (bytes)',
        ('Newest File Modified', 'datetime'), 'Newest File', 'Has .nomedia', 'Has .hidden', 'Scan File',
        'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def filemanagerplus_recent_folders(context):
    data_list = []
    sources = []
    for path in _files(context, lambda p: p.endswith('/shared_prefs/last_visited.xml') and _app_of(p)):
        try:
            values = {node.get('name'): node.text for node in ET.parse(path).getroot()}
        except (OSError, ET.ParseError) as error:
            logfunc(f'File Manager: could not read {os.path.basename(path)}: {error}')
            continue
        sources.append(path)
        for key, kind in RECENT_LISTS.items():
            try:
                entries = json.loads(values.get(key) or '[]')
                data_list.extend((
                    _ms(entry.get('time_millis')), _app_of(path), kind, entry.get('path') or '',
                    entry.get('name') or '', entry.get('location') or '',
                    android_user(context.get_relative_path(path))) for entry in entries)
            except (AttributeError, TypeError, ValueError) as error:
                logfunc(f'File Manager: could not read {key}: {type(error).__name__}')
    data_headers = (('Time', 'datetime'), 'App', 'Kind of Record', 'Folder', 'Location Name',
                    'Location (as stored)', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def filemanagerplus_opened_files(context):
    data_list = []
    sources = []
    for path in _files(context, lambda p: p.endswith('/databases/com.alphainventor.filemanager') and _app_of(p)):
        sources.append(path)
        user = android_user(context.get_relative_path(path))
        try:
            for timestamp, kind, folder, name, item, location in get_sqlite_db_records(path, '''
                    SELECT timestamp, type, is_directory, display_name, path, location_name
                    FROM bookmarks ORDER BY timestamp DESC'''):
                data_list.append((_ms(timestamp), _app_of(path), BOOKMARK_TYPES.get(kind, kind),
                                  'Folder' if folder else 'File', item, name, location, user))
        except sqlite3.DatabaseError as error:
            logfunc(f'File Manager: could not read all of {context.get_relative_path(path)}: {error}')
    data_headers = (('Time', 'datetime'), 'App', 'Kind of Record', 'Item', 'Path', 'Favorite Name',
                    'Location (as stored)', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
