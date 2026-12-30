__artifacts_v2__ = {
    "get_emulatedSmeta_files": {
        "name": "Emulated Storage Metadata - Files",
        "description": "Files and folders Android's media database lists: pictures, videos, audio, documents and "
                 "downloads, with their dates, the app recorded as the owner, any stored latitude and "
                 "longitude, and whether they are marked as trash.",
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2020-10-19",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "One row per row of the files table of MediaProvider's external.db, in the "
                 "com.google.android.providers.media.module folder, the com.android.providers.media.module "
                 "folder AOSP builds use (not on any tested image, "
                 "https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/AndroidManifest.xml) "
                 "and the com.android.providers.media folder, which the one Android 10 image tested uses. In "
                 "the module database the downloads, images, video and audio views select from this table and "
                 "had artifacts of their own until December 2026; on 25 images every row they gave was also a "
                 "row here. Filter by Kind or In Downloads Collection? instead. Kind names media_type: 1 "
                 "image, 2 audio, 3 video, 4 playlist, 5 subtitle, 6 document "
                 "(https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/apex/framework/java/android/provider/MediaStore.java#2296), "
                 "Other for 0, any other number as stored, and Folder for the format MediaProvider gives a "
                 "directory (0x3001, "
                 "https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/src/com/android/providers/media/MediaProvider.java#4835 "
                 "and "
                 "https://android.googlesource.com/platform/frameworks/base/+/4e43ad12e1b211f15152e9c5b16b0fe88e6b93f3/media/java/android/mtp/MtpConstants.java#162). "
                 "In Downloads Collection? shows Yes when is_download is 1: AOSP describes it as a flag that "
                 "the item has been marked as part of the Downloads collection, so it does not show that the "
                 "file was downloaded "
                 "(https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/apex/framework/java/android/provider/MediaStore.java#1860). "
                 "Expires is date_expires, which AOSP says is set when an item is trashed or left pending, "
                 "typically 30 days ahead for trash and 7 for pending; it says expired items are deleted "
                 "automatically, typically at the next idle period "
                 "(https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/apex/framework/java/android/provider/MediaStore.java#1665). "
                 "Owner Package Name is what AOSP calls the package that contributed the item, null when that "
                 "cannot be reliably determined "
                 "(https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/apex/framework/java/android/provider/MediaStore.java#1712). "
                 "Latitude and Longitude are the stored columns. AOSP describes them as where an image was "
                 "captured and says they are no longer filled "
                 "(https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/apex/framework/java/android/provider/MediaStore.java#2720); "
                 "they held values on 3 of the 26 tested images, on image and video rows, and what wrote them "
                 "there is not established. Each point in the KML carries Key Timestamp, not Date Taken. XMP "
                 "is metadata read from inside the file, which AOSP says has location details removed "
                 "(https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/apex/framework/java/android/provider/MediaStore.java#1926); "
                 "bytes that are not UTF-8 are replaced. date_added, date_modified and date_expires are "
                 "seconds since epoch and datetaken is milliseconds "
                 "(https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/apex/framework/java/android/provider/MediaStore.java#1586). "
                 "Key Timestamp is not a stored column: it shows Date Added, or Date Modified when Date Added "
                 "is zero or absent. Date Taken is shown in UTC; the Android reference says an image must "
                 "carry both the EXIF original time and its offset for this value to be reliably placed in "
                 "relation to the epoch. Orientation (As Stored) is the SQLite value and does not establish "
                 "aspect ratio or displayed orientation. MediaStore ID is the row's _id, the number that ends its "
                 "content://media address (https://android.googlesource.com/platform/packages/providers/MediaProvider/+/1dd3a03eae6dbf5c979e946c0ebae9b7196c23d0/apex/framework/java/android/provider/MediaStore.java#2202). A "
                 "column the database lacks is blank. is_pending is "
                 "not reported: on the 26 tested images 656 of the 662 rows marked with it have media_type 0. "
                 "A row is a listing, so it does not show that the file is still on the device. Android User "
                 "is the user whose storage holds the database. Copies of one user's database under several "
                 "storage paths are read when they differ, and a row they share is reported once. A copy under "
                 "data/misc_ce/N/rollback/, where Android's installd keeps snapshots of app data "
                 "(https://android.googlesource.com/platform/frameworks/native/+/2827a4a16b0340ecd07c2d5a6c89991799b362bb/cmds/installd/InstalldNativeService.cpp#1676), "
                 "is also read unless it is the same as the live one. Its rows appear only when the live "
                 "database has no row equal in every column reported here, with Rollback Snapshot in Database "
                 "Copy, so such a row can be an earlier state of a file or a file no longer listed.",
        "paths": ('*/com.google.android.providers.media.module/databases/external.db*',
                  '*/com.android.providers.media.module/databases/external.db*',
                  '*/com.android.providers.media/databases/external.db*'),
        "output_types": "all",
        "artifact_icon": "file",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | com.google.android.providers.media.module | 116 rows",
            "anne_a15": "Android 15 | com.google.android.providers.media.module | 369 rows",
            "cookbook_a11": "Android 11 | com.google.android.providers.media.module | 111 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.providers.media.module | 904 rows",
            "emu_a15_oss_v10": "Android 15 | com.google.android.providers.media.module | 64 rows",
            "emu_a15_oss_v3": "Android 15 | com.google.android.providers.media.module | 46 rows",
            "emu_a15_oss_v7": "Android 15 | com.google.android.providers.media.module | 54 rows",
            "emu_a15_oss_v9": "Android 15 | com.google.android.providers.media.module | 57 rows",
            "falken_a326u_a13": "Android 13 | com.google.android.providers.media.module | 52 rows",
            "galaxys10_a10": "Android 10 | com.android.providers.media | 64 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.providers.media.module | 220 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.providers.media.module | 267 rows",
            "hickman_a13": "Android 13 | com.google.android.providers.media.module | 297 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.providers.media.module | 660 rows",
            "pixel3_a11": "Android 11 | com.google.android.providers.media.module | 220 rows",
            "pixel3_a12": "Android 12 | com.google.android.providers.media.module | 299 rows",
            "pixel7a_a14": "Android 14 | com.google.android.providers.media.module | 364 rows",
            "russell_a14": "Android 14 | com.google.android.providers.media.module | 529 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.providers.media.module | 226 rows",
            "s20fe_a13": "Android 13 | com.google.android.providers.media.module | 249 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.google.android.providers.media.module | 12979 rows",
            "samsunga53_a14": "Android 14 | com.google.android.providers.media.module | 26 rows",
            "samsungs20_a13": "Android 13 | com.google.android.providers.media.module | 153 rows",
            "sharon_a13": "Android 13 | com.google.android.providers.media.module | 775 rows",
            "sharon_a14": "Android 14 | com.google.android.providers.media.module | 1938 rows",
            "userb2_a13": "Android 13 | com.google.android.providers.media.module | 26 rows",
        },
    },
}

