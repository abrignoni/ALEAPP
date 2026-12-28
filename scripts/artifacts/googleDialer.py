__artifacts_v2__ = {
    "googleDialerContactScores": {
        "name": "Google Dialer Contact Scores",
        "description": "Normalized phone numbers and their stored suggestion scores in Google Phone.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-12-01",
        "last_update_date": "2026-12-01",
        "category": "Calls & Contacts",
        "notes": "ContactScore pairs each number with a SQLite REAL value. The score is shown "
                 "at round-trip precision. The table records neither an event time nor a call count. "
                 "The Google Phone build on the tested image defines ContactScore in "
                 "com.android.dialer.suggestcontacts.impl.database and queries it by descending score. "
                 "Source identified in the Cellebrite CTF 2026 walkthrough, Dragna question 18.",
        "paths": ('*/com.google.android.dialer/databases/suggest_contact_database*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "phone",
        "sample_data": {"dragna_pixel9a_a16": "Android 16 | com.google.android.dialer vc 20129568 | 2 rows"},
    },
    "googleDialerAnnotatedCallLog": {
        "name": "Google Dialer Annotated Call Log",
        "description": "Call log kept by the Google Phone app (annotated_call_log.db). "
                       "Call Type and Presentation are labelled with the Android "
                       "CallLog.Calls constants, which the AOSP Dialer source says "
                       "these columns copy (Reference: AOSP Dialer, "
                       "AnnotatedCallLogContract.java, "
                       "https://android.googlesource.com/platform/packages/apps/Dialer/+/544da8ba78258e430b16f08dfd5a95133f66dfb1/java/com/android/dialer/calllog/database/contract/AnnotatedCallLogContract.java). "
                       "The Google build of the app is not open source, so this "
                       "mapping is taken from the AOSP code.",
        "author": "@abrignoni, @prcharan592",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Contact Name, Number Label, Number Location, Contact Source, Spam, Blocked and Business are read "
                 "from the number_attributes column, a NumberAttributes protobuf. Field numbers and meanings come "
                 "from AOSP Dialer number_attributes.proto (https://android.googlesource.com/platform/packages/apps/Dialer/+/544da8ba78258e430b16f08dfd5a95133f66dfb1/java/com/android/dialer/calllog/database/contract/number_attributes.proto#L27-L79): "
                 "1 name, 5 number_type_label, 6 is_business, 9 is_blocked, 10 is_spam, 11 contact_source and 13 "
                 "geolocation. Contact Source is labelled with the ContactSource.Type values of AOSP "
                 "contact_source.proto (https://android.googlesource.com/platform/packages/apps/Dialer/+/544da8ba78258e430b16f08dfd5a95133f66dfb1/java/com/android/dialer/logging/contact_source.proto#L18-L53); a value outside "
                 "that list is shown as stored. The Google build of the app is not open source, so these field "
                 "numbers are AOSP's. Each value is what the app last stored for the number on that row; Blocked "
                 "and Spam describe the number, not that call. Number Location is the app's display "
                 "description of the number's geolocation (for example a city or region), which describes the "
                 "number, not where the phone or the other party was. A field the protobuf does not hold is blank; "
                 "a protobuf that cannot be read leaves all seven blank, and the log counts such rows. Checked on "
                 "four private extractions (2,053 rows): Contact Name matched the contact name in "
                 "phone_lookup_history.db for the same number on every row where both were set, and so did Number "
                 "Label; Contact Source was Personal contact on exactly those rows; Business was Yes on exactly the "
                 "rows whose Contact Source was Business (People API). On those extractions the geocoded_location "
                 "column (Geocoded Location) was empty on every row while Number Location was set on most rows, and "
                 "on three of the four Blocked was No on every row, on one Spam was No on every row, and on two "
                 "Business was No on every row. Spam and Blocked were not compared with another record. None of "
                 "the public images listed in admin/image_manifest.json was checked for these columns; the test "
                 "fixture is synthetic.",
        "paths": ('*/com.google.android.dialer/databases/annotated_call_log.db*',
                  '*/com.google.android.apps.messaging/databases/annotated_call_log.db*'),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.google.android.dialer vc 19806568 | 705 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.dialer vc 19106378 | 12 rows",
            "pixel7a_a14": "Android 14 | com.google.android.dialer vc 15435008 | 501 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.dialer vc 11945968 | 42 rows",
        },
    },
    "googleDialerPhoneLookupHistory": {
        "name": "Google Dialer Phone Lookup History",
        "description": "Caller-id information cached per phone number by the Google Phone "
                       "app (phone_lookup_history.db). The contact name, label and lookup "
                       "URI come from the device contacts (Cp2Info) and the CNAP name from "
                       "the carrier, per the AOSP Dialer phone_lookup_info.proto "
                       "(https://android.googlesource.com/platform/packages/apps/Dialer/+/544da8ba78258e430b16f08dfd5a95133f66dfb1/java/com/android/dialer/phonelookup/phone_lookup_info.proto). "
                       "Field 13.1 (existing text projection) shows the current decoded text "
                       "projection of numbered field 13.1; its meaning is not established here.",
        "author": '@AlexisBrignoni, Codex',
        "creation_date": "2026-07-30",
        "last_update_date": '2026-10-07',
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": 'Field 13.1 is a numbered-field label; its meaning is not established here. The existing decoder and text helper are unchanged: the helper selects the first item of a repeated value along the selected path, decodes bytes as UTF-8 with replacement, keeps strings, and returns an empty string for missing, numeric or unsupported values. A decode failure retains the row with empty lookup fields. The protobuf blob is not retained in the seven-column output, and the text projection does not preserve all bytes or repeated values. The preceding AOSP reference and other-field descriptions are retained research context, not newly verified by this label correction. Original artifact contribution: @abrignoni.',
        "paths": ('*/com.google.android.dialer/databases/phone_lookup_history.db*',
                  '*/com.google.android.apps.messaging/databases/phone_lookup_history.db*'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.google.android.dialer vc 19806568 | 3 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.dialer vc 19106378 | 5 rows",
            "pixel7a_a14": "Android 14 | com.google.android.dialer vc 15435008 | 446 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.dialer vc 11945968 | 22 rows",
        },
    },
    "googleDialerSmartdial": {
        "name": "Google Dialer Smartdial",
        "description": "Contacts indexed for smart dialing by the Google Phone app "
                       "(dialer.db, smartdial_table).",
        "author": "@abrignoni, Claude",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-12-19",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Last Time Used and Last Update Time are the last_time_used and "
                 "last_smartdial_update_time values read as Unix milliseconds and shown in UTC; no "
                 "source for that unit is recorded here. Last Time Used was empty on every row of the "
                 "tested images, so that reading was not exercised. On pixel3_a11 (vc 6201989) "
                 "smartdial_table has no normalized_number column, and Normalized Number is empty "
                 "on every row there.",
        "paths": ('*/com.google.android.dialer/databases/dialer.db*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.google.android.dialer vc 6201989 | 5 rows, no normalized_number column",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.dialer vc 19806568 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.google.android.dialer vc 19106378 | 14 rows",
            "pixel7a_a14": "Android 14 | com.google.android.dialer vc 15435008 | 11 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.dialer vc 11945968 | 2 rows",
        },
    },
    "googleDialerCachedNumberContacts": {
        "name": "Google Dialer Cached Number Contacts",
        "description": "Rows of the cached_number_contacts table in the Google Phone "
                       "app's dialer.db. No tested image held a row.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "",
        "paths": ('*/com.google.android.dialer/databases/dialer.db*',),
        "output_types": "standard",
        "artifact_icon": "user-check",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.google.android.dialer vc 19806568 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.dialer vc 19106378 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.dialer vc 15435008 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.dialer vc 11945968 | 0 rows",
        },
    },
}

