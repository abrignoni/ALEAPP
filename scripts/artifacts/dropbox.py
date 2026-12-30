__artifacts_v2__ = {
    "dropbox_files": {
        "name": "Dropbox - Files",
        "description": "Cloud files and folders listed in the Dropbox app database, with the path, "
                       "size, MIME type and the four stored time columns (server_modified_millis, modified_millis, local_modified, accessed_millis)",
        "author": "@AlexisBrignoni, Claude; @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the dropbox table of the account database, whose file name carries a prefix "
                 "before -db.db, so the path allows for it. On the two tested images, which hold the same "
                 "account, that prefix is also the number in the name of the app's u<number> folder. "
                 "Whether it is the account id Dropbox uses was not established. Every database matched is "
                 "read. Where an extraction holds the same file under more than one storage path and "
                 "the copies differ, a row they share is reported once. Account Number is the prefix of the database "
                 "name. Reading more than one database in a run was checked with constructed databases "
                 "only. This is the listing the app had cached, not necessarily the full account contents. "
                 "Shared folder id and is_dir, is_favorite, read_only and is_vault_folder are reported as "
                 "stored, retaining NULL, zero and other values without assigning boolean meanings.",
        "paths": ('*/com.dropbox.android/databases/*-db.db*',),
        "output_types": "standard",
        "artifact_icon": "cloud",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 15 rows",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 15 rows",
        },
    },
    "dropbox_account": {
        "name": "Dropbox - Account",
        "description": "Text candidates and selected preferences from the Dropbox account preferences database",
        "author": "@AlexisBrignoni, Claude; @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the DropboxAccountPrefs table of every matched preferences database. "
                 "ACCOUNT_INFO, FULL_ACCOUNT_INFO_V2 and PLAN_INFO_V2 are base64 wrapped protobuf; "
                 "printable ASCII runs are extracted without binding them to protobuf fields. "
                 "The first email-shaped and dbid:-prefixed regex matches and each cleaned run "
                 "starting with 'Dropbox ' produce text candidates, not verified identity or plan "
                 "values. Value / Derived Display keeps the existing display, including stripped "
                 "wrapping characters for Dropbox-prefixed candidates. Raw Matched Candidate Text "
                 "(JSON) lists each accepted match and its source preference in encounter order: "
                 "exact regex substrings for email/dbid candidates, full pre-clean printable runs "
                 "for Dropbox-prefixed candidates. Equal display candidates remain aggregated; "
                 "repeats are retained in the raw list. This is not a lossless protobuf decoder. "
                 "Repeated preference names keep the last row read. Source Preference names the "
                 "preferences used. Account Number is the prefix of the database name. Timestamp preferences retain the existing Unix milliseconds "
                 "conversion to UTC; direct preferences have no raw candidate cell.",
        "paths": ('*/com.dropbox.android/databases/*-prefs.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 11 rows",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 11 rows",
        },
    },
    "dropbox_thumbnails": {
        "name": "Dropbox - Thumbnails",
        "description": "Rows of the thumbnail_info table of the Dropbox app database, with the cloud path, size and format each names, and the cached picture",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the thumbnail_info table of the account database. A row is a thumbnail_info "
                 "record naming a cloud path, a size and a format. Thumbnail is a picture in the app's "
                 "cache/u<number>/tmp folder whose folder path is the row's cloud path and whose file "
                 "name, without its extension, is the row's size, compared without case, for the same "
                 "account and Android user. Where the cache holds two such files in folders that differ "
                 "only in case, the first one read is shown: on the tested images each such pair is the "
                 "same picture, saved with different bytes in 5 of 6. It is blank when no such file is in "
                 "the extraction. A cached picture that no row names gets its own row, with the cache "
                 "folder path as Cloud Path and Format and Revision blank; the tested images hold none. A "
                 "thumbnail does not show that the person opened the file: on the tested images files with "
                 "no Accessed time in Dropbox - Files have thumbnails.",
        "paths": ('*/com.dropbox.android/databases/*-db.db*',
                  '*/com.dropbox.android/cache/u*/tmp/*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "image",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 23 rows",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 23 rows",
        },
    },
    "dropbox_recent_activity": {
        "name": "Dropbox - Recent Activity",
        "description": "Rows of the recents table of the Dropbox app: files and folders, with the stored event type and time",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the recents table of assistantrecents/recents.db. Action is the stored "
                 "eventType; ADD and VIEW were seen on the tested images. Action Time is actionTimeStamp "
                 "in Unix milliseconds. On the tested images the time of every ADD row of a file equals "
                 "Server Modified in Dropbox - Files, so an ADD time is not shown to be when this device "
                 "added it. The table keeps one row per file object id. No reported column says on which "
                 "device an action was made. sourceType and timeZoneOffset are not reported and their "
                 "meaning was not established: on the tested images sourceType has one value and "
                 "timeZoneOffset is 0 in every row. Account Number is the number in the name of the folder "
                 "that holds the database.",
        "paths": ('*/com.dropbox.android/u*/assistantrecents/recents.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 12 rows",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 12 rows",
        },
    },
    "dropbox_shared_links_opened": {
        "name": "Dropbox - Shared Links Opened",
        "description": "Shared links in the viewed links history of the Dropbox app, with the time of each",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the ViewedLinkEntry table of viewed_links_history.db. Time is timestamp_ms, "
                 "read as Unix milliseconds from its name; the tested images hold one row. That the link "
                 "was viewed comes from the table name, and whether Time is the first or the latest "
                 "viewing was not established. The table keeps one row per userId, link path and rlkey, so "
                 "it is not a list of every viewing. The URL is reported as stored and can hold an rlkey "
                 "parameter, which the table also keeps in its own column. Account Number is the stored "
                 "userId.",
        "paths": ('*/com.dropbox.android/global/viewedlinkshistory/viewedlinkhistorydir/viewed_links_history.db*',),
        "output_types": "standard",
        "artifact_icon": "link",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 1 row",
        },
    },
    "dropbox_photos": {
        "name": "Dropbox - Photos",
        "description": "Photos and videos in the photo list of the Dropbox app, with the date stored for each",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the photos table of photosdir/photos.db. Date is the stored text, which has no "
                 "time zone, and what it records was not established: read as UTC, it is between 4 hours "
                 "and about 7 days before Server Modified in Dropbox - Files on the 7 rows of the tested "
                 "images. Two rows differ by exactly 4 hours, so with a time zone applied they could be "
                 "the same moment. Duration and locallyDeleted are reported as stored. Account Number is "
                 "the number in the name of the folder that holds the database.",
        "paths": ('*/com.dropbox.android/u*/photosdir/photos.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "image",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 7 rows",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 7 rows",
        },
    },
    "dropbox_contacts": {
        "name": "Dropbox - Contacts",
        "description": "Contacts cached by the Dropbox app, with names, email addresses and phone numbers",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the remote_contacts table of contactscache/contacts.db. Account Holder is Yes "
                 "when the stored isMe is 1. The other columns are reported as stored. Last Interaction "
                 "and Total Interactions were 0 in every row of the tested images, so the unit of the "
                 "first is not established. A contact here does not show that the two people were in "
                 "touch. Account Number is the number in the name of the folder that holds the database.",
        "paths": ('*/com.dropbox.android/u*/contactscache/contacts.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 2 rows",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 2 rows",
        },
    },
    "dropbox_searches": {
        "name": "Dropbox - Searches",
        "description": "Search terms and items opened from search results in the Dropbox app",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the recent_search_queries and recently_viewed_searches tables of "
                 "recentsearchesdir/recentSearches.db. Record says which table a row came from, and the "
                 "meanings come from the table and column names: both tables were empty on the tested "
                 "images. dateModified is reported as stored because its unit was not seen. The tables on "
                 "the tested images have no column for the time of a search. Account Number is the number "
                 "in the name of the folder that holds the database.",
        "paths": ('*/com.dropbox.android/u*/recentsearchesdir/recentSearches.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "search",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 0 rows",
        },
    },
    "dropbox_file_views": {
        "name": "Dropbox - File Views",
        "description": "File views recorded by the Dropbox app, with the time and path of each",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the file_views table of fileviewlogger/file_view_logger.db, which was empty on "
                 "the tested images, so the meanings come from the column names. Time is actionTimeUtcMs, "
                 "read as Unix milliseconds: the name gives the unit, and the epoch is assumed because "
                 "there was no row to check it with. The stored number is in its own column. viewOpType "
                 "and source are reported as stored. Account Number is the number in the name of the "
                 "folder that holds the database.",
        "paths": ('*/com.dropbox.android/u*/fileviewlogger/file_view_logger.db*',),
        "output_types": "standard",
        "artifact_icon": "eye",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 0 rows",
        },
    },
    "dropbox_manual_uploads": {
        "name": "Dropbox - Manual Uploads",
        "description": "Upload tasks of the Dropbox app, with the file on the device and its Dropbox path",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Cloud & Files",
        "notes": "Read from the upload_tasks table of manualuploads/manual_uploads.db, which was empty on "
                 "the tested images, so the meanings come from the column names. enqueueTs is reported as "
                 "stored because its unit was not established. A row is a task and does not show that the "
                 "upload finished. Account Number is the number in the name of the folder that holds the "
                 "database.",
        "paths": ('*/com.dropbox.android/u*/manualuploads/manual_uploads.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "upload",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.dropbox.android | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.dropbox.android | 0 rows",
        },
    },
}

