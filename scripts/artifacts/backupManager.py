__artifacts_v2__ = {
    "backupFullSchedule": {
        "name": "Backup Manager - Full Backup Schedule",
        "description": "Packages in the backup manager full-backup queue, with the number fb-schedule records for "
                       "each",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per entry of fb-schedule, which UserBackupManagerService writes with DataOutputStream "
                 "(AOSP android-12.0.0_r1, services/backup): an int version (1), an int count, then per package "
                 "writeUTF(name) and writeLong(number). A file of another version is logged and not read, as the "
                 "service discards it too. AOSP writes that number when a package is queued, when it is deferred "
                 "and after a pass regardless of success or failure (PerformFullTransportBackupTask), so what it "
                 "records is not stated by the file: Time (UTC) is the number read as Unix milliseconds, the "
                 "number read as a time and nothing more, as in Bug Report - Backup Queues, which reads the same "
                 "queue from a bug report. Number (as stored) keeps it; 0 gets no time. On pixel3_a12 24 of the "
                 "126 entries are non-zero while backup_enabled holds 0. A row says that the package was in the "
                 "queue; it does not say that a backup happened, and a listed package may since have been "
                 "removed. Android User comes from the folder: /data/backup is user 0's and "
                 "/data/system_ce/<user>/backup another user's, under a data or userdata folder of the input or "
                 "at its root (an input of the data partition itself); a file under any other folder is logged "
                 "and not read.",
        "paths": ('*/backup/fb-schedule',),
        "output_types": "standard",
        "artifact_icon": "upload-cloud",
        "sample_data": {
            "pixel3_a12": "Android 12 | 126 rows",
            "userb2_a13": "Android 13 | 161 rows",
            "samsunga53_a14": "Android 14 | 155 rows"
        }
    },
    "backupPending": {
        "name": "Backup Manager - Pending Journals",
        "description": "Packages named in the backup manager pending journals, per journal file with its file time",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per package per journal file of pending/. DataChangedJournal appends each package with "
                 "writeUTF and reads them back until the end of the file; no time is stored per entry and repeats "
                 "are kept, so Times Recorded counts how often the package was appended to that journal. @pm@ is "
                 "the service pseudo-name for the package manager metadata. File Time (modified, UTC) is the "
                 "modification time the input records for the journal; when the input records only a reading "
                 "with no time zone, it is shown in Modified (no zone, as stored) and File Time is blank. It is "
                 "about when the file was last written, not when each package was added. A truncated last entry "
                 "is dropped and logged. A listed package had data reported as changed to the backup manager; "
                 "whether a backup then ran is not in these files. Android User comes from the folder as in Full "
                 "Backup Schedule. Journal is the file name of the journal. Checked on pixel3_a12 (4 "
                 "journals), userb2_a13 and samsunga53_a14 (8 journals each).",
        "paths": ('*/backup/pending/journal*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "pixel3_a12": "Android 12 | 200 rows",
            "userb2_a13": "Android 13 | 268 rows",
            "samsunga53_a14": "Android 14 | 194 rows"
        }
    },
    "backupEverBackedUp": {
        "name": "Backup Manager - Ever Backed Up",
        "description": "Packages the backup manager recorded as backed up at least once, from the processed journal",
        "author": "@G33KF, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per entry of the processed file. ProcessedPackagesJournal (AOSP android-12.0.0_r1, same "
                 "at android-14.0.0_r1, services/backup) appends a package with writeUTF the first time "
                 "logBackupComplete is called for it, which the key/value and the full backup tasks do when the "
                 "transport accepted the package's data; the service reads the names back until the end of the "
                 "file and shows them as Ever backed up in its dump. resetBackupState deletes the file when the "
                 "backend data was wiped, so a row says the package was backed up at least once since then. "
                 "Order is the position in the file, the order in which packages were first backed up; no time is "
                 "stored per entry. File Time (modified, UTC) is the modification time the input records for the "
                 "file, so about the last package added; when the input records only a reading with no time "
                 "zone, it is shown in Modified (no zone, as stored). A truncated last entry is dropped and "
                 "logged. Where the backup went (the transport) is not in this file. Android User comes from the "
                 "folder as in Full Backup Schedule. pixel3_a12 has no processed file; userb2_a13 has 56 "
                 "entries and samsunga53_a14 21.",
        "paths": ('*/backup/processed',),
        "output_types": "standard",
        "artifact_icon": "check-circle",
        "sample_data": {
            "pixel3_a12": "Android 12 | 0 rows",
            "userb2_a13": "Android 13 | 56 rows",
            "samsunga53_a14": "Android 14 | 21 rows"
        }
    },
    "backupEnabled": {
        "name": "Backup Manager - Enabled State",
        "description": "Whether the backup manager was enabled for the user, from the backup_enabled file",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per backup_enabled file. UserBackupManagerFilePersistedSettings writes one byte, 1 when "
                 "enabled and 0 when disabled, and reads state = fin.read() as state != 0. Backup Enabled is that "
                 "reading; Stored Byte keeps the value. An empty file gives a blank Stored Byte and 'yes (empty "
                 "file)', since read() returns -1 there and -1 != 0 (the module logs it too). File Time "
                 "(modified, UTC) is the modification time the input records for the file, with Modified (no "
                 "zone, as stored) when the input records only a reading with no time zone; the service rewrites "
                 "the file when the setting is written, so it approximates when the setting was last written. "
                 "Android User comes from the folder as in Full Backup Schedule. Checked on pixel3_a12 (stored "
                 "byte 0), userb2_a13 and samsunga53_a14 (stored byte 1).",
        "paths": ('*/backup/backup_enabled',),
        "output_types": "standard",
        "artifact_icon": "toggle-left",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "userb2_a13": "Android 13 | 1 row",
            "samsunga53_a14": "Android 14 | 1 row"
        }
    },
}

