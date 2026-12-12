__artifacts_v2__ = {
    "samsungSecureFolderSpblob": {
        "name": "Samsung Secure Folder - spblob",
        "description": "Parses Android/Samsung Synthetic Password Blob (spblob) binary structures, Weaver slots, Scrypt parameters, and handles for User 0 and Secure Folder (User 150).",
        "author": "Muhammad Farhan Nugroho",
        "creation_date": "2026-12-13",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "User ID 150 corresponds to Samsung Knox Secure Folder; User ID 0 corresponds to the primary device owner.",
        "paths": ('*/system_de/*/spblob/*',),
        "output_types": ["html", "tsv", "lava"]
    }
}

import os
import struct
import hashlib
from datetime import datetime, timezone
from scripts.ilapfuncs import artifact_processor

@artifact_processor
def samsungSecureFolderSpblob(files_found, report_folder, seeker, wrap_text):
    data_list = []

    for file_found in files_found:
        if os.path.isdir(file_found):
            continue

        file_name = os.path.basename(file_found)
        spblob_dir = os.path.dirname(file_found)
        user_id = os.path.basename(os.path.dirname(spblob_dir))

        if user_id == '150':
            user_context = '150 (Samsung Secure Folder)'
        elif user_id == '0':
            user_context = '0 (Primary Device User)'
        else:
            user_context = f'{user_id} (Other Profile)'

        parts = file_name.split('.', 1)
        protector_id = parts[0]
        ext = parts[1] if len(parts) > 1 else ''

        file_size = os.path.getsize(file_found)
        mtime = os.path.getmtime(file_found)
        modified_utc = datetime.fromtimestamp(mtime, tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S')

        with open(file_found, 'rb') as f:
            raw_bytes = f.read()

        sha256_hash = hashlib.sha256(raw_bytes).hexdigest()
        parsed_details = ''

        if ext == 'weaver' and len(raw_bytes) >= 5:
            ver = raw_bytes[0]
            slot_id = struct.unpack('>I', raw_bytes[1:5])[0]
            blob_type = 'Weaver Hardware Token Slot'
            parsed_details = f'Protocol v{ver} | Hardware Weaver Slot ID: {slot_id}'
        elif ext == 'pwd' and len(raw_bytes) >= 27:
            cred_type = struct.unpack('>I', raw_bytes[0:4])[0]
            n_exp, r_val, p_val = raw_bytes[4], raw_bytes[5], raw_bytes[6]
            salt_len = struct.unpack('>I', raw_bytes[7:11])[0]
            salt_hex = raw_bytes[11:11+salt_len].hex().upper()
            blob_type = 'Password / PIN Protector (.pwd)'
            parsed_details = f'CredType: {cred_type} | Scrypt (N=2^{n_exp}, r={r_val}, p={p_val}) | Salt ({salt_len}B): {salt_hex}'
        elif ext == 'spblob' and len(raw_bytes) >= 2:
            sp_ver = raw_bytes[0]
            prot_mode = 'Password/PIN' if raw_bytes[1] == 0 else f'Token/Biometric (0x{raw_bytes[1]:02x})'
            blob_type = 'Synthetic Password Encrypted Blob'
            parsed_details = f'SP Version: v{sp_ver} | Mode: {prot_mode} | Payload: {len(raw_bytes)-2} bytes'
        elif ext == 'handle' and len(raw_bytes) >= 9:
            sp_handle = raw_bytes[1:9].hex().upper()
            blob_type = 'Active Synthetic Password Handle'
            parsed_details = f'Active 64-bit SP Handle: {sp_handle}'
        elif ext == 'secdis':
            blob_type = 'Secondary / Biometric Auth Blob'
            parsed_details = f'Encrypted Secondary/Biometric Protector Data ({file_size} bytes)'
        elif ext == 'metrics':
            blob_type = 'Password Policy & Quality Metrics'
            parsed_details = f'Encrypted Password Metrics Blob ({file_size} bytes)'
        elif ext in ('e0', 'p1', 'e0.bku', 'p1.bku'):
            blob_type = f'Escrow / State Blob ({ext})'
            parsed_details = f'Synthetic Password State/Backup Blob ({file_size} bytes)'
        else:
            blob_type = f'Synthetic Password File ({ext})'
            parsed_details = f'Header Hex: {raw_bytes[:16].hex().upper()}'

        data_list.append((
            modified_utc,
            user_context,
            protector_id,
            file_name,
            blob_type,
            parsed_details,
            file_size,
            sha256_hash,
            file_found
        ))

    data_headers = (
        ('Last Modified (UTC)', 'datetime'),
        'User Profile',
        'Protector ID',
        'File Name',
        'Blob Type',
        'Decoded Binary Structure',
        'Size (Bytes)',
        'SHA-256',
        'Source Path'
    )

    return data_headers, data_list, 'See individual file source paths'
