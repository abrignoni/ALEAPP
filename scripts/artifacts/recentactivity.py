# pylint: disable=no-member
__artifacts_v2__ = {
    "get_recentactivity": {
        "name": "Recent Activity",
        "description": "Recent task records correlated with task snapshots, low-resolution previews and Android's TaskSnapshot protobuf metadata.",
        "author": "Alexis Brignoni, @AlexisBrignoni, Codex",
        "creation_date": "2020-02-25",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": (
            "Recent Tasks is a mutable system list, not a complete "
            "application-use history. A task snapshot may be a real screen "
            "capture or a theme-generated substitute; consult Is Real "
            "Snapshot before interpreting the image. Snapshot ID Time is the "
            "snapshot record's id field read as Unix milliseconds. AOSP sets "
            "that id from the system clock when a snapshot is built, real or "
            "theme-generated, at the android-11.0.0_r1, android-12.0.0_r1 and "
            "android-13.0.0_r1 tags "
            "(https://android.googlesource.com/platform/frameworks/base/+/"
            "34a1b9c951c38537ab96b69bc308f6e0884823f5/services/core/java/com/"
            "android/server/wm/TaskSnapshotController.java#314 and line 512 "
            "of the same file at that tag), at the android-14.0.0_r1, "
            "android-15.0.0_r1 and android-16.0.0_r1 tags and at the commit "
            "cited below (AbsAppSnapshotController.java). The record has no "
            "id field at the android-9.0.0_r1 and android-10.0.0_r1 tags "
            "(https://android.googlesource.com/platform/frameworks/base/+/"
            "57bb140be9e48cf08acba131f7463e461777bb8e/proto/src/"
            "task_snapshot.proto); a record that stores no id, or an id of "
            "0, is reported with Snapshot ID and Snapshot ID Time blank. "
            "Measured on pixel7a_a14, russell_pixel6a_a13, hc_pixel8pro_a16, "
            "sharon_a14, samsungs20_a13, anne_a15 and samsunga53_a14: all 137 "
            "snapshot records held a 13 digit id, 11 of them on "
            "theme-generated snapshots, and each id was within 2 seconds of "
            "the record file's modified time in the extraction archive once "
            "a whole number of quarter hours was set aside (the archive "
            "time carries no zone). On galaxys10_a10 none of the 39 records "
            "held an id. Vendor builds were not read. "
            "Last Time Moved is last_time_moved read as Unix milliseconds with its "
            "sign dropped. AOSP sets it to the current time when a task is created "
            "and when it moves. At the android-10.0.0_r1 and android-11.0.0_r1 tags "
            "the code that records a move to the back makes it negative, to keep "
            "tasks sorted "
            "(https://android.googlesource.com/platform/frameworks/base/+/"
            "57bb140be9e48cf08acba131f7463e461777bb8e/services/core/java/com/"
            "android/server/wm/ActivityStack.java#4843 and "
            "https://android.googlesource.com/platform/frameworks/base/+/"
            "34a1b9c951c38537ab96b69bc308f6e0884823f5/services/core/java/com/"
            "android/server/wm/Task.java#1216). At the android-12.0.0_r1 tag that "
            "code does not "
            "(https://android.googlesource.com/platform/frameworks/base/+/"
            "cebf5c06997b64f4e47a1611edb5f97044509d76/services/core/java/com/"
            "android/server/wm/Task.java#1530). The value as stored is in Task "
            "Attributes. None of the seven images measured for this held a negative "
            "value (galaxys10_a10, samsungs20_a13, pixel7a_a14, russell_pixel6a_a13, "
            "sharon_a14, anne_a15 and kevin_pocox7_a15). Only galaxys10_a10 runs a "
            "version where the cited code writes one, so that case was exercised "
            "only on constructed data. "
            "Snapshot files are kept under credential-encrypted storage; a "
            "task record can be present without a snapshot file, and when the "
            "platform removes snapshots is not established here. Android "
            "sources: "
            "https://android.googlesource.com/platform/frameworks/base/+/"
            "1cdfff555f4a21f71ccc978290e2e212e2f8b168/services/core/java/com/"
            "android/server/wm/TaskPersister.java "
            "(recent_tasks and recent_images under the system_ce user "
            "directory), "
            "https://android.googlesource.com/platform/frameworks/base/+/"
            "1cdfff555f4a21f71ccc978290e2e212e2f8b168/proto/src/"
            "windowmanager.proto "
            "(the TaskSnapshotProto fields), "
            "https://android.googlesource.com/platform/frameworks/base/+/"
            "1cdfff555f4a21f71ccc978290e2e212e2f8b168/services/core/java/com/"
            "android/server/wm/AbsAppSnapshotController.java "
            "(real and theme snapshots, and the id set from the system clock) "
            "and "
            "https://android.googlesource.com/platform/frameworks/base/+/"
            "1cdfff555f4a21f71ccc978290e2e212e2f8b168/services/core/java/com/"
            "android/server/wm/TaskSnapshotController.java "
            "(the snapshots directory under system_ce). Apart from the id "
            "field and last_time_moved, the sources were read at that commit only."
        ),
        "paths": ('*/system_ce/*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "anne_a15": "Android 15 | 35 rows",
            "galaxys10_a10": "Android 10 | 38 rows",
            "hc_pixel8pro_a16": "Android 16 | 4 rows",
            "kevin_pocox7_a15": "Android 15 | 21 rows",
            "pixel7a_a14": "Android 14 | 5 rows",
            "samsunga53_a14": "Android 14 | 37 rows",
            "samsungs20_a13": "Android 13 | 36 rows",
            "sharon_a14": "Android 14 | 13 rows",
            "russell_pixel6a_a13": "Android 13 | 15 rows",
            "userb2_a13": "Android 13 | 4 rows",
        },
    }
}

