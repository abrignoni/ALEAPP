__artifacts_v2__ = {
    "joplin_notes": {
        "name": "Joplin - Notes",
        "description": "Parses the notes and to-dos stored by the Joplin Android client.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Productivity",
        "notes": "One row per note in the notes table of databases/joplin.sqlite. Each row carries the "
                 "note's title and body, the notebook it lives in resolved from the parent folder, its "
                 "created and updated times, and its geolocation. The times are Unix milliseconds and "
                 "were UTC on the tested device, so they are reported as UTC. Latitude, "
                 "Longitude and Altitude are the note's stored location columns, reported as "
                 "stored, except that all three are left blank when Latitude and Longitude are both 0: "
                 "0 is the columns' default, and the app then says the note has no geolocation information "
                 "(https://github.com/laurent22/joplin/blob/46a239878ef7d240f3676bbe6736aea8f5240137/packages/lib/JoplinDatabase.ts#L28-L39 and "
                 "https://github.com/laurent22/joplin/blob/46a239878ef7d240f3676bbe6736aea8f5240137/packages/lib/models/Note.ts#L156-L160). "
                 "What an Altitude of 0 beside a place means was not sourced. A note can be a to-do, in which case Is To-Do is set and the To-Do "
                 "Due and To-Do Completed times are populated when present. Deleted is the "
                 "deleted_time column, Unix milliseconds; a row carrying a value there is still "
                 "present in the table. Markup is decoded from the app's own MarkupLanguage "
                 "values, 1 Markdown, 2 HTML and 3 Any (packages/renderer/types.ts lines 3 to 7 "
                 "at laurent22/joplin 3f23202ec1d7111eb9612e592ae1338735dba781); any other "
                 "non-zero value is reported as stored and 0 or empty is blank. A note whose "
                 "Encryption "
                 "Applied flag is set has a body that is not readable here; the Body column "
                 "reports that it is encrypted for those rows. Source URL and Author are "
                 "reported where the note carries them. The revisions table is not "
                 "parsed here.",
        "paths": ('*/net.cozic.joplin/databases/joplin.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "notes",
        "sample_data": {
            "emu_a15_oss_v1": "Android 15 | net.cozic.joplin vc 2097810 | 6 rows",
        },
    },
    "joplin_notebooks": {
        "name": "Joplin - Notebooks",
        "description": "Parses the notebooks (folders) stored by the Joplin Android client.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-08-30",
        "requirements": "none",
        "category": "Productivity",
        "notes": "One row per notebook in the folders table of databases/joplin.sqlite. "
                 "Notebooks can be nested, so the Parent Notebook column resolves the parent id "
                 "to its title where the notebook has a parent. Created and Updated are Unix "
                 "milliseconds reported as UTC. Deleted is the deleted_time column, Unix "
                 "milliseconds, reported where set. The Note Count is the number of "
                 "notes whose parent is this notebook.",
        "paths": ('*/net.cozic.joplin/databases/joplin.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "folders",
        "sample_data": {
            "emu_a15_oss_v1": "Android 15 | net.cozic.joplin vc 2097810 | 1 rows",
        },
    },
    "joplin_resources": {
        "name": "Joplin - Attachments",
        "description": "Parses the attachments (resources) stored by the Joplin Android client.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-10-06",
        "requirements": "none",
        "category": "Productivity",
        "notes": "One row per resource in the resources table of databases/joplin.sqlite. A "
                 "resource row describes a file the app stores; this artifact does not link it to "
                 "a note. Each row gives the resource's title, original file name, mime type, "
                 "file extension and size, and its created and updated times as UTC. OCR Text is "
                 "the ocr_text column, reported as stored. The attachment bytes are not surfaced "
                 "here. encryption_applied is reported as returned by SQLite. Its meaning and "
                 "the actions that set it have not been established. Original contribution "
                 "credited to Claude.",
        "paths": ('*/net.cozic.joplin/databases/joplin.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "paperclip",
        "sample_data": {
            "emu_a15_oss_v1": "Android 15 | net.cozic.joplin vc 2097810 | 3 rows",
        },
    }
}

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, get_sqlite_db_records
from scripts.artifacts.storagePathViews import unique_files

# packages/renderer/types.ts at laurent22/joplin 3f23202e.
MARKUP_LANGUAGES = {1: 'Markdown', 2: 'HTML', 3: 'Any'}

DB_SUFFIX = 'databases/joplin.sqlite'


def _db_files(context):
    out = []
    for file_found in unique_files(context):
        file_found = str(file_found).replace('\\', '/')
        if file_found.endswith(DB_SUFFIX):
            out.append(file_found)
    return out


def _ms(value):
    """A Unix millisecond value as a UTC datetime, or '' when zero or absent."""
    if not value:
        return ''
    try:
        return convert_unix_ts_to_utc(int(value) // 1000)
    except (TypeError, ValueError):
        return ''


def _markup(value):
    if value in MARKUP_LANGUAGES:
        return MARKUP_LANGUAGES[value]
    return f'{value} (as stored)' if value else ''


@artifact_processor
def joplin_notes(context):
    query = '''SELECT n.created_time, n.updated_time, n.title, n.body, f.title,
                      n.latitude, n.longitude, n.altitude, n.is_todo, n.todo_due,
                      n.todo_completed, n.deleted_time, n.source_url, n.author,
                      n.markup_language, n.encryption_applied, n.id
               FROM notes n LEFT JOIN folders f ON f.id = n.parent_id
               ORDER BY n.updated_time DESC'''
    data_list = []
    sources = []
    for db_path in _db_files(context):
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        for r in records:
            encrypted = r[15] == 1
            place = r[5:8] if r[5] or r[6] else ('', '', '')
            data_list.append((
                _ms(r[0]), _ms(r[1]), r[2] or '',
                '(encrypted)' if encrypted else (r[3] or ''),
                r[4] or '', *place,
                'Yes' if r[8] else '',
                _ms(r[9]), _ms(r[10]), _ms(r[11]),
                r[12] or '', r[13] or '', _markup(r[14]),
                'Yes' if encrypted else '', r[16] or '',
            ))
        if db_path not in sources:
            sources.append(db_path)

    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Title', 'Body', 'Notebook',
        'Latitude', 'Longitude', 'Altitude', 'Is To-Do',
        ('To-Do Due', 'datetime'), ('To-Do Completed', 'datetime'), ('Deleted', 'datetime'),
        'Source URL', 'Author', 'Markup', 'Encryption Applied', 'Note ID',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def joplin_notebooks(context):
    query = '''SELECT f.created_time, f.updated_time, f.title, p.title, f.deleted_time,
                      (SELECT count(*) FROM notes n WHERE n.parent_id = f.id), f.id
               FROM folders f LEFT JOIN folders p ON p.id = f.parent_id
               ORDER BY f.title'''
    data_list = []
    sources = []
    for db_path in _db_files(context):
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        for r in records:
            data_list.append((_ms(r[0]), _ms(r[1]), r[2] or '', r[3] or '',
                              _ms(r[4]), r[5], r[6] or ''))
        if db_path not in sources:
            sources.append(db_path)

    data_headers = (('Created', 'datetime'), ('Updated', 'datetime'), 'Notebook',
                    'Parent Notebook', ('Deleted', 'datetime'), 'Note Count', 'Notebook ID')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def joplin_resources(context):
    query = '''SELECT created_time, updated_time, title, filename, mime, file_extension,
                      size, ocr_text, encryption_applied, id
               FROM resources ORDER BY created_time DESC'''
    data_list = []
    sources = []
    for db_path in _db_files(context):
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        for r in records:
            data_list.append((_ms(r[0]), _ms(r[1]), r[2] or '', r[3] or '', r[4] or '',
                              r[5] or '', r[6], r[7] or '',
                              r[8], r[9] or ''))
        if db_path not in sources:
            sources.append(db_path)

    data_headers = (('Created', 'datetime'), ('Updated', 'datetime'), 'Title', 'File Name',
                    'Mime Type', 'File Extension', 'Size', 'OCR Text', 'encryption_applied (As Stored)',
                    'Resource ID')
    return data_headers, data_list, '\n'.join(sources)
