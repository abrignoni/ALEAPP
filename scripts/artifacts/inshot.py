__artifacts_v2__ = {
    "inshot_projects": {
        "name": "InShot Projects",
        "description": "Editing project files InShot saved, with the stored creation time and "
                       "open count",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Photos & Media",
        "sample_data": {
            "emu_a15_oss_v17": "InShot 2.222.1548 | 1 row",
        },
        "notes": "One row per .profile file under "
                 "com.camerasideas.instashot/files/inshot/.VideoProfile. Each is a JSON document "
                 "describing one editing project. Created is the file's own CreateTime, Unix "
                 "milliseconds, reported as UTC. The file name carries a second time, as "
                 "Video_<yyyyMMdd>_<HHmmssSSS>, and on the tested device the name read "
                 "11:42:56.229 for a CreateTime of 15:42:44 UTC, four hours behind and 12 "
                 "seconds later within the minute. Reading the name time as device local rests "
                 "on that one file, so the two are reported side by side and neither is "
                 "converted. File Name Time (as stored) is that name time as text, with no "
                 "zone asserted. Which event each marks was not established. Open Count is the "
                 "file's openCount. Timeline Duration is MediaClipConfig.MCC_2 in microseconds, "
                 "mapped by loading a clip of known length: a 30 second clip gave 30000000. "
                 "Clips is how many entries its ConfigJson holds. Cover is the file under "
                 ".ProfileCover that the project's Cover field names, matched by file name within "
                 "the project's own store (its Android user or rollback snapshot); it is surfaced as "
                 "an image, so the project can be recognised without opening anything. Label is "
                 "the project's name field and was empty on the tested device. "
                 "Watermark is the hasWatermark flag as stored. "
                 "A row is evidence the app saved a project, not that anything was exported. The "
                 "media the project refers to is reported by the Project Clips artifact. "
                 "Android User is the Android user whose app data folder the .profile file was read "
                 "from, taken from its path; a file in a rollback snapshot reads as the user followed "
                 "by the snapshot id. On the tested extraction it was user 0; a second user and a "
                 "snapshot were not exercised.",
        "paths": ('*/com.camerasideas.instashot/files/inshot/.VideoProfile/*.profile',
                  '*/com.camerasideas.instashot/files/inshot/.ProfileCover/*'),
        "output_types": "standard",
        "artifact_icon": "film",
    },
    "inshot_project_clips": {
        "name": "InShot Project Clips",
        "description": "Media files referenced by InShot projects, with the fileMd5 value stored for each",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Photos & Media",
        "sample_data": {
            "emu_a15_oss_v17": "InShot 2.222.1548 | 1 row",
        },
        "notes": "One row per clip inside a project's MediaClipConfig.ConfigJson, read from the "
                 "same .profile files as the Projects artifact. This is the part that names "
                 "files: on the tested device the clip entry held the full path of the media "
                 "that was loaded. Whether the entry is kept after that file is removed from "
                 "the device was not tested. The keys inside a clip are obfuscated and were "
                 "mapped by loading media of known length and path, not from any published "
                 "source. Media Path is MCI_1's VFI_1 member, which held exactly the file that "
                 "was loaded. Clip Duration is MCI_3 in microseconds, which read 30000000 for a "
                 "30 second clip. File Id (as stored, not a file hash) is the clip's fileMd5 "
                 "member, and it is not the MD5 of the file's bytes. That was checked rather "
                 "than assumed: for a file whose bytes were under control the app stored "
                 "4f012347e900031ca5b19677c82ff8f2 while the file's real MD5 was "
                 "64b22a793345b56e4f0c135a8a8e29e7. Hashing the path, the size, the "
                 "modification time, several leading and trailing byte ranges and combinations "
                 "of those reproduced none of it, so what the value covers was not established "
                 "and it is reported as stored. Do not try to match it against a file hash. "
                 "A row records what the project referred to, not that the media was exported or "
                 "shared. Android User is the Android user whose app data folder the .profile file "
                 "was read from, taken from its path; a file in a rollback snapshot reads as the user "
                 "followed by the snapshot id. On the tested extraction it was user 0; a second user "
                 "and a snapshot were not exercised.",
        "paths": ('*/com.camerasideas.instashot/files/inshot/.VideoProfile/*.profile',),
        "output_types": "standard",
        "artifact_icon": "video",
    },
}

import json
import os
import re

from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc, logfunc
from scripts.artifacts.storagePathViews import canonical_path, store_user, unique_files

PROFILE_DIR = 'files/inshot/.VideoProfile/'
COVER_DIR = 'files/inshot/.ProfileCover/'
INSHOT_PKG = 'com.camerasideas.instashot'
# Mapped from media of known path and length, not from published source.
CLIP_FILE_INFO, CLIP_PATH, CLIP_DURATION, CLIP_ID = 'MCI_1', 'VFI_1', 'MCI_3', 'fileMd5'
NAME_TIME = re.compile(r'_(\d{8})_(\d{6})(\d{3})?\.profile$')


