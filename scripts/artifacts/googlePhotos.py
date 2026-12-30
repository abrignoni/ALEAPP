__artifacts_v2__ = {
    "googlePhotosLockedFolder": {
        "name": "Google Photos - Locked Folder",
        "description": "Locked Folder media records in Google Photos, with the private media file where available.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-02",
        "category": "Photos & Media",
        "notes": "Local and remote rows identify their source table and account database. Captured UTC reads "
                 "utc_timestamp. Added, First Backup and Server Creation read the corresponding Unix millisecond "
                 "fields when populated. Capture Timestamp (stored ms) keeps the separate capture_timestamp value: "
                 "on the tested image it equalled utc_timestamp plus timezone_offset. Added is the stored "
                 "added_timestamp; the action setting it was not independently established. A file in mars_files "
                 "with no matching local record is listed separately. Local records are matched to the full "
                 "private path in the same app storage, allowing equivalent Android storage views. When a "
                 "40-character hexadecimal fingerprint is present, the file must also match it by SHA-1. "
                 "The JPEG on the tested image matched by path, size and SHA-1. Missing media leaves the record "
                 "in the report. Both tested images had empty remote_locked_media tables. The remote output was "
                 "exercised with a constructed record. account_locked_folder_metadata contains sync bookkeeping. "
                 "The Cellebrite CTF 2025 walkthrough identified the mars_files directory.",
        "paths": ('*/com.google.android.apps.photos/databases/gphotos*.db*',
                  '*/com.google.android.apps.photos/files/mars_files/*'),
        "output_types": "all",
        "artifact_icon": "photo",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 1 row with media",
        },
    },
    "googlePhotosCollections": {
        "name": "Google Photos - Collections",
        "description": "Google Photos collection titles, stored item totals, dates and identifiers.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "category": "Photos & Media",
        "notes": "One row per collections record. Total Items is the app's count. Start and End "
                 "are the stored collection range. Zero and missing time values are blank. The empty collection "
                 "in the tested image had zero for both ends of the range. Hidden and Soft Deleted "
                 "are the stored flag values. Use Soft Deleted to filter by collections.is_soft_deleted "
                 "and Narrative to search the text in collections.narrative alongside the title. "
                 "Soft Deleted held one value (0) throughout the tested image, and Narrative was empty. "
                 "On that image, Collection Media Key matched remote_media.collection_id for the member "
                 "rows, and each populated Cover Media Key matched remote_media.remote_media_key. For "
                 "all 34 populated collections, Total Items matched the member count and Start and End "
                 "matched the earliest and latest member utc_timestamp when truncated to whole seconds. "
                 "Source identified in the Cellebrite CTF 2026 walkthrough, Dragna question 19.",
        "paths": ('*/com.google.android.apps.photos/databases/gphotos*.db*',),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {"dragna_pixel9a_a16": "Android 16 | com.google.android.apps.photos vc 52514915 | 35 rows"},
    },
    "get_googlePhotos": {
        "name": "Google Photos - Local Media",
        "description": "Local media indexed by Google Photos (gphotos*.db local_media)",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2021-04-14",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Timezone Offset (hours, truncated) is the stored timezone_offset value divided "
                 "by 3,600,000, that is read as milliseconds and reported in whole hours with the "
                 "remainder truncated. A +5:30 offset therefore renders as 5."
                 " Timestamp, Trashed Timestamp and Purge Timestamp are the utc_timestamp, trash_timestamp "
                 "and purge_timestamp values read as Unix milliseconds, cut to whole seconds and written "
                 "as UTC; LAVA shows them in the time zone set in LAVA. Captured Timestamp is the capture_timestamp value read the same way and shown "
                 "as text with no time zone: it is not converted to UTC or to the time zone set in LAVA. On "
                 "every tested image that held rows, it equals utc_timestamp plus the stored "
                 "timezone_offset, so it reads as the capture time at the stored offset. Whether a stored "
                 "offset of 0 is a real offset or means none was recorded is not established. No "
                 "source for the unit is recorded here.",
        "paths": ('*/com.google.android.apps.photos/databases/gphotos*.db*',),
        "output_types": "all",
        "artifact_icon": "photo",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.photos vc 50280016 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.photos vc 36652547 | 64 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.photos vc 51832862 | 25 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.photos vc 50765150 | 468 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.photos vc 48906608 | 202 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.photos vc 50989980 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.photos vc 51079548 | 24 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.photos vc 48388495 | 336 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.photos vc 48388511 | 204 rows",
            "russell_a14": "Android 14 | com.google.android.apps.photos | 659 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.photos vc 49358716 | 8 rows",
        },
    },
    "get_googlePhotos_remote": {
        "name": "Google Photos - Remote Media",
        "description": "Media records in the Google Photos remote_media table (gphotos*.db)",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2021-04-14",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Timezone Offset (hours, truncated) is the stored timezone_offset value divided "
                 "by 3,600,000, that is read as milliseconds and reported in whole hours with the "
                 "remainder truncated. A +5:30 offset therefore renders as 5.\n"
                 "Upload Status is the remote_media.upload_status value as stored. Its meaning is not "
                 "established. It held one value on every row of the tested images.\n"
                 "Remote URL is the remote_media.remote_url value with the text '=s0-d' removed "
                 "where it occurs, so it is not shown exactly as stored.\n"
                 "Android User is the Android user id read from the storage path of the gphotos database the "
                 "row came from, so one Android user's rows are kept apart from another's; on russell_a14 "
                 "user 0 holds 387 rows and user 10 holds 65. Source is that database's file name. A user can "
                 "have more than one gphotos*.db; what the number in the name distinguishes is not "
                 "established. On russell_a14 only the gphotos0.db files carried remote rows, the gphotos-1.db "
                 "files holding none.\n"
                 " Timestamp is the utc_timestamp value read as Unix milliseconds, cut to whole seconds "
                 "and written as UTC; LAVA shows it in the time zone set in LAVA. Captured Timestamp is the capture_timestamp value read the same way "
                 "and shown as text with no time zone: it is not converted to UTC or to the time "
                 "zone set in LAVA. On every tested image that held rows, and on all 452 rows of russell_a14, it equals utc_timestamp plus the stored "
                 "timezone_offset, so it reads as the capture time at the stored offset. Whether a stored "
                 "offset of 0 is a real offset or means none was recorded is not established. No "
                 "source for the unit is recorded here.",
        "paths": ('*/com.google.android.apps.photos/databases/gphotos*.db*',),
        "output_types": "all",
        "artifact_icon": "photo",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.photos vc 50280016 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.photos vc 36652547 | 24 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.photos vc 51832862 | 23 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.photos vc 50765150 | 645 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.photos vc 48906608 | 204 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.photos vc 50989980 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.photos vc 51079548 | 7 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.photos vc 48388495 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.photos vc 48388511 | 98 rows",
            "russell_a14": "Android 14 | com.google.android.apps.photos | 452 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.photos vc 49358716 | 3 rows",
        },
    },
    "get_googlePhotos_shared": {
        "name": "Google Photos - Shared Media",
        "description": "Shared media indexed by Google Photos (gphotos*.db shared_media)",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2021-04-14",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Timezone Offset (hours, truncated) is the stored timezone_offset value divided "
                 "by 3,600,000, that is read as milliseconds and reported in whole hours with the "
                 "remainder truncated. A +5:30 offset therefore renders as 5.\n"
                 "Upload Status is the shared_media.upload_status value as stored. Its meaning is not "
                 "established.\n"
                 "Remote URL is the shared_media.remote_url value with the text '=s0-d' removed "
                 "where it occurs, so it is not shown exactly as stored.\n"
                 "Android User is the Android user id read from the storage path of the gphotos database the "
                 "row came from. No tested image held shared_media rows for more than one Android user, so the "
                 "split between users is unexercised. Source is that database's file name; what the number in "
                 "the name distinguishes is not established.\n"
                 " Timestamp is the utc_timestamp value read as Unix milliseconds, cut to whole seconds "
                 "and written as UTC; LAVA shows it in the time zone set in LAVA. Captured Timestamp is the capture_timestamp value read the same way "
                 "and shown as text with no time zone: it is not converted to UTC or to the time "
                 "zone set in LAVA. On the 6 rows of the one tested image that held any it equals utc_timestamp plus the stored "
                 "timezone_offset, so it reads as the capture time at the stored offset. No "
                 "source for the unit is recorded here.",
        "paths": ('*/com.google.android.apps.photos/databases/gphotos*.db*',),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.photos vc 50280016 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.photos vc 36652547 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.photos vc 51832862 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.photos vc 50765150 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.photos vc 48906608 | 6 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.photos vc 50989980 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.photos vc 51079548 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.photos vc 48388495 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.photos vc 48388511 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.apps.photos | 0 rows, shared_media empty",
            "userb2_a13": "Android 13 | com.google.android.apps.photos vc 49358716 | 0 rows",
        },
    },
    "get_googlePhotos_folders": {
        "name": "Google Photos - Backup Folders",
        "description": "Folders of local_media rows whose bucket_id is listed in the backup_folders table (gphotos*.db)",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2021-04-14",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "A row is a distinct bucket ID, folder name and folder path taken from the "
                 "local_media rows whose bucket_id is listed in the backup_folders table. A "
                 "bucket listed in backup_folders with no local_media row gives no row. Folder "
                 "Path is the local_media filepath with the file name removed. That listing does "
                 "not "
                 "establish that any file in the folder was uploaded.",
        "paths": ('*/com.google.android.apps.photos/databases/gphotos*.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "folder",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.photos vc 50280016 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.photos vc 36652547 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.photos vc 51832862 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.photos vc 50765150 | 8 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.photos vc 48906608 | 3 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.photos vc 50989980 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.photos vc 51079548 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.photos vc 48388495 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.photos vc 48388511 | 2 rows",
            "russell_a14": "Android 14 | com.google.android.apps.photos | 7 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.photos vc 49358716 | 0 rows",
        },
    },
    "get_googlePhotos_cache": {
        "name": "Google Photos - Cache",
        "description": "Google Photos disk/glide cache entries with the cached image where its file is present",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2021-04-14",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Timestamp is the journal.last_modified_time value read as Unix milliseconds, cut to whole "
                 "seconds and written as UTC; LAVA shows it in the time zone set in LAVA. No source for the "
                 "unit is recorded here, and what the time marks is not established.\n"
                 "Key is the journal.key value, a 64-character hexadecimal string that is also the name of "
                 "the cached file under cache/glide_cache.\n"
                 "Image is the glide_cache file whose name equals Key, matched within the Android user that "
                 "owns the disk_cache database, so one user's cache entry is not matched to another user's "
                 "identically named file. The match uses the live Android user of the storage path, so a "
                 "disk_cache read from a rollback snapshot resolves no image. A Key with no file in its own "
                 "user's glide_cache gives no image. On "
                 "russell_a14 user 0's 1,749 entries each resolved to a file and user 10's 418 did not, user "
                 "10's glide_cache not being present in the extraction.\n"
                 "Android User is the Android user id read from the storage path of the disk_cache database; "
                 "on russell_a14 user 0 holds 1,749 entries and user 10 holds 418, and it held one value, 0, "
                 "on every row of the single-user tested images.\n"
                 "Size is the journal.size value as stored. Pending Deletion is 'Yes' where "
                 "journal.pending_delete is 1 and blank where it is 0; it was blank on every row of the "
                 "tested images.",
        "paths": ('*/com.google.android.apps.photos/databases/disk_cache*',
                  '*/com.google.android.apps.photos/cache/glide_cache/*'),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.photos vc 50280016 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.photos vc 36652547 | 88 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.photos vc 51832862 | 166 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.photos vc 50765150 | 1833 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.photos vc 48906608 | 1058 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.photos vc 50989980 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.photos vc 51079548 | 43 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.photos vc 48388495 | 68 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.photos vc 48388511 | 704 rows",
            "russell_a14": "Android 14 | com.google.android.apps.photos | 2167 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.photos vc 49358716 | 5 rows",
        },
    },
    "get_googlePhotos_trash": {
        "name": "Google Photos - Local Trash",
        "description": "Google Photos local trash entries and the trash files still present (local_trash.db)",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2021-04-14",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Media shown here is the file still present under files/trash_files whose name matches a "
                 "local_trash.db trash_file_name, matched within the Android user that owns the database so "
                 "one user's trashed file is not matched to another user's. Nothing is carved or otherwise "
                 "recovered. No tested image held a local_trash.db row, so this is unexercised on the tested "
                 "corpus.\n"
                 "Local Path is the local_trash.db local_path value as stored.",
        "paths": ('*/com.google.android.apps.photos/databases/local_trash.db*',
                  '*/com.google.android.apps.photos/files/trash_files/*'),
        "output_types": "standard",
        "artifact_icon": "trash",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.photos vc 50280016 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.photos vc 36652547 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.photos vc 51832862 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.photos vc 50765150 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.photos vc 48906608 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.photos vc 50989980 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.photos vc 51079548 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.photos vc 48388495 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.photos vc 48388511 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.apps.photos | 0 rows, local_trash.db present and empty",
            "userb2_a13": "Android 13 | com.google.android.apps.photos vc 49358716 | 0 rows",
        },
    }
}

