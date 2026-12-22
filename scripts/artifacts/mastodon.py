# pylint: disable=W0718
__artifacts_v2__ = {
    "get_mastodon": {
        "name": "Mastodon - Hashtag Searches",
        "description": "Rows of the recent_searches table whose id begins with tag, from the Mastodon databases",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-12-07",
        "last_update_date": "2026-11-26",
        "requirements": "BeautifulSoup",
        "category": "Social Media",
        "notes": "Each file ending in .db that the search returned is read once, even when it appears under several storage views. A rollback snapshot that is identical to its live copy is not read. A database without the recent_searches table is passed over. Source File names the database a row came from. Timestamp is recent_searches.time read as Unix seconds. The app sets it when it saves a search result to its recent searches and replaces the row when the same result is saved again, so it is the latest save of that result (CacheController.java putRecentSearch at release v2.5.0, versionCode 93: https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/api/CacheController.java#L250-L257). Later app versions keep only the 20 newest rows (https://github.com/mastodon/mastodon-android/blob/24d8c5d9d012858e8928ab465b455ad52805a9ee/mastodon/src/main/java/org/joinmastodon/android/api/CacheController.java#L364). The app builds an id that begins with post for post results (https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/model/SearchResult.java#L63-L65), but at both commits read, the code that saves a recent search skips post results (https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/fragments/discover/SearchFragment.java#L106-L107). Only rows whose id begins with tag or acc are reported, one kind per artifact.",
        "paths": ('*/org.joinmastodon.android/databases/*.db*',),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "pixel7a_a14": "Android 14 | org.joinmastodon.android vc 93 | 0 rows",
        },
    },
    "get_mastodon_account_searches": {
        "name": "Mastodon - Account Searches",
        "description": "Parses Mastodon account searches",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-12-07",
        "last_update_date": "2026-11-26",
        "requirements": "BeautifulSoup",
        "category": "Social Media",
        "notes": "Each file ending in .db that the search returned is read once, even when it appears under several storage views. A rollback snapshot that is identical to its live copy is not read. A database without the recent_searches table is passed over. Source File names the database a row came from. Timestamp is recent_searches.time read as Unix seconds. The app sets it when it saves a search result to its recent searches and replaces the row when the same result is saved again, so it is the latest save of that result (CacheController.java putRecentSearch at release v2.5.0, versionCode 93: https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/api/CacheController.java#L250-L257). Later app versions keep only the 20 newest rows (https://github.com/mastodon/mastodon-android/blob/24d8c5d9d012858e8928ab465b455ad52805a9ee/mastodon/src/main/java/org/joinmastodon/android/api/CacheController.java#L364). The app builds an id that begins with post for post results (https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/model/SearchResult.java#L63-L65), but at both commits read, the code that saves a recent search skips post results (https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/fragments/discover/SearchFragment.java#L106-L107). Only rows whose id begins with tag or acc are reported, one kind per artifact.",
        "paths": ('*/org.joinmastodon.android/databases/*.db*',),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "pixel7a_a14": "Android 14 | org.joinmastodon.android vc 93 | 1 row",
        },
    },
    "get_mastodon_notifications": {
        "name": "Mastodon - Notifications",
        "description": "Notifications kept in the Mastodon databases, one row per notification or group of notifications, with who it came from, the post and the type.",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2022-12-07",
        "last_update_date": "2026-12-22",
        "requirements": "BeautifulSoup",
        "category": "Social Media",
        "notes": "On rows that hold one notification, Notification Type Interpretation is decoded from the stored integer type as 0 Follow, 2 Mention, 3 Boost and 4 Favorite. The app writes the enum position (ordinal) of the notification type to notifications_all.type (CacheController.java putNotifications at release v2.5.0, versionCode 93: https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/api/CacheController.java#L229). At that release the enum is Notification.Type (https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/model/Notification.java#L42-L52), and at a later commit it is NotificationType (https://github.com/mastodon/mastodon-android/blob/24d8c5d9d012858e8928ab465b455ad52805a9ee/mastodon/src/main/java/org/joinmastodon/android/model/NotificationType.java#L9-L17). Both have the same first five positions: FOLLOW, FOLLOW_REQUEST, MENTION, REBLOG and FAVORITE. On those rows any other stored value, including 1 (FOLLOW_REQUEST), is shown blank in the interpretation. On pixel7a_a14 only stored values 0 and 2 occur. The enum position of a type can differ in an app version that was not checked. Type (As Stored) shows the number in the type column of the row's table as read, whether or not the interpretation covers it. The report stores it as text. The columns were mapped on the layout of app versionCode 93, where each row holds one notification with its account and, when it has one, its status. From a source change of 20 September 2024 (https://github.com/mastodon/mastodon-android/commit/26f7a75628917a0ba17d6af59db2bf05b5d6ba42), made while the version code in the source was 114, the app stores one row per group of notifications and keeps the accounts and statuses in tables of their own (https://github.com/mastodon/mastodon-android/blob/24d8c5d9d012858e8928ab465b455ad52805a9ee/mastodon/src/main/java/org/joinmastodon/android/api/CacheController.java#L306-L341). The first release that carries it was not checked. For those rows Notification Created Timestamp is latest_page_notification_at, which the Mastodon API documents as the time of the most recent notification of the group on the page the app fetched (https://github.com/mastodon/documentation/blob/53d3c565fdb952e45ff9bc2e811ca3493ab2104c/content/en/methods/grouped_notifications.md#L572-L574), so it is not the time of the first one. Notification From lists the accounts named in sample_account_ids, which the API describes as some of the accounts that most recently triggered the group (https://github.com/mastodon/documentation/blob/53d3c565fdb952e45ff9bc2e811ca3493ab2104c/content/en/methods/grouped_notifications.md#L579-L581), Notifications In Group is notifications_count, ID is the group key, and Notification Type Interpretation comes from the type name in the row (https://github.com/mastodon/mastodon-android/blob/24d8c5d9d012858e8928ab465b455ad52805a9ee/mastodon/src/main/java/org/joinmastodon/android/model/NotificationType.java#L8-L41); a type other than follow, mention, reblog and favourite is shown as that name. An account ID with no row in the accounts table is shown as the ID. This grouped layout was mapped from the app's source code and exercised on made-up databases only; no tested image holds it. Rows of notifications_mentions are added when their ID is not in notifications_all; that table was empty on both tested images. Text Content has its HTML tags removed. Each file ending in .db that the search returned is read once, even when it appears under several storage views. A rollback snapshot that is identical to its live copy is not read. A database with neither table is passed over. Source File names the database a row came from.",
        "paths": ('*/org.joinmastodon.android/databases/*.db*',),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "pixel7a_a14": "Android 14 | org.joinmastodon.android vc 93 | 6 rows",
            "hickman_a13": "Android 13 | org.joinmastodon.android | 0 rows",
        },
    },
    "get_mastodon_timeline": {
        "name": "Mastodon - Timeline",
        "description": "Parses Mastodon timeline",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-12-07",
        "last_update_date": "2026-11-26",
        "requirements": "BeautifulSoup",
        "category": "Social Media",
        "notes": "Each file ending in .db that the search returned is read once, even when it appears under several storage views. A rollback snapshot that is identical to its live copy is not read. A database without the home_timeline table is passed over. Source File names the database a row came from. Timestamp is the created_at of the row's status. Text Content and Boosted Content have their HTML tags removed. Attachment URL lists the media of the row's own status only. Media attached to a boosted post is not reported. No boost or attachment row was present on pixel7a_a14.",
        "paths": ('*/org.joinmastodon.android/databases/*.db*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "pixel7a_a14": "Android 14 | org.joinmastodon.android vc 93 | 2 rows",
        },
    },
    "get_mastodon_accounts": {
        "name": "Mastodon - Account Details",
        "description": "Accounts signed in to the Mastodon app, from accounts.json or accounts.db, with the token creation time and the times the app last updated the account info and the word filters",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Claude",
        "creation_date": "2022-12-07",
        "last_update_date": "2026-12-22",
        "requirements": "BeautifulSoup",
        "category": "Social Media",
        "notes": "From accounts.json, fields are read from the one-letter keys the app wrote at versionCode 93: a for the token, b for the account, c for the instance domain, e and l for two update times, and j for the push subscription. The letters follow the field order of AccountSession at release v2.5.0 (https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/api/session/AccountSession.java#L48-L59), and a later commit lists them as alternates of named keys (https://github.com/mastodon/mastodon-android/blob/24d8c5d9d012858e8928ab465b455ad52805a9ee/mastodon/src/main/java/org/joinmastodon/android/api/session/AccountSession.java#L63-L86). From version code 114 in the source (commit of 15 September 2024: https://github.com/mastodon/mastodon-android/commit/192c634755ad1c6fa5dfa93aca42a19460e05f70) the app keeps accounts in the accounts table of accounts.db. The app copies an existing accounts.json into that table and, when that succeeds, deletes the file (https://github.com/mastodon/mastodon-android/blob/24d8c5d9d012858e8928ab465b455ad52805a9ee/mastodon/src/main/java/org/joinmastodon/android/api/session/AccountSessionManager.java#L843-L861). From accounts.db the same fields come from the token, account_obj, info_last_updated, domain and push_subscription columns and from the updated value inside legacy_filters (https://github.com/mastodon/mastodon-android/blob/24d8c5d9d012858e8928ab465b455ad52805a9ee/mastodon/src/main/java/org/joinmastodon/android/api/session/AccountSession.java#L151-L177). Reading accounts.db was mapped from that source code and exercised on made-up databases only; no tested image holds the file. The domain is stored there in lower case. Account Created is the created_at of the account, which current servers give as a date at midnight, not the exact time (https://github.com/mastodon/documentation/blob/53d3c565fdb952e45ff9bc2e811ca3493ab2104c/content/en/entities/Account.md#L290-L296). The Alerts columns are the alerts of the push subscription. An accounts.json whose list is under the key a, which the app also accepts, is read too; both tested files use accounts. When one file is present under several storage views, a copy that differs is read too and a row the copies share is shown once. An accounts.json entry with none of the a, b, c, e, j and l keys gives a row with every column blank. Account (acct) is the acct field of the account. Bio has its HTML tags removed. Token Created is the created_at of the entry's token (key a), which the app documents as when the token was generated, in Unix time (https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/model/Token.java#L23-L26); it is read as Unix seconds and shown as UTC. Account Info Updated is key e, a millisecond time the app sets when it adds the account and each time it stores a fresh copy of the account info (https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/api/session/AccountSession.java#L80 and https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/api/session/AccountSessionManager.java#L293 and https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/api/session/AccountSessionManager.java#L418). Filters Updated is key l, a millisecond time the app sets when a refresh of the word filters succeeds (https://github.com/mastodon/mastodon-android/blob/1124bc48c253567a4b79a4fd0cab3a8a16f86bd8/mastodon/src/main/java/org/joinmastodon/android/api/session/AccountSessionManager.java#L311). A missing or zero value, or one that is not a number, is shown blank. The access token itself is in the entry and is not reported. On pixel7a_a14 the one entry holds all three times.",
        "paths": ('*/org.joinmastodon.android/files/accounts.json',
                  '*/org.joinmastodon.android/databases/accounts.db*'),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "pixel7a_a14": "Android 14 | org.joinmastodon.android vc 93 | 1 row",
            "hickman_a13": "Android 13 | org.joinmastodon.android | 1 row",
        },
    },
    "get_mastodon_instance": {
        "name": "Mastodon - Instance Details",
        "description": "Parses Mastodon instance details",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-12-07",
        "last_update_date": "2022-12-07",
        "requirements": "BeautifulSoup",
        "category": "Social Media",
        "notes": "",
        "paths": ('*/org.joinmastodon.android/files/instance*.json',),
        "output_types": "standard",
        "artifact_icon": "server",
        "sample_data": {
            "pixel7a_a14": "Android 14 | org.joinmastodon.android vc 93 | 1 row",
        },
    }
}

