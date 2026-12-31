__artifacts_v2__ = {
    "notes_home_notes": {
        "name": "Notes Home - Notes",
        "description": "Parses note records from the notes_table table in Notes Home "
                       "(com.notes.todolist.notebook.checklist.notepad.android).",
        "author": "Moh Akmal Ali Dzikri (@akmalali17), Rangga Aulia Pradana",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Productivity",
        "notes": "One row per row of the notes_table table in "
                 "com.notes.todolist.notebook.checklist.notepad.android/databases/notes_db. "
                 "Created and Modified are Unix milliseconds reported in UTC; a NULL or 0 value "
                 "is left blank. Content decodes HTML line breaks and character entities from "
                 "the content column into plain text; the preview column is omitted because it "
                 "stores a truncated prefix of content. Protected (as stored), Password (as stored), "
                 "Lock Type (as stored) and Reminder Activated (as stored) report the isProtected, "
                 "password, lockType and reminderActivated columns without interpreting undocumented "
                 "flags or asserting cryptographic encryption. The lockType column appears in the "
                 "app 2.13.0 schema (v5) and is absent in the v4 database on samsungs20_a13, where "
                 "null_absent_columns substitutes NULL and Lock Type (as stored) is blank. "
                 "On samsungs20_a13 (4 rows), Category ('other'), Note Type ('NORMAL'), "
                 "Background Color ('#FFECC8'), Protected (as stored) (0), Reminder Activated "
                 "(as stored) (0) and Android User ('0') were each uniform across all 4 rows; "
                 "Password (as stored) held an empty string on all 4 rows, Lock Type (as stored) "
                 "was empty because the v4 schema lacks lockType, and Source File held one path "
                 "because the extraction has one app container. Only live rows are read; freed "
                 "pages are not recovered. Other stores in the same package directory "
                 "(launcher.db, app_icons.db, widgetpreviews.db, analytics_event_database, "
                 "com.google.android.datatransport.events, google_app_measurement_local.db, "
                 "androidx.work.workdb, app_webview, shared_prefs and files/datastore) are not "
                 "parsed by this module because they hold launcher layout, icon cache, ad/analytics "
                 "telemetry or app configuration rather than note content.",
        "paths": (
            '*/com.notes.todolist.notebook.checklist.notepad.android/databases/notes_db*',
        ),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "samsungs20_a13": "Android 13 | Notes Home 2.13.0 (db v4) | 4 rows",
        },
    },
    "notes_home_categories": {
        "name": "Notes Home - Categories",
        "description": "Parses category records from the category_table table in Notes Home "
                       "(com.notes.todolist.notebook.checklist.notepad.android).",
        "author": "Moh Akmal Ali Dzikri (@akmalali17), Rangga Aulia Pradana",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Productivity",
        "notes": "One row per row of the category_table table in "
                 "com.notes.todolist.notebook.checklist.notepad.android/databases/notes_db. "
                 "Created is stored in Unix milliseconds and reported in UTC. Default categories "
                 "seeded at app initialization appear alongside any added categories; this table "
                 "does not distinguish seeded rows from added rows on its own. On samsungs20_a13, "
                 "Created and Android User were each uniform across all 3 rows because the "
                 "categories were initialized in the same second inside a single app container, "
                 "and Source File held one path.",
        "paths": (
            '*/com.notes.todolist.notebook.checklist.notepad.android/databases/notes_db*',
        ),
        "output_types": "standard",
        "artifact_icon": "folder",
        "sample_data": {
            "samsungs20_a13": "Android 13 | Notes Home 2.13.0 (db v4) | 3 rows",
        },
    },
    "notes_home_reminders": {
        "name": "Notes Home - Reminders",
        "description": "Parses reminder records from the reminders table in Notes Home "
                       "(com.notes.todolist.notebook.checklist.notepad.android).",
        "author": "Moh Akmal Ali Dzikri (@akmalali17), Rangga Aulia Pradana",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Productivity",
        "notes": "One row per row of the reminders table in "
                 "com.notes.todolist.notebook.checklist.notepad.android/databases/notes_db. "
                 "Reminder Time is timeInMillis stored in Unix milliseconds and reported in UTC. "
                 "Reminder Type (as stored), Repeat Type (as stored), Ringtone Enabled (as stored), "
                 "Vibrate (as stored), Volume Level (as stored) and Snooze (as stored) report the "
                 "stored integers without undocumented label mapping. The reminders table exists "
                 "and held 0 rows on samsungs20_a13, so row parsing was exercised on synthetic "
                 "test data only; a real extraction containing scheduled reminders would close "
                 "that validation gap.",
        "paths": (
            '*/com.notes.todolist.notebook.checklist.notepad.android/databases/notes_db*',
        ),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "samsungs20_a13": "Android 13 | Notes Home 2.13.0 (db v4) | 0 rows (table present, empty)",
        },
    },
    "notes_home_search": {
        "name": "Notes Home - Search History",
        "description": "Parses search records from the Search table in Notes Home "
                       "(com.notes.todolist.notebook.checklist.notepad.android).",
        "author": "Moh Akmal Ali Dzikri (@akmalali17), Rangga Aulia Pradana",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-14",
        "requirements": "none",
        "category": "Productivity",
        "notes": "One row per row of the Search table in "
                 "com.notes.todolist.notebook.checklist.notepad.android/databases/search_db. "
                 "Timestamp is timeStamp stored in Unix milliseconds and reported in UTC. "
                 "The Search table exists and held 0 rows on samsungs20_a13, so row parsing was "
                 "exercised on synthetic test data only; a real extraction containing note search "
                 "history would close that validation gap.",
        "paths": (
            '*/com.notes.todolist.notebook.checklist.notepad.android/databases/search_db*',
        ),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "samsungs20_a13": "Android 13 | Notes Home 2.13.0 | 0 rows (table present, empty)",
        },
    },
}

