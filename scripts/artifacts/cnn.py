__artifacts_v2__ = {
    "cnnAndroidSearches": {
        "name": "CNN - Searches",
        "description": "Search terms the CNN app kept in its recent search list.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from files/datastore/search.preferences_pb, an Android DataStore preferences "
                 "file. The file is a protobuf in which each entry pairs a key with a typed value; the "
                 "recent_search key holds a JSON array of strings, which is decoded and reported one "
                 "term per row. Position is the term's index in that array as stored. The store "
                 "records no timestamp for a search, so there is nothing here to say when a term was "
                 "entered, and the list order is reported as stored rather than asserted to be "
                 "chronological. Repeated terms are reported as they appear because the app stores "
                 "them that way. A term is a value the app held under its recent_search key; it "
                 "does not establish who typed it. The app's other DataStore files "
                 "(com.cnn.storage, tooltip_prefs, the firebase_session files and "
                 "data_migration_executor) are not reported; on the two tested corpora they held "
                 "advertising configuration, interface state, telemetry and migration flags "
                 "respectively. The app's DataStore files were "
                 "found on 2 registered Android corpora (adams_ss135dl_a13 and falken_a326u_a13) "
                 "and both carry rows, "
                 "so the counts recorded here come from two independent extractions.",
        "paths": ('*/com.cnn.mobile.android.phone/files/datastore/search.preferences_pb',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "search",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 5 rows",
            "falken_a326u_a13": "Android 13 | 4 rows",
        },
    },
    "cnnAndroidArticles": {
        "name": "CNN - Stored Page and Video Identifiers",
        "description": "Page and video identifiers held under the CNN app's article_meter_set, current_article, "
                       "PAGE_VIEW_HISTORY_IDS and WATCH_HISTORY.VIDEO_IDS keys, as stored and decoded",
        "author": "@AlexisBrignoni, Claude, Codex",
        "creation_date": "2026-09-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from three files. files/datastore/article_meter.preferences_pb and "
                 "article_shown.preferences_pb are Android DataStore preferences files, holding a JSON array "
                 "under article_meter_set and one identifier under current_article. "
                 "shared_prefs/com.cnn.mobile.android.phone_preferences.xml holds PAGE_VIEW_HISTORY_IDS and "
                 "WATCH_HISTORY.VIDEO_IDS, JSON arrays whose stellarId values are read. An identifier is one "
                 "row per Android user however many of these hold it, and Stored Under names them. On both "
                 "images every identifier decoded from base64 to a path, shown in Path; Path is blank where "
                 "one does not decode that way. On both images every article_meter_set and current_article "
                 "identifier is also under PAGE_VIEW_HISTORY_IDS, and the 2 video identifiers on each image "
                 "are under both history keys. What the app does to add an identifier is not established "
                 "beyond the key names. On both images none of these keys holds a time, headline or URL for an "
                 "identifier. The list is not shown to be a complete reading or viewing history. Meter Reset "
                 "Date is last_article_meter_reset_date as stored. On both images it is eight digits that read "
                 "as YYYYMMDD. It belongs to the whole article_meter_set list, not to one article. "
                 "Android User is blank for a rollback copy of the app's data, which is listed apart.",
        "paths": ('*/com.cnn.mobile.android.phone/files/datastore/article_meter.preferences_pb',
                  '*/com.cnn.mobile.android.phone/files/datastore/article_shown.preferences_pb',
                  '*/com.cnn.mobile.android.phone/shared_prefs/com.cnn.mobile.android.phone_preferences.xml'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "news",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 6 rows",
            "falken_a326u_a13": "Android 13 | 4 rows",
        },
    },
    "cnnAndroidScreenLog": {
        "name": "CNN - Screen Log",
        "description": "Navigation, state and launch lines the CNN app logged, with page addresses and headlines "
                       "where a line has them, from Crashlytics reports waiting to be sent",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from com.google.android.datatransport.events, where the Firebase libraries queue data "
                 "until it is sent "
                 "(https://github.com/firebase/firebase-android-sdk/blob/d2f49144c966ccbb21da4f5850711b81342ed697/transport/transport-runtime/src/main/java/com/google/android/datatransport/runtime/scheduling/persistence/SchemaManager.java#L28). "
                 "Each event in a queued Crashlytics report carries the log as it stood then, and older lines "
                 "can have been dropped. A line several events carry is shown once. The one report found, on "
                 "falken_a326u_a13, holds 8 error events and is not marked as a crash. This artifact shows the "
                 "lines that start with Navigation, State or App launched; the other lines are left out. On "
                 "falken_a326u_a13 those were 134 lines of two kinds, one holding JSON and one starting with "
                 "Video. A log line starts with the milliseconds since the crash library started "
                 "(https://github.com/firebase/firebase-android-sdk/blob/d2f49144c966ccbb21da4f5850711b81342ed697/firebase-crashlytics/src/main/java/com/google/firebase/crashlytics/internal/common/CrashlyticsCore.java#L380-L381), "
                 "and the report gives its session's start in whole seconds "
                 "(https://github.com/firebase/firebase-android-sdk/blob/d2f49144c966ccbb21da4f5850711b81342ed697/firebase-crashlytics/src/main/java/com/google/firebase/crashlytics/internal/common/CrashlyticsController.java#L691). "
                 "Time is the sum of the two. It is approximate: it assumes the library and the session "
                 "started together. On falken_a326u_a13 each of the 8 events in the report is stamped at or "
                 "after the last log line it carries by this reckoning: within about 3 seconds on 5 of them "
                 "and 62 to 159 seconds after it on the other 3. Event is the line up to its first ( or |, "
                 "without the Navigation prefix. On falken_a326u_a13 that is the whole line for State and App "
                 "launched lines. Headline and URL are cut from the line where it has them, and Log Line is "
                 "the line as stored without its leading milliseconds. A Headline of null is shown blank. "
                 "Loading, PageView and Article lines can name one page more than once. A row shows what the "
                 "app logged, not that anyone read the page. The report is deleted once it is sent "
                 "(https://github.com/firebase/firebase-android-sdk/blob/d2f49144c966ccbb21da4f5850711b81342ed697/transport/transport-runtime/src/main/java/com/google/android/datatransport/runtime/scheduling/persistence/SQLiteEventStore.java#L268-L274), "
                 "so an empty result does not show the app was unused.",
        "paths": ('*/com.cnn.mobile.android.phone/databases/com.google.android.datatransport.events*',),
        "output_types": "standard",
        "artifact_icon": "list",
        "sample_data": {
            "falken_a326u_a13": "Android 13 | 70 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
        },
    },
}

