__artifacts_v2__ = {
    "clipboard": {
        "name": "Clipboard Data",
        "description": "Text, HTML, URI and picture clips in Samsung's clipboard folders and in Samsung Keyboard's "
                       "remote_send folder, one row per clip, with the clip's stored time and the app its caller UID "
                       "belongs to",
        "author": "Alexis Brignoni, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2022-01-08",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "One row per clip file. Samsung keeps each clip in its own folder as a serialized Java "
                 "object, read here with the object reader ALEAPP uses for memory dumps. Clip Time is the "
                 "object's mTimestamp, read as Unix milliseconds. Which event it marks is not established. On "
                 "the 15 screenshot clips of cookbook_a11 and galaxys10_a10 it is within 9 seconds of the time "
                 "in the screenshot's file name, apart from a whole number of hours. Kind is the clip class "
                 "name without Sem and ClipData. Text is the object's mValue or, for HTML clips, its "
                 "mPlainText. When a clip has neither, Text lists every other text field that holds something, "
                 "with its name; on the test images that gave no text. Picture is the file the clip names in "
                 "mImagePath, or its thumbnail when that file is not in the input, which did not occur on the "
                 "test images. Picture File Name is the file name in mImagePath, whether or not the file is in "
                 "the input. On 1 of the 10 picture clips of cookbook_a11 neither the file nor its thumbnail "
                 "was. A picture that no readable clip names has a row of its own with no time; no test image "
                 "has one. Caller UID is mCallerUid as stored. Caller App is the package that UID has in "
                 "packages.list (for another Android user the last five digits of the UID are looked up), and "
                 "is blank when several packages share the UID, when packages.list is not in the input or when "
                 "it does not list the UID. packages.list shows the packages at extraction, not at the time of "
                 "the clip. The system UID 1000, or 15001000 for user 150, is on all 15 of those screenshot "
                 "clips. Android User is the whole-number part of the UID divided by 100000 "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/1cdfff555f4a21f71ccc978290e2e212e2f8b168/core/java/android/os/UserHandle.java#L47), "
                 "or the user in the path when the row has no UID. Clipboard Folder is semclipboard or "
                 "clipboard for the system store. com.samsung.android.honeyboard/clipboard/remote_send is a "
                 "folder in Samsung Keyboard's own data that holds clips of the same format; what places a "
                 "clip there is not established. On 4 of its 6 rows the caller is the keyboard itself, so it "
                 "does not name the app the content was copied from. The keyboard's own history and pictures "
                 "are in the Samsung Honeyboard artifacts. A row does not show who copied the content or that "
                 "it was pasted.",
        "paths": ('*/clipboard/*', '*/semclipboard/*', '*/system/packages.list'),
        "output_types": "standard",
        "artifact_icon": "clipboard",
        "sample_data": {
            "cookbook_a11": "Android 11 | 21 rows",
            "galaxys10_a10": "Android 10 | 11 rows",
            "anne_a15": "Android 15 | com.samsung.android.honeyboard vc 590202300 | 1 row",
            "falken_a326u_a13": "Android 13 | com.samsung.android.honeyboard | 1 row",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.samsung.android.honeyboard | 1 row",
            "samsunga53_a14": "Android 14 | com.samsung.android.honeyboard | 1 row",
            "sharon_a13": "Android 13 | com.samsung.android.honeyboard | 1 row",
            "sharon_a14": "Android 14 | com.samsung.android.honeyboard vc 560051300 | 1 row",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
        },
    }
}

import os
import re

from scripts.android_memory import java_serial
from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files
from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc, logfunc

# The system clipboard folder, under a data folder or at the root of an image of the data partition itself
# (with or without the folder a raw image's volume is given), or the one in Samsung Keyboard's own data.
STORE = re.compile(r'(?:^(?:[^/]+/)?|/(?:user)?data/)((?:sem)?clipboard)/'
                   r'|(com\.samsung\.android\.honeyboard/clipboard/remote_send)/')
THUMBNAIL = '_thum.jpg'
PICTURES = ('.jpg', '.jpeg', '.png', '.gif', '.webp', '.heic', '.bmp')
# Text fields of the clip classes seen on the test images, and the fields that are not content.
TEXT_FIELDS = ('mValue', 'mPlainText')
OTHER_FIELDS = {'@class', '@data', 'mClipId', 'mLabel', 'mHtml', 'mImagePath', 'mInitBaseValue',
                'mContentUriString', 'mExtraDataPath', *TEXT_FIELDS}
PER_USER_RANGE = 100000


