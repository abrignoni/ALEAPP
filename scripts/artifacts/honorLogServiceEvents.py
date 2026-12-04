__artifacts_v2__ = {
    "honorHiViewEvents": {
        "name": "HONOR - HiView Events (LogService)",
        "description": "Events of the HONOR and Huawei HiView event log, read from the eventinfo files under "
                       "log/LogService and log/UserViewer and from the zip files kept there: event id, the time "
                       "recorded with the event, package fields and the other fields as recorded",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Each line of an eventinfo file is one JSON object; a line with Eventid and HappenTime is one row. "
                 "The other lines (one header object per file with Base, C1-C3, Cust, LogVersion, M1-M3, "
                 "ModuleVersion, OSVersion) are counted in the log and are not rows. Files are read where they lie "
                 "and inside the zip files under the same folders, to three zip levels, without writing anything. "
                 "The same line kept in more than one file (a log and the zip it was later packed into) is one row; "
                 "Copies counts the files holding it and Source File names the first, a zip member as "
                 "<zip>!/<member>. HappenTime is printed as yyyyMMddHHmmss without a zone and Ms as a number from "
                 "0 to 999, read here as its milliseconds. Happen Time (UTC) is that local time converted with "
                 "persist.sys.timezone from data/property/persistent_properties, and is empty when that property "
                 "is not in the extraction or two files give different values. Seen on a private sample, where "
                 "this was compared with the events that also carry SEND_TIME in Unix "
                 "milliseconds: Happen Time (UTC) was not earlier than SEND_TIME on any of them, most were within "
                 "a minute of it, fewer within the hour and some later; what the later ones record is not "
                 "established. The meaning of an Eventid is not published by the vendor, so no event is named: "
                 "Event ID is as recorded, and the summary artifact lists for each id the fields its events carry. "
                 "Package (as recorded) is the first of PKG, PACKAGENAME, PACKAGE, PN, APP and APPNAME present on "
                 "the line, and Package Field says which; PNAMEID and PVERSIONID are as recorded. The other fields "
                 "are in Other Fields as KEY=value, objects and lists as JSON. The log is written by the system, so "
                 "a row is not evidence that a person used the device or the app, and the files hold only what the "
                 "system kept: an absent event is not evidence that it did not happen. Not read: vibration_info, "
                 "wifi_flow_record, bt_flow_record, chr_flow_record and power_flow_record (comma or semicolon lists "
                 "with no published layout), the tombstone and watchdog texts, enginelog and the hiview_*.db quota "
                 "databases. The file layout was seen on a private sample; no public corpus image holds these "
                 "folders. A zip member larger than the size limit is logged and not read.",
        "paths": ('*/log/LogService/*', '*/log/UserViewer/*', '*/property/persistent_properties'),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "honorHiViewEventSummary": {
        "name": "HONOR - HiView Event Summary",
        "description": "One row per HiView event id: how many events, the first and last time recorded, the "
                       "fields the events carry and the packages they name",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Logs & Diagnostics",
        "notes": "Built from the rows of HONOR - HiView Events (LogService), with the same reading and the same "
                 "limits. Events counts distinct lines. Fields Recorded is the union of the keys of the id's "
                 "events, since the vendor does not publish what an id records. Packages lists the distinct "
                 "Package (as recorded) values, at most 20, with how many more there are.",
        "paths": ('*/log/LogService/*', '*/log/UserViewer/*', '*/property/persistent_properties'),
        "output_types": "standard",
        "artifact_icon": "list",
    },
}

import io
import json
import os
import zipfile

from scripts.android_boot_reason import StoreError, read_persistent_properties
from scripts.artifacts.storagePathViews import unique_files
from scripts.dumpstate_reader import ZoneClock
from scripts.ilapfuncs import artifact_processor, logfunc

ZONE_PROPERTY = 'persist.sys.timezone'
PACKAGE_FIELDS = ('PKG', 'PACKAGENAME', 'PACKAGE', 'PN', 'APP', 'APPNAME')
OWN_FIELDS = ('Eventid', 'HappenTime', 'Ms', 'PNAMEID', 'PVERSIONID')
ZIP_MAGIC = b'PK\x03\x04'
MAX_ZIP_DEPTH = 3
MAX_MEMBER_BYTES = 256 << 20
MAX_PACKAGES_LISTED = 20
LABEL = 'HONOR HiView'


def _zone(files):
    """persist.sys.timezone from the persistent_properties files, '' when absent or when two files disagree."""
    zones = set()
    for path in files:
        if os.path.basename(path) != 'persistent_properties':
            continue
        try:
            with open(path, 'rb') as f:
                records, _warning = read_persistent_properties(f.read())
        except (OSError, StoreError) as ex:
            logfunc(f'{LABEL}: {os.path.basename(path)} not read: {type(ex).__name__}')
            continue
        zones.update(r.value.strip() for r in records if r.name == ZONE_PROPERTY and r.value.strip())
    if len(zones) > 1:
        logfunc(f'{LABEL}: {len(zones)} different {ZONE_PROPERTY} values, no UTC time given')
        return ''
    return next(iter(zones), '')


def _is_eventinfo(name):
    return 'eventinfo' in os.path.basename(name).lower()


def _texts(label, data, depth=1):
    """(source label, bytes) of the eventinfo members of a zip, following zip members to MAX_ZIP_DEPTH levels."""
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except (zipfile.BadZipFile, ValueError) as ex:
        logfunc(f'{LABEL}: {label} not read: not a readable zip ({type(ex).__name__})')
        return
    with archive:
        for info in archive.infolist():
            if info.is_dir():
                continue
            inner = f'{label}!/{info.filename}'
            if info.file_size > MAX_MEMBER_BYTES:
                logfunc(f'{LABEL}: {inner} not read: larger than {MAX_MEMBER_BYTES} bytes')
                continue
            try:
                member = archive.read(info)
            except (zipfile.BadZipFile, RuntimeError, OSError, ValueError, NotImplementedError) as ex:
                logfunc(f'{LABEL}: {inner} not read: {type(ex).__name__}')
                continue
            if member[:4] == ZIP_MAGIC:
                if depth < MAX_ZIP_DEPTH:
                    yield from _texts(inner, member, depth + 1)
            elif _is_eventinfo(info.filename):
                yield inner, member


def _sources(context, files):
    """(source label, outer file, bytes) of each eventinfo text, loose or inside a zip."""
    for path in files:
        if os.path.basename(path) == 'persistent_properties' or not os.path.isfile(path):
            continue
        label = context.get_relative_path(path)
        try:
            with open(path, 'rb') as f:
                head = f.read(4)
                if head != ZIP_MAGIC and not _is_eventinfo(path):
                    continue
                data = head + f.read()
        except OSError as ex:
            logfunc(f'{LABEL}: {label} not read: {type(ex).__name__}')
            continue
        if data[:4] == ZIP_MAGIC:
            for inner, text in _texts(label, data):
                yield inner, path, text
        else:
            yield label, path, data


def _wall(happen, ms):
    """'YYYY-MM-DD HH:MM:SS.mmm' from HappenTime yyyyMMddHHmmss and Ms, '' when HappenTime is not that shape."""
    h = str(happen or '')
    if len(h) != 14 or not h.isdigit():
        return ''
    ms = str(ms if ms is not None else '')
    fraction = f'.{int(ms):03d}' if ms.isdigit() and int(ms) < 1000 else ''
    return f'{h[0:4]}-{h[4:6]}-{h[6:8]} {h[8:10]}:{h[10:12]}:{h[12:14]}{fraction}'


def _text(value):
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


def _events(context):
    """Rows sorted by local time, the field names of each row's event, and the outer files that gave rows."""
    files = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        files.append(file_found)
    files.sort()
    zone = _zone(files)
    clock = ZoneClock(zone)
    if not clock.known:
        logfunc(f'{LABEL}: no usable {ZONE_PROPERTY} in the extraction, Happen Time (UTC) left empty')
    seen = {}
    used = []
    headers = 0
    for label, outer, data in _sources(context, files):
        for line in data.decode('utf-8', 'replace').splitlines():
            line = line.strip()
            if not line:
                continue
            if line in seen:
                seen[line][1] += 1
                continue
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict) or 'Eventid' not in event or 'HappenTime' not in event:
                headers += 1
                continue
            seen[line] = [(label, event), 1]
            if outer not in used:
                used.append(outer)
    if headers:
        logfunc(f'{LABEL}: {headers} lines without Eventid and HappenTime (file headers) not reported')
    rows = []
    for (label, event), copies in seen.values():
        wall = _wall(event.get('HappenTime'), event.get('Ms'))
        utc = clock.to_utc(wall) if wall and clock.known else None
        field = next((k for k in PACKAGE_FIELDS if k in event), '')
        other = '; '.join(f'{k}={_text(v)}' for k, v in event.items() if k not in OWN_FIELDS and k != field)
        rows.append((utc or '', wall or _text(event.get('HappenTime')), zone if utc else '',
                     _text(event.get('Eventid')), _text(event[field]) if field else '', field,
                     _text(event.get('PNAMEID', '')), _text(event.get('PVERSIONID', '')), other, copies, label,
                     tuple(event)))
    rows.sort(key=lambda r: (r[1], r[3], r[10]))
    return [r[:-1] for r in rows], [r[-1] for r in rows], used


