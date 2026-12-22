__artifacts_v2__ = {
    "dust_conversations": {
        "name": "Dust - Conversations",
        "description": "Rows from the Chat table of the app's room-db, each naming a "
                       "conversation, the account it belongs to, the other account in it and "
                       "the stored updatedDate value",
        "author": "@AlexisBrignoni, Codex; original contribution: @AlexisBrignoni, Claude",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "room-db has no table of message text on the five corpora below: its tables are Chat, "
                 "KeyBundles, UserPhotoUrls, messageKeyPairs, Contacts and Blasts, and the last three held no "
                 "rows. A Chat row therefore shows that a conversation with the other account was listed, not "
                 "what was said. Title is the Chat.title value; its meaning, including whether it names a "
                 "participant, is not established. Updated Date is updatedDate read as Unix milliseconds: on "
                 "pixel3_a11 and pixel3_a12 the newest value falls within 75 seconds before the modification "
                 "time of the database's write-ahead log. What event sets it is not established. Subtitle (as "
                 "stored) held 'all caught up' on every row below, whose meaning is not established. Muted, "
                 "Blocked, Missed Message, Count and Type (as stored) are the muted, isBlocked, missedMessage, "
                 "count and type values; all were 0 on every row below, and what Count counts and what any "
                 "Type means is not established. Chat.photoURL was NULL on every row and is not reported. On "
                 "these extractions the database lives in its write-ahead log: read without room-db-wal it "
                 "shows no tables. Android User is the user whose storage holds the database.",
        "paths": ('*/com.radicalapps.cyberdust/databases/room-db*',),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "sample_data": {
            "hickman_a13": "Android 13 | com.radicalapps.cyberdust | 2 rows",
            "pixel3_a11": "Android 11 | com.radicalapps.cyberdust | 2 rows",
            "pixel3_a12": "Android 12 | com.radicalapps.cyberdust | 2 rows",
            "hc_pixel8pro_a16": "Android 16 | com.radicalapps.cyberdust | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.radicalapps.cyberdust | 1 row",
        },
    },
    "dust_account": {
        "name": "Dust - Signed-in Account",
        "description": "The account the Dust app's preferences record as logged in: username, account ID, the phone "
                 "number and country stored with it, device identifiers and, where readable, when its Firebase "
                 "user was created and last signed in.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per Android user whose AppPreferences.xml names a logged-in account. Username, "
                 "Account ID, Phone Number, Country, Country Code, Server Device ID, Local Device ID and "
                 "Device UUID are the values of loggedInAccountUsername, loggedInAccountId, successfulPhone, "
                 "successfulCountryName, successfulCountryCode, loggedInServerDeviceId, loggedInLocalDeviceId "
                 "and deviceUuid, blank when the key is missing. What each means rests on that name, since no "
                 "source code for the app was consulted. Last Refresh is lastRefresh read as Unix "
                 "milliseconds, which matches the preferences file's modification time to the second on "
                 "hc_pixel8pro_a16, hickman_a13 and pixel3_a12; what it records is not established. Firebase "
                 "Account Created and Firebase Last Sign-in are userMetadata.creationTimestamp and "
                 "lastSignInTimestamp of the Firebase Authentication user record in the same folder. Firebase "
                 "documents the getters of those names as server clock milliseconds since epoch "
                 "(https://firebase.google.com/docs/reference/android/com/google/firebase/auth/FirebaseUserMetadata, "
                 "read 2026-12-22). They date the Firebase user, which may differ from when the Dust account "
                 "was made. They are shown only when that record can be read and names the same account: it "
                 "did on hickman_a13, pixel3_a11 and pixel3_a12, and is stored encoded on hc_pixel8pro_a16 and "
                 "hc_pixel8pro_a17, so both are blank there. Picture URL and Picture Record Updated are the "
                 "account's photoUrl and updatedTime (Unix milliseconds) in the UserPhotoUrls table of "
                 "room-db; what sets the time is not established. The files also hold sign-in tokens and "
                 "encryption keys, which are not reported. KeyBundles and the other rows of UserPhotoUrls are "
                 "not reported: on the five corpora below the accounts they name are the logged-in account and "
                 "those in Dust - Conversations. That leaves out the device identifiers in KeyBundles and the "
                 "update times of the other accounts' picture rows.",
        "paths": ('*/com.radicalapps.cyberdust/shared_prefs/AppPreferences.xml',
                  '*/com.radicalapps.cyberdust/shared_prefs/com.google.firebase.auth.api.Store.*.xml',
                  '*/com.radicalapps.cyberdust/databases/room-db*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "hickman_a13": "Android 13 | com.radicalapps.cyberdust | 1 row",
            "pixel3_a11": "Android 11 | com.radicalapps.cyberdust | 1 row",
            "pixel3_a12": "Android 12 | com.radicalapps.cyberdust | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.radicalapps.cyberdust | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.radicalapps.cyberdust | 1 row",
        },
    },
}

import json
import os
import sqlite3

import xml.etree.ElementTree as ET

from scripts.artifacts.storagePathViews import android_user, canonical_path, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, get_sqlite_db_records, logfunc, is_sqlite_sidecar


def _databases(context):
    """The room-db files, storage views collapsed and sidecars dropped.

    The sidecars are matched by the path pattern so the seeker copies them and
    SQLite can apply the log, but they are never opened directly: on these
    extractions the database file alone reports no tables.
    """
    found = []
    for file_found in unique_files(context, keep_differing_views=True):
        file_found = str(file_found)
        if os.path.isdir(file_found) or is_sqlite_sidecar(file_found):
            continue
        if os.path.basename(file_found) == 'room-db':
            found.append(file_found)
    return found


