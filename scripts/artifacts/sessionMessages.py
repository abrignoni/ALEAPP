__artifacts_v2__ = {
    "get_sessionMessages": {
        "name": "Session - Messages",
        "description": "Session messages from the sms and mms tables, decrypted with the key from secrets.json",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Requires a Secrets/secrets.json entry for network.loki.messenger holding \"sqlite db key\", "
                 "the form Signal - Messages reads for Signal; without it the databases stay encrypted, "
                 "nothing is reported and the absence of rows says nothing about the messages. Format only, "
                 "from Session-Android: the app's database is databases/session.db, created with the sms and "
                 "mms tables, opened with kdf_iter 1 and a 4096-byte page on SQLCipher 4 defaults (SHA-512) "
                 "(https://github.com/session-foundation/session-android/blob/a8011acb1abebb783cd93b9e6976a77c9c5d36b3/app/src/main/java/org/thoughtcrime/securesms/database/helpers/SQLCipherOpenHelper.java#L122, "
                 "#L141-L142, #L187-L188; table names SmsDatabase.java#L85 and MmsDatabase.kt#L1047). At tag "
                 "1.20.0 it was signal_v4.db with kdf_iter 256000 on SQLCipher 4 defaults, and an older signal.db "
                 "with cipher_compatibility 3 (SHA-1) and kdf_iter 1 "
                 "(https://github.com/session-foundation/session-android/blob/56c48768dc97cac2c7b752ddb1dfde199f5e91ff/app/src/main/java/org/thoughtcrime/securesms/database/helpers/SQLCipherOpenHelper.java#L97-L98, "
                 "#L143-L152). A migrated device may keep an older file, named in Database and reported separately, "
                 "and a file without these tables adds no row. These settings are tried, the file's own first, and "
                 "a database is used only when its HMAC verifies. The keys recorded for the database's own Android "
                 "user are tried first, then keys recorded with no user, then the other users' keys; trying another "
                 "user's key is unexercised. The decrypted copy is written under the report folder, and a copy no "
                 "key verified is deleted. Direction, Deleted (base types 19 and 28) and Event come from the stored "
                 "type: base type in the low five bits, flags above. sms date_sent and mms date are the "
                 "sent time, sms date and mms date_received the received time, in milliseconds. Chat and "
                 "Sender names come from session_contact_database (nickname first), recipient_settings, "
                 "loki_user_display_name_database, groups and the community displayName, where present; "
                 "names kept only in libsession config blobs are not read, so Chat and Sender then show "
                 "the Session ID or group address. Session - Account, Session - Preferences and Session - Attachment "
                 "Files read other files of the app. A -wal file beside a database is not decrypted or read, so "
                 "changes kept only in it are not shown; a non-empty one is logged. The databases found are "
                 "listed as sources even when no key "
                 "opens them. On a private sample the databases decrypted with the stored key and held no "
                 "messages; pixel7a_a14 and hickman_a13 hold the database without a key, so it stays encrypted "
                 "there (0 rows).",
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
    """[(key, Android user as text or '' when the entry names none)] of every network.loki.messenger
    "sqlite db key", in file order, without repeats."""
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
            outputs = entry.get('script_output')
            if not isinstance(outputs, list):
                continue
            user = '' if entry.get('user_id') is None else str(entry.get('user_id'))
            for item in outputs:
                payload = item.get('payload') if isinstance(item, dict) else None
                key = payload.get('sqlite db key') if isinstance(payload, dict) else None
                if isinstance(key, str) and key and (key, user) not in keys:
                    keys.append((key, user))
    return keys


def _ordered(keys, user):
    """The database's own user's keys first, then keys with no user, then the others, without repeats."""
    ranked = sorted(keys, key=lambda item: 0 if item[1] == user else 1 if not item[1] else 2)
    return list(dict.fromkeys(key for key, _ in ranked))


def _decrypted(context, path, keys):
    """A decrypted copy of a Session database under the report folder, or None when no key and setting
    authenticates it (an unverified copy is deleted)."""
    first = _SETTINGS[os.path.basename(path)]
    order = [first] + [setting for setting in _SETTINGS.values() if setting != first]
    digest = hashlib.sha1(path.encode('utf-8', 'replace')).hexdigest()[:12]
    output = os.path.join(context.get_report_folder(), 'session_decrypted', f'{digest}_{os.path.basename(path)}')
    os.makedirs(os.path.dirname(output), exist_ok=True)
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
    if os.path.exists(output):
        os.remove(output)  # this module's own unauthenticated output, not evidence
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
        return data_headers, [], '\n'.join(databases)
    for wal in files:
        if wal.endswith('-wal') and wal[:-4] in databases and os.path.getsize(wal):
            logfunc(f'Session - Messages: {context.get_relative_path(wal)} is not read, changes kept only in it '
                    'are not shown')
    data_list = []
    for file_found in databases:
        relative = context.get_relative_path(file_found)
        user = android_user(relative)
        decrypted = _decrypted(context, file_found, _ordered(keys, user))
        if not decrypted:
            logfunc(f'Session - Messages: no key in secrets.json authenticated {relative}')
            continue
        db = sqlite3.connect(decrypted)  # the decrypted copy under the report folder, not the evidence
        try:
            data_list += _messages(db, os.path.basename(file_found), user)
        finally:
            db.close()
    return data_headers, data_list, '\n'.join(databases + secrets_files)
