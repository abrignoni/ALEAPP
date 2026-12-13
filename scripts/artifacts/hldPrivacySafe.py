__artifacts_v2__ = {
    "hld_privacy_safe_files": {
        "name": "HLD Vault - Hidden Files",
        "description": "Rows from the FILE_INFO table of the vault's encrypted index, each "
                       "with the original and encrypted names and paths the index stores "
                       "for a file and the times recorded for it",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-12-06",
        "requirements": "sqlcipher3",
        "category": "Photos & Media",
        "notes": "The vault's index, .privacy_safe/db/privacy_safe.db, is a SQLCipher database. Its "
                 "passphrase is the same fixed string that decrypts the preferences, the ASCII "
                 "Rny48Ni8aPjYCnUI. The SQLCipher parameter set differed between the tested images and "
                 "is not read from the file, so this artifact tries the version 4 defaults first and "
                 "then falls back to the version 3 set (page size 1024, 64000 KDF iterations, "
                 "HMAC_SHA1, PBKDF2_HMAC_SHA1); on the corpora below two images needed the version 3 "
                 "set and one the version 4 defaults, and a database opened with the wrong set fails "
                 "outright rather than returning wrong rows. Original Name and Original Path are the "
                 "ORIGIN_NAME and ORIGIN_PATH columns, and Encrypted Name and Encrypted Path are the "
                 "ENCRYPT_NAME and ENCRYPT_PATH columns, all reported as stored; File Length matched "
                 "the byte size of the stored file on the one row of each corpus below. Album is the "
                 "FOLDER_NAME column. It matched a SAFE_BOX row name on every row below. It is not "
                 "necessarily the folder in Encrypted Path: on one corpus below the row's Album was "
                 "Files while its Encrypted Path was under picture. Size, Image Size and Suffix are "
                 "the SIZE, IMAGE_SIZE and SUFFIX text columns, reported as stored. The table's ROTATE "
                 "column is not reported. The stored file itself is not read here. The existing App "
                 "Locker artifact applies this same fixed key to the files under .privacy_safe/picture "
                 "and video that it does not already recognise as media. That its output is the "
                 "original file was not checked here. Media is the THUMBNAIL column. On every row "
                 "below it was a WebP image with no encryption of its own beyond the SQLCipher index "
                 "it sits in. The artifact labels it WebP without checking the bytes. The preview is "
                 "read from the index and does not use the stored file. No corpus below lacked its "
                 "stored file, so that case was not exercised. Added To Vault and Original Created are "
                 "TEXT with no zone recorded, so they are reported exactly as stored and are not "
                 "converted. On one tested image Original Created was three seconds short of five "
                 "hours behind the time embedded in the camera file name of the same row, taken to be "
                 "UTC. On a second tested image Original Created was one second after the time "
                 "embedded in a screenshot file name of the same row, with no hour offset. On the "
                 "third image Original Created was also one second after a screenshot file name time. "
                 "Which clock either file name follows was not sourced. Those three rows are the only "
                 "comparisons recorded, so which clock either column follows is not established. No "
                 "such check is recorded for Added To Vault. Because they carry no zone this artifact "
                 "declares no datetime column. With the standard output types its rows are still "
                 "written to the timeline database, keyed by the Added To Vault text as stored, with "
                 "no zone. Is Mock Space (as stored) is the IS_MOCK_SPACE column; it was 0 on every "
                 "row below, and what sets it was not sourced. Account held the same short numeric "
                 "value that the preferences store under number_password. Type and Encrypt Type are "
                 "reported as stored, no source for their code lists having been located. Delete Time "
                 "is the DELETE_TIME column, an INTEGER that was empty on every row below. Its epoch "
                 "and unit are not established, so it is reported as stored. The index holds eight "
                 "further tables which were present and empty on all three corpora below and so have "
                 "no artifact here: NOTE, BOOKMARK, HIDE_APP, LOCK_APP, INTRUDER_SHOOT, IMEI, "
                 "PAY_ORDER and SAMPLE. From Folder is the FROM_FOLDER_NAME column and was empty on "
                 "every row of all three corpora below; it is kept as a column, and what populates it "
                 "was not exercised.",
        "paths": ('*/.privacy_safe/db/privacy_safe.db*',),
        "output_types": "standard",
        "artifact_icon": "eye-off",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.hld.anzenbokusucal | 1 row",
            "pixel3_a12": "Android 12 | com.hld.anzenbokusucal | 1 row",
            "cookbook_a11": "Android 11 | com.hld.anzenbokusucal | 1 row",
        },
    },
    "hld_privacy_safe_albums": {
        "name": "HLD Vault - Albums",
        "description": "Rows from the SAFE_BOX table of the vault's encrypted index, one per "
                       "album row, with its stored file count and its cover",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-12-06",
        "requirements": "sqlcipher3",
        "category": "Photos & Media",
        "notes": "Each SAFE_BOX row carries an album name (FOLDER_NAME) and is read from the same "
                 "SQLCipher index and with the same key and fallback as the Hidden Files artifact. "
                 "Four rows were present on each corpus below, named recycler_bin, Pictures, Videos "
                 "and Files; they are index rows rather than folders on disk, File Count is the stored "
                 "value, and an item's album is not necessarily the directory its stored file sits in. "
                 "Cover is the THUMBNAIL column. It was present on one row of each corpus below and "
                 "was a WebP image there, with no encryption of its own beyond the SQLCipher index it "
                 "sits in. Cover File Name is the COVER_FILE_NAME column and Cover Suffix is the "
                 "COVER_SUFFIX column, both reported as stored. Sort Type, Sort Index, Span Count, "
                 "Cover Type and Rotate are reported as stored, no source for their code lists having "
                 "been located. Is Mock Space (as stored) is the IS_MOCK_SPACE column and was 0 on "
                 "every row below. Account (as stored) held the same value on all four rows of each "
                 "corpus, and what it distinguishes was not exercised; the same is true of Cover "
                 "Always First, which was 1 on every row. Both are kept as stored. The rows carry no "
                 "time and are not written to the timeline.",
        "paths": ('*/.privacy_safe/db/privacy_safe.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "folder",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.hld.anzenbokusucal | 4 rows",
            "pixel3_a12": "Android 12 | com.hld.anzenbokusucal | 4 rows",
            "cookbook_a11": "Android 11 | com.hld.anzenbokusucal | 4 rows",
        },
    },
    "hld_privacy_safe_preferences": {
        "name": "HLD Vault - Preferences",
        "description": "Entries from the share_privacy_safe.xml preferences file of "
                       "com.hld.anzenbokusucal, with the name of each entry decrypted and, "
                       "for string entries, the value decrypted",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "The share_privacy_safe.xml preferences file of com.hld.anzenbokusucal stores every "
                 "entry name as hexadecimal ciphertext and, for string entries, the value as well. "
                 "Both decrypt with AES in CBC mode using the key and initialisation vector "
                 "526e7934384e693861506a59436e5549, which is the ASCII string Rny48Ni8aPjYCnUI used as "
                 "both the key and the initialisation vector. The same value opened all three corpora "
                 "below, which come from two phone models, so it was not specific to one device there. "
                 "It is the one this repository's App Locker - Stored Preference artifact (created "
                 "2021) uses for the sibling package com.hld.anzenbokusufake. It was not found as a "
                 "literal string in base.vdex on pixel3_a11 or pixel3_a12, in ASCII or in either hex "
                 "case. cookbook_a11 holds no base.vdex. Native libraries and split packages were not "
                 "searched, and where the value comes from was not established. Every name decrypted "
                 "on the three corpora below, 19 of 19, 20 of 20 and 13 of 13, each to a printable "
                 "lower case identifier with valid padding, which is what a correct key produces and a "
                 "wrong one does not. Across the corpora below the names recovered include "
                 "number_password, holding a short numeric value; recovery_email, holding an email "
                 "address; security_question, holding a JSON object with a question and an answer; "
                 "app_start_time and app_used_times; and error_count, mock_space, init_safe_box and "
                 "unlock. recovery_email and error_count were present on two of the three. Those are "
                 "the application's own names for its entries, read out of the file; what the app does "
                 "with each one was not tested, and no claim is made here about the effect of entering "
                 "any stored value into the application. The same key decrypts the name the App Locker "
                 "- Stored Preference artifact matches on the sibling package to gesture_password. "
                 "Preference (as stored) carries the hexadecimal name. Value (as stored) carries the "
                 "hexadecimal value for string entries and the plain value for the others. Stored Type "
                 "is the XML element name of the entry (string, boolean, int or long on the corpora "
                 "below). Boolean, integer and long entries store their values unencrypted, so Value "
                 "repeats the stored value for those and only the name is decrypted. The long entries "
                 "(two on each of two corpora and one on the third, three names in all) held 13-digit "
                 "values consistent with Unix epoch milliseconds. Which event each records is not "
                 "established, so no date conversion is applied. On the corpora below the vault's "
                 "stored items are kept outside the package directory, in a .privacy_safe folder on "
                 "external storage. Items under its picture and video folders are not read here. The "
                 "existing App Locker artifact applies this same key to those it does not already "
                 "recognise as media, and the index under its db folder is read by the Hidden Files "
                 "and Albums artifacts in this module. The package's other shared_prefs files (15, 14 "
                 "and 27 on the corpora below) are not parsed. By file name most belong to bundled "
                 "advertising and analytics libraries and to Firebase. That attribution was not "
                 "sourced. The rows carry no time and are not written to the timeline.",
        "paths": ('*/com.hld.anzenbokusucal/shared_prefs/share_privacy_safe.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "key",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.hld.anzenbokusucal | 19 rows",
            "pixel3_a12": "Android 12 | com.hld.anzenbokusucal | 20 rows",
            "cookbook_a11": "Android 11 | com.hld.anzenbokusucal | 13 rows",
        },
    },
}

