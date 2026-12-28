__artifacts_v2__ = {
    "get_amazon_account_store": {
        "name": "Amazon Shopping - Account Store",
        "description": "Rows from the accounts, userdata, tokens and device_data tables in "
                       "map_data_storage.db, reported under the app's own key "
                       "names with their per-row timestamps. Values are reported as stored. "
                       "Deleted and Dirty are shown as YES or NO.",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "Dorai, Hutchinson, Rodriguez and Karabiyik describe the accounts table "
                 "as holding the accounts used with the app and userdata as holding "
                 "per-account details (name, username, account id, device name and "
                 "authentication tokens), with each row flagged for deletion state. On a "
                 "tested sample the userdata keys carried the app's own com.amazon.dcp.sso "
                 "names for username, first name, account id and device name, and the "
                 "tokens table carried cookies and OAuth tokens; values are reported as "
                 "stored and their meaning beyond the key name is not asserted. Timestamps "
                 "are read as Unix milliseconds; the unit has no cited source and no "
                 "recorded measurement. The Account column resolves the row's account id "
                 "to the accounts table's display name where present. On anne_a15 and "
                 "samsungs20_a13 the Account column was empty on every row.\n"
                 "Reference: Gokila Dorai, Shinelle Hutchinson, Beatriz Rodriguez and Umit "
                 "Karabiyik, 'Mobile Commerce - Analysis and Investigation of the Online "
                 "Safety, Privacy, and Data Forensics of Amazon and Etsy Apps', HICSS 2023, "
                 "https://aisel.aisnet.org/hicss-56/in/social_shopping/3/"
                 " When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. Android User is the Android user number taken from the path of the file a row came from. data/data is read as user 0. It is blank when the path is not under an app data folder, as for a rollback snapshot. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.amazon.mShop.android.shopping/databases/map_data_storage.db*',),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "anne_a15": "Android 15 | 5 rows",
            "samsungs20_a13": "Android 13 | 45 rows",
        },
    },
    "get_amazon_preferences": {
        "name": "Amazon Shopping - Preferences",
        "description": "Key and value rows from DataStore.xml, account_change_observer.xml "
                       "and MobileGrowthMetricsDataStore.xml, reported as stored.",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-08-16",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "Dorai, Hutchinson, Rodriguez and Karabiyik describe last_seen_account in "
                 "account_change_observer.xml as the account id of the last account signed "
                 "into the app, and MobileGrowthMetricsDataStore.xml as recording the last "
                 "time the app was started. Keys whose name ends in TIME_IN_MS or "
                 "Timestamp and whose value is a 13-digit number are additionally rendered "
                 "as Unix milliseconds beside the stored value; everything else is "
                 "reported as stored. No key on anne_a15 or samsungs20_a13 met both tests, so "
                 "Rendered Timestamp was empty on every row.\n"
                 "Reference: Gokila Dorai, Shinelle Hutchinson, Beatriz Rodriguez and Umit "
                 "Karabiyik, 'Mobile Commerce - Analysis and Investigation of the Online "
                 "Safety, Privacy, and Data Forensics of Amazon and Etsy Apps', HICSS 2023, "
                 "https://aisel.aisnet.org/hicss-56/in/social_shopping/3/"
                 " When the extraction holds one of these files under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes, every differing copy is read. Rows are compared on the reported columns other than Source File. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.amazon.mShop.android.shopping/shared_prefs/DataStore.xml',
                  '*/com.amazon.mShop.android.shopping/shared_prefs/account_change_observer.xml',
                  '*/com.amazon.mShop.android.shopping/shared_prefs/MobileGrowthMetricsDataStore.xml'),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "anne_a15": "Android 15 | 14 rows",
            "samsungs20_a13": "Android 13 | 16 rows",
        },
    },
    "get_amazon_image_cache_registry": {
        "name": "Amazon Shopping - Image Cache Registry",
        "description": "Rows from the FileCacheRegistry table in ssnapImageCacheRegistry.db: "
                       "cached image URL, feature name, file path, size, hit count and "
                       "timestamps read as Unix milliseconds (unit assumed).",
        "author": "@AlexisBrignoni",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "Reads the FileCacheRegistry table as stored. No tested image carried "
                 "this database, so the artifact is code present and unexercised: the "
                 "table's role, the millisecond unit assumed for the three time "
                 "columns and the byte unit assumed for size are not established."
                 " When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns other than Source File. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.amazon.mShop.android.shopping/databases/ssnapImageCacheRegistry.db*',),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "anne_a15": "Android 15 | no ssnapImageCacheRegistry.db found",
            "samsungs20_a13": "Android 13 | no ssnapImageCacheRegistry.db found",
            "kevin_pocox7_a15": "Android 15 | preload folder and package cache entry only, no app data folder, no ssnapImageCacheRegistry.db found",
            "samsunga53_a14": "Android 14 | app installed, data folder empty, no ssnapImageCacheRegistry.db found",
        },
    },
    "get_amazon_webview_state": {
        "name": "Amazon Shopping - Web View State",
        "description": "Saved web view fragment states from app_mashWebViewState: the "
                       "URL-looking regex matches in each state file, with the millisecond timestamp from "
                       "the file's own name.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "Each file in app_mashWebViewState is named <unix ms>MASHWebFragment<n> "
                 "and holds a base64 wrapped, gzip compressed Android saved-state parcel. "
                 "The parcel format is not parsed. One row per existing regex match includes "
                 "repeated matches, exact ASCII Matched Text and its zero-based byte offset "
                 "in the decompressed payload. Match Occurrence resets per file. The regex "
                 "takes http:// or https:// followed by 4 to 500 printable ASCII bytes; it can include "
                 "several printable tokens and does not establish URL boundaries or visits. "
                 "Display URL is derived by removing trailing double quotes; the raw Matched "
                 "Text retains them. On anne_a15 and samsungs20_a13 the matches were storefront URL-looking "
                 "text only."
                 " When the extraction holds one of these files under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes, every differing copy is read. Rows are compared on the reported columns. Android User is the Android user number taken from the path of the file a row came from. data/data is read as user 0. It is blank when the path is not under an app data folder, as for a rollback snapshot. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.amazon.mShop.android.shopping/app_mashWebViewState/*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "anne_a15": "Android 15 | 3 rows",
            "samsungs20_a13": "Android 13 | 5 rows",
        },
    },
}


