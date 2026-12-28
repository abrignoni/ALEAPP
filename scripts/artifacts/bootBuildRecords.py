__artifacts_v2__ = {
    "bootBuildRecords": {
        "name": "Boot Build Records - Fingerprint and Kernel",
        "description": "The build fingerprint and kernel version init records in /data/misc/recovery at boot, with "
                       "the copy kept from the boot before, and whether the two differ",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Writer: AOSP rootdir/init.rc, section \"on post-fs-data\" "
                 "(https://android.googlesource.com/platform/system/core/+/1d37c4499249b17f143df12cebc5ee9ea3600ce3/"
                 "rootdir/init.rc, android-12.0.0_r1; same lines at android-14.0.0_r1) copies ro.build.fingerprint "
                 "to ro.build.fingerprint.1 and writes the current fingerprint, and copies proc/version to "
                 "proc/version.1 and then /proc/version. So the current file holds the value of the last boot "
                 "that ran post-fs-data and the .1 file that of the boot before; Same as Other Copy = no means "
                 "the build or the kernel changed between those two boots. A .1 file shows one boot before, not "
                 "a history. Only these four file names are read; a file with another suffix is not. Value is "
                 "the content with trailing white space removed; the comparison is on that value with the "
                 "other copy in the same folder, blank when that copy is not among the files read. Only a "
                 "misc/recovery folder directly under a data or userdata folder of the input, or at its root "
                 "(an input of the data partition itself), is read, so a copy under shared storage "
                 "(data/media/0/misc/recovery) is not. File Time is the modification "
                 "time the input records for the file, in UTC; when the input records only a reading with no "
                 "time zone, it is shown as stored in Modified (no zone, as stored) and File Time is blank. Each "
                 "file found is its own row, so copies under two roots are both reported; the source paths "
                 "list the files. Build (build.prop) gives the installed build, not these per-boot copies; the boot "
                 "header BootReceiver writes to /data/system/last-header.txt is reported by Android Dropbox "
                 "(dropbox_boot_records), not here. On pixel3_a12 the four files were present with equal copies. "
                 "Copies differing from the ones before were seen on a private sample.",
        "paths": ('*/misc/recovery/ro.build.fingerprint', '*/misc/recovery/ro.build.fingerprint.1',
                  '*/misc/recovery/proc/version', '*/misc/recovery/proc/version.1'),
        "output_types": "standard",
        "artifact_icon": "cpu",
        "sample_data": {"pixel3_a12": "Android 12 | 4 rows"},
    },
}

import datetime
import os
import pathlib

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

# record name below misc/recovery -> the name of the copy of the boot before
_RECORDS = {'ro.build.fingerprint': 'ro.build.fingerprint.1', 'proc/version': 'proc/version.1'}


def _sec_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(seconds=value // 1)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _usable(value):
    """Whether a recorded time is a nonzero, finite number."""
    return isinstance(value, (int, float)) and value != 0 and value == value and abs(value) != float('inf')


def _file_times(seeker, path):
    """(UTC seconds, reading with no zone) the input records for a staged file, as in factory_reset.py."""
    infos = getattr(seeker, 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare)
                 if name in infos), None)
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if _usable(modified):
        return modified, ''
    reading = getattr(times, 'modified_no_zone', None)
    if reading:
        return None, reading
    modified = getattr(info, 'modification_date', None)
    if _usable(modified):
        return modified, ''
    return None, ''


def _record(relative):
    """(record, is the .1 copy) for one of the four file names below a data partition's
    misc/recovery folder (data/misc/recovery, userdata/misc/recovery, or misc/recovery at the root of
    the input), else None. relative is the path within the input, so the examiner's folders do not count."""
    posix = '/' + pathlib.PurePath(relative).as_posix().lstrip('/')
    if '/misc/recovery/' not in posix:
        return None
    partition, name = posix.rsplit('/misc/recovery/', 1)
    if partition.rsplit('/', 1)[-1] not in ('', 'data', 'userdata'):
        return None  # for example data/media/0/misc/recovery, shared storage
    if name in _RECORDS:
        return name, False
    previous = {copy: record for record, copy in _RECORDS.items()}
    if name in previous:
        return previous[name], True
    return None


def _read(path):
    try:
        with open(path, 'rb') as f:
            return f.read()
    except OSError:
        return None


@artifact_processor
def bootBuildRecords(context):
    source_paths, read = [], {}
    seeker = context.get_seeker()
    for file_found in sorted(str(f) for f in unique_files(context)):
        found = _record(context.get_relative_path(file_found))
        if found is None or not os.path.isfile(file_found):
            continue
        record, previous = found
        raw = _read(file_found)
        if raw is None:
            logfunc(f'Boot Build Records: {context.get_relative_path(file_found)} not read')
            continue
        recovery = file_found[:len(file_found) - len(record) - (2 if previous else 0)]
        read[(recovery, record, previous)] = (file_found, raw)
    data_list = []
    def shown(data):
        return data.decode('utf-8', 'backslashreplace').rstrip()

    for (recovery, record, previous), (file_found, raw) in read.items():
        # the partner is looked up only among the files read here, so both sides are in the sources
        other = read.get((recovery, record, not previous))
        # compared as Value shows them: decoded, trailing white space removed
        same = '' if other is None else ('yes' if shown(other[1]) == shown(raw) else 'no')
        recorded, reading = _file_times(seeker, file_found)
        data_list.append((_sec_to_utc(recorded), reading, record, 'previous (.1)' if previous else 'current',
                          shown(raw), same))
        source_paths.append(file_found)
    data_headers = (('File Time (modified, UTC)', 'datetime'), 'Modified (no zone, as stored)', 'Record', 'Copy',
                    'Value', 'Same as Other Copy')
    return data_headers, data_list, '\n'.join(source_paths)