def _files(context, test):
    return [str(f).replace('\\', '/') for f in unique_files(context)
            if test(str(f).replace('\\', '/'))]


def _store(rel):
    """The store a path belongs to: its Android user, or its rollback snapshot, or when
    neither resolves the folder above the InShot package, so two unresolved stores never merge."""
    owner = store_user(rel)
    if owner:
        return owner
    text = str(rel).replace('\\', '/').lstrip('/')
    cut = text.find(INSHOT_PKG)
    return text[:cut].rstrip('/') if cut != -1 else text


def _profiles(context):
    return _files(context, lambda p: PROFILE_DIR in p and p.endswith('.profile'))


def _load(path):
    """The parsed project document, or None when it will not read."""
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as handle:
            return json.loads(handle.read())
    except (OSError, ValueError) as error:
        logfunc(f'InShot: could not read {os.path.basename(path)}: {error}')
        return None


def _clips(document):
    """The clip entries of a project, or [] when the nested document will not read."""
    config = (document.get('MediaClipConfig') or {}).get('ConfigJson')
    if not config:
        return []
    try:
        parsed = json.loads(config)
    except (TypeError, ValueError):
        return []
    return parsed if isinstance(parsed, list) else []


def _ms(value):
    if not value:
        return ''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return convert_unix_ts_to_utc(value // 1000)
    except (OverflowError, OSError, ValueError):
        return ''


def _name_time(path):
    """The time in the file name, as stored, blank when the name does not carry one."""
    match = NAME_TIME.search(os.path.basename(path))
    if not match:
        return ''
    day, clock = match.group(1), match.group(2)
    return (f'{day[0:4]}-{day[4:6]}-{day[6:8]} {clock[0:2]}:{clock[2:4]}:{clock[4:6]}'
            + (f'.{match.group(3)}' if match.group(3) else ''))


@artifact_processor
def inshot_projects(context):
    # Key covers by (store, file name): two users' or snapshots' .ProfileCover folders can hold a
    # cover of the same name, so a bare-name index would show one store's cover for another's. The
    # index is built from every staged copy, not the deduplicated set, so a snapshot that kept its
    # own project also keeps its own cover.
    # Keep the copy unique_files would prefer (the lowest canonical rank). rel is normalised to
    # forward slashes first: the folder seeker returns backslashes on Windows, which the COVER_DIR
    # test and the file name would otherwise miss.
    covers = {}
    for found in sorted(context.get_files_found(),
                        key=lambda f: canonical_path(context.get_relative_path(str(f)))[1]):
        rel = context.get_relative_path(str(found)).replace('\\', '/')
        if COVER_DIR in rel:
            covers.setdefault((_store(rel), rel.rsplit('/', 1)[-1]), str(found))
    data_list = []
    sources = []
    for path in _profiles(context):
        document = _load(path)
        if not isinstance(document, dict):
            continue
        cover_name = os.path.basename(str(document.get('Cover') or ''))
        cover_path = covers.get((_store(context.get_relative_path(path)), cover_name))
        media = check_in_media(cover_path, cover_name) if cover_path else None
        data_list.append((
            _ms(document.get('CreateTime')),
            _name_time(path),
            os.path.basename(path),
            document.get('Label') or '',
            document.get('openCount'),
            (document.get('MediaClipConfig') or {}).get('MCC_2'),
            len(_clips(document)),
            str(document.get('hasWatermark')),
            media or '',
            store_user(context.get_relative_path(path))))
        if path not in sources:
            sources.append(path)

    # Created is a datetime or '' (no CreateTime); the bool keeps the two apart so a mixed
    # sort does not raise and projects with no time sort last.
    data_list.sort(key=lambda row: (row[0] != '', row[0]), reverse=True)
    data_headers = (
        ('Created', 'datetime'), 'File Name Time (as stored)', 'Project File',
        'Label', 'Open Count', 'Timeline Duration (microseconds)', 'Clips',
        'Watermark (as stored)', ('Cover', 'media'), 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def inshot_project_clips(context):
    data_list = []
    sources = []
    for path in _profiles(context):
        document = _load(path)
        if not isinstance(document, dict):
            continue
        seen = False
        for position, clip in enumerate(_clips(document)):
            if not isinstance(clip, dict):
                continue
            info = clip.get(CLIP_FILE_INFO)
            if not isinstance(info, dict):
                continue
            seen = True
            data_list.append((
                _ms(document.get('CreateTime')),
                os.path.basename(path),
                position,
                info.get(CLIP_PATH) or '',
                clip.get(CLIP_DURATION),
                info.get(CLIP_ID) or '',
                store_user(context.get_relative_path(path))))
        if seen and path not in sources:
            sources.append(path)

    data_list.sort(key=lambda row: (row[0] != '', row[0], row[2]), reverse=True)
    data_headers = (
        ('Project Created', 'datetime'), 'Project File', 'Position', 'Media Path',
        'Clip Duration (microseconds)', 'File Id (as stored, not a file hash)', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
