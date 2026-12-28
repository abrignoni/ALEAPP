__artifacts_v2__ = {
    "calculatorplus_photos": {
        "name": "Calculator+ (eztools) - Hidden Photos",
        "description": "Photos stored by Calculator+ (eztools.calculator.photo.vault) under files/photo_encrypt, "
                       "decrypted with the app's fixed DES key, with the name the cal.db photo table "
                       "records for each",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Each file under files/photo_encrypt is named by a GUID, has no extension and is DES in "
                 "ECB mode under the fixed ASCII key 12345678, the same on every install and not derived "
                 "from the vault PIN, following the published Magpol decrypt-calculatorPlusApk technique. "
                 "The stored bytes carry no authentication and no padding scheme is recorded, so a file is "
                 "decrypted whole and judged by content: Decrypted means the result begins with a signature "
                 "the tool recognises (Detected Type), Decrypted, not recognised that it does not, and a "
                 "file whose length is not a multiple of 8 bytes is not decrypted. The study has cal.db in "
                 "the app's data folder and the photos in its external files folder "
                 "(Android/data/eztools.calculator.photo.vault/files/photo_encrypt, getExternalFilesDir), and "
                 "both folders are read. File Name is the name column of the cal.db photo row whose "
                 "dest_photo_path ends with the GUID; only that column is used, so a row whose "
                 "dest_photo_path is empty is kept as Not decrypted: no dest_photo_path. A file and a row are "
                 "joined when the file's Android user (data/media/N, emulated/N or the app folder's user) is "
                 "the database's, or on the GUID alone when either path names no user (the lowest user's "
                 "file first), as Calculator Lock Vault joins its database to its storage folder; a file "
                 "named by more than one row gives one report row for each. Copies of one GUID in "
                 "one user's storage that hold the same bytes are reported once. An sdcard copy is omitted "
                 "when its path within photo_encrypt and its bytes match a numbered external storage "
                 "copy for exactly one Android user. A file with no such row is named by its GUID, "
                 "and a row whose file is absent is kept as Not decrypted: file not found. Other cal.db columns are not reported. Evidence tier: the method follows the published study of how this app "
                 "works, tested on the app by its author on one Android 9/10 device; this code was run on "
                 "synthetic files built to that study. Newer app and OS versions need to be checked. No image "
                 "in sample_data holds the app (checked absence).",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
        },
        "paths": ('*/eztools.calculator.photo.vault/databases/cal.db*',
                  '*/eztools.calculator.photo.vault/files/photo_encrypt/*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "photo",
    },
    "calculatorplus_pin": {
        "name": "Calculator+ (eztools) - Vault PIN",
        "description": "The Calculator+ (eztools.calculator.photo.vault) vault PIN matched against the "
                       "unsalted MD5 value stored in cal_settings.xml",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Stored Hash (as stored) is the vault_password string of shared_prefs/cal_settings.xml. "
                 "An empty or whitespace-only value is reported as Empty stored hash. Its meaning in the app is unknown. "
                 "Following the published technique it is the MD5 digest of the 4-digit PIN's ASCII "
                 "digits written with the app's own hex function, which formats each byte with %x and no "
                 "zero padding, so a byte below 0x10 becomes one character and the value is usually "
                 "shorter than 32 characters. Recovered PIN is the candidate from 1000 to 9999 (no leading "
                 "zero) whose hash written that way equals the stored value; Outcome is Not matched when "
                 "none does, and no PIN is guessed. The PIN is not the key of the hidden photos (see "
                 "Hidden Photos); no claim is made about what entering it does. Evidence "
                 "tier: the method follows the published study of how this app works, tested on the app by "
                 "its author on one Android 9/10 device; this code was run on synthetic files built to that "
                 "study. Newer app and OS versions need to be checked. No image in sample_data holds the "
                 "app (checked absence).",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
        },
        "paths": ('*/eztools.calculator.photo.vault/shared_prefs/cal_settings.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "key",
    },
}

import filecmp
import hashlib
import os
import re
import xml.etree.ElementTree as ET

from Crypto.Cipher import DES

import scripts.filetype as filetype
from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, check_in_embedded_media, get_sqlite_db_records, logfunc

_PACKAGE = 'eztools.calculator.photo.vault'
_DES_KEY = b'12345678'
_BLOCK = 8
# the Android user whose external storage holds a file: data/media/N, media/N, storage/emulated/N
_STORAGE_USER = re.compile(r'(?:^|/)(?:media|emulated)/(\d+)/')


def _user_order(user):
    """Sort key putting a path that names no user first, then users in numeric order."""
    return (0, 0) if not user.isdigit() else (1, int(user))


def _file_user(relative):
    """The Android user of a photo file: its external storage's, else its app folder's, else ''."""
    path = str(relative).replace('\\', '/')
    users = _STORAGE_USER.findall(path.split('/Android/data/', 1)[0] + '/') if '/Android/data/' in path else []
    return users[-1] if users else android_user(path)


def _match_key(index, user, name):
    """The key of index matching (user, name), on the name alone when either side's path
    names no Android user, or None when nothing matches (as calculatorLockVault)."""
    if user:
        for key in ((user, name), ('', name)):
            if key in index:
                return key
        return None
    for key in sorted(index, key=lambda key: _user_order(key[0])):
        if key[1] == name:
            return key
    return None


def _in_photo_folder(context, path):
    return '/files/photo_encrypt/' in context.get_relative_path(path).replace('\\', '/')


