__artifacts_v2__ = {
    "secretcalcphotovault": {
        "name": "Secret Calculator Photo Vault - File Inventory",
        "description": "File inventory for Secret Calculator Photo Vault (com.photovault.secret.calculator) under "
                       "files/calculator_encrypted_DoNotDelete",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-10-30",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "The inventory uses file metadata only. The path comes from "
                 "https://github.com/4n6chewtoy/SecretCalculatorPhotoVault/commit/"
                 "23618fb0a801eb45e5d63a8a5c353f3151421790. The research gives no app version. "
                 "None of the seven samples held the app. We tested the path with sample files we made. "
                 "A row establishes file presence. It cannot identify the content or date of addition. "
                 "For folder inputs the modification time belongs to the examiner's copy. A time without "
                 "a zone stays as text. The inventory groups storage paths for the same Android user "
                 "and file when the sizes match and the recorded times agree or one is missing. "
                 "Matching metadata cannot establish identical contents. Rollback copies appear separately.",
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
}

import os
import re
import stat
from datetime import datetime, timezone

from scripts.artifacts.storagePathViews import android_user, canonical_path
from scripts.ilapfuncs import artifact_processor, logfunc


def _file_info(infos, path):
    """Match the seeker's path even if the caller changed its Windows prefix."""
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    return next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare)
                 if name in infos), None)


def _file_times(info, relative):
    """Never convert a local reading or the staging time to UTC."""
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if not modified:
        reading = getattr(times, 'modified_no_zone', None)
        if reading:
            return '', reading
        modified = getattr(info, 'modification_date', None)
    if modified:
        try:
            return datetime.fromtimestamp(modified, timezone.utc), ''
        except (TypeError, ValueError, OverflowError, OSError):
            logfunc(f'Secret Calculator could not interpret the modification time of {relative}')
    return '', ''


def _user(relative):
    snapshot = re.search(r'(?:^|/)(?:user)?data/misc_(?:ce|de)/(\d+)/rollback/\d+/', relative)
    return snapshot.group(1) if snapshot else android_user(relative)


@artifact_processor
def secretcalcphotovault(context):
    data_headers = (('File Modified Time', 'datetime'), 'File Modified (no zone, as stored)', 'Android User',
                    'File Name', 'Stored Size', 'Stored File')
    infos = getattr(context.get_seeker(), 'file_infos', None) or {}
    views = {}
    for path in map(str, context.get_files_found()):
        info = _file_info(infos, path)
        if getattr(info, 'kind', 'file') != 'file':
            continue
        relative = context.get_relative_path(path).replace('\\', '/')
        try:
            details = os.stat(path, follow_symlinks=False)
        except OSError as ex:
            logfunc(f'Secret Calculator could not stat {relative} ({type(ex).__name__})')
            continue
        if not stat.S_ISREG(details.st_mode):
            continue
        # Compare only reported metadata. Rollback paths stay separate from live files.
        key, rank = canonical_path(relative)
        times = _file_times(info, relative)
        aliases = views.setdefault((key, details.st_size), {})
        if times not in aliases or rank < aliases[times][0]:
            aliases[times] = (rank, path, relative)

    data_list, sources = [], []
    for (_, size), aliases in views.items():
        # Prefer a dated alias when only one view records the time.
        if len(aliases) > 1:
            aliases.pop(('', ''), None)
        for times, (_, path, relative) in aliases.items():
            data_list.append((*times, _user(relative), relative.rsplit('/', 1)[-1], size, relative))
            sources.append(path)
    return data_headers, data_list, '\n'.join(sources)
