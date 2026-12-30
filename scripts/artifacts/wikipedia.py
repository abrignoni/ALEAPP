__artifacts_v2__ = {
    "wikipedia_reading_history": {
        "name": "Wikipedia - Reading History",
        "description": "Parses the article reading history recorded by the Wikipedia Android client.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per article visit in the HistoryEntry table of databases/wikipedia.db, "
                 "joined to the PageImage table for the same article. Each row records that the client "
                 "opened an article, with the Timestamp stored for that visit, the article title, "
                 "the language edition and the site it was read from. The stored display title "
                 "carries HTML markup, which is stripped here to leave the plain title; the "
                 "Article column keeps the underlying page title as stored. Timestamp is Unix "
                 "milliseconds and was UTC on the tested device (15:58 UTC matched the device's "
                 "11:58 local clock), so it is reported as UTC. Source is how the article was "
                 "reached, decoded from the app's own constants, for example 1 a search, 2 an "
                 "internal link, 3 an external link, 8 the main page, 9 the places map "
                 "(app/src/main/java/org/wikipedia/history/HistoryEntry.kt at "
                 "wikimedia/apps-android-wikipedia 07777215); any other value is reported as "
                 "stored. Time Spent, the article Description and the article's Latitude and "
                 "Longitude come from PageImage, which holds one row per article (primary key "
                 "lang, namespace, apiTitle; "
                 "app/src/main/java/org/wikipedia/pageimages/db/PageImage.kt at 07777215), so "
                 "every visit row of the same article shows the same values. What period Time "
                 "Spent covers is not established here. Latitude and Longitude are left blank "
                 "when both are 0. 0 is the columns' default, and the app also stores it when it has no "
                 "coordinates for the article (https://github.com/wikimedia/apps-android-wikipedia/blob/605cf785dcf36a1f429582e40fc72d99e2f35376/app/src/main/java/org/wikipedia/pageimages/db/PageImage.kt#L14-L27 and "
                 "https://github.com/wikimedia/apps-android-wikipedia/blob/605cf785dcf36a1f429582e40fc72d99e2f35376/app/src/main/java/org/wikipedia/pageimages/db/PageImageDao.kt#L39-L53). "
                 "A blank does not show that the article has no coordinates. "
                 "Namespace is the namespace column, reported as stored. The database runs in WAL "
                 "mode and on the tested device held every row in the -wal sidecar with an empty "
                 "main file, so the sidecar is in the paths and is required. Whether the history "
                 "is tied to a signed in account is not established here; the rows are reported "
                 "as a record of articles the client opened on this "
                 "device.",
        "paths": ('*/org.wikipedia*/databases/wikipedia.db*',),
        "output_types": "standard",
        "artifact_icon": "book",
        "sample_data": {
            "emu_a15_oss_v1": "Android 15 | org.wikipedia.alpha vc 50603 | 1 rows",
        },
    },
    "wikipedia_search_history": {
        "name": "Wikipedia - Search History",
        "description": "Parses the recent search queries recorded by the Wikipedia Android client.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-30",
        "last_update_date": "2026-08-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per query in the RecentSearch table of databases/wikipedia.db. Each row is a "
                 "term entered into the app's search, with the Timestamp stored on that row, Unix "
                 "milliseconds reported as UTC. The app declares the term as the table's primary "
                 "key and inserts with replace on conflict "
                 "(app/src/main/java/org/wikipedia/search/db/RecentSearch.kt and "
                 "RecentSearchDao.kt at wikimedia/apps-android-wikipedia 07777215), so the table "
                 "holds one row per distinct term and a repeated term replaces the earlier row. "
                 "This was read from the source and not exercised on a device. The data "
                 "lives in "
                 "the wikipedia.db WAL sidecar on the tested device, which is why it is in the paths.",
        "paths": ('*/org.wikipedia*/databases/wikipedia.db*',),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "emu_a15_oss_v1": "Android 15 | org.wikipedia.alpha vc 50603 | 1 rows",
        },
    }
}

import re

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import get_sqlite_db_records

# app/src/main/java/org/wikipedia/history/HistoryEntry.kt at wikimedia/apps-android-wikipedia 07777215.
HISTORY_SOURCES = {
    1: 'Search', 2: 'Internal link', 3: 'External link', 4: 'History',
    6: 'Language link', 7: 'Random', 8: 'Main page', 9: 'Places', 10: 'Disambiguation',
    11: 'Reading list', 13: 'Feed - because you read', 14: 'Feed - most read',
    15: 'Feed - featured', 16: 'News', 17: 'Feed - main page', 18: 'Feed - random',
    19: 'Gallery', 20: 'Shortcut - random', 21: 'Shortcut - continue reading',
    22: 'Feed - most read activity', 23: 'On this day card', 24: 'On this day activity',
    25: 'Notification',
}

DB_SUFFIX = 'databases/wikipedia.db'
_TAG = re.compile(r'<[^>]+>')


def _db_files(context):
    return [str(f).replace('\\', '/') for f in unique_files(context)
            if str(f).replace('\\', '/').endswith(DB_SUFFIX)]


def _ms(value):
    if not value:
        return ''
    try:
        return convert_unix_ts_to_utc(int(value) // 1000)
    except (TypeError, ValueError):
        return ''


def _strip(markup):
    if not markup:
        return ''
    return _TAG.sub('', markup).strip()


def _source(value):
    if value in HISTORY_SOURCES:
        return HISTORY_SOURCES[value]
    return f'{value} (as stored)'


@artifact_processor
def wikipedia_reading_history(context):
    query = '''SELECT h.timestamp, h.displayTitle, h.apiTitle, h.lang, h.authority,
                      h.source, h.namespace, p.timeSpentSec, p.description,
                      p.geoLat, p.geoLon, p.imageName
               FROM HistoryEntry h
               LEFT JOIN PageImage p
                 ON p.lang = h.lang AND p.namespace = h.namespace AND p.apiTitle = h.apiTitle
               ORDER BY h.timestamp DESC'''
    data_list = []
    sources = []
    for db_path in _db_files(context):
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        for r in records:
            place = r[9:11] if r[9] or r[10] else ('', '')
            data_list.append((
                _ms(r[0]), _strip(r[1]), r[2] or '', r[3] or '', r[4] or '',
                _source(r[5]), r[6] or '', r[7], r[8] or '', *place, r[11] or '',
                context.get_relative_path(db_path),
            ))
        if db_path not in sources:
            sources.append(db_path)

    data_headers = (
        ('Timestamp', 'datetime'), 'Title', 'Article', 'Language', 'Site', 'Source',
        'Namespace', 'Time Spent (seconds)', 'Description', 'Latitude', 'Longitude',
        'Thumbnail URL', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def wikipedia_search_history(context):
    query = 'SELECT timestamp, text FROM RecentSearch ORDER BY timestamp DESC'
    data_list = []
    sources = []
    for db_path in _db_files(context):
        records = get_sqlite_db_records(db_path, query)
        if not records:
            continue
        for r in records:
            data_list.append((_ms(r[0]), r[1] or '', context.get_relative_path(db_path)))
        if db_path not in sources:
            sources.append(db_path)

    data_headers = (('Timestamp', 'datetime'), 'Search', 'Source File')
    return data_headers, data_list, '\n'.join(sources)