from html.parser import HTMLParser

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import (
    artifact_processor,
    convert_unix_ts_to_utc,
    does_table_exist_in_db,
    get_sqlite_db_records,
    is_sqlite_sidecar,
    logfunc,
    null_absent_columns,
)

PACKAGE = 'com.notes.todolist.notebook.checklist.notepad.android'


class _NoteHtmlStripper(HTMLParser):
    """Extract plain text from HTML note bodies while preserving line breaks."""

    _BREAK_TAGS = frozenset({'br', 'p', 'div', 'li'})

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._parts = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == 'br':
            self._parts.append('\n')

    def handle_endtag(self, tag):
        if tag.lower() in self._BREAK_TAGS and tag.lower() != 'br':
            self._parts.append('\n')

    def handle_data(self, data):
        self._parts.append(data)

    def get_text(self):
        return ''.join(self._parts).replace('\xa0', ' ').strip()


def _html_to_text(raw_content):
    if not raw_content:
        return ''
    parser = _NoteHtmlStripper()
    parser.feed(str(raw_content))
    parser.close()
    return parser.get_text()


def _ms_to_utc(value):
    if not value:
        return None
    try:
        numeric = int(value)
    except (TypeError, ValueError):
        return None
    if numeric <= 0:
        return None
    return convert_unix_ts_to_utc(numeric)


def _db_files(context, db_name):
    """Return deduplicated non-sidecar database paths scoped to the Notes Home package."""
    suffix = f'/{PACKAGE}/databases/{db_name}'
    matched = []
    for file_found in unique_files(context):
        path_str = str(file_found)
        if is_sqlite_sidecar(path_str):
            continue
        if path_str.replace('\\', '/').endswith(suffix):
            matched.append(path_str)
    return matched