import base64
import json
import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

import scripts.blackboxprotobuf as blackboxprotobuf
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc
from scripts.artifacts.storagePathViews import union_view_rows, user_files

# An Android DataStore preferences file is a protobuf whose field 1 repeats one entry per
# stored preference: field 1 of the entry is the key and field 2 is a typed value, whose
# field 5 is the string variant. Only string values are read here.
_ENTRIES = '1'
_KEY = '1'
_VALUE = '2'
_STRING = '5'

METER_KEY = 'article_meter_set'
PREFERENCES_FILE = 'com.cnn.mobile.android.phone_preferences.xml'
HISTORY_KEYS = ('PAGE_VIEW_HISTORY_IDS', 'WATCH_HISTORY.VIDEO_IDS')
# Lines of the app's crash log that name a screen, a launch or a move to the front or back.
SCREEN_LINES = ('Navigation: ', 'State: ', 'App launched ')
PACKAGE = 'com.cnn.mobile.android.phone'
# An address is a field of its own in the log lines: '| Url: <address> |' or '(url=<address>, name=' or '(url=<address>)'.
URL = re.compile(r'\| Url: (https?://\S+)|\(url=(https?://\S+?)(?=,? \w+=|\)?$)')
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _as_text(value):
    return value.decode('utf-8', 'replace') if isinstance(value, (bytes, bytearray)) else value


def _preferences(path):
    """{key: string value} for a DataStore preferences file, or {} when unreadable."""
    try:
        with open(path, 'rb') as handle:
            raw = handle.read()
    except OSError as error:
        logfunc(f'CNN: could not read {os.path.basename(path)}: {error}')
        return {}
    try:
        message, _ = blackboxprotobuf.decode_message(raw)
    except Exception as error:  # pylint: disable=broad-exception-caught
        logfunc(f'CNN: {os.path.basename(path)} did not decode as protobuf: {error}')
        return {}
    entries = message.get(_ENTRIES)
    if entries is None:
        return {}
    if not isinstance(entries, list):
        entries = [entries]
    out = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        key = _as_text(entry.get(_KEY))
        value = entry.get(_VALUE)
        if key and isinstance(value, dict) and _STRING in value:
            out[key] = _as_text(value[_STRING])
    return out


def _json_list(value):
    """The members of a JSON array held as a string, or [] when it is not one."""
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except (TypeError, ValueError):
        return []
    return [item for item in parsed if isinstance(item, str)] if isinstance(parsed, list) else []


def _decoded_identifier(value):
    """The base64 identifier decoded to its path form, or '' when it does not decode."""
    if not value:
        return ''
    try:
        text = base64.b64decode(value + '=' * (-len(value) % 4)).decode('utf-8')
    except (ValueError, UnicodeDecodeError):
        return ''
    return text if text.startswith('/') else ''


def _files(context, basename):
    """[(path, Android user)] of the files with this name, with every copy that reads differently."""
    return [(path, user) for path, user in user_files(context, basename, keep_differing_views=True)
            if not os.path.isdir(path)]


def _container(context, path, user):
    """What tells one copy of the app's data from another: the user, or the folder of a rollback copy."""
    return user or str(context.get_relative_path(path)).replace('\\', '/').split(f'/{PACKAGE}/', maxsplit=1)[0]