import datetime
import hashlib
import re
import os
import sqlite3
from contextlib import closing

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, check_in_media, \
    does_column_exist_in_db, does_table_exist_in_db, is_sqlite_sidecar, logfunc
from scripts.artifacts.storagePathViews import (android_user, canonical_path, snapshot_key, store_user,
                                                unique_files, union_view_rows)
from scripts.dumpstate_reader import epoch_ms_to_utc


def _str_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.strptime(value, '%Y-%m-%d %H:%M:%S').replace(tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError):
        return ''


def _gphotos_dbs(files_found):
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if file_found.lower().endswith('.db') and os.path.basename(file_found).startswith('gphotos'):
            yield file_found


def _col_or_blank(db_path, table, column):
    return column if does_column_exist_in_db(db_path, table, column) else f"'' as {column}"


@artifact_processor
def googlePhotosCollections(context):
    headers = (('Last Activity', 'datetime'), ('Start', 'datetime'), ('End', 'datetime'),
               ('Last View', 'datetime'), 'Album ID', 'Collection Media Key', 'Cover Media Key',
               'Title', ('Total Items', 'number'), 'Hidden', 'Soft Deleted', 'Narrative', 'Source File')
    fields = ('last_activity_time_ms', 'start', 'end', 'last_view_time_ms', 'collection_album_id',
              'collection_media_key', 'cover_item_media_key', 'title_text', 'total_items',
              'is_hidden', 'is_soft_deleted', 'narrative')
    sources = list(_gphotos_dbs(unique_files(context, keep_differing_views=True)))
    per_file = []
    for path in sources:
        rows = []
        per_file.append((path, rows))
        source = context.get_relative_path(path)
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        try:
            with closing(db):
                columns = {r[1] for r in db.execute('PRAGMA table_info(collections)')}
                if not columns:
                    logfunc(f"Google Photos collections table absent in {source}")
                    continue
                projection = {field: field if field in columns else 'NULL' for field in fields}
                if 'title' in columns:
                    projection['title_text'] = f"coalesce({projection['title_text']}, title)"
                for record in db.execute(f"SELECT {', '.join(projection.values())} FROM collections"):
                    dates = tuple(epoch_ms_to_utc(value) if value else None for value in record[:4])
                    rows.append((*dates, *record[4:], source))
        except sqlite3.DatabaseError as error:
            logfunc(f"Could not read Google Photos collections from {source}: {error}")
    return headers, union_view_rows(context, per_file, ignore=(len(headers) - 1,)), '\n'.join(sources)


