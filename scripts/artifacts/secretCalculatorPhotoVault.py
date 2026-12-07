__artifacts_v2__ = {
    "secretcalcphotovault": {
        "name": "Secret Calculator Photo Vault - Encrypted Files",
        "description": "Files stored by Secret Calculator Photo Vault (com.photovault.secret.calculator) under "
                       "files/calculator_encrypted_DoNotDelete, listed without decrypting them",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per file under files/calculator_encrypted_DoNotDelete, with its modified time, "
                 "stored name, size and path. Nothing is decrypted: following the published research on "
                 "this app (github.com/4n6chewtoy/SecretCalculatorPhotoVault at 23618fb0, "
                 "SecretCalculatorPhotoVaultDecrypt.py), each file is "
                 "AES-256-GCM in the Facebook Conceal layout under a master key that the app wraps with a "
                 "key derived from the vault PIN (see the Vault Key artifact), so its content cannot be "
                 "read without that PIN. A row records that the file is present in the folder, not what "
                 "it holds, when it was added, or that it is a photo. Original names and albums are not "
                 "recovered. File Modified Time is the UTC modification time the tool reads from the "
                 "input for the file, blank when it reads none; for a folder input it is the time of the "
                 "copy on the examiner's disk. If the input holds a date and time with no zone (a FAT or "
                 "exFAT directory entry, a zip entry with only its DOS date and time), File Modified (no "
                 "zone, as stored) shows it as text, with no zone conversion. Neither time establishes "
                 "when the file was added to the vault. The folder name comes from that research, which "
                 "states no app version, and has not been seen on an image: no image in sample_data holds "
                 "the app (checked absence). It was tested on files built to it.",
        "paths": ('*/com.photovault.secret.calculator/files/calculator_encrypted_DoNotDelete/*',),
        "output_types": "standard",
        "artifact_icon": "lock",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
        },
    },
    "secretcalcphotovault_key": {
        "name": "Secret Calculator Photo Vault - Vault Key",
        "description": "The PBKDF2 salt, the wrapped media key and the stored key hash that Secret Calculator "
                       "Photo Vault (com.photovault.secret.calculator) keeps in AppPreferences.xml",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Reads the string entries pbkdf2_salt, symmetric_encrypted_files_encryption_key and "
                 "hashed_files_encryption_key of shared_prefs/AppPreferences.xml, each stored as base64, "
                 "and reports the salt and the hash in hexadecimal and the wrapped key as stored. "
                 "According to the published research (github.com/4n6chewtoy/SecretCalculatorPhotoVault "
                 "at 23618fb0, SecretCalculatorPhotoVaultDecrypt.py), "
                 "the app derives a key from the numeric vault "
                 "PIN with PBKDF2-HMAC-SHA256 (4096 iterations, this salt). It uses that key to unwrap a "
                 "32-byte media key with AES-256-GCM, from bytes 2 to 14 (IV) and 14 to 46 (wrapped key) "
                 "of the wrapped value. SHA-256 of the unwrapped key is the stored hash. That is enough to "
                 "test a candidate PIN offline. This artifact derives nothing, tests no PIN and reports no "
                 "PIN. A file that does not parse, or that lacks any of the three entries or holds one "
                 "that is not base64, is logged and gives no row. A missing entry is not evidence that no "
                 "vault was set up. Only a file that gives a row is listed as a source. The preference "
                 "names, the base64 encoding and the layout above come from that research and have not "
                 "been seen on an image: no image in sample_data holds the app (checked absence). They "
                 "were tested on files built to it.",
        "paths": ('*/com.photovault.secret.calculator/shared_prefs/AppPreferences.xml',),
        "output_types": "standard",
        "artifact_icon": "key",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
        },
    },
}

import base64
import binascii
import os
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc

_KEY_ENTRIES = ('pbkdf2_salt', 'symmetric_encrypted_files_encryption_key', 'hashed_files_encryption_key')


def _usable(value):
    """Whether a recorded time is a nonzero, finite number."""
    return isinstance(value, (int, float)) and value != 0 and value == value and abs(value) != float('inf')


def _file_times(seeker, path):
    """(UTC seconds, reading with no zone) the input records for a staged file.

    The staged copy's own time is not used: for a FAT, exFAT or DOS-only zip reading it is
    that reading placed in the examiner's time zone.
    """
    infos = getattr(seeker, 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare)
                 if name in infos), None)
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if _usable(modified):
        return modified, ''
    # a reading with no zone comes before the older field, which is never read as its UTC time
    reading = getattr(times, 'modified_no_zone', None)
    if reading:
        return None, reading
    modified = getattr(info, 'modification_date', None)
    if _usable(modified):
        return modified, ''
    return None, ''


@artifact_processor
def secretcalcphotovault(context):
    data_headers = (('File Modified Time', 'datetime'), 'File Modified (no zone, as stored)', 'Android User',
                    'File Name', 'Stored Size', 'Stored File')
    data_list, sources = [], []
    seeker = context.get_seeker()
    for file_found in unique_files(context):
        file_found = str(file_found)
        if not os.path.isfile(file_found):
            continue
        relative = context.get_relative_path(file_found)
        try:
            size = os.path.getsize(file_found)
        except OSError as ex:
            logfunc(f'Secret Calculator: {relative} not read: {type(ex).__name__}')
            continue
        seconds, no_zone = _file_times(seeker, file_found)
        data_list.append((convert_unix_ts_to_utc(seconds) or '', no_zone, android_user(relative),
                          os.path.basename(file_found), size, relative))
        sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def secretcalcphotovault_key(context):
    data_headers = ('Android User', 'PBKDF2 Salt (hex)', 'Wrapped Key (base64, as stored)',
                    'Stored Key Hash (hex)')
    data_list, sources = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        try:
            root = ET.parse(file_found).getroot()
        except (OSError, ET.ParseError) as ex:
            logfunc(f'Secret Calculator: {relative} not read: {type(ex).__name__}')
            continue
        stored = {}
        for name in _KEY_ENTRIES:
            found = root.find(f'./string[@name="{name}"]')
            stored[name] = (found.text or '').strip() if found is not None else ''
        if not all(stored.values()):
            logfunc(f'Secret Calculator: {relative} lacks one of {", ".join(_KEY_ENTRIES)}')
            continue
        try:
            decoded = [base64.b64decode(stored[name], validate=True) for name in _KEY_ENTRIES]
        except binascii.Error as ex:
            logfunc(f'Secret Calculator: {relative} key entry is not base64: {type(ex).__name__}')
            continue
        data_list.append((android_user(relative), decoded[0].hex(), stored[_KEY_ENTRIES[1]], decoded[2].hex()))
        sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)
