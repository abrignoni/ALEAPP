__artifacts_v2__ = {
    "googleChimeNotifications": {
        "name": "Google Apps Notifications (Chime)",
        "description": (
            "Notifications that Google apps received through Google's notification library (Chime), read from "
            'the threads table of <account id>_threads.notifications.db and the inbox_threads table of '
            '<account id>_inbox_threads.notifications.db, in the databases folder of com.google.android.* '
            'apps and Fitbit: the title and text, the time carried in the message, when the app last saved '
            'it, the destination URL, the account, and the read and deletion state the library kept for it.'),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-10",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Device Activity",
        "notes": (
            "Each app that bundles the library keeps one threads file per account, named by the account's id, "
            'and uses -1 for the file kept with no account; on the public images every row came from an '
            'account file. The id is resolved per app and Android user to gnp_accounts.account_specific_id in '
            'gnp_fcm_database (newer builds) or to accounts.account_name in accounts.notifications.db (older '
            'builds); an id found in neither shows as Not resolved. Both mappings were read from decompiled '
            'library code: the Google Keep APK on kevin_pocox7_a15 (the threads file is named from '
            'gnp_accounts.id) and the Google Podcasts APK on pixel3_a11 (ChimeThreadStorageImpl names it from '
            'the ChimeAccount id that ChimeAccountStorageImpl reads from accounts._id). rendered_message is '
            'the AndroidSdkMessage the library saves (ChimeThreadStorageImpl), whose field table in the '
            'Podcasts build gives 1 title, 2 text, 5 timestampUsec and 6 destinationUrl; Title, Text, '
            'Notification Time and Destination URL are those fields. What event timestampUsec marks is not '
            "established. Newer builds were read with the same field numbers. The Keep build's code is shrunk "
            'and does not name them, so this rests on the comparison that follows. On russell_a14 and '
            'anne_a15, 7 rows matched a row of the Android Notification History artifact by app, title and '
            'text, and on 6 of them Stored Time was within 4 seconds of the time that artifact gives. This '
            'supports the title and text fields only. The rest of the rows from apps that history lists were '
            'not in it. Stored Time is thread_stored_timestamp, which the Podcasts build sets from the device '
            'clock in milliseconds each time it inserts or replaces the thread, so it is the last save, not '
            "the first arrival. The write was not found in the newer Keep build's code. Stored Time was "
            'within 60 seconds of Notification Time on 550 of 757 rows across the public images; 7 rows had '
            'no Notification Time. The Podcasts build deletes threads whose Stored Time is older than a '
            'storage duration its caller passes (removeThreadsOlderThanStorageDuration). The duration was not '
            'established. A thread missing from the store may have been removed this way. Expiration Time is '
            'expiration_timestamp, in microseconds (getExpirationTimestampUsec). Expiration Time held no '
            'value on every row of some images, where the threads carried 0. Read State and Deletion Status '
            "are the library's ReadState (0 Unknown, 1 New, 4 Read) and DeletionStatus (0 Unknown, 1 Active, "
            '2 Deleted) values with the stored number. Whether New means the person never saw the '
            'notification is not established. Read State held New (1) on every row of several images. '
            'Deletion Status held Active (1) on every row of some images, and held no value on every row of '
            'pixel3_a11, whose threads table has no deletion_status column. The inbox_threads tables have no '
            'deletion_status or group_id column, so Deletion Status and Group ID are empty on every '
            'inbox_threads row. App held one value on every row of images where only one app had threads, and '
            'Account held one value on every row of images with one account. Table names the table the row '
            'came from: threads or inbox_threads. inbox_threads rows came only from the Photos and Drive '
            'files on these images; what separates the two tables is not established. Table held one value on '
            'every row of images with no inbox_threads rows. Android User held one value on every row of '
            'images with one user. Destination URL held no value on every row of some images, where field 6 '
            'was absent or empty. Thread ID and Group ID are reported as stored, and are empty when NULL or '
            'when the table has no such column. Where the copies of one store differ between storage views, a '
            'thread can appear twice, once per saved version: on pixel3_a12 one thread has two rows with '
            'different times and text. The notification_metadata, actions and payload blobs are not decoded. '
            'Not read: optimized_threads tables (no rendered_message column; every one on the public images '
            'was empty), the threads table of <id>_per_account_gnp_room.db (a per-account store; every one on '
            'the public images was empty), chime_thread_states in the *_room_notifications.db files (thread '
            'state without any text), gnp_database (not examined), and the tasks and thread_surveys files. '
            'Fitbit (com.fitbit.FitbitMobile) carries the same files; its threads tables were empty on the '
            'public images.'),
        "paths": ('*/com.google.android.*/databases/*threads.notifications.db*',
                  '*/com.google.android.*/databases/accounts.notifications.db*',
                  '*/com.google.android.*/databases/gnp_fcm_database*',
                  '*/com.fitbit.FitbitMobile/databases/*threads.notifications.db*',
                  '*/com.fitbit.FitbitMobile/databases/accounts.notifications.db*',
                  '*/com.fitbit.FitbitMobile/databases/gnp_fcm_database*'),
        "output_types": "standard",
        "artifact_icon": "bell",
    }
}

