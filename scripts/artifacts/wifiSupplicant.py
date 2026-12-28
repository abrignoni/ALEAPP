__artifacts_v2__ = {
    "wifiSupplicantConfig": {
        "name": "Wi-Fi Direct - Device Identity",
        "description": "The Wi-Fi Direct device name and persistent MAC address in p2p_supplicant.conf",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per global device_name or p2p_device_persistent_mac_addr in the vendor Wi-Fi Direct "
                 "file. These settings alone cannot show that a connection took place. Configuration File gives "
                 "the relative path. An exact repeat of a path is read once. File Time records the file's "
                 "modification time in whole UTC seconds or as a reading without a time zone. It does not date "
                 "a change to an individual setting. Values keep their quotes. Invalid UTF-8 bytes appear as "
                 "backslash escapes. The Samsung Android 13 sample uses the userdata folder.",
        "paths": ('*/vendor/wifi/wpa/p2p_supplicant.conf',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "wifi",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 1 row",
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 2 rows",
            "hickman_a13": "Android 13 | 2 rows",
            "samsungs20_a13": "Android 13 | 1 row",
        },
    },
}

import datetime
import re

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

def _usable(value):
    """Whether a recorded time is a nonzero, finite number."""
    return isinstance(value, (int, float)) and value != 0 and value == value and abs(value) != float('inf')


def _file_times(seeker, path):
    """(UTC seconds, reading with no zone) the input records for a staged file.

    The staged copy's own time is not used: for a FAT, exFAT or DOS-only zip reading it is
    that reading placed in the examiner's time zone.
    """
    infos = getattr(seeker, 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare)
                 if name in infos), None)
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if _usable(modified):
        return modified, ''
    # a reading with no zone comes before the older field, which is never read as its UTC time
    reading = getattr(times, 'modified_no_zone', None)
    if reading:
        return None, reading
    modified = getattr(info, 'modification_date', None)
    if _usable(modified):
        return modified, ''
    return None, ''


def _sec_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(seconds=value // 1)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


_VENDOR_PATH = ('vendor', 'wifi', 'wpa', 'p2p_supplicant.conf')
_DEVICE = re.compile(rb'(device_name|p2p_device_persistent_mac_addr)=("[^"]*"|[^#]*)(?:\s*#.*)?')


def _device_file(relative):
    """Accept the data partition or its contents at the extraction root."""
    parts = str(relative).replace('\\', '/').strip('/').casefold().split('/')
    if tuple(parts[-4:]) != _VENDOR_PATH:
        return False
    folders = parts[:-4]
    if not folders:
        return True
    if folders[-1] not in ('data', 'userdata'):
        return False
    excluded = {'media', 'storage', 'sdcard', 'emulated', 'backup', 'backups', 'download', 'downloads',
                'user', 'user_de', 'files', 'cache', 'tmp', '..'}
    return excluded.isdisjoint(folders[:-1])


def _device_settings(handle):
    """Yield only the two global identity settings, with their physical line numbers."""
    in_block = False
    for number, raw in enumerate(handle, 1):
        line = raw.strip()
        if in_block:
            if line.partition(b'#')[0].strip() == b'}':
                in_block = False
            continue
        if line.partition(b'#')[0].rstrip() in (b'network={', b'cred={'):
            in_block = True
            continue
        match = _DEVICE.fullmatch(line)
        if match:
            key, value = match.groups()
            yield key.decode('ascii'), value.rstrip().decode('utf-8', 'backslashreplace'), number


@artifact_processor
def wifiSupplicantConfig(context):
    data_headers = (('File Time (modified, UTC)', 'datetime'), 'File Time (modified, no zone, as recorded)',
                    'Configuration File', 'Key', 'Value', 'Line')
    data_list, sources = [], []
    for file_found in unique_files(context):
        path = str(file_found)
        relative = context.get_relative_path(path)
        if not _device_file(relative):
            continue
        try:
            with open(path, 'rb') as handle:
                rows = list(_device_settings(handle))
        except OSError as ex:
            logfunc(f'Wi-Fi Direct - Device Identity: {relative} not read: {type(ex).__name__}')
            continue
        sources.append(path)
        recorded, reading = _file_times(context.get_seeker(), path)
        for key, value, number in rows:
            data_list.append((_sec_to_utc(recorded), reading, relative, key, value, number))
    return data_headers, data_list, '\n'.join(sources)