_LOCKED_FOLDER = '/com.google.android.apps.photos/files/mars_files/'
_LOCKED_HEADERS = (
    ('Captured UTC', 'datetime'), ('Added', 'datetime'), ('First Backup', 'datetime'),
    ('Server Creation', 'datetime'), ('Capture Timestamp (stored ms)', 'number'), ('Timezone Offset (ms)', 'number'),
    'Record Source', 'Record ID', 'Media Key', 'File Name', 'Original Location', 'Private Path',
    'Remote URL', 'MIME Type', ('Width', 'number'), ('Height', 'number'), ('Size (bytes)', 'number'),
    ('Duration (as stored)', 'number'), ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Fingerprint (as stored)', ('Media', 'media'), 'Source File',
)
_LOCKED_FIELDS = (
    'utc_timestamp', 'added_timestamp', 'first_backup_timestamp', 'server_creation_timestamp',
    'capture_timestamp', 'timezone_offset', '_id', 'media_key', 'filename', 'original_file_location',
    'private_file_path', 'remote_url', 'mime_type', 'width', 'height', 'size_bytes', 'duration',
    'latitude', 'longitude', 'fingerprint_hex',
)


def _locked_file(source, private_path, candidates, fingerprint):
    """Select only files staged from this app instance. Never open a path from the database."""
    if not isinstance(private_path, str):
        return None
    _, marker, suffix = private_path.partition(_LOCKED_FOLDER)
    if not marker or not suffix or any(part in ('', '.', '..') for part in suffix.split('/')):
        return None
    app_dir = source.replace('\\', '/').rsplit('/databases/', 1)[0]
    evidence_path = app_dir + '/files/mars_files/' + suffix
    expected = canonical_path(evidence_path)[0]
    prefix, separator, stored_path = canonical_path(private_path)[0].partition('\x00')
    if not separator or prefix not in ('', '/'):
        return None
    _, recognized_view, expected_path = (snapshot_key(evidence_path) or expected).partition('\x00')
    if recognized_view and stored_path != expected_path:
        return None
    files = candidates.get(expected, ())
    if isinstance(fingerprint, str) and re.fullmatch(r'[0-9a-fA-F]{40}', fingerprint):
        for path in files:
            digest = hashlib.sha1()
            try:
                with open(path, 'rb') as stream:
                    while chunk := stream.read(1024 * 1024):
                        digest.update(chunk)
            except OSError as error:
                logfunc(f'Google Photos Locked Folder: could not read media: {error}')
                continue
            if digest.hexdigest() == fingerprint.lower():
                return path
        return None
    return files[0] if len(files) == 1 else None