import re
import sqlite3
import struct
from datetime import datetime, timedelta, timezone

from google.protobuf.message import DecodeError

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.blackboxprotobuf import decode_message
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, is_sqlite_sidecar, logfunc

_STORE = re.compile(r'(?:^|/)databases/(-?\d+)_(inbox_)?threads\.notifications\.db$')
_APP = re.compile(r'(?:^|/)([^/]+)/databases/[^/]+$')
_COLUMNS = ('thread_stored_timestamp', 'expiration_timestamp', 'thread_id', 'group_id', 'read_state',
            'deletion_status', 'rendered_message')
# AndroidSdkMessage: 1 title, 2 text, 5 timestampUsec, 6 destinationUrl.
_MESSAGE_TYPE = {'1': {'type': 'bytes'}, '2': {'type': 'bytes'}, '5': {'type': 'int'},
                 '6': {'type': 'bytes'}}
_READ_STATE = {0: 'Unknown', 1: 'New', 4: 'Read'}
_DELETION_STATUS = {0: 'Unknown', 1: 'Active', 2: 'Deleted'}
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _norm(path):
    return str(path).replace('\\', '/')


def _time(value, unit):
    """A UTC datetime from a Unix time in the given unit ('ms' or 'us'), or '' when unset."""
    if not isinstance(value, int) or value <= 0:
        return ''
    try:
        return _EPOCH + (timedelta(milliseconds=value) if unit == 'ms' else timedelta(microseconds=value))
    except OverflowError:
        return ''


def _label(value, names):
    if value is None:
        return ''
    return f'{names[value]} ({value})' if value in names else str(value)


def _text(value):
    return value.decode('utf-8', 'replace') if isinstance(value, (bytes, bytearray)) else ''


def rendered_fields(blob):
    """(title, text, timestampUsec, destinationUrl) from rendered_message; blanks where absent."""
    if not blob:
        return '', '', None, ''
    try:
        values, _ = decode_message(bytes(blob), _MESSAGE_TYPE)
    except (ValueError, KeyError, TypeError, IndexError, struct.error, DecodeError):
        return '', '', None, ''
    stamp = values.get('5')
    return (_text(values.get('1')), _text(values.get('2')), stamp if isinstance(stamp, int) else None,
            _text(values.get('6')))


def _owner(context, norm):
    """(app package, Android user) for a path under an app's databases folder."""
    return _APP.search(norm).group(1), android_user(context.get_relative_path(norm))


def _keys(context, norm):
    owner = _owner(context, norm)
    folder = (norm.rsplit('/', 1)[0],)
    return (folder, owner) if owner[1] else (folder,)