import os
import sqlite3

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, decode_protobuf, does_column_exist_in_db, logfunc
from scripts.artifacts.storagePathViews import unique_files, union_view_rows

# Android CallLog.Calls type constants
CALL_TYPES = {
    1: 'Incoming',
    2: 'Outgoing',
    3: 'Missed',
    4: 'Voicemail',
    5: 'Rejected',
    6: 'Blocked',
    7: 'Answered Externally',
}

# Android CallLog.Calls presentation constants
PRESENTATIONS = {
    1: 'Allowed',
    2: 'Restricted',
    3: 'Unknown',
    4: 'Payphone',
    5: 'Unavailable',
}


_MAX_FIELD_NUMBER = (1 << 29) - 1  # the largest field number protobuf allows

# NumberAttributes field numbers (AOSP number_attributes.proto).
_NA_NAME, _NA_LABEL, _NA_BUSINESS, _NA_BLOCKED, _NA_SPAM, _NA_SOURCE, _NA_LOCATION = 1, 5, 6, 9, 10, 11, 13

# ContactSource.Type (AOSP logging/contact_source.proto)
CONTACT_SOURCES = {
    0: 'Unknown',
    1: 'Personal contact',
    2: 'Extended directory',
    3: 'Business (People API)',
    4: 'Non-business (People API)',
    5: 'CNAP',
    6: 'Cequint caller ID',
    7: 'Remote, other',
    8: 'Remote, manual entry',
    9: 'Google Voice short code',
    10: 'Customer service applications',
    11: 'Knowledge Graph',
}


