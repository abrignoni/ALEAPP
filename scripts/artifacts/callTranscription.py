__artifacts_v2__ = {
    "get_callTranscription": {
        "name": "Android Call Transcriptions",
        "description": "Parses the call transcripts the Google Phone app writes for Call Notes: the recognized text, "
                       "the time the app handled each entry, and the audio side it came from.",
        "author": "Alexis Brignoni, Claude",
        "creation_date": "2025-09-19",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Copies of one file under different storage paths of the same Android user are combined, and "
                 "a row they share is reported once. One row per entry of field 1 of each file whose name ends "
                 "in -transcription.pb under com.google.android.dialer/files/fermat_files. The parser picks "
                 "files by that suffix. Field 2 of the file (language detection events) is not reported. The "
                 "fields were read from the app's code (Phone by Google, version code 20129568, base.apk of "
                 "dragna_pixel9a_a16, decompiled with jadx): field 2 is the text, field 3 the phone's clock in "
                 "Unix milliseconds when the app handled that entry (shown to the whole second; entries keep "
                 "their order in the file), and field 4 the audio side, where 1 is downlink and uplink "
                 "together, 2 the uplink (sound sent from this phone) and 3 the downlink (sound received from "
                 "the other party). Any other code is shown as stored. The side names the audio channel; it "
                 "does not identify who was speaking. The text is the app's speech recognition, not a verified "
                 "record of the words, and an entry can hold a partial recognition result. No listed image "
                 "holds a transcript file, so this was tested only on files made for the test.",
        "paths": ('*/com.google.android.dialer/files/fermat_files/*.pb',),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "dragna_pixel9a_a16": "Android 16 | com.google.android.dialer vc 20129568 | 0 rows (no fermat_files folder)",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.dialer vc 19806568 | 0 rows (no fermat_files folder)",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.dialer vc 19896838 | 0 rows (no fermat_files folder)",
        },
    },
    "google_dialer_call_notes": {
        "name": "Google Phone - Call Notes",
        "description": "Parses the calls the Google Phone app recorded or summarized with Call Notes: the record's "
                       "key time, the call end time, the summary text, the recordings and the transcript files.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Copies of one file under different storage paths of the same Android user are combined, and "
                 "a row they share is reported once. One row per row of the fermat_data table of "
                 "com.google.android.dialer/files/fermat.db, with the summaries, audio files and transcript "
                 "files whose fermatDataCreatedTimestampMs names it. Call Created (record key) is "
                 "createdTimestampMs, the table's key. On the code path traced it is the creation time of the "
                 "telecom Call (Call.Details.getCreationTimeMillis), not the time the summary or recording was "
                 "written; other writers of the key were not traced. Call Ended is callEndedTimestampMs, the "
                 "phone's clock when the app recorded the end of the call. Both are read as Unix milliseconds "
                 "and shown to the whole second. The summary is text the app generated, not a record of what "
                 "was said. Audio Files gives each recorded path with its stored source type (the app's code "
                 "writes down link, up link, or down and up link) and its length from durationMs, read as "
                 "milliseconds. Recording holds the audio files present in the extraction, matched by file "
                 "name in the fermat_files folder beside the database. A file there that no record names, "
                 "other than a .pb file, has its own row with only Recording, its file name in Audio Files and "
                 "Android User filled. No column of this database is named for a phone number; Call ID is the "
                 "stored callId and its link to the call log was not established. The call actions blob "
                 "(duplexCallActions in fermat_call_actions_state) is not decoded and not reported, and was "
                 "not examined for a number. The three listed images hold the database with no rows in these "
                 "tables (each file is in WAL mode and the image holds no -wal file for it), so the fields "
                 "come from its schema and the app's code (version code 20129568, decompiled with jadx) and "
                 "were tested only on a database made for the test.",
        "paths": ('*/com.google.android.dialer/files/fermat.db*',
                  '*/com.google.android.dialer/files/fermat_files/*'),
        "output_types": "standard",
        "artifact_icon": "phone-call",
        "sample_data": {
            "dragna_pixel9a_a16": "Android 16 | com.google.android.dialer vc 20129568 | 0 rows (table empty)",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.dialer vc 19806568 | 0 rows (table empty)",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.dialer vc 19896838 | 0 rows (table empty)",
        },
    },
}

import sqlite3
import struct
from pathlib import PurePosixPath

from google.protobuf.message import DecodeError

from scripts.artifacts.storagePathViews import android_user, canonical_path, union_view_rows, unique_files, user_files
from scripts.ilapfuncs import (artifact_processor, check_in_media, convert_unix_ts_to_utc, decode_protobuf,
                               does_table_exist_in_db, get_sqlite_db_records, logfunc, null_absent_columns)

_DECODE_ERRORS = (DecodeError, ValueError, TypeError, KeyError, IndexError, OverflowError,
                  struct.error)
_TRANSCRIPT_TYPES = {'1': {'type': 'message', 'name': '', 'message_typedef': {
    '1': {'type': 'bytes', 'name': ''}, '2': {'type': 'bytes', 'name': ''},
    '3': {'type': 'int', 'name': ''}, '4': {'type': 'int', 'name': ''}}}}