@artifact_processor
def googlePhotosLockedFolder(context):
    snapshot_copies = {}
    paths = unique_files(context, keep_differing_views=True, snapshot_copies=snapshot_copies)
    sources = list(_gphotos_dbs(path for path in paths if _LOCKED_FOLDER not in str(path).replace('\\', '/')))
    media_files = {}
    for path in paths:
        source = context.get_relative_path(str(path)).replace('\\', '/')
        if _LOCKED_FOLDER in source and os.path.isfile(path):
            media_files.setdefault(canonical_path(source)[0], []).append(str(path))

    candidates = media_files.copy()
    for snapshot, retained in snapshot_copies.items():
        source = context.get_relative_path(snapshot).replace('\\', '/')
        if _LOCKED_FOLDER in source:
            candidates[canonical_path(source)[0]] = [retained]

    linked = set()
    per_file = []
    for path in sources:
        source = context.get_relative_path(path)
        rows = []
        per_file.append((path, rows))
        db = open_sqlite_db_readonly(path)
        if db is None:
            continue
        with closing(db):
            for table in ('account_local_locked_media', 'remote_locked_media'):
                try:
                    columns = {row[1] for row in db.execute(f'PRAGMA table_info({table})')}
                    if not columns:
                        continue
                    projection = ', '.join(name if name in columns else 'NULL' for name in _LOCKED_FIELDS)
                    for record in db.execute(f'SELECT {projection} FROM {table}'):
                        values = dict(zip(_LOCKED_FIELDS, record))
                        found = _locked_file(source, values['private_file_path'], candidates, values['fingerprint_hex'])
                        media = None
                        if found:
                            media = check_in_media(found, os.path.basename(found))
                            linked.add(found)
                        dates = tuple(epoch_ms_to_utc(value) if value else None for value in record[:4])
                        rows.append((*dates, *record[4:6], table, *record[6:], media, source))
                except sqlite3.DatabaseError as error:
                    logfunc(f'Google Photos Locked Folder: could not read {table} in {source}: {error}')

    data = union_view_rows(context, per_file, ignore=(len(_LOCKED_HEADERS) - 1,))
    for files in media_files.values():
        for path in files:
            if path in linked:
                continue
            source = context.get_relative_path(path)
            name = os.path.basename(path)
            data.append((None, None, None, None, None, None, 'File in mars_files', None, None, name,
                         None, None, None, None, None, None, None, None, None, None, None,
                         check_in_media(path, name), source))
            sources.append(path)
    return _LOCKED_HEADERS, data, '\n'.join(sources)