def _read_accounts(context, path, query, names, keys):
    try:
        for account_id, name in get_sqlite_db_records(path, query):
            for key in keys:
                names.setdefault(key + (str(account_id),), name)
    except sqlite3.DatabaseError as error:
        logfunc(f'Google Chime notifications: could not read {context.get_relative_path(path)}: {error}')


def _accounts(context, files):
    """One {key + (account id,): account name} map per store, newer store first.

    Keys are (databases folder,) and, where the folder names a user, (app package, Android user).

    Older library builds keep the account in accounts.notifications.db (_id, account_name); newer
    ones in gnp_fcm_database (gnp_accounts.id, account_specific_id). Both ids name the threads file.
    The folder key resolves a threads file beside its own account store; the package and user key
    resolves a storage view of the same user's folder whose account store was not kept. A folder
    with no user (a rollback snapshot) gets only the folder key.
    """
    stores = []
    for suffix, query in (('/databases/gnp_fcm_database', 'SELECT id, account_specific_id FROM gnp_accounts'),
                          ('/databases/accounts.notifications.db', 'SELECT _id, account_name FROM accounts')):
        names = {}
        for path in files:
            norm = _norm(path)
            if norm.endswith(suffix):
                _read_accounts(context, path, query, names, _keys(context, norm))
        stores.append(names)
    return stores


def resolve_account(stores, keys, prefix):
    """The account for a threads file: the newer store before the older, each by folder then user."""
    for names in stores:
        for key in keys:
            if key + (prefix,) in names:
                return names[key + (prefix,)]
    return f'Not resolved ({prefix})'


@artifact_processor
def googleChimeNotifications(context):
    files = [path for path in unique_files(context, keep_differing_views=True) if not is_sqlite_sidecar(path)]
    accounts = _accounts(context, files)
    per_copy, sources = [], []
    for path in files:
        norm = _norm(path)
        match = _STORE.search(norm)
        if not match:
            continue
        prefix, inbox = match.group(1), match.group(2)
        package, user = _owner(context, norm)
        table = 'inbox_threads' if inbox else 'threads'
        if prefix == '-1':
            account = 'No account (-1)'
        else:
            account = resolve_account(accounts, _keys(context, norm), prefix)
        try:
            present = [row[1] for row in get_sqlite_db_records(path, f'PRAGMA table_info("{table}")')]
            if 'rendered_message' not in present:
                logfunc(f'Google Chime notifications: no {table} table with rendered_message in '
                        f'{context.get_relative_path(path)}')
                continue
            query = ('SELECT ' + ', '.join(c if c in present else 'NULL' for c in _COLUMNS) +
                     f' FROM "{table}" ORDER BY thread_stored_timestamp, _id')
            records = list(get_sqlite_db_records(path, query))
        except sqlite3.DatabaseError as error:
            logfunc(f'Google Chime notifications: could not read {context.get_relative_path(path)}: {error}')
            continue
        sources.append(str(path))
        rows = []
        for stored, expires, thread_id, group_id, read_state, deletion, rendered in records:
            title, text, stamp, url = rendered_fields(rendered)
            rows.append((_time(stamp, 'us'), _time(stored, 'ms'), _time(expires, 'us'), package, account,
                         table, title, text, url, _label(read_state, _READ_STATE),
                         _label(deletion, _DELETION_STATUS), thread_id or '', group_id or '', user))
        per_copy.append((path, rows))
    data_list = sorted(union_view_rows(context, per_copy),
                       key=lambda r: (r[1] == '', r[1].timestamp() if r[1] != '' else 0))
    headers = (('Notification Time', 'datetime'), ('Stored Time', 'datetime'),
               ('Expiration Time', 'datetime'), 'App', 'Account', 'Table', 'Title', 'Text',
               'Destination URL', 'Read State', 'Deletion Status', 'Thread ID', 'Group ID',
               'Android User')
    return headers, data_list, '\n'.join(sources)