def _varint(buf, pos):
    '''(value, next position) of the protobuf varint at pos; ValueError when it runs off the end.'''
    value = shift = 0
    while True:
        if pos >= len(buf) or shift > 63:
            raise ValueError('truncated varint')
        byte = buf[pos]
        if shift == 63 and byte > 1:
            raise ValueError('varint wider than 64 bits')
        value |= (byte & 0x7F) << shift
        pos += 1
        shift += 7
        if not byte & 0x80:
            return value, pos


def _protobuf_fields(blob):
    '''{(field number, wire type): last value} of a protobuf message: varints as int, the other wire
    types as bytes. The last occurrence wins, as for a singular field in protobuf. Every field is walked
    by its wire type, so a value that does not fit raises ValueError. A group (wire types 3 and 4) is
    skipped through its matching end tag, nested groups included; its fields are not kept.'''
    buf = bytes(blob)
    fields, pos = {}, 0
    groups = []  # field numbers of the groups being skipped, innermost last
    while pos < len(buf):
        key, pos = _varint(buf, pos)
        number, wire_type = key >> 3, key & 7
        if not 1 <= number <= _MAX_FIELD_NUMBER:
            raise ValueError(f'field number {number} outside 1 to 2^29 - 1')
        if wire_type == 3:
            groups.append(number)
            continue
        if wire_type == 4:
            if not groups or groups.pop() != number:
                raise ValueError(f'end of group {number} without its start')
            continue
        if wire_type == 0:
            value, pos = _varint(buf, pos)
        elif wire_type == 2:
            size, pos = _varint(buf, pos)
            if pos + size > len(buf):
                raise ValueError('length-delimited field runs off the end')
            value, pos = buf[pos:pos + size], pos + size
        elif wire_type in (1, 5):
            size = 8 if wire_type == 1 else 4
            if pos + size > len(buf):
                raise ValueError('fixed-width field runs off the end')
            value, pos = buf[pos:pos + size], pos + size
        else:
            raise ValueError(f'wire type {wire_type}')
        if not groups:
            fields[(number, wire_type)] = value
    if groups:
        raise ValueError(f'group {groups[-1]} is not closed')
    return fields


def _number_attributes(blob):
    '''(name, label, location, contact source, spam, blocked, business) from a NumberAttributes
    protobuf; all blank when the column is NULL or an empty BLOB. ValueError when it cannot be read,
    including a value stored as INTEGER, REAL or TEXT.'''
    if blob is None:
        return ('',) * 7
    if not isinstance(blob, (bytes, bytearray, memoryview)):
        raise ValueError('not a blob')
    if not len(blob):
        return ('',) * 7
    fields = _protobuf_fields(blob)

    def text(number):  # string fields are length-delimited (wire type 2) and hold UTF-8
        value = fields.get((number, 2))
        return value.decode('utf-8') if value is not None else ''  # UnicodeDecodeError is a ValueError

    def flag(number):  # bool fields are varints (wire type 0)
        value = fields.get((number, 0))
        return ('Yes' if value else 'No') if value is not None else ''

    source = fields.get((_NA_SOURCE, 0))
    if source is not None:
        source &= 0xFFFFFFFF  # an enum is a signed 32-bit value; a negative one is written as ten bytes
        source -= (1 << 32) if source >= 1 << 31 else 0
    source = CONTACT_SOURCES.get(source, source) if source is not None else ''
    return (text(_NA_NAME), text(_NA_LABEL), text(_NA_LOCATION), source, flag(_NA_SPAM), flag(_NA_BLOCKED),
            flag(_NA_BUSINESS))


