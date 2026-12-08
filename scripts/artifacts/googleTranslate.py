__artifacts_v2__ = {
    "google_translate_history": {
        "name": "Google Translate - History",
        "description": "Translation history entries the Google Translate app keeps in its "
                       "portable_geller database, with two texts and the language code read "
                       "with each",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-08",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Productivity",
        "notes": "portable_geller_<account>.db holds rows typed by data_type in geller_key_table, each "
                 "pointing at a protobuf blob in geller_data_table by data_id. Only the TRANSLATE_HISTORY_ENTRIES "
                 "rows are reported; the rows of the other two data types on kevin_pocox7_a15, GELLER_CONFIG and "
                 "PRIVACY_SETTINGS, are left out, and what they hold is not established. A history row whose "
                 "payload row is missing or does not decode is still reported, with blank texts and language codes "
                 "(neither occurs on kevin_pocox7_a15). The blob is decoded without the app's schema; fields 2 to 5 "
                 "of field 133.1 are read as bytes and named from the data examined: fields 4 and 5 hold language "
                 "codes, field 2 is read as the text in the field 4 language and field 3 as the text in the field 5 "
                 "language. On kevin_pocox7_a15 the script of each text matched the code read with it on 58 of 60 "
                 "rows; of the other two, one has 'auto' in field 4 and one has a field 2 text in CJK script beside "
                 "'en'. Which of the two texts was typed and which was the translation is not established. Entry "
                 "Timestamp is the key row's timestamp_micro, read as microseconds since the Unix epoch and shown to "
                 "the whole second; the column name gives the unit, the epoch is not sourced from the app, and read "
                 "that way all 60 values on kevin_pocox7_a15 fall in the months before the extraction. A stored 0 is "
                 "left blank (none occurs on kevin_pocox7_a15). Whether the time marks when the translation was made "
                 "or when the entry synced is not established. Account is the part of the file name after "
                 "portable_geller_. Android User is the user whose storage holds the database; the duplicate "
                 "storage views of one database are read once. Delete Status, Sync Status, Deletion Sync Status and "
                 "Times Used are the delete_status, sync_status, deletion_sync_status and num_times_used columns, "
                 "shown as stored, with NULL shown blank. On kevin_pocox7_a15 Delete Status is DELETION_PROCESSED on "
                 "all 60 rows, which are still in the table, so what the value means is not established. The key "
                 "column is not reported: it holds one value on all 60 history rows of kevin_pocox7_a15. Whether the "
                 "database also holds entries synced from other devices signed in to the same account is not "
                 "established. Other stores of the app are not read: on kevin_pocox7_a15 the historydb_sql, "
                 "favoritedb_sql, phrasebookdb and transcribe.db databases in the same folder hold no entries, and "
                 "the app's other databases, preference files and the other tables of this database were not "
                 "examined for this artifact.",
        "paths": ('*/com.google.android.apps.translate/databases/portable_geller_*.db*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "galaxys10_a10": "Android 10 | no app data | 0 rows",
            "hickman_a13": "Android 13 | no app data | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 60 rows",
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
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, decode_protobuf, get_sqlite_db_records, \
    logfunc

# Forces the text fields to bytes, so a short text is never guessed to be a nested message.
_ENTRY_TYPEDEF = {'133': {'type': 'message', 'message_typedef': {
    '1': {'type': 'message', 'message_typedef': {
        '2': {'type': 'bytes'}, '3': {'type': 'bytes'},
        '4': {'type': 'bytes'}, '5': {'type': 'bytes'}}}}}}

# The history rows of geller_key_table, each with its payload when one is stored (LEFT JOIN).
_QUERY = '''
    SELECT k.timestamp_micro, k.delete_status, k.sync_status, k.deletion_sync_status, k.num_times_used, d.data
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
        if not (name.startswith('portable_geller_') and name.endswith('.db')):
            continue
        relative = context.get_relative_path(file_found)
        account = name[len('portable_geller_'):-len('.db')]
        user = android_user(relative)
        records = list(get_sqlite_db_records(file_found, _QUERY))
        if records:
            source_paths.append(file_found)
        for timestamp, *status, data in records:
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
