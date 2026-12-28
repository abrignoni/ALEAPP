__artifacts_v2__ = {
    "get_gboardCache": {
        "name": "Gboard - Clipboard",
        "description": "Rows of the clips table in gboard_clipboard.db, with the clipboard image where the file is present. item_type and entity_type are reported as stored, including NULL, zero and unknown values. Their meanings are not established here.",
        "author": "@ydkhatri, @AlexisBrignoni, Codex",
        "creation_date": "2021-01-09",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "On the nine tested images that carry the clips table it held the same four text "
                 "entries, byte for byte, across several device makes and Android versions (one an "
                 "emulator), so these entries are not user-entered clipboard content. The stored "
                 "timestamp was not uniform across the images (seven distinct values across the "
                 "nine). Whether this store captures text the user copies was not seen on the "
                 "tested data, so the absence of user clips here is a limit of the tested data.",
        "paths": ('*/com.google.android.inputmethod.latin/databases/gboard_clipboard.db*',
                  '*/com.google.android.inputmethod.latin/files/clipboard_image/*'),
        "output_types": "standard",
        "artifact_icon": "clipboard",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.google.android.inputmethod.latin vc 175827782 | 4 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.inputmethod.latin vc 175401514 | 4 rows",
            "pixel7a_a14": "Android 14 | com.google.android.inputmethod.latin vc 128278094 | 4 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.inputmethod.latin vc 114763994 | 4 rows",
            "userb2_a13": "Android 13 | com.google.android.inputmethod.latin vc 155404870 | 4 rows",
        },
    },
    "get_gboardCache_keystrokes": {
        "name": "Gboard - Keystroke Cache",
        "description": "Text decoded from the Gboard trainingcache2, trainingcache3 and trainingcachev2 databases, with the app and input field values stored beside it. The field meanings are not sourced. In trainingcachev2 a session with no decoded text is not reported.",
        "author": "@ydkhatri",
        "creation_date": "2021-01-09",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Device Activity",
        "notes": ("The text of a payload in training_input_events_table (looked for in trainingcache2.db and "
                  "trainingcache3.db; on pixel3_a11 and pixel3_a12 it was in trainingcache2.db only) is read from "
                  "field 7, then 2, then 1, by wire type, without guessing what the other fields hold. When that "
                  "finds no text the earlier decoder is tried; no row on those two images needed it. The protobuf "
                  "decoder used before guessed those types: it rejected some payloads, and on others part of the "
                  "text was left out of the report with no message. On pixel3_a11 reading by wire type changed "
                  "the text of 13 of the 207 rows (4 had been blank, 9 had been missing words or characters), and "
                  "on pixel3_a12 the text of 38 of the 451 rows. No other column changed. The contributor of this "
                  "reading measured 3 of 173 rows on the Magnet 2022 CTF Android-001 image. A payload that gave "
                  "text and whose outer fields do not parse to its end is logged with its table and row, and the "
                  "rows after it are still read. Damage inside field 7 is not logged. Text stored before the "
                  "damage is reported; the report row does not mark it. A row with no readable text is reported "
                  "with blank text and keeps its other columns. No payload of this table on pixel3_a11 or "
                  "pixel3_a12 was damaged; that path is covered by unit tests only. The 86 trainingcache3.db rows "
                  "on pixel3_a11 come from the text columns of tf_table and are not decoded. In "
                  "trainingcachev2.db a row is a session built from several payloads, and these are still read "
                  "with the guessing decoder: an input payload that does not decode adds no text to its session, "
                  "a session payload that does not decode leaves App and Input Name blank, and a session left "
                  "with no text is not reported. The report row does not mark the failure; the log names the "
                  "table and row. A value the decoder takes for a nested message, or files under a second key, is "
                  "left out with no log line. On pixel3_a11 that left App blank on 4 of the 173 reported sessions "
                  "and Input Name on 7, left 2 sessions short of text, and 2 more sessions were not reported at "
                  "all."),
        "paths": ('*/com.google.android.inputmethod.latin/databases/trainingcache*.db*',),
        "output_types": "standard",
        "artifact_icon": "brand-chrome",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.google.android.inputmethod.latin vc 175827782 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.inputmethod.latin vc 175401514 | 0 rows",
            "pixel3_a11": "Android 11 | 466 rows",
            "pixel3_a12": "Android 12 | 451 rows",
            "pixel7a_a14": "Android 14 | com.google.android.inputmethod.latin vc 128278094 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.inputmethod.latin vc 114763994 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.inputmethod.latin vc 155404870 | 0 rows",
        },
    },
    "get_gboardCache_sessions": {
        "name": "Gboard - Sessions",
        "description": "Gboard keyboard input sessions (trainingcachev3.db)",
        "author": "@ydkhatri",
        "creation_date": "2021-01-09",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "When the extraction holds this database under more than one storage path (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is reported once, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. On emu_a15_oss_v2 this added 1 row (36 to 37). Each Android user's copy is read on its own, and an Android User column names the user whose storage held each row (blank for a row read from a rollback snapshot, whose user the column does not resolve; no tested image carried such a snapshot of this store).",
        "paths": ('*/com.google.android.inputmethod.latin/databases/trainingcachev3.db*',),
        "output_types": "standard",
        "artifact_icon": "brand-chrome",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.google.android.inputmethod.latin vc 175827782 | 12 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.inputmethod.latin vc 175401514 | 359 rows",
            "pixel7a_a14": "Android 14 | com.google.android.inputmethod.latin vc 128278094 | 230 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.inputmethod.latin vc 114763994 | 357 rows across 2 Android users",
            "userb2_a13": "Android 13 | com.google.android.inputmethod.latin vc 155404870 | 70 rows",
        },
    }
}