import datetime
import glob
import json
import os
import xml.etree.ElementTree as ET

from google.protobuf.message import DecodeError
from scripts.artifacts.recentactivity_pb import task_snapshot_pb2
from scripts.ilapfuncs import artifact_processor, check_in_media, checkabx, abxread, logfunc


def _ms_to_utc(value):
    if value in (None, '', 0, '0'):
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _moved_time(value):
    """last_time_moved as a time. Its sign only says to the front or to the back (see the notes)."""
    return _ms_to_utc(str(value).lstrip('-')) if value else ''


def _parse_tree(filename):
    try:
        if checkabx(filename):
            return abxread(filename, False)
        return ET.parse(filename)
    except (ET.ParseError, OSError, ValueError):
        logfunc('Recent Activity: could not parse ' + filename)
        return None


def _media(folder, *parts):
    path = os.path.join(folder, *parts)
    if os.path.isfile(path):
        return check_in_media(path, os.path.basename(path)) or ''
    return ''


def _snapshot_file(folder, filename):
    """Find old flat or newer per-snapshot-directory task snapshot files."""
    snapshot_folder = os.path.join(folder, 'snapshots')
    direct_path = os.path.join(snapshot_folder, filename)
    if os.path.isfile(direct_path):
        return direct_path
    matches = glob.glob(os.path.join(snapshot_folder, '**', filename), recursive=True)
    return next((path for path in matches if os.path.isfile(path)), '')


def _snapshot_media(folder, filename):
    path = _snapshot_file(folder, filename)
    if not path:
        return ''
    return check_in_media(path, os.path.basename(path)) or ''


def _snapshot_metadata(folder, task_id):
    """Return TaskSnapshot protobuf details and linked high/low resolution images."""
    empty = ('',) * 15
    if not task_id:
        return empty

    high_image = _snapshot_media(folder, f'{task_id}.jpg')
    low_image = _snapshot_media(folder, f'{task_id}_reduced.jpg')
    proto_path = _snapshot_file(folder, f'{task_id}.proto')
    if not proto_path:
        return (high_image, low_image) + ('',) * 13

    snapshot = task_snapshot_pb2.TaskSnapshotProto()
    try:
        with open(proto_path, 'rb') as proto_file:
            snapshot.ParseFromString(proto_file.read())
    except (OSError, DecodeError) as error:
        logfunc(f'Recent Activity: could not parse snapshot metadata {proto_path}: {error}')
        return (high_image, low_image) + ('',) * 13

    orientation = {0: 'Undefined', 1: 'Portrait', 2: 'Landscape', 3: 'Square'}.get(
        snapshot.orientation, str(snapshot.orientation))
    rotation = {0: '0°', 1: '90°', 2: '180°', 3: '270°'}.get(
        snapshot.rotation, str(snapshot.rotation))
    return (
        high_image,
        low_image,
        snapshot.id or '',
        _ms_to_utc(snapshot.id),
        snapshot.top_activity_component,
        'Yes' if snapshot.is_real_snapshot else 'No',
        orientation,
        rotation,
        f'{snapshot.task_width} × {snapshot.task_height}',
        snapshot.windowing_mode,
        'Yes' if snapshot.is_translucent else 'No',
        f'{snapshot.inset_left}, {snapshot.inset_top}, {snapshot.inset_right}, {snapshot.inset_bottom}',
        (f'{snapshot.letterbox_inset_left}, {snapshot.letterbox_inset_top}, '
         f'{snapshot.letterbox_inset_right}, {snapshot.letterbox_inset_bottom}'),
        snapshot.appearance,
        snapshot.ui_mode,
    )