def _db_files(context):
    '''The db globs also match -journal/-wal/-shm sidecars; keep only the databases.'''
    return [str(x) for x in unique_files(context) if str(x).endswith('.db')]


@artifact_processor
def googleDialerContactScores(context):
    sources = [path for path in unique_files(context, keep_differing_views=True)
               if os.path.basename(path) == 'suggest_contact_database']
    per_file = []
    for path in sources:
        rows = []
        per_file.append((path, rows))
        source = context.get_relative_path(path)
        try:
            records = get_sqlite_db_records(path, 'SELECT normalizedNumber, score FROM ContactScore')
            for number, score in records:
                rows.append((number, score, source))
        except sqlite3.DatabaseError as error:
            logfunc(f"Could not read Google Dialer contact scores from {source}: {error}")
    headers = (('Normalized Number', 'phonenumber'), ('Score', 'number'), 'Source File')
    return headers, union_view_rows(context, per_file, ignore=(2,)), '\n'.join(sources)


def _ms_to_utc(value):
    if not value:
        return ''
    return convert_unix_ts_to_utc(int(value) / 1000)


def _pb_str(node, *path):
    '''Defensively walk a blackboxprotobuf dict and return the value at path as text.'''
    cur = node
    for key in path:
        if isinstance(cur, list):
            cur = cur[0] if cur else None
        if not isinstance(cur, dict):
            return ''
        cur = cur.get(key)
    if isinstance(cur, list):
        cur = cur[0] if cur else None
    if isinstance(cur, bytes):
        return cur.decode('utf-8', 'replace')
    if isinstance(cur, str):
        return cur
    return ''


@artifact_processor
def googleDialerAnnotatedCallLog(context):
    data_list = []
    source_path = ''

    unreadable = 0
    for file_found in _db_files(context):
        # SQLite folds only ASCII letters when it matches a column name, and the name
        # looked for is ASCII, so only an ASCII name can match it
        columns = {name.lower()
                   for name in (str(row[1])
                                for row in get_sqlite_db_records(file_found, 'PRAGMA table_info(AnnotatedCallLog)'))
                   if name.isascii()}
        attributes = 'number_attributes' if 'number_attributes' in columns else 'NULL'
        db_records = get_sqlite_db_records(file_found, f'''
            SELECT timestamp, formatted_number, raw_number, call_type, presentation,
                   duration, geocoded_location, phone_account_id, is_read, new,
                   is_voicemail_call, voicemail_transcription, {attributes}
            FROM AnnotatedCallLog
            ORDER BY timestamp DESC
        ''')

        for row in db_records:
            source_path = file_found
            try:
                number_attributes = _number_attributes(row[12])
            except ValueError:
                number_attributes = ('',) * 7
                unreadable += 1
            data_list.append((
                _ms_to_utc(row[0]),
                row[1],
                row[2],
                *number_attributes,
                CALL_TYPES.get(row[3], row[3]),
                PRESENTATIONS.get(row[4], row[4]),
                row[5],
                row[6],
                row[7],
                row[8],
                row[9],
                row[10],
                row[11],
            ))

    data_headers = (
        ('Timestamp', 'datetime'),
        ('Formatted Number', 'phonenumber'),
        ('Raw Number', 'phonenumber'),
        'Contact Name',
        'Number Label',
        'Number Location',
        'Contact Source',
        'Spam',
        'Blocked',
        'Business',
        'Call Type',
        'Presentation',
        'Duration (Seconds)',
        'Geocoded Location',
        'Phone Account ID',
        'Is Read',
        'New',
        'Is Voicemail Call',
        'Voicemail Transcription',
    )
    if unreadable:
        logfunc(f'Google Dialer Annotated Call Log: number_attributes could not be read on {unreadable} row(s); '
                'their Contact Name to Business columns are blank')
    return data_headers, data_list, source_path