@artifact_processor
def notes_home_notes(context):
    base_query = '''
        SELECT
            created,
            modified,
            note_id,
            title,
            content,
            category,
            noteType,
            bgColor,
            isProtected,
            password,
            lockType,
            reminderActivated
        FROM notes_table
        ORDER BY created
    '''
    data_list = []
    sources = []

    for db_path in _db_files(context, 'notes_db'):
        if not does_table_exist_in_db(db_path, 'notes_table'):
            logfunc(f'Notes Home: notes_table not found in {db_path}')
            continue
        query = null_absent_columns(db_path, base_query)
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        relative = context.get_relative_path(db_path)
        user = android_user(relative)
        sources.append(db_path)
        for row in records:
            data_list.append((
                _ms_to_utc(row[0]),
                _ms_to_utc(row[1]),
                row[2] or '',
                (row[3] or '').strip(),
                _html_to_text(row[4]),
                row[5] or '',
                row[6] or '',
                row[7] or '',
                row[8] if row[8] is not None else '',
                row[9] or '',
                row[10] if row[10] is not None else '',
                row[11] if row[11] is not None else '',
                user,
                relative,
            ))

    data_headers = (
        ('Created', 'datetime'),
        ('Modified', 'datetime'),
        'Note ID',
        'Title',
        'Content',
        'Category',
        'Note Type',
        'Background Color',
        'Protected (as stored)',
        'Password (as stored)',
        'Lock Type (as stored)',
        'Reminder Activated (as stored)',
        'Android User',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def notes_home_categories(context):
    query = '''
        SELECT created, name
        FROM category_table
        ORDER BY created
    '''
    data_list = []
    sources = []

    for db_path in _db_files(context, 'notes_db'):
        if not does_table_exist_in_db(db_path, 'category_table'):
            logfunc(f'Notes Home: category_table not found in {db_path}')
            continue
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        relative = context.get_relative_path(db_path)
        user = android_user(relative)
        sources.append(db_path)
        for row in records:
            data_list.append((
                _ms_to_utc(row[0]),
                row[1] or '',
                user,
                relative,
            ))

    data_headers = (
        ('Created', 'datetime'),
        'Category Name',
        'Android User',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def notes_home_reminders(context):
    query = '''
        SELECT
            timeInMillis,
            id,
            noteId,
            label,
            reminderType,
            repeatType,
            ringtoneEnabled,
            ringtoneUri,
            vibrate,
            volumeLevel,
            alarmId,
            isSnooze
        FROM reminders
        ORDER BY timeInMillis
    '''
    data_list = []
    sources = []

    for db_path in _db_files(context, 'notes_db'):
        if not does_table_exist_in_db(db_path, 'reminders'):
            logfunc(f'Notes Home: reminders table not found in {db_path}')
            continue
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        relative = context.get_relative_path(db_path)
        user = android_user(relative)
        sources.append(db_path)
        for row in records:
            data_list.append((
                _ms_to_utc(row[0]),
                row[1],
                row[2] or '',
                row[3] or '',
                row[4] if row[4] is not None else '',
                row[5] if row[5] is not None else '',
                row[6] if row[6] is not None else '',
                row[7] or '',
                row[8] if row[8] is not None else '',
                row[9] if row[9] is not None else '',
                row[10] if row[10] is not None else '',
                row[11] if row[11] is not None else '',
                user,
                relative,
            ))

    data_headers = (
        ('Reminder Time', 'datetime'),
        'Reminder ID',
        'Note ID',
        'Label',
        'Reminder Type (as stored)',
        'Repeat Type (as stored)',
        'Ringtone Enabled (as stored)',
        'Ringtone URI',
        'Vibrate (as stored)',
        'Volume Level (as stored)',
        'Alarm ID',
        'Snooze (as stored)',
        'Android User',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def notes_home_search(context):
    query = '''
        SELECT timeStamp, searchText
        FROM Search
        ORDER BY timeStamp
    '''
    data_list = []
    sources = []

    for db_path in _db_files(context, 'search_db'):
        if not does_table_exist_in_db(db_path, 'Search'):
            logfunc(f'Notes Home: Search table not found in {db_path}')
            continue
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        relative = context.get_relative_path(db_path)
        user = android_user(relative)
        sources.append(db_path)
        for row in records:
            data_list.append((
                _ms_to_utc(row[0]),
                row[1] or '',
                user,
                relative,
            ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'Search Text',
        'Android User',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)