def _data_folder(context):
    """The folder evidence is staged into, or None when the context does not say."""
    getter = getattr(context, 'get_data_folder', None)
    return getter() if getter else None

def _folders_and_parents(files_found, data_folder=None):
    """Each folder hit, and each folder above a hit, once, in first-seen order.

    A zip that stores no folder entries gives only file hits, so the system_ce/<n>
    folder this artifact reads is never a hit itself; it is found as a parent of its
    files. The walk stops at the staging folder, so the examiner's own folder names are
    never tested."""
    root = os.path.normcase(os.path.abspath(data_folder)) if data_folder else None
    seen = set()
    for file_found in files_found:
        path = str(file_found)
        if not os.path.isdir(path):
            path = os.path.dirname(path)
        while path and path not in seen:
            if root is not None:
                full = os.path.normcase(os.path.abspath(path))
                # Stop at the staging folder: the examiner's folders above it are not evidence.
                if full == root or not full.startswith(root + os.sep):
                    break
            seen.add(path)
            yield path
            parent = os.path.dirname(path)
            if parent == path:
                break
            path = parent

@artifact_processor
def get_recentactivity(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = []
    for file_found in _folders_and_parents(files_found, _data_folder(context)):
        norm = file_found.replace('\\', '/')
        parts = norm.split('/')
        # only the system_ce/<numeric-uid> profile directories
        if len(parts) < 2 or parts[-2] != 'system_ce' or not parts[-1].isdigit() or '/mirror/' in norm:
            continue
        uid = parts[-1]
        folder = file_found
        source_paths.append(folder)
        for filename in glob.iglob(os.path.join(folder, 'recent_tasks', '**'), recursive=True):
            if not os.path.isfile(filename):
                continue
            tree = _parse_tree(filename)
            if tree is None:
                continue
            root = tree.getroot()
            children = list(root) or [None]
            task_id = root.attrib.get('task_id')
            if not task_id:
                task_id = os.path.basename(filename).split('_', 1)[0]
            task_attrs = json.dumps(root.attrib)
            snapshot_details = _snapshot_metadata(folder, task_id)
            icon = root.attrib.get('task_description_icon_filename')
            if icon:
                recent_image = _media(folder, 'recent_images', os.path.basename(icon))
            else:
                recent_image = ''
                if task_id:
                    matches = glob.glob(os.path.join(folder, 'recent_images', task_id, '*.*'))
                    if matches:
                        recent_image = check_in_media(matches[0], os.path.basename(matches[0])) or ''
            for child in children:
                child_attrs = child.attrib if child is not None else {}
                # snapshot_details[3] is Snapshot ID Time, reported with the other times.
                data_list.append((
                    _ms_to_utc(root.attrib.get('last_active_time')),
                    _ms_to_utc(root.attrib.get('first_active_time')),
                    _moved_time(root.attrib.get('last_time_moved')),
                    snapshot_details[3],
                    uid, task_id, root.attrib.get('effective_uid'), root.attrib.get('affinity'),
                    root.attrib.get('real_activity'),
                    root.attrib.get('calling_package'), root.attrib.get('user_id'),
                    child_attrs.get('action'), child_attrs.get('component'),
                    *snapshot_details[:3], *snapshot_details[4:], recent_image, task_attrs,
                    json.dumps(child_attrs)))

    data_headers = (('Last Active Time', 'datetime'), ('First Active Time', 'datetime'),
                    ('Last Time Moved', 'datetime'), ('Snapshot ID Time', 'datetime'),
                    'CE Profile', 'Task ID', 'Effective UID', 'Affinity', 'Real Activity',
                    'Calling Package', 'User ID', 'Action', 'Component',
                    ('Snapshot Image', 'media'), ('Low Resolution Snapshot', 'media'),
                    'Snapshot ID', 'Snapshot Top Activity',
                    'Is Real Snapshot', 'Snapshot Orientation', 'Snapshot Rotation',
                    'Original Task Size', 'Windowing Mode', 'Is Translucent',
                    'Content Insets (L, T, R, B)', 'Letterbox Insets (L, T, R, B)',
                    'Appearance', 'UI Mode', ('Recent Image', 'media'),
                    'Task Attributes', 'Activity Attributes')
    return data_headers, data_list, '\n'.join(source_paths)
