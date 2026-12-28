__artifacts_v2__ = {
    "get_recoveryAppsMessages": {
        "name": "Recovery Apps - Captured Messages",
        "description": "Messaging notifications kept by five open-source \"recover deleted messages\" apps",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Messaging",
        "notes": "These apps copy each messaging notification as it arrives, so a message later deleted "
                 "in the source app can remain in their storage. Five formats are read, taken (format "
                 "only, no code) from the public sources of github.com/jimale/WhatsDeleted at 2574953a "
                 "(com.tiriig.whatsdeleted, table Chat), github.com/TheBotBox/WhatsDelete at e0920964 "
                 "(bot.box.whatsdelete, chatRooms.allChats; a room with no readable allChats entry gives "
                 "one row from its last_message and time), "
                 "github.com/smkhurramkhan/Recover-Deleted-Messages-for-WhatsApp-Facebook at c79234b9 "
                 "(com.test.recovermessages, table messeges), github.com/TheCosmoNomad/WhatsDeleted at "
                 "6f444e8d (com.gmail.anubhavdas54.whatsdeleted, files/msgLog.txt and files/signalMsgLog.txt, "
                 "one 'date | sender: message' line per notification, the date in the device's short date "
                 "and time format, NotificationListener.kt) and github.com/PBhadoo/WASSaver-Android at "
                 "485fe3ec (com.wassaver.app, shared_prefs/wassaver_messages.xml). A text-log line starts a "
                 "new row only when the part before ' | ' reads as a numeric short date and time; any other "
                 "line continues the previous message, so a message holding ' | ' stays whole. A JSON entry "
                 "that is not an object is skipped and the other entries of the file are kept. Timestamp (UTC) is a Unix time in seconds or "
                 "milliseconds; a time the app saves as text is kept in Time As Stored, in the device's "
                 "local time and locale, not converted. Zero and unconvertible numbers stay raw. Source App is the app the notification came "
                 "from as the capturing app stores it; for TheBotBox and the TheCosmoNomad text log it "
                 "is the app the capturing app is written for (com.whatsapp, or "
                 "org.thoughtcrime.securesms for signalMsgLog.txt), not a stored value. Sender is blank "
                 "where only the notification title is stored. Marked Deleted is Yes or No where the "
                 "row records a deleted flag (jimale isDeleted, TheBotBox isDeleted), blank otherwise. "
                 "A row records a notification the app captured, not that the message was read. "
                 "Source File identifies the contributing store; every storage copy that reads "
                 "differently is read and the rows the copies share are reported once. Tested on files "
                 "built to the published formats. No image in sample_data holds any of the five apps "
                 "(checked absence); verifying it needs an extraction that holds one of them, and none is "
                 "available at the moment.",
        "paths": ('*/com.tiriig.whatsdeleted/databases/*',
                  '*/bot.box.whatsdelete/databases/*',
                  '*/com.test.recovermessages/databases/*',
                  '*/com.gmail.anubhavdas54.whatsdeleted/files/*',
                  '*/com.wassaver.app/shared_prefs/wassaver_messages.xml'),
        "output_types": "standard",
        "artifact_icon": "trash-2",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
        },
    },
}

import json
import pathlib
import re
import sqlite3
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, is_sqlite_sidecar, logfunc,
                               open_sqlite_db_readonly)

_LOCAL = ' (device local time)'
_SQLITE_HEADER = b'SQLite format 3\x00'
_READ_ERRORS = (sqlite3.Error, OSError, ValueError, ET.ParseError, AttributeError, TypeError)
# DateFormat.getDateTimeInstance(SHORT, SHORT) in its numeric forms: 12/7/26, 3:04 PM; 07.12.26, 15:04; 2026/12/07 15:04
_PERIOD = r'[^\W\d_]+\.?(?:\s+[^\W\d_]+\.?)?'
_LOG_DATE = re.compile(
    r'\d{1,4}[./-]\s*\d{1,2}[./-]\s*\d{1,4}\.?,?\s+'
    rf'(?:{_PERIOD}\s*)?\d{{1,2}}[:.]\d{{2}}(?:[:.]\d{{2}})?(?:\s*{_PERIOD})?'
)


def _times(value):
    """(Timestamp (UTC), Time As Stored): a Unix time in seconds or milliseconds becomes UTC;
    anything else is kept as stored, said to be the device's local time."""
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if value == 0:
            return '', str(value)
        try:
            return convert_unix_ts_to_utc(value), ''
        except (ValueError, OverflowError):
            return '', str(value)
    return '', f'{value}{_LOCAL}' if value not in (None, '') else ''


def _split_sender(text):
    sender, sep, rest = (text or '').partition(': ')
    return (sender, rest) if sep else ('', text)


def _deleted(value):
    if value in (None, ''):
        return ''
    return 'No' if value == 0 or str(value).strip().lower() in ('0', 'false') else 'Yes'


def _jimale(db):
    for user, message, when, app, deleted, group in db.execute(
            'SELECT user, message, dateTime, app, isDeleted, isGroup FROM Chat ORDER BY dateTime'):
        sender, message = _split_sender(message) if group else (user, message)
        yield (*_times(when), app or '', user, sender, message, _deleted(deleted))


