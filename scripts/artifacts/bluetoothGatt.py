__artifacts_v2__ = {
    "bluetoothGatt": {
        "name": "Bluetooth GATT Databases",
        "description": "One row per distinct GATT database the Bluetooth stack kept for remote devices: the device "
                       "addresses and database hash named by the files, the services it lists and its counts",
        "author": "@G33KF, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "AOSP android-14.0.0_r1 packages/modules/Bluetooth, system/bta/gatt/bta_gattc_db_storage.cc "
                 "(https://android.googlesource.com/platform/packages/modules/Bluetooth/+/refs/tags/"
                 "android-14.0.0_r1/system/bta/gatt/bta_gattc_db_storage.cc): bta_gattc_cache_write saves a "
                 "remote device's database as /data/misc/bluetooth/gatt_hash_<database hash>, then links "
                 "gatt_cache_<address> to it as a hard link; a cache reset removes only the address link. Each "
                 "time a hash file is written, hash files that no address file links to are deleted when "
                 "their modification time is more than 604800 seconds (7 days) old, and when there are more "
                 "than 30 hash files the unlinked one with the oldest modification time is deleted. On "
                 "Android 12 and earlier only gatt_cache_<address> is written. So the files of one folder "
                 "holding the same bytes are one database: one row each, with every address and hash naming "
                 "them. The address is the 12 hex digits after gatt_cache_ in the file name, shown in upper "
                 "case with colons added. The function's comment tells the caller to make sure the device "
                 "is bonded first. In bta_gattc_cache.cc of the same tag the address link is made only for "
                 "a bonded device, while with robust caching enabled the hash file is written for any "
                 "device. So a row with no address is a hash file with no gatt_cache file of the same bytes "
                 "beside it. In the source that can follow a cache reset, the address being linked to a "
                 "newer database of the same device, or robust caching being enabled with a device that was "
                 "not bonded. "
                 "The row does not say which. "
                 "Layout (bta_gattc_store_db in the same file, and StoredAttribute in database.h of the same "
                 "tag): uint16 version 6, uint16 count, then count records of 38 bytes (the size database.h "
                 "names kSizeOnDisk at android-16.0.0_r1) (uint16 handle, 16-byte big-endian type UUID, then the service, included service "
                 "or characteristic fields, or for a descriptor a uint16 extended properties value). Services lists the 0x2800 and 0x2801 records in file order; a "
                 "16-bit UUID is named from the Bluetooth SIG Assigned Numbers service_uuids.yaml (commit "
                 "785389415fdf, https://bitbucket.org/bluetooth-SIG/public/src/"
                 "785389415fdf85b76d7f239cf9e9a41ab6e3ea24/assigned_numbers/uuids/service_uuids.yaml); "
                 "a 16-bit UUID that is not in that file at that commit (for example a company UUID from "
                 "member_uuids.yaml) is shown as its number with no name, and 32-bit and 128-bit UUIDs are "
                 "shown in full with no name. "
                 "Only version 6 is decoded: in AOSP that is Android 12 to 17 at the release tags checked, while Android 10 and 11 write "
                 "version 5 and Android 9 version 4, so a file from those versions gives a row marked not "
                 "decoded. A file shorter than 4 bytes, another version, or a size that disagrees with the "
                 "count is reported in Decoded, "
                 "and Services and the counts are blank. Only files directly in a misc/bluetooth folder and "
                 "named exactly gatt_cache_ with 12 hex digits or gatt_hash_ with 32 are read, so a .bak or "
                 "temporary copy is not. The files hold no time. File Modified is the latest modification "
                 "time the input records in UTC for the files of the row. On a folder input it is the "
                 "modification time of the file as it sits in that folder, which is the copy's time and may "
                 "not be the device's. File Modified (no zone, as "
                 "stored) is filled only from files for which the input records no UTC time, with the "
                 "latest reading that has no zone, so on a row with several files the two columns can come "
                 "from different files. The no zone column was blank on every row of the sample runs.",
        "paths": ('*/misc/bluetooth/gatt_cache_*', '*/misc/bluetooth/gatt_hash_*'),
        "output_types": "standard",
        "artifact_icon": "bluetooth",
        "sample_data": {
            "pixel3_a12": "Android 12 | 1 row",
            "userb2_a13": "Android 13 | 3 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "pixel7a_a14": "Android 14 | 2 rows",
        }
    }
}