def _uid_packages(path):
    """{uid: [package]} from packages.list, whose lines start with the package name and its uid."""
    packages = {}
    with open(path, encoding='utf-8', errors='replace') as handle:
        for line in handle:
            parts = line.split()
            if len(parts) > 1 and parts[1].isdigit():
                packages.setdefault(int(parts[1]), []).append(parts[0])
    return packages


def _read_clip(path):
    """The clip object of a clip file as a dictionary, or None when the file is not one."""
    with open(path, 'rb') as handle:
        data = handle.read()
    if not data.startswith(java_serial.MAGIC):
        return None
    return next((item for item in java_serial.loads(data) if isinstance(item, dict)), None)


def _kind(clip):
    """'Text' for com.samsung...SemTextClipData; any other class name as stored."""
    name = str(clip.get('@class') or '').rsplit('.', 1)[-1]
    match = re.fullmatch(r'Sem(\w+?)ClipData', name)
    return match.group(1) if match else name


def _text(clip):
    for field in TEXT_FIELDS:
        if isinstance(clip.get(field), str) and clip[field]:
            return clip[field]
    # A clip class not seen on the test images: show every other text it holds with its field name.
    return '\n'.join(f'{field}: {value}' for field, value in clip.items()
                     if field not in OTHER_FIELDS and isinstance(value, str) and value)


def _string(clip, field):
    return clip[field] if isinstance(clip.get(field), str) else ''


def _picture(path):
    return check_in_media(path, name=os.path.basename(path)) or ''


def _named_picture(pictures, name, folder):
    """The picture a clip names, or its thumbnail: the one beside the clip, else one from another copy."""
    for candidate in (name, name + THUMBNAIL):
        paths = pictures.get(candidate, [])
        if paths:
            return next((path for path in paths if os.path.dirname(path) == folder), paths[0])
    return None


@artifact_processor
def clipboard(context):
    data_list = []
    source_paths = []
    packages = {}
    folders = {}

    for file_found in unique_files(context, keep_differing_views=True):
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        name = os.path.basename(file_found)
        if name == 'packages.list':
            packages = packages or _uid_packages(file_found)
            continue
        relative = str(context.get_relative_path(file_found)).replace('\\', '/')
        store = STORE.search(relative)
        if store:
            # Copies of one clip folder under several storage paths are one folder here.
            folder = canonical_path(relative)[0].rsplit('/', 1)[0]
            files = folders.setdefault((folder, store.group(1) or store.group(2)), {})
            files.setdefault(name, []).append(file_found)

    for (_folder, store), files in folders.items():
        clips = []
        for clip_path in files.get('clip', []):
            try:
                clip = _read_clip(clip_path)
                if clip is not None and all(clip != other for _path, other in clips):
                    clips.append((clip_path, clip))
            except (OSError, java_serial.Error) as error:
                logfunc(f'Clipboard Data: {context.get_relative_path(clip_path)} was not read: {error}')
        pictures = {name: paths for name, paths in files.items() if name.lower().endswith(PICTURES)}
        shown = set()

        for clip_path, clip in clips:
            image_name = _string(clip, 'mImagePath').rsplit('/', 1)[-1]
            picture = _named_picture(pictures, image_name, os.path.dirname(clip_path)) if image_name else None
            uid = clip.get('mCallerUid')
            app, user = '', android_user(context.get_relative_path(clip_path))
            if isinstance(uid, int):
                user = str(uid // PER_USER_RANGE)
                names = packages.get(uid) or packages.get(uid % PER_USER_RANGE) or []
                app = names[0] if len(names) == 1 else ''
            copied = clip.get('mTimestamp')
            data_list.append((
                convert_unix_ts_to_utc(copied) if isinstance(copied, int) and copied > 0 else '',
                _kind(clip), _text(clip), _picture(picture) if picture else '', image_name, app,
                uid if uid is not None else '', _string(clip, 'mHtml'), user, store))
            source_paths.append(clip_path)
            shown.add(picture)

        for name, paths in pictures.items():
            if name.endswith(THUMBNAIL) and name[:-len(THUMBNAIL)] in pictures:
                continue
            for path in paths:
                if path in shown:
                    continue
                data_list.append(('', '', '', _picture(path), name, '', '', '',
                                  android_user(context.get_relative_path(path)), store))
                source_paths.append(path)

    data_headers = (('Clip Time', 'datetime'), 'Kind', 'Text', ('Picture', 'media'), 'Picture File Name',
                    'Caller App', 'Caller UID', 'HTML (as stored)', 'Android User', 'Clipboard Folder')
    return data_headers, data_list, '\n'.join(source_paths)
