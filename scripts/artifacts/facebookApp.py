"""
Parses Android Facebook application (com.facebook.katana) artifacts.

These are stores belonging to the Facebook app itself. The messaging mailbox the app
shares with Messenger is read by FacebookMessenger.py and is not repeated here. The people
in android_facebook_contacts_db are in that mailbox too, so FacebookMessenger.py lists them.
Two stores, android_facebook_contacts_db and prefs_db, also exist under the same names in
Messenger's (com.facebook.orca) databases directory; the artifacts that read them read both
copies and report which app each row came from.
"""

import base64
import datetime
import json
import os
import re
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, is_sqlite_sidecar
from scripts.artifacts.storagePathViews import (android_user, unique_files, union_view_rows,
                                               without_snapshot_repeats)

__artifacts_v2__ = {
    "facebookAppContactSync": {
        "name": "Facebook - Contact Sync State",
        "description": "Contact synchronisation state from the contacts store of the Facebook "
                       "app and of Messenger: the recorded sync times and locale, and the "
                       "per-contact hashes each app kept as its upload snapshot.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "Two sources are combined. Rows labelled Sync Property come from "
                 "contacts_db_properties. Sync Time is filled for its keys that end in _time_ms "
                 "(last_contacts_sync_client_time_ms and last_full_contacts_sync_client_time_ms on "
                 "the images checked), read as Unix milliseconds. Decoded Cursor is "
                 "contacts_delta_cursor decoded from base64 where it decodes to text. Rows "
                 "labelled Upload Snapshot come from contacts_upload_snapshot, which stores a "
                 "local contact id and hashes, not contact details, so the names behind them are "
                 "not recoverable from this table and both columns are blank there. Snapshot rows "
                 "record that the app kept an upload snapshot for that many local contacts; what "
                 "was transmitted is not established. A NULL hash is reported as empty. App is the "
                 "package folder the database was found in and Android User the user it belongs "
                 "to. A storage copy that reads differently from the preferred one is read too, "
                 "and a row both copies hold is reported once. The Facebook app and Messenger keep "
                 "separate snapshots: on sharon_a14 the Facebook app held 12 snapshot rows and "
                 "Messenger 19, and 10 local_contact_id values appeared in both. Android User held "
                 "0 on every row of the images listed in sample_data. What event each time marks "
                 "beyond its key name is not established. On Upload Snapshot rows Key shows "
                 "local_contact_id and Stored Value shows contact_hash and "
                 "contact_extra_fields_hash joined by ' / '.",
        "paths": ('*/com.facebook.katana/databases/*android_facebook_contacts_db*',
                  '*/com.facebook.orca/databases/*android_facebook_contacts_db*'),
        "output_types": "standard",
        "artifact_icon": "refresh",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "anne_a15": "Android 15 | 5 rows",
            "cookbook_a11": "Android 11 | 5 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 5 rows",
            "hc_pixel8pro_a17": "Android 17 | 5 rows",
            "hickman_a13": "Android 13 | 5 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 5 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 5 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 5 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 5 rows",
            "sharon_a13": "Android 13 | 17 rows",
            "sharon_a14": "Android 14 | 36 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "facebookAppFeedCache": {
        "name": "Facebook - Cached Feed Stories",
        "description": "News feed stories the Facebook app cached (android_facebook_newsfeed_db, "
                       "home_stories), with the feed type, the fetched_at time, the stored seen "
                       "state and the stored links or IDs of its media.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "One row per home_stories row. A row is a story the app cached, so its presence "
                 "does not establish that the user viewed it. No column is named for an author or "
                 "a message. story_data was NULL on every row of the images checked. features_meta "
                 "and feed_edge_meta are not read. Fetched At is fetched_at read as Unix "
                 "milliseconds; what event it marks beyond its name is not established. Seen State "
                 "(as stored) is seen_state, whose meaning beyond the column name is not "
                 "established. Media counts the home_stories_media rows with the story's dedup_key "
                 "by their media_type, and Media Links and IDs lists the media_id of each, one per "
                 "line: on the images checked a web address for a PHOTO, a number for a VIDEO and "
                 "a text ID for an ATTACHMENT_LINK. The links are the addresses the app stored. "
                 "This artifact does not match them to cached picture files. Account ID is the "
                 "number in the database file name, ssus.<number>.android_facebook_newsfeed_db; on "
                 "anne_a15 a second database named with 0 was found. The story files the app keeps "
                 "outside this database are not read.",
        "paths": ('*/com.facebook.katana/databases/*android_facebook_newsfeed_db*',),
        "output_types": "standard",
        "artifact_icon": "news",
        "sample_data": {
            "anne_a15": "Android 15 | 269 rows",
            "cookbook_a11": "Android 11 | 245 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 159 rows",
            "hc_pixel8pro_a17": "Android 17 | 214 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 62 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 64 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 149 rows",
            "sharon_a13": "Android 13 | 86 rows",
            "sharon_a14": "Android 14 | 295 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "facebookAppMentionEntities": {
        "name": "Facebook - Mention Entities",
        "description": "Entities held in the mentions_entities table of the app's search "
                       "bootstrap database (search_bootstrap_db_uid): the Facebook id, display "
                       "name, entity type and friendship status of each.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "This is the list held in the mentions_entities table of the app's search "
                 "bootstrap database. A row records an entity the app held for this account; it is "
                 "not a record that the user searched for, mentioned or interacted with that "
                 "entity. type and friendship_status are reported as stored. On sharon_a13 the 182 "
                 "rows were 181 of type User and 1 of type Place, and friendship_status was "
                 "CANNOT_REQUEST on 162, OUTGOING_REQUEST on 18, CAN_REQUEST on 1 and "
                 "UNSET_OR_UNRECOGNIZED_ENUM_VALUE on 1. On sharon_a13 the bootstrap_db_properties "
                 "table held only an api version, so no fetch time for this list was found there. "
                 "Android User is the user whose app folder holds the database.",
        "paths": ('*/com.facebook.katana/databases/*search_bootstrap_db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "at",
        "sample_data": {
            "anne_a15": "Android 15 | 61 rows",
            "cookbook_a11": "Android 11 | 377 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | 1 row",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 182 rows",
            "sharon_a14": "Android 14 | 422 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "facebookAppTimeInApp": {
        "name": "Facebook - Time In App",
        "description": "Rows of the intervals table of "
                       "time_in_app_<user id>.db, with the start and end times and the stored "
                       "event codes.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "One row per intervals table entry. start_walltime and end_walltime are read as "
                 "Unix seconds. The start_event and end_event integers are reported as stored. "
                 "Their meaning is not established. The user id in the User ID column is taken "
                 "from the database file name. An interval is a record the app wrote in its "
                 "time_in_app store; what it measures beyond the table and column names is not "
                 "established, and this artifact does not interpret what activity occurred within "
                 "it. The store has the same shape as the Instagram one read by "
                 "instagramTimeInApp. Android User is the user whose app folder holds the database.",
        "paths": ('*/com.facebook.katana/databases/time_in_app_*.db*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "anne_a15": "Android 15 | 23 rows",
            "cookbook_a11": "Android 11 | 19 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 11 rows",
            "hc_pixel8pro_a17": "Android 17 | 11 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 19 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 21 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 10 rows",
            "sharon_a13": "Android 13 | 43 rows",
            "sharon_a14": "Android 14 | 39 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "facebookAppPreferences": {
        "name": "Facebook - Account and App Activity",
        "description": "Selected records from the preference store (prefs_db) of the Facebook app "
                       "and of Messenger: the times stored under the last login, last used, last "
                       "cold start, Messenger first install, last contacts upload success and last "
                       "push keys, the device Gmail address key, and the names and IDs in saved "
                       "login and saved account records.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-20",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Social Media",
        "notes": "A selection of the preferences table, not all of it. Record restates the name of "
                 "the preference key, which is shown in Preference Key; no source was found for "
                 "what makes the app write each one, so what a time marks is known only from its "
                 "key name. The keys are last_login_time, user_last_used_app_time, "
                 "last_coldstart_timestamp, first_install_time, last_upload_success_timestamp and "
                 "last_push_time, read as Unix milliseconds, and device_gmail_address. A time key "
                 "whose value is 0 is not listed. A saved login whose time is 0 is listed with "
                 "Time blank, as on anne_a15. Saved login on this device rows come from "
                 "auth_device_based_login_credentials: Value is full_name, Facebook ID is uid and "
                 "Time is the record's time read as Unix seconds. That record also holds nonce and "
                 "lop_nonce values, which are not shown. Saved Messenger account rows come from "
                 "orca_accounts/saved_account: Value is name and Facebook ID is uid. On the six "
                 "images with such a row the record did not mark an Instagram or page account. "
                 "Whether uid is a Facebook ID for another account type is not established. A "
                 "saved login or account does not by itself show that the account was signed in "
                 "when the device was extracted. The store holds many other settings, among them "
                 "keys named for tokens and device ids, which are not reported. App is the package "
                 "folder the database was found in and Android User the user it belongs to. A "
                 "storage copy that reads differently from the preferred one is read too, and a "
                 "row both copies hold is reported once. On samsungs20_a13 a second copy of the "
                 "Facebook app under user 150 gave rows of its own; on the other images Android "
                 "User held 0 on every row.",
        "paths": ('*/com.facebook.katana/databases/prefs_db*',
                  '*/com.facebook.orca/databases/prefs_db*'),
        "output_types": "standard",
        "artifact_icon": "settings",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "anne_a15": "Android 15 | 10 rows",
            "cookbook_a11": "Android 11 | 6 rows",
            "galaxys10_a10": "Android 10 | 2 rows",
            "hc_pixel8pro_a16": "Android 16 | 9 rows",
            "hc_pixel8pro_a17": "Android 17 | 9 rows",
            "hickman_a13": "Android 13 | 5 rows",
            "kevin_pocox7_a15": "Android 15 | 2 rows",
            "pixel3_a11": "Android 11 | 4 rows",
            "pixel3_a12": "Android 12 | 4 rows",
            "pixel7a_a14": "Android 14 | 3 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 7 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 7 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 12 rows",
            "sharon_a13": "Android 13 | 10 rows",
            "sharon_a14": "Android 14 | 10 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
}

UNIX_EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)


def _rows(source_path, sql, params=()):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        return []
    try:
        return db.execute(sql, params).fetchall()
    except sqlite3.Error as ex:
        logfunc(f'Facebook: query failed on {os.path.basename(source_path)}: {ex}')
        return []
    finally:
        db.close()


# The globs end in * so the seeker stages each database's sidecars alongside it, which is
# what lets SQLite apply a write ahead log on open. The artifact itself must not treat one
# as a database: opening it fails, and the failure is silent because the path still lands
# in source_path, which is what the report prints as the row's location.


def _matching(context, pattern):
    """Databases whose base name matches, without sidecars. A storage copy that reads
    differently from the one kept is read too; the rows two copies share are reported once."""
    return [str(p) for p in unique_files(context, keep_differing_views=True)
            if not is_sqlite_sidecar(p)
            and re.search(pattern, os.path.basename(str(p)))]


_FB_APPS = ('com.facebook.katana', 'com.facebook.orca')


def _app(context, path):
    """The package directory a database sits in, read from a segment of its evidence-relative
    path so a folder name above the extraction cannot be mistaken for it."""
    segments = re.split(r'[\\/]', str(context.get_relative_path(str(path))))
    for segment in reversed(segments):
        if segment in _FB_APPS:
            return segment
    return ''


def _user(context, path):
    return android_user(context.get_relative_path(path))


def _rows_once(context, file_rows, user_index=-1):
    """The rows of every copy, with the ones the copies share reported once.

    A rollback copy names no Android user, so the user, at user_index, is filled in after
    its rows are compared with those of the live file.
    """
    tagged = []
    for path, rows in file_rows:
        source = str(context.get_relative_path(path))
        compared = []
        for row in rows:
            row = list(row)
            row[user_index] = ''
            compared.append((source, *row))
        tagged.append((path, compared))
    data_list = []
    for source, *row in without_snapshot_repeats(union_view_rows(context, tagged, ignore=(0,)), source_index=0):
        row[user_index] = android_user(source)
        data_list.append(tuple(row))
    return data_list


def _unix_seconds(value):
    if not isinstance(value, int) or value <= 0:
        return ''
    try:
        return UNIX_EPOCH + datetime.timedelta(seconds=value)
    except OverflowError:
        return ''


def _unix_millis(value):
    """Unix milliseconds. Converted here because the column's unit is known, rather than
    handing the value to a converter that infers the unit from magnitude."""
    try:
        value = int(value)
        if value <= 0:
            return ''
        return UNIX_EPOCH + datetime.timedelta(milliseconds=value)
    except (TypeError, ValueError, OverflowError):
        return ''


def _decoded_cursor(value):
    try:
        decoded = base64.b64decode(str(value)).decode('utf-8')
    except (ValueError, UnicodeDecodeError):
        return ''
    return decoded if decoded.isprintable() else ''


@artifact_processor
def facebookAppContactSync(context):
    file_rows = []
    for path in _matching(context, r'android_facebook_contacts_db$'):
        app = _app(context, path)
        user = _user(context, path)
        rows = []
        for key, value in _rows(path, 'SELECT key, value FROM contacts_db_properties'):
            is_time = isinstance(key, str) and key.endswith('_time_ms')
            is_cursor = isinstance(key, str) and key.endswith('delta_cursor') and value
            rows.append((_unix_millis(value) if is_time else '', 'Sync Property', app, user, key, value,
                         _decoded_cursor(value) if is_cursor else ''))
        for local_id, contact_hash, extra_hash in _rows(path, '''
                SELECT local_contact_id, contact_hash, contact_extra_fields_hash
                FROM contacts_upload_snapshot
                ORDER BY local_contact_id'''):
            rows.append(('', 'Upload Snapshot', app, user, f'local_contact_id {local_id}',
                         f'{contact_hash or ""} / {extra_hash or ""}', ''))
        file_rows.append((path, rows))
    data_list = _rows_once(context, file_rows, user_index=3)
    data_headers = (('Sync Time', 'datetime'), 'Record Type', 'App', 'Android User', 'Key',
                    'Stored Value', 'Decoded Cursor')
    return data_headers, data_list, '\n'.join(path for path, _rows_read in file_rows)


@artifact_processor
def facebookAppFeedCache(context):
    file_rows = []
    for path in _matching(context, r'android_facebook_newsfeed_db$'):
        # ssus.<account id>.android_facebook_newsfeed_db
        name = re.match(r'ssus\.(\d+)\.', os.path.basename(path))
        account = name.group(1) if name else ''
        user = _user(context, path)
        links = {}
        kinds = {}
        for dedup_key, media_type, media_id in _rows(path, '''
                SELECT dedup_key, media_type, media_id FROM home_stories_media
                ORDER BY dedup_key, media_type, media_id'''):
            story = kinds.setdefault(dedup_key, {})
            story[media_type] = story.get(media_type, 0) + 1
            links.setdefault(dedup_key, []).append(str(media_id))
        rows = []
        for fetched_at, feed_type, seen_state, dedup_key in _rows(path, '''
                SELECT fetched_at, feed_type, seen_state, dedup_key
                FROM home_stories
                ORDER BY fetched_at DESC'''):
            rows.append((_unix_millis(fetched_at), feed_type, seen_state,
                         ', '.join(f'{kind}: {count}' for kind, count in kinds.get(dedup_key, {}).items()),
                         '\n'.join(links.get(dedup_key, ())), dedup_key, account, user))
        file_rows.append((path, rows))
    data_list = _rows_once(context, file_rows)
    data_headers = (('Fetched At', 'datetime'), 'Feed Type', 'Seen State (as stored)', 'Media',
                    'Media Links and IDs', 'Dedup Key', 'Account ID', 'Android User')
    return data_headers, data_list, '\n'.join(path for path, _rows_read in file_rows)


@artifact_processor
def facebookAppMentionEntities(context):
    file_rows = []
    for path in _matching(context, r'search_bootstrap_db'):
        user = _user(context, path)
        file_rows.append((path, [row + (user,) for row in _rows(path, '''
                SELECT fbid, name, subtext, type, friendship_status, profile_picture_uri
                FROM mentions_entities
                ORDER BY name''')]))
    data_list = _rows_once(context, file_rows)
    data_headers = ('Facebook ID', 'Name', 'Subtext', 'Type (as stored)',
                    'Friendship Status (as stored)', 'Profile Picture URI', 'Android User')
    return data_headers, data_list, '\n'.join(path for path, _rows_read in file_rows)


@artifact_processor
def facebookAppTimeInApp(context):
    file_rows = []
    for path in _matching(context, r'^time_in_app_\d+\.db$'):
        user_id = re.fullmatch(r'time_in_app_(\d+)\.db', os.path.basename(path)).group(1)
        user = _user(context, path)
        file_rows.append((path, [
            (_unix_seconds(start_wall), _unix_seconds(end_wall), start_event, end_event, seq, user_id, user)
            for start_wall, end_wall, start_event, end_event, seq in _rows(path, '''
                SELECT start_walltime, end_walltime, start_event, end_event, seq_num
                FROM intervals
                ORDER BY start_walltime DESC''')]))
    data_list = _rows_once(context, file_rows)
    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'),
                    'Start Event (as stored)', 'End Event (as stored)', 'Sequence Number',
                    'User ID', 'Android User')
    return data_headers, data_list, '\n'.join(path for path, _rows_read in file_rows)


# The preference keys reported, with the words shown for each. The label restates the key
# name; no published source says what the app does to write them. Keys that hold a sign-in
# code, a push token or a device identifier are left out on purpose.
_TIME_KEYS = {
    '/fb_android/last_login_time': 'Last login time',
    '/fb_android/user_last_used_app_time': 'User last used app time',
    '/growth/last_coldstart_timestamp': 'Last cold start',
    '/messenger/first_install_time': 'Messenger first install time',
    '/contacts_ccu_upload/last_upload_success_timestamp': 'Last successful contacts upload',
    '/fbns_lite/last_push_time': 'Last push time',
}
_VALUE_KEYS = {
    '/device_gmail_address': 'Device Gmail address',
}
_DEVICE_LOGIN = '/auth/auth_device_based_login_credentials'
_SAVED_ACCOUNT = '/orca_accounts/saved_account/'


def _saved_account(key, value):
    """(time, label, name, Facebook ID) of a saved login or saved account record, or None.

    The device based login record also holds nonce and lop_nonce, which are never returned.
    """
    try:
        record = json.loads(value)
    except (TypeError, ValueError):
        record = None
    if not isinstance(record, dict):
        logfunc('Facebook: a saved account preference is not a JSON object and was skipped')
        return None
    if key.startswith(_DEVICE_LOGIN):
        return (_unix_seconds(record.get('time')), 'Saved login on this device',
                record.get('full_name') or '', record.get('uid') or '')
    return '', 'Saved Messenger account', record.get('name') or '', record.get('uid') or ''


@artifact_processor
def facebookAppPreferences(context):
    file_rows = []
    for path in _matching(context, r'^prefs_db$'):
        app = _app(context, path)
        user = _user(context, path)
        rows = []
        for key, value in _rows(path, 'SELECT key, value FROM preferences ORDER BY key'):
            key = str(key)
            if key in _TIME_KEYS:
                time = _unix_millis(value)
                if time:
                    rows.append((time, _TIME_KEYS[key], '', '', app, user, key))
            elif key in _VALUE_KEYS:
                if value:
                    rows.append(('', _VALUE_KEYS[key], value, '', app, user, key))
            elif key.startswith((_DEVICE_LOGIN, _SAVED_ACCOUNT)) and value:
                saved = _saved_account(key, value)
                if saved:
                    rows.append((*saved, app, user, key))
        file_rows.append((path, rows))
    data_list = _rows_once(context, file_rows, user_index=5)
    data_headers = (('Time', 'datetime'), 'Record', 'Value', 'Facebook ID', 'App', 'Android User',
                    'Preference Key')
    return data_headers, data_list, '\n'.join(path for path, _rows_read in file_rows)