def _rows(context, path, query):
    """The rows of a query up to the first unreadable one, so one damaged database does not stop the rest."""
    rows = []
    try:
        for row in get_sqlite_db_records(path, query):
            rows.append(tuple(row))
    except sqlite3.DatabaseError as error:
        logfunc(f'Dust: could not read all of {context.get_relative_path(path)}: {error}')
    return rows


@artifact_processor
def dust_conversations(context):
    file_rows = []
    source_paths = []

    for db_path in _databases(context):
        rows = _rows(context, db_path, '''
            SELECT updatedDate, title, otherAccountId, accountId, conversationId, subtitle,
                   muted, isBlocked, missedMessage, count, type
            FROM Chat ORDER BY updatedDate DESC
        ''')
        source_paths.append(db_path)
        user = android_user(context.get_relative_path(db_path))
        file_rows.append((db_path, []))
        for row in rows:
            (updated, title, other_account, account, conversation, subtitle,
             muted, blocked, missed, count, kind) = row
            file_rows[-1][1].append((
                convert_unix_ts_to_utc(updated / 1000) if updated else '',
                title or '',
                other_account or '',
                account or '',
                conversation or '',
                subtitle or '',
                muted if muted is not None else '',
                blocked if blocked is not None else '',
                missed if missed is not None else '',
                count if count is not None else '',
                kind if kind is not None else '',
                user,
            ))

    data_headers = (
        ('Updated Date', 'datetime'),
        'Title',
        'Other Account ID',
        'Account ID',
        'Conversation ID',
        'Subtitle (as stored)',
        'Muted',
        'Blocked',
        'Missed Message',
        'Count',
        'Type (as stored)',
        'Android User',
    )
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(source_paths)


def _app_folder(context, path):
    """The app data folder a file two levels down belongs to, the same for every storage view."""
    return canonical_path(context.get_relative_path(path))[0].rsplit('/', 2)[0]


def _same_copy_first(context, path, records):
    """Records of one app folder, those from the storage copy a file came from last, so they win."""
    copy = os.path.dirname(os.path.dirname(context.get_relative_path(path)))
    return sorted(records, key=lambda record: os.path.dirname(
        os.path.dirname(context.get_relative_path(record[-1]))) == copy)


def _ms_to_utc(value):
    try:
        return convert_unix_ts_to_utc(int(value) / 1000) if int(value) > 0 else ''
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _preferences(context, path):
    """{key: value} of a shared preferences file, or {} with a log line when it cannot be read."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as error:
        logfunc(f'Dust: could not read {context.get_relative_path(path)}: {error}')
        return {}
    return {element.get('name', ''): element.get('value') if element.get('value') is not None
            else ''.join(element.itertext()) for element in root}


def _firebase_times(preferences):
    """(account ids, created, last sign-in) of the Firebase user record, or None when not readable."""
    for name, value in preferences.items():
        if not name.endswith('FIREBASE_USER'):
            continue
        try:
            record = json.loads(value)
            ids = {json.loads(info).get('userId') for info in record.get('userInfos', [])}
            times = record.get('userMetadata') or {}
            return ids, _ms_to_utc(times.get('creationTimestamp')), _ms_to_utc(times.get('lastSignInTimestamp'))
        except (ValueError, TypeError, AttributeError):
            continue
    return None


@artifact_processor
def dust_account(context):
    pictures, sign_ins, accounts, source_paths = {}, {}, [], []
    for path in unique_files(context, keep_differing_views=True):
        path = str(path)
        name = os.path.basename(path)
        folder = _app_folder(context, path)
        if name == 'room-db':
            for account, url, updated in _rows(
                    context, path, 'SELECT id, photoUrl, updatedTime FROM UserPhotoUrls ORDER BY updatedTime'):
                pictures.setdefault((folder, account), []).append((url or '', _ms_to_utc(updated), path))
        elif name == 'AppPreferences.xml':
            accounts.append((path, folder, _preferences(context, path)))
        elif name.startswith('com.google.firebase.auth.api.Store.'):
            times = _firebase_times(_preferences(context, path))
            if times:
                sign_ins.setdefault(folder, []).append((*times, path))

    file_rows = []
    for path, folder, values in accounts:
        account = values.get('loggedInAccountId') or ''
        username = values.get('loggedInAccountUsername') or ''
        if not account and not username:
            continue
        source_paths.append(path)
        created = signed_in = store = url = updated = database = ''
        for ids, *times in _same_copy_first(context, path, sign_ins.get(folder, [])):
            if account and account in ids:
                created, signed_in, store = times
        for picture in _same_copy_first(context, path, pictures.get((folder, account), [])):
            url, updated, database = picture
        source_paths.extend(source for source in (store, database) if source and source not in source_paths)
        file_rows.append((path, [(
            created, signed_in, _ms_to_utc(values.get('lastRefresh')), username, account,
            values.get('successfulPhone') or '', values.get('successfulCountryName') or '',
            values.get('successfulCountryCode') or '', values.get('loggedInServerDeviceId') or '',
            values.get('loggedInLocalDeviceId') or '', values.get('deviceUuid') or '',
            url, updated, android_user(context.get_relative_path(path)))]))

    data_headers = (
        ('Firebase Account Created', 'datetime'), ('Firebase Last Sign-in', 'datetime'), ('Last Refresh', 'datetime'),
        'Username', 'Account ID', ('Phone Number', 'phonenumber'), 'Country', 'Country Code',
        'Server Device ID', 'Local Device ID', 'Device UUID', 'Picture URL',
        ('Picture Record Updated', 'datetime'), 'Android User')
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(source_paths)
