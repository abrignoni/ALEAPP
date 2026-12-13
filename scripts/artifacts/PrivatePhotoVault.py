__artifacts_v2__ = {
    "private_photo_vault_account": {
        "name": "Private Photo Vault - Account Usage",
        "description": "Install date, key event count and last key event date from the Private Photo Vault app's "
                       "APP_PREFERENCES.xml file, with the two dates converted from Unix "
                       "milliseconds to UTC and the counts as stored.",
        "author": "@Gear-I & Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-11-26",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "On pixel7a_a14 this preferences file holds 15 entries and none is named as an "
                 "email, password or PIN field. On pixel3_a12 the file holds 11 entries, and four "
                 "are named aesEncryptedEmail, rsaEncryptedEmailKey, aesEncryptedPasscode and "
                 "rsaEncryptedPasscodeKey. This module does not read those four entries. "
                 "The module reads six named entries and does not "
                 "search the file for others. The six values are two dates, three numbers and "
                 "one flag. None is a user identity field. 'Key Event Count' and 'Last Key Event' come "
                 "from two preferences the app names keyEventCount and lastKeyEventDate. No "
                 "source for their meaning was found, so this module does not say what triggers "
                 "them. The count is reported as stored and the date is converted from Unix "
                 "milliseconds to UTC. On pixel7a_a14 (1 row), the one recorded event's timestamp "
                 "is within a second before the stored creation date of each of the three media "
                 "rows, which does not establish what the event is. 'Uses Encrypted Preferences' "
                 "is the app's own usesEncryptedPreferencesV2 flag, reported as stored; what the "
                 "app does when it is set is not established here. 'Imported Media Count' and 'Minutes Spent "
                 "In App' are the importedMedia and minutesSpentInApp entries, reported as stored. "
                 "What updates them was not read from the app's code. This module does not look for "
                 "a PIN.",
        "paths": ('*/com.enchantedcloud.photovault/shared_prefs/APP_PREFERENCES.xml',),
        "output_types": ["standard"],
        "artifact_icon": "info-circle",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.enchantedcloud.photovault | 1 row",
        },
    },
    "private_photo_vault_albums": {
        "name": "Private Photo Vault - Albums",
        "description": "Albums recorded in Private Photo Vault's local database, each with its bucket identifier and creation time.",
        "author": "@Gear-I & Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-11-26",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Read from the app's own ppv.db, opened read-only alongside its write-ahead log (ppv.db-wal) so that any transaction committed to the log but not yet checkpointed into the main file is still included. On pixel7a_a14, two albums exist: one with bucket_id 'albums', which all three media rows (MIME type image/jpeg) point to, and one with bucket_id 'albums_decoy', whose creation_date is 7 milliseconds later, that no media row points to. This module reports the bucket_id exactly as stored rather than asserting what feature it belongs to. Creation Date (As Stored) is the creation_date text. Created is that text converted to UTC, and is filled only when the text carries a Z or a UTC offset; a value with neither is left blank in Created because no zone is recorded for it. Both stored values on pixel7a_a14 carry a UTC offset. A row whose creation_date is the schema's default, 2021-01-01T01:00:00.000Z, which both tables declare for the column, has a blank Created and the default in Creation Date (As Stored). No row on pixel7a_a14 holds it.",
        "paths": ('*/com.enchantedcloud.photovault/databases/ppv.db*',),
        "output_types": ["standard"],
        "artifact_icon": "album",
        "sample_data": {
            "emu_a16_ppv_known_20261126": "Android 16 | com.enchantedcloud.photovault 7.6.2 | 2 rows",
            "pixel7a_a14": "Android 14 | com.enchantedcloud.photovault | 2 rows",
        },
    },
    "private_photo_vault_media": {
        "name": "Private Photo Vault - Media",
        "description": "Media file records in Private Photo Vault's local database (MediaFile table), with each row's stored creation date, image width and height, the view count and original_file_name as stored, Favourite shown as Yes when is_favourite is non-zero or favourite_date holds a value, Deleted shown as Yes when is_deleted is non-zero, and the deleted_time, trashed_date, favourite_date, uploaded_date and video_thumbnail_path values as stored.",
        "author": "@Gear-I & Claude, @AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2026-08-17",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Read the same way as Private Photo Vault - Albums, including the write-ahead log. From ppv.db this module reads the Album and MediaFile tables, and the LoginRecord table in Private Photo Vault - Login Records. The Download, CircularLog and CachedPartAuthorization tables are not read. On pixel3_a12 (schema version 10) the database has the Download table and no CircularLog or CachedPartAuthorization table. On pixel7a_a14 the Download, CircularLog, CachedPartAuthorization and LoginRecord tables are all empty. On cookbook_a11 CircularLog holds 1 row, which this module does not report. The media content behind each row is not recovered by this module. On pixel7a_a14 the files at File Path and Thumbnail Path were not examined by this module. The database does store a per-file 'Encryption Key' and IV for each row. That stored value decodes from base64 to 48 bytes, which is not the length of a bare 32-byte AES key. This module does not look for a key that decrypts the files. The encryption_key and local_iv values are reported exactly as stored. How the 48 byte value relates to the key that encrypts the file is not established, and this module makes no attempt to decrypt the media itself. 'View Count' is reported as stored. 'Favourite' shows Yes when is_favourite is non-zero or favourite_date holds a value, and is blank otherwise. 'Deleted' shows Yes when is_deleted is non-zero and is blank otherwise. What updates them was not read from the app's code. One capture is described below. Creation Date (As Stored) is the creation_date text. Created is that text converted to UTC, and is filled only when the text carries a Z or a UTC offset; a value with neither is left blank in Created because no zone is recorded for it. All three stored values on pixel7a_a14 carry a UTC offset, two of them with a two digit fraction of a second. A row whose creation_date is the schema's default, 2021-01-01T01:00:00.000Z, which both tables declare for the column, has a blank Created and the default in Creation Date (As Stored). No row on pixel7a_a14 holds it. Image Width, Image Height and View Count are read where the MediaFile table has those columns and are blank where it does not. On pixel3_a12 (database schema version 10) the table has none of the three, and its 2 rows are reported with those columns blank. Deleted Time (As Stored), Trashed Date (As Stored), Favourite Date (As Stored) and Uploaded Date (As Stored) are the deleted_time, trashed_date, favourite_date and uploaded_date text columns, shown unchanged. Their format and what sets them were not read from the app's code. They are blank where the table has no such column. They held no value on any media row of pixel7a_a14, cookbook_a11 or pixel3_a12. On emu_a16_ppv_known_20261126 (app version 7.6.2, a known-data emulator capture) deleted_time, trashed_date and favourite_date each hold one value. Each is ISO 8601 text with a fraction of a second and a UTC offset, like creation_date. The three values have a three digit fraction. One creation_date on that key has two digits, so the fraction length is not fixed. There, favouriting one photo set favourite_date and left is_favourite at 0, while the app listed the photo under Favorites; removing the favourite cleared favourite_date again (recorded in the action log after the capture, so the capture does not show it). One photo was trashed and then permanently deleted from the app's trash. At capture its row holds trashed_date, a deleted_time 21 seconds later, and is_deleted 1. No capture was taken between the two actions, so which action set each value is not established. The row was still in MediaFile at capture, about 6 minutes later. uploaded_date was not exercised. The favourite_date rule comes from this one capture. It is not exercised on the other keys, where the column is empty. Original File Name (As Stored) is the original_file_name column, shown unchanged. On emu_a16_ppv_known_20261126 the four rows hold four different values. Together they are the four file names the images had in the folder they were imported from, per the action log. Which row belongs to which image was not checked. Only one import was made: four JPEG images from one folder through the app's Import screen. What the app writes for any other route or file type was not exercised. The MediaFile table has no original_file_name column on pixel7a_a14, cookbook_a11 and pixel3_a12, and the report column is blank there. A blank cell does not tell a table without the column apart from a row with no stored name. No row with the column present and empty was seen. Video Thumbnail Path is the video_thumbnail_path column, shown unchanged; the file at that path is not examined. MediaFile declares the column on pixel3_a12 (schema version 10), hickman_a13 (14) and pixel7a_a14 (20), and it held no value on any of their 7 media rows. Verifying Video Thumbnail Path needs an extraction that holds a vault video with a value in that column, and none is available at the moment.",
        "paths": ('*/com.enchantedcloud.photovault/databases/ppv.db*',),
        "output_types": ["standard", "timeline"],
        "artifact_icon": "photo",
        "sample_data": {
            "emu_a16_ppv_known_20261126": "Android 16 | com.enchantedcloud.photovault 7.6.2 | 4 rows",
            "pixel7a_a14": "Android 14 | com.enchantedcloud.photovault | 3 rows",
            "hickman_a13": "Android 13 | com.enchantedcloud.photovault | 2 rows",
            "pixel3_a12": "Android 12 | com.enchantedcloud.photovault | 2 rows",
        },
    },
    "private_photo_vault_login_records": {
        "name": "Private Photo Vault - Login Records",
        "description": "Rows of the LoginRecord table in Private Photo Vault's local database: each row's stored date, type, latitude, longitude, original file path and uid.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-26",
        "last_update_date": "2026-11-26",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Read from the LoginRecord table of ppv.db the same way as Private Photo Vault - Albums, including the write-ahead log. On pixel7a_a14, cookbook_a11 and pixel3_a12 the table is declared with uid, orig_file_path, date, type, latitude and longitude columns. Date (as stored) is the date text. Date is that text converted to UTC, filled only when the text is ISO 8601 and carries a Z or a UTC offset. The format the app writes in this column is not established. Type (as stored), Original File Path (as stored) and UID are the stored values, unchanged. Latitude and Longitude are the stored numbers. In LAVA a whole-number coordinate is stored without its decimal point. The app's source was not read, so what a row records, what the type values mean, what the file at the original path is and how the position was obtained are not established. A column the table lacks is blank. The table is present and empty on pixel7a_a14, cookbook_a11, pixel3_a12 and emu_a16_ppv_known_20261126, so this artifact is not exercised on real data. Version 7.6.2 has a Break-In Report feature that needs a paid upgrade. It was not enabled on emu_a16_ppv_known_20261126. Whether that feature writes this table is not established. There one correct-PIN unlock wrote no row. No wrong-PIN attempt was made. A row is written to the KML export only when both coordinates are present and neither is 0. A row with a blank Date is written to the timeline with no time, and its KML point is named N/A. The KML and timeline outputs were checked on made-up rows only. Each ppv.db found is read once, and Android User is the user the database's path denotes: 0 for data/data, the number in the path for data/user/<n> and the other per-user layouts, and blank for any other path. No column other than Android User separates two databases.",
        "paths": ('*/com.enchantedcloud.photovault/databases/ppv.db*',),
        "output_types": ["standard", "timeline", "kml"],
        "artifact_icon": "lock",
        "sample_data": {
            "emu_a16_ppv_known_20261126": "Android 16 | com.enchantedcloud.photovault 7.6.2 | 0 rows",
            "pixel7a_a14": "Android 14 | com.enchantedcloud.photovault | 0 rows",
            "cookbook_a11": "Android 11 | com.enchantedcloud.photovault | 0 rows",
            "pixel3_a12": "Android 12 | com.enchantedcloud.photovault | 0 rows",
        },
    },
}