import os
import xml.etree.ElementTree as ET

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (
    artifact_processor,
    check_in_embedded_media,
    get_sqlite_db_path,
    logfunc, is_sqlite_sidecar,
)

try:
    from sqlcipher3 import dbapi2 as sqlcipher
    _SQLCIPHER_AVAILABLE = True
except ImportError as _sqlcipher_import_error:
    # Guarded so a missing sqlcipher3 install disables only these two artifacts
    # rather than aborting the import of every ALEAPP artifact, the same pattern
    # threema.py already uses in this project.
    _SQLCIPHER_AVAILABLE = False
    logfunc(f'HLD Vault: sqlcipher3 not available, encrypted-index artifacts '
            f'disabled: {_sqlcipher_import_error}')

# Fixed key and initialisation vector, both the same value. Already used by this
# repository's appLockerfishingnetpat.py for the sibling package
# com.hld.anzenbokusufake, and confirmed here by every entry name and every string
# value on the three tested corpora decrypting to correctly padded printable text.
VAULT_KEY = bytes.fromhex('526e7934384e693861506a59436e5549')

PREFERENCE_HEADERS = (
    'Preference',
    'Value',
    'Preference (as stored)',
    'Value (as stored)',
    'Stored Type',
)


def _decrypt(value):
    """Decrypt one hexadecimal preference name or value.

    Returns the decoded text, or '' when the value is not hexadecimal, is not a
    whole number of AES blocks, does not decrypt, or does not decode as text.
    Every one of those cases is logged rather than passed over silently, so a
    value the key does not open is visible in the run log instead of the column
    simply being short.
    """
    try:
        raw = bytes.fromhex(value)
    except ValueError:
        logfunc('HLD Vault: preference field is not hexadecimal, reported as stored')
        return ''
    if not raw or len(raw) % AES.block_size:
        logfunc('HLD Vault: preference field is not a whole number of AES blocks, '
                'reported as stored')
        return ''
    try:
        plain = unpad(AES.new(VAULT_KEY, AES.MODE_CBC, VAULT_KEY).decrypt(raw), AES.block_size)
    except ValueError as error:
        logfunc(f'HLD Vault: preference field did not decrypt with the known key: {error}')
        return ''
    try:
        return plain.decode('utf-8')
    except UnicodeDecodeError:
        logfunc('HLD Vault: decrypted preference field did not decode as UTF-8')
        return ''


