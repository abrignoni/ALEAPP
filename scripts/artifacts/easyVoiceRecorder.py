__artifacts_v2__ = {
    "easyvoicerecorder_library": {
        "name": "Easy Voice Recorder Library",
        "description": "Audio files listed in the Easy Voice Recorder library, each with its recording when the file is in the extraction",
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Photos & Media",
        "sample_data": {
            "emu_a15_oss_v10": "Easy Voice Recorder 2.10.3 | 4 rows",
        },
        "notes": "One row per row of the files table in "
                 "com.coffeebeanventures.easyvoicerecorder/databases/evr.db, which is the app's "
                 "own list of the audio in its recordings folder. Recording is the audio file the "
                 "Document URI names, looked up by that path in the same Android user's shared "
                 "storage. It is blank when the file is not in the extraction, the URI "
                 "names another volume, such as an SD card, or the value is not an external storage "
                 "document URI. All 4 rows of the tested image have it. "
                 "The path column holds a Storage "
                 "Access Framework document URI rather than a filesystem path, so Folder and File "
                 "Name are decoded from that URI: the tree and document parts are percent-encoded "
                 "and the volume is named before a colon, which is why a URI ending "
                 "primary%3ARecordings%2Fnote.m4a is reported as the Recordings folder and the "
                 "file note.m4a. Document URI keeps the value exactly as stored so the decoding "
                 "can be checked. Duration is the app's own length_in_seconds column. A duration "
                 "of -1 is reported as blank; one such row was present on the tested device, "
                 "from a recording the app "
                 "started and did not finish. There is no timestamp in this table, so a row says "
                 "the file was in the library and not when it was recorded. The row survives the "
                 "audio file being deleted: one recording was removed from the folder and the app "
                 "reopened, and its row was still present, so an entry whose path no longer "
                 "resolves is a record that the file was once in the folder. The tested image holds all 4 files, so it does not "
                 "show this. That was measured on "
                 "this app rather than assumed, and it does not generalise. MX Player, tested the "
                 "same way on the same device, dropped its row on the next scan. "
                 "should_be_stickied (as stored) retains the native SQLite value without a "
                 "Yes/No conversion. What the value means is not established. All 4 rows of the tested image store 0. No item was pinned "
                 "in the app on that device, so the pin interpretation was not exercised. "
                 "**Validation limit:** "
                 "the tested device is an emulator with no working microphone, so no recording was "
                 "made through the app. The rows were produced by placing known audio in the "
                 "recordings folder and letting the app index it, plus the app's own "
                 "incomplete-recording row. The parsing was run against one real store of four "
                 "rows; the recording flow itself is not exercised here, and a sample from a "
                 "device that actually recorded would close that gap. Android User is the user whose "
                 "storage holds the database. When copies of one user's database differ, rows they share "
                 "are reported once and a row only one copy holds is reported too; the tested image held "
                 "identical copies, so that ran on constructed files only.",
        "paths": ('*/com.coffeebeanventures.easyvoicerecorder/databases/evr.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "mic",
    },
    "easyvoicerecorder_settings": {
        "name": "Easy Voice Recorder Settings",
        "description": "Easy Voice Recorder folder settings, recording counters and install "
                       "times from its preferences file",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Photos & Media",
        "sample_data": {
            "emu_a15_oss_v10": "Easy Voice Recorder 2.10.3 | 8 rows",
        },
        "notes": "One row per setting read from "
                 "com.coffeebeanventures.easyvoicerecorder/shared_prefs/"
                 "com.coffeebeanventures.easyvoicerecorder_preferences.xml. Only the keys an "
                 "examiner can act on are reported, and each is named in the Setting column as the "
                 "app stores it. saved_recordings_folder_key and "
                 "most_recent_saved_recordings_folder_key are reported as stored; what each "
                 "records beyond its key name was not established, and a folder named in either "
                 "is a place to look for recordings. total_num_recordings_key and "
                 "num_recordings_key are reported as stored; whether they keep counting "
                 "recordings that have since been deleted was not measured, so a count higher "
                 "than the number of rows in the Easy Voice Recorder Library artifact is worth "
                 "following rather than interpreted. install_info_key is "
                 "a JSON value whose first_install_time and last_update_time are Unix milliseconds, "
                 "reported as their own rows in UTC; what they record is taken from those names. Timestamp is "
                 "blank on every other row, because the rest of these settings carry no time. "
                 "__v2_encoder_preference_key and wave_sample_rate are also reported as stored. "
                 "Every other key in the file is left out; on the tested device those were theme, "
                 "advertising and consent settings. Values are shown as stored, without "
                 "surrounding whitespace. Android User is the "
                 "user whose storage holds the preferences file.",
        "paths": ('*/com.coffeebeanventures.easyvoicerecorder/shared_prefs/'
                  'com.coffeebeanventures.easyvoicerecorder_preferences.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
    },
}

import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from urllib.parse import unquote

from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc, \
    get_sqlite_db_records, logfunc
from scripts.artifacts.storagePathViews import android_user, shared_storage_files, \
    union_view_rows, unique_files

DB_SUFFIX = 'databases/evr.db'
PREFS_SUFFIX = 'com.coffeebeanventures.easyvoicerecorder_preferences.xml'

REPORTED_KEYS = (
    'saved_recordings_folder_key',
    'most_recent_saved_recordings_folder_key',
    'total_num_recordings_key',
    'num_recordings_key',
    '__v2_encoder_preference_key',
    'wave_sample_rate',
)


def _files(context, suffix):
    return [str(f).replace('\\', '/') for f in unique_files(context, keep_differing_views=True)
            if str(f).replace('\\', '/').endswith(suffix)]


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


def _saf_parts(uri):
    """Split a SAF document URI into (folder, file name). Blank when it is not one."""
    if not uri:
        return '', ''
    text = unquote(str(uri))
    marker = '/document/'
    if marker not in text:
        return '', ''
    document = text.split(marker, 1)[1]
    if ':' in document:
        document = document.split(':', 1)[1]
    document = document.strip('/')
    if '/' in document:
        folder, name = document.rsplit('/', 1)
        return folder, name
    return '', document


def _rows(context, path, query):
    """The rows of a query up to the first unreadable one, so one damaged database does not stop the rest."""
    rows = []
    try:
        for row in get_sqlite_db_records(path, query):
            rows.append(tuple(row))
    except sqlite3.DatabaseError as error:
        logfunc(f'Easy Voice Recorder: could not read all of {context.get_relative_path(path)}: {error}')
    return rows


def _recording(context, uri, user, name):
    """The audio a document URI on the primary volume names, as a media reference."""
    match = re.match(r'content://com\.android\.externalstorage\.documents/.*?document/([^/?]+)$', str(uri or ''))
    volume, _, below = unquote(match.group(1)).partition(':') if match else ('', '', '')
    if volume != 'primary' or not below or not user:
        return None
    files = shared_storage_files(context, f'/storage/emulated/{user}/{below}')
    return check_in_media(files[0], name) if files else None


@artifact_processor
def easyvoicerecorder_library(context):
    query = ('SELECT path, length_in_seconds, should_be_stickied, _id '
             'FROM files ORDER BY _id')
    file_rows = []
    sources = []
    for db_path in _files(context, DB_SUFFIX):
        user = android_user(context.get_relative_path(db_path))
        rows = []
        for r in _rows(context, db_path, query):
            folder, name = _saf_parts(r[0])
            duration = r[1] if r[1] is not None and r[1] >= 0 else ''
            rows.append((_recording(context, r[0], user, name), name, folder, duration,
                         r[2], r[0] or '', r[3], user))
        file_rows.append((db_path, rows))
        if rows:
            sources.append(db_path)

    data_headers = (
        ('Recording', 'media'), 'File Name', 'Folder', 'Duration (seconds)',
        'should_be_stickied (as stored)', 'Document URI', 'Row ID', 'Android User')
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def easyvoicerecorder_settings(context):
    file_rows = []
    sources = []
    for prefs_path in _files(context, PREFS_SUFFIX):
        try:
            root = ET.parse(prefs_path).getroot()
        except (ET.ParseError, OSError) as error:
            logfunc(f'Could not read Easy Voice Recorder settings from {prefs_path}: {error}')
            continue

        user = android_user(context.get_relative_path(prefs_path))
        rows = []
        for element in root:
            key = element.attrib.get('name', '')
            if key not in REPORTED_KEYS:
                continue
            value = element.attrib.get('value')
            if value is None:
                value = (element.text or '').strip()
            rows.append((key, value, '', user))

        for element in root:
            if element.attrib.get('name') != 'install_info_key':
                continue
            raw = element.attrib.get('value')
            if raw is None:
                raw = (element.text or '').strip()
            try:
                info = json.loads(raw)
            except (ValueError, TypeError):
                continue
            if not isinstance(info, dict):
                continue
            for field, label in (('first_install_time', 'install_info_key first_install_time'),
                                 ('last_update_time', 'install_info_key last_update_time')):
                if field in info:
                    rows.append((label, info[field], _ms(info[field]), user))

        file_rows.append((prefs_path, rows))
        if rows:
            sources.append(prefs_path)

    data_headers = ('Setting', 'Value', ('Timestamp', 'datetime'), 'Android User')
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(sources)
