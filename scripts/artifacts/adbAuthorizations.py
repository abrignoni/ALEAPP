__artifacts_v2__ = {
    "adb_authorizations": {
        "name": "ADB Authorizations",
        "description": "Public keys the device accepted for Android Debug Bridge access, with the "
                       "comment stored beside each key where one was written and the "
                       "last connection time the platform stored for each key.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-03",
        "last_update_date": "2026-12-01",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "Read from the adb_temp_keys.xml the platform keeps in its adb folder, which may "
                 "be ABX binary XML or plain XML; the format is detected per file. One row per "
                 "adbKey element. Last Connection is the lastConnection attribute in Unix "
                 "milliseconds. The platform also updates this time when a key disconnects, when "
                 "debugging stops and while a key stays connected, and sets it to the current "
                 "time when it first adds a key that was already in adb_keys (AdbDebuggingManager"
                 ".java at tag android-14.0.0_r1, lines 874, 919, 997 to 998, 1023 to 1024, 1045, "
                 "1442 and 2057).\nThe key attribute holds the host's public key followed, where "
                 "the host's adb wrote one, by whitespace and a user@hostname comment. The "
                 "platform itself splits the value on whitespace and shows only the second token "
                 "as the name of the paired computer. Key Comment reports everything after the first "
                 "token, with the whitespace around it removed, so a comment of more than one token is shown whole "
                 "where the platform would show its first token. On the 15 keys of the images "
                 "listed in sample_data, 12 carried a comment, each a single token, two of them "
                 "with an empty user part; a comment of more than one token was not present on "
                 "any of them. ADB Public Key is the first "
                 "token. A row means the device stored an authorization for the host holding the "
                 "matching private key; the key identifies the key pair that computer's adb used. "
                 "The platform's own comment on this file says adbd reads only adb_keys for "
                 "authorization and keeps adb_temp_keys.xml to remove unused keys and to manage "
                 "authorized wireless debugging access points, so a device may also carry "
                 "data/misc/adb/adb_keys, a plain text list without timestamps, which this "
                 "artifact does not read. Reference: Android Open Source Project, "
                 "AdbDebuggingManager.java at tag android-14.0.0_r1, "
                 "frameworks/base/services/core/java/com/android/server/adb, class comment (lines "
                 "113 to 126) and AdbKeyStore.getPairedDevices (lines 1879 to 1895). The path "
                 "pattern is not anchored on a data/ prefix, because a "
                 "raw userdata partition image carries the same folder without one.",
        "paths": ('*/misc/adb/adb_temp_keys.xml',),
        "output_types": "standard",
        "artifact_icon": "plug-connected",
        "sample_data": {
            "adams_ss134dl_a03s_logical": "0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 1 row",
            "df020_mavic_pro_android": "0 rows",
            "emu_a15_oss_v1": "Android 15 | 1 row",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hc_pixel8pro_a17_ail": "Android 17 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 2 rows",
            "pixel7a_a14": "Android 14 | 1 row",
            "russell_a14": "Android 14 | 1 row",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 1 row",
            "samsunga53_a14": "Android 14 | 1 row",
            "samsungs20_a13": "Android 13 | 1 row",
            "sharon_a13": "Android 13 | 1 row",
            "sharon_a14": "Android 14 | 1 row",
            "userb2_a13": "Android 13 | 1 row",
        },
    },
}

import os
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import abxread, artifact_processor, checkabx, convert_unix_ts_to_utc, logfunc


def _root(path):
    if checkabx(path):
        return abxread(path, False).getroot()
    return ET.parse(path).getroot()


def _ms(value):
    try:
        number = int(str(value).strip())
    except (TypeError, ValueError):
        return ''
    if number <= 0:
        return ''
    return convert_unix_ts_to_utc(number)


@artifact_processor
def adb_authorizations(context):
    data_headers = (
        ('Last Connection', 'datetime'),
        'Key Comment',
        'ADB Public Key',
    )
    data_list = []
    sources = []

    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.isdir(file_found) or os.path.basename(file_found) != 'adb_temp_keys.xml':
            continue
        try:
            root = _root(file_found)
        except Exception as error:  # pylint: disable=broad-except
            logfunc(f'ADB Authorizations: could not read {os.path.basename(file_found)}: {error}')
            continue
        rows = 0
        for key in root.iter('adbKey'):
            # The attribute is the public key followed, where the host wrote one, by a
            # user@hostname comment. AOSP AdbDebuggingManager.getPairedDevices splits on whitespace
            # and shows only the second token; the comment is reported here whole, as stored.
            parts = (key.get('key') or '').split(None, 1)
            data_list.append((
                _ms(key.get('lastConnection')),
                parts[1].rstrip() if len(parts) > 1 else '',
                parts[0] if parts else '',
            ))
            rows += 1
        if rows:
            sources.append(file_found)

    return data_headers, data_list, '\n'.join(sources)