def _media_by_user_and_name(files_found, context):
    '''Map (Android user, file name) to a media file.

    A disk_cache key is the glide_cache file name and a trashed item keeps its
    trash_file_name; both sit in the same app-data copy as the database that names
    them. Matching the exact file name within the database's own Android user keeps
    one user's cache from resolving to another user's identically named file. A file
    whose storage path names no live Android user (a rollback snapshot, or a path
    outside the known storage views) is left out, so it is never a match target and
    the empty owner cannot group two users' files together.
    '''
    index = {}
    for match in files_found:
        match = str(match)
        if match.lower().endswith(('.db', '-wal', '-shm')):
            continue
        owner = android_user(context.get_relative_path(match))
        if not owner:
            continue
        index.setdefault((owner, os.path.basename(match)), match)
    return index


def _media_for(index, db_user, name):
    if not db_user or not name:
        return ''
    match = index.get((db_user, name))
    return check_in_media(match, name) if match else ''


@artifact_processor
def get_googlePhotos(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = []
    for db_path in _gphotos_dbs(files_found):
        source_paths.append(db_path)
        source = os.path.basename(db_path)
        folder = _col_or_blank(db_path, 'local_media', 'folder_name')
        msid = _col_or_blank(db_path, 'local_media', 'media_store_id')
        trash = ("case trash_timestamp when NULL then '' else datetime(trash_timestamp/1000,'unixepoch') end"
                 if does_column_exist_in_db(db_path, 'local_media', 'trash_timestamp') else "'' as trash_timestamp")
        purge = ("case purge_timestamp when NULL then '' else datetime(purge_timestamp/1000,'unixepoch') end"
                 if does_column_exist_in_db(db_path, 'local_media', 'purge_timestamp') else "'' as purge_timestamp")
        db = open_sqlite_db_readonly(db_path)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            cursor.execute(f'''
                SELECT datetime(utc_timestamp/1000,'unixepoch'), filename, filepath,
                datetime(capture_timestamp/1000,'unixepoch'), timezone_offset/3600000, width, height, size_bytes,
                CASE duration WHEN 0 THEN '' ELSE strftime('%H:%M:%S', duration/1000,'unixepoch') END,
                latitude, longitude, {folder}, {msid}, {trash}, {purge}
                FROM local_media
            ''')
            rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Could not read local_media in {db_path}: {ex}')
            rows = []
        finally:
            db.close()
        for r in rows:
            data_list.append((_str_to_utc(r[0]), r[3] or '', _str_to_utc(r[13]), _str_to_utc(r[14]), source, r[1], r[2], r[4],
                              r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12]))

    data_headers = (('Timestamp', 'datetime'), 'Captured Timestamp', ('Trashed Timestamp', 'datetime'), ('Purge Timestamp', 'datetime'), 'Source',
                    'File Name', 'File Path', 'Timezone Offset (hours, truncated)', 'Width', 'Height', 'Size', 'Duration',
                    'Latitude', 'Longitude', 'Folder Name', 'Media Store ID')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_googlePhotos_remote(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = []
    for db_path in _gphotos_dbs(files_found):
        source_paths.append(db_path)
        source = os.path.basename(db_path)
        user = store_user(context.get_relative_path(db_path))
        upload = _col_or_blank(db_path, 'remote_media', 'upload_status')
        if does_column_exist_in_db(db_path, 'remote_media', 'inferred_latitude'):
            inferred = 'inferred_latitude, inferred_longitude'
        else:
            inferred = "'' as inferred_latitude, '' as inferred_longitude"
        db = open_sqlite_db_readonly(db_path)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            cursor.execute(f'''
                SELECT datetime(utc_timestamp/1000,'unixepoch'), filename, replace(remote_url,'=s0-d',''),
                datetime(capture_timestamp/1000,'unixepoch'), timezone_offset/3600000,
                strftime('%H:%M:%S', duration/1000,'unixepoch'), latitude, longitude, {inferred}, {upload}
                FROM remote_media
            ''')
            rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Could not read remote_media in {db_path}: {ex}')
            rows = []
        finally:
            db.close()
        for r in rows:
            data_list.append((_str_to_utc(r[0]), r[3] or '', user, source, r[1], r[2], r[4], r[5], r[6],
                              r[7], r[8], r[9], r[10]))

    data_headers = (('Timestamp', 'datetime'), 'Captured Timestamp', 'Android User', 'Source', 'File Name', 'Remote URL',
                    'Timezone Offset (hours, truncated)', 'Duration', 'Latitude', 'Longitude',
                    'Inferred Latitude', 'Inferred Longitude', 'Upload Status')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_googlePhotos_shared(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = []
    for db_path in _gphotos_dbs(files_found):
        source_paths.append(db_path)
        if not does_table_exist_in_db(db_path, 'shared_media'):
            continue
        source = os.path.basename(db_path)
        user = store_user(context.get_relative_path(db_path))
        db = open_sqlite_db_readonly(db_path)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            cursor.execute('''
                SELECT datetime(utc_timestamp/1000,'unixepoch'), filename, replace(remote_url,'=s0-d',''),
                size_bytes, datetime(capture_timestamp/1000,'unixepoch'), timezone_offset/3600000, upload_status
                FROM shared_media
            ''')
            rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Could not read shared_media in {db_path}: {ex}')
            rows = []
        finally:
            db.close()
        for r in rows:
            data_list.append((_str_to_utc(r[0]), r[4] or '', user, source, r[1], r[2], r[3], r[5], r[6]))

    data_headers = (('Timestamp', 'datetime'), 'Captured Timestamp', 'Android User', 'Source', 'File Name', 'Remote URL',
                    'Size', 'Timezone Offset (hours, truncated)', 'Upload Status')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_googlePhotos_folders(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = []
    for db_path in _gphotos_dbs(files_found):
        source_paths.append(db_path)
        if not does_table_exist_in_db(db_path, 'backup_folders'):
            continue
        source = os.path.basename(db_path)
        db = open_sqlite_db_readonly(db_path)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            cursor.execute('''
                SELECT DISTINCT(local_media.bucket_id), local_media.folder_name,
                rtrim(local_media.filepath, replace(local_media.filepath, '/', ''))
                FROM local_media, backup_folders
                WHERE local_media.bucket_id = backup_folders.bucket_id
            ''')
            rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Could not read backup_folders in {db_path}: {ex}')
            rows = []
        finally:
            db.close()
        for r in rows:
            data_list.append((source, r[0], r[1], r[2]))

    data_headers = ('Source', 'Bucket ID', 'Folder Name', 'Folder Path')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_googlePhotos_cache(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = []
    media_index = _media_by_user_and_name(files_found, context)
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.lower().endswith('disk_cache'):
            continue
        source_paths.append(file_found)
        user = store_user(context.get_relative_path(file_found))
        media_user = android_user(context.get_relative_path(file_found))
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            cursor.execute('''
                SELECT datetime(last_modified_time/1000,'unixepoch'), key, size,
                CASE pending_delete WHEN 0 THEN '' WHEN 1 THEN 'Yes' END
                FROM journal
            ''')
            rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Could not read journal in {file_found}: {ex}')
            rows = []
        finally:
            db.close()
        for r in rows:
            data_list.append((_str_to_utc(r[0]), r[1], _media_for(media_index, media_user, r[1]), r[2], r[3], user))

    data_headers = (('Timestamp', 'datetime'), 'Key', ('Image', 'media'), 'Size', 'Pending Deletion', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_googlePhotos_trash(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = []
    media_index = _media_by_user_and_name(files_found, context)
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.lower().endswith('local_trash.db'):
            continue
        source_paths.append(file_found)
        media_user = android_user(context.get_relative_path(file_found))
        msid = _col_or_blank(file_found, 'local', 'media_store_id')
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            cursor.execute(f'''
                SELECT datetime(deleted_time/1000,'unixepoch'), local_path, content_uri, trash_file_name, {msid},
                CASE is_video WHEN 0 THEN '' WHEN 1 THEN 'Yes' END
                FROM local
            ''')
            rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Could not read local in {file_found}: {ex}')
            rows = []
        finally:
            db.close()
        for r in rows:
            data_list.append((_str_to_utc(r[0]), r[1], r[2], r[3], _media_for(media_index, media_user, r[3]), r[5], r[4]))

    data_headers = (('Timestamp', 'datetime'), 'Local Path', 'Content URI', 'File Name', ('Image', 'media'),
                    'Is Video', 'Media Store ID')
    return data_headers, data_list, '\n'.join(source_paths)