import base64
import datetime
import gzip
import re
import sqlite3
import zlib
import xml.etree.ElementTree as ET

from os.path import isfile

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

_MS_KEY_RE = re.compile(r'(TIME_IN_MS|Timestamp)$', re.IGNORECASE)


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _rows(source_path, sql):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        return []
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except sqlite3.Error:
        rows = []
    db.close()
    return rows


def _yes_no(value):
    return 'YES' if value else 'NO'


@artifact_processor
def get_amazon_account_store(context):
    file_rows = []
    sources = []
    for file_found in [f for f in unique_files(context, keep_differing_views=True)
                       if f.endswith('map_data_storage.db')]:
        copy_rows = []
        source_file = android_user(context.get_relative_path(file_found))
        display_names = {row[0]: row[1] or '' for row in _rows(
            file_found, 'SELECT directed_id, display_name FROM accounts')}

        for directed_id, display_name, timestamp, deleted, dirty in _rows(file_found, '''
                SELECT directed_id, display_name, account_timestamp, account_deleted,
                       account_dirty FROM accounts'''):
            copy_rows.append((
                _ms_to_utc(timestamp), 'accounts', display_name or '', directed_id,
                'display_name', display_name, _yes_no(deleted), _yes_no(dirty),
                source_file))
        for table, account_col, key_col, value_col, ts_col in (
                ('userdata', 'userdata_account_id', 'userdata_key', 'userdata_value',
                 'userdata_timestamp'),
                ('tokens', 'token_account_id', 'token_key', 'token_value',
                 'token_timestamp'),
                ('device_data', 'device_data_namespace', 'device_data_key',
                 'device_data_value', 'device_data_timestamp')):
            deleted_col = table.rstrip('s') + '_deleted' if table != 'device_data' else 'device_data_deleted'
            dirty_col = table.rstrip('s') + '_dirty' if table != 'device_data' else 'device_data_dirty'
            for account, key, value, timestamp, deleted, dirty in _rows(file_found, f'''
                    SELECT {account_col}, {key_col}, {value_col}, {ts_col},
                           {deleted_col}, {dirty_col} FROM {table}'''):
                copy_rows.append((
                    _ms_to_utc(timestamp), table, display_names.get(account, ''),
                    account, key, value, _yes_no(deleted), _yes_no(dirty), source_file))
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_headers = (('Timestamp', 'datetime'), 'Table', 'Account', 'Account ID / Namespace',
                    'Key', 'Value (as stored)', 'Deleted', 'Dirty', 'Android User')
    data_list = union_view_rows(context, file_rows, ignore=(len(data_headers) - 1,))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_amazon_preferences(context):
    file_rows = []
    sources = []
    files = unique_files(context, keep_differing_views=True)
    for file_name in ('DataStore.xml', 'account_change_observer.xml',
                      'MobileGrowthMetricsDataStore.xml'):
        for file_found in [f for f in files if f.replace('\\', '/').rsplit('/', 1)[-1] == file_name]:
            sources.append(file_found)
            source_file = context.get_relative_path(file_found)
            try:
                root = ET.parse(file_found).getroot()
            except (ET.ParseError, OSError, ValueError):
                continue
            copy_rows = []
            for node in root:
                name = node.attrib.get('name', '')
                value = node.attrib.get('value', node.text)
                if value is None:
                    continue
                value = str(value)
                rendered = ''
                if _MS_KEY_RE.search(name) and value.isdigit() and len(value) == 13:
                    rendered = _ms_to_utc(value)
                copy_rows.append((rendered, name, value, source_file))
            file_rows.append((file_found, copy_rows))

    data_headers = (('Rendered Timestamp', 'datetime'), 'Key', 'Value (as stored)',
                    'Source File')
    data_list = union_view_rows(context, file_rows, ignore=(len(data_headers) - 1,))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_amazon_image_cache_registry(context):
    file_rows = []
    sources = []
    for file_found in [f for f in unique_files(context, keep_differing_views=True)
                       if f.endswith('ssnapImageCacheRegistry.db')]:
        copy_rows = []
        sources.append(file_found)
        source_file = context.get_relative_path(file_found)
        for (url, feature, size, file_path, last_accessed, expiry, last_modified,
             hits) in _rows(file_found, '''
                SELECT url, featureName, size, filePath, lastAccessed, expiryDate,
                       lastModified, numHits FROM FileCacheRegistry
                ORDER BY lastAccessed'''):
            copy_rows.append((
                _ms_to_utc(last_accessed), _ms_to_utc(last_modified), _ms_to_utc(expiry),
                url, feature, file_path, size, hits, source_file))
        file_rows.append((file_found, copy_rows))

    data_headers = (('Last Accessed', 'datetime'), ('Last Modified', 'datetime'),
                    ('Expiry', 'datetime'), 'URL', 'Feature Name', 'File Path',
                    'Size (bytes)', 'Hit Count', 'Source File')
    data_list = union_view_rows(context, file_rows, ignore=(len(data_headers) - 1,))
    return data_headers, data_list, '\n'.join(sources)


