__artifacts_v2__ = {
    "secretcalcphotovault": {
        "name": "Secret Calculator Photo Vault - Encrypted Files",
        "description": "Files stored by Secret Calculator Photo Vault (com.photovault.secret.calculator) under "
                       "files/calculator_encrypted_DoNotDelete, listed without decrypting them",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per file under files/calculator_encrypted_DoNotDelete, with its stored name, size "
                 "and path. Nothing is decrypted: following the published research on this app "
                 "(github.com/4n6chewtoy/SecretCalculatorPhotoVault), each file is "
                 "AES-256-GCM in the Facebook Conceal layout under a master key that the app wraps with a "
                 "key derived from the vault PIN (see the Vault Key artifact), so its content cannot be "
                 "read without that PIN. A row records that the file is present in the folder, not what "
                 "it holds, when it was added, or that it is a photo. Original names and albums are not "
                 "recovered. The folder name is taken from that research, which states no app version, "
                 "and was tested on files built to it. Verifying it needs an extraction that holds "
                 "com.photovault.secret.calculator, and none is available at the moment.",
        "paths": ('*/com.photovault.secret.calculator/files/calculator_encrypted_DoNotDelete/*',),
        "output_types": "standard",
        "artifact_icon": "lock",
    },
    "secretcalcphotovault_key": {
        "name": "Secret Calculator Photo Vault - Vault Key",
        "description": "The PBKDF2 salt, the wrapped media key and the stored key hash that Secret Calculator "
                       "Photo Vault (com.photovault.secret.calculator) keeps in AppPreferences.xml",
        "author": "@G33KF, Claude",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Reads the string entries pbkdf2_salt, symmetric_encrypted_files_encryption_key and "
                 "hashed_files_encryption_key of shared_prefs/AppPreferences.xml, each stored as base64, "
                 "and reports the salt and the hash in hexadecimal and the wrapped key as stored. "
                 "According to the published research (github.com/4n6chewtoy/SecretCalculatorPhotoVault), "
                 "the app derives a key from the numeric vault "
                 "PIN with PBKDF2-HMAC-SHA256 (4096 iterations, this salt). It uses that key to unwrap a "
                 "32-byte media key with AES-256-GCM, from bytes 2 to 14 (IV) and 14 to 46 (wrapped key) "
                 "of the wrapped value. SHA-256 of the unwrapped key is the stored hash. That is enough to "
                 "test a candidate PIN offline. This artifact derives nothing, tests no PIN and reports no "
                 "PIN. A file that does not parse, or that lacks any of the three entries or holds one "
                 "that is not base64, is logged and gives no row. A missing entry is not evidence that no "
                 "vault was set up. The entry names, the base64 encoding and the layout above come from "
                 "that research and were tested on files built to it. Verifying them needs an extraction "
                 "that holds com.photovault.secret.calculator, and none is available at the moment.",
        "paths": ('*/com.photovault.secret.calculator/shared_prefs/AppPreferences.xml',),
        "output_types": "standard",
        "artifact_icon": "key",
    },
}

import base64
import binascii
import os
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

_KEY_ENTRIES = ('pbkdf2_salt', 'symmetric_encrypted_files_encryption_key', 'hashed_files_encryption_key')


@artifact_processor
def secretcalcphotovault(context):
    data_headers = ('Android User', 'File Name', 'Stored Size', 'Stored File')
    data_list, sources = [], []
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
        data_list.append((android_user(relative), os.path.basename(file_found), size, relative))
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
        sources.append(file_found)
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
    return data_headers, data_list, '\n'.join(sources)