import datetime
import os
import re
import struct

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

# the backup manager's folder: /data/backup for user 0, /data/system_ce/<user>/backup for the others
# under the first data (or userdata) folder of the path, or at the root of an input that is the data partition
# itself, so a backup folder copied under shared storage is not taken
_FOLDER = re.compile(r'^(?:(?:(?!(?:user)?data/)[^/]+/)*(?:user)?data/)?(?:backup|system_ce/(\d+)/backup)/'
                     r'(?:pending/)?[^/]+$')


def read_utfs(data):
    """The writeUTF strings of a journal and whether a truncated entry ended it."""
    out, pos = [], 0
    while pos < len(data):
        if pos + 2 > len(data):
            return out, True
        size = struct.unpack_from('>H', data, pos)[0]
        if pos + 2 + size > len(data):
            return out, True
        out.append(data[pos + 2:pos + 2 + size].decode('utf-8', 'replace'))
        pos += 2 + size
    return out, False


def read_schedule(data):
    """[(package, number)] of fb-schedule; ValueError when it is not a version 1 schedule."""
    if len(data) < 8:
        raise ValueError('shorter than its header')
    version, count = struct.unpack_from('>ii', data, 0)
    if version != 1:
        raise ValueError(f'version {version}, not 1')
    if count < 0:
        raise ValueError(f'negative entry count {count}')
    out, pos = [], 8
    for _ in range(count):
        if pos + 2 > len(data):
            raise ValueError(f'ends after {len(out)} of {count} entries')
        size = struct.unpack_from('>H', data, pos)[0]
        if pos + 2 + size + 8 > len(data):
            raise ValueError(f'ends after {len(out)} of {count} entries')
        name = data[pos + 2:pos + 2 + size].decode('utf-8', 'replace')
        out.append((name, struct.unpack_from('>q', data, pos + 2 + size)[0]))
        pos += 2 + size + 8
    return out


