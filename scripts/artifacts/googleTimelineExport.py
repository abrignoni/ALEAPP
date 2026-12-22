"""Google Timeline export: the JSON file Android writes when Timeline is exported by hand
on the device, from the location settings.

The export is a way to obtain Timeline from a device without root. The Play services
stores read by googleOdlh, gmsSemlocTransient and appSemloc need a full file system
extraction. The file is picked out by its content, because its name depends on the device
language and on whoever saved it.
"""

__artifacts_v2__ = {
    "googleTimelineExportVisits": {
        "name": "Google Timeline Export - Visits",
        "description": "Visit segments of a Google Timeline export (semanticSegments with a "
                       "visit): start and end time, the place the visit was assigned to (Place ID,"
                       " semantic type such as HOME, INFERRED_WORK or UNKNOWN, and its location) "
                       "and the two probabilities stored with it.",
        "author": "@Maxitelmo, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Read from the JSON file written when Timeline is exported by hand from the "
                 "location settings of the device, which needs neither root nor a computer. The "
                 "file name follows the device language (Rutas on the tested device, set to "
                 "Spanish) and can be changed when saving, so a file is looked for under any "
                 "Download folder and by names starting with Timeline or Rutas, and is read only "
                 "when its content is an export. An export saved elsewhere under another name "
                 "may not be found; place it in a folder named Download in the input. The layout "
                 "was checked on the exports of two accounts of one Android 16 device, a private "
                 "sample; the second held only rawSignals and an empty userLocationProfile, so "
                 "an export can lack sections. Times are converted to UTC from the offset in "
                 "each time text, and the (as recorded) columns keep that text. The UTC Offset "
                 "Minutes columns are separate fields of the export. On the checked export every "
                 "time text carried the same offset, also on the few segments whose UTC Offset "
                 "Minutes differed, so the text is not necessarily the local time at the place. "
                 "Each export is reported. When the rows come from more than one, a Source File "
                 "column names the export of each row; when only one of several files gave rows, "
                 "the log names it. A byte-identical copy in the "
                 "storage of the same Android user gives no rows of its own; its path is listed "
                 "with the source files and in the log. Place Probability is visit.topCandidate.probability and Visit "
                 "Probability is visit.probability. The meaning of Hierarchy Level and Timeless "
                 "Visit is not established; Timeless Visit was empty on nearly every row of the "
                 "checked export. The iOS Google Maps export and the Takeout files "
                 "(Records.json, Semantic Location History) use other layouts and are not read. "
                 "No export was found on six public test images (hickman_a13, pixel3_a12, "
                 "kevin_pocox7_a15, russell_pixel6a_a13, pixel7a_a14 and anne_a15).",
        "paths": ("*/Timeline*.json", "*/Rutas*.json", "*/Download/*.json"),
        "output_types": "all",
        "artifact_icon": "map-pin",
    },
    "googleTimelineExportActivities": {
        "name": "Google Timeline Export - Activities",
        "description": "Activity segments of a Google Timeline export (semanticSegments with an "
                       "activity): start and end time, start and end coordinates, the activity "
                       "type assigned (such as WALKING or IN_PASSENGER_VEHICLE), distance, "
                       "probabilities and, where stored, a parking location.",
        "author": "@Maxitelmo, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Read from the same export file as Google Timeline Export - Visits, whose notes "
                 "say how the export is made and found and what is not read. The layout was "
                 "checked on the exports of two accounts of one Android 16 device, a private "
                 "sample; the second held only rawSignals and an empty userLocationProfile, so "
                 "an export can lack sections. On the checked export every time text carried the "
                 "same offset, also on the few segments whose UTC Offset Minutes differed, so "
                 "the text is not necessarily the local time at the place. Distance (m) is "
                 "distanceMeters. Type Probability is activity.topCandidate.probability and "
                 "Activity Probability is activity.probability, which not every activity holds. "
                 "On the checked export Type Probability was 0.0 on most activities, all of them "
                 "without an Activity Probability; what 0.0 means there is not established. The "
                 "Parking columns are filled only where the export holds activity.parking.",
        "paths": ("*/Timeline*.json", "*/Rutas*.json", "*/Download/*.json"),
        "output_types": "standard",
        "artifact_icon": "navigation",
    },
    "googleTimelineExportPathPoints": {
        "name": "Google Timeline Export - Path Points",
        "description": "Points of the timelinePath segments of a Google Timeline export: one row "
                       "per point, with its own time and coordinates, and the start and end of the"
                       " segment it belongs to.",
        "author": "@Maxitelmo, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Read from the same export file as Google Timeline Export - Visits, whose notes "
                 "say how the export is made and found and what is not read. The layout was "
                 "checked on the exports of two accounts of one Android 16 device, a private "
                 "sample; the second held only rawSignals and an empty userLocationProfile, so "
                 "an export can lack sections. Point Index counts from 0 within its segment. A "
                 "table above the HTML row limit is left off the HTML page and kept in the TSV, "
                 "KML and LAVA outputs.",
        "paths": ("*/Timeline*.json", "*/Rutas*.json", "*/Download/*.json"),
        "output_types": "all",
        "artifact_icon": "route",
    },
    "googleTimelineExportTrips": {
        "name": "Google Timeline Export - Trip Summaries",
        "description": "timelineMemory segments of a Google Timeline export: trips Google "
                       "summarised, with start and end time, the Place IDs of the destinations and"
                       " the distance from origin. They carry no coordinates.",
        "author": "@Maxitelmo, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Read from the same export file as Google Timeline Export - Visits, whose notes "
                 "say how the export is made and found and what is not read. The layout was "
                 "checked on the exports of two accounts of one Android 16 device, a private "
                 "sample; the second held only rawSignals and an empty userLocationProfile, so "
                 "an export can lack sections. Distance From Origin (km) is "
                 "distanceFromOriginKms. Most destination Place IDs of the checked export did "
                 "not appear in its visits, so they have no location in the file. Start UTC "
                 "Offset Minutes and End UTC Offset Minutes were identical on every row of the "
                 "checked export, and some rows held neither.",
        "paths": ("*/Timeline*.json", "*/Rutas*.json", "*/Download/*.json"),
        "output_types": "standard",
        "artifact_icon": "map",
    },
    "googleTimelineExportRawPositions": {
        "name": "Google Timeline Export - Raw Positions",
        "description": "Position records in the rawSignals of a Google Timeline export: time, "
                       "coordinates, accuracy, altitude, speed and the source Google gives (GPS, "
                       "WIFI, CELL and others).",
        "author": "@Maxitelmo, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Read from the same export file as Google Timeline Export - Visits, whose notes "
                 "say how the export is made and found and what is not read. The layout was "
                 "checked on the exports of two accounts of one Android 16 device, a private "
                 "sample; the second held only rawSignals and an empty userLocationProfile, so "
                 "an export can lack sections. On that device every raw signal of the second "
                 "account's export was also in the first account's, so an entry found in more "
                 "than one export is reported once, under the first, and an Also In "
                 "column, shown only when a row has a value in it, names the others. "
                 "Entries repeated within one export are kept. Accuracy, altitude and speed are "
                 "accuracyMeters, altitudeMeters and speedMetersPerSecond.",
        "paths": ("*/Timeline*.json", "*/Rutas*.json", "*/Download/*.json"),
        "output_types": "all",
        "artifact_icon": "map-pin",
    },
    "googleTimelineExportRawActivity": {
        "name": "Google Timeline Export - Raw Activity Records",
        "description": "activityRecord entries in the rawSignals of a Google Timeline export: the "
                       "time and the probable activities with their confidence.",
        "author": "@Maxitelmo, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Read from the same export file as Google Timeline Export - Visits, whose notes "
                 "say how the export is made and found and what is not read. The layout was "
                 "checked on the exports of two accounts of one Android 16 device, a private "
                 "sample; the second held only rawSignals and an empty userLocationProfile, so "
                 "an export can lack sections. On that device every raw signal of the second "
                 "account's export was also in the first account's, so an entry found in more "
                 "than one export is reported once, under the first, and an Also In "
                 "column, shown only when a row has a value in it, names the others. "
                 "Entries repeated within one export are kept. Top Activity is the probable "
                 "activity with the highest confidence; when several share it, the first in "
                 "stored order. Probable Activities lists all of them.",
        "paths": ("*/Timeline*.json", "*/Rutas*.json", "*/Download/*.json"),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "googleTimelineExportRawWifi": {
        "name": "Google Timeline Export - Raw Wi-Fi Scans",
        "description": "wifiScan entries in the rawSignals of a Google Timeline export: the "
                       "delivery time and the access points seen, by MAC address and signal "
                       "strength.",
        "author": "@Maxitelmo, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Read from the same export file as Google Timeline Export - Visits, whose notes "
                 "say how the export is made and found and what is not read. The layout was "
                 "checked on the exports of two accounts of one Android 16 device, a private "
                 "sample; the second held only rawSignals and an empty userLocationProfile, so "
                 "an export can lack sections. On that device every raw signal of the second "
                 "account's export was also in the first account's, so an entry found in more "
                 "than one export is reported once, under the first, and an Also In "
                 "column, shown only when a row has a value in it, names the others. "
                 "Entries repeated within one export are kept. The export stores each MAC "
                 "address as an integer, shown here as six hexadecimal bytes. RSSI is rawRssi. A "
                 "scan stored without devicesRecords has an Access Point Count of 0.",
        "paths": ("*/Timeline*.json", "*/Rutas*.json", "*/Download/*.json"),
        "output_types": "standard",
        "artifact_icon": "wifi",
    },
    "googleTimelineExportFrequentPlaces": {
        "name": "Google Timeline Export - Frequent Places",
        "description": "userLocationProfile.frequentPlaces of a Google Timeline export: Place ID, "
                       "location and, where Google assigned one, a label such as HOME or WORK.",
        "author": "@Maxitelmo, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Read from the same export file as Google Timeline Export - Visits, whose notes "
                 "say how the export is made and found and what is not read. The layout was "
                 "checked on the exports of two accounts of one Android 16 device, a private "
                 "sample; the second held only rawSignals and an empty userLocationProfile, so "
                 "an export can lack sections. The profile carries no time. Label is empty where "
                 "the export holds none. userLocationProfile.persona (travel mode affinities) is "
                 "not reported: it has no time or place.",
        "paths": ("*/Timeline*.json", "*/Rutas*.json", "*/Download/*.json"),
        "output_types": ["html", "tsv", "lava", "kml"],
        "artifact_icon": "home",
    },
    "googleTimelineExportFrequentTrips": {
        "name": "Google Timeline Export - Frequent Trips",
        "description": "userLocationProfile.frequentTrips of a Google Timeline export: the Place "
                       "IDs of the waypoints, start, end and duration in minutes, the commute "
                       "direction, the travel mode distribution and a confidence.",
        "author": "@Maxitelmo, Claude",
        "creation_date": "2026-12-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Read from the same export file as Google Timeline Export - Visits, whose notes "
                 "say how the export is made and found and what is not read. The layout was "
                 "checked on the exports of two accounts of one Android 16 device, a private "
                 "sample; the second held only rawSignals and an empty userLocationProfile, so "
                 "an export can lack sections. Start Minutes and End Minutes are "
                 "startTimeMinutes and endTimeMinutes; what they count from is not established. "
                 "The profile carries no date for these trips.",
        "paths": ("*/Timeline*.json", "*/Rutas*.json", "*/Download/*.json"),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "trending-up",
    },
}

import collections
import datetime
import hashlib
import json
import os
import re

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

_SNIFF_BYTES = 64 * 1024
_SECTIONS = ('semanticSegments', 'rawSignals', 'userLocationProfile')
_TOP_KEY = re.compile(rf'"(?:{"|".join(_SECTIONS)})"\s*:')
_NUMBER = r'(-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)'
_LAT_LNG = re.compile(rf'\s*(?:geo:)?\s*{_NUMBER}\s*°?\s*,\s*{_NUMBER}\s*°?\s*')
_KINDS = {
    'semanticSegments': ('visit', 'activity', 'timelinePath', 'timelineMemory'),
    'rawSignals': ('position', 'activityRecord', 'wifiScan'),
}
_SHARED_USER = re.compile(r'(?:^|/)(?:media|emulated)/(\d+)/')

# Every matched file by path, size and modified time, None when it is not an export, so that each is parsed
# once for the nine artifacts.
_cache = {}
_digests = {}
_logged = set()


def _log_once(message):
    if message not in _logged:
        _logged.add(message)
        logfunc(message)


def _looks_like_export(path):
    with open(path, 'rb') as handle:
        head = handle.read(_SNIFF_BYTES)
    text = head.decode('utf-8', 'ignore').lstrip('﻿ \t\r\n')
    return text.startswith('{') and bool(_TOP_KEY.search(text))


def _file_key(path):
    stat = os.stat(path)
    return path, stat.st_size, stat.st_mtime_ns


def _load(path):
    """The export as a dict, or None when the file is not one or does not parse.

    A file that could not be read is logged and not kept as None, so it is tried again.
    """
    name = os.path.basename(path)
    try:
        key = _file_key(path)
        if key in _cache:
            return _cache[key]
        doc = None
        if _looks_like_export(path):
            with open(path, 'r', encoding='utf-8-sig') as handle:
                parsed = json.load(handle)
            if isinstance(parsed, dict) and any(section in parsed for section in _SECTIONS):
                doc = parsed
    except OSError as ex:
        _log_once(f'Google Timeline Export: could not read {name}, so whether it is an export '
                  f'is not known: {type(ex).__name__}: {ex.strerror}')
        return None
    except (ValueError, RecursionError) as ex:
        logfunc(f'Google Timeline Export: could not parse {name}: {type(ex).__name__}: {ex}')
    _cache[key] = doc
    return doc


def _digest(path):
    key = _file_key(path)
    if key not in _digests:
        hasher = hashlib.sha256()
        with open(path, 'rb') as handle:
            for block in iter(lambda: handle.read(1 << 20), b''):
                hasher.update(block)
        _digests[key] = hasher.hexdigest()
    return _digests[key]


def _user(relative):
    """The Android user whose storage holds the path; /sdcard names none and is taken as 0."""
    match = _SHARED_USER.search(relative.replace('\\', '/'))
    return match.group(1) if match else android_user(relative) or '0'


def _exports(context):
    """((path, relative path) of each export to report, the paths of all exports found).

    A file byte-identical to one already taken for the same Android user gives no rows:
    shared storage reaches the same file as /sdcard, /storage/emulated/0 and /data/media/0,
    which the storage view collapse does not join. Its path stays among the source files.
    """
    found = []
    sources = []
    seen = {}
    for path in unique_files(context):
        if not path.lower().endswith('.json'):
            continue
        if _load(path) is None:
            continue
        relative = context.get_relative_path(path)
        sources.append(path)
        try:
            digest = (_digest(path), _user(relative))
        except OSError:
            digest = None
        if digest is not None and digest in seen:
            _log_once(f'Google Timeline Export: {relative} is byte-identical to '
                      f'{seen[digest]}; its rows are reported once, under {seen[digest]}')
            continue
        if digest is not None:
            seen[digest] = relative
        found.append((path, relative))
    return found, '\n'.join(sources)


def _doc(path):
    return _load(path) or {}


def _list(value):
    return value if isinstance(value, list) else []


def _dict(value):
    return value if isinstance(value, dict) else {}


def _get(node, *keys):
    for key in keys:
        if not isinstance(node, dict):
            return ''
        node = node.get(key)
    return '' if node is None else node


class _Counts:
    """Entries and values that could not be read, logged once per artifact."""

    def __init__(self, artifact):
        self.artifact = artifact
        self.skipped = 0
        self.times = 0
        self.coordinates = 0

    def only(self, values, kind=dict):
        """The values of the given type. Any other holds nothing to report and is counted,
        and so is a value found where the list should be. An absent list is not."""
        if not isinstance(values, list):
            self.skipped += values is not None
            return []
        kept = [value for value in values if isinstance(value, kind)]
        self.skipped += len(values) - len(kept)
        return kept

    def entries(self, path, section, name):
        """The entries of a section holding name, with a value of the type it should have."""
        entries = _doc(path).get(section)
        if not isinstance(entries, list):
            self.skipped += entries is not None
            return []
        holders = [entry for entry in entries
                   if isinstance(entry, dict) and name in entry]
        expected = list if name == 'timelinePath' else dict
        kept = [entry for entry in holders if isinstance(entry[name], expected)]
        self.skipped += len(holders) - len(kept)
        return kept

    def time(self, text):
        moment = _utc(text)
        if text not in ('', None) and moment == '':
            self.times += 1
        return moment

    def lat_lng(self, text):
        pair = _lat_lng(text)
        if text not in ('', None) and pair == ('', ''):
            self.coordinates += 1
        return pair

    def log(self, relative):
        if self.skipped:
            logfunc(f'{self.artifact}: {self.skipped} entr(y/ies) in {relative} did not have the '
                    'expected form and are not reported')
        if self.times:
            logfunc(f'{self.artifact}: {self.times} time value(s) in {relative} were not '
                    'ISO 8601 with an offset; their UTC column is empty')
        if self.coordinates:
            logfunc(f'{self.artifact}: {self.coordinates} coordinate value(s) in {relative} '
                    'were not in a recognised form; Latitude and Longitude are empty')
        self.skipped = self.times = self.coordinates = 0


def _utc(text):
    """UTC datetime for an ISO 8601 time with an offset, else ''."""
    if not isinstance(text, str) or not text:
        return ''
    try:
        moment = datetime.datetime.fromisoformat(text.replace('Z', '+00:00'))
        return moment.astimezone(datetime.timezone.utc) if moment.tzinfo else ''
    except (ValueError, OverflowError):
        return ''


def _lat_lng(text):
    if not isinstance(text, str):
        return '', ''
    match = _LAT_LNG.fullmatch(text)
    if not match:
        return '', ''
    lat, lng = float(match.group(1)), float(match.group(2))
    if not (-90 <= lat <= 90 and -180 <= lng <= 180):
        return '', ''
    return lat, lng


def _mac(value):
    if isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 0xFFFFFFFFFFFF:
        return ':'.join(f'{(value >> shift) & 0xFF:02x}' for shift in range(40, -8, -8))
    return f'{value} (as stored)'


def _log_unknown(path, relative, section):
    """Log the entries of a section of no known kind, so that a new kind is not lost in silence."""
    unknown = sum(1 for entry in _list(_doc(path).get(section))
                  if not isinstance(entry, dict) or not any(k in entry for k in _KINDS[section]))
    if unknown:
        logfunc(f'Google Timeline Export: {unknown} {section} entr(y/ies) in {relative} hold '
                f'none of {", ".join(_KINDS[section])} and are not reported')


def _device_signals(exports, kind, counts):
    """(signal, relative path, other exports holding it) for the rawSignals entries of kind.

    On the checked device the second account's export repeated the first account's signals.
    A signal identical in more than one export is reported once, under the first export
    holding it, and the others are named. One export can hold the same signal several times:
    its first occurrence is matched with the first in the others, its second with the second,
    so the rows are as many as in the export that repeats it most, whatever the file order.
    """
    holders = {}
    per_export = []
    for path, relative in exports:
        times_seen = collections.Counter()
        entries = []
        for entry in counts.entries(path, 'rawSignals', kind):
            signal = entry[kind]
            text = json.dumps(signal, sort_keys=True)
            key = (text, times_seen[text])
            times_seen[text] += 1
            holders.setdefault(key, []).append(relative)
            entries.append((key, signal))
        per_export.append((relative, entries))
    repeated = 0
    for relative, entries in per_export:
        for key, signal in entries:
            first, *others = holders[key]
            if first != relative:
                repeated += 1
                continue
            yield signal, relative, ', '.join(others)
    if repeated:
        logfunc(f'Google Timeline Export: {repeated} {kind} entr(y/ies) repeated a signal of an '
                'earlier export and were reported once')


def _names(exports):
    return ', '.join(relative for _, relative in exports)


def _profile(path, key, counts):
    profile = _doc(path).get('userLocationProfile')
    if not isinstance(profile, dict):
        counts.skipped += profile is not None
        return []
    return counts.only(profile.get(key))


def _finish(artifact, headers, rows, sources, also_in=False):
    """Add the columns that differ between rows. Each row ends in the export it comes from
    and, with also_in, the other exports holding it. Source File is added when the rows come
    from more than one export, and Also In when a row has a value in it."""
    source = len(headers)
    keep = list(range(source))
    exports = {row[source] for row in rows}
    if len(exports) > 1:
        headers += ('Source File',)
        keep.append(source)
    elif exports and '\n' in sources:
        _log_once(f'{artifact}: every row comes from {exports.pop()}')
    if also_in and any(row[source + 1] for row in rows):
        headers += ('Also In',)
        keep.append(source + 1)
    return headers, [tuple(row[index] for index in keep) for row in rows], sources


def _segment_times(segment, counts):
    return (counts.time(segment.get('startTime')), counts.time(segment.get('endTime')),
            _get(segment, 'startTime'), _get(segment, 'endTime'),
            _get(segment, 'startTimeTimezoneUtcOffsetMinutes'),
            _get(segment, 'endTimeTimezoneUtcOffsetMinutes'))


@artifact_processor
def googleTimelineExportVisits(context):
    counts = _Counts('Google Timeline Export - Visits')
    data_list = []
    exports, sources = _exports(context)
    for path, relative in exports:
        _log_unknown(path, relative, 'semanticSegments')
        for segment in counts.entries(path, 'semanticSegments', 'visit'):
            visit = segment['visit']
            candidate = _dict(visit.get('topCandidate'))
            lat, lng = counts.lat_lng(_get(candidate, 'placeLocation', 'latLng'))
            data_list.append((
                *_segment_times(segment, counts),
                _get(candidate, 'semanticType'), _get(candidate, 'placeId'), lat, lng,
                _get(candidate, 'probability'), _get(visit, 'probability'),
                _get(visit, 'hierarchyLevel'), _get(visit, 'isTimelessVisit'), relative))
        counts.log(relative)
    data_headers = (
        ('Start Time', 'datetime'), ('End Time', 'datetime'),
        'Start Time (as recorded)', 'End Time (as recorded)',
        ('Start UTC Offset Minutes', 'number'), ('End UTC Offset Minutes', 'number'),
        'Semantic Type', 'Place ID', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        ('Place Probability', 'number'), ('Visit Probability', 'number'), 'Hierarchy Level', 'Timeless Visit')
    return _finish(counts.artifact, data_headers, data_list, sources)


@artifact_processor
def googleTimelineExportActivities(context):
    counts = _Counts('Google Timeline Export - Activities')
    data_list = []
    exports, sources = _exports(context)
    for path, relative in exports:
        for segment in counts.entries(path, 'semanticSegments', 'activity'):
            activity = segment['activity']
            candidate = _dict(activity.get('topCandidate'))
            parking = _dict(activity.get('parking'))
            start = counts.lat_lng(_get(activity, 'start', 'latLng'))
            end = counts.lat_lng(_get(activity, 'end', 'latLng'))
            park = counts.lat_lng(_get(parking, 'location', 'latLng'))
            begin, finish, *recorded = _segment_times(segment, counts)
            data_list.append((
                begin, finish, counts.time(parking.get('startTime')), *recorded,
                _get(candidate, 'type'), _get(activity, 'distanceMeters'),
                *start, *end,
                _get(candidate, 'probability'), _get(activity, 'probability'),
                *park, relative))
        counts.log(relative)
    data_headers = (
        ('Start Time', 'datetime'), ('End Time', 'datetime'), ('Parking Start Time', 'datetime'),
        'Start Time (as recorded)', 'End Time (as recorded)',
        ('Start UTC Offset Minutes', 'number'), ('End UTC Offset Minutes', 'number'),
        'Activity Type', ('Distance (m)', 'number'),
        ('Start Latitude', 'latitude'), ('Start Longitude', 'longitude'),
        ('End Latitude', 'latitude'), ('End Longitude', 'longitude'),
        ('Type Probability', 'number'), ('Activity Probability', 'number'),
        ('Parking Latitude', 'latitude'), ('Parking Longitude', 'longitude'))
    return _finish(counts.artifact, data_headers, data_list, sources)


@artifact_processor
def googleTimelineExportPathPoints(context):
    counts = _Counts('Google Timeline Export - Path Points')
    data_list = []
    exports, sources = _exports(context)
    for path, relative in exports:
        for segment in counts.entries(path, 'semanticSegments', 'timelinePath'):
            start = counts.time(segment.get('startTime'))
            end = counts.time(segment.get('endTime'))
            counts.only(segment['timelinePath'])
            for index, point in enumerate(segment['timelinePath']):
                if not isinstance(point, dict):
                    continue
                lat, lng = counts.lat_lng(_get(point, 'point'))
                data_list.append((counts.time(point.get('time')), start, end,
                                  _get(point, 'time'), lat, lng, index, relative))
        counts.log(relative)
    data_headers = (
        ('Point Time', 'datetime'), ('Segment Start Time', 'datetime'),
        ('Segment End Time', 'datetime'), 'Point Time (as recorded)',
        ('Latitude', 'latitude'), ('Longitude', 'longitude'), ('Point Index', 'number'))
    return _finish(counts.artifact, data_headers, data_list, sources)


@artifact_processor
def googleTimelineExportTrips(context):
    counts = _Counts('Google Timeline Export - Trip Summaries')
    data_list = []
    exports, sources = _exports(context)
    for path, relative in exports:
        for segment in counts.entries(path, 'semanticSegments', 'timelineMemory'):
            trip = segment['timelineMemory'].get('trip')
            if not isinstance(trip, dict):
                counts.skipped += 1
                continue
            stored = trip.get('destinations')
            destinations = [str(_get(d, 'identifier', 'placeId'))
                            for d in counts.only(stored)]
            data_list.append((
                *_segment_times(segment, counts),
                _get(trip, 'distanceFromOriginKms'),
                len(destinations) if isinstance(stored, (list, type(None))) else '',
                ', '.join(destinations), relative))
        counts.log(relative)
    data_headers = (
        ('Start Time', 'datetime'), ('End Time', 'datetime'),
        'Start Time (as recorded)', 'End Time (as recorded)',
        ('Start UTC Offset Minutes', 'number'), ('End UTC Offset Minutes', 'number'),
        ('Distance From Origin (km)', 'number'), ('Destination Count', 'number'), 'Destination Place IDs')
    return _finish(counts.artifact, data_headers, data_list, sources)


@artifact_processor
def googleTimelineExportRawPositions(context):
    counts = _Counts('Google Timeline Export - Raw Positions')
    data_list = []
    exports, sources = _exports(context)
    for path, relative in exports:
        _log_unknown(path, relative, 'rawSignals')
    for position, relative, also_in in _device_signals(exports, 'position', counts):
        # The export spells this key LatLng here and latLng in semanticSegments.
        text = position.get('LatLng', position.get('latLng'))
        lat, lng = counts.lat_lng(text if text is not None else '')
        data_list.append((
            counts.time(position.get('timestamp')), lat, lng,
            _get(position, 'timestamp'), _get(position, 'accuracyMeters'),
            _get(position, 'altitudeMeters'), _get(position, 'speedMetersPerSecond'),
            _get(position, 'source'), relative, also_in))
    counts.log(_names(exports))
    data_headers = (('Timestamp', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
               'Timestamp (as recorded)', ('Accuracy (m)', 'number'), ('Altitude (m)', 'number'), ('Speed (m/s)', 'number'),
               'Source')
    return _finish(counts.artifact, data_headers, data_list, sources, also_in=True)


@artifact_processor
def googleTimelineExportRawActivity(context):
    counts = _Counts('Google Timeline Export - Raw Activity Records')
    data_list = []
    exports, sources = _exports(context)
    for record, relative, also_in in _device_signals(exports, 'activityRecord', counts):
        pairs = [(_get(a, 'type'), _get(a, 'confidence'))
                 for a in counts.only(record.get('probableActivities'))]
        ranked = [p for p in pairs if isinstance(p[1], (int, float))
                  and not isinstance(p[1], bool)]
        top_type, top_conf = max(ranked, key=lambda p: p[1]) if ranked else ('', '')
        listing = ', '.join(f'{kind} {conf}' for kind, conf in pairs)
        data_list.append((counts.time(record.get('timestamp')), _get(record, 'timestamp'),
                          top_type, top_conf, listing, relative, also_in))
    counts.log(_names(exports))
    data_headers = (('Timestamp', 'datetime'), 'Timestamp (as recorded)', 'Top Activity',
               ('Top Confidence', 'number'), 'Probable Activities')
    return _finish(counts.artifact, data_headers, data_list, sources, also_in=True)


@artifact_processor
def googleTimelineExportRawWifi(context):
    counts = _Counts('Google Timeline Export - Raw Wi-Fi Scans')
    data_list = []
    exports, sources = _exports(context)
    for scan, relative, also_in in _device_signals(exports, 'wifiScan', counts):
        records = scan.get('devicesRecords')
        devices = counts.only(records)
        found = len(devices) if records is None or isinstance(records, list) else ''
        listing = ', '.join(f'{_mac(d.get("mac"))} {_get(d, "rawRssi")}' for d in devices)
        data_list.append((counts.time(scan.get('deliveryTime')),
                          _get(scan, 'deliveryTime'), found, listing, relative, also_in))
    counts.log(_names(exports))
    data_headers = (('Delivery Time', 'datetime'), 'Delivery Time (as recorded)',
               ('Access Point Count', 'number'), 'Access Points (MAC RSSI)')
    return _finish(counts.artifact, data_headers, data_list, sources, also_in=True)


@artifact_processor
def googleTimelineExportFrequentPlaces(context):
    counts = _Counts('Google Timeline Export - Frequent Places')
    data_list = []
    exports, sources = _exports(context)
    for path, relative in exports:
        for place in _profile(path, 'frequentPlaces', counts):
            lat, lng = counts.lat_lng(_get(place, 'placeLocation'))
            data_list.append((_get(place, 'placeId'), _get(place, 'label'), lat, lng, relative))
        counts.log(relative)
    data_headers = ('Place ID', 'Label', ('Latitude', 'latitude'), ('Longitude', 'longitude'))
    return _finish(counts.artifact, data_headers, data_list, sources)


@artifact_processor
def googleTimelineExportFrequentTrips(context):
    counts = _Counts('Google Timeline Export - Frequent Trips')
    data_list = []
    exports, sources = _exports(context)
    for path, relative in exports:
        for trip in _profile(path, 'frequentTrips', counts):
            waypoints = counts.only(trip.get('waypointIds'), str)
            modes = ', '.join(f'{_get(m, "mode")} {_get(m, "rate")}'
                              for m in counts.only(trip.get('modeDistribution')))
            data_list.append((
                ', '.join(waypoints), _get(trip, 'startTimeMinutes'),
                _get(trip, 'endTimeMinutes'), _get(trip, 'durationMinutes'),
                _get(trip, 'commuteDirection'), modes, _get(trip, 'confidence'), relative))
        counts.log(relative)
    data_headers = ('Waypoint Place IDs', ('Start Minutes (as stored)', 'number'), ('End Minutes (as stored)', 'number'),
               ('Duration (minutes)', 'number'), 'Commute Direction', 'Mode Distribution', ('Confidence', 'number'))
    return _finish(counts.artifact, data_headers, data_list, sources)
