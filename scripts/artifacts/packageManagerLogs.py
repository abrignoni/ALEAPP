__artifacts_v2__ = {
    "packageManagerCriticalLog": {
        "name": "Package Manager - Critical Log",
        "description": "Entries of the package manager critical-info log uiderrors.txt, with the time as the device "
                       "printed it",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "One row per entry. PackageManagerServiceUtils.logCriticalInfo (AOSP android-12.0.0_r1) appends "
                 "println(dateString + ': ' + msg) to data/system/uiderrors.txt, dateString from new "
                 "SimpleDateFormat() over System.currentTimeMillis(): the default short date and time of the "
                 "device locale, in the device time zone, with no zone written. Time (as stored) is "
                 "therefore kept as text and not converted. An entry starts at a line beginning with a date, a "
                 "time and ': '; a line that does not is kept with the entry above it (a message holding line "
                 "breaks), and Lines counts the lines of the entry; such a line before any entry is a row of its "
                 "own with Time blank. A blank line is kept only between an entry and a later continuation line "
                 "of it; the log of the run gives the input lines, the rows and the blank lines not kept. Kind is "
                 "the message up to its first ': '. Line is the line number of the entry in the file. What a "
                 "message means is said by the code that logs it, not by this module. A locale that prints the "
                 "date in another form gives rows with Time blank and the whole line as Message. Run on the seven "
                 "public images (sample_data): galaxys10_a10 (Android 10) printed year-month-day with seconds "
                 "and milliseconds, the others month/day/year with hours and minutes; other locales and vendor "
                 "builds are unverified.",
        "paths": ('*/data/system/uiderrors.txt',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "file-text",
        "sample_data": {
            "pixel3_a11": "Android 11 | 197 rows",
            "pixel3_a12": "Android 12 | 64 rows",
            "hickman_a13": "Android 13 | 514 rows",
            "userb2_a13": "Android 13 | 495 rows",
            "samsunga53_a14": "Android 14 | 458 rows",
            "pixel7a_a14": "Android 14 | 61 rows",
            "galaxys10_a10": "Android 10 | 624 rows",
        },
    },
    "packageWatchdog": {
        "name": "Package Watchdog - Monitored Packages",
        "description": "Packages monitored by the PackageWatchdog observers with their remaining monitoring time, "
                       "health check state and mitigation calls",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "One row per package element under an observer element of package-watchdog.xml (ABX or plain "
                 "XML). PackageWatchdog.java (AOSP android-12.0.0_r1, saveToFile and MonitoredPackage.writeLocked): "
                 "the root carries version; observer carries name; package carries name, duration (the remaining "
                 "uptime to monitor the package, ms), health-check-duration (ms; Long.MAX_VALUE until a health "
                 "check duration is set), passed-health-check and mitigation-calls (each call time in uptime ms "
                 "minus the uptime when the file was saved). The uptime offsets are not turned into clock times: "
                 "the file holds no reference time, so the artifact is not on the timeline. An attribute or "
                 "element the source does not name is kept in Other (as stored): an unknown child of the root or "
                 "of an observer as a row of its own, an unknown attribute or nested element of a package in that "
                 "package's row; an element is kept whole, as XML with its text and descendants. A listed package is "
                 "under watch, which by itself says nothing about a crash or a "
                 "rollback. Run on the seven public images (sample_data); vendor builds other than Samsung are "
                 "unverified.",
        "paths": ('*/data/system/package-watchdog.xml',),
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

import json
import re
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import abxread, artifact_processor, logfunc

_ENTRY = re.compile(r'^(?P<time>\d{1,4}[./-]\d{1,2}[./-]\d{1,4},?\s+\D{0,6}\d{1,2}[:.]\d{2}(?:[:.]\d{2}(?:\.\d{1,3})?)?'
                    r'(?:\s?[^\s\d:][^:\d]{0,7})?): (?P<msg>.*)$')
_WATCHDOG_ATTRS = ('name', 'duration', 'health-check-duration', 'passed-health-check', 'mitigation-calls')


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
    """[(time as stored, message, number of lines, first line number)], the input lines and the blank lines
    not kept."""
    lines = re.split(r'\r\n|\r|\n', text)  # not str.splitlines: it also splits on U+2028, VT and FF
    if lines[-1] == '':
        lines.pop()
    entries, pending, dropped = [], 0, 0
    for number, line in enumerate(lines, 1):
        if not line.strip():
            pending += 1  # kept only when a continuation line follows it
            continue
        match = _ENTRY.match(line)
        if match:
            entries.append([match.group('time'), match.group('msg'), 1, number, True])
        elif entries and entries[-1][4]:
            entries[-1][1] += '\n' * (pending + 1) + line
            entries[-1][2] += pending + 1
            pending = 0
            continue
        else:
            entries.append(['', line, 1, number, False])
        dropped, pending = dropped + pending, 0
    return [tuple(e[:4]) for e in entries], len(lines), dropped + pending


def kind(message):
    return message.split(': ', 1)[0].split('\n', 1)[0]


@artifact_processor
def packageManagerCriticalLog(context):
    data_headers = ('Time (as stored)', 'Kind', 'Message', 'Lines', 'Line')
    label = 'Package Manager - Critical Log'
    data_list, sources = [], []
    for path, relative, data in _files(context, label):
        rows, count, blank = parse_log(data.decode('utf-8', 'replace'))
        logfunc(f'{label}: {relative}: {count} lines, {len(rows)} rows, {blank} blank lines not kept')
        if rows:
            sources.append(path)
        data_list.extend((when, kind(msg), msg, lines, number) for when, msg, lines, number in rows)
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


def _other(element, known):
    extra = {k: v for k, v in element.attrib.items() if k not in known}
    return json.dumps(extra, ensure_ascii=False) if extra else ''


def _whole(element):
    """The element as stored: its attributes, text and descendants."""
    return ET.tostring(element, encoding='unicode').strip()


@artifact_processor
def packageWatchdog(context):
    data_headers = ('Version', 'Observer', 'Package',
                    'Remaining Duration (ms, as stored)', 'Health Check Duration (ms, as stored)',
                    'Passed Health Check', 'Mitigation Calls (uptime ms offsets, as stored)',
                    'Mitigation Calls (count)', 'Other (as stored)')
    label = 'Package Watchdog - Monitored Packages'
    data_list, sources = [], []
    for path, relative, data in _files(context, label):
        root = _root(path, data, label, relative)
        if root is None:
            continue
        rows = []
        version = root.get('version', '')
        extra_root = _other(root, ('version',))
        if root.tag != 'package-watchdog':
            # an unexpected document is kept whole and not read as observers and packages
            rows.append((version, '', '', '', '', '', '', '', _whole(root)))
        elif extra_root:
            rows.append((version, '', '', '', '', '', '', '', f'<{root.tag}> {extra_root}'))
        for observer in (root if root.tag == 'package-watchdog' else ()):
            if observer.tag != 'observer':
                rows.append((version, '', '', '', '', '', '', '', _whole(observer)))
                continue
            name = observer.get('name', '')
            extra = _other(observer, ('name',))
            if extra:
                rows.append((version, name, '', '', '', '', '', '', f'<observer> {extra}'))
            for package in observer:
                if package.tag != 'package':
                    rows.append((version, name, '', '', '', '', '', '', _whole(package)))
                    continue
                calls = package.get('mitigation-calls')
                parts = [_other(package, _WATCHDOG_ATTRS), (package.text or '').strip()] + [_whole(child) for child in package]
                rows.append((version, name, package.get('name', ''), package.get('duration', ''),
                                  package.get('health-check-duration', ''), package.get('passed-health-check', ''),
                                  calls or '', ('' if calls is None else len([c for c in calls.split(',') if c.strip()])),
                                  '; '.join(p for p in parts if p)))
        if rows:
            sources.append(path)
        data_list += rows
    return data_headers, data_list, '\n'.join(sources)
