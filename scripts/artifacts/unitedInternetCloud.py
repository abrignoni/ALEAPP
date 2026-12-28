__artifacts_v2__ = {
    "unitedInternetCloudFiles": {
        "name": "WEB.DE, GMX and 1&1 Mail - Cloud Files",
        "description": "Files and folders of the provider's online storage that the WEB.DE, GMX and "
                       "1&1 mail apps cached in <account>_resources.db, with the folder each sits in "
                       "and the EXIF values the app stored for it.",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": ("Read for de.web.mobile.android.mail, de.gmx.mobile.android.mail and "
                 "de.eue.mobile.android.mail; App is the package. Column meanings come from the online"
                 " storage code of WEB.DE 9.21.1 (versionCode 405221), decompiled with jadx; the GMX "
                 "and 1&1 apps were not decompiled. The GMX app's transfer.db in the first test data had the same schema, and"
                 " its resources database was an older schema version that has every column read here;"
                 " no 1&1 cloud database was available. A time of 0 or less is shown blank. Android "
                 "User is the Android user whose app data directory holds the database, read from its "
                 "path, so copies from two users stay apart. Android User is empty when the path names"
                 " no user, as in an extraction that holds the app folder directly under data/. Rows "
                 "come from resource_info in databases/<account>_resources.db (Contract.Resource), a "
                 "cache of the online storage listings the app has loaded, so a file the app never "
                 "listed may be missing and absence is not evidence. Created and Modified are "
                 "creationMillis and modificationMillis, read as Unix milliseconds. The app fills both"
                 " from the server's JSON (ResponseResourceInfo). It then replaces creationMillis with"
                 " the server's created string, which carries no time zone and which the app parses in"
                 " the device's time zone (ResourceInsertHelper, ResponseMetaUser), so Created is not "
                 "established as a UTC time; in the test data it differed by exactly one hour from the"
                 " creation time timeline_items holds for the same file name. Both columns default to "
                 "the insert time when no value is given. What the server records in them is not "
                 "established. Resource Type, MIME Type, Size, Keep Offline and Malware are the stored"
                 " values; Keep Offline can hold one value on every row and Malware can be empty on "
                 "every row. Parent Folder is the name of the resource_info row whose resourceURI is "
                 "the parent_id that resource_container holds for the row, and Parent ID is that "
                 "parent_id. When resource_container holds more than one parent for a resource, the "
                 "first one read is used. The app also writes album and share containers there, so the"
                 " parent is not always a folder; every resource in the test data had one parent. EXIF"
                 " lists the resource_exif rows for the resource as tag=value, the tag being the "
                 "hexadecimal number the app stores, named when it is one of 10F (Make), 110 (Model), "
                 "132 (DateTime), 9003 (DateTimeOriginal), 829D (FNumber), 829A (ExposureTime), 8827 "
                 "(ISOSpeedRatings) or 920A (FocalLength) in the EXIF standard. height, width, "
                 "latitude and longitude are stored by name and come from the server's document "
                 "metadata (ListOperation); no latitude or longitude row was in the test data. Account"
                 " Store is the identifier in the database file name. No column of the resources "
                 "database is named for an account name (Contract), and none was seen in the test "
                 "data. Not read: timeline_items in <account>_timeline.db (a photo timeline; in the "
                 "test data every item's name was also a file name in resource_info, under a different"
                 " id, with a different creationMillis), resource_meta (download, upload and thumbnail"
                 " URIs), resource_share, and the userinfo tables (quotas, settings, language and a "
                 "last access time, among others). No test image is listed in sample_data: the module "
                 "is exercised by a synthetic unit test."),
        "paths": ('*/de.web.mobile.android.mail/databases/*_resources.db*',
                  '*/de.gmx.mobile.android.mail/databases/*_resources.db*',
                  '*/de.eue.mobile.android.mail/databases/*_resources.db*'),
        "output_types": "standard",
        "artifact_icon": "cloud",
        "sample_data": {},
    },
    "unitedInternetCloudUploads": {
        "name": "WEB.DE, GMX and 1&1 Mail - Cloud Uploads",
        "description": "Upload queue rows of the WEB.DE, GMX and 1&1 mail apps (upload_queue in "
                       "transfer.db): files queued by automatic photo and video backup or by hand, with "
                       "their upload status. One file can have more than one row.",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": ("Read for de.web.mobile.android.mail, de.gmx.mobile.android.mail and "
                 "de.eue.mobile.android.mail; App is the package. Column meanings come from the online"
                 " storage code of WEB.DE 9.21.1 (versionCode 405221), decompiled with jadx; the GMX "
                 "and 1&1 apps were not decompiled. The GMX app's transfer.db in the first test data had the same schema, and"
                 " its resources database was an older schema version that has every column read here;"
                 " no 1&1 cloud database was available. A time of 0 or less is shown blank. Android "
                 "User is the Android user whose app data directory holds the database, read from its "
                 "path, so copies from two users stay apart. Android User is empty when the path names"
                 " no user, as in an extraction that holds the app folder directly under data/. Rows "
                 "come from upload_queue in databases/transfer.db (UploadTable); one file can have "
                 "more than one row. Date Taken is date_taken in Unix milliseconds: for automatic "
                 "backup the app takes the MediaStore datetaken value, else date_added times 1000, "
                 "else the current time (MediaUploader.getDate); a manual upload stores -1, shown "
                 "blank. Status names the value with the app's Status enum: 1 pending, 2 processing, 3"
                 " failed, 4 cancelled, 5 finished, 6 paused. Source names file_type: the automatic "
                 "backup passes 1 for photos and 0 for videos (MediaUploader), and a manual upload "
                 "stores 2 (Source.Manual). Media ID is the MediaStore _id for automatic backup and -1"
                 " for a manual upload. Data URI is dataUri, the URI the app queued the file from: for"
                 " automatic backup the MediaStore content URI, and for a manual upload it can be the "
                 "URI of a temporary copy the app made (UploadPreparationWorker). Device Folder is "
                 "device_folder_name; in WEB.DE 9.21.1 the automatic backup passes the MediaStore "
                 "bucket_display_name (MediaUploader). This was not exercised: the column was empty on"
                 " every row of the test data, automatic backup rows included. Device Folder, Failure "
                 "Type, Failure Count and Is New File are the stored values, and the first two can be "
                 "empty on every row while the last two can hold one value on every row. Target Folder"
                 " is parentKey as stored; the automatic backup stores the placeholder autobackup "
                 "there, not a folder id (MediaUploader). The app has code that deletes finished and "
                 "cancelled rows and pending rows (TransferQueueHelper.removeFinishedUploadItems, "
                 "removePendingUploadItems), so the queue is not a complete upload history; when that "
                 "code runs was not traced. Account Store is the account column as stored. Not read: "
                 "the checksum, resourceKey, uploadUrl, cacheDataUri, conflictResolution and share "
                 "columns of upload_queue, and the download_queue table. A transfer.db at schema "
                 "version 4 (user_version), seen for both GMX and WEB.DE on a private sample, has no "
                 "device_folder_name column, so Device Folder is empty for it; its other columns read"
                 " here have the same names. Other stores in that sample were at version 6 and had "
                 "the column. The app build that wrote a version 4 store was not decompiled. No test image is listed in "
                 "sample_data: the module is exercised by a synthetic unit test and was run on a "
                 "private sample."),
        "paths": ('*/de.web.mobile.android.mail/databases/transfer.db*',
                  '*/de.gmx.mobile.android.mail/databases/transfer.db*',
                  '*/de.eue.mobile.android.mail/databases/transfer.db*'),
        "output_types": "standard",
        "artifact_icon": "upload-cloud",
        "sample_data": {},
    },
    "unitedInternetCloudBackupFolders": {
        "name": "WEB.DE, GMX and 1&1 Mail - Cloud Backup Folders",
        "description": "Device folders listed for the automatic photo and video backup of the WEB.DE, "
                       "GMX and 1&1 mail apps (Folders in transfer.db), with whether each is "
                       "enabled.",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-09",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": ("Read for de.web.mobile.android.mail, de.gmx.mobile.android.mail and "
                 "de.eue.mobile.android.mail; App is the package. Column meanings come from the online"
                 " storage code of WEB.DE 9.21.1 (versionCode 405221), decompiled with jadx; the GMX "
                 "and 1&1 apps were not decompiled. The GMX app's transfer.db in the first test data had the same schema, and"
                 " its resources database was an older schema version that has every column read here;"
                 " no 1&1 cloud database was available. A time of 0 or less is shown blank. Android "
                 "User is the Android user whose app data directory holds the database, read from its "
                 "path, so copies from two users stay apart. Android User is empty when the path names"
                 " no user, as in an extraction that holds the app folder directly under data/. Rows "
                 "come from Folders in databases/transfer.db (BackupFoldersTable), the device folders "
                 "the automatic backup lists. Bucket ID is the id column, which the app reads as a "
                 "MediaStore bucket id (BackupFolder.bucketId); it queries media by that id when "
                 "Include Subfolders is off and by Path when it is on (MediaUploader). Folder Name, "
                 "Path, Enabled (is_enabled), Include Subfolders (include_subfolders) and Size "
                 "(size_bytes) are the stored values. last_photo_id and last_video_id are not shown: "
                 "the app sets them to the highest MediaStore id its backup query returned for the "
                 "folder, whether or not the item was queued, and can reset them to -1 (MediaUploader,"
                 " SyncDatabaseHelper). A transfer.db at schema version 4 (user_version), seen "
                 "for both GMX and WEB.DE on a private sample, has no size_bytes column, so Size "
                 "(bytes) is empty for it; the app build that wrote it was not decompiled. No test image is listed in sample_data: the module is "
                 "exercised by a synthetic unit test and was run on a private sample."),
        "paths": ('*/de.web.mobile.android.mail/databases/transfer.db*',
                  '*/de.gmx.mobile.android.mail/databases/transfer.db*',
                  '*/de.eue.mobile.android.mail/databases/transfer.db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "folder",
        "sample_data": {},
    },
}