import base64
import binascii
import datetime
import json
import os
import re
import sqlite3

from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, get_sqlite_db_records, check_in_media,
                              logfunc)
from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files

# Preference names whose value is an epoch milliseconds timestamp.
_TIME_PREFS = {
    'USER_SIGN_UP_DATE': 'User Sign Up Date',
    'LAST_USER_LOGIN_TIME': 'Last User Login Time',
    'NOTIFICATION_PERMISSION_REQUEST_TIMESTAMP': 'Notification Permission Requested',
    'LAST_TIME_OVER_QUOTA_WARNING_PAGE_SHOWN': 'Over Quota Warning Shown',
}

# Preference names reported as stored text.
_TEXT_PREFS = {
    'PHOTO_UPLOAD_LAST_DESTINATION': 'Photo Upload Last Destination',
    'LAST_URI': 'Last URI',
    'IS_SIGN_UP': 'Is Sign Up',
    'UPGRADE_SOURCE_FOR_JTBD': 'Upgrade Source',
}

_EMAIL_RE = re.compile(r'[\w.+-]+@[\w-]+\.[\w.-]+')
_ACCOUNT_FOLDER_RE = re.compile(r'/com\.dropbox\.android/(?:cache/)?u(\d+)/')
_CASE_TAG_RE = re.compile(r'~case-[0-9a-f]+(?:-\d+)?$')
_DBID_RE = re.compile(r'dbid:[A-Za-z0-9_-]+')


