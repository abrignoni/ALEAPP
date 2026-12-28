__artifacts_v2__ = {
    "get_bluetoothConnections": {
        "name": "Bluetooth Connections",
        "description": "Sections of bt_config.conf that are named by a MAC address: the Timestamp key "
                       "read as Unix seconds, Name, the MAC address and LinkKey. A section is not by "
                       "itself proof of a connection. If the sibling bt_config.conf is missing or unreadable, "
                       "the report lists the backup's MAC-address sections with that status. Otherwise a backup row identifies a "
                       "device absent from that file or a LinkKey that differs from its first section for that device.",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex, @G33KF, Claude",
        "creation_date": "2021-06-23",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Reads every bt_config.conf the path matches; the report's located at line lists each "
                 "file read, and rows are not marked with their file. The nine registered zip images "
                 "checked on 2026-10-04 (anne_a15, galaxys10_a10, hc_pixel8pro_a16, kevin_pocox7_a15, "
                 "pixel7a_a14, samsunga53_a14, samsungs20_a13, sharon_a14, russell_pixel6a_a13) each "
                 "hold one such file. "
                 "Device Record Time (Timestamp key): in AOSP the key is written as time(NULL), Unix seconds, by "
                 "btif_storage_set_remote_device_property "
                 "(https://android.googlesource.com/platform/system/bt/+/"
                 "0f203f6d1e89e93686944d8589e869a4c2c129a0/btif/src/btif_storage.cc#202), which "
                 "btif_storage_add_remote_device calls each time it saves a device (same file, lines "
                 "793 to 799). At android-10.0.0_r1, android-13.0.0_r1 and android-14.0.0_r1 the one "
                 "call of btif_storage_add_remote_device in btif_dm.cc is in the device discovery "
                 "result handler (other files were not searched for callers) "
                 "(https://android.googlesource.com/platform/system/bt/+/"
                 "0f203f6d1e89e93686944d8589e869a4c2c129a0/btif/src/btif_dm.cc#1348), so that call "
                 "rewrites the value each time a discovery result for the address is saved. No "
                 "source read ties the key to a first connection or to a pairing. Vendor Bluetooth stacks were not "
                 "read, so what the key records on a Samsung or Xiaomi build is not established. A "
                 "section with no Timestamp key gives a blank Device Record Time (Timestamp key): 6 of the 17 sections on "
                 "those images have none. An unreadable timestamp is also left blank.\n"
                 "bt_config.bak: on Android 13 and 14 the stack's StorageModule::SaveImmediately "
                 "renames bt_config.conf to bt_config.bak, writes bt_config.conf from the "
                 "in-memory config and then writes bt_config.bak from the same config "
                 "(https://android.googlesource.com/platform/packages/modules/Bluetooth/+/"
                 "refs/tags/android-14.0.0_r1/system/gd/storage/storage_module.cc, the same at "
                 "android-13.0.0_r1), so after a completed save the two hold the same devices. "
                 "Older stacks were not read. Each backup section is compared with the first section "
                 "for that device in the sibling bt_config.conf. Backup Comparison identifies a missing "
                 "device or a different LinkKey. Matching keys give no backup row. The column is blank "
                 "for current config rows. A backup with no bt_config.conf "
                 "in its folder, or whose bt_config.conf cannot be read, gives each of its devices "
                 "with that status. Which of two differing files was written last is not "
                 "established by the files. Only the MAC-named sections are compared, so a "
                 "difference in the Adapter section gives no row. A section header repeated in a file is a "
                 "section of its own. A bt_config.bak is listed among the "
                 "source files only when it gave rows.",
        "paths": ('*/bt_config.conf', '*/bt_config.bak'),
        "output_types": "standard",
        "artifact_icon": "bluetooth",
        "sample_data": {
            "anne_a15": "Android 15 | 2 rows",
            "galaxys10_a10": "Android 10 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 4 rows",
            "pixel7a_a14": "Android 14 | 4 rows",
            "samsunga53_a14": "Android 14 | 1 row",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 1 row",
            "russell_pixel6a_a13": "Android 13 | 4 rows",
            "userb2_a13": "Android 13 | 1 row",
        },
    },
    "get_bluetoothAdapter": {
        "name": "Bluetooth Adapter Information",
        "description": "Each key and value line that comes before the first MAC address section of bt_config.conf, whichever section it is in.",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2021-06-23",
        "last_update_date": "2026-10-04",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Reads every bt_config.conf the path matches; the report's located at line lists each "
                 "file read, and rows are not marked with their file. The nine registered zip images "
                 "checked on 2026-10-04 each hold one such file.",
        "paths": ('*/bt_config.conf',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "bluetooth",
        "sample_data": {
            "anne_a15": "Android 15 | 14 rows",
            "galaxys10_a10": "Android 10 | 14 rows",
            "hc_pixel8pro_a16": "Android 16 | 9 rows",
            "kevin_pocox7_a15": "Android 15 | 11 rows",
            "pixel7a_a14": "Android 14 | 10 rows",
            "samsunga53_a14": "Android 14 | 14 rows",
            "samsungs20_a13": "Android 13 | 14 rows",
            "sharon_a14": "Android 14 | 14 rows",
            "russell_pixel6a_a13": "Android 13 | 10 rows",
            "userb2_a13": "Android 13 | 10 rows",
        },
    }
}

import os
import re

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc
from scripts.artifacts.storagePathViews import unique_files

MAC_RE = re.compile(r'(\[[0-9a-f]{2}(?::[0-9a-f]{2}){5}\])', re.IGNORECASE)


@artifact_processor
def get_bluetoothConnections(context):
    data_list = []
    source_paths = []

    backups = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        if os.path.basename(file_found) == 'bt_config.bak':
            backups.append(file_found)
            continue
        try:
            sections = device_sections(file_found)
        except OSError as ex:
            logfunc(f'Bluetooth Connections: could not read {file_found}: {type(ex).__name__}')
            continue
        source_paths.append(file_found)
        for mac, keys in sections:
            data_list.append(_row(mac, keys, ''))

    for backup in backups:
        rows = backup_rows(backup)
        if rows:
            source_paths.append(backup)
            data_list.extend(rows)

    data_headers = (('Device Record Time (Timestamp key)', 'datetime'), 'Device Name', 'MAC Address', 'Link Key',
                    'Backup Comparison')
    return data_headers, data_list, '\n'.join(source_paths)


def device_sections(path):
    """[(MAC address, {key: value})] of the MAC-named sections of a bt_config file, one entry per section
    header, so a repeated section stays a section of its own. A line is split at its first '=', so a key
    written with an empty value is kept."""
    sections = []
    in_device = False
    with open(path, 'r', encoding='utf-8', errors='surrogateescape') as f:
        for line in f:
            line = line.strip()
            if line.startswith('['):
                in_device = bool(MAC_RE.fullmatch(line))
                if in_device:
                    sections.append((line[1:-1].upper(), {}))
            elif in_device and '=' in line:
                key, value = line.split('=', 1)
                sections[-1][1][key.strip()] = value.strip()
    return sections


def _row(mac, keys, comparison):
    timestamp = keys.get('Timestamp')
    try:
        when = convert_unix_ts_to_utc(int(timestamp)) if timestamp else ''
    except (ValueError, OverflowError):
        when = ''
    name = keys.get('Name', '').encode('utf-8', 'surrogateescape').decode('utf-8', 'replace')
    link_key = keys.get('LinkKey', '')
    try:
        link_key.encode('utf-8')
    except UnicodeEncodeError:
        link_key = 'Undecodable LinkKey'
    return (when, name, mac, link_key, comparison)


def backup_rows(backup):
    """The devices of bt_config.bak that the bt_config.conf in its folder lacks or holds with
    another LinkKey; every device, with the reason, when that bt_config.conf is absent or
    unreadable."""
    try:
        old = device_sections(backup)
    except OSError as ex:
        logfunc(f'Bluetooth Connections: could not read {backup}: {type(ex).__name__}')
        return []
    current_path = os.path.join(os.path.dirname(backup), 'bt_config.conf')
    current = None
    missing = 'bt_config.bak; no bt_config.conf in its folder'
    if os.path.isfile(current_path):
        try:
            current = device_sections(current_path)
        except OSError as ex:
            logfunc(f'Bluetooth Connections: could not read {current_path}: {type(ex).__name__}')
            missing = 'bt_config.bak; its bt_config.conf could not be read'
    rows = []
    by_mac = {}
    for mac, keys in current or ():
        by_mac.setdefault(mac, keys)  # the first section of each device
    for mac, keys in old:
        if current is None:
            comparison = missing
        elif mac not in by_mac:
            comparison = 'bt_config.bak only'
        elif keys.get('LinkKey') == by_mac[mac].get('LinkKey'):
            continue  # bt_config.conf holds the same LinkKey (or none, in both)
        else:
            comparison = 'bt_config.bak; LinkKey differs from the first section for this device in bt_config.conf'
        rows.append(_row(mac, keys, comparison))
    return rows


@artifact_processor
def get_bluetoothAdapter(context):
    data_list = []
    source_paths = []

    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        source_paths.append(file_found)

        with open(file_found, "r", encoding='utf-8', errors='replace') as f:
            for line in f:
                if re.findall(MAC_RE, line):
                    break  # adapter info is the block before the first device
                if ' = ' in line:
                    splits = line.split(' = ')
                    data_list.append((splits[0], splits[1].strip()))

    data_headers = ('Key', 'Value')
    return data_headers, data_list, '\n'.join(source_paths)
