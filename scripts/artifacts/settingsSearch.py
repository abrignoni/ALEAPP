__artifacts_v2__ = {
    "get_settingsSearch": {
        "name": "Android Settings Search",
        "description": "Saved queries from the Android Settings search_index.db, with the data_key column where the "
                       "table has one and the titles and packages that the search index lists for that key.",
        "author": "segumarc, @deagler4n6, Claude",
        "creation_date": "2026-08-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Every search_index.db found is read once per Android user, and Android User names the "
                 "user whose app folder holds it. Taking the first match instead returned no rows on a "
                 "One UI 8 (Android 16) extraction whose Secure Folder user's copy sorted first and held "
                 "no saved queries while the owner's copy held five."
                 " On four Android 16 extractions that are not in sample_data the owner's copy held five saved queries and a Secure Folder user's copy, present on three, held none; Android User held one value (0) on every row of each. On the corpus images in sample_data that hold a second Android user's database, the row count equals the sum of the rows in each user's table, counted without ALEAPP."
                 " Data Key is the saved_queries data_key column as stored. It was present in the com.google.android.settings.intelligence databases of the images below (Android 13, 14, 16 and 17) and absent from their com.android.settings.intelligence databases. On a table without it Data Key and Title and Package are empty."
                 " Title and Package is not stored in saved_queries. Where the table has data_key and prefs_index is an FTS4 table, it is looked up in prefs_index_content, the text table of that index, by matching data_key to data_key_reference, and gives the data_title and package of the matching index row as 'title [package]'. It shows the index as it was at extraction and is empty when no index row matches. When several index rows match, each distinct pair is listed, separated by ' | ', and saved_queries does not record which of them was tapped: one of the three rows on hc_pixel8pro_a16 matched two index rows with different titles and packages."
                 " In the decompiled code of com.google.android.settings.intelligence versionCode 1000318641 (database version 135) the only insert into saved_queries runs from the search result tap handler: it stores the tapped result's data_key_reference as data_key and the clock time as timestamp, after deleting any row with the same data_key, so a row would hold the latest query and time for that key. This is read from code; the code of the builds on the images below was not read."
                 " On known data from a private sample, a Pixel on Android 17 with that build, four search result taps were made after the history was cleared, the first and last opening the same setting: the table then held three rows, the row for that setting carried the last tap's query and a timestamp in the same minute as the last tap's screenshot, and the rows' order matched the Recent search results list. The query held the text as typed at the tap, a partial word in one case. One of the three keys matched no prefs_index_content row, so its Title and Package was empty, although the app showed a title for it.",
        "paths": (
            "*/com.android.settings.intelligence/databases/search_index.db*",
            "*/com.google.android.settings.intelligence/databases/search_index.db*",
        ),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "cookbook_a11": "Android 11 | com.android.settings.intelligence | 3 rows",
            "samsungs20_a13": "Android 13 | com.android.settings.intelligence | 2 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.settings.intelligence | 4 rows",
            "russell_a14": "Android 14 | com.google.android.settings.intelligence | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.settings.intelligence | 3 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.settings.intelligence | 1 row",
        },
    }
}

import re
import sqlite3

from scripts.artifacts.storagePathViews import user_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc, open_sqlite_db_readonly

# prefs_index is an FTS4 table, whose text is kept in prefs_index_content as columns named
# c<position><column name>. The position is looked up, not assumed, because it moves when a
# build adds or drops an index column.
CONTENT_COLUMN = re.compile(r'^c\d+(data_title|package|data_key_reference)$')


def _table_columns(db, table):
    return [row[1] for row in db.execute(f"PRAGMA table_info('{table}')")]


def _build_query(path):
    """The saved_queries query for this database's schema, or None when it cannot be read."""
    db = open_sqlite_db_readonly(path)
    if db is None:
        return None
    try:
        saved_columns = {name.lower() for name in _table_columns(db, 'saved_queries')}
        index_columns = {}
        for name in _table_columns(db, 'prefs_index_content'):
            match = CONTENT_COLUMN.match(name)
            if match:
                index_columns[match.group(1)] = name
    except sqlite3.Error as ex:
        logfunc(f'Error reading the schema of {path}: {ex}')
        return None
    finally:
        db.close()
    if not saved_columns:
        return None

    if 'data_key' not in saved_columns:
        return """
            SELECT datetime(timestamp / 1000, 'unixepoch'), query, NULL, NULL
            FROM saved_queries
            ORDER BY timestamp ASC
        """
    if len(index_columns) < 3:
        return """
            SELECT datetime(timestamp / 1000, 'unixepoch'), query, data_key, NULL
            FROM saved_queries
            ORDER BY timestamp ASC
        """
    key_column = index_columns['data_key_reference']
    package_column = index_columns['package']
    title_column = index_columns['data_title']
    # One row per saved query. A key can match several index rows, so each title stays with its
    # own package: two separate lists would lose which title belongs to which package.
    return f"""
        SELECT
            datetime(saved_queries.timestamp / 1000, 'unixepoch'),
            saved_queries.query,
            saved_queries.data_key,
            (SELECT group_concat(pair, ' | ') FROM (
                SELECT DISTINCT ifnull(prefs_index_content."{title_column}", '') || ' ['
                    || ifnull(prefs_index_content."{package_column}", '') || ']' AS pair
                FROM prefs_index_content
                WHERE prefs_index_content."{key_column}" = saved_queries.data_key
                ORDER BY pair))
        FROM saved_queries
        ORDER BY saved_queries.timestamp ASC
    """


@artifact_processor
def get_settingsSearch(context):
    data_list = []
    sources = []
    for source_path, user in user_files(context, "search_index.db"):
        sources.append(source_path)
        query = _build_query(source_path)
        if query is None:
            continue
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((record[0], record[1], record[2], record[3], user))

    data_headers = (
        ("Timestamp", "datetime"),
        "Query",
        "Data Key",
        "Title and Package (prefs_index)",
        "Android User",
    )

    return data_headers, data_list, '\n'.join(sources)
