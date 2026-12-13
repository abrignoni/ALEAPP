__artifacts_v2__ = {
    "samsungWifiConnectionLog": {
        "name": "Samsung Wi-Fi - Connection Log",
        "description": "Wi-Fi connections, disconnections, Wi-Fi being turned off and mobile data being turned "
                       "off, as logged by a Samsung device, with the time of each and, where logged, the access "
                       "point (BSSID) and the app recorded as turning Wi-Fi off.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "Read from log/wifi/iwc/iwc_dump.txt on the data partition, a text log written by the IWC "
                 "part of Samsung's Wi-Fi service. iwc_dump_old.txt beside it is read too when present. No "
                 "test image has one. One row per entry of the kinds below, in log order.\n"
                 "The meanings come from Samsung's own Wi-Fi service, decompiled with jadx 1.5.6 from three "
                 "builds: G973FXXS9DTK9 (Android 10, wifi-service.jar, classes IWCMonitor and IWCLogFile), "
                 "G781USQSJHXJ1 (Android 13) and G991BXXU9FWK3 (Android 14) (both semwifi-service.jar, "
                 "classes SemIWCMonitor and SemIWCLogFile). Android 11, 15 and 16 builds were not read. On "
                 "the test images those builds wrote 203 of the 6,090 rows (galaxys10_a10 119, s20fe_a13 "
                 "84). The other rows were written by other builds, named on the log's start lines, which "
                 "were not read. Their entries have the same form.\n"
                 "Timestamp is the time in milliseconds written inside the entry, shown in UTC. The local "
                 "time at the start of each line has no year and is not used here.\n"
                 "Connecting: the device began connecting to the access point. Not every attempt ends in a "
                 "Connected row. Connected: it connected. Moving to another access point can give a new "
                 "Connected row with no Disconnected row between. Disconnecting: the device began "
                 "disconnecting. No test image has one.\n"
                 "Disconnected: the entry names no access point. By the code it is the access point of the "
                 "last Connected entry. That row can be missing if the log has been renamed since. "
                 "Foreground Process is the process the service had last recorded as in the foreground, "
                 "logged right after the disconnection. It can be a system process such as "
                 "com.android.bluetooth, so it does not prove which app was on the screen.\n"
                 "Auto Disconnection: names the access point. On the test images 284 of 286 come right after "
                 "a Disconnected row. The other 2 come while the device is connected, hours after the last "
                 "Disconnected row, so this row alone does not show a disconnection at its time. In the "
                 "Android 13 and 14 builds read, the code logs it only when the service had recorded the "
                 "last disconnection from that access point as not started by the device, Wi-Fi was not "
                 "recorded as turned off by the user, and airplane mode and emergency mode were off.\n"
                 "Wi-Fi Off: Wi-Fi was turned off. BSSID is the last access point the service had recorded, "
                 "so the device may have left it earlier. Package is the app the Wi-Fi service had recorded "
                 "as turning Wi-Fi off. Blank means no app was recorded, not that the system did it. In some "
                 "cases the code writes the entry 3 seconds after Wi-Fi went off, and the time in it is "
                 "taken then. No test image has an entry of that form. Wi-Fi Off (airplane mode) and Wi-Fi "
                 "Off (emergency mode) are entries that say so. No test image has one.\n"
                 "Mobile Data Off: the mobile data setting went from on to off.\n"
                 "On the Android 13 and 14 images the log hides the first four bytes of each BSSID as ##. "
                 "The last two can be compared with the full addresses in Samsung Wi-Fi - Access Points "
                 "Used, but two access points can share them.\n"
                 "RSSI is the signal strength value as logged. 0 and -127 occur and may not be real "
                 "readings.\n"
                 "The log is not a full history. At 4 MiB the service renames it to iwc_dump_old.txt, "
                 "replacing the one before. In the Android 14 build read it writes to the file only when "
                 "Debug.semIsProductDev() returns true. That check's own code was not read. On sharon_a14 "
                 "the last firmware version the log names is not the one the image runs, and on anne_a15 the "
                 "file is empty. No entry for a period does not mean Wi-Fi was not used.\n"
                 "Other entries are not reported. They include link quality, score and learning entries, "
                 "lists of known access points, service starts, and the manual switch, manual reconnect, "
                 "manual disconnect and switched too short entries, whose stored time is that of the "
                 "connection or disconnection before them.",
        "paths": ('*/log/wifi/iwc/iwc_dump*.txt',),
        "output_types": "standard",
        "artifact_icon": "wifi",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 11 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "emu_a15_oss2_v3": "Android 15 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 182 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 84 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 70 rows",
            "sharon_a13": "Android 13 | 2630 rows",
            "sharon_a14": "Android 14 | 3113 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "samsungWifiNetworksChosen": {
        "name": "Samsung Wi-Fi - Networks Chosen or Removed",
        "description": "Wi-Fi networks an app told a Samsung device it was connecting to, or asked it to remove, "
                       "as logged by the device, with the network name where logged.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "Read from log/wifi/iwc/iwc_dump.txt on the data partition, a text log written by the IWC "
                 "part of Samsung's Wi-Fi service. iwc_dump_old.txt beside it is read too when present. No "
                 "test image has one. One row per entry that names a network to connect to or remove, in log "
                 "order.\n"
                 "The meanings come from Samsung's own Wi-Fi service, decompiled with jadx 1.5.6 from three "
                 "builds: G973FXXS9DTK9 (Android 10, wifi-service.jar, classes IWCMonitor and IWCLogFile), "
                 "G781USQSJHXJ1 (Android 13) and G991BXXU9FWK3 (Android 14) (both semwifi-service.jar, "
                 "classes SemIWCMonitor and SemIWCLogFile). Android 11, 15 and 16 builds were not read. On "
                 "the test images those builds wrote 20 of the 87 rows (galaxys10_a10 9, s20fe_a13 11). The "
                 "other rows were written by other builds, named on the log's start lines, which were not "
                 "read. Their entries have the same form.\n"
                 "These entries store no full time. Log Time is the local time at the start of the line, as "
                 "stored: month, day and time, with no year. Calculated Time is worked out from it in UTC.\n"
                 "The service formats every line's local time with one formatter made when it starts. So the "
                 "nearest lines before and after, since that start, that hold a full time give the "
                 "difference and the year. Where only one such line exists, a daylight saving change between "
                 "it and the entry would put the time an hour off. On the test images that line is never "
                 "more than 44 seconds away. Calculated Time is blank when no line since the service started "
                 "holds a full time, when those lines disagree, or when more than one year is possible.\n"
                 "The calculation was checked on the 3,460 different entries of 6 images that do hold a full "
                 "time, with that time left out: 3,443 came within 3 seconds of it, 17 gave a blank and none "
                 "was wrong.\n"
                 "Connection Requested: an app told the Wi-Fi service it was starting a connection to the "
                 "network (Android 13 and 14 builds) or asked it to enable the network (Android 10 build). "
                 "It does not show the connection was made. Samsung Wi-Fi - Connection Log shows what "
                 "followed. By User is the value the asking app passed. It was true on every row that had "
                 "one.\n"
                 "On the Android 10 image the entries hold a Network ID and no network name. Removal "
                 "Requested is the Android 10 entry for an app asking to remove a network. Network Removed "
                 "is the entry of the Android 13 and 14 builds when a saved network is removed while Wi-Fi "
                 "is on. No test image has one, so it is not confirmed on data.\n"
                 "Requesting Package is the name the app passed in the Android 10 build, and the name the "
                 "service looked up for the calling process in the Android 13 and 14 builds.\n"
                 "SSID and Security are the two parts of the logged network key, and are blank where the key "
                 "was not logged. Network ID is the network number in the entry, as logged. The calling app "
                 "passes it. -1 is on 51 of the 87 rows, and what it meant to the app was not read.\n"
                 "The log is not a full history. At 4 MiB the service renames it to iwc_dump_old.txt, "
                 "replacing the one before. In the Android 14 build read it writes to the file only when "
                 "Debug.semIsProductDev() returns true. That check's own code was not read. On sharon_a14 "
                 "the last firmware version the log names is not the one the image runs, and on anne_a15 the "
                 "file is empty. No entry for a period does not mean Wi-Fi was not used.",
        "paths": ('*/log/wifi/iwc/iwc_dump*.txt',),
        "output_types": "standard",
        "artifact_icon": "wifi",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 1 row",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "emu_a15_oss2_v3": "Android 15 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 36 rows",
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
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 4 rows",
            "sharon_a13": "Android 13 | 14 rows",
            "sharon_a14": "Android 14 | 21 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
}

import os
import re
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, logfunc

_EPOCH = datetime(1970, 1, 1)
# [MM-dd HH:mm:ss.SSS] text
_LINE = re.compile(r'\[((\d\d)-(\d\d) (\d\d):(\d\d):(\d\d)\.(\d{3}))\] (.*)')
_STARTED = 'SW Version : '
# Start of the text, and the event shown. Each of these stores the time it was written.
_EVENTS = (
    ('Connecting event', 'Connecting'),
    ('Network connected event(intermediate)', 'Connected'),
    ('Disconnecting event', 'Disconnecting'),
    ('Network disconnected event(intermediate)', 'Disconnected'),
    ('Auto Disconnection Event', 'Auto Disconnection'),
    ('WIFI OFF event', 'Wi-Fi Off'),
    ('Mobile Data Off', 'Mobile Data Off'),
)
_STORED_TIME = re.compile(r'timestamp ?=:? ?(\d+)')
_BSSID = re.compile(r'\bAP ?[=:] ?((?:[0-9A-Fa-f#]{2}:){5}[0-9A-Fa-f]{2})')
_RSSI = re.compile(r'\bRSSI ?[=:] ?(-?\d+)')
_OFF_PACKAGE = re.compile(r'\bPN ?[=:] ?([^\s,]*)')
_FOREGROUND = re.compile(r'Foreground package,: +(.*)\(-?\d+\)$')
_REQUESTED = re.compile(r'setConnectionAttemptInfo: nid=(-?\d+) byUser=(\w+) (?:configKey=(.*) )?'
                        r'callingUid=-?\d+\((.*)\) cNid=-?\d+$')
_STARTED_10 = re.compile(r'EVENT_(CONNECT|REMOVE)_NETWORK_START: , nid: (-?\d+), uid: -?\d+, pName: ([^\s,]*)')
_REMOVED = re.compile(r'CHANGE_REASON_REMOVED: , nid: (-?\d+), pName: .*? ConfigKey: (.*)$')
_QUARTER = 900


def _shown(value):
    '''A logged value; blank where the service logged the word null for none.'''
    return '' if value in (None, 'null') else value


def _network(key):
    '''(SSID, security) of a network key such as "name"WPA_PSK; the key as stored when not in that form.'''
    key = _shown(key)
    ssid, quote, security = key.rpartition('"')
    if quote and len(ssid) > 1 and ssid.startswith('"'):
        return ssid[1:], security
    return key, ''


class _Line:
    '''One log line: its local time without a year, its text, the time stored in it and its event.'''

    def __init__(self, match, run, repeated):
        self.local = match[1]
        self.parts = [int(part) for part in match.groups()[1:7]]
        self.text = match[8]
        self.run = run
        self.repeated = repeated
        self.event = next((shown for start, shown in _EVENTS if self.text.startswith(start)), '')
        stored = _STORED_TIME.search(self.text) if self.event else None
        self.time = None
        if stored and int(stored[1]) > 0:
            try:
                self.time = _EPOCH + timedelta(milliseconds=int(stored[1]))
            except OverflowError:
                pass

    def in_year(self, year):
        *rest, millisecond = self.parts
        try:
            return datetime(year, *rest, millisecond * 1000)
        except ValueError:
            return None

    def offset(self):
        '''How far the line's local time is from the time stored in it; None unless it is a whole
        number of quarter hours, as a time zone is.'''
        gaps = [(local - self.time).total_seconds() for local in
                (self.in_year(self.time.year + step) for step in (-1, 0, 1)) if local]
        if not gaps:
            return None
        gap = min(gaps, key=abs)
        whole = round(gap / _QUARTER) * _QUARTER
        return whole if abs(gap - whole) <= 5 else None


def _calculated(lines, index):
    '''The UTC time of a line that stores none. The service writes every line's local time with one
    formatter from its start to its next start, so the nearest lines that store a time give the offset
    and the year. None when they disagree or leave more than one year possible.'''
    line = lines[index]

    def nearest(steps):
        for step in steps:
            if lines[step].run != line.run:
                return None
            if lines[step].time:
                return lines[step]
        return None

    before = nearest(range(index - 1, -1, -1))
    after = nearest(range(index + 1, len(lines)))
    near = [found for found in (before, after) if found]
    offsets = {found.offset() for found in near}
    if len(offsets) != 1 or None in offsets:
        return None
    shift = timedelta(seconds=offsets.pop())
    slack = timedelta(seconds=5)
    earliest = before.time if before else after.time - timedelta(days=180)
    latest = after.time if after else before.time + timedelta(days=180)
    found = [local - shift for local in (line.in_year(year) for year in
                                         range(earliest.year - 1, latest.year + 2)) if local]
    found = [time for time in found if earliest - slack <= time <= latest + slack]
    return found[0] if len(found) == 1 else None


def _logs(context, label):
    '''(staged paths, lines) of each folder's log: the older file first, then the current one. A line
    also present in another folder's copy is given once.'''
    folders = {}
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.isfile(file_found):
            folders.setdefault(os.path.dirname(file_found), []).append(file_found)
    seen = set()
    for folder in sorted(folders):
        files = sorted(folders[folder], key=lambda name: (os.path.basename(name) == 'iwc_dump.txt', name))
        lines = []
        texts = set()
        run = 0
        for file_found in files:
            try:
                with open(file_found, 'r', encoding='utf-8', errors='replace') as handle:
                    for text in handle:
                        # A file not closed cleanly can hold a run of NUL bytes before a line.
                        match = _LINE.match(text.rstrip('\r\n').lstrip('\0'))
                        if not match:
                            continue
                        if _STARTED in match[8]:
                            run += 1
                        texts.add(match[0])
                        lines.append(_Line(match, run, match[0] in seen))
            except OSError as error:
                logfunc(f'{label}: could not read {context.get_relative_path(file_found)} '
                        f'({type(error).__name__})')
        seen |= texts
        yield files, lines


def _utc(time):
    return time.replace(tzinfo=timezone.utc) if time else ''


def _first(pattern, text):
    match = pattern.search(text)
    return _shown(match[1]) if match else ''


@artifact_processor
def samsungWifiConnectionLog(context):
    data_headers = (('Timestamp', 'datetime'), 'Event', 'BSSID', 'Package (Wi-Fi Off)',
                    ('RSSI', 'number'), 'Foreground Process')
    data_list = []
    sources = []
    for files, lines in _logs(context, 'Samsung Wi-Fi Connection Log'):
        sources.extend(files)
        for index, line in enumerate(lines):
            if not line.event or line.repeated:
                continue
            event = line.event
            package = foreground = ''
            if event == 'Wi-Fi Off':
                package = _first(_OFF_PACKAGE, line.text)
                for mode, shown in (('Airplain mode', 'airplane mode'), ('Emergency mode', 'emergency mode')):
                    if f', {mode}' in line.text:
                        event = f'Wi-Fi Off ({shown})'
            elif event == 'Disconnected' and index + 1 < len(lines):
                foreground = _first(_FOREGROUND, lines[index + 1].text)
            rssi = _RSSI.search(line.text)
            data_list.append((_utc(line.time), event, _first(_BSSID, line.text), package,
                              int(rssi[1]) if rssi else '', foreground))
    return data_headers, data_list, '\n'.join(sources)


def _choice(text):
    '''(event, SSID, security, by user, package, network ID) or None.'''
    match = _REQUESTED.match(text)
    if match:
        return ('Connection Requested', *_network(match[3]), match[2], _shown(match[4]), int(match[1]))
    match = _STARTED_10.match(text)
    if match:
        event = 'Connection Requested' if match[1] == 'CONNECT' else 'Removal Requested'
        return event, '', '', '', _shown(match[3]), int(match[2])
    match = _REMOVED.match(text)
    if match:
        return ('Network Removed', *_network(match[2]), '', '', int(match[1]))
    return None


@artifact_processor
def samsungWifiNetworksChosen(context):
    data_headers = (('Calculated Time', 'datetime'), 'Log Time (as stored)', 'Event', 'SSID', 'Security',
                    'By User (as stored)', 'Requesting Package', ('Network ID', 'number'))
    data_list = []
    sources = []
    for files, lines in _logs(context, 'Samsung Wi-Fi Networks Chosen or Removed'):
        sources.extend(files)
        for index, line in enumerate(lines):
            choice = None if line.repeated else _choice(line.text)
            if choice:
                data_list.append((_utc(_calculated(lines, index)), line.local, *choice))
    return data_headers, data_list, '\n'.join(sources)
