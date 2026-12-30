__artifacts_v2__ = {
    "fossify_gallery_media": {
        "name": "Fossify Gallery - Media",
        "description": "Parses the media index kept by the Fossify Gallery Android app and its Simple Mobile Tools predecessor.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per entry in the media table of databases/gallery.db, and one for each file in the "
                 "app's recycle bin folder that no entry names. Those have only Media, Filename, Full "
                 "Path and Android User; no image in sample_data has one. This table is the app's own "
                 "index of media files, and it carries a Favorite flag, a recycle bin deletion "
                 "time and a recorded date taken. Each row carries the Filename and Full Path as "
                 "stored, the Type, the Size in bytes, the Video Duration as stored (unit not established), the "
                 "Favorite flag, and three times. Type is decoded from the app's media-type "
                 "constants, 1 image, 2 video, 4 GIF, 8 raw, 16 SVG, 32 portrait (Constants.kt "
                 "at FossifyOrg/Gallery b28299dc33821eee8d108a9880ce87876cf31443); on the tested "
                 "files it was image on every row. Video Duration is 0 for a still image and was "
                 "0 on every tested row. Deleted is set from deleted_ts; on the tested device it "
                 "was non-zero on the file moved to the app's recycle bin, and that file's Full "
                 "Path was stored with a recycle_bin/ prefix, so a non-empty Deleted value marks "
                 "a file the app placed in its recycle bin. Media shows the file the row names when the "
                 "extraction holds it. For a file in the recycle bin that is the copy the app keeps "
                 "in its own files folder, under the original path (movePathsInRecycleBin, "
                 "https://github.com/FossifyOrg/Gallery/blob/b28299dc33821eee8d108a9880ce87876cf31443/app/src/main/kotlin/org/fossify/gallery/extensions/Activity.kt#L346-L389). "
                 "A blank Media means that no file was found at that path, not that none existed. Date Taken, Last Modified and "
                 "Deleted are all Unix milliseconds and are reported as UTC; on the tested "
                 "device the deletion time 18:00 UTC matched the device's 2:00 PM local action. "
                 "The Favorite flag was confirmed against a favourited file, and the deleted "
                 "state against a file moved to the recycle bin. Three related tables, "
                 "favorites, date_takens and directories, are not parsed here. The app is the "
                 "maintained successor to Simple "
                 "Mobile Tools Gallery and uses the identical schema, so the paths cover both "
                 "org.fossify.gallery (tested) and com.simplemobiletools.gallery.pro (same schema, from the "
                 "shared source, not exercised here).",
        "paths": (
            '*/org.fossify.gallery/databases/gallery.db*',
            '*/com.simplemobiletools.gallery.pro/databases/gallery.db*',
            '*/org.fossify.gallery/files/storage/*',
            '*/com.simplemobiletools.gallery.pro/files/storage/*',
        ),
        "output_types": "standard",
        "artifact_icon": "image",
        "sample_data": {
            "emu_a15_oss_v2": "Android 15 | org.fossify.gallery vc 28 | 3 rows; one favourited, one recycle-bin deletion, one ordinary file",
        },
    }
}

import os
import re

from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc, get_sqlite_db_records
from scripts.artifacts.storagePathViews import android_user, canonical_path, shared_storage_files, unique_files

DB_SUFFIX = 'databases/gallery.db'
# The prefix full_path carries for a file moved to the recycle bin (RECYCLE_BIN in Constants.kt, below).
BIN_FOLDER = re.compile(r'(?:org\.fossify\.gallery|com\.simplemobiletools\.gallery\.pro)/files/storage/')
RECYCLE_BIN = 'recycle_bin/'

# Constants.kt at FossifyOrg/Gallery b28299dc33821eee8d108a9880ce87876cf31443.
MEDIA_TYPES = {1: 'Image', 2: 'Video', 4: 'GIF', 8: 'Raw', 16: 'SVG', 32: 'Portrait'}


def _db_files(context):
    return [str(f).replace('\\', '/') for f in unique_files(context)
            if str(f).replace('\\', '/').endswith(DB_SUFFIX)]


def _ms(value):
    if not value:
        return ''
    try:
        return convert_unix_ts_to_utc(int(value) // 1000)
    except (TypeError, ValueError):
        return ''


def _recycled_files(context):
    """{storage key: path} of the files in the app's recycle bin, under its own files folder."""
    omitted = {}
    files = {str(f): str(f) for f in unique_files(context, snapshot_copies=omitted)}
    # A snapshot copy left out as identical is still what the snapshot's own database names.
    return {canonical_path(context.get_relative_path(f))[0]: kept
            for f, kept in {**files, **omitted}.items() if os.path.isfile(kept) and DB_SUFFIX not in f}


def _media(context, db_path, full_path, recycled, used):
    """The picture or video a row names: the recycle bin copy, or the file in shared storage."""
    if full_path.startswith(RECYCLE_BIN):
        app = canonical_path(context.get_relative_path(db_path))[0].rsplit('/databases/', 1)[0]
        found = recycled.get(f'{app}/files/{full_path[len(RECYCLE_BIN):]}')
        used.add(found)
    else:
        found = next(iter(shared_storage_files(context, full_path)), None)
    return (check_in_media(found, os.path.basename(full_path)) or '') if found else ''


def _type(value):
    if value in MEDIA_TYPES:
        return MEDIA_TYPES[value]
    return f'{value} (as stored)'


@artifact_processor
def fossify_gallery_media(context):
    query = '''SELECT filename, full_path, type, size, video_duration, is_favorite,
                      deleted_ts, date_taken, last_modified
               FROM media ORDER BY deleted_ts DESC, filename'''
    data_list = []
    sources = []
    recycled = _recycled_files(context)
    used = set()
    for db_path in _db_files(context):
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        for r in records:
            favorite = 'Yes' if r[5] else 'No'
            data_list.append((
                _ms(r[7]), _ms(r[6]), _ms(r[8]), _media(context, db_path, r[1] or '', recycled, used), r[0] or '',
                r[1] or '', _type(r[2]), r[3],
                r[4], favorite, android_user(context.get_relative_path(db_path)),
            ))
        if db_path not in sources:
            sources.append(db_path)

    # A file in the recycle bin folder that no record names still gets a row.
    for path in sorted(set(recycled.values()) - used):
        relative = str(context.get_relative_path(path)).replace('\\', '/')
        name = relative.rsplit('/', 1)[-1]
        below = BIN_FOLDER.split(relative, maxsplit=1)[-1]
        data_list.append(('', '', '', check_in_media(path, name) or '', name, f'{RECYCLE_BIN}storage/{below}', '', '', '',
                          '', android_user(relative)))
        sources.append(path)

    data_headers = (
        ('Date Taken', 'datetime'), ('Deleted', 'datetime'), ('Last Modified', 'datetime'), ('Media', 'media'), 'Filename', 'Full Path', 'Type',
        'Size (bytes)', 'Video Duration',
        'Favorite', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