import datetime
import os
import re
import struct
import uuid
from collections import defaultdict

from scripts.ilapfuncs import artifact_processor, logfunc

# Bluetooth SIG Assigned Numbers, assigned_numbers/uuids/service_uuids.yaml at commit 785389415fdf
SERVICE_NAMES = {
    0x1800: 'GAP', 0x1801: 'GATT', 0x1802: 'Immediate Alert', 0x1803: 'Link Loss', 0x1804: 'Tx Power',
    0x1805: 'Current Time', 0x1806: 'Reference Time Update', 0x1807: 'Next DST Change', 0x1808: 'Glucose',
    0x1809: 'Health Thermometer', 0x180A: 'Device Information', 0x180D: 'Heart Rate', 0x180E: 'Phone Alert Status',
    0x180F: 'Battery', 0x1810: 'Blood Pressure', 0x1811: 'Alert Notification', 0x1812: 'Human Interface Device',
    0x1813: 'Scan Parameters', 0x1814: 'Running Speed and Cadence', 0x1815: 'Automation IO',
    0x1816: 'Cycling Speed and Cadence', 0x1818: 'Cycling Power', 0x1819: 'Location and Navigation',
    0x181A: 'Environmental Sensing', 0x181B: 'Body Composition', 0x181C: 'User Data', 0x181D: 'Weight Scale',
    0x181E: 'Bond Management', 0x181F: 'Continuous Glucose Monitoring', 0x1820: 'Internet Protocol Support',
    0x1821: 'Indoor Positioning', 0x1822: 'Pulse Oximeter', 0x1823: 'HTTP Proxy', 0x1824: 'Transport Discovery',
    0x1825: 'Object Transfer', 0x1826: 'Fitness Machine', 0x1827: 'Mesh Provisioning', 0x1828: 'Mesh Proxy',
    0x1829: 'Reconnection Configuration', 0x183A: 'Insulin Delivery', 0x183B: 'Binary Sensor',
    0x183C: 'Emergency Configuration', 0x183D: 'Authorization Control', 0x183E: 'Physical Activity Monitor',
    0x183F: 'Elapsed Time', 0x1840: 'Generic Health Sensor', 0x1843: 'Audio Input Control', 0x1844: 'Volume Control',
    0x1845: 'Volume Offset Control', 0x1846: 'Coordinated Set Identification', 0x1847: 'Device Time',
    0x1848: 'Media Control', 0x1849: 'Generic Media Control', 0x184A: 'Constant Tone Extension',
    0x184B: 'Telephone Bearer', 0x184C: 'Generic Telephone Bearer', 0x184D: 'Microphone Control',
    0x184E: 'Audio Stream Control', 0x184F: 'Broadcast Audio Scan', 0x1850: 'Published Audio Capabilities',
    0x1851: 'Basic Audio Announcement', 0x1852: 'Broadcast Audio Announcement', 0x1853: 'Common Audio',
    0x1854: 'Hearing Access', 0x1855: 'Telephony and Media Audio', 0x1856: 'Public Broadcast Announcement',
    0x1857: 'Electronic Shelf Label', 0x1858: 'Gaming Audio', 0x1859: 'Mesh Proxy Solicitation',
    0x185A: 'Industrial Measurement Device', 0x185B: 'Ranging', 0x185C: 'HID ISO', 0x185D: 'Cookware',
    0x185E: 'Voice Assistant', 0x185F: 'Generic Voice Assistant', 0x1860: 'Tire Pressure Monitoring System',
}
_BASE = uuid.UUID(int=0x1000_8000_0080_5F9B_34FB).bytes[4:]  # Bluetooth base UUID without its first 4 bytes
_RECORD = 38
_CACHE, _HASH = 'gatt_cache_', 'gatt_hash_'
_NAME = re.compile(r'(gatt_cache_[0-9a-fA-F]{12}|gatt_hash_[0-9a-fA-F]{32})')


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
    """(UTC seconds, reading with no zone) the input records for a staged file."""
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


