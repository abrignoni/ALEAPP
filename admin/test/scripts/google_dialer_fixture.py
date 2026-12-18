"""Synthetic Google Phone annotated_call_log.db for the number_attributes tests.

The AnnotatedCallLog columns are those of AOSP AnnotatedCallLogContract.java; number_attributes is a
NumberAttributes protobuf written by hand in field-number order (AOSP number_attributes.proto). Every
name, number and place is invented.
"""
import os
import sqlite3
import tempfile
import zipfile

PACKAGE = 'com.google.android.dialer'
T0 = 1_760_000_000_000  # Unix ms


def _varint(value):
    value &= (1 << 64) - 1  # a negative int is written as its unsigned 64-bit form, as protobuf does
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        out.append(byte | (0x80 if value else 0))
        if not value:
            return bytes(out)


def _key(number, wire_type):
    return _varint(number << 3 | wire_type)


def text_field(number, value):
    data = value.encode('utf-8')
    return _key(number, 2) + _varint(len(data)) + data


def int_field(number, value):
    return _key(number, 0) + _varint(value)


def number_attributes(name=None, label=None, business=None, blocked=None, spam=None, source=None,
                      location=None, extra=b''):
    """A NumberAttributes message; None leaves a field out. extra is appended as is."""
    parts = []
    if name is not None:
        parts.append(text_field(1, name))
    parts.append(text_field(2, 'content://com.android.contacts/display_photo/1'))
    parts.append(int_field(3, 7))
    if label is not None:
        parts.append(text_field(5, label))
    if business is not None:
        parts.append(int_field(6, int(business)))
    if blocked is not None:
        parts.append(int_field(9, int(blocked)))
    if spam is not None:
        parts.append(int_field(10, int(spam)))
    if source is not None:
        parts.append(int_field(11, source))
    if location is not None:
        parts.append(text_field(13, location))
    return b''.join(parts) + extra


# A field number beyond AOSP's 14, in both wire types, as later Google builds write.
GOOGLE_EXTRA = text_field(26, 'extension') + int_field(32, 1)

ROWS = (
    # (timestamp, number, call_type, number_attributes)
    (T0, '+15550000001', 1, number_attributes('Alice Example', 'Mobile', False, False, False, 1,
                                              'Springfield, Region A', GOOGLE_EXTRA)),
    (T0 + 60_000, '+15550000002', 2, number_attributes('Example Pizza', '', True, True, False, 3,
                                                        'Springfield, Region A')),
    (T0 + 120_000, '+15550000003', 3, number_attributes(None, None, False, True, True, 5, 'Shelbyville')),
    (T0 + 180_000, '+15550000004', 1, number_attributes(source=42)),
    (T0 + 240_000, '+15550000005', 1, b''),
    (T0 + 300_000, '+15550000006', 1, None),
    (T0 + 360_000, '+15550000007', 1, text_field(1, 'Cut') + b'\x2a\x09Mob'),  # label runs off the end
    (T0 + 420_000, '+15550000008', 1, number_attributes('Bob', 'Work', source=1, location='Ogdenville')),
)


def build_database(path, rows=ROWS, with_attributes=True, attributes_column='number_attributes'):
    if os.path.exists(path):
        os.remove(path)
    connection = sqlite3.connect(path)
    attributes = f'{attributes_column} BLOB, ' if with_attributes else ''
    connection.execute(
        'CREATE TABLE AnnotatedCallLog (_id INTEGER PRIMARY KEY, timestamp INTEGER, number BLOB, '
        'formatted_number TEXT, raw_number TEXT, presentation INTEGER, duration INTEGER, is_read INTEGER, '
        'new INTEGER, geocoded_location TEXT, phone_account_component_name TEXT, phone_account_id TEXT, '
        f'features INTEGER, call_type INTEGER, {attributes}is_voicemail_call INTEGER, '
        'voicemail_call_tag TEXT, voicemail_transcription TEXT)')
    for index, (stamp, number, call_type, blob) in enumerate(rows):
        values = {'timestamp': stamp, 'formatted_number': f'(555) 000-000{number[-1]}', 'raw_number': number,
                  'presentation': 1 + index % 2, 'duration': 15 * index, 'is_read': index % 2, 'new': 1 - index % 2,
                  'geocoded_location': '', 'phone_account_id': str(1 + index % 2), 'call_type': call_type,
                  'is_voicemail_call': int(index == 4),
                  'voicemail_transcription': 'Invented transcription' if index == 4 else None}
        if with_attributes:
            values['number_attributes'] = blob
        names = ', '.join(values)
        connection.execute(f'INSERT INTO AnnotatedCallLog ({names}) VALUES ({", ".join("?" * len(values))})',
                           tuple(values.values()))
    connection.commit()
    connection.close()


def write_zip(target):
    """data/data and a second Android user, the second without number_attributes."""
    with tempfile.TemporaryDirectory() as scratch:
        first, second = os.path.join(scratch, 'acl0.db'), os.path.join(scratch, 'acl10.db')
        build_database(first)
        build_database(second, rows=ROWS[:2], with_attributes=False)
        with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.write(first, f'data/data/{PACKAGE}/databases/annotated_call_log.db')
            archive.write(second, f'data/user/10/{PACKAGE}/databases/annotated_call_log.db')