_STATE_NAME_RE = re.compile(r'^(\d{13})MASHWebFragment')
_URL_RE = re.compile(rb'https?://[\x20-\x7e]{4,500}')


@artifact_processor
def get_amazon_webview_state(context):
    file_rows = []
    sources = []
    for file_found in unique_files(context, keep_differing_views=True):
        name = file_found.replace('\\', '/').rsplit('/', 1)[-1]
        match = _STATE_NAME_RE.match(name)
        if not match or not isfile(file_found):
            continue
        sources.append(file_found)
        source_file = context.get_relative_path(file_found)
        try:
            with open(file_found, 'rb') as handle:
                data = gzip.decompress(base64.b64decode(handle.read()))
        except (OSError, ValueError, EOFError, zlib.error) as ex:
            logfunc(f'get_amazon_webview_state: could not decode {source_file}: {type(ex).__name__}')
            continue
        copy_rows = []
        for position, found in enumerate(_URL_RE.finditer(data), 1):
            matched_text = found.group(0).decode('ascii')
            display_url = matched_text.rstrip('"')
            copy_rows.append((
                _ms_to_utc(match.group(1)), name, position, found.start(),
                matched_text, display_url, android_user(source_file)))
        file_rows.append((file_found, copy_rows))

    data_headers = (('State Timestamp', 'datetime'), 'State File', 'Match Occurrence',
                    'Decompressed Byte Offset', 'Matched Text (as stored)',
                    'Display URL (derived)', 'Android User')
    data_list = union_view_rows(context, file_rows, ignore=(len(data_headers) - 1,))
    return data_headers, data_list, '\n'.join(sources)
