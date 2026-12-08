__artifacts_v2__ = {
    "roblox_account": {
        "name": "Roblox - Account",
        "description": "Parses the signed in Roblox account recorded by the Roblox Android client.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the LocalStorage appStorage.json key value store. The user id, username "
                 "and display name are reported from both stores that hold them, each in its own column: "
                 "UserId, Username and DisplayName in appStorage.json, and userid_long, username and "
                 "displayName in shared_prefs prefs.xml. A blank cell means that store held no value, and "
                 "neither store's value is used to fill the other's column. "
                 "On the one device tested the two stores agreed on all three. "
                 "Age and account fields come from the "
                 "PlayerHydrationBlob value in the same store. Two timestamp units appear inside that "
                 "one blob: originalAccountCreationTimestampMs is Unix milliseconds and lastPerformed in "
                 "the same object is Unix seconds, so each is converted on its own. "
                 "MobileAdvertisingIdCacheTime is read as Unix seconds. WebViewUserAgentCacheTime and "
                 "PushUpsellSysPromptShownTimestamp are not reported by this artifact. "
                 "ContactImporterSyncTimestamp is "
                 "stored as a colon followed by Unix milliseconds, so the value is split on the colon "
                 "before conversion. Membership, gender and age bracket are reported as stored. No "
                 "mapping for the membership integer was recoverable, because the tested extraction is "
                 "app data only and carries no APK to source one from. The under 13 flag is reported "
                 "from both stores it appears in so a disagreement stays visible. Field mapping was done "
                 "against a single private sample; no sample data is recorded for it. A blank contact "
                 "importer opted in list is reported rather than dropped, so that an empty list beside a "
                 "populated sync timestamp stays visible; what either value records was not sourced. An "
                 "extraction can carry the app's data "
                 "for more than one Android user, and each can hold its own account, so every container "
                 "is reported rather than the first one found, and each store is paired with the "
                 "prefs.xml from its own container. That was exercised against a constructed tree "
                 "holding the same container under /data/data and /data/user/0, a second user under "
                 "/data/user/10, and a decoy package with the same internal layout: the duplicate "
                 "spellings collapsed to one, the second user produced its own row, and the decoy "
                 "produced none.",
        "paths": ('*/com.roblox.client/files/appData/LocalStorage/appStorage.json',
                  '*/com.roblox.client/shared_prefs/prefs.xml'),
        "output_types": "standard",
        "artifact_icon": "user"
    },
    "roblox_previous_accounts": {
        "name": "Roblox - Previous Accounts",
        "description": "Parses the account picker list kept by the Roblox Android client.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-08-19",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the PreviousAccountsList value of appStorage.json, which the app keys by "
                 "user id. signOutTimestamp is Unix seconds, unlike the millisecond account creation "
                 "value in the same file. An entry records an account in the client's "
                 "PreviousAccountsList; what puts an account on that list was not sourced, and an entry "
                 "does not by itself establish who used it. On the one device tested the display name "
                 "in this list differed from the DisplayName value in the same file. Why they differed "
                 "was not established. Field mapping was done against a single private sample; no sample "
                 "data is recorded for it. Every container in the extraction is read, so a second "
                 "Android user's list is reported alongside the first rather than being replaced by it.",
        "paths": ('*/com.roblox.client/files/appData/LocalStorage/appStorage.json',),
        "output_types": "standard",
        "artifact_icon": "users"
    },
    "roblox_app_launches": {
        "name": "Roblox - App Launches",
        "description": "Parses the per launch client log files written by the Roblox Android client.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-08-19",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per log file in files/appData/logs whose name has the form the client uses "
                 "(version, UTC timestamp, log type, identifier); a file named any other way is "
                 "skipped. The client names each file with the "
                 "client version, a UTC timestamp, the log type, and a short identifier, and the "
                 "timestamp is read from that name. The first log line carries its own timestamp and is "
                 "reported beside it so the two can be compared. That one file equals one launch is data "
                 "proven on the one device tested rather than assumed: the rate_me_maybe launch counter "
                 "read 83, and exactly 83 log files were dated at or after that file's absolute first "
                 "launch value, the earliest of them one second after it. On the sample tested most files "
                 "held only start up lines. A log file records that the client started, not that a "
                 "person opened it, and whether a start with no person present also writes one was not "
                 "tested. Field mapping was done against a single private "
                 "sample; no sample data is recorded for it. Log type held one value on every row of the "
                 "sample tested and is kept because a client that wrote another kind of log would change "
                 "it. The file name suffix and the short identifier are not reported as their own "
                 "columns: the first was constant and the second is undocumented, and the log file name "
                 "column carries both.",
        "paths": ('*/com.roblox.client/files/appData/logs/*.log',),
        "output_types": "standard",
        "artifact_icon": "clock"
    },
    "roblox_game_activity": {
        "name": "Roblox - Game Activity",
        "description": "Parses experience joins and game server connections from the Roblox Android client logs.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-10-04",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the client logs in files/appData/logs. A join is assembled from the join "
                 "line, which carries the game job id, the place id and the server address, and the "
                 "game_join_loadtime report line for the same place id in file order, which carries the "
                 "play session id, the user id, the universe id and a referral page. Analytics Session "
                 "ID is the value last logged at or before the join line. UDMUX Address and RCC Server "
                 "Address come from the first UDMUX line logged after the join line and before the next "
                 "join line, and are blank when there is none. Play Session ID is the sid value of the "
                 "report line and is blank when no report line was paired. That line order (analytics "
                 "session id, join, report, UDMUX) was read from the one join in the Roblox iOS client "
                 "log on hexordia_ios1651, which uses the same line formats; no registered Android "
                 "corpus holds a Roblox client log. The "
                 "two lines that both carry a place id agreed on the one join present in the sample "
                 "tested, and the play session id from the report line equalled the analytics session "
                 "id. Roblox's own field names are kept as headers. Roblox's engine reference describes "
                 "PlaceId as the ID of the place running on the server and JobId as a unique identifier "
                 "for the running game server instance (DataModel.yaml in Roblox/creator-docs at "
                 "9d486bbd4f8134d03bb9905d13cdb1add3b1ed3f). The same reference describes GameId as the "
                 "ID of the experience the place belongs to; that the universeid logged here is that "
                 "value was not checked. Line timestamps are ISO 8601 UTC as written by the client; clienttime "
                 "on the report line is Unix seconds and is reported separately so the two can be "
                 "compared. The referral page value is reported as stored. Server addresses are reported "
                 "as logged and are the addresses the client connected to, not the user's own address. "
                 "Field mapping was done against a single private sample; no sample data is recorded for "
                 "it. The sample tested held one join, so pairing a repeated join to the same place with "
                 "its own report line, and reporting a report line that no join line covered, were "
                 "exercised against a constructed log rather than against real data. No linkable media "
                 "was found to render beside a join: the rbx-storage content cache directory held no "
                 "files, its index recorded a single eight byte non media entry, and a magic byte scan "
                 "of the whole extraction found no image or video file at all, so the asset ids seen in "
                 "the logs cannot be resolved to bytes here.",
        "paths": ('*/com.roblox.client/files/appData/logs/*.log',),
        "output_types": "standard",
        "artifact_icon": "player-play"
    },
    "roblox_push_notifications": {
        "name": "Roblox - Push Notifications Received",
        "description": "Parses the received push notification ids recorded by the Roblox Android client.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-08-19",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the notification_id table of the roblox-database-default Room database. "
                 "last_received_timestamp_ms is Unix milliseconds, as the column name states. The table "
                 "is read twice, once with its write ahead log applied and once ignoring it, and rows "
                 "present in only one read are reported with the read they came from in the Source Read "
                 "column. Comparing the two by primary key rather than by row count is what makes that "
                 "work: on the one device tested both reads held exactly 100 rows and four of them "
                 "differed, so a count comparison would have reported the two reads as identical. The "
                 "four rows only in the pre checkpoint read are older receipts that a normal read does "
                 "not return; a row missing from the committed read may have been aged out of a capped "
                 "table, so the observation is reported without a cause. The table records that a "
                 "notification arrived and when, not what it said or who sent it. A notification type is "
                 "available only where the analytic_event table still holds the matching event, which is "
                 "joined on the notification id; that value is reported as stored. Field mapping was "
                 "done against a single private sample; no sample data is recorded for it. No chat, "
                 "message or conversation store was found anywhere in the tested extraction, and no "
                 "friends or contacts store either: every store was enumerated and the words chat, "
                 "conversation, friend and message appeared only inside server delivered configuration "
                 "and experiment values, never as content. The contact importer opted in list in "
                 "appStorage.json was empty. So no messaging artifact is offered here, and this table is "
                 "the nearest record of inbound activity rather than a record of what was said. The "
                 "notification type column is populated only where the matching analytic_event row "
                 "survives, which was one row of 104 on the sample tested.",
        "paths": ('*/com.roblox.client/databases/roblox-database-default*',),
        "output_types": "standard",
        "artifact_icon": "bell"
    },
    "roblox_marketplace_searches": {
        "name": "Roblox - Marketplace Searches",
        "description": "Parses the recent marketplace search terms kept by the Roblox Android client.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-08-19",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the AXMarketplaceRecentSearches value of appStorage.json, which holds a user "
                 "id and a list of terms. The value carries no timestamp, so no date is reported and the "
                 "order of the list is preserved as stored rather than being described as most recent "
                 "first. The value sits under a key named for recent searches and carries no ranking, "
                 "score, cache version or fetch time. The store shows the client held these terms; it "
                 "does not by itself establish who entered them. Field mapping was done against a single "
                 "private sample; no "
                 "sample data is recorded for it. Every container in the extraction is read, so a second "
                 "Android user's terms are reported alongside the first rather than being replaced by "
                 "it.",
        "paths": ('*/com.roblox.client/files/appData/LocalStorage/appStorage.json',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "search"
    },
    "roblox_user_game_settings": {
        "name": "Roblox - User Game Settings",
        "description": "Parses the in experience settings saved by the Roblox Android client.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-08-19",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per property of the UserGameSettings item in "
                 "files/appData/GlobalBasicSettings_13.xml, which the client writes in Roblox's own XML "
                 "model format. The property name, its declared XML type and its value are reported as "
                 "stored; the file records the settings the client saved and the artifact does not "
                 "assert which of them a person changed, since defaults are written to the same file. "
                 "The trailing number in the file name is matched with a wildcard so a later settings "
                 "revision is still picked up. The engine and debug settings in the sibling "
                 "GlobalSettings file are not reported here. Field mapping was done against a single "
                 "private sample; no sample data is recorded for it. Values are stripped of the "
                 "surrounding whitespace the XML carries, so a property the file stores empty is "
                 "reported empty rather than as indentation. The item holds engine and accessibility "
                 "settings next to ones a person changes in the app, so the artifact reports the "
                 "property names as the file spells them rather than sorting them into user changed and "
                 "default.",
        "paths": ('*/com.roblox.client/files/appData/GlobalBasicSettings*.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings"
    },
    "roblox_account_policy": {
        "name": "Roblox - Account Policy",
        "description": "Parses the cached account policy response held by the Roblox Android client.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-08-19",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the PolicyServiceHttpResponse value of appStorage.json. This is a server "
                 "response the client cached, so it records the policy the service returned for the "
                 "account rather than a choice the user made. The value carries no timestamp of its own, "
                 "so no date is reported. Setting names and values are reported as stored. Field mapping "
                 "was done against a single private sample; no sample data is recorded for it. The user "
                 "id the store recorded is carried on each row, because an extraction can hold a second "
                 "Android user with a different account and a different policy.",
        "paths": ('*/com.roblox.client/files/appData/LocalStorage/appStorage.json',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "shield"
    },
    "roblox_app_state": {
        "name": "Roblox - Application State",
        "description": "Parses install, launch count and notification state preferences of the Roblox Android client.",
        "author": "@AlexisBrignoni, @mattiaepi (Mattia Epifani), Claude",
        "creation_date": "2026-08-19",
        "last_update_date": "2026-08-19",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per preference from the app's small shared_prefs files. "
                 "AppFirstLaunchTime and PREF_TIME_OF_ABSOLUTE_FIRST_LAUNCH are Unix "
                 "milliseconds and are converted; every other value is reported as stored. "
                 "The two are not the same event and did not agree on the device tested: "
                 "AppFirstLaunchTime matched the earliest activity in the extraction, while "
                 "the rate prompt library's absolute first launch value sat months later, at "
                 "the client version change, alongside a launch count that had restarted. The "
                 "large cached_app_settings_prefs.xml and the feature flag entries that make "
                 "up most of prefs.xml are server delivered configuration and are not reported "
                 "by this module. Field mapping was done against a single private sample; no "
                 "sample data is recorded for it.",
        "paths": ('*/com.roblox.client/shared_prefs/DeviceInstallPreferences.xml',
                  '*/com.roblox.client/shared_prefs/FirstRunPrefs.xml',
                  '*/com.roblox.client/shared_prefs/rate_me_maybe.xml',
                  '*/com.roblox.client/shared_prefs/NotificationPreferences.xml',
                  '*/com.roblox.client/shared_prefs/LocaleSettingsPreferences.xml'),
        "output_types": "standard",
        "artifact_icon": "device-mobile"
    },
}

import datetime
import json
import os
import re
import sqlite3
import xml.etree.ElementTree as ET
from urllib.parse import parse_qsl

from scripts.ilapfuncs import artifact_processor, logfunc, get_sqlite_db_path
from scripts.artifacts.storagePathViews import unique_files

APP_STORAGE = 'files/appData/LocalStorage/appStorage.json'
PREFS_FILE = 'shared_prefs/prefs.xml'
ROBLOX_DB = 'roblox-database-default'

# 2.702.0.632_20260112T133051Z_Player_0a72b_last.log
LOG_NAME = re.compile(r'^(?P<version>\d+(?:\.\d+)+)_(?P<stamp>\d{8}T\d{6}Z)_'
                      r'(?P<kind>[A-Za-z]+)_(?P<ident>[0-9a-fA-F]+)_(?P<suffix>.+)\.log$')
LOG_LINE_TIME = re.compile(r'^(?P<stamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d+Z),')
JOIN_LINE = re.compile(r"! Joining game '(?P<jobid>[^']*)' place (?P<placeid>\d+) at (?P<server>\S+)")
SESSION_LINE = re.compile(r'AnalyticsSessionId is (?P<sid>[0-9a-fA-F-]+)')
UDMUX_LINE = re.compile(r'UDMUX Address = (?P<udmux>[^,]+), Port = (?P<udmux_port>\d+)'
                        r' \| RCC Server Address = (?P<rcc>[^,]+), Port = (?P<rcc_port>\d+)')
LOADTIME_LINE = re.compile(r'Report game_join_loadtime: (?P<body>.+)$')
ISO_FRACTION = re.compile(
    r'(?P<head>\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2})\.(?P<fraction>\d+)(?P<tail>.*)$')


def _utc(seconds):
    """A UTC datetime from Unix seconds, or '' when the value cannot be one."""
    try:
        return datetime.datetime.fromtimestamp(float(seconds), datetime.timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _utc_ms(value):
    """A UTC datetime from Unix milliseconds, or '' when the value cannot be one."""
    if value in (None, ''):
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _iso_utc(text):
    """A UTC datetime from the ISO 8601 stamp the client writes, or '' when it does not parse.

    The fraction is padded to six digits first. Before Python 3.11 fromisoformat accepts
    only three or six fractional digits, so a client writing any other precision would
    parse here and be dropped on the oldest supported runtime.
    """
    if not text:
        return ''
    text = text.replace('Z', '+00:00')
    match = ISO_FRACTION.match(text)
    if match:
        fraction = match.group('fraction')[:6].ljust(6, '0')
        text = f"{match.group('head')}.{fraction}{match.group('tail')}"
    try:
        return datetime.datetime.fromisoformat(text)
    except ValueError:
        return ''


def _app_stores(files_found):
    """[(container root, parsed appStorage.json, its path)] for every store that reads.

    An extraction can carry more than one container: a second Android user has their own
    copy under /data/user/<n>/, holding a different account. Every one is returned so a
    second user's account is not dropped.
    """
    stores = []
    for file_found in files_found:
        file_found = str(file_found).replace('\\', '/')
        if not file_found.endswith(APP_STORAGE):
            continue
        try:
            with open(file_found, 'r', encoding='utf-8') as handle:
                loaded = json.load(handle)
        except (OSError, ValueError) as error:
            logfunc(f'Roblox: could not read {file_found}: {error}')
            continue
        if isinstance(loaded, dict):
            stores.append((file_found[:-len(APP_STORAGE)], loaded, file_found))
    return stores


def _nested(store, key):
    """A JSON value stored as a string inside appStorage.json, or None."""
    raw = store.get(key)
    if not raw:
        return None
    try:
        return json.loads(raw)
    except ValueError:
        logfunc(f'Roblox: {key} in appStorage.json is not the JSON expected, skipped')
        return None


def _prefs(path):
    """{name: value} for an Android shared_prefs XML file, or {} when it does not parse."""
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as error:
        logfunc(f'Roblox: could not read {path}: {error}')
        return {}
    values = {}
    for entry in root:
        name = entry.get('name')
        if name is None:
            continue
        if entry.get('value') is not None:
            values[name] = entry.get('value')
        else:
            values[name] = entry.text if entry.text is not None else ''
    return values


@artifact_processor
def roblox_account(context):
    files_found = unique_files(context)
    stores = _app_stores(files_found)
    source_path = stores[0][2] if stores else ''

    prefs_by_root = {}
    for file_found in files_found:
        file_found = str(file_found).replace('\\', '/')
        if file_found.endswith(PREFS_FILE):
            prefs_by_root[file_found[:-len(PREFS_FILE)]] = _prefs(file_found)

    # A container holding only one of the two files still describes an account.
    roots = list(dict.fromkeys([root for root, _, _ in stores] + list(prefs_by_root)))
    by_root = {root: store for root, store, _ in stores}

    data_list = []
    for root in roots:
        store = by_root.get(root, {})
        prefs = prefs_by_root.get(root, {})
        source_path = source_path or root
        hydration = _nested(store, 'PlayerHydrationBlob') or {}
        contact_sync = str(store.get('ContactImporterSyncTimestamp', ''))
        # Stored as a colon followed by Unix milliseconds on the sample tested.
        contact_ms = contact_sync.rsplit(':', 1)[-1] if contact_sync else ''

        data_list.append((
            _utc_ms(hydration.get('originalAccountCreationTimestampMs')),
            _utc(hydration.get('lastPerformed')) if hydration.get('lastPerformed') else '',
            _utc(store['MobileAdvertisingIdCacheTime']) if store.get('MobileAdvertisingIdCacheTime') else '',
            _utc_ms(contact_ms),
            store.get('UserId', ''),
            prefs.get('userid_long', ''),
            store.get('Username', ''),
            prefs.get('username', ''),
            store.get('DisplayName', ''),
            prefs.get('displayName', ''),
            store.get('IsUnder13', ''),
            prefs.get('under13', ''),
            hydration.get('ageBracket', ''),
            hydration.get('gender', ''),
            store.get('Membership', ''),
            store.get('LastSuccessfulSignInMethod', ''),
            store.get('CredentialValue', ''),
            store.get('CountryCode', ''),
            store.get('RobloxLocaleId', ''),
            store.get('GameLocaleId', ''),
            store.get('AuthenticatedTheme', ''),
            hydration.get('os', ''),
            hydration.get('platform', ''),
            hydration.get('isOriginalUser', ''),
            store.get('BrowserTrackerId', ''),
            store.get('AppInstallationId', ''),
            store.get('MobileAdvertisingId', ''),
            store.get('ContactImporterOptedInUsers', ''),
        ))

    data_headers = (
        ('Account Created Timestamp', 'datetime'),
        ('Hydration Last Performed Timestamp', 'datetime'),
        ('Advertising ID Cached Timestamp', 'datetime'),
        ('Contact Importer Sync Timestamp', 'datetime'),
        'User ID (appStorage)', 'User ID (prefs.xml)',
        'Username (appStorage)', 'Username (prefs.xml)',
        'Display Name (appStorage)', 'Display Name (prefs.xml)',
        'Is Under 13 (appStorage)', 'Under 13 (prefs.xml)',
        'Age Bracket (as stored)', 'Gender (as stored)', 'Membership (as stored)',
        'Last Successful Sign In Method (as stored)', 'Credential Value',
        'Country Code', 'Roblox Locale ID', 'Game Locale ID', 'Authenticated Theme',
        'OS (as stored)', 'Platform (as stored)', 'Is Original User',
        'Browser Tracker ID', 'App Installation ID', 'Mobile Advertising ID',
        'Contact Importer Opted In Users',
    )
    return data_headers, data_list, source_path


@artifact_processor
def roblox_previous_accounts(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''

    for _, store, store_path in _app_stores(files_found):
        source_path = source_path or store_path
        accounts = _nested(store, 'PreviousAccountsList') or {}
        if not isinstance(accounts, dict):
            continue
        for key, entry in accounts.items():
            if not isinstance(entry, dict):
                logfunc('Roblox: a PreviousAccountsList entry was not an object, skipped')
                continue
            data_list.append((
                _utc(entry.get('signOutTimestamp')) if entry.get('signOutTimestamp') else '',
                str(entry.get('userId', '') or key),
                entry.get('username', ''),
                entry.get('displayName', ''),
                entry.get('userIdentifier', ''),
                entry.get('showInAccountPicker', ''),
                key,
            ))

    data_headers = (
        ('Sign Out Timestamp', 'datetime'),
        'User ID', 'Username', 'Display Name (as stored in list)',
        'User Identifier', 'Show In Account Picker', 'List Key',
    )
    return data_headers, data_list, source_path


@artifact_processor
def roblox_app_launches(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        name = os.path.basename(file_found.replace('\\', '/'))
        match = LOG_NAME.match(name)
        if not match:
            logfunc(f'Roblox: log file name not in the expected form, skipped: {name}')
            continue
        source_path = file_found

        try:
            stamp = datetime.datetime.strptime(match.group('stamp'), '%Y%m%dT%H%M%SZ')
            stamp = stamp.replace(tzinfo=datetime.timezone.utc)
        except ValueError:
            logfunc(f'Roblox: log file name carried an unreadable timestamp, skipped: {name}')
            continue

        first_line_time = ''
        line_count = 0
        try:
            with open(file_found, 'r', encoding='utf-8', errors='replace') as handle:
                for line in handle:
                    line_count += 1
                    if line_count == 1:
                        found = LOG_LINE_TIME.match(line)
                        if found:
                            first_line_time = _iso_utc(found.group('stamp'))
        except OSError as error:
            logfunc(f'Roblox: could not read {file_found}: {error}')
            continue

        data_list.append((
            stamp,
            first_line_time,
            match.group('version'),
            match.group('kind'),
            line_count,
            name,
        ))

    data_list.sort(key=lambda row: row[0])

    data_headers = (
        ('Launch Timestamp (from file name)', 'datetime'),
        ('First Log Line Timestamp', 'datetime'),
        'Client Version', 'Log Type', 'Log Line Count', 'Log File Name',
    )
    return data_headers, data_list, source_path


def _activity_row(stamp, report, place_id, job_id, server, context_fields):
    """One Game Activity row from a join line, its report line, and the log's own fields."""
    return (
        stamp,
        _utc(report['clienttime']) if report.get('clienttime') else '',
        place_id,
        report.get('universeid', ''),
        job_id,
        report.get('sid', ''),
        context_fields['session_id'],
        report.get('userid', ''),
        report.get('referral_page', ''),
        report.get('join_time', ''),
        server,
        context_fields['udmux'],
        context_fields['rcc'],
        context_fields['log_name'],
    )


def _line_fields(line_no, positions, log_name):
    """Values logged for the join at this line: the analytics session id last logged at or
    before it, and the first UDMUX line after it and before the next join line."""
    session_ids, udmux_lines, join_line_numbers, line_count = positions
    session_id = ''
    for number, value in session_ids:
        if number > line_no:
            break
        session_id = value
    next_join = min((number for number in join_line_numbers if number > line_no),
                    default=line_count)
    udmux = rcc = ''
    for number, udmux_value, rcc_value in udmux_lines:
        if line_no < number < next_join:
            udmux, rcc = udmux_value, rcc_value
            break
    return {'session_id': session_id, 'log_name': log_name, 'udmux': udmux, 'rcc': rcc}


@artifact_processor
def roblox_game_activity(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        name = os.path.basename(file_found.replace('\\', '/'))
        if not LOG_NAME.match(name):
            continue

        try:
            with open(file_found, 'r', encoding='utf-8', errors='replace') as handle:
                lines = handle.readlines()
        except OSError as error:
            logfunc(f'Roblox: could not read {file_found}: {error}')
            continue

        # (line number, value) in file order, so each row takes the values logged for it.
        session_ids = []
        udmux_lines = []
        joins = []
        reports = {}

        for line_no, line in enumerate(lines):
            stamp = ''
            found_time = LOG_LINE_TIME.match(line)
            if found_time:
                stamp = _iso_utc(found_time.group('stamp'))

            found = SESSION_LINE.search(line)
            if found:
                session_ids.append((line_no, found.group('sid')))

            found = UDMUX_LINE.search(line)
            if found:
                udmux_lines.append((line_no,
                                    f"{found.group('udmux').strip()}:{found.group('udmux_port')}",
                                    f"{found.group('rcc').strip()}:{found.group('rcc_port')}"))

            found = JOIN_LINE.search(line)
            if found:
                joins.append({'line_no': line_no, 'stamp': stamp, 'jobid': found.group('jobid'),
                              'placeid': found.group('placeid'), 'server': found.group('server')})

            found = LOADTIME_LINE.search(line)
            if found:
                fields = {}
                for part in found.group('body').split(','):
                    if ':' not in part:
                        continue
                    key, _, value = part.partition(':')
                    fields[key.strip()] = value.strip()
                if fields.get('placeid'):
                    fields['stamp'] = stamp
                    fields['line_no'] = line_no
                    # A log can hold more than one join to the same place, so keep them
                    # in order rather than letting a later report replace an earlier one.
                    reports.setdefault(fields['placeid'], []).append(fields)

        join_line_numbers = [join['line_no'] for join in joins]

        def _fields(line_no, positions=(session_ids, udmux_lines, join_line_numbers,
                                        len(lines)), log_name=name):
            return _line_fields(line_no, positions, log_name)

        for join in joins:
            pending = reports.get(join['placeid']) or []
            report = pending.pop(0) if pending else {}
            data_list.append(_activity_row(join['stamp'], report, join['placeid'],
                                           join['jobid'], join['server'],
                                           _fields(join['line_no'])))

        # A report line no join line covered still evidences a join, so it gets its own
        # row, timed by the log line that carried it rather than by a repeated value.
        leftover = 0
        for place_id, pending in reports.items():
            for report in pending:
                leftover += 1
                data_list.append(_activity_row(report.get('stamp', ''), report,
                                               place_id, '', '',
                                               _fields(report['line_no'])))
        if leftover:
            logfunc(f'Roblox: {leftover} game join report line(s) in {name} had no matching '
                    f'join line and are reported on their own row')

        if data_list:
            source_path = file_found

    data_list.sort(key=lambda row: str(row[0]))

    data_headers = (
        ('Join Timestamp', 'datetime'),
        ('Client Reported Join Timestamp', 'datetime'),
        'Place ID', 'Universe ID', 'Game Job ID', 'Play Session ID', 'Analytics Session ID',
        'User ID', 'Referral Page (as stored)', 'Join Time Seconds',
        'Join Server Address', 'UDMUX Address', 'RCC Server Address', 'Log File Name',
    )
    return data_headers, data_list, source_path


def _notification_types(path):
    """{notification id: type as stored} from analytic_event rows that carry one."""
    types = {}
    for uri in (f'file:{get_sqlite_db_path(path)}?mode=ro', f'file:{get_sqlite_db_path(path)}?immutable=1'):
        try:
            db = sqlite3.connect(uri, uri=True)
            rows = db.execute('select serialized_event from analytic_event').fetchall()
            db.close()
        except sqlite3.Error:
            continue
        for (event,) in rows:
            if not event:
                continue
            fields = dict(parse_qsl(str(event), keep_blank_values=True))
            if fields.get('notificationId') and fields.get('notificationType'):
                types.setdefault(fields['notificationId'], fields['notificationType'])
    return types


@artifact_processor
def roblox_push_notifications(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.replace('\\', '/').endswith(ROBLOX_DB):
            continue
        source_path = file_found

        reads = {}
        for label, uri in (('Committed', f'file:{get_sqlite_db_path(file_found)}?mode=ro'),
                           ('Pre-checkpoint', f'file:{get_sqlite_db_path(file_found)}?immutable=1')):
            try:
                db = sqlite3.connect(uri, uri=True)
                reads[label] = dict(db.execute(
                    'select notification_id, last_received_timestamp_ms from notification_id'))
                db.close()
            except sqlite3.Error as error:
                logfunc(f'Roblox: {label} read of {file_found} failed: {error}')
                reads[label] = {}

        committed = reads.get('Committed', {})
        precheckpoint = reads.get('Pre-checkpoint', {})
        only_pre = set(precheckpoint) - set(committed)
        if only_pre:
            logfunc(f'Roblox: {len(only_pre)} notification rows were present only in the '
                    f'pre-checkpoint read of {os.path.basename(file_found)}')

        types = _notification_types(file_found)

        for identifier in set(committed) | set(precheckpoint):
            if identifier in committed and identifier in precheckpoint:
                where = 'Both'
            elif identifier in committed:
                where = 'Committed only'
            else:
                where = 'Pre-checkpoint only'
            stamp = committed.get(identifier, precheckpoint.get(identifier))
            data_list.append((
                _utc_ms(stamp),
                identifier,
                types.get(identifier, ''),
                where,
                stamp,
            ))

    data_list.sort(key=lambda row: str(row[0]))

    data_headers = (
        ('Received Timestamp', 'datetime'),
        'Notification ID', 'Notification Type (as stored)', 'Source Read',
        'Received Timestamp (raw ms)',
    )
    return data_headers, data_list, source_path


@artifact_processor
def roblox_marketplace_searches(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''

    for _, store, store_path in _app_stores(files_found):
        source_path = source_path or store_path
        searches = _nested(store, 'AXMarketplaceRecentSearches') or {}
        if not isinstance(searches, dict):
            continue
        terms = searches.get('terms')
        if isinstance(terms, list):
            for position, term in enumerate(terms, start=1):
                data_list.append((position, str(term), str(searches.get('userId', ''))))
        elif terms is not None:
            logfunc('Roblox: AXMarketplaceRecentSearches terms was not a list, skipped')

    data_headers = ('Position In Stored List', 'Search Term', 'User ID')
    return data_headers, data_list, source_path


@artifact_processor
def roblox_user_game_settings(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        try:
            root = ET.parse(file_found).getroot()
        except (OSError, ET.ParseError) as error:
            logfunc(f'Roblox: could not read {file_found}: {error}')
            continue
        source_path = file_found

        for item in root.iter('Item'):
            if item.get('class') != 'UserGameSettings':
                continue
            properties = item.find('Properties')
            if properties is None:
                continue
            for prop in properties:
                data_list.append((
                    prop.get('name', ''),
                    prop.tag,
                    prop.text.strip() if prop.text is not None else '',
                    item.get('referent', ''),
                ))

    data_headers = ('Setting Name', 'Stored Type', 'Value (as stored)', 'Item Referent')
    return data_headers, data_list, source_path


@artifact_processor
def roblox_account_policy(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''

    for _, store, store_path in _app_stores(files_found):
        source_path = source_path or store_path
        policy = _nested(store, 'PolicyServiceHttpResponse') or {}
        if not isinstance(policy, dict):
            continue
        user_id = store.get('UserId', '')
        for name in sorted(policy):
            value = policy[name]
            if isinstance(value, list):
                data_list.append((name, ', '.join(str(item) for item in value),
                                  f'list of {len(value)}', user_id))
            else:
                data_list.append((name, str(value), type(value).__name__, user_id))

    data_headers = ('Policy Setting', 'Value (as stored)', 'Stored Type', 'User ID')
    return data_headers, data_list, source_path


# name -> the unit its value carries, for the preferences this module converts.
_MS_PREFERENCES = {'AppFirstLaunchTime', 'PREF_TIME_OF_ABSOLUTE_FIRST_LAUNCH'}


@artifact_processor
def roblox_app_state(context):
    files_found = unique_files(context)
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        values = _prefs(file_found)
        if not values:
            continue
        source_path = file_found
        name = os.path.basename(file_found.replace('\\', '/'))
        for key in sorted(values):
            raw = values[key]
            data_list.append((
                _utc_ms(raw) if key in _MS_PREFERENCES else '',
                key,
                raw,
                name,
            ))

    data_headers = (
        ('Converted Timestamp', 'datetime'),
        'Preference Name', 'Value (as stored)', 'Preferences File',
    )
    return data_headers, data_list, source_path
