__artifacts_v2__ = {
    "get_appLockerfishingnet": {
        "name": "App Locker",
        "description": "Applies a fixed AES-CBC key to the files under .privacy_safe/picture and "
                       ".privacy_safe/video that are not already recognised as media, and reports the "
                       "cipher operation outcome separately from any recognised output MIME type.",
        "author": "@abrignoni, @AlexisBrignoni, Codex",
        "creation_date": "2021-12-14",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "CBC output is not authenticated. File signatures are heuristic; key/IV "
                 "applicability and app-version coverage remain uncorroborated. Shared storage can be "
                 "extracted through more than one view (data/media/<user> and "
                 "mnt/pass_through/<n>/emulated/<user>); a file whose path below .privacy_safe, "
                 "storage user and bytes all match one already read is reported once, under the "
                 "shortest path. A path that names no storage user is treated as one user. On "
                 "cookbook_a11 this removed one repeated row.",
        "paths": ('*/.privacy_safe/picture/*', '*/.privacy_safe/video/*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "photo",
    }
}

import hashlib
import os
import re
from pathlib import Path

from Crypto.Cipher import AES

import scripts.filetype as filetype
from scripts.ilapfuncs import artifact_processor, logfunc, check_in_media, check_in_embedded_media

# Existing fixed key/IV; applicability requires further corroboration.
STANDARD_KEY = '526e7934384e693861506a59436e5549'
STANDARD_IV = '526e7934384e693861506a59436e5549'


_STORAGE_USER = re.compile(r'(?:^|/)(?:(?:user)?data/media|emulated)/(\d+)/')


def _view(relative):
    """The storage user and the path below .privacy_safe of one file."""
    relative = str(relative).replace('\\', '/')
    user = _STORAGE_USER.search(relative)
    return (user.group(1) if user else '', relative[relative.find('.privacy_safe/'):])


def _digest(file_found):
    digest = hashlib.sha256()
    with open(file_found, 'rb') as handle:
        for block in iter(lambda: handle.read(1 << 20), b''):
            digest.update(block)
    return digest.hexdigest()


@artifact_processor
def get_appLockerfishingnet(context):
    files_found = [str(f) for f in context.get_files_found()]
    # One file seen through two storage views is reported once, under its shortest path,
    # in the order the files were selected.
    # Only files that share a user and a path are hashed, to tell copies from changed files.
    views = {}
    for file_found in files_found:
        if not os.path.isfile(file_found) or os.path.getsize(file_found) == 0:
            continue
        filename = os.path.basename(file_found)
        if filename.startswith('~') or filename.startswith('._'):
            continue
        relative = str(context.get_relative_path(file_found))
        views.setdefault(_view(relative), {}).setdefault(file_found, (len(relative), relative))
    chosen = set()
    for candidates in views.values():
        if len(candidates) == 1:
            chosen.update(candidates)
            continue
        keep = {}
        for file_found, rank in candidates.items():
            digest = _digest(file_found)
            if digest not in keep or rank < keep[digest][0]:
                keep[digest] = (rank, file_found)
        chosen.update(file_found for _, file_found in keep.values())
    data_list = []
    source_path = ''
    for file_found in files_found:
        if file_found not in chosen:
            continue
        chosen.discard(file_found)
        filename = os.path.basename(file_found)
        if filename.startswith('~') or filename.startswith('._'):
            continue
        source_path = str(Path(file_found).parents[1])

        output_type = ''
        if filetype.guess(file_found) is not None:
            # A recognised input signature does not establish encryption state.
            thumb = check_in_media(file_found, filename)
            operation = 'Not attempted (recognized input)'
        else:
            # Attempt the existing cipher operation on unrecognised input.
            try:
                with open(file_found, 'rb') as target:
                    data = AES.new(bytes.fromhex(STANDARD_KEY), AES.MODE_CBC,
                                   bytes.fromhex(STANDARD_IV)).decrypt(target.read())
                kind = filetype.guess(data)
                if kind:
                    output_type = kind.mime
                    thumb = check_in_embedded_media(file_found, data, f'{filename}.{kind.extension}',
                                                    force_type=kind.mime, force_extension=kind.extension)
                else:
                    thumb = check_in_embedded_media(file_found, data, filename)
                operation = 'Completed (output not authenticated)'
            except ValueError as ex:
                logfunc(f'Cipher operation failed for {file_found}: {ex}')
                thumb = check_in_media(file_found, filename)
                operation = 'Failed'

        data_list.append((thumb, filename, operation, output_type, context.get_relative_path(file_found)))

    data_headers = (('Media', 'media'), 'Filename', 'Cipher Operation', 'Recognized Output Type', 'Full Path')
    return data_headers, data_list, context.get_relative_path(source_path)