def _read(path, query):
    """The rows of a query. A damaged database is logged and keeps the rows read before the damage,
    so it does not cost the other databases their rows."""
    rows = []
    try:
        for row in get_sqlite_db_records(path, query):
            rows.append(row)
    except sqlite3.Error as error:
        logfunc(f'Dropbox: {os.path.basename(path)} not read completely: {error}')
    return rows


def _account_files(context, name):
    """[(path, account number, Android user)] of every matched database whose name ends with name.

    The number is the prefix of a <number>-db.db or <number>-prefs.db file, or the number of the
    u<number> folder above it.
    """
    found = []
    for path in unique_files(context, keep_differing_views=True):
        path = str(path)
        if not path.endswith(name):
            continue
        relative = context.get_relative_path(path).replace('\\', '/')
        folder = _ACCOUNT_FOLDER_RE.search(relative)
        number = folder.group(1) if folder else relative.rsplit('/', 1)[-1][:-len(name)]
        found.append((path, number, android_user(relative)))
    return found


def _account_rows(context, name, query=None, reader=None):
    """(rows, source paths) of a query, or of reader(path), on every matched database, each row followed by the account
    number and the Android user."""
    file_rows = [(path, [(*row, account, user) for row in (reader(path) if reader else _read(path, query))])
                 for path, account, user in _account_files(context, name)]
    return union_view_rows(context, file_rows), '\n'.join(path for path, _ in file_rows)


def _ms_to_utc(value):
    """Unix milliseconds as UTC with the milliseconds kept, or None when there is no usable time."""
    try:
        if not value:
            return None
        return (datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)
                + datetime.timedelta(milliseconds=int(value)))
    except (TypeError, ValueError, OverflowError):
        return None


def _protobuf_strings(value):
    """Readable strings from a base64 wrapped protobuf preference value."""
    if not value:
        return []
    try:
        raw = base64.b64decode(value + '==')
    except (binascii.Error, ValueError):
        return []
    return [match.decode('utf-8', 'replace')
            for match in re.findall(rb'[ -~]{4,}', raw)]


@artifact_processor
def dropbox_files(context):
    data_list = []

    query = '''
    SELECT server_modified_millis, modified_millis, local_modified, accessed_millis,
           _display_name, path, bytes, mime_type, is_dir, is_favorite, shared_folder_id,
           read_only, is_vault_folder, revision
    FROM dropbox
    ORDER BY server_modified_millis
    '''
    rows, sources = _account_rows(context, '-db.db', query)
    for record in rows:
        data_list.append((*(_ms_to_utc(value) for value in record[:4]), *record[4:]))

    data_headers = (
        ('Server Modified', 'datetime'),
        ('Modified', 'datetime'),
        ('Local Modified', 'datetime'),
        ('Accessed', 'datetime'),
        'Name',
        'Path',
        'Size (bytes)',
        'MIME Type',
        'is_dir (as stored)',
        'is_favorite (as stored)',
        'Shared Folder ID',
        'read_only (as stored)',
        'is_vault_folder (as stored)',
        'Revision',
        'Account Number',
        'Android User',
    )
    return data_headers, data_list, sources