@artifact_processor
def honorHiViewEvents(context):
    data_headers = (('Happen Time (UTC)', 'datetime'), 'Happen Time (local, as recorded)', 'Time Zone Used',
                    'Event ID', 'Package (as recorded)', 'Package Field', 'PNAMEID', 'PVERSIONID', 'Other Fields',
                    'Copies', 'Source File')
    rows, _keys, used = _events(context)
    return data_headers, rows, '\n'.join(used)


@artifact_processor
def honorHiViewEventSummary(context):
    data_headers = (('First (UTC)', 'datetime'), ('Last (UTC)', 'datetime'), 'First (local, as recorded)',
                    'Last (local, as recorded)', 'Event ID', 'Events', 'Fields Recorded', 'Packages')
    rows, keys, used = _events(context)
    by_id = {}
    for row, fields in zip(rows, keys):
        entry = by_id.setdefault(row[3], {'n': 0, 'utc': [], 'local': [], 'fields': set(), 'packages': []})
        entry['n'] += 1
        if row[0]:
            entry['utc'].append(row[0])
        entry['local'].append(row[1])
        entry['fields'].update(fields)
        if row[4] and row[4] not in entry['packages']:
            entry['packages'].append(row[4])
    summary = []
    for event_id, e in sorted(by_id.items(), key=lambda x: (-x[1]['n'], x[0])):
        packages = e['packages'][:MAX_PACKAGES_LISTED]
        more = len(e['packages']) - len(packages)
        listed = ', '.join(packages) + (f' (and {more} more)' if more else '')
        summary.append((min(e['utc']) if e['utc'] else '', max(e['utc']) if e['utc'] else '', min(e['local']),
                        max(e['local']), event_id, e['n'], ', '.join(sorted(e['fields'])), listed))
    return data_headers, summary, '\n'.join(used)