def _history_identifiers(path):
    """{preference name: [identifier]} for the id lists in the app's main preferences file."""
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as error:
        logfunc(f'CNN: could not read {os.path.basename(path)}: {error}')
        return {}
    found = {}
    for node in root:
        if node.get('name') in HISTORY_KEYS:
            try:
                entries = json.loads(node.text or '')
            except ValueError:
                continue
            if isinstance(entries, list):
                found[node.get('name')] = [entry['stellarId'] for entry in entries
                                           if isinstance(entry, dict) and isinstance(entry.get('stellarId'), str)]
    return found


@artifact_processor
def cnnAndroidSearches(context):
    data_headers = ('Position', 'Search Term', 'Android User')
    file_rows = []
    source_files = []

    for path, user in _files(context, 'search.preferences_pb'):
        terms = _json_list(_preferences(path).get('recent_search'))
        file_rows.append((path, [(index, term, user) for index, term in enumerate(terms)]))
        if terms:
            source_files.append(path)

    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(source_files)


@artifact_processor
def cnnAndroidArticles(context):
    data_headers = ('Path', 'Identifier (as stored)', 'Stored Under',
                    'Meter Reset Date (as stored, no zone recorded)', 'Android User')
    source_files = []
    keys_of = {}        # (container, Android user, identifier): the keys that hold it, in reading order
    resets = {}         # container: the reset dates its copies hold

    def add(path, user, key, identifiers):
        container = _container(context, path, user)
        for identifier in identifiers:
            keys = keys_of.setdefault((container, user, identifier), [])
            if key not in keys:
                keys.append(key)
        if identifiers and path not in source_files:
            source_files.append(path)

    for basename, key in (('article_meter.preferences_pb', METER_KEY),
                          ('article_shown.preferences_pb', 'current_article')):
        for path, user in _files(context, basename):
            preferences = _preferences(path)
            stored = preferences.get(key)
            if key == METER_KEY:
                reset = preferences.get('last_article_meter_reset_date', '')
                dates = resets.setdefault(_container(context, path, user), [])
                if reset and reset not in dates:
                    dates.append(reset)
            if stored:
                add(path, user, key, _json_list(stored) or [stored])
    for path, user in _files(context, PREFERENCES_FILE):
        for key, identifiers in _history_identifiers(path).items():
            add(path, user, key, identifiers)

    data_list = [(_decoded_identifier(identifier), identifier, ', '.join(keys),
                  ', '.join(resets.get(container, [])) if METER_KEY in keys else '', user)
                 for (container, user, identifier), keys in keys_of.items()]
    return data_headers, data_list, '\n'.join(source_files)


def _crash_reports(path):
    """The queued Crashlytics reports of a datatransport database, as dictionaries."""
    reports = []
    for event_id, inline, payload in get_sqlite_db_records(
            path, "SELECT _id, inline, payload FROM events WHERE transport_name = 'FIREBASE_CRASHLYTICS_REPORT'"):
        if not inline:
            # A payload over the inline limit is split over event_payloads rows.
            payload = b''.join(row[0] for row in get_sqlite_db_records(
                path, f'SELECT bytes FROM event_payloads WHERE event_id = {int(event_id)} ORDER BY sequence_num'))
        try:
            report = json.loads(payload)
        except (TypeError, ValueError) as error:
            logfunc(f'CNN: a queued crash report was not read: {error}')
            continue
        if isinstance(report, dict) and isinstance(report.get('session'), dict):
            reports.append(report)
    return reports


def _log_lines(session):
    """{(offset in ms, text)} of the log lines the session's events carry, each once and in order."""
    lines = {}
    for event in session.get('events') or []:
        log = event.get('log') if isinstance(event, dict) else None
        content = log.get('content') if isinstance(log, dict) else None
        for line in content.splitlines() if isinstance(content, str) else ():
            offset, _space, text = line.partition(' ')
            if offset.isdigit() and text.startswith(SCREEN_LINES):
                lines[(int(offset), text)] = True
    return sorted(lines, key=lambda line: line[0])


@artifact_processor
def cnnAndroidScreenLog(context):
    data_headers = (('Time (session start plus offset)', 'datetime'), 'Event', 'Headline', 'URL', 'Log Line',
                    'Android User')
    file_rows = []
    source_files = []
    for path, user in _files(context, 'com.google.android.datatransport.events'):
        rows = []
        for report in _crash_reports(path):
            started = report['session'].get('startedAt')
            for offset, text in _log_lines(report['session']):
                time = EPOCH + timedelta(seconds=started, milliseconds=offset) if isinstance(started, int) else ''
                event = re.split(r'[(|]', text.removeprefix('Navigation: '))[0].strip()
                headline = re.search(r'\| Headline: (.*?) \| ', text)
                url = URL.search(text)
                rows.append((time, event, headline.group(1) if headline and headline.group(1) != 'null' else '',
                             (url.group(1) or url.group(2)) if url else '', text, user))
        file_rows.append((path, rows))
        if rows:
            source_files.append(path)
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(source_files)
