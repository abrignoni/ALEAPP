__artifacts_v2__ = {
    "fing_networks": {
        "name": "Fing Networks Scanned",
        "description": "Networks the Fing app scanned, with the last scan time, the public IP address, "
                       "the internet provider and the place the app looked up for it",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Network & Connectivity",
        "sample_data": {
            "emu_a15_oss_v16": "Fing 12.13.3 | 1 row",
            "emu_a15_oss_v17": "Fing 12.13.3 | 1 row",
        },
        "notes": "Read from app_myNetworks/<network>.fingnet, which holds one length-prefixed "
                 "protobuf message for the network and one for each device found on it. The fields "
                 "of the public address lookup are named from the app's own code (version 12.13.3, "
                 "the version on the tested image). The code that reads the network's own fields "
                 "(name, BSSID, subnet, gateway, DNS server, time zone, last scan) could not be "
                 "decompiled, so those are named from their type in the file and the known values "
                 "of the emulator's network. Last Scan is the time the file stores for the "
                 "network, which the app's network list shows as the network's time. On the tested "
                 "image it is within 8 seconds of the app's own last_scan_date preference. The "
                 "file keeps one, so earlier scans are not listed. Public IP, Internet Provider, "
                 "City, Region, Country Code, Latitude and Longitude come from the app's lookup of "
                 "the public address. They place the internet provider's address, not the phone: "
                 "the coordinates are not a position the phone measured. Latitude and Longitude "
                 "are left off the map output for that reason. Devices is the number of device "
                 "records the file declares. What happens to the file when a network is removed in "
                 "the app was not tested. The tested images are two captures of an Android "
                 "emulator, where the app stored an emulated network's name and a public address.",
        "paths": ('*/com.overlook.android.fing/app_myNetworks/*.fingnet',),
        "output_types": "standard",
        "artifact_icon": "wifi",
    },
    "fing_devices": {
        "name": "Fing Devices Found",
        "description": "Devices the Fing app found on the networks it scanned, with the time each was first seen",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Network & Connectivity",
        "sample_data": {
            "emu_a15_oss_v16": "Fing 12.13.3 | 4 rows",
            "emu_a15_oss_v17": "Fing 12.13.3 | 4 rows",
        },
        "notes": "Read from app_myNetworks/<network>.fingnet, which holds one length-prefixed "
                 "protobuf message for the network and one for each device found on it. Fields are "
                 "named from the app's own code (version 12.13.3, the version on the tested "
                 "images), which writes the file and gives the same values labels on its screens "
                 "and in its exports. Name is the name the app keeps for the device or, with none, "
                 "the name the device announced over Bonjour. The app's own screens can take a "
                 "name from more places than this column does, and the Bonjour name was not used "
                 "in the tested file: one device had a kept name and the other three had neither. "
                 "Type, Make, Model and System are the app's own recognition of the device and can "
                 "be wrong; Bonjour Services lists the service names the device announced, and "
                 "Hostname is the value the app exports under that name. The two tested images "
                 "hold the same file with 4 devices, and Hostname was blank for all 4. State is "
                 "the app's word for the stored value: UP, DOWN or IN RANGE. Another value is "
                 "shown as stored. First Seen and Last Seen are the times the app exports under "
                 "those names. Last Seen is stored as 0 for a device with none and is then left "
                 "blank, as it was for all 4 devices. Hardware Address is left blank for the three "
                 "placeholder values the app itself hides: 02:00:00:00:00:00, all zeros and all "
                 "01. The first was stored for all 4 devices. A row says the app found the device "
                 "on that network. It does not say who used the device.",
        "paths": ('*/com.overlook.android.fing/app_myNetworks/*.fingnet',),
        "multiline_columns": ["Bonjour Services"],
        "output_types": "standard",
        "artifact_icon": "server",
    },
    "fing_app_state": {
        "name": "Fing App State and Last Network",
        "description": "What the Fing app recorded about itself and the network recorded in its network.last file",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Network & Connectivity",
        "sample_data": {
            "emu_a15_oss_v16": "Fing 12.13.3 | 10 rows",
            "emu_a15_oss_v17": "Fing 12.13.3 | 10 rows",
        },
        "notes": "One row per value read from the app's own preference files and from "
                 "files/network.last. Last Scan is uiprefs last_scan_date and Discovery Count is "
                 "its discovery_count. First Used, Last Used, App Version and Number Of Runs come "
                 "from marketprefs; Number Of Runs is the rate.numberofruns key as stored, and "
                 "what it counts is not established. Privacy Agreed is that file's key that starts "
                 "with privacy.agreed, reported as stored. All four times are Unix milliseconds "
                 "and are reported as UTC. BSSID and Network Id come from files/network.last, a "
                 "Java properties file, and Current Wifi is the flag stored beside them. What "
                 "makes a network the one recorded there is not established. The colons in the "
                 "stored BSSID are backslash escaped by the properties writer and are unescaped "
                 "here. The networks scanned and the devices found on them are in the Fing "
                 "Networks Scanned and Fing Devices Found artifacts. A row dates app activity, not "
                 "a person's presence on that network.",
        "paths": ('*/com.overlook.android.fing/shared_prefs/uiprefs.xml',
                  '*/com.overlook.android.fing/shared_prefs/marketprefs.xml',
                  '*/com.overlook.android.fing/files/network.last'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "wifi",
    },
}

import ipaddress
import os
import struct
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc
from scripts.artifacts.storagePathViews import android_user, unique_files

# key in the app's file -> (label, is it a Unix millisecond time)
UI_KEYS = {'last_scan_date': ('Last Scan', True), 'discovery_count': ('Discovery Count', False)}
MARKET_KEYS = {
    'app.firstused': ('First Used', True),
    'app.lastused': ('Last Used', True),
    'app.versionlastused': ('App Version', False),
    'rate.numberofruns': ('Number Of Runs', False),
}
STATES = {1: 'UP', 2: 'DOWN', 3: 'IN RANGE'}
PLACEHOLDER_ADDRESSES = (b'\x02\x00\x00\x00\x00\x00', b'\x00' * 6, b'\x01' * 6)
NETWORK_KEYS = {'bssid': 'BSSID', 'networkid': 'Network Id', 'currentwifi': 'Current Wifi'}


def _files(context, tail):
    return [str(f).replace('\\', '/') for f in unique_files(context)
            if str(f).replace('\\', '/').endswith(tail)]


def _ms(value):
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return convert_unix_ts_to_utc(value // 1000)
    except (OverflowError, OSError, ValueError):
        return ''


def _pref_values(path):
    """{name: text} for every simple value in an Android preferences XML."""
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as error:
        logfunc(f'Fing: could not read {os.path.basename(path)}: {error}')
        return {}
    out = {}
    for node in root:
        name = node.get('name')
        if not name:
            continue
        out[name] = node.get('value') if node.get('value') is not None else (node.text or '')
    return out


def _properties(path):
    """{key: value} for a Java properties file, with the writer's escaping undone."""
    out = {}
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as handle:
            for line in handle:
                line = line.strip()
                if not line or line.startswith('#') or '=' not in line:
                    continue
                key, _, value = line.partition('=')
                out[key.strip()] = value.strip().replace('\\:', ':').replace('\\=', '=')
    except OSError as error:
        logfunc(f'Fing: could not read {os.path.basename(path)}: {error}')
    return out


@artifact_processor
def fing_app_state(context):
    data_list = []
    sources = []

    def add(label, value, path, when=''):
        if value in (None, ''):
            return
        data_list.append((label, value, when, android_user(context.get_relative_path(path))))
        if path not in sources:
            sources.append(path)

    for path in _files(context, 'shared_prefs/uiprefs.xml'):
        values = _pref_values(path)
        for key, (label, is_time) in UI_KEYS.items():
            if key in values:
                add(label, values[key], path, _ms(values[key]) if is_time else '')
    for path in _files(context, 'shared_prefs/marketprefs.xml'):
        values = _pref_values(path)
        for key, (label, is_time) in MARKET_KEYS.items():
            if key in values:
                add(label, values[key], path, _ms(values[key]) if is_time else '')
        for key, value in values.items():
            if key.startswith('privacy.agreed'):
                add('Privacy Agreed', value, path, _ms(value))
    for path in _files(context, 'files/network.last'):
        values = _properties(path)
        for key, label in NETWORK_KEYS.items():
            if key in values:
                add(label, values[key], path)

    data_headers = ('Item', 'Value (as stored)', ('Time', 'datetime'), 'Android User')
    return data_headers, data_list, '\n'.join(sources)


def _varint(data, position):
    value = shift = 0
    while True:
        byte = data[position]
        position += 1
        value |= (byte & 127) << shift
        if byte < 128:
            return value, position
        shift += 7
        if shift > 63:
            raise ValueError('varint too long')


def _fields(data):
    """{field number: [values]} of one protobuf message; a sub-message stays as its bytes."""
    values = {}
    position = 0
    while position < len(data):
        key, position = _varint(data, position)
        wire = key & 7
        if wire == 0:
            value, position = _varint(data, position)
        elif wire in (1, 5):
            size = 8 if wire == 1 else 4
            value = struct.unpack('<d' if wire == 1 else '<f', data[position:position + size])[0]
            position += size
        elif wire == 2:
            size, position = _varint(data, position)
            value = data[position:position + size]
            if len(value) != size:
                raise ValueError('message cut short')
            position += size
        else:
            raise ValueError('not a protobuf message')
        values.setdefault(key >> 3, []).append(value)
    return values


def _first(values, *numbers):
    """The first value at a path of field numbers, or None."""
    for number in numbers[:-1]:
        inner = values.get(number)
        if not inner or not isinstance(inner[0], bytes):
            return None
        values = _fields(inner[0])
    found = values.get(numbers[-1])
    return found[0] if found else None


def _text(value):
    return value.decode('utf-8', 'replace') if isinstance(value, bytes) else ''


def _ip(value):
    """The address in an IpAddress message, whose first field holds its bytes."""
    try:
        return str(ipaddress.ip_address(_fields(value)[1][0])) if value else ''
    except (KeyError, IndexError, ValueError, struct.error):
        return ''


def _hardware(value):
    raw = _first(_fields(value), 1) if value else None
    if not isinstance(raw, bytes) or raw in PLACEHOLDER_ADDRESSES:
        return ''
    return ':'.join(f'{byte:02X}' for byte in raw)


def _messages(path):
    """The length-prefixed messages of a .fingnet file; what precedes a fault is kept."""
    with open(path, 'rb') as handle:
        data = handle.read()
    found = []
    position = 0
    try:
        while position < len(data):
            size, position = _varint(data, position)
            if position + size > len(data):
                raise ValueError('message cut short')
            found.append(_fields(data[position:position + size]))
            position += size
    except (IndexError, ValueError, struct.error) as error:
        logfunc(f'Fing: {os.path.basename(path)} was read up to a fault: {error}')
    return found


def _networks(context):
    """[(path, Android user, network message, device messages)] of every .fingnet file."""
    networks = []
    for path in _files(context, '.fingnet'):
        try:
            messages = _messages(path)
        except OSError as error:
            logfunc(f'Fing: could not read {os.path.basename(path)}: {error}')
            continue
        network = messages[0].get(2) if messages else None
        try:
            network = _fields(network[0]) if network else None
        except (IndexError, TypeError, ValueError, struct.error):
            network = None
        if network is None:
            logfunc(f'Fing: {os.path.basename(path)} holds no network message')
            continue
        networks.append((path, android_user(context.get_relative_path(path)), network, messages[1:]))
    return networks


def _network_name(network):
    return _text(_first(network, 15)) or _text(_first(network, 5))


@artifact_processor
def fing_networks(context):
    data_list = []
    sources = []
    for path, user, network, _devices in _networks(context):
        sources.append(path)
        try:
            base = _first(network, 7, 1)
            bits = _first(network, 7, 2)
            subnet = _ip(base)
            data_list.append((
                _ms(_first(network, 4)), _network_name(network),
                ', '.join(filter(None, (_hardware(value) for value in network.get(6, [])))),
                _ip(_first(network, 18, 1)),
                _text(_first(network, 73, 3)) or _text(_first(network, 18, 15)) or _text(_first(network, 18, 16)),
                _text(_first(network, 18, 8)), _text(_first(network, 18, 7)), _text(_first(network, 18, 3)),
                _first(network, 18, 11), _first(network, 18, 12), _text(_first(network, 36)),
                f'{subnet}/{bits}' if subnet and bits else subnet, _ip(_first(network, 11)),
                _ip(_first(network, 12)), _first(network, 3), user))
        except (IndexError, TypeError, ValueError, struct.error) as error:
            logfunc(f'Fing: a network in {os.path.basename(path)} could not be read: {error}')
    data_headers = (
        ('Last Scan', 'datetime'), 'Network', 'BSSID', 'Public IP', 'Internet Provider', 'City', 'Region',
        'Country Code', ('Latitude (of the public IP)', 'latitude'), ('Longitude (of the public IP)', 'longitude'),
        'Time Zone', 'Subnet', 'Gateway', 'DNS Server', 'Devices', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def fing_devices(context):
    data_list = []
    sources = []
    for path, user, network, devices in _networks(context):
        sources.append(path)
        for device in devices:
            try:
                # 43 is read before 42, the order the app's own export takes them in
                known = [_fields(device[number][0]) for number in (43, 42) if device.get(number)]
                kind, make, model, system, version = (
                    next((text for text in (_text(_first(entry, number)) for entry in known) if text), '')
                    for number in (10, 11, 12, 14, 15))
                services = [_text(_first(_fields(service), 1)) for service in
                            _fields(device[22][0]).get(6, [])] if device.get(22) else []
                data_list.append((
                    _ms(_first(device, 11)), _ms(_first(device, 33)),
                    _text(_first(device, 6)) or _text(_first(device, 22, 1)),
                    ', '.join(filter(None, (_ip(value) for value in device.get(2, [])))),
                    _hardware(_first(device, 1)), _text(_first(device, 7)) or kind, make, model,
                    f'{system} {version}'.strip(), _text(_first(device, 4)), '\n'.join(services),
                    STATES.get(_first(device, 9), _first(device, 9)), _network_name(network), user))
            except (IndexError, TypeError, ValueError, struct.error) as error:
                logfunc(f'Fing: a device in {os.path.basename(path)} could not be read: {error}')
    data_headers = (
        ('First Seen', 'datetime'), ('Last Seen', 'datetime'), 'Name', 'IP Address', 'Hardware Address',
        'Type', 'Make', 'Model', 'System', 'Hostname', 'Bonjour Services', 'State', 'Network', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