def _account_values(source_path):
    data_list = []

    prefs = {}
    for record in _read(
            source_path, 'SELECT pref_name, pref_value FROM DropboxAccountPrefs'):
        prefs[record[0]] = record[1]

    # Identity values live in the base64 protobuf blobs. The same value appears in more than
    # one preference, so each (property, value) pair is reported once with every preference it
    # was matched from, rather than repeated per preference.
    matched = {}
    raw_matches = {}

    def _record(prop, value, pref_name, raw_text):
        if not value:
            return
        matched.setdefault((prop, value), []).append(pref_name)
        raw_matches.setdefault((prop, value), []).append({
            'source_preference': pref_name, 'matched_text': raw_text})

    for pref_name in ('ACCOUNT_INFO', 'FULL_ACCOUNT_INFO_V2', 'PLAN_INFO_V2'):
        strings = _protobuf_strings(prefs.get(pref_name))
        if not strings:
            continue
        joined = ' '.join(strings)
        email = _EMAIL_RE.search(joined)
        dbid = _DBID_RE.search(joined)
        if email:
            _record('Email', email.group(0), pref_name, email.group(0))
        if dbid:
            _record('Dropbox ID', dbid.group(0), pref_name, dbid.group(0))
        for value in strings:
            cleaned = value.strip('"*() ')
            if cleaned and cleaned.startswith('Dropbox '):
                _record('Plan', cleaned, pref_name, value)

    candidate_labels = {
        'Email': 'Email-shaped Text Candidate',
        'Dropbox ID': 'dbid:-prefixed Text Candidate',
        'Plan': 'Dropbox-prefixed Text Candidate',
    }
    for (prop, value), pref_names in matched.items():
        raw_text = json.dumps(raw_matches[(prop, value)], ensure_ascii=False,
                              separators=(',', ':'))
        data_list.append((candidate_labels[prop], value, raw_text, ', '.join(pref_names)))

    for pref_name, label in _TEXT_PREFS.items():
        if prefs.get(pref_name):
            data_list.append((label, prefs[pref_name], '', pref_name))

    for pref_name, label in _TIME_PREFS.items():
        value = prefs.get(pref_name)
        if not value:
            continue
        try:
            data_list.append((label, convert_unix_ts_to_utc(int(value)), '', pref_name))
        except (TypeError, ValueError):
            data_list.append((label, value, '', pref_name))

    return data_list


@artifact_processor
def dropbox_account(context):
    data_list, sources = _account_rows(context, '-prefs.db', reader=_account_values)

    data_headers = (
        'Property / Candidate',
        'Value / Derived Display',
        'Raw Matched Candidate Text (JSON)',
        'Source Preference',
        'Account Number',
        'Android User',
    )
    return data_headers, data_list, sources


def _cached_pictures(context):
    """{(Android user, account number, cloud path, size), lower case: (file, cloud path, size)} of the
    app's cached thumbnails."""
    pictures = {}
    for path in unique_files(context):
        path = str(path)
        relative = context.get_relative_path(path).replace('\\', '/')
        folder = _ACCOUNT_FOLDER_RE.search(relative)
        if not folder or not relative[folder.end():].startswith('tmp/') or not os.path.isfile(path):
            continue
        cloud_path, _, file_name = relative[folder.end() + len('tmp'):].rpartition('/')
        # The seeker adds ~case-<tag> to a copy whose name differs only in case from another.
        size = _CASE_TAG_RE.sub('', file_name.rsplit('.', 1)[0])
        pictures.setdefault((android_user(relative), folder.group(1), cloud_path.lower(), size.lower()),
                            (path, cloud_path, size))
    return pictures


@artifact_processor
def dropbox_thumbnails(context):
    data_list = []
    query = '''
    SELECT dropbox_canon_path, thumb_size, format, revision
    FROM thumbnail_info
    ORDER BY dropbox_canon_path
    '''
    def media(picture, cloud_path):
        name = os.path.splitext(os.path.basename(str(cloud_path)))[0] + os.path.splitext(picture)[1]
        return check_in_media(picture, name)

    pictures = _cached_pictures(context)
    named = set()
    rows, sources = _account_rows(context, '-db.db', query)
    for cloud_path, size, *rest, account, user in rows:
        key = (user, account, str(cloud_path).lower(), str(size).lower())
        named.add(key)
        thumbnail = media(pictures[key][0], cloud_path) if key in pictures else None
        data_list.append((thumbnail, cloud_path, size, *rest, account, user))
    for key, (picture, cloud_path, size) in sorted(pictures.items()):
        if key not in named:
            sources += ('\n' if sources else '') + picture
            data_list.append((media(picture, cloud_path), cloud_path, size, '', '', key[1], key[0]))

    data_headers = (
        ('Thumbnail', 'media'),
        'Cloud Path',
        'Thumbnail Size',
        'Format',
        'Revision',
        'Account Number',
        'Android User',
    )
    return data_headers, data_list, sources


