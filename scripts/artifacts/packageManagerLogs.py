__artifacts_v2__ = {
    "packageManagerCriticalLog": {
        "name": "Package Manager - Critical Log",
        "description": "Entries of the package manager critical-info log uiderrors.txt, with the time as the device "
                       "printed it",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "PackageManagerServiceUtils.logCriticalInfo writes uiderrors.txt in the device locale. "
                 "The file gives no time zone. Time keeps the printed text. Line is the first line of the entry. "
                 "A continuation stays with its message. An unfamiliar date with a recognizable clock starts "
                 "a separate row with Time blank. Kind comes from the first line of the message after the date and time.",
        "paths": ('*/data/system/uiderrors.txt', '*/userdata/system/uiderrors.txt', 'root/system/uiderrors.txt'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "file-text",
        "sample_data": {
            "pixel3_a11": "Android 11 | 197 rows",
            "pixel3_a12": "Android 12 | 64 rows",
            "hickman_a13": "Android 13 | 514 rows",
            "userb2_a13": "Android 13 | 495 rows",
            "samsunga53_a14": "Android 14 | 458 rows",
            "pixel7a_a14": "Android 14 | 61 rows",
            "galaxys10_a10": "Android 10 | 552 rows",
        },
    },
    "packageWatchdog": {
        "name": "Package Watchdog - Monitored Packages",
        "description": "Packages monitored by the PackageWatchdog observers with their remaining monitoring time, "
                       "health check state and mitigation calls",
        "author": "@G33KF, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Which observer was watching a package and how much monitoring time remained? "
                 "PackageWatchdog.java stores the remaining uptime in milliseconds. A health check duration of "
                 "9223372036854775807 means the duration was unset. Mitigation calls are offsets from uptime "
                 "when the file was saved. A missing list leaves the count blank. The observer count belongs "
                 "to the observer even when it has no packages. A listing alone establishes neither a crash "
                 "nor a rollback. The report reads the named fields in XML and Android binary XML (ABX).",
        "paths": ('*/data/system/package-watchdog.xml', '*/userdata/system/package-watchdog.xml', 'root/system/package-watchdog.xml'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "activity",
        "sample_data": {
            "pixel3_a11": "Android 11 | 10 rows",
            "pixel3_a12": "Android 12 | 56 rows",
            "hickman_a13": "Android 13 | 70 rows",
            "userb2_a13": "Android 13 | 79 rows",
            "samsunga53_a14": "Android 14 | 19 rows",
            "pixel7a_a14": "Android 14 | 67 rows",
            "galaxys10_a10": "Android 10 | 1 row",
        },
    },
}

import re
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import abxread, artifact_processor, logfunc

_ENTRY = re.compile(r'^(?P<time>\d{1,4}[./-]\d{1,2}[./-]\d{1,4},?\s+\D{0,6}\d{1,2}[:.]\d{2}(?:[:.]\d{2}(?:\.\d{1,3})?)?'
                    r'(?:\s?[^\s\d:][^:\d]{0,7})?): (?P<msg>.*)$')
# A localized date and clock still start a record even when Time must stay blank.
_OTHER_TIME = re.compile(
    r'^(?:\D{0,12}\d{1,2}:\d{2}\s+\d{1,2}/\d{1,2}/\d{2,4}|'
    r'\d{1,4}(?:[\u200f./\s-]{1,4}\d{1,2}[\u200f./\s-]{1,4}|\s+[^\W\d_]{3,12}\s+)\d{1,4}'
    r'\D{1,16}\d{1,2}\D{1,12}\d{2}[^\d:]{0,12}): '
)



def _files(context, label):
    """(path, relative path, bytes) of each file found."""
    out = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        try:
            with open(file_found, 'rb') as handle:
                out.append((file_found, relative, handle.read()))
        except OSError as ex:
            logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
    return out


def parse_log(text):
    """Return the original time, message and first line number of each entry."""
    rows, previous = [], 0
    parts = None
    for number, line in enumerate(re.split(r'\r\n|\r|\n', text), 1):
        if not line.strip():
            continue
        match = _ENTRY.match(line)
        if match or _OTHER_TIME.match(line):
            parts = [match['msg'] if match else line]
            rows.append((match['time'] if match else '', parts, number))
        elif parts is not None:
            parts.extend(('\n' * (number - previous), line))
        else:
            rows.append(('', [line], number))
        previous = number
    return [(when, ''.join(lines), number) for when, lines, number in rows]


def kind(when, message):
    first = message.partition('\n')[0]
    if not when:
        first = _OTHER_TIME.sub('', first, count=1)
    return first.partition(': ')[0]


@artifact_processor
def packageManagerCriticalLog(context):
    data_headers = ('Time (as stored)', 'Kind', 'Message', 'Line')
    label = 'Package Manager - Critical Log'
    data_list, sources = [], []
    for path, _, data in _files(context, label):
        rows = parse_log(data.decode('utf-8', 'replace'))
        if rows:
            sources.append(path)
        data_list.extend((when, kind(when, msg), msg, number) for when, msg, number in rows)
    return data_headers, data_list, '\n'.join(sources)


def _root(path, data, label, relative):
    try:
        if data[:4] == b'ABX\x00':
            return abxread(path, False).getroot()
        return ET.fromstring(data)  # bytes: the parser honours the BOM and the encoding declaration
    except (ET.ParseError, OSError, ValueError, EOFError, IndexError, KeyError, NotImplementedError,
            LookupError) as ex:
        logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
    # abxread raises AbxDecodeError, a class defined inside the function, so it cannot be named here.
    except Exception as ex:  # pylint: disable=broad-except
        if type(ex).__name__ != 'AbxDecodeError':
            raise
        logfunc(f'{label}: {relative} not read: {type(ex).__name__}')
    return None


@artifact_processor
def packageWatchdog(context):
    data_headers = ('Observer', 'Package',
                    'Remaining Duration (ms, as stored)', 'Health Check Duration (ms, as stored)',
                    'Passed Health Check', 'Mitigation Calls (uptime ms offsets, as stored)',
                    'Mitigation Calls (count)', 'Observer Mitigation Count')
    label = 'Package Watchdog - Monitored Packages'
    data_list, sources = [], []
    for path, relative, data in _files(context, label):
        root = _root(path, data, label, relative)
        if root is None:
            continue
        if root.tag != 'package-watchdog':
            logfunc(f'{label}: {relative} not read: unexpected root')
            continue
        rows = []
        for observer in root.findall('observer'):
            name = observer.get('name', '')
            count = observer.get('mitigation-count', '')
            packages = observer.findall('package')
            if count and not packages:
                rows.append((name, '', '', '', '', '', '', count))
            for package in packages:
                calls = package.get('mitigation-calls')
                total = '' if calls is None else sum(1 for call in calls.split(',') if call.strip())
                rows.append((name, package.get('name', ''), package.get('duration', ''),
                             package.get('health-check-duration', ''), package.get('passed-health-check', ''),
                             calls or '', total, count))
        if rows:
            sources.append(path)
        data_list.extend(rows)
    return data_headers, data_list, '\n'.join(sources)
