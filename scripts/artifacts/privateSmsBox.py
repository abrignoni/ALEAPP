__artifacts_v2__ = {
    "privatesmsbox_messages": {
        "name": "Private SMS Box - Messages",
        "description": "Messages kept by Private SMS Box (smshistory of privatesms.db): number, time, text and "
                       "the stored type and status codes",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-14",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Private SMS Box (com.privatesmsbox, and com.privatesmsbox.calc, its calculator-styled build) keeps "
                 "the messages and calls of chosen numbers behind a PIN, in privatesms.db; App names the build. "
                 "Time is the time column "
                 "read as Unix time with the unit taken from its magnitude, and Time (as stored) keeps the number. "
                 "Delivered, Read and Composed are _delivertime, _readtime and _composetime read the same way; a "
                 "zero or empty value gives an empty time. Type (as stored) is _type and Error Code (as stored) is "
                 "_error_code. Their meanings are not published and are not labelled, so the conversation view "
                 "shows no direction and names no sender: Number is the one counterpart column of every row, sent "
                 "or received. Network (as stored) is _network, not labelled. Attachment is _file and MMS Content "
                 "Type is _mmsct, as stored. The photo blobs (_photobytes, _photothumb) are not exported. A column "
                 "the table lacks in a given build is reported empty. On pixel3_a12 and hickman_a13 "
                 "(com.privatesmsbox.calc) privatesms.db holds the schema read here and no row in smshistory, "
                 "callhistory or usermaster. Verifying the values needs an extraction that holds rows there, and "
                 "none is available at the moment. Text is reported as stored. Whether the app stores it in clear "
                 "or encoded was not "
                 "established, and nothing is decrypted. The settings of the protection (the PIN, the disguise) "
                 "are not in privatesms.db and are not read. The app's shared_prefs and files folders were not "
                 "surveyed. Its other two databases on the tested image, com.google.android.datatransport.events "
                 "and google_app_measurement_local.db, are Google telemetry queues and were empty there.",
        "sample_data": {"pixel3_a12": "Android 12 | com.privatesmsbox.calc | 0 rows",
                        "hickman_a13": "Android 13 | com.privatesmsbox.calc | 0 rows"},
        "paths": ('*/com.privatesmsbox*/databases/privatesms.db*',),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Number",
                "textColumn": "Text",
                "timeColumn": "Time",
            },
        },
    },
    "privatesmsbox_calls": {
        "name": "Private SMS Box - Call Log",
        "description": "Calls of protected numbers recorded by Private SMS Box (callhistory of privatesms.db) with "
                       "the stored block codes",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-14",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "One row per callhistory record of privatesms.db of Private SMS Box (com.privatesmsbox and "
                 "com.privatesmsbox.calc, named in App). Time is the time column read as Unix time with the "
                 "unit taken from its "
                 "magnitude, Time (as stored) keeps the number, and a zero or empty value gives an empty time. "
                 "Call Block Type (as stored) and SMS Block Type (as stored) are _blocktype and _smsblocktype. "
                 "They have no published meaning and are not labelled. The table has no duration column; "
                 "smshistory has _call_duration (see Messages). A column the table lacks in a given build is "
                 "reported empty. On pixel3_a12 and hickman_a13 (com.privatesmsbox.calc) callhistory is present "
                 "and empty. Verifying the values needs an extraction that holds rows there, and none is "
                 "available at the moment.",
        "sample_data": {"pixel3_a12": "Android 12 | com.privatesmsbox.calc | 0 rows",
                        "hickman_a13": "Android 13 | com.privatesmsbox.calc | 0 rows"},
        "paths": ('*/com.privatesmsbox*/databases/privatesms.db*',),
        "output_types": "standard",
        "artifact_icon": "phone-call",
    },
    "privatesmsbox_contacts": {
        "name": "Private SMS Box - Protected Contacts",
        "description": "Numbers placed under Private SMS Box protection (usermaster of privatesms.db): name, "
                       "number, block codes, draft and note",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-14",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "One row per usermaster record of privatesms.db of Private SMS Box (com.privatesmsbox and "
                 "com.privatesmsbox.calc, named in App). SMS Block Type (as stored) and Call Block Type "
                 "(as stored) are "
                 "_smsblocktype and _callblocktype, not labelled. Draft is _draftmsg and Note is _note, as stored. "
                 "The per-contact alert settings (_rington, _custom_notification, _notification_visibility, "
                 "_notification_vibrate, _notification_led, _notification_title, _notification_icon) are not "
                 "reported: they say how the app alerts, not who or what. The photo blob (_photobytes) is not "
                 "exported. A column the table lacks in a given build is reported empty. On pixel3_a12 and "
                 "hickman_a13 (com.privatesmsbox.calc) usermaster is present and empty. Verifying the values "
                 "needs an extraction that holds rows there, and none is available at the moment.",
        "sample_data": {"pixel3_a12": "Android 12 | com.privatesmsbox.calc | 0 rows",
                        "hickman_a13": "Android 13 | com.privatesmsbox.calc | 0 rows"},
        "paths": ('*/com.privatesmsbox*/databases/privatesms.db*',),
        "output_types": "standard",
        "artifact_icon": "user-x",
    },
}

import os
import re
import sqlite3

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc, open_sqlite_db_readonly

_SMS = ('time', '_delivertime', '_readtime', '_composetime', '_text', '_number', '_numberShort', '_type',
        '_error_code', '_star', '_call_duration', '_file', '_mmsct', '_mediasize', '_messageid', '_sim_sub_id',
        '_network', '_id')
_CALLS = ('time', '_number', '_blocktype', '_smsblocktype', '_id')
_CONTACTS = ('_name', '_number', '_smsblocktype', '_callblocktype', '_draftmsg', '_note', '_photo', '_psbnetstatus',
             '_id')


def _utc(value):
    if not value:
        return ''
    try:
        return convert_unix_ts_to_utc(int(value))
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _blank(value):
    return '' if value is None else value


def _read(context, table, wanted, convert):
    """Rows of one privatesms.db table per database file, a column the table lacks read as NULL."""
    data_list, sources = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.basename(file_found) != 'privatesms.db':
            continue
        relative = context.get_relative_path(file_found)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            present = {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}
            select = ', '.join(f'"{c}"' if c in present else 'NULL' for c in wanted)
            rows = db.execute(f'SELECT {select} FROM "{table}"').fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Private SMS Box: {table} of {relative} not read: {type(ex).__name__}')
            continue
        finally:
            db.close()
        sources.append(file_found)
        app = next(part for part in re.split(r'[\\/]', relative) if part.startswith('com.privatesmsbox'))
        data_list.extend(convert(row, (android_user(relative), app)) for row in rows)
    return data_list, '\n'.join(sources)


def _message(row, owner):
    stamp, delivered, read, composed, text, *rest = row
    return (_utc(stamp), _blank(stamp), _utc(delivered), _utc(read), _utc(composed), _blank(text), *owner,
            *(_blank(v) for v in rest))


def _call(row, owner):
    stamp, *rest = row
    return (_utc(stamp), *owner, _blank(stamp), *(_blank(v) for v in rest))


def _contact(row, owner):
    return (*owner, *(_blank(v) for v in row))


@artifact_processor
def privatesmsbox_messages(context):
    data_headers = (('Time', 'datetime'), 'Time (as stored)', ('Delivered', 'datetime'), ('Read', 'datetime'),
                    ('Composed', 'datetime'), 'Text', 'Android User', 'App', 'Number', 'Number Short',
                    'Type (as stored)', 'Error Code (as stored)', 'Starred (as stored)', 'Call Duration (as stored)',
                    'Attachment', 'MMS Content Type', 'Media Size', 'Message ID', 'SIM Subscription (as stored)',
                    'Network (as stored)', 'Row ID')
    data_list, source = _read(context, 'smshistory', _SMS, _message)
    return data_headers, data_list, source


@artifact_processor
def privatesmsbox_calls(context):
    data_headers = (('Time', 'datetime'), 'Android User', 'App', 'Time (as stored)', 'Number',
                    'Call Block Type (as stored)', 'SMS Block Type (as stored)', 'Row ID')
    data_list, source = _read(context, 'callhistory', _CALLS, _call)
    return data_headers, data_list, source


@artifact_processor
def privatesmsbox_contacts(context):
    data_headers = ('Android User', 'App', 'Name', 'Number', 'SMS Block Type (as stored)',
                    'Call Block Type (as stored)', 'Draft', 'Note', 'Photo (as stored)', 'Network Status (as stored)',
                    'Row ID')
    data_list, source = _read(context, 'usermaster', _CONTACTS, _contact)
    return data_headers, data_list, source