_AUDIO_SIDES = {1: 'Downlink and uplink', 2: 'Uplink (this phone)', 3: 'Downlink (other party)'}


def _posix(path):
    return str(path).replace('\\', '/')


def _file_name(path):
    return PurePosixPath(_posix(path)).name


@artifact_processor
def get_callTranscription(context):
    file_rows = []
    for file_found in unique_files(context, keep_differing_views=True):
        if not file_found.endswith('-transcription.pb'):
            continue
        copy_rows = []
        file_rows.append((file_found, copy_rows))
        relative = context.get_relative_path(file_found)
        try:
            with open(file_found, 'rb') as transcript:
                values, _types = decode_protobuf(transcript.read(), _TRANSCRIPT_TYPES)
            entries = values.get('1', [])
            # A file with one entry decodes to that entry instead of a list.
            for entry in entries if isinstance(entries, list) else [entries]:
                side = entry.get('4', '')
                copy_rows.append((
                    convert_unix_ts_to_utc(entry.get('3')) or '', _AUDIO_SIDES.get(side, side),
                    entry.get('2', b'').decode('utf-8', 'replace'), _file_name(file_found), android_user(relative)))
        except (OSError, *_DECODE_ERRORS) as error:
            logfunc(f'Call Transcriptions: could not read {relative}: {error}')

    data_headers = (('Timestamp', 'datetime'), 'Side of Call', 'Transcript', 'Filename', 'Android User')
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)


def _records(context, path, table, query):
    """The rows of a query, or those read before a damaged page stops it."""
    rows = []
    try:
        if does_table_exist_in_db(path, table):
            for row in get_sqlite_db_records(path, null_absent_columns(path, query)):
                rows.append(row)
    except sqlite3.DatabaseError as error:
        logfunc(f'Call Notes: {table} of {context.get_relative_path(path)} could be read only in part: {error}')
    return rows


def _by_call(context, path, table, columns):
    """{fermat_data createdTimestampMs: [row, ...]} for one of the tables that name a call."""
    rows = {}
    query = f'SELECT fermatDataCreatedTimestampMs, {columns} FROM {table} ORDER BY rowid'
    for created, *row in _records(context, path, table, query):
        rows.setdefault(created, []).append(row)
    return rows


def _media(staged, name):
    """The media references of the staged copies of one recording that could be registered."""
    references = (check_in_media(path, name) for path in staged)
    return [reference for reference in references if reference]


def _audio_text(path, side, duration):
    length = f'{duration / 1000:.1f} s' if isinstance(duration, int) else ''
    return f"{path} ({', '.join(part for part in (side, length) if part)})"


@artifact_processor
def google_dialer_call_notes(context):
    file_rows = []
    recordings = {}  # {path with its storage view normalized: [staged files]}
    named = set()
    omitted = {}  # {rollback copy left out: the identical live file kept for it}
    kept = unique_files(context, keep_differing_views=True, snapshot_copies=omitted)
    for stored, staged in [(path, path) for path in kept] + list(omitted.items()):
        relative = _posix(context.get_relative_path(stored))
        if '/fermat_files/' in relative and not relative.endswith('.pb'):
            recordings.setdefault(canonical_path(relative)[0], []).append(staged)

    for path, user in user_files(context, 'fermat.db', keep_differing_views=True):
        copy_rows = []
        file_rows.append((path, copy_rows))
        folder = canonical_path(context.get_relative_path(path))[0].rsplit('/', 1)[0] + '/fermat_files/'
        summaries = _by_call(context, path, 'fermat_summary_state', 'summary')
        audio = _by_call(context, path, 'fermat_audio', 'audioFilePath, audioSourceType, durationMs')
        transcripts = _by_call(context, path, 'fermat_transcription_state', 'transcriptionPath')
        query = 'SELECT createdTimestampMs, callEndedTimestampMs, callId FROM fermat_data ORDER BY createdTimestampMs'
        for created, ended, call_id in _records(context, path, 'fermat_data', query):
            media = []
            for audio_path, _side, _duration in audio.get(created, []):
                staged = recordings.get(folder + _file_name(audio_path), ())
                named.update(staged)
                media.extend(_media(staged, _file_name(audio_path)))
            copy_rows.append((
                convert_unix_ts_to_utc(created) or '', convert_unix_ts_to_utc(ended) or '',
                '\n\n'.join(text for (text,) in summaries.get(created, []) if text),
                media[0] if len(media) == 1 else media or '',
                '\n'.join(_audio_text(*row) for row in audio.get(created, [])),
                '\n'.join(text for (text,) in transcripts.get(created, []) if text), call_id, user))

    data_list = union_view_rows(context, file_rows)
    sources = [path for path, _rows in file_rows]
    for staged in dict.fromkeys(path for paths in recordings.values() for path in paths):
        if staged not in named:
            sources.append(staged)
            name, user = _file_name(staged), android_user(context.get_relative_path(staged))
            data_list.extend(('', '', '', reference, name, '', None, user) for reference in _media([staged], name))

    data_headers = (
        ('Call Created (record key)', 'datetime'), ('Call Ended', 'datetime'), 'Summary', ('Recording', 'media'),
        'Audio Files', 'Transcript Files', 'Call ID', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