@artifact_processor
def hld_privacy_safe_preferences(context):
    data_list = []
    source_paths = []

    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        try:
            root = ET.parse(file_found).getroot()
        except (OSError, ET.ParseError) as error:
            logfunc(f'HLD Vault: could not parse {file_found}: {error}')
            continue

        source_paths.append(context.get_relative_path(file_found))
        for entry in root:
            stored_name = entry.get('name', '')
            name = _decrypt(stored_name) if stored_name else ''
            if entry.tag == 'string':
                stored_value = entry.text or ''
                # Only string entries are stored encrypted; the rest are in the clear.
                value = _decrypt(stored_value) if stored_value else ''
            else:
                stored_value = entry.get('value', '')
                value = stored_value
            data_list.append((name, value, stored_name, stored_value, entry.tag))

    data_list.sort(key=lambda row: row[0])
    return PREFERENCE_HEADERS, data_list, '\n'.join(source_paths)


# The application's SQLCipher parameters differ by version and cannot be read from
# the file, so each set is tried in turn. Version 4 defaults need no pragmas beyond
# the key; the version 3 set is the one older builds wrote. The key must be set
# before these, because SQLCipher defers deriving it until the first page is read.
_CIPHER_PARAMETER_SETS = (
    ('SQLCipher 4 defaults', ()),
    ('SQLCipher 3 parameters', (
        'PRAGMA cipher_page_size = 1024;',
        'PRAGMA kdf_iter = 64000;',
        'PRAGMA cipher_hmac_algorithm = HMAC_SHA1;',
        'PRAGMA cipher_kdf_algorithm = PBKDF2_HMAC_SHA1;',
    )),
)

