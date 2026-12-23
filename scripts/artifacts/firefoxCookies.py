__artifacts_v2__ = {
    "get_firefoxCookies": {
        "name": "Firefox - Cookies",
        "description": "Firefox cookies (host, name, value, path, the site they were set under, and created, last accessed and expiration times) from cookies.sqlite.",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Mozilla converted moz_cookies.expiry from seconds to milliseconds in cookies schema 16, shipped with Firefox 142 (COOKIES_SCHEMA_VERSION is 15 in CookiePersistentStorage.cpp at tag FIREFOX_141_0_RELEASE and 16 at FIREFOX_142_0_RELEASE), so the expiry is divided by 1000 when the database reports schema version 16 or later in PRAGMA user_version. When that version cannot be read or is 0, the expiry falls back to a magnitude test: a value above 100000000000 is read as milliseconds, because an expiry expressed in seconds is around 1e9 to 2e9 while the same date in milliseconds is around 1e12 to 2e12. The lastAccessed and creationTime columns are decoded as microseconds. The cited file's older migration filled creationTime with each row's id when it added the column, so a row carried forward from that schema may not hold a time there. Reference: Mozilla, 'CookiePersistentStorage.cpp schema 15->16 migration (expiry converted to milliseconds)', https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/netwerk/cookie/CookiePersistentStorage.cpp Top-Level Site is the site of the page the cookie was kept for, when Firefox keeps the cookie apart for each site: it is the partitionKey in originAttributes, stored as scheme, base domain and, when present, port (https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/caps/OriginAttributes.h#L175-L176); the port is not shown. When there is no partitionKey, the firstPartyDomain in the same column is shown if there is one; no row of the images in sample_data has one, and which browsers write it was not sourced. Blank means the cookie row holds neither. Browser is the app's package name, so Tor Browser and other browsers built on Firefox for Android are listed too. The databases of every Android user are read, and a row that several copies of one database share is listed once. On the images in sample_data every row came from org.mozilla.firefox and Android user 0.",
        "paths": ('*/files/mozilla/*/cookies.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "emu_a15_oss_v5": "Android 15 | 4 rows",
            "emu_a15_oss_v6": "Android 15 | 4 rows",
            "emu_a15_oss_v7": "Android 15 | 4 rows",
            "emu_a15_oss_v9": "Android 15 | 4 rows",
            "hickman_a13": "Android 13 | 101 rows",
            "pixel3_a11": "Android 11 | 142 rows",
            "pixel3_a12": "Android 12 | 36 rows",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 95 rows",
        },
    }
}

import sqlite3
from contextlib import closing
from urllib.parse import parse_qs

from scripts.artifacts.firefox import gecko_rows
from scripts.ilapfuncs import artifact_processor, convert_human_ts_to_utc, open_sqlite_db_readonly

# Cookies schema 16 (Firefox 142) rewrote expiry from seconds to milliseconds
EXPIRY_IN_MS_SCHEMA = 16
# Above this, a value cannot be an expiry in seconds, so it is one in milliseconds
EXPIRY_IN_MS_THRESHOLD = 100000000000


def _cookies_schema_version(cursor):
    '''Cookies schema version from PRAGMA user_version, or None when unreadable.'''
    try:
        row = cursor.execute('PRAGMA user_version').fetchone()
        return int(row[0]) if row and row[0] else None
    except (sqlite3.Error, TypeError, ValueError):
        return None


def _expiry_in_seconds(schema_version):
    '''SQL expression turning the expiry column into seconds for this schema.'''
    if schema_version is None:
        # Version unavailable, so fall back to the magnitude of each stored value
        return f'CASE WHEN expiry > {EXPIRY_IN_MS_THRESHOLD} THEN expiry/1000 ELSE expiry END'
    if schema_version >= EXPIRY_IN_MS_SCHEMA:
        return 'expiry/1000'
    return 'expiry'


def _query(path):
    db = open_sqlite_db_readonly(path)
    if db is None:
        version = None
    else:
        with closing(db):
            version = _cookies_schema_version(db.cursor())
    return f'''
        SELECT
        datetime(NULLIF(lastAccessed,0)/1000000,'unixepoch') AS LastAccessedDate,
        datetime(NULLIF(creationTime,0)/1000000,'unixepoch') AS CreationDate,
        host,
        name,
        value,
        datetime({_expiry_in_seconds(version)},'unixepoch') AS ExpirationDate,
        path,
        originAttributes
        FROM moz_cookies
        ORDER BY LastAccessedDate ASC, moz_cookies.id'''


def _top_level_site(attributes):
    """The site of the page the cookie was set under, from originAttributes, or ''."""
    stored = parse_qs(str(attributes or '').lstrip('^'))
    key = stored.get('partitionKey', [''])[0]
    if key.startswith('(') and key.endswith(')'):
        scheme, _, host = key[1:-1].partition(',')
        return f'{scheme}://{host.split(",")[0]}'
    return key or stored.get('firstPartyDomain', [''])[0]


@artifact_processor
def get_firefoxCookies(context):
    rows, sources = gecko_rows(context, 'cookies.sqlite', _query)
    data_list = [(convert_human_ts_to_utc(r[0]), convert_human_ts_to_utc(r[1]), convert_human_ts_to_utc(r[5]),
                  *r[2:5], r[6], _top_level_site(r[7]), *r[8:]) for r in rows]

    data_headers = (
        ('Last Accessed Timestamp', 'datetime'),
        ('Created Timestamp', 'datetime'),
        ('Expiration Timestamp', 'datetime'),
        'Host',
        'Name',
        'Value',
        'Path',
        'Top-Level Site',
        'Browser',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