def _uuid_text(raw):
    if raw[4:] == _BASE and raw[:2] == b'\0\0':
        value = int.from_bytes(raw[2:4], 'big')
        name = SERVICE_NAMES.get(value)
        return f'0x{value:04X}' + (f' {name}' if name else '')
    return str(uuid.UUID(bytes=raw))


def decode(data):
    """(services, characteristic count, attribute count, problem) of a gatt_cache or gatt_hash file."""
    if len(data) < 4:
        return [], '', '', f'not decoded: {len(data)} bytes, no header'
    version, count = struct.unpack_from('<HH', data)
    if version != 6:
        return [], '', '', f'not decoded: version {version}'
    if len(data) != 4 + count * _RECORD:
        return [], '', '', f'not decoded: count {count} needs {4 + count * _RECORD} bytes, the file has {len(data)}'
    services, characteristics = [], 0
    for offset in range(4, len(data), _RECORD):
        kind = data[offset + 2:offset + 18]
        if kind[4:] != _BASE or kind[:2] != b'\0\0':
            continue
        kind = int.from_bytes(kind[2:4], 'big')
        if kind in (0x2800, 0x2801):
            services.append(_uuid_text(data[offset + 18:offset + 34]))
        elif kind == 0x2803:
            characteristics += 1
    return services, characteristics, count, 'yes'


def _address(name):
    """aa:bb:cc:dd:ee:ff from the 12 hex digits after gatt_cache_, else the name as it is."""
    try:
        int(name, 16)
    except ValueError:
        return name
    return ':'.join(name[i:i + 2] for i in range(0, 12, 2)).upper() if len(name) == 12 else name


@artifact_processor
def bluetoothGatt(context):
    seeker = context.get_seeker()
    databases = defaultdict(lambda: {'addresses': [], 'hashes': [], 'times': []})
    sources = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        base = os.path.basename(file_found)
        folder = os.path.dirname(file_found).replace('\\', '/')
        if not _NAME.fullmatch(base) or not folder.endswith('/misc/bluetooth') or not os.path.isfile(file_found):
            continue
        try:
            with open(file_found, 'rb') as handle:
                data = handle.read()
        except OSError as ex:
            logfunc(f'Bluetooth GATT Databases: {context.get_relative_path(file_found)} not read: '
                    f'{type(ex).__name__}')
            continue
        sources.append(file_found)
        entry = databases[(folder, data)]
        if base.startswith(_CACHE):
            entry['addresses'].append(_address(base[len(_CACHE):]))
        else:
            entry['hashes'].append(base[len(_HASH):])
        entry['times'].append(_file_times(seeker, file_found))

    data_list = []
    for (_folder, data), entry in databases.items():
        recorded = [seconds for seconds, _ in entry['times'] if seconds]
        readings = [reading for _, reading in entry['times'] if reading]
        services, characteristics, count, decoded = decode(data)
        data_list.append((_sec_to_utc(max(recorded)) if recorded else '',
                          max(readings) if readings else '',
                          ', '.join(sorted(entry['addresses'])), ', '.join(sorted(entry['hashes'])),
                          '; '.join(services), len(services) if decoded == 'yes' else '',
                          characteristics, count, decoded))

    data_headers = (('File Modified', 'datetime'), 'File Modified (no zone, as stored)',
                    'Remote Device Addresses (from file names)', 'Database Hash (from file name)', 'Services',
                    'Service Count', 'Characteristic Count', 'Attribute Count', 'Decoded')
    return data_headers, data_list, '\n'.join(sources)