FILE_HEADERS = (
    'Added To Vault (as stored)',
    'Original Created (as stored)',
    'Delete Time (as stored)',
    ('Media', 'media'),
    'Original Name',
    'Original Path',
    'Album',
    'Encrypted Name',
    'Encrypted Path',
    'Size (as stored)',
    'File Length',
    'Image Size',
    'Suffix',
    'Is Mock Space (as stored)',
    'Account (as stored)',
    'Type (as stored)',
    'Encrypt Type (as stored)',
    'From Folder',
)

ALBUM_HEADERS = (
    ('Cover', 'media'),
    'Album',
    'File Count',
    'Cover File Name',
    'Cover Suffix',
    'Is Mock Space (as stored)',
    'Account (as stored)',
    'Cover Always First',
    'Span Count',
    'Sort Type (as stored)',
    'Sort Index (as stored)',
    'Cover Type (as stored)',
    'Rotate (as stored)',
)


def _open_index(db_path):
    """Open the vault index, trying each known SQLCipher parameter set.

    A wrong parameter set fails outright rather than returning wrong rows, because
    SQLCipher checks the HMAC of every page it decrypts, so trying them in turn
    cannot silently pick the wrong one. A set that fails before another opens the
    database is the normal search and is not logged; the failures are logged only
    when no set opens it, so the log records a database that was not read.
    """
    failures = []
    for label, pragmas in _CIPHER_PARAMETER_SETS:
        connection = None
        try:
            connection = sqlcipher.connect(  # pylint: disable=no-member
                f'file:{get_sqlite_db_path(db_path)}?mode=ro', uri=True)
            cursor = connection.cursor()
            cursor.execute(f"PRAGMA key = '{VAULT_KEY.decode()}';")
            for pragma in pragmas:
                cursor.execute(pragma)
            cursor.execute('SELECT count(*) FROM sqlite_master;').fetchone()
            return connection
        except Exception as error:  # pylint: disable=broad-exception-caught
            failures.append(f'{label}: {error}')
            if connection is not None:
                try:
                    connection.close()
                except Exception:  # pylint: disable=broad-exception-caught
                    pass
    for failure in failures:
        logfunc(f'HLD Vault: {os.path.basename(db_path)} did not open with {failure}')
    return None


def _index_files(context):
    """The privacy_safe.db files, storage views collapsed and sidecars dropped.

    unique_files collapses the duplicate app data directory spellings, but the
    vault index lives on external storage, which it does not cover: an extraction
    can carry the same file under both a media path and a pass-through mount path,
    and reading both reports every row twice. Those are collapsed here on the path
    from .privacy_safe onward, which is the same location reached by two names. A
    pair whose sizes disagree is kept rather than silently reduced to one.
    """
    found = []
    seen = {}
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isdir(file_found) or is_sqlite_sidecar(file_found):
            continue
        if os.path.basename(file_found) != 'privacy_safe.db':
            continue
        relative = context.get_relative_path(file_found).replace('\\', '/')
        marker = relative.split('.privacy_safe/', 1)
        key = marker[1] if len(marker) == 2 else relative
        try:
            size = os.path.getsize(file_found)
        except OSError as error:
            logfunc(f'HLD Vault: could not size {file_found}: {error}')
            continue
        if seen.get(key) == size:
            logfunc(f'HLD Vault: skipping a duplicate external storage spelling of '
                    f'.privacy_safe/{key}')
            continue
        seen.setdefault(key, size)
        found.append(file_found)
    return found


