__artifacts_v2__ = {
    "wifiSupplicantConfig": {
        "name": "Wi-Fi Supplicant - Configuration",
        "description": "The key=value lines of wpa_supplicant.conf and p2p_supplicant.conf (Wi-Fi Direct device "
                       "name, persistent MAC address, and the keys of any network or other block), as stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-15",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Network & Connectivity",
        "notes": "One row per line that is not empty, not a comment and not the closing \"}\" of a block, and one "
                 "row per blob-base64-<name>={...} block. The file format is that of AOSP external/wpa_supplicant_8 "
                 "at android-12.0.0_r1 (wpa_supplicant/config_file.c wpa_config_read and wpa_config_read_network: "
                 "a block opens at a line name={ and ends at a line \"}\", key and value split at the first \"=\", "
                 "any other line is a global setting). Block names the block a line is in with the line that opens "
                 "it (network for a saved network or a Wi-Fi Direct persistent group, cred, and so on), blank for a "
                 "global setting, with \" (unterminated)\" and a log line when no \"}\" follows; a block with no line after its opener gives one row with Key and Value empty. A line with no \"=\" "
                 "is kept with Key empty. A blob block (config_file.c wpa_config_process_blob and "
                 "wpa_config_read_blob join its lines without a separator) gives one row whose Value is the joined "
                 "base64 text, not decoded. Nothing is decoded: an ssid keeps its quotes or hex, a psk is a "
                 "passphrase when quoted and the derived key when 64 hex digits (config.c wpa_config_parse_psk). A "
                 "block records a configured network, not that the device connected to it. File Time is the "
                 "modification time the input records for the file: in UTC when it records one, else its reading "
                 "with no zone as text, else blank; it is the last write of the file only. Run on the public images "
                 "(sample_data): every image holds wpa_supplicant.conf in /data/vendor/wifi/wpa/, and four of them "
                 "also p2p_supplicant.conf (on pixel3_a12 with the p2p device_name and "
                 "p2p_device_persistent_mac_addr); no file "
                 "held a block or a blob, so those rows come from the test only. /data/misc/wifi/, where older "
                 "Android versions kept the files, is from the AOSP source only. wifiProfiles reads "
                 "WifiConfigStore.xml and wifiHotspot softap.conf, which the Wi-Fi service writes; neither reads "
                 "these files. Only a file seen through two storage views of the same path is read once "
                 "(storagePathViews.unique_files); files under different paths are each read, even with identical "
                 "bytes. A trailing ' #' comment outside double quotes is removed from a line before it is read.",
        "paths": ('*/data/vendor/wifi/wpa/wpa_supplicant.conf', '*/data/vendor/wifi/wpa/p2p_supplicant.conf',
                  '*/data/misc/wifi/wpa_supplicant.conf', '*/data/misc/wifi/p2p_supplicant.conf'),
        "output_types": "standard",
        "artifact_icon": "wifi",
        "sample_data": {
            "pixel3_a11": "Android 11 | 20 rows",
            "pixel3_a12": "Android 12 | 22 rows",
            "hickman_a13": "Android 13 | 22 rows",
            "userb2_a13": "Android 13 | 8 rows",
            "samsunga53_a14": "Android 14 | 7 rows",
            "pixel7a_a14": "Android 14 | 11 rows",
            "galaxys10_a10": "Android 10 | 24 rows",
        },
    },
}

import datetime
import os
import re

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

_BLOCK = re.compile(r'^(?P<name>[A-Za-z0-9_-]+)=\{$')
_BLOB = 'blob-base64-'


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


def _files(context, label):
    """(path, bytes) of the files found; the storage views of one file are read once (unique_files)."""
    out = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        try:
            with open(file_found, 'rb') as handle:
                data = handle.read()
        except OSError as ex:
            logfunc(f'{label}: {context.get_relative_path(file_found)} not read: {type(ex).__name__}')
            continue
        out.append((file_found, data))
    return out


def _uncomment(line):
    """The line without a trailing '#' comment that starts outside double quotes after whitespace."""
    quoted = False
    for at, char in enumerate(line):
        if char == '"':
            quoted = not quoted
        elif char == '#' and not quoted and (at == 0 or line[at - 1].isspace()):
            return line[:at].rstrip()
    return line


def parse(text):
    """[(line, block, key, value)] of a supplicant file; block is '' outside a block, else 'name (line N)' with
    ' (unterminated)' when no '}' closes it. A blob-base64-<name>={...} block is one row, its lines joined as
    stored (config_file.c, wpa_config_read_blob), not split at '='."""
    rows, block = [], None

    def close(closed):
        number, name, body = block
        if name.startswith(_BLOB):
            rows.append((number, '', name if closed else f'{name} (unterminated)', ''.join(body)))
        else:
            label = f'{name} (line {number})' + ('' if closed else ' (unterminated)')
            rows.extend((at, label, key, value) for at, key, value in body)
            if not closed and not body:  # a cut-off opener still reaches the caller's diagnostic
                rows.append((number, label, '', ''))

    for number, raw in enumerate(text.split('\n'), 1):  # not splitlines: U+2028 inside a value is not a line end
        line = _uncomment(raw.strip())
        if not line:
            continue
        if block is not None:
            if line == '}':
                close(True)
                block = None
            elif block[1].startswith(_BLOB):
                block[2].append(line)
            else:
                key, sep, value = line.partition('=')
                block[2].append((number, key.strip() if sep else '', value.strip() if sep else line))
            continue
        match = _BLOCK.match(line)
        if match:
            block = (number, match.group('name'), [])
            continue
        key, sep, value = line.partition('=')
        rows.append((number, '', key if sep else '', value if sep else line))
    if block is not None:
        close(False)
    return sorted(rows)


@artifact_processor
def wifiSupplicantConfig(context):
    label = 'Wi-Fi Supplicant - Configuration'
    data_list, sources = [], []
    for path, data in _files(context, label):
        recorded, reading = _file_times(context.get_seeker(), path)
        rows = parse(data.decode('utf-8', 'replace'))
        if rows:
            sources.append(path)
        for name in sorted({b or k for _n, b, k, _v in rows if (b or k).endswith(' (unterminated)')}):
            logfunc(f'{label}: {context.get_relative_path(path)}: {name[:-len(" (unterminated)")]} not closed before '
                    'the end of the file')
        for number, block, key, value in rows:
            data_list.append((_sec_to_utc(recorded), reading, os.path.basename(path), block, key, value, number))
    data_headers = (('File Time (modified, UTC)', 'datetime'), 'File Time (modified, no zone, as recorded)',
                    'Configuration File', 'Block', 'Key', 'Value (as stored)', 'Line')
    return data_headers, data_list, '\n'.join(sources)