import datetime
import json
import os

from bs4 import BeautifulSoup

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import union_view_rows, unique_files


def _sec_to_utc(value):
    try:
        if value:
            return datetime.datetime.fromtimestamp(int(value), datetime.timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        pass
    return ''


def _ms_to_utc(value):
    try:
        if value:
            return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        pass
    return ''


def _iso_to_utc(value):
    if not value:
        return ''
    try:
        dt = datetime.datetime.fromisoformat(value.replace('Z', '+00:00'))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return dt.astimezone(datetime.timezone.utc)
    except (ValueError, TypeError):
        return value


def _strip_html(value):
    if not value:
        return value
    return BeautifulSoup(value, 'html.parser').get_text()


def _mastodon_dbs(context):
    """Every database file the search returned, one storage view of each."""
    return [f for f in unique_files(context) if f.lower().endswith('.db')]


def _query(source_path, sql):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except Exception as e:
        logfunc(f'Mastodon: {os.path.basename(source_path)}: {e}')
        rows = []
    db.close()
    return rows


def _query_all(context, table, sql):
    """Run sql on every database that holds table; return (rows, relative path) pairs and the files read."""
    results = []
    sources = []
    for source_path in _mastodon_dbs(context):
        if not _query(source_path, "select 1 from sqlite_master where type='table' and name='" + table + "'"):
            continue
        sources.append(source_path)
        relative = context.get_relative_path(source_path)
        for row in _query(source_path, sql):
            results.append((row, relative))
    return results, '\n'.join(sources)


@artifact_processor
def get_mastodon(context):
    rows, source_path = _query_all(context, 'recent_searches', '''
        select time,
        json_extract(recent_searches.json, '$.hashtag.name'),
        json_extract(recent_searches.json, '$.hashtag.url')
        from recent_searches where id like 'tag%'
    ''')
    data_list = [(_sec_to_utc(r[0]), r[1], r[2], src) for r, src in rows]
    data_headers = (('Timestamp', 'datetime'), 'Hashtag Name', 'Hashtag URL', 'Source File')
    return data_headers, data_list, source_path


@artifact_processor
def get_mastodon_account_searches(context):
    rows, source_path = _query_all(context, 'recent_searches', '''
        select time,
        json_extract(recent_searches.json, '$.account.username'),
        json_extract(recent_searches.json, '$.account.display_name'),
        json_extract(recent_searches.json, '$.account.url'),
        json_extract(recent_searches.json, '$.account.id')
        from recent_searches where id like 'acc%'
    ''')
    data_list = [(_sec_to_utc(r[0]), r[1], r[2], r[3], r[4], src) for r, src in rows]
    data_headers = (('Timestamp', 'datetime'), 'Username', 'Display Name', 'URL', 'ID', 'Source File')
    return data_headers, data_list, source_path


_TYPE_NAMES = {'follow': 'Follow', 'mention': 'Mention', 'reblog': 'Boost', 'favourite': 'Favorite'}
_TYPE_NUMBERS = {0: 'Follow', 2: 'Mention', 3: 'Boost', 4: 'Favorite'}


def _json_dict(text):
    try:
        value = json.loads(text)
    except (TypeError, ValueError):
        return {}
    return value if isinstance(value, dict) else {}


def _notification_rows(source_path, tables, suffix):
    """(id, type number, stored notification, accounts by id, status) of one notifications table."""
    if f'notifications_{suffix}' not in tables:
        return
    # App versions from September 2024 on keep a group per row and its accounts and posts in two more tables.
    accounts, statuses = ({row[0]: _json_dict(row[1]) for row in _query(source_path, f'select id, json from {table}')}
                          if table in tables else {}
                          for table in (f'notifications_accounts_{suffix}', f'notifications_statuses_{suffix}'))
    for row_id, number, text in _query(source_path, f'select id, type, json from notifications_{suffix}'):
        stored = _json_dict(text)
        yield row_id, number, stored, accounts, statuses.get(stored.get('status_id')) or stored.get('status') or {}


@artifact_processor
def get_mastodon_notifications(context):
    data_list = []
    sources = []
    for source_path in _mastodon_dbs(context):
        tables = {row[0] for row in _query(source_path, "select name from sqlite_master where type='table'")}
        if not tables & {'notifications_all', 'notifications_mentions'}:
            continue
        sources.append(source_path)
        relative = context.get_relative_path(source_path)
        in_all = set()
        for suffix in ('all', 'mentions'):
            for row_id, number, stored, accounts, status in _notification_rows(source_path, tables, suffix):
                if suffix == 'all':
                    in_all.add(row_id)
                elif row_id in in_all:
                    continue
                if 'sample_account_ids' in stored:
                    created = stored.get('latest_page_notification_at')
                    senders = ', '.join(accounts.get(account_id, {}).get('acct') or str(account_id)
                                        for account_id in stored['sample_account_ids'] or [])
                    kind = _TYPE_NAMES.get(stored.get('type'), stored.get('type'))
                else:
                    created = stored.get('created_at')
                    senders = (stored.get('account') or {}).get('acct')
                    kind = _TYPE_NUMBERS.get(number)
                data_list.append((
                    _iso_to_utc(created), _iso_to_utc(status.get('created_at')), senders,
                    kind, number, status.get('url'), _strip_html(status.get('content')), status.get('visibility'),
                    stored.get('notifications_count', ''), row_id, relative))
    data_headers = (('Notification Created Timestamp', 'datetime'), ('Status Created Timestamp', 'datetime'), 'Notification From', 'Notification Type Interpretation', 'Type (As Stored)', 'Reference URL', 'Text Content', 'Visibility', 'Notifications In Group', 'ID', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_mastodon_timeline(context):
    rows, source_path = _query_all(context, 'home_timeline', '''
        select
        json_extract(home_timeline.json, '$.created_at'),
        json_extract(home_timeline.json, '$.account.acct'),
        json_extract(home_timeline.json, '$.application.name'),
        json_extract(home_timeline.json, '$.content'),
        json_extract(home_timeline.json, '$.url'),
        json_extract(home_timeline.json, '$.reblog.account.acct'),
        json_extract(home_timeline.json, '$.reblog.content'),
        json_extract(home_timeline.json, '$.reblog.url'),
        json_extract(home_timeline.json, '$.replies_count'),
        json_extract(home_timeline.json, '$.reblogs_count'),
        json_extract(home_timeline.json, '$.favourites_count'),
        json_extract(home_timeline.json, '$.visibility'),
        id, json
        from home_timeline
    ''')
    data_list = []
    for r, src in rows:
        attachments = ''
        try:
            attachments = '\n'.join(x.get('url', '') for x in json.loads(r[13]).get('media_attachments', []))
        except (ValueError, TypeError):
            pass
        data_list.append((_iso_to_utc(r[0]), r[1], r[2], _strip_html(r[3]), attachments, r[4], r[5],
                          _strip_html(r[6]), r[7], r[8], r[9], r[10], r[11], r[12], src))
    data_headers = (('Timestamp', 'datetime'), 'Account Name', 'App Name', 'Text Content', 'Attachment URL', 'URL', 'Boosted Account Name', 'Boosted Content', 'Boosted URL', 'Replies Count', 'Boosted Count', 'Favorites Count', 'Visibility', 'ID', 'Source File')
    return data_headers, data_list, source_path


def _account_sessions(context):
    """(file, token, account, info updated, filters updated, domain, push alerts) of each signed-in account."""
    for path in unique_files(context, keep_differing_views=True):
        path = str(path)
        name = os.path.basename(path).lower()
        if name == 'accounts.json':
            with open(path, encoding='utf-8') as f:
                data = json.loads(f.read())
            for x in data.get('a') or data.get('accounts') or []:
                yield (path, x.get('a'), x.get('b'), x.get('e'), x.get('l'), x.get('c', ''),
                       (x.get('j') or {}).get('alerts'))
        elif name == 'accounts.db':
            for row in _query(path, 'select token, account_obj, info_last_updated, legacy_filters, domain, '
                                    'push_subscription from accounts'):
                yield (path, _json_dict(row[0]), _json_dict(row[1]), row[2], _json_dict(row[3]).get('updated'),
                       row[4], _json_dict(row[5]).get('alerts'))


@artifact_processor
def get_mastodon_accounts(context):
    rows_by_file = {}
    for path, token, account, info_updated, filters_updated, domain, alerts in _account_sessions(context):
        token, b, alerts = (value if isinstance(value, dict) else {} for value in (token, account, alerts))
        rows_by_file.setdefault(path, []).append((
            _sec_to_utc(token.get('created_at')), _ms_to_utc(info_updated), _ms_to_utc(filters_updated),
            _iso_to_utc(b.get('created_at', '')), b.get('acct', ''), b.get('username', ''), b.get('display_name', ''),
            b.get('url', ''), b.get('id', ''), b.get('followers_count', ''), b.get('following_count', ''),
            _strip_html(b.get('note', '')), b.get('avatar', ''), domain,
            str(alerts.get('favourite', '')).title(), str(alerts.get('follow', '')).title(),
            str(alerts.get('mention', '')).title(), str(alerts.get('poll', '')).title(), str(alerts.get('reblog', '')).title(),
            str(b.get('bot', '')).title(), str(b.get('discoverable', '')).title(),
            str(b.get('locked', '')).title(), str(b.get('suspended', '')).title()))

    data_headers = (('Token Created', 'datetime'), ('Account Info Updated', 'datetime'), ('Filters Updated', 'datetime'),
                    ('Account Created', 'datetime'), 'Account (acct)', 'User Name', 'Display Name', 'URL', 'ID', 'Followers Count', 'Following Count', 'Bio', 'Avatar URL', 'Instance Domain', 'Favorite Alerts', 'Follow Alerts', 'Mention Alerts', 'Poll Alerts', 'Boost Alerts', 'Is Bot', 'Is Discoverable', 'Is Locked', 'Is Suspended')
    return data_headers, union_view_rows(context, list(rows_by_file.items())), '\n'.join(rows_by_file)


@artifact_processor
def get_mastodon_instance(context):
    files_found = context.get_files_found()
    source_path = ''
    data_list = []
    for file_found in files_found:
        file_found = str(file_found)
        if not (file_found.lower().endswith('.json') and os.path.basename(file_found).lower().startswith('instance')):
            continue
        source_path = file_found
        with open(file_found, encoding='utf-8') as f:
            data = json.loads(f.read())
        instance = data.get('instance', {})
        stats = instance.get('stats', {})
        data_list.append((
            _ms_to_utc(data.get('last_updated', '')), instance.get('uri', ''), instance.get('title', ''),
            instance.get('description', ''), instance.get('version', ''), stats.get('user_count', ''),
            stats.get('status_count', ''), str(instance.get('invites_enabled', '')).title(),
            str(instance.get('registrations', '')).title(), instance.get('email', ''),
            instance.get('contact_account', {}).get('url', ''), instance.get('thumbnail', '')))

    data_headers = (('Last Updated Timestamp', 'datetime'), 'URI', 'Title', 'Description', 'Version', 'User Count', 'Status Count', 'Invites Enable', 'Registrations Enabled', 'Admin Contact Email', 'Owner', 'Thumbnail')
    return data_headers, data_list, source_path