import datetime
import os
import sqlite3
import struct

from google.protobuf.message import DecodeError

from scripts.ilapfuncs import decode_protobuf, is_sqlite_sidecar

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, \
    does_table_exist_in_db, check_in_media
from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files


class keyboard_event:
    def __init__(self, event_id, app, text, textbox_name, textbox_id, event_date, start_date='', end_date=''):
        self.id = event_id
        self.app = app
        self.text = text
        self.textbox_name = textbox_name
        self.textbox_id = textbox_id
        self.event_date = event_date
        self.start_date = start_date
        self.end_date = end_date


def _str_to_utc(value):
    '''Parse a SQLite datetime(...,'unixepoch') 'YYYY-MM-DD HH:MM:SS' UTC string to an aware datetime.'''
    if not value:
        return ''
    try:
        return datetime.datetime.strptime(value, '%Y-%m-%d %H:%M:%S').replace(tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError):
        return ''


_DECODE_ERRORS = (DecodeError, ValueError, TypeError, KeyError, IndexError, struct.error)


def _read_varint(buf, pos):
    '''The varint at pos and the position after it. ValueError when the buffer ends inside it.'''
    result = 0
    shift = 0
    while True:
        if pos >= len(buf) or shift > 63:
            raise ValueError('varint is cut off or longer than 10 bytes')
        byte = buf[pos]
        pos += 1
        result |= (byte & 0x7f) << shift
        if not byte & 0x80:
            return result, pos
        shift += 7


def _wire_fields(buf):
    '''Yield (field number, wire type, value) for each field of one protobuf message.

    The value is the bytes of a length-delimited field and None for every other wire type. A
    field is skipped by its wire type and nothing is guessed about what it holds. ValueError at
    the first field that is not well formed; the fields before it have already been yielded.
    Groups (wire types 3 and 4) are not skipped: their end cannot be found without parsing them.
    '''
    pos = 0
    end = len(buf)
    while pos < end:
        key, pos = _read_varint(buf, pos)
        number, wire = key >> 3, key & 7
        if number == 0:
            raise ValueError('field number 0')
        value = None
        if wire == 0:
            _, pos = _read_varint(buf, pos)
        elif wire in (1, 5):
            pos += 8 if wire == 1 else 4
            if pos > end:
                raise ValueError('fixed-width field runs past the end of the message')
        elif wire == 2:
            length, pos = _read_varint(buf, pos)
            if pos + length > end:
                raise ValueError('length-delimited field runs past the end of the message')
            value = buf[pos:pos + length]
            pos += length
        else:
            raise ValueError(f'unsupported wire type {wire}')
        yield number, wire, value


def _children(buf, number):
    '''The length-delimited fields numbered `number` in one message, in order.

    A field that is not well formed ends the scan of this message; what was read before it is
    returned.
    '''
    found = []
    try:
        for field_number, wire, value in _wire_fields(buf):
            if field_number == number and wire == 2:
                found.append(value)
    except ValueError:
        pass
    return found


def _recover_trainingcache2(blob):
    '''Text items of a training_input_events_table payload, read by walking field 7 > 2 > 1.

    The protobuf decoder guesses what the fields it has no type for hold. A guess that failed made
    it reject some payloads. On others, items whose unnamed fields did not fit the types guessed
    from an earlier item came back under the key '2-1', not '2', so reading '2' missed their text.
    This walk skips those fields by wire type instead. The result has the shape the decoder
    returns for the same payload, or is {} when the walk finds no text item.
    '''
    if not isinstance(blob, (bytes, bytearray)):
        return {}
    items = []
    for field7 in _children(bytes(blob), 7):
        for field2 in _children(field7, 2):
            items.extend({'1': text} for text in _children(field2, 1))
    return {'7': {'2': items}} if items else {}