import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, does_column_exist_in_db, does_table_exist_in_db, get_sqlite_db_records, logfunc
from scripts.artifacts.storagePathViews import android_user, unique_files


def _find_all(files_found, suffix):
    """Every file ending in suffix, sorted: an extraction can carry a copy per
    Android user, and each user's vault is separate evidence. ppv.db's
    write-ahead log/shared-memory sidecars are matched by the same glob (so
    ALEAPP extracts them alongside the main file, which SQLite needs in order
    to fold their content in), but the exact-suffix test never returns one."""
    return sorted(str(f) for f in files_found if str(f).endswith(suffix))


def _xml_pref(root, name):
    node = root.find(f".//*[@name='{name}']")
    if node is None:
        return None
    return node.get('value')


def _epoch_ms_to_utc(value):
    try:
        return datetime.fromtimestamp(int(value) / 1000, tz=timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return None


_ISO_FRACTION = re.compile(r'\.(\d+)')


# Both tables declare creation_date TEXT NOT NULL DEFAULT this value. It is not shown as a Created time.
# When the app leaves the default in place is not established.
_SCHEMA_DEFAULT_DATE = '2021-01-01T01:00:00.000Z'


def _iso_to_utc(value, skip_schema_default=True):
    """The stored ISO 8601 text as a UTC datetime, or None when the text
    carries no Z or UTC offset (no instant can be stated for it) or cannot be
    parsed. The fraction is padded to six digits first: before Python 3.11,
    fromisoformat accepts only three or six."""
    if not value or not isinstance(value, str) or (skip_schema_default and value.strip() == _SCHEMA_DEFAULT_DATE):
        return None
    text = _ISO_FRACTION.sub(
        lambda m: '.' + m.group(1)[:6].ljust(6, '0'), value.strip(), count=1)
    if text.endswith(('Z', 'z')):
        text = text[:-1] + '+00:00'
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


@artifact_processor
def private_photo_vault_account(context):
    data_headers = (
        ("Install Date", "datetime"), ("Last Key Event", "datetime"), "Imported Media Count",
        "Minutes Spent In App", "Key Event Count", "Uses Encrypted Preferences",
    )

    files_found = unique_files(context)
    prefs_paths = _find_all(files_found, 'APP_PREFERENCES.xml')
    if not prefs_paths:
        return data_headers, [], ""

    data_list = []
    for prefs_path in prefs_paths:
        try:
            root = ET.parse(prefs_path).getroot()
        except ET.ParseError as ex:
            logfunc(f"Private Photo Vault: could not parse {prefs_path}: {ex}")
            continue

        install_date = _epoch_ms_to_utc(_xml_pref(root, 'installDate'))
        imported_media = _xml_pref(root, 'importedMedia') or ''
        minutes_spent = _xml_pref(root, 'minutesSpentInApp') or ''
        key_event_count = _xml_pref(root, 'keyEventCount') or ''
        last_key_event = _epoch_ms_to_utc(_xml_pref(root, 'lastKeyEventDate'))
        uses_encrypted_prefs = _xml_pref(root, 'usesEncryptedPreferencesV2') or ''

        data_list.append((
            install_date, last_key_event, imported_media, minutes_spent,
            key_event_count, uses_encrypted_prefs,
        ))

    logfunc("Private Photo Vault Account: usage counters recovered.")
    return data_headers, data_list, '\n'.join(prefs_paths)


@artifact_processor
def private_photo_vault_albums(context):
    data_headers = (
        ("Created", "datetime"), "Creation Date (As Stored)",
        "Album Name", "Bucket ID", "Order Number", "Deleted",
    )

    files_found = unique_files(context)
    source_paths = _find_all(files_found, 'ppv.db')
    if not source_paths:
        return data_headers, [], ""

    data_list = []
    for name, bucket_id, created, order_number, is_deleted in (
            record for source_path in source_paths
            for record in get_sqlite_db_records(
                source_path,
                "SELECT name, bucket_id, creation_date, order_number, is_deleted "
                "FROM Album;")):
        data_list.append((
            _iso_to_utc(created),
            created,
            name,
            bucket_id,
            order_number,
            "Yes" if is_deleted else "",
        ))

    logfunc(f"Private Photo Vault Albums: {len(data_list)} album(s) recovered.")
    return data_headers, data_list, '\n'.join(source_paths)


_MEDIA_COLUMNS = ('creation_date', 'bucket_id', 'file_path', 'thumbnail_path', 'video_thumbnail_path', 'mime_type',
                  'image_width', 'image_height', 'is_favourite', 'is_deleted', 'view_count', 'encryption_key',
                  'local_iv', 'deleted_time', 'trashed_date', 'favourite_date', 'uploaded_date', 'original_file_name')


def _media_query(source_path):
    """The MediaFile query, with NULL in place of a column this schema version does not have, so its
    rows are still reported. An older schema has no image_width, image_height or view_count."""
    columns = ', '.join(c if does_column_exist_in_db(source_path, 'MediaFile', c) else f'NULL AS {c}'
                        for c in _MEDIA_COLUMNS)
    return f'SELECT {columns} FROM MediaFile ORDER BY creation_date;'


@artifact_processor
def private_photo_vault_media(context):
    data_headers = (
        ("Created", "datetime"), "Creation Date (As Stored)",
        "Deleted Time (As Stored)", "Trashed Date (As Stored)", "Favourite Date (As Stored)",
        "Uploaded Date (As Stored)",
        "Album Bucket ID", "Original File Name (As Stored)", "File Path",
        "Thumbnail Path", "Video Thumbnail Path", "MIME Type", "Image Width", "Image Height",
        "Favourite", "Deleted", "View Count", "Encryption Key", "IV",
    )

    files_found = unique_files(context)
    source_paths = _find_all(files_found, 'ppv.db')
    if not source_paths:
        return data_headers, [], ""

    data_list = []
    for (created, bucket_id, file_path, thumbnail_path, video_thumbnail_path, mime_type, width,
         height, is_favourite, is_deleted, view_count, encryption_key,
         local_iv, deleted_time, trashed_date, favourite_date, uploaded_date, original_file_name) in (
            record for source_path in source_paths
            for record in get_sqlite_db_records(source_path, _media_query(source_path))):
        data_list.append((
            _iso_to_utc(created),
            created,
            deleted_time,
            trashed_date,
            favourite_date,
            uploaded_date,
            bucket_id,
            original_file_name,
            file_path,
            thumbnail_path,
            video_thumbnail_path,
            mime_type,
            width,
            height,
            # On the 7.6.2 known-data capture a favourited photo had is_favourite 0 and a favourite_date.
            "Yes" if is_favourite or favourite_date else "",
            "Yes" if is_deleted else "",
            view_count,
            encryption_key,
            local_iv,
        ))

    logfunc(f"Private Photo Vault Media: {len(data_list)} media record(s) "
            f"recovered.")
    return data_headers, data_list, '\n'.join(source_paths)


_LOGIN_COLUMNS = ('date', 'type', 'latitude', 'longitude', 'orig_file_path', 'uid')


@artifact_processor
def private_photo_vault_login_records(context):
    data_headers = (
        ("Date", "datetime"), "Date (as stored)", "Type (as stored)", ("Latitude", "latitude"),
        ("Longitude", "longitude"), "Original File Path (as stored)", "UID", "Android User",
    )

    source_paths = _find_all(unique_files(context), 'ppv.db')
    data_list = []
    read_paths = []
    for source_path in source_paths:
        if not does_table_exist_in_db(source_path, 'LoginRecord'):
            continue
        read_paths.append(source_path)
        user = android_user(context.get_relative_path(source_path))
        columns = ', '.join(c if does_column_exist_in_db(source_path, 'LoginRecord', c) else f'NULL AS {c}'
                            for c in _LOGIN_COLUMNS)
        for date, kind, latitude, longitude, orig_file_path, uid in get_sqlite_db_records(
                source_path, f'SELECT {columns} FROM LoginRecord ORDER BY date;'):
            # LoginRecord.date declares no default, so the Album and MediaFile default is not blanked here.
            data_list.append((_iso_to_utc(date, skip_schema_default=False), date, kind, latitude, longitude,
                              orig_file_path, uid, user))

    logfunc(f"Private Photo Vault Login Records: {len(data_list)} record(s) recovered.")
    return data_headers, data_list, '\n'.join(read_paths)
