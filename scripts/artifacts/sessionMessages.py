__artifacts_v2__ = {
    "get_sessionMessages": {
        "name": "Session - Messages",
        "description": "Session messages from the sms and mms tables, decrypted with the key from secrets.json",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Requires a Secrets/secrets.json entry for network.loki.messenger holding \"sqlite db key\", "
                 "the form Signal - Messages reads for Signal; without it the databases stay encrypted, "
                 "nothing is reported and the absence of rows says nothing about the messages. Format only, "
                 "from Session-Android (dev a8011acb, tags 1.18.5, 1.20.0, 1.29.0): messages are in the sms "
                 "and mms tables of databases/session.db, signal_v4.db or signal.db, depending on the app "
                 "version; a migrated device may keep an older file, named in Database and reported separately, "
                 "and a file without these tables adds no row. The SQLCipher settings of each era "
                 "(session.db SHA-512 with 1 KDF iteration, signal_v4.db SHA-512 with 256000, signal.db "
                 "SHA-1 with 1) are tried, the file's own first, and a database is used only when its "
                 "HMAC verifies. Direction, Deleted (base types 19 and 28) and Event come from the stored "
                 "type: base type in the low five bits, flags above. sms date_sent and mms date are the "
                 "sent time, sms date and mms date_received the received time, in milliseconds. Chat and "
                 "Sender names come from session_contact_database (nickname first), recipient_settings, "
                 "loki_user_display_name_database, groups and the community displayName, where present; "
                 "names kept only in libsession config blobs are not read, so Chat and Sender then show "
                 "the Session ID or group address. Session - Account, Session - Preferences and Session - Attachment "
                 "Files read other files of the app. On a private sample the databases decrypted with the stored key and "
                 "held no messages; pixel7a_a14 and hickman_a13 hold the database without a key, so it stays "
                 "encrypted there (0 rows). Verifying it needs an extraction that holds messages and their key, "
                 "and none is available at the moment.",
        "sample_data": {"pixel7a_a14": "Android 14 | 0 rows", "hickman_a13": "Android 13 | 0 rows"},
        "paths": ('*/network.loki.messenger/databases/session.db*',
                  '*/network.loki.messenger/databases/signal_v4.db*',
                  '*/network.loki.messenger/databases/signal.db*',
                  '*/Secrets/secrets.json'),
        "output_types": "standard",
        "artifact_icon": "message-circle"
    },
}

import hashlib
import json
import os
import sqlite3
import struct
import tempfile

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc
from scripts.sqlcipher_decrypt import decrypt_sqlcipher_db

PACKAGE = 'network.loki.messenger'
# (HMAC and KDF algorithm, KDF iterations) per database era, from Session-Android (format only).
_SETTINGS = {'session.db': ('sha512', 1), 'signal_v4.db': ('sha512', 256000), 'signal.db': ('sha1', 1)}

_OUTGOING = {2, 21, 22, 23, 24, 25, 26, 28, 29, 30, 31}
_INCOMING = {1, 3, 5, 19, 20}
_DELETED = {19, 28}
_CALLS = {1: 'Incoming call', 2: 'Outgoing call', 3: 'Missed call', 5: 'Missed call'}
_FLAGS = ((0x80000, 'Group update'), (0x20000, 'Left group'), (0x40000, 'Disappearing messages timer changed'),
          (0x4000, 'Community invitation'), (0x2000, 'Screenshot taken'), (0x1000, 'Media saved'),
          (0x400000, 'Session reset'))


def _is_secrets_file(path):
    return os.path.basename(path) == 'secrets.json' and os.path.basename(os.path.dirname(path)) == 'Secrets'


def _keys(context, secrets_files):
    """Every "sqlite db key" of a network.loki.messenger entry, in file order, without repeats."""
    keys = []
    for path in secrets_files:
        try:
            with open(path, encoding='utf-8') as f:
                secrets = json.load(f)
        except (OSError, ValueError) as ex:
            logfunc(f'Session - Messages: {context.get_relative_path(path)} not read: {type(ex).__name__}')
            continue
        for entry in secrets if isinstance(secrets, list) else []:
            if not isinstance(entry, dict) or entry.get('app') != PACKAGE:
                continue
            for item in entry.get('script_output') or []:
                payload = item.get('payload') if isinstance(item, dict) else None
                key = payload.get('sqlite db key') if isinstance(payload, dict) else None
                if key and key not in keys:
                    keys.append(key)
    return keys


def _decrypted(path, keys):
    """A decrypted copy of a Session database, or None when no key and setting authenticates it."""
    first = _SETTINGS[os.path.basename(path)]
    order = [first] + [setting for setting in _SETTINGS.values() if setting != first]
    digest = hashlib.sha1(path.encode('utf-8', 'replace')).hexdigest()[:12]
    output = os.path.join(tempfile.gettempdir(), 'aleapp_session', f'session_{digest}.db')
    for key in keys:
        for algorithm, iterations in order:
            try:
                pages, verified = decrypt_sqlcipher_db(path, key, output, page_size=4096,
                                                       kdf_iterations=iterations, hmac_algorithm=algorithm,
                                                       kdf_algorithm=algorithm)
            except (OSError, ValueError, TypeError, struct.error) as ex:
                logfunc(f'Session - Messages: decryption with {algorithm}/{iterations} failed: {type(ex).__name__}')
                continue
            if pages and verified:
                if verified != pages:
                    logfunc(f'Session - Messages: {pages - verified} of {pages} pages failed HMAC '
                            'verification, the recovered data may be incomplete')
                return output
    return None


