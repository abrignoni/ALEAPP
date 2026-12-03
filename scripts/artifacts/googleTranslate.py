__artifacts_v2__ = {
    "google_translate_history": {
        "name": "Google Translate - History",
        "description": "Translation history entries the Google Translate app keeps in its "
                       "portable_geller database, with the text, its translation and both "
                       "language codes",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-08",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Productivity",
        "notes": "portable_geller_<account>.db holds rows keyed by data_type in geller_key_table, each pointing "
                 "at a protobuf blob in geller_data_table by data_id. Only the TRANSLATE_HISTORY_ENTRIES rows are "
                 "reported; the GELLER_CONFIG and PRIVACY_SETTINGS rows held settings and are left out. A history "
                 "row whose data_id is empty or points to no blob is still reported, with blank texts and language "
                 "codes. The blob is decoded without a schema and its fields are named from the data examined: in "
                 "field 133.1, fields 4 and 5 held language codes, and field 2 is read as the text in the field 4 "
                 "language and field 3 as the text in the field 5 language because the script of each text matched "
                 "the language code read with it. Which of the two was the source text is not established. Entry "
                 "Timestamp is the key row's timestamp_micro, microseconds since the Unix epoch (a stored 0 is left blank, as no time); "
                 "whether it marks when "
                 "the translation was made or when the entry synced is not established. Account is taken from the "
                 "database file name. Android User is the user whose storage holds the database; the duplicate storage "
                 "views of one database are read once. Delete Status, Sync Status, Deletion Sync Status and Times Used "
                 "are the delete_status, sync_status, deletion_sync_status and num_times_used columns, shown as stored "
                 "(blank when the database has no such column); what a delete status means for an entry that is still "
                 "listed is not established. The key column is not reported: it held one value on every row seen. "
                 "Whether the database also holds entries "
                 "synced from other devices signed in to the same account is not established. The other stores of the "
                 "app are not read: the historydb_sql and favoritedb_sql databases in the same folder, phrasebookdb and "
                 "transcribe.db. The field naming was established on a private sample, where every row held both texts "
                 "and both language codes. The public images userb2_a13 and pixel7a_a14 hold the app without a "
                 "portable_geller database; the other public images in sample_data hold no data of the app.",
        "paths": ('*/com.google.android.apps.translate/databases/portable_geller_*.db*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "galaxys10_a10": "Android 10 | no app data | 0 rows",
            "hickman_a13": "Android 13 | no app data | 0 rows",
            "pixel3_a11": "Android 11 | no app data | 0 rows",
            "pixel3_a12": "Android 12 | no app data | 0 rows",
            "pixel7a_a14": "Android 14 | no portable_geller database | 0 rows",
            "samsunga53_a14": "Android 14 | no app data | 0 rows",
            "userb2_a13": "Android 13 | no portable_geller database | 0 rows",
        },
    },
}

import os
import struct

from google.protobuf.message import DecodeError

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, decode_protobuf, does_column_exist_in_db, \
    get_sqlite_db_records, logfunc

# Forces the text fields to bytes, so a short text is never guessed to be a nested message.
_ENTRY_TYPEDEF = {'133': {'type': 'message', 'message_typedef': {
    '1': {'type': 'message', 'message_typedef': {
        '2': {'type': 'bytes'}, '3': {'type': 'bytes'},
        '4': {'type': 'bytes'}, '5': {'type': 'bytes'}}}}}}

# Columns of geller_key_table shown as stored; one missing from a database gives a blank cell.
_STATUS = ('delete_status', 'sync_status', 'deletion_sync_status', 'num_times_used')


def _query(path):
    """The history rows of geller_key_table, each with its payload when one is stored (LEFT JOIN)."""
    status = ', '.join(f'k.{c}' if does_column_exist_in_db(path, 'geller_key_table', c) else 'NULL' for c in _STATUS)
    return f'''
    SELECT k.timestamp_micro, {status}, d.data
    FROM geller_key_table k LEFT JOIN geller_data_table d ON d._id = k.data_id
    WHERE k.data_type = 'TRANSLATE_HISTORY_ENTRIES'
    ORDER BY k.timestamp_micro
'''


def _text(entry, field):
    value = entry.get(field)
    return value.decode('utf-8', 'replace') if isinstance(value, bytes) else ''


def _entry(data, relative):
    """Field 133.1 of a history blob; {} when there is no blob or it does not decode."""
    if data is None:
        return {}
    try:
        entry = decode_protobuf(bytes(data), _ENTRY_TYPEDEF)[0].get('133', {}).get('1', {})
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, struct.error, DecodeError) as error:
        logfunc(f'Google Translate: an entry in {relative} did not decode: {type(error).__name__}')
        return {}
    return entry if isinstance(entry, dict) else {}


@artifact_processor
def google_translate_history(context):
    data_headers = (('Entry Timestamp', 'datetime'), 'Android User', 'Language A', 'Text A', 'Language B', 'Text B',
                    'Account', 'Delete Status (as stored)', 'Sync Status (as stored)',
                    'Deletion Sync Status (as stored)', 'Times Used (as stored)')
    data_list, source_paths = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        name = os.path.basename(file_found)
        # * in the path pattern crosses folders: only a direct child of the app's databases folder is read
        if file_found.replace('\\', '/').split('/')[-3:-1] != ['com.google.android.apps.translate', 'databases']:
            continue
        if not (name.startswith('portable_geller_') and name.endswith('.db')):
            continue
        source_paths.append(file_found)
        relative = context.get_relative_path(file_found)
        account = name[len('portable_geller_'):-len('.db')]
        user = android_user(relative)
        for timestamp, *status, data in get_sqlite_db_records(file_found, _query(file_found)):
            entry = _entry(data, relative)
            data_list.append((
                convert_unix_ts_to_utc(timestamp / 1_000_000) if isinstance(timestamp, int) and timestamp else '',
                user,
                _text(entry, '4'),
                _text(entry, '2'),
                _text(entry, '5'),
                _text(entry, '3'),
                account,
                *('' if value is None else value for value in status),
            ))
    return data_headers, data_list, '\n'.join(source_paths)