import datetime
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import android_user, snapshot_key, union_view_rows, unique_files, \
    without_snapshot_repeats

COLUMNS = ('date_added', 'date_modified', 'datetaken', 'date_expires', 'media_type', 'format', 'mime_type',
           '_display_name', '_data', 'title', '_size', 'duration', 'width', 'height', 'latitude', 'longitude',
           'orientation', 'owner_package_name', 'bucket_display_name', 'referer_uri', 'download_uri',
           'relative_path', 'is_download', 'is_favorite', 'is_trashed', 'xmp', '_id')
KINDS = {0: 'Other', 1: 'Image', 2: 'Audio', 3: 'Video', 4: 'Playlist', 5: 'Subtitle', 6: 'Document'}
FOLDER_FORMAT = 0x3001


def _to_utc(value, per_second=1):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / per_second, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _yes(value):
    return 'Yes' if value == 1 else ''


def _external_dbs(context):
    """Every external.db to read: each Android user's, storage copies that differ, and rollback snapshots."""
    return [str(path) for path in unique_files(context, keep_differing_views=True)
            if str(path).endswith('external.db')]


def _records(context, path):
    """One dict per files row, up to the first unreadable one, whatever columns this version has."""
    records = []
    db = open_sqlite_db_readonly(path)
    if db is None:
        return records
    try:
        present = {row[1] for row in db.execute('PRAGMA table_info(files)')}
        wanted = [column for column in COLUMNS if column in present]
        if wanted:
            for row in db.execute(f'SELECT {", ".join(wanted)} FROM files'):
                records.append({**dict.fromkeys(COLUMNS), **dict(zip(wanted, row))})
        else:
            logfunc(f'Emulated Storage Metadata: no files table in {context.get_relative_path(path)}')
    except sqlite3.DatabaseError as error:
        logfunc(f'Emulated Storage Metadata: could not read all of {context.get_relative_path(path)}: {error}')
    finally:
        db.close()
    return records


def _kind(record):
    if record['format'] == FOLDER_FORMAT:
        return 'Folder'
    media_type = record['media_type']
    return KINDS.get(media_type, '' if media_type is None else str(media_type))


def _user(relative):
    """The Android user of a live database, or of the live database a rollback snapshot copies."""
    key = snapshot_key(relative)
    return key.split('\x00')[1].split(':')[1] if key else android_user(relative)


def _row(record, source):
    xmp = record['xmp']
    return (
        _to_utc(record['date_added'] or record['date_modified']), _to_utc(record['date_added']),
        _to_utc(record['date_modified']), _to_utc(record['datetaken'], 1000), _to_utc(record['date_expires']),
        _kind(record), record['mime_type'], record['_display_name'], record['_data'], record['title'],
        record['_size'], record['duration'], record['width'], record['height'], record['latitude'],
        record['longitude'], record['orientation'], record['owner_package_name'],
        record['bucket_display_name'], record['referer_uri'], record['download_uri'], record['relative_path'],
        _yes(record['is_download']), _yes(record['is_favorite']), _yes(record['is_trashed']),
        xmp.decode('utf-8', 'replace') if isinstance(xmp, bytes) else xmp, record['_id'], source)


@artifact_processor
def get_emulatedSmeta_files(context):
    data_headers = (
        ('Key Timestamp', 'datetime'), ('Date Added', 'datetime'), ('Date Modified', 'datetime'),
        ('Date Taken', 'datetime'), ('Expires', 'datetime'), 'Kind', 'MIME Type', 'Display Name', 'Path', 'Title',
        'Size', ('Duration (ms)', 'number'), ('Width', 'number'), ('Height', 'number'),
        ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Orientation (As Stored)', 'Owner Package Name',
        'Bucket Display Name', 'Referer URI', 'Download URI', 'Relative Path', 'In Downloads Collection?',
        'Is Favorited?', 'Is Trashed?', 'XMP', 'MediaStore ID', 'Android User', 'Database Copy')
    source_index = len(data_headers) - 2

    file_rows = []
    for path in _external_dbs(context):
        source = context.get_relative_path(path)
        file_rows.append((path, [_row(record, source) for record in _records(context, path)]))
    rows = without_snapshot_repeats(union_view_rows(context, file_rows, ignore=(source_index,)))

    # The database path separated the copies above; the report shows whose it is and whether it is a snapshot.
    data_list = [row[:-1] + (_user(row[-1]), 'Rollback Snapshot' if snapshot_key(row[-1]) else '') for row in rows]
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)