def _log_if_damaged(blob, file_found, table, row_id):
    '''A log line when text was read from a payload whose outer fields do not parse to its end.'''
    try:
        for _ in _wire_fields(blob):
            pass
    except ValueError as ex:
        logfunc(f'gboard: payload of {table} row {row_id} in {file_found} is damaged ({ex}); '
                f'only what could be read before the damage is reported')


def _decode(blob, typedef, file_found, table, row_id):
    '''One protobuf payload decoded, or {} and a log line when it does not decode.

    Each payload is decoded on its own, so one that does not decode costs only what it held,
    and the rows after it are still read.
    '''
    try:
        data, _ = decode_protobuf(blob, typedef)
        return data if isinstance(data, dict) else {}
    except _DECODE_ERRORS as ex:
        logfunc(f'gboard: payload of {table} row {row_id} in {file_found} did not decode '
                f'({ex}); its content is not reported')
        return {}


def _text(item):
    '''Field 1 of a decoded text item as UTF-8, or '' when it is not a single bytes value.'''
    value = item.get('1', b'') if isinstance(item, dict) else b''
    return value.decode('utf8', 'ignore') if isinstance(value, bytes) else ''


def _events_trainingcache2(file_found):
    events = []
    db = open_sqlite_db_readonly(file_found)
    db.row_factory = sqlite3.Row
    cursor = db.cursor()
    if does_table_exist_in_db(file_found, 'training_input_events_table'):
        try:
            cursor.execute('''
                SELECT _id, _payload, f2 as app, f4 as textbox_name, f5 as textbox_id,
                datetime(f9/1000, "unixepoch") as ts
                FROM training_input_events_table
            ''')
            pb_types = {'7': {'type': 'message', 'message_typedef':
                              {'2': {'type': 'message', 'message_typedef':
                                     {'1': {'name': '', 'type': 'bytes'}}}}}}
            for row in cursor.fetchall():
                data = _recover_trainingcache2(row['_payload'])
                if data:
                    _log_if_damaged(row['_payload'], file_found, 'training_input_events_table', row['_id'])
                else:
                    data = _decode(row['_payload'], pb_types, file_found, 'training_input_events_table',
                                   row['_id'])
                field7 = data.get('7')
                texts = field7.get('2', []) if isinstance(field7, dict) else []
                text_typed = ''
                if texts:
                    if isinstance(texts, list):
                        for t in texts:
                            text_typed += _text(t)
                    else:
                        text_typed = _text(texts)
                events.append(keyboard_event(row['_id'], row['app'], text_typed,
                                             row['textbox_name'], row['textbox_id'], row['ts']))
        except (sqlite3.Error, TypeError, ValueError) as ex:
            logfunc(f'gboard trainingcache2 error reading {file_found}: {ex}')
    elif does_table_exist_in_db(file_found, 'tf_table'):
        try:
            cursor.execute('''
                SELECT s._id, ts, f3_concat as text_entered, s.f7 as textbox_name, s.f8 as app, s.f9,
                datetime(s.f10/1000, 'unixepoch') as start_ts, datetime(s.f11/1000, 'unixepoch') as end_ts
                FROM
                (SELECT datetime(_timestamp/1000, 'unixepoch') as ts, f1,
                group_concat(f3, '') as f3_concat FROM tf_table GROUP BY f1) x
                LEFT JOIN s_table s on s.f1=x.f1
            ''')
            for row in cursor.fetchall():
                events.append(keyboard_event(row['_id'], row['app'], row['text_entered'],
                                             row['textbox_name'], '', row['ts'], row['start_ts'], row['end_ts']))
        except (sqlite3.Error, TypeError, ValueError) as ex:
            logfunc(f'gboard trainingcache2 error reading {file_found}: {ex}')
    db.close()
    return events


