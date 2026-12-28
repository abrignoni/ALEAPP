"""Records Android keeps of the storage volumes it has seen, from data/system/storage.xml."""

__artifacts_v2__ = {
    "android_storage_volume_records": {
        "name": "Storage Volume Records",
        "description": "Storage volumes that Android recorded in data/system/storage.xml, such as a memory card, "
                       "one row per volume record, with the time the record was created and the time of the "
                       "volume's latest recorded state change.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Device Information",
        "notes": "One row per volume element of storage.xml, read as Android binary XML (ABX) or plain XML. "
                 "Meanings are from the Android source at android-16.0.0_r1 (frameworks/base commit "
                 "99b01a65cc4c104933788b3143285ab6bae65827, StorageManagerService.java, and system/vold commit "
                 "11760521a2e86389c56620ec50e780e8b17e40ca); a phone maker can change this code.\n"
                 "Volume UUID (as stored) is the identifier read from the file system (vold Utils.cpp lines 628 "
                 "to 660). For FAT and exFAT it is the volume serial number as eight hexadecimal digits with a "
                 "dash (Android's copy of e2fsprogs, platform/external/e2fsprogs commit "
                 "8df6ce75f219bbc78f0a7fe546615cac3080c814, lib/blkid/probe.c lines 627 and 1530). To compare a "
                 "loose card, read its volume serial number. The serial is stored in the file system's boot "
                 "sector, not in the card hardware. A new format can write a different one and a full copy of "
                 "the card carries it. Android keeps one record per serial, so a card and its copy share a "
                 "record.\n"
                 "Record Created is the phone's clock when the current record was made. If an earlier record of "
                 "the same volume was removed, it is later than the first use. Last Seen is the phone's clock at "
                 "the latest state change of the volume (StorageManagerService.java lines 1795 to 1816), which "
                 "can be a mount, an unmount or a removal, so for a card still in the phone it is not the time "
                 "of the extraction. The file holds no list of the times in between, and the times are only as "
                 "right as the phone's clock was. They are shown to the whole second; the file stores "
                 "milliseconds. A time is blank when the attribute is absent or 0. The android-6.0.1_r1 source "
                 "(MountService.java) has no lastSeenMillis.\n"
                 "Volume Type: Public is shared storage on a public partition such as FAT, and Private is "
                 "storage on an encrypted partition whose keys are tied to this phone (IVold.aidl lines 181 and "
                 "182, PublicVolume.h and PrivateVolume.h in vold). Any other type is reported as the stored "
                 "number. For a Private volume, vold names the key file data/misc/vold/expand_<GUID>.key, with "
                 "the GUID as lowercase hexadecimal without dashes (Utils.cpp lines 977 to 983 and 1155, "
                 "Disk.cpp lines 189 to 198). The stored Partition GUID may be written differently, and this "
                 "artifact does not look for that file. Nickname is the disk description set by Android for a "
                 "Private volume, or a name set later.\n"
                 "Forgetting a volume, forgetting all volumes, or Android's format call for a volume removes its "
                 "record (StorageManagerService.java lines 2494, 2633 and 2665); other ways of formatting were "
                 "not traced. A volume with no file system identifier gets no record (line 1797). So a missing "
                 "record does not show that a card was never used. A record does not say whether the volume was "
                 "a memory card or a USB drive, who inserted it or what was on it.\n"
                 "Not reported: the user flags, the last trim and last benchmark times, the primary storage UUID "
                 "and the file version.\n"
                 "Known data (samsung_a166u_a16_known_20261117): a FAT microSD card was inserted, unmounted and "
                 "removed once. The times were taken from the phone's own logs. Record Created is 9 seconds "
                 "after the logged insertion and Last Seen is within the same second as the logged removal. "
                 "Nickname and Partition GUID held no value there. Private volumes, an unknown type, several "
                 "records in one file and plain XML were tested on constructed files only "
                 "(admin/test/scripts/test_storage_volume_records.py). No USB volume was tested.",
        "paths": ('*/system/storage.xml',),
        "output_types": "standard",
        "artifact_icon": "hard-drive",
        "sample_data": {
            "samsung_a166u_a16_known_20261117": "Android 16 | 1 row",
            "adams_ss135dl_a13": "Android 13 | no storage.xml in the image | 0 rows",
            "anne_a15": "Android 15 | no storage.xml in the image | 0 rows",
            "cookbook_a11": "Android 11 | no storage.xml in the image | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | no storage.xml in the image | 0 rows",
            "emu_a15_oss_v1": "Android 15 | no storage.xml in the image | 0 rows",
            "falken_a326u_a13": "Android 13 | no storage.xml in the image | 0 rows",
            "galaxys10_a10": "Android 10 | no storage.xml in the image | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | no storage.xml in the image | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | no storage.xml in the image | 0 rows",
            "hickman_a13": "Android 13 | no storage.xml in the image | 0 rows",
            "kevin_pocox7_a15": "Android 15 | no storage.xml in the image | 0 rows",
            "pixel3_a11": "Android 11 | no storage.xml in the image | 0 rows",
            "pixel3_a12": "Android 12 | no storage.xml in the image | 0 rows",
            "pixel7a_a14": "Android 14 | no storage.xml in the image | 0 rows",
            "russell_a14": "Android 14 | no storage.xml in the image | 0 rows",
            "russell_pixel6a_a13": "Android 13 | no storage.xml in the image | 0 rows",
            "s20fe_a13": "Android 13 | no storage.xml in the image | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | no storage.xml in the image | 0 rows",
            "samsunga53_a14": "Android 14 | no storage.xml in the image | 0 rows",
            "samsungs20_a13": "Android 13 | no storage.xml in the image | 0 rows",
            "sharon_a13": "Android 13 | no storage.xml in the image | 0 rows",
            "sharon_a14": "Android 14 | no storage.xml in the image | 0 rows",
            "userb2_a13": "Android 13 | no storage.xml in the image | 0 rows",
        },
    },
}

import xml.etree.ElementTree as ET

from scripts.ilapfuncs import abxread, artifact_processor, checkabx, convert_unix_ts_to_utc, logfunc

VOLUME_TYPES = {'0': 'Public', '1': 'Private'}


def _time(value):
    """UTC time of stored Unix milliseconds. Divided here because the helper guesses the unit from the size."""
    return convert_unix_ts_to_utc(int(value) // 1000) if value and int(value) > 0 else ''


@artifact_processor
def android_storage_volume_records(context):
    data_headers = (
        ('Record Created', 'datetime'),
        ('Last Seen', 'datetime'),
        'Volume UUID (as stored)',
        'Volume Type',
        'Nickname',
        'Partition GUID',
    )
    data_list = []
    sources = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        try:
            root = (abxread(file_found, False) if checkabx(file_found) else ET.parse(file_found)).getroot()
        except Exception as error:  # pylint: disable=broad-except
            logfunc(f'Storage Volume Records: could not read {context.get_relative_path(file_found)}: {error}')
            continue
        if root.tag != 'volumes':
            continue
        sources.append(file_found)
        for volume in root.findall('volume'):
            volume_type = volume.get('type', '')
            data_list.append((
                _time(volume.get('createdMillis')),
                _time(volume.get('lastSeenMillis')),
                volume.get('fsUuid', ''),
                VOLUME_TYPES.get(volume_type, volume_type),
                volume.get('nickname', ''),
                volume.get('partGuid', ''),
            ))
    return data_headers, data_list, '\n'.join(sources)