def _rows(context, query):
    """(rows, source paths) from every vault index the seeker returned."""
    data_rows, source_paths = [], []
    if not _SQLCIPHER_AVAILABLE:
        return data_rows, source_paths
    for db_path in _index_files(context):
        connection = _open_index(db_path)
        if connection is None:
            continue
        try:
            rows = connection.cursor().execute(query).fetchall()
        except Exception as error:  # pylint: disable=broad-exception-caught
            logfunc(f'HLD Vault: query failed on {db_path}: {error}')
            rows = []
        finally:
            connection.close()
        source_paths.append(context.get_relative_path(db_path))
        for row in rows:
            data_rows.append((row, db_path))
    return data_rows, source_paths


@artifact_processor
def hld_privacy_safe_files(context):
    data_list = []
    rows, source_paths = _rows(context, """
        SELECT ADD_TIME, CREATE_TIME, THUMBNAIL, ORIGIN_NAME, ORIGIN_PATH, FOLDER_NAME,
               ENCRYPT_NAME, ENCRYPT_PATH, SIZE, FILE_LENGTH, IMAGE_SIZE, SUFFIX,
               IS_MOCK_SPACE, ACCOUNT, TYPE, ENCRYPT_TYPE, DELETE_TIME, FROM_FOLDER_NAME
        FROM FILE_INFO ORDER BY ADD_TIME
    """)
    for row, db_path in rows:
        (added, created, thumbnail, origin_name, origin_path, album, encrypt_name,
         encrypt_path, size, length, image_size, suffix, mock, account, kind,
         encrypt_type, delete_time, from_folder) = row
        media = ''
        if thumbnail:
            media = check_in_embedded_media(
                db_path, bytes(thumbnail), f'{origin_name or encrypt_name} thumbnail',
                force_type='image/webp', force_extension='webp')
        data_list.append((
            added or '', created or '',
            delete_time if delete_time is not None else '',
            media, origin_name or '', origin_path or '',
            album or '', encrypt_name or '', encrypt_path or '', size or '',
            length if length is not None else '', image_size or '', suffix or '',
            mock if mock is not None else '', account or '',
            kind if kind is not None else '',
            encrypt_type if encrypt_type is not None else '',
            from_folder or '',
        ))
    return FILE_HEADERS, data_list, '\n'.join(source_paths)


@artifact_processor
def hld_privacy_safe_albums(context):
    data_list = []
    rows, source_paths = _rows(context, """
        SELECT THUMBNAIL, FOLDER_NAME, FILE_COUNT, COVER_FILE_NAME, COVER_SUFFIX,
               IS_MOCK_SPACE, ACCOUNT, IS_COVER_ALWAYS_FIRST, SPAN_COUNT, SORT_TYPE,
               SORT_INDEX, COVER_TYPE, ROTATE
        FROM SAFE_BOX ORDER BY SORT_INDEX
    """)
    for row, db_path in rows:
        (thumbnail, album, count, cover_name, cover_suffix, mock, account,
         cover_first, span, sort_type, sort_index, cover_type, rotate) = row
        media = ''
        if thumbnail:
            media = check_in_embedded_media(
                db_path, bytes(thumbnail), f'{album or "album"} cover',
                force_type='image/webp', force_extension='webp')
        data_list.append((
            media, album or '', count if count is not None else '', cover_name or '',
            cover_suffix or '', mock if mock is not None else '', account or '',
            cover_first if cover_first is not None else '',
            span if span is not None else '',
            sort_type if sort_type is not None else '',
            sort_index if sort_index is not None else '',
            cover_type if cover_type is not None else '',
            rotate if rotate is not None else '',
        ))
    return ALBUM_HEADERS, data_list, '\n'.join(source_paths)