def _events_trainingcachev2(file_found):
    events = []
    db = open_sqlite_db_readonly(file_found)
    db.row_factory = sqlite3.Row
    cursor = db.cursor()
    try:
        cursor.execute('''
            SELECT i._payload as data_proto, s._payload as desc_proto,
            datetime(i._timestamp/1000, 'unixepoch') as ts1, datetime(s._timestamp/1000, 'unixepoch') as ts2,
            s._id as session, i._id as id
            FROM input_action_table i LEFT JOIN session_table s ON s._session_id=i._session_id
        ''')
        last_session = None
        ke = None
        for row in cursor.fetchall():
            session = row['session']
            if last_session != session:
                if ke and ke.text:
                    events.append(ke)
                last_session = session
                ke = keyboard_event(row['id'], '', '', '', '', row['ts2'], row['ts1'], row['ts1'])
                desc_proto = row['desc_proto']
                if desc_proto:
                    desc = _decode(desc_proto, None, file_found, 'session_table', row['session'])
                    try:
                        ke.textbox_name = desc.get('6', b'').decode('utf8', 'ignore')
                    except AttributeError:
                        pass
                    try:
                        ke.app = desc.get('7', b'').decode('utf8', 'ignore')
                    except AttributeError:
                        pass
            ke.end_date = row['ts1']
            data_proto = row['data_proto']
            if data_proto:
                data = _decode(data_proto, None, file_found, 'input_action_table', row['id'])
                input_dict = data.get('6', None)
                if isinstance(input_dict, dict):
                    chars_items = input_dict.get('4', {})
                    items = chars_items if isinstance(chars_items, list) else [chars_items]
                    ke.text += ''.join(_text(item) for item in items)
        if ke and ke.text:
            events.append(ke)
    except (sqlite3.Error, TypeError, ValueError) as ex:
        logfunc(f'gboard trainingcachev2 error reading {file_found}: {ex}')
    db.close()
    return events


@artifact_processor
def get_gboardCache(context):
    files_found = unique_files(context)
    source_path = ''
    data_list = []
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('gboard_clipboard.db'):
            continue
        source_path = file_found
        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        cursor.execute('''
            SELECT datetime(timestamp/1000,'unixepoch'), text, html_text, uri,
            item_type,
            entity_type,
            _id,
            replace(uri, rtrim(uri, replace(uri, '/', '')), '')
            FROM clips
        ''')
        rows = cursor.fetchall()
        db.close()
        for row in rows:
            image = ''
            file_key = str(row[7])
            if file_key:
                for match in files_found:
                    match = str(match)
                    if is_sqlite_sidecar(match):
                        continue
                    if file_key in match:
                        image = check_in_media(match, os.path.basename(match))
                        break
            data_list.append((_str_to_utc(row[0]), row[1], row[2], row[3], image, row[4], row[5], row[6]))

    data_headers = (('Timestamp', 'datetime'), 'Text', 'HTML Text', 'URI', ('Image', 'media'),
                    'item_type (as stored)', 'entity_type (as stored)', 'ID')
    return data_headers, data_list, source_path


@artifact_processor
def get_gboardCache_keystrokes(context):
    files_found = unique_files(context)
    source_paths = []
    data_list = []
    for file_found in files_found:
        file_found = str(file_found)
        if '/mirror/' in file_found or '\\mirror\\' in file_found:
            continue
        if file_found.endswith(('trainingcache2.db', 'trainingcache3.db')):
            events = _events_trainingcache2(file_found)
        elif file_found.endswith('trainingcachev2.db'):
            events = _events_trainingcachev2(file_found)
        else:
            continue
        source_paths.append(file_found)
        name = os.path.basename(file_found)
        for ke in events:
            data_list.append((_str_to_utc(ke.event_date), name, ke.id, ke.text, ke.app,
                              ke.textbox_name, ke.textbox_id))

    data_headers = (('Event Timestamp', 'datetime'), 'Source', 'ID', 'Text', 'App', 'Input Name', 'Input ID')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_gboardCache_sessions(context):
    files_found = unique_files(context, keep_differing_views=True)
    source_paths = []
    file_rows = []
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('trainingcachev3.db'):
            continue
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        source_paths.append(file_found)
        user = android_user(context.get_relative_path(file_found))
        cursor = db.cursor()
        try:
            cursor.execute('''
                SELECT datetime(session._session_id / 1000, 'unixepoch'),
                datetime(session._timestamp_ / 1000, 'unixepoch'),
                session._session_id, session.package_name
                FROM session
            ''')
            rows = cursor.fetchall()
        except sqlite3.Error:
            rows = []
        db.close()
        file_rows.append((file_found, [(_str_to_utc(row[0]), _str_to_utc(row[1]), user, row[2], row[3]) for row in rows]))

    data_list = union_view_rows(context, file_rows)

    data_headers = (('_session_id (as timestamp)', 'datetime'), ('_timestamp_', 'datetime'),
                    'Android User', 'Session ID', 'Application')
    return data_headers, data_list, '\n'.join(source_paths)