def _tables(db):
    return {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}


def _rows(db, table, sql):
    try:
        return db.execute(sql).fetchall() if table in _tables(db) else []
    except sqlite3.Error as ex:
        logfunc(f'Session - Messages: {table} not read: {type(ex).__name__}')
        return []


def _names(db):
    """{address or ('thread', id): display name} from contacts, groups and communities."""
    names = {}
    for address, name in _rows(db, 'loki_user_display_name_database',
                               'SELECT hex_encoded_public_key, display_name FROM loki_user_display_name_database'):
        names[address] = name
    for address, name in _rows(db, 'recipient_settings', 'SELECT address, name FROM recipient_settings'):
        names[address] = name or names.get(address)
    for address, name, nickname in _rows(db, 'session_contact_database',
                                         'SELECT session_id, name, nickname FROM session_contact_database'):
        names[address] = nickname or name or names.get(address)
    for group, title in _rows(db, 'groups', 'SELECT group_id, title FROM "groups"'):
        names[group] = title
    for thread, chat in _rows(db, 'loki_public_chat_database',
                              'SELECT thread_id, public_chat FROM loki_public_chat_database'):
        try:
            names[('thread', thread)] = json.loads(chat).get('displayName')
        except (TypeError, ValueError, AttributeError):
            pass
    return {key: value for key, value in names.items() if value}


def _kind(stored):
    """(Direction, Deleted, Event) from the stored type: base type in the low 5 bits, flags above."""
    stored = stored or 0
    base = stored & 0x1F
    direction = 'Outgoing' if base in _OUTGOING else 'Incoming' if base in _INCOMING else 'Unknown'
    events = [_CALLS[base]] if base in _CALLS else []
    events += [label for bit, label in _FLAGS if stored & bit]
    return direction, 'Yes' if base in _DELETED else '', ', '.join(events)


def _expires_in_seconds(value):
    """expires_in is stored in milliseconds; the timer is reported in seconds."""
    if not value:
        return ''
    try:
        milliseconds = int(value)
    except (TypeError, ValueError):
        return value
    return milliseconds // 1000 if milliseconds % 1000 == 0 else milliseconds / 1000


_QUERIES = {  # table: (sent, received, stored type, quote author, quote body)
    'sms': ('date_sent', 'date', 'type', None, None),
    'mms': ('date', 'date_received', 'msg_box', 'quote_author', 'quote_body'),
}


def _messages(db, database, user):
    threads = dict(_rows(db, 'thread', 'SELECT _id, recipient_ids FROM thread'))
    names = _names(db)
    parts = dict(_rows(db, 'part', 'SELECT mid, COUNT(*) FROM part GROUP BY mid'))
    out = []
    for table, (sent, received, kind, quote_author, quote_body) in _QUERIES.items():
        if table not in _tables(db):
            continue
        columns = {row[1] for row in db.execute(f'PRAGMA table_info({table})')}
        pick = ', '.join(f't.{c}' if c in columns else 'NULL' for c in (
            '_id', 'thread_id', 'address', sent, received, kind, 'body', 'expires_in', quote_author, quote_body))
        for row_id, thread, address, date_sent, date_received, stored, body, expires, q_author, q_body in _rows(
                db, table, f'SELECT {pick} FROM {table} t ORDER BY 4'):
            direction, deleted, event = _kind(stored)
            chat_address = threads.get(thread) or address
            chat = names.get(('thread', thread)) or names.get(chat_address) or chat_address or ''
            sender = 'Local user' if direction == 'Outgoing' else names.get(address) or address or ''
            quoted = f'{names.get(q_author) or q_author}: {q_body}' if q_body else ''
            out.append((convert_unix_ts_to_utc(date_sent), convert_unix_ts_to_utc(date_received), user,
                        thread, row_id, '' if direction == 'Outgoing' else address or '', chat, sender,
                        direction, body or '', deleted, event, parts.get(row_id, 0) if table == 'mms' else 0,
                        quoted, _expires_in_seconds(expires), table, database))
    return out


@artifact_processor
def get_sessionMessages(context):
    data_headers = (('Date Sent', 'datetime'), ('Date Received', 'datetime'), 'Android User', 'Thread ID',
                    'Message ID', 'Sender ID', 'Chat', 'Sender', 'Direction', 'Message', 'Deleted', 'Event',
                    'Attachments', 'Quote', 'Expires In (seconds)', 'Table', 'Database')
    files = [str(path) for path in unique_files(context)]
    databases = [path for path in files if os.path.basename(path) in _SETTINGS
                 and PACKAGE in path.replace('\\', '/').split('/')]
    if not databases:
        return data_headers, [], ''
    secrets_files = sorted(path for path in files if _is_secrets_file(path))
    keys = _keys(context, secrets_files)
    if not keys:
        logfunc(f'Session - Messages: no "sqlite db key" for {PACKAGE} in Secrets/secrets.json, '
                'the messages stay encrypted')
        return data_headers, [], ''
    data_list, sources = [], []
    for file_found in databases:
        relative = context.get_relative_path(file_found)
        decrypted = _decrypted(file_found, keys)
        if not decrypted:
            logfunc(f'Session - Messages: no key in secrets.json authenticated {relative}')
            continue
        db = sqlite3.connect(decrypted)  # the decrypted copy in the temp folder, not the evidence
        try:
            data_list += _messages(db, os.path.basename(file_found), android_user(relative))
        finally:
            db.close()
        sources.append(file_found)
    if sources:
        sources += secrets_files
    return data_headers, data_list, '\n'.join(sources)
