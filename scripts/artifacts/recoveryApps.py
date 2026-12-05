__artifacts_v2__ = {
    "get_recoveryAppsMessages": {
        "name": "Recovery Apps - Captured Messages",
        "description": "Messaging notifications kept by five open-source \"recover deleted messages\" apps",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Messaging",
        "notes": "These apps copy each messaging notification as it arrives, so a message later deleted "
                 "in the source app can remain in their storage. Five formats are read, taken (format "
                 "only, no code) from the public sources of jimale/WhatsDeleted "
                 "(com.tiriig.whatsdeleted, table Chat), TheBotBox/WhatsDelete (bot.box.whatsdelete, "
                 "chatRooms.allChats), smkhurramkhan/Recover-Deleted-Messages (com.test.recovermessages, "
                 "table messeges), TheCosmoNomad/WhatsDeleted (com.gmail.anubhavdas54.whatsdeleted, "
                 "files/msgLog.txt and signalMsgLog.txt) and PBhadoo/WASSaver-Android (com.wassaver.app, "
                 "shared_prefs/wassaver_messages.xml). Timestamp (UTC) is a Unix time in seconds or "
                 "milliseconds; a time the app saves as text is kept in Time As Stored, in the device's "
                 "local time and locale, not converted. Source App is the app the notification came "
                 "from as the capturing app stores it; for TheBotBox and the TheCosmoNomad text log it "
                 "is the app the capturing app is written for (com.whatsapp, or "
                 "org.thoughtcrime.securesms for signalMsgLog.txt), not a stored value. Sender is blank "
                 "where only the notification title is stored. Marked Deleted is Yes or No where the "
                 "row records a deleted flag (jimale isDeleted, TheBotBox isDeleted), blank otherwise. "
                 "A row records a notification the app captured, not that the message was read. "
                 "Capturing App and Android User tell the stores apart. Tested on files built to the "
                 "published formats; verifying it needs an extraction that holds one of these apps, and "
                 "none is available at the moment.",
        "paths": ('*/com.tiriig.whatsdeleted/databases/*',
                  '*/bot.box.whatsdelete/databases/*',
                  '*/com.test.recovermessages/databases/*',
                  '*/com.gmail.anubhavdas54.whatsdeleted/files/*',
                  '*/com.wassaver.app/shared_prefs/wassaver_messages.xml'),
        "output_types": "standard",
        "artifact_icon": "trash-2"
    },
}

import json
import pathlib
import re
import sqlite3
import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, is_sqlite_sidecar, logfunc,
                               open_sqlite_db_readonly)

_LOCAL = ' (device local time)'
_SQLITE_HEADER = b'SQLite format 3\x00'
_READ_ERRORS = (sqlite3.Error, OSError, ValueError, ET.ParseError, AttributeError, TypeError)


def _times(value):
    """(Timestamp (UTC), Time As Stored): a Unix time in seconds or milliseconds becomes UTC;
    anything else is kept as stored, said to be the device's local time."""
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 1e9:
        return convert_unix_ts_to_utc(value), ''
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


def _thebotbox(db):
    for name, last, when, chats in db.execute('SELECT name, last_message, time, allChats FROM chatRooms'):
        try:
            entries = json.loads(chats or '[]')
        except ValueError:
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
    """'date | sender: message' per line; a line without ' | ' continues the previous message."""
    rows = []
    for line in pathlib.Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        date, sep, rest = line.partition(' | ')
        if sep:
            sender, message = _split_sender(rest)
            rows.append(['', f'{date}{_LOCAL}', source_app, sender, sender, message, ''])
        elif rows:
            rows[-1][5] += '\n' + line
    return [tuple(row) for row in rows]


def _wassaver(path):
    node = ET.parse(path).getroot().find("string[@name='captured_messages']")
    rows = []
    for item in json.loads(node.text or '[]') if node is not None else []:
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
        if not name.lower().endswith('msglog.txt'):
            return [], ''
        app = 'org.thoughtcrime.securesms' if name.lower() == 'signalmsglog.txt' else 'com.whatsapp'
        return _text_log(path, app), 'WhatsDeleted (TheCosmoNomad) text log'
    if package == 'com.wassaver.app':
        return _wassaver(path), 'WASSaver captured_messages'
    return _database_rows(path, package)


_PACKAGES = (*_DATABASES, 'com.gmail.anubhavdas54.whatsdeleted', 'com.wassaver.app')


def _package(path):
    return next((part for part in re.split(r'[\\/]', path) if part in _PACKAGES), None)


@artifact_processor
def get_recoveryAppsMessages(context):
    data_headers = (('Timestamp (UTC)', 'datetime'), 'Android User', 'Time As Stored', 'Capturing App',
                    'Source App', 'Chat', 'Sender', 'Message', 'Marked Deleted', 'Method')
    data_list, sources = [], []
    for file_found in unique_files(context):
        file_found = str(file_found)
        package = _package(file_found)
        if not package or not pathlib.Path(file_found).is_file():
            continue
        relative = context.get_relative_path(file_found)
        try:
            rows, method = _rows(file_found, package)
        except _READ_ERRORS as ex:
            logfunc(f'Recovery Apps: {relative} not read: {type(ex).__name__}')
            continue
        for row in rows:
            data_list.append((row[0], android_user(relative), row[1], package) + row[2:] + (method,))
        if rows:
            sources.append(file_found)
    return data_headers, data_list, '\n'.join(sources)