@artifact_processor
def googleDialerPhoneLookupHistory(context):
    data_list = []
    source_path = ''

    for file_found in _db_files(context):
        db_records = get_sqlite_db_records(file_found, '''
            SELECT normalized_number, phone_lookup_info, last_modified
            FROM PhoneLookupHistory
            ORDER BY last_modified DESC, PhoneLookupHistory.rowid
        ''')

        for row in db_records:
            source_path = file_found
            name = label = lookup_uri = cnap_name = location = ''
            try:
                info, _ = decode_protobuf(row[1])
                # PhoneLookupInfo: 1 = default_cp2_info (Cp2ContactInfo: 1 name,
                # 5 label, 7 lookup_uri), 7 = cnap_info (1 name)
                name = _pb_str(info, '1', '1', '1')
                label = _pb_str(info, '1', '1', '5')
                lookup_uri = _pb_str(info, '1', '1', '7')
                cnap_name = _pb_str(info, '7', '1')
                location = _pb_str(info, '13', '1')
            except Exception:  # pylint: disable=broad-exception-caught
                pass  # unparseable protobuf blob; keep the row with empty lookup fields
            data_list.append((
                _ms_to_utc(row[2]),
                row[0],
                name,
                label,
                cnap_name,
                location,
                lookup_uri,
            ))

    data_headers = (
        ('Last Modified', 'datetime'),
        ('Number', 'phonenumber'),
        'Contact Name',
        'Number Label',
        'CNAP Name',
        'Field 13.1 (existing text projection)',
        'Contact Lookup URI',
    )
    return data_headers, data_list, source_path


@artifact_processor
def googleDialerSmartdial(context):
    data_list = []
    source_path = ''

    for file_found in _db_files(context):
        # The dialer.db on pixel3_a11 has no normalized_number column, and naming a
        # missing column fails the whole query, so it is selected as NULL there.
        normalized = ('normalized_number'
                      if does_column_exist_in_db(file_found, 'smartdial_table', 'normalized_number')
                      else 'NULL')
        db_records = get_sqlite_db_records(file_found, f'''
            SELECT display_name, phone_number, {normalized}, contact_id,
                   last_smartdial_update_time, last_time_used, times_used, starred
            FROM smartdial_table
            ORDER BY display_name, smartdial_table.rowid
        ''')

        for row in db_records:
            source_path = file_found
            data_list.append((
                _ms_to_utc(row[5]),
                _ms_to_utc(row[4]),
                row[0],
                row[1],
                row[2],
                row[3],
                row[6],
                row[7],
            ))

    data_headers = (
        ('Last Time Used', 'datetime'),
        ('Last Update Time', 'datetime'),
        'Display Name',
        ('Phone Number', 'phonenumber'),
        ('Normalized Number', 'phonenumber'),
        'Contact ID',
        'Times Used',
        'Starred',
    )
    return data_headers, data_list, source_path


@artifact_processor
def googleDialerCachedNumberContacts(context):
    data_list = []
    source_path = ''

    for file_found in _db_files(context):
        db_records = get_sqlite_db_records(file_found, '''
            SELECT time_last_updated, number, normalized_number, display_name,
                   phone_label, source_name, photo_uri, lookup_key
            FROM cached_number_contacts
            ORDER BY time_last_updated DESC
        ''')

        for row in db_records:
            source_path = file_found
            data_list.append((
                _ms_to_utc(row[0]),
                row[1],
                row[2],
                row[3],
                row[4],
                row[5],
                row[6],
                row[7],
            ))

    data_headers = (
        ('Time Last Updated', 'datetime'),
        ('Number', 'phonenumber'),
        ('Normalized Number', 'phonenumber'),
        'Display Name',
        'Phone Label',
        'Source Name',
        'Photo URI',
        'Lookup Key',
    )
    return data_headers, data_list, source_path
