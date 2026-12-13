__artifacts_v2__ = {
    "samsungWifiAccessPoints": {
        "name": "Samsung Wi-Fi - Access Points Used",
        "description": "Access points (BSSIDs) a Samsung device recorded for the Wi-Fi networks it connected "
                       "to, with the time each was last updated and added where the file still keeps them.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "Read from data/misc/wifi/qtables.json, which Samsung's Wi-Fi service keeps to decide when to "
                 "switch between Wi-Fi and mobile data. One row per access point recorded under a network. An "
                 "entry with times that no network names would get a row with a blank SSID; no test image has "
                 "one.\n"
                 "The meanings come from Samsung's own Wi-Fi service, decompiled with jadx 1.5.6 from three "
                 "builds: G973FXXS9DTK9 (Android 10, wifi-service.jar), G781USQSJHXJ1 (Android 13, "
                 "semwifi-service.jar) and G991BXXU9FWK3 (Android 14, semwifi-service.jar). The classes are "
                 "QTableContainer and IWCMonitor in the Android 10 build, SemQTableContainer and SemIWCMonitor "
                 "in the Android 13 and 14 builds. Android 11, 15 and 16 builds were not read.\n"
                 "An access point is recorded when the device connects to it, so a row is a connection and not "
                 "a network that was only in range. BSSID is the access point's hardware address, which can be "
                 "compared with one collected at a place.\n"
                 "First Added: for List Candidate, when the access point was first added. For Core and "
                 "Probation, when it was moved to that list, so it was connected to earlier. An entry can be "
                 "dropped and added again, so it is not proof of the first connection ever.\n"
                 "Last Accessed: the last time the service updated the entry. That happens on connecting and "
                 "disconnecting, and on other events such as Wi-Fi or mobile data being turned off, a manual "
                 "switch or reconnect, or a change of the switch to mobile data setting. With no Wi-Fi "
                 "connected, several of these update the access point the device was on before, so the time "
                 "can be later than the device was near it.\n"
                 "Both times and List are blank where the file names the access point but holds no entry for "
                 "it. One cause: the service drops candidates added more than 60 days ago with little "
                 "activity, and keeps about 100 candidates. Other causes exist in the code, and an entry may "
                 "never have been made. Those rows still show the access point was used, and are listed last. "
                 "On sharon_a14 Last Accessed is blank on 98 of 132 rows.\n"
                 "Times belong to the access point. One listed under two networks gives two rows with the same "
                 "times (2 access points on s20fe_a13).\n"
                 "In the Android 13 and 14 code, removing a network with Wi-Fi on removes its access points "
                 "too. A network missing here was not necessarily unused.\n"
                 "SSID and Security are the two parts of the stored network key. The security part can differ "
                 "from WifiConfigStore.xml: 1 key on sharon_a13 and 2 on sharon_a14 end in SAE where that file "
                 "has the same network name under WPA_PSK.\n"
                 "Compared with the service's own log (log/wifi/iwc/iwc_dump.txt) on 6 images: every Candidate "
                 "entry added within the log's span (26 of 26) matched a connection to an access point with "
                 "the same last two address bytes within 2 seconds, and 26 of 29 Last Accessed times matched "
                 "an event for it. On the Android 13 and 14 images the log hides the other four bytes.\n"
                 "Not reported: the activity score and the learning tables (qTableList), which hold the "
                 "switching model's internal values. No qtables.json was found on the two Android 16 Samsung "
                 "images, which are two captures of one phone model.",
        "paths": ('*/misc/wifi/qtables.json',),
        "output_types": "standard",
        "artifact_icon": "wifi",
        "sample_data": {
            "anne_a15": "Android 15 | 94 rows",
            "cookbook_a11": "Android 11 | 1 row",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "emu_a15_oss2_v3": "Android 15 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 7 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 11 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 2 rows",
            "samsungs20_a13": "Android 13 | 2 rows",
            "sharon_a13": "Android 13 | 37 rows",
            "sharon_a14": "Android 14 | 132 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "samsungWifiNetworksLeft": {
        "name": "Samsung Wi-Fi - Networks Left",
        "description": "Times a Samsung device disconnected from a Wi-Fi network or moved to another access "
                       "point of it, the latest one kept for each radio frequency of the network.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "Read from data/misc/wifi/RCL.json, where Samsung's Wi-Fi service keeps radio frequencies per "
                 "network and gives the most used ones to the radio driver to scan when moving between access "
                 "points. One row per network and frequency that has a time. A network whose last update time "
                 "matches no frequency would get one more row with a blank frequency; no test image has one.\n"
                 "The meanings come from Samsung's own Wi-Fi service, decompiled with jadx 1.5.6 from three "
                 "builds: G973FXXS9DTK9 (Android 10, wifi-service.jar), G781USQSJHXJ1 (Android 13, "
                 "semwifi-service.jar) and G991BXXU9FWK3 (Android 14, semwifi-service.jar). The classes are "
                 "WifiRoamingAssistant and RoamingChannelList in the Android 10 build, SemRoamingAssistant and "
                 "SemRoamingChannelList in the Android 13 and 14 builds. Android 11, 15 and 16 builds were not "
                 "read.\n"
                 "Last Left: the last time the device disconnected from an access point of that network on "
                 "that frequency, or moved from it to another access point of the same network. The latest row "
                 "of a network is the last time either happened on it. It does not say when the connection "
                 "began, and a later connection still open is not shown.\n"
                 "In the Android 13 and 14 code a network is added only once the device moves between access "
                 "points on it, networks whose name contains one of 11 listed strings (mostly carrier hotspot "
                 "names) are skipped, at most 16 networks are kept, and a removed network is deleted. A "
                 "network missing here was not necessarily unused.\n"
                 "SSID and Security are the two parts of the stored network key.\n"
                 "Compared with the service's own log (log/wifi/iwc/iwc_dump.txt) on the 3 images with times "
                 "inside the log's span: 15 of 18 times were within 2 seconds of a connection, disconnection "
                 "or Wi-Fi off event in the log. The match is by time only.\n"
                 "Not reported: frequencies with no time, which the radio driver reported, and the counts per "
                 "frequency, kept in eight slots of 3 hours of connected time.",
        "paths": ('*/misc/wifi/RCL.json',),
        "output_types": "standard",
        "artifact_icon": "wifi-off",
        "sample_data": {
            "anne_a15": "Android 15 | 44 rows",
            "cookbook_a11": "Android 11 | 1 row",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "emu_a15_oss2_v3": "Android 15 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 6 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 2 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 3 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 12 rows",
            "sharon_a14": "Android 14 | 14 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
}

import json
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, logfunc

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_LISTS = (('candidateApList', 'Candidate'), ('coreApList', 'Core'), ('probationApList', 'Probation'))


def _load(context, name, label):
    '''(staged path, parsed object) of each readable file called name.'''
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if not file_found.endswith(name):
            continue
        try:
            with open(file_found, 'r', encoding='utf-8') as handle:
                content = json.load(handle)
        except (OSError, ValueError) as error:
            logfunc(f'{label}: could not read {context.get_relative_path(file_found)} '
                    f'({type(error).__name__})')
            continue
        if isinstance(content, dict):
            yield file_found, content
        else:
            logfunc(f'{label}: {context.get_relative_path(file_found)} does not hold a JSON object')


def _child(content, key, kind):
    '''content[key] when it is of the kind the writer stores, else an empty one.'''
    value = content.get(key) if isinstance(content, dict) else None
    return value if isinstance(value, kind) else kind()


def _time(value):
    '''A stored wall clock in milliseconds as UTC; blank for 0, the value of a time never set.'''
    if not isinstance(value, int) or value <= 0:
        return ''
    try:
        return _EPOCH + timedelta(milliseconds=value)
    except OverflowError:
        return ''


def _network(key):
    '''(SSID, security) of a network key such as "name"WPA_PSK; the key as stored when not in that form.'''
    ssid, quote, security = str(key).rpartition('"')
    if quote and len(ssid) > 1 and ssid.startswith('"'):
        return ssid[1:], security
    return str(key), ''


def _mac(value):
    '''The colon form of a BSSID stored as a number, as the writer converts it; else as stored.'''
    if isinstance(value, int) and 0 <= value < 1 << 48:
        return value.to_bytes(6, 'big').hex(':')
    return str(value)


@artifact_processor
def samsungWifiAccessPoints(context):
    data_headers = (('Last Accessed', 'datetime'), ('First Added', 'datetime'), 'SSID', 'Security',
                    'BSSID', 'List')
    data_list = []
    sources = []
    for file_found, content in _load(context, 'qtables.json', 'Samsung Wi-Fi Access Points'):
        sources.append(file_found)
        timed = {}
        for key, shown in _LISTS:
            for bssid, node in _child(content, key, dict).items():
                timed[bssid.lower()] = (_time(_child(node, 'lastAccessed', int)),
                                        _time(_child(node, 'firstAdded', int)), shown)
        named = set()
        for key, numbers in _child(content, 'bssidPerSsidList', dict).items():
            for number in numbers if isinstance(numbers, list) else []:
                bssid = _mac(number)
                named.add(bssid)
                last, first, shown = timed.get(bssid, ('', '', ''))
                data_list.append((last, first, *_network(key), bssid, shown))
        for bssid, (last, first, shown) in timed.items():
            if bssid not in named:
                data_list.append((last, first, '', '', bssid, shown))
    data_list.sort(key=lambda row: row[0] == '')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def samsungWifiNetworksLeft(context):
    data_headers = (('Last Left', 'datetime'), 'SSID', 'Security', ('Frequency (MHz)', 'number'))
    data_list = []
    sources = []
    for file_found, content in _load(context, 'RCL.json', 'Samsung Wi-Fi Networks Left'):
        sources.append(file_found)
        for entry in _child(content, 'rcl_list', list):
            network = _network(_child(entry, 'network_Key', str))
            latest = _time(_child(entry, 'last_updated_time', int))
            rows = []
            for channel in _child(entry, 'hitmap', list):
                left = _time(_child(channel, 'hit_time', int))
                if left:
                    rows.append((left, *network, _child(channel, 'frequency', int)))
            if latest and latest not in [row[0] for row in rows]:
                rows.append((latest, *network, ''))
            data_list.extend(rows)
    return data_headers, data_list, '\n'.join(sources)
