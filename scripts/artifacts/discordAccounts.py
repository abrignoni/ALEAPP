__artifacts_v2__ = {
    "discordAccounts": {
        "name": "Discord - Accounts",
        "description": "Discord accounts recorded in the app's settings files: username, display name, email, phone "
                       "number and user ID, from the current app and from the older one.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per user ID per Discord data folder. In the current app the IDs come from user_id_cache and "
                 "MultiAccountStore in CacheStore.xml and CACHE_KEY_CURRENT_USER_ID in DiscordNotificationClient.xml; "
                 "Username, Display Name (globalName), Email and Phone come from the UserStore-snapshot entry of that "
                 "ID, or Username alone from MultiAccountStore. In the older app they come from LOG_CACHE_KEY_USER_ID, "
                 "LOG_CACHE_KEY_USER_NAME and LOG_CACHE_KEY_USER_EMAIL in com.discord_preferences.xml. A "
                 "UserStore-snapshot "
                 "entry that holds an email is reported too. In the older app (read at version code 1254) "
                 "LOG_CACHE_KEY_USER_EMAIL is "
                 "written with the signed-in user's email and also with the email typed at sign-in, whichever came "
                 "last. "
                 "Stored Login is email_cache, STORE_AUTHED_EMAIL or STORE_AUTHED_LOGIN. In the older app "
                 "STORE_AUTHED_EMAIL "
                 "is the email typed at sign-in or registration, or the device account's email when none was "
                 "stored, so it "
                 "does not show whose Discord account it is. The files do not tie Stored Login to a user ID, so it "
                 "is shown "
                 "on every row of the folder. user_id_cache and email_cache are shown without the quotation marks "
                 "they are "
                 "stored in. First Run Date is first_run_date_key read as Unix "
                 "milliseconds; its name is the only source for its meaning. A folder with no user ID gives no row "
                 "(adams_ss135dl_a13). Sign-in tokens are not reported; the log says when the "
                 "settings hold one. When an extraction holds copies of a settings file that differ, the first one "
                 "read that "
                 "has a value is used.",
        "paths": ('*/com.discord/shared_prefs/CacheStore.xml',
                  '*/com.discord/shared_prefs/DiscordNotificationClient.xml',
                  '*/com.discord/shared_prefs/com.discord_preferences.xml',
                  '*/com.discord/shared_prefs/prefsSessionDurable.xml'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "falken_a326u_a13": "Android 13 | com.discord | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.discord vc 333012 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.discord | 1 row",
            "hickman_a13": "Android 13 | com.discord | 1 row",
            "pixel3_a11": "Android 11 | com.discord | 1 row",
            "pixel3_a12": "Android 12 | com.discord | 1 row",
            "pixel7a_a14": "Android 14 | com.discord vc 239015 | 1 row",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.discord | 1 row",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.discord | 1 row",
            "samsungs20_a13": "Android 13 | com.discord vc 310011 | 1 row",
            "userb2_a13": "Android 13 | com.discord vc 255014 | 1 row",
        },
    },
}

import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

PACKAGE = 'com.discord'
_ACCOUNT_FILES = ('CacheStore.xml', 'DiscordNotificationClient.xml', 'com.discord_preferences.xml',
                  'prefsSessionDurable.xml')
_INVALID_XML = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')


def folder_key(context, path):
    """A key shared by every file of one Discord data folder, across its storage-view spellings."""
    parts = context.get_relative_path(path).replace('\\', '/').split('/')
    if PACKAGE in parts:
        parts = parts[:parts.index(PACKAGE) + 1]
    return canonical_path('/'.join(parts))[0]


def read_preferences(path, label):
    """{key: text} of the single values of an Android settings XML file; empty and logged when it does not parse."""
    try:
        with open(path, encoding='utf-8', errors='replace') as handle:
            root = ET.fromstring(_INVALID_XML.sub('', handle.read()).strip())
    except (OSError, ET.ParseError) as error:
        logfunc(f'Discord: could not read {label}: {error}')
        return {}
    return {node.get('name'): node.text or '' if node.tag == 'string' else node.get('value', '')
            for node in root if node.tag != 'set'}