@artifact_processor
def dropbox_recent_activity(context):
    rows, sources = _account_rows(context, 'recents.db', '''
    SELECT actionTimeStamp, eventType, CASE isDir WHEN 1 THEN 'Folder' WHEN 0 THEN 'File' ELSE isDir END,
           fileName, filePath, sharedLinkName, sharedLinkUrl, isInVault
    FROM recents
    ORDER BY actionTimeStamp
    ''')
    data_list = [(_ms_to_utc(row[0]), *row[1:]) for row in rows]
    data_headers = (('Action Time', 'datetime'), 'Action', 'Item', 'Name', 'Path', 'Shared Link Name',
                    'Shared Link URL', 'In Vault (as stored)',
                    'Account Number', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def dropbox_shared_links_opened(context):
    rows, sources = _account_rows(context, 'viewed_links_history.db', '''
    SELECT timestamp_ms, url, userId
    FROM ViewedLinkEntry
    ORDER BY timestamp_ms
    ''')
    data_list = [(_ms_to_utc(row[0]), row[1], row[2], row[-1]) for row in rows]
    return (('Time', 'datetime'), 'URL', 'Account Number', 'Android User'), data_list, sources


@artifact_processor
def dropbox_photos(context):
    data_list, sources = _account_rows(context, 'photos.db', '''
    SELECT date, path, type, duration, locallyDeleted, fileObjId, revision
    FROM photos
    ORDER BY sortKey
    ''')
    data_headers = ('Date (as stored)', 'Path', 'Type', 'Duration (as stored)', 'locallyDeleted (as stored)',
                    'File ID', 'Revision', 'Account Number', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def dropbox_contacts(context):
    data_list, sources = _account_rows(context, 'contacts.db', '''
    SELECT displayName, originalEmails, phoneNumbers, CASE isMe WHEN 1 THEN 'Yes' ELSE 'No' END, type,
           memberNames, displayDetails, lastInteraction, totalInteractions, dbxAccountId
    FROM remote_contacts
    ORDER BY id
    ''')
    data_headers = ('Name', 'Email Addresses', 'Phone Numbers', 'Account Holder', 'Type', 'Group Members',
                    'Details', 'Last Interaction (as stored)', 'Total Interactions', 'Dropbox Account ID',
                    'Account Number', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def dropbox_searches(context):
    data_list, sources = _account_rows(context, 'recentSearches.db', '''
    SELECT 'Search Term', query, scope, NULL, NULL, NULL FROM recent_search_queries
    UNION ALL
    SELECT 'Item Opened', title, scope, path, url, dateModified FROM recently_viewed_searches
    ''')
    data_headers = ('Record', 'Search Term Or Title', 'Scope (as stored)', 'Path', 'URL',
                    'dateModified (as stored)', 'Account Number', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def dropbox_file_views(context):
    rows, sources = _account_rows(context, 'file_view_logger.db', '''
    SELECT actionTimeUtcMs, path, url, CASE isDir WHEN 1 THEN 'Folder' WHEN 0 THEN 'File' ELSE isDir END,
           viewOpType, source, rev, actionTimeUtcMs
    FROM file_views
    ORDER BY actionTimeUtcMs
    ''')
    data_list = [(_ms_to_utc(row[0]), *row[1:]) for row in rows]
    data_headers = (('Time', 'datetime'), 'Path', 'URL', 'Item', 'viewOpType (as stored)',
                    'source (as stored)', 'Revision', 'actionTimeUtcMs (as stored)', 'Account Number', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def dropbox_manual_uploads(context):
    data_list, sources = _account_rows(context, 'manual_uploads.db', '''
    SELECT enqueueTs, fileUri, path, mimeType, fileSizeInBytes, streamPosition, attemptCount, failureCount
    FROM upload_tasks
    ORDER BY enqueueTs
    ''')
    data_headers = ('enqueueTs (as stored)', 'File On Device', 'Dropbox Path', 'MIME Type',
                    'Size (bytes)', 'Stream Position (as stored)', 'Attempts', 'Failures',
                    'Account Number', 'Android User')
    return data_headers, data_list, sources