def _ms(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(value / 1000, datetime.timezone.utc)
    except (OverflowError, ValueError, OSError):
        return ''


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


def _times(context, path):
    """(File Time (modified, UTC), Modified (no zone, as stored)) of a file."""
    recorded, reading = _file_times(context.get_seeker(), path)
    return _sec_to_utc(recorded), reading


def _files(context, label):
    """(path, relative path, Android user, bytes) of each file found under a backup manager folder.

    A file under another folder is logged and not opened; the artifacts add a file to their sources once it gave rows.
    """
    out = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = str(context.get_relative_path(file_found))
        # The report uses newlines to separate its source paths.
        if '\n' in relative or '\r' in relative:
            logfunc(f'{label}: {relative!r} not read: source path contains a line break')
            continue
        match = _FOLDER.search(relative.replace('\\', '/'))
        if not match:
            logfunc(f'{label}: {relative} is not under /data/backup or /data/system_ce/<user>/backup; not read')
            continue
        try:
            with open(file_found, 'rb') as handle:
                data = handle.read()
        except OSError as ex:
            logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
            continue
        out.append((file_found, relative, match.group(1) or '0', data))
    return out


@artifact_processor
def backupFullSchedule(context):
    data_headers = (('Time (UTC)', 'datetime'), 'Number (as stored)', 'Android User', 'Package')
    data_list, sources = [], []
    files = _files(context, 'Backup Manager - Full Backup Schedule')
    for _, relative, user, data in files:
        try:
            entries = read_schedule(data)
        except ValueError as ex:
            # the parser's own reason: the version read, or how many entries the file holds
            logfunc(f'Backup Manager - Full Backup Schedule: {relative} not read: {ex}')
            continue
        except struct.error as ex:
            logfunc(f'Backup Manager - Full Backup Schedule: {relative} not read: {type(ex).__name__}')
            continue
        for name, number in entries:
            data_list.append((_ms(number), number, user, name))
        if entries:
            sources.append(relative)
    return (data_headers, data_list, '\n'.join(sources))


@artifact_processor
def backupPending(context):
    data_headers = (('File Time (modified, UTC)', 'datetime'), 'Modified (no zone, as stored)', 'Android User',
                    'Journal', 'Package', 'Times Recorded')
    data_list, sources = [], []
    for path, relative, user, data in _files(context, 'Backup Manager - Pending Journals'):
        names, truncated = read_utfs(data)
        if truncated:
            logfunc(f'Backup Manager - Pending Journals: {relative} ends inside an entry; '
                    f'{len(names)} entries read')
        counts = {}
        for name in names:
            counts[name] = counts.get(name, 0) + 1
        when, reading = _times(context, path)
        for name, count in counts.items():
            data_list.append((when, reading, user, os.path.basename(path), name, count))
        if counts:
            sources.append(relative)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def backupEverBackedUp(context):
    data_headers = (('File Time (modified, UTC)', 'datetime'), 'Modified (no zone, as stored)', 'Android User',
                    'Order', 'Package')
    data_list, sources = [], []
    files = _files(context, 'Backup Manager - Ever Backed Up')
    for path, relative, user, data in files:
        names, truncated = read_utfs(data)
        if truncated:
            logfunc(f'Backup Manager - Ever Backed Up: {relative} ends inside an entry; {len(names)} entries read')
        when, reading = _times(context, path)
        for order, name in enumerate(names, 1):
            data_list.append((when, reading, user, order, name))
        if names:
            sources.append(relative)
    return (data_headers, data_list, '\n'.join(sources))


@artifact_processor
def backupEnabled(context):
    data_headers = (('File Time (modified, UTC)', 'datetime'), 'Modified (no zone, as stored)', 'Android User',
                    'Backup Enabled', 'Stored Byte')
    data_list, sources = [], []
    files = _files(context, 'Backup Manager - Enabled State')
    for path, relative, user, data in files:
        if not data:
            logfunc(f'Backup Manager - Enabled State: {relative} is empty; AOSP reads -1 there, taken as enabled')
        elif len(data) > 1:
            logfunc(f'Backup Manager - Enabled State: {relative} holds {len(data)} bytes; the first is read')
        enabled = 'yes (empty file)' if not data else ('yes' if data[0] else 'no')
        when, reading = _times(context, path)
        data_list.append((when, reading, user, enabled, data[0] if data else ''))
        sources.append(relative)
    return (data_headers, data_list, '\n'.join(sources))