def _collapse_sdcard_aliases(context, on_disk):
    """Remove an unnumbered external storage view only when one user's copy matches."""
    marker = f'/Android/data/{_PACKAGE}/files/photo_encrypt/'
    scoped = {}
    sdcard = []
    for key, paths in on_disk.items():
        user, _guid = key
        for path in paths:
            relative = '/' + context.get_relative_path(path).replace('\\', '/').lstrip('/')
            prefix, separator, tail = relative.rpartition(marker)
            if not separator:
                continue
            if user and _STORAGE_USER.search(prefix + '/'):
                scoped.setdefault(tail, []).append((user, path))
            elif not user and prefix.endswith('/sdcard'):
                sdcard.append((key, path, tail))

    for key, path, tail in sdcard:
        try:
            owners = {user for user, candidate in scoped.get(tail, ())
                      if filecmp.cmp(path, candidate, shallow=False)}
        except OSError:
            continue  # The normal read below logs an unreadable file.
        if len(owners) == 1:
            on_disk[key].remove(path)
            if not on_disk[key]:
                del on_disk[key]


def _guid_of(dest):
    """The stored GUID a cal.db row names: the file name of its dest_photo_path, else ''."""
    return os.path.basename(dest.replace('\\', '/')) if isinstance(dest, str) and dest else ''


@artifact_processor
def calculatorplus_photos(context):
    data_headers = ('Android User', ('Media', 'media'), 'File Name', 'Stored Name', 'Decryption Status',
                    'Detected Type', 'Stored Size', 'Encrypted File')
    databases, on_disk = [], {}
    for file_found in unique_files(context):
        file_found = str(file_found)
        if not os.path.isfile(file_found):
            continue
        relative = context.get_relative_path(file_found)
        if os.path.basename(file_found) == 'cal.db':
            databases.append((android_user(relative), file_found))
        elif _in_photo_folder(context, file_found):
            # every file is kept: two folders of one user can hold the same stored name
            on_disk.setdefault((_file_user(relative), os.path.basename(file_found)), []).append(file_found)

    _collapse_sdcard_aliases(context, on_disk)
    data_list, sources, names, missing = [], [], {}, []
    for user, db_path in sorted(databases, key=lambda item: (_user_order(item[0]), item[1])):
        rows = list(get_sqlite_db_records(db_path, 'SELECT name, dest_photo_path FROM photo'))
        if rows:
            sources.append(db_path)
        for name, dest in rows:
            guid = _guid_of(dest)
            key = _match_key(on_disk, user, guid) if guid else None
            if key:
                names.setdefault(key, []).append(name or guid)
                continue
            status = 'Not decrypted: file not found' if guid else 'Not decrypted: no dest_photo_path'
            missing.append((user, '', name or guid, guid, status, '', '', ''))
    for key in sorted(on_disk, key=lambda key: (_user_order(key[0]), key[1])):
        user, guid = key
        labels = names.get(key) or [guid]  # one report row for each cal.db row naming the file
        seen = set()
        for file_found in sorted(on_disk[key]):
            relative = context.get_relative_path(file_found)
            try:
                with open(file_found, 'rb') as f:
                    blob = f.read()
            except OSError as ex:
                logfunc(f'Calculator+: {relative} not read: {type(ex).__name__}')
                continue
            digest = hashlib.sha256(blob).digest()
            if digest in seen:
                continue  # the same bytes under another view of the user's storage (sdcard, emulated/N)
            seen.add(digest)
            sources.append(file_found)
            kind, media = None, ''
            if len(blob) % _BLOCK:
                status = 'Not decrypted: not a multiple of 8 bytes'
            else:
                plain = DES.new(_DES_KEY, DES.MODE_ECB).decrypt(blob)
                kind = filetype.guess(plain)
                media = check_in_embedded_media(file_found, plain, f'{guid}.{kind.extension}', force_type=kind.mime,
                                                force_extension=kind.extension) if kind else ''
                status = 'Decrypted' if kind else 'Decrypted, not recognised'
            data_list.extend((user, media or '', name, guid, status, kind.mime if kind else '', len(blob), relative)
                             for name in labels)
    return data_headers, data_list + missing, '\n'.join(sources)


def _app_hex(digest):
    """The app's hex: %x per byte with no zero padding, so a byte below 0x10 is one character."""
    return ''.join(f'{b:x}' for b in digest)


def _recover_pin(stored):
    for pin in range(1000, 10000):
        if _app_hex(hashlib.md5(str(pin).encode('ascii')).digest()) == stored:
            return str(pin)
    return ''


@artifact_processor
def calculatorplus_pin(context):
    data_headers = ('Android User', 'Recovered PIN', 'Outcome', 'Stored Hash (as stored)')
    data_list, sources = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if not os.path.isfile(file_found):
            continue
        relative = context.get_relative_path(file_found)
        try:
            root = ET.parse(file_found).getroot()
        except (OSError, ET.ParseError) as ex:
            logfunc(f'Calculator+: {relative} not read: {type(ex).__name__}')
            continue
        found = root.find('./string[@name="vault_password"]')
        if found is None:
            continue
        stored = found.text or ''
        pin = ''
        outcome = 'Empty stored hash'
        if stored.strip():
            pin = _recover_pin(stored.strip().lower())
            outcome = 'Recovered' if pin else 'Not matched'
        data_list.append((android_user(relative), pin, outcome, stored))
        sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)