import re
import sqlite3
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc

_UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_PACKAGE = re.compile(r'(?:^|/)(de\.(?:web|gmx|eue)\.mobile\.android\.mail)/databases/([^/]+)$')
_STATUS = {1: 'Pending', 2: 'Processing', 3: 'Failed', 4: 'Cancelled', 5: 'Finished', 6: 'Paused'}
_SOURCE = {0: 'Automatic backup, video', 1: 'Automatic backup, photo', 2: 'Manual upload'}
# EXIF tag numbers (hexadecimal, as the app stores them) named by the EXIF standard.
_EXIF_NAMES = {'10F': 'Make', '110': 'Model', '132': 'DateTime', '9003': 'DateTimeOriginal',
               '829D': 'FNumber', '829A': 'ExposureTime', '8827': 'ISOSpeedRatings',
               '920A': 'FocalLength'}


def _ms(value):
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        return ''
    try:
        return _UNIX_EPOCH + timedelta(milliseconds=value)
    except OverflowError:
        return ''


def _stored(value):
    return '' if value is None else value


def _named(value, names):
    return f'{names[value]} ({value})' if isinstance(value, int) and value in names else _stored(value)


def _stores(context, suffix):
    '''(path, package, file name, Android user) of each kept copy of a store whose name ends
    with suffix.'''
    found = []
    for path in unique_files(context, keep_differing_views=True):
        relative = context.get_relative_path(str(path)).replace('\\', '/')
        match = _PACKAGE.search(relative)
        if match and match.group(2).endswith(suffix):
            found.append((str(path), match.group(1), match.group(2), android_user(relative)))
    return found