def _users(text, *keys):
    """The user records in a stored JSON value, under the given keys."""
    try:
        value = json.loads(text or '{}')
    except ValueError:
        return []
    for key in keys:
        value = value.get(key) if isinstance(value, dict) else None
    return [user for user in value or [] if isinstance(user, dict) and user.get('id')] if isinstance(value, list) else []


def account_records(preferences):
    """{user ID: details} of the accounts one folder's settings name."""
    accounts = {}
    for user in _users(preferences.get('MultiAccountStore'), '_state', 'users'):
        accounts[str(user['id'])] = {'username': user.get('username')}
    for key in ('user_id_cache', 'CACHE_KEY_CURRENT_USER_ID', 'LOG_CACHE_KEY_USER_ID'):
        # 0 is what a number setting holds when no account is signed in
        if preferences.get(key, '').isdigit() and int(preferences[key]):
            accounts.setdefault(preferences[key], {})
    for user in _users(preferences.get('UserStore-snapshot'), 'data', 'users'):
        if str(user['id']) in accounts or user.get('email'):
            accounts.setdefault(str(user['id']), {}).update(
                username=user.get('username'), name=user.get('globalName'), email=user.get('email'),
                phone=user.get('phone'))
    old = accounts.get(preferences.get('LOG_CACHE_KEY_USER_ID'))
    if old is not None:
        old.setdefault('username', preferences.get('LOG_CACHE_KEY_USER_NAME'))
        old.setdefault('email', preferences.get('LOG_CACHE_KEY_USER_EMAIL'))
    return accounts


def account_folders(context):
    """{folder key: (settings, Android user, [paths])} of every Discord data folder with one of the settings files."""
    folders = {}
    for path in unique_files(context, keep_differing_views=True):
        path = str(path)
        name = path.replace('\\', '/').rsplit('/', 1)[-1]
        if name not in _ACCOUNT_FILES:
            continue
        relative = context.get_relative_path(path)
        settings, _user, paths = folders.setdefault(folder_key(context, path), ({}, android_user(relative), []))
        for key, value in read_preferences(path, relative).items():
            if key in ('user_id_cache', 'email_cache'):
                value = value.strip('"')
            if value:
                settings.setdefault(key, value)
        paths.append(path)
    return folders


def account_ids(context):
    """{folder key: the account IDs its settings name}."""
    return {folder: set(account_records(settings)) for folder, (settings, _user, _paths)
            in account_folders(context).items()}


def _millis(value):
    try:
        return datetime.fromtimestamp(int(value) / 1000, timezone.utc) if value else ''
    except (ValueError, OverflowError, OSError):
        return ''


@artifact_processor
def discordAccounts(context):
    data_headers = (('First Run Date', 'datetime'), 'Username', 'Display Name', 'Email', ('Phone', 'phonenumber'),
                    'Stored Login', 'User ID', 'Android User')
    data_list = []
    sources = []
    for settings, user, paths in account_folders(context).values():
        login = next((settings[key] for key in ('email_cache', 'STORE_AUTHED_EMAIL', 'STORE_AUTHED_LOGIN')
                      if settings.get(key)), '')
        if settings.get('tokens', '{}') != '{}' or settings.get('token') or settings.get('STORE_AUTHED_TOKEN'):
            logfunc(f'Discord: a sign-in token is stored in the settings of Android user {user}; it is not reported')
        for account, details in sorted(account_records(settings).items()):
            data_list.append((_millis(settings.get('first_run_date_key')), details.get('username') or '',
                              details.get('name') or '', details.get('email') or '', details.get('phone') or '',
                              login, account, user))
        sources.extend(paths)
    return data_headers, data_list, '\n'.join(sources)