def _entries(value):
    """The dict entries of a decoded JSON list; anything else gives none."""
    return [entry for entry in value if isinstance(entry, dict)] if isinstance(value, list) else []


def _thebotbox(db):
    for name, last, when, chats in db.execute('SELECT name, last_message, time, allChats FROM chatRooms'):
        try:
            entries = _entries(json.loads(chats or '[]'))
        except ValueError:
            entries = []
        if not entries and last is not None:  # no readable history: the room's own last message
            entries = [{'message': last, 'time': when}]
        for entry in entries:
            yield (*_times(entry.get('time')), 'com.whatsapp', name, name, entry.get('message'),
                   _deleted(entry.get('isDeleted')))


def _smkhurramkhan(db):
    for package, user, msg, whole_time in db.execute(
            'SELECT package, username, msg, whole_time FROM messeges ORDER BY _id'):
        yield ('', f'{whole_time}{_LOCAL}' if whole_time else '', package or '', user, user, msg, '')


_DATABASES = {  # package: (table, reader, method)
    'com.tiriig.whatsdeleted': ('Chat', _jimale, 'WhatsDeleted (jimale) Chat table'),
    'bot.box.whatsdelete': ('chatRooms', _thebotbox, 'WhatsDelete (TheBotBox) chatRooms.allChats'),
    'com.test.recovermessages': ('messeges', _smkhurramkhan,
                                 'Recover Deleted Messages (smkhurramkhan) messeges'),
}


def _text_log(path, source_app):
    """'date | sender: message' per line; a line whose part before ' | ' is not a short date and time
    continues the previous message."""
    rows = []
    with pathlib.Path(path).open(encoding='utf-8', errors='replace') as stream:
        for raw_line in stream:
            line = raw_line.removesuffix('\n')
            date, sep, rest = line.partition(' | ')
            if sep and _LOG_DATE.fullmatch(date.strip()):
                sender, message = _split_sender(rest)
                rows.append(['', f'{date}{_LOCAL}', source_app, sender, sender, message, ''])
            elif rows:
                rows[-1][5] += '\n' + line
    return [tuple(row) for row in rows]


def _wassaver(path):
    node = ET.parse(path).getroot().find("string[@name='captured_messages']")
    rows = []
    for item in _entries(json.loads(node.text or '[]')) if node is not None else []:
        chat = item.get('groupName') if item.get('isGroup') else item.get('sender')
        rows.append((*_times(item.get('timestamp')), item.get('packageName') or '', chat or '',
                     item.get('sender'), item.get('text'), ''))
    return rows


def _is_sqlite(path):
    with open(path, 'rb') as f:
        return f.read(16) == _SQLITE_HEADER


def _database_rows(path, package):
    table, reader, method = _DATABASES[package]
    if is_sqlite_sidecar(path) or not _is_sqlite(path):
        return [], method
    db = open_sqlite_db_readonly(path)
    if db is None:
        return [], method
    try:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        return (list(reader(db)) if table in tables else []), method
    finally:
        db.close()


def _rows(path, package):
    name = pathlib.PurePath(path).name
    if package == 'com.gmail.anubhavdas54.whatsdeleted':
        app = _TEXT_LOGS.get(name.lower())
        if app is None:
            return [], ''
        return _text_log(path, app), 'WhatsDeleted (TheCosmoNomad) text log'
    if package == 'com.wassaver.app':
        return _wassaver(path), 'WASSaver captured_messages'
    return _database_rows(path, package)


_TEXT_LOGS = {'msglog.txt': 'com.whatsapp', 'signalmsglog.txt': 'org.thoughtcrime.securesms'}
_PACKAGES = (*_DATABASES, 'com.gmail.anubhavdas54.whatsdeleted', 'com.wassaver.app')
_STORE = re.compile(r'(?:^|/)(' + '|'.join(re.escape(p) for p in _PACKAGES) +
                    r')/(?:databases|files|shared_prefs)/[^/]+$')


def _package(relative):
    """The package folder directly above the store's databases, files or shared_prefs folder."""
    match = _STORE.search(relative.replace('\\', '/'))
    return match.group(1) if match else None


@artifact_processor
def get_recoveryAppsMessages(context):
    data_headers = (('Timestamp (UTC)', 'datetime'), 'Android User', 'Time As Stored', 'Capturing App',
                    'Source App', 'Chat', 'Sender', 'Message', 'Marked Deleted', 'Method', 'Source File')
    file_rows, sources = [], []
    for file_found in unique_files(context, keep_differing_views=True):
        file_found = str(file_found)
        relative = context.get_relative_path(file_found)
        package = _package(relative)
        if not package or not pathlib.Path(file_found).is_file():
            continue
        try:
            rows, method = _rows(file_found, package)
        except _READ_ERRORS as ex:
            logfunc(f'Recovery Apps: {relative} not read: {type(ex).__name__}')
            continue
        copy_rows = [(row[0], android_user(relative), row[1], package) + row[2:] + (method, relative) for row in rows]
        file_rows.append((file_found, copy_rows))
        if rows:
            sources.append(file_found)
    data_list = union_view_rows(context, file_rows, ignore=(len(data_headers) - 1,))
    return data_headers, data_list, '\n'.join(sources)