def _rows(context, path, query, label):
    try:
        return list(get_sqlite_db_records(path, query))
    except sqlite3.DatabaseError as ex:
        logfunc(f'{label}: {context.get_relative_path(path)} not read: {type(ex).__name__}: {ex}')
        return []


def _column_or_null(context, path, table, column, label):
    """The column name when the table has it, else NULL: older stores lack some columns."""
    columns = {row[1] for row in _rows(context, path, f'PRAGMA table_info("{table}")', label)}
    return column if column in columns else 'NULL'


def _tables(context, path, label):
    return {row[0] for row in _rows(context, path, "SELECT name FROM sqlite_master WHERE type='table'",
                                     label)}


@artifact_processor
def unitedInternetCloudFiles(context):
    label = 'Cloud Files'
    file_rows = []
    sources = []
    for path, package, name, user in _stores(context, '_resources.db'):
        sources.append(path)
        tables = _tables(context, path, label)
        if 'resource_info' not in tables:
            logfunc(f'{label}: {context.get_relative_path(path)} has no resource_info table')
            file_rows.append((path, []))
            continue
        account = name[:-len('_resources.db')]
        names = {uri: res_name for uri, res_name in _rows(
            context, path, 'SELECT resourceURI, name FROM resource_info', label)}
        parents = {}
        if 'resource_container' in tables:
            for child, parent in _rows(context, path,
                                       'SELECT child_id, parent_id FROM resource_container', label):
                parents.setdefault(child, parent)
        exif = {}
        if 'resource_exif' in tables:
            for resource, tag, value in _rows(
                    context, path, 'SELECT resource_id, exif_tag_hex, exif_value FROM resource_exif '
                                   'ORDER BY resource_id, exif_tag_hex', label):
                tag_name = _EXIF_NAMES.get(str(tag).upper(), str(tag))
                exif.setdefault(resource, []).append(f'{tag_name}={_stored(value)}')
        rows = []
        for (uri, created, modified, res_name, res_type, mimetype, size, keep_offline,
             malware) in _rows(context, path,
                               'SELECT resourceURI, creationMillis, modificationMillis, name, '
                               'resourceType, mimetype, size, keep_offline, malware '
                               'FROM resource_info ORDER BY _id', label):
            parent = parents.get(uri)
            rows.append((_ms(created), _ms(modified), _stored(res_name), _stored(res_type),
                         _stored(mimetype), _stored(size),
                         _stored(names.get(parent)) if parent else '', _stored(parent),
                         '; '.join(exif.get(uri, ())), _stored(keep_offline), _stored(malware),
                         _stored(uri), package, account, user))
        file_rows.append((path, rows))
    data_list = union_view_rows(context, file_rows)
    data_list.sort(key=lambda row: row[0] or _UNIX_EPOCH, reverse=True)
    data_headers = (('Created', 'datetime'), ('Modified', 'datetime'), 'Name', 'Resource Type',
                    'MIME Type', ('Size (bytes)', 'number'), 'Parent Folder', 'Parent ID', 'EXIF',
                    'Keep Offline', 'Malware', 'Resource ID', 'App', 'Account Store', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def unitedInternetCloudUploads(context):
    label = 'Cloud Uploads'
    file_rows = []
    sources = []
    for path, package, _name, user in _stores(context, 'transfer.db'):
        sources.append(path)
        if 'upload_queue' not in _tables(context, path, label):
            logfunc(f'{label}: {context.get_relative_path(path)} has no upload_queue table')
            file_rows.append((path, []))
            continue
        rows = []
        device_folder = _column_or_null(context, path, 'upload_queue', 'device_folder_name', label)
        for (taken, name, size, status, file_type, folder, failure, failures, data_uri, media_id,
             new_file, parent, account) in _rows(
                context, path, 'SELECT date_taken, name, size, status, file_type, '
                               f'{device_folder}, failureType, failureCounter, dataUri, media_id, '
                               'is_new_file, parentKey, account FROM upload_queue ORDER BY _id',
                label):
            rows.append((_ms(taken), _stored(name), _stored(size), _named(status, _STATUS),
                         _named(file_type, _SOURCE), _stored(folder), _stored(failure),
                         _stored(failures), _stored(data_uri), _stored(media_id),
                         _stored(new_file), _stored(parent), package, _stored(account), user))
        file_rows.append((path, rows))
    data_list = union_view_rows(context, file_rows)
    data_headers = (('Date Taken', 'datetime'), 'Name', ('Size (bytes)', 'number'), 'Status',
                    'Source', 'Device Folder', 'Failure Type', 'Failure Count', 'Data URI',
                    'Media ID', 'Is New File', 'Target Folder', 'App', 'Account Store', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def unitedInternetCloudBackupFolders(context):
    label = 'Cloud Backup Folders'
    file_rows = []
    sources = []
    for path, package, _name, user in _stores(context, 'transfer.db'):
        sources.append(path)
        if 'Folders' not in _tables(context, path, label):
            logfunc(f'{label}: {context.get_relative_path(path)} has no Folders table')
            file_rows.append((path, []))
            continue
        size_bytes = _column_or_null(context, path, 'Folders', 'size_bytes', label)
        rows = [(_stored(name), _stored(folder_path), _stored(enabled), _stored(subfolders),
                 _stored(size), _stored(folder_id), package, user)
                for folder_id, name, folder_path, enabled, subfolders, size in _rows(
                    context, path, 'SELECT id, name, path, is_enabled, include_subfolders, '
                                   f'{size_bytes} FROM Folders', label)]
        file_rows.append((path, rows))
    data_list = union_view_rows(context, file_rows)
    data_headers = ('Folder Name', 'Path', 'Enabled', 'Include Subfolders',
                    ('Size (bytes)', 'number'), 'Bucket ID', 'App', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
