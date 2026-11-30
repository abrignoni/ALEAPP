__artifacts_v2__ = {
    "samsungFinderSearchHistory": {
        "name": "Samsung Finder - History Words",
        "description": "Rows of the history_word_data table in the Indexing.db of Samsung "
                       "Finder (com.samsung.android.app.galaxyfinder): one row per stored "
                       "history word, with the time stored for it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-30",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "The table (_id, word, time) is created by the app's open helper for "
                 "Indexing.db (log tag IndexDbOpenHelper) and is written through its "
                 "IndexProvider history path, read in Finder 10.1.13.5 from s20fe_a13; the "
                 "Finder builds on galaxys10_a10 (9.5.28) and sharon_a13 (10.0.34.0) carry "
                 "the same CREATE TABLE text and the same history strings. When a word is "
                 "added, the provider looks for a row holding the same word, compared with "
                 "SQLite NOCASE (ASCII letters only). If one exists it rewrites that row's "
                 "word and time, otherwise it inserts a row, so a word added this way has one "
                 "row, and its time is the one written by the most recent add, not the first. "
                 "The time is System.currentTimeMillis() unless the caller passes one. Last "
                 "Added is that value read as Unix milliseconds and shown in UTC to the "
                 "second (13 digits on every row of the images read). The app adds words "
                 "through its history model (log tag HistoryModelImpl, message "
                 "requestAddHistoryItem), which trims the text. In Finder 10.1.13.5 it is "
                 "called from two places: the search screen's model, with its current query, "
                 "when the screen enters one of its states, and the action model, with a "
                 "value of the item being opened. Which user actions those correspond to was "
                 "not traced. The app's interface code can also remove one word or every "
                 "word, so a word missing here is not evidence it was never searched. The "
                 "app's own history query returns at most 9 rows, newest first, and no "
                 "pruning of the table was found, so the table can hold more words than the "
                 "app shows (not exercised: the most on an image read was 8). Word is "
                 "reported as stored. When the app creates Indexing.db and a History.db "
                 "exists in its databases folder, it copies that file's history table "
                 "(keyword, date_added) into this table and deletes History.db; the unit of "
                 "date_added was not established, and none of the seven images held a "
                 "History.db under the Finder package. No reference to Indexing.db or "
                 "history_word_data was found in the decompiled Finder 11.1.00.0 from "
                 "sharon_a14, and its manifest declares no index provider. Its 6 rows end on "
                 "2023-09-10, the same date as the database's -wal in the extraction, which "
                 "was made in 2024, so these rows may have been written by an earlier build. "
                 "Not read: raw_data, indexed_data, prediction and prediction_info in the "
                 "same file (0 rows on the six images read), suggestion.db (tables suggestion "
                 "and request_time; written by more than one caller, not mapped), "
                 "Application.db (alias_info held 867 rows on each of five of the six "
                 "images; launch_app_info, whose writer's caller was not traced), "
                 "analogy.db (alias_word, 3,402 rows on each of five images; not mapped), "
                 "packages.db (providers and searchable; not mapped), recent_tags.db "
                 "(galaxys10_a10 only, 0 rows) and suggestion_apps.db (installed_app and "
                 "hidden_app; not mapped). A database that cannot be read is named in the "
                 "log and as a source and gives no rows; the other copies are still read. "
                 "Rows of two copies are compared on the stored time before it is cut to "
                 "the second. Android "
                 "User is the user whose storage holds the database (0 under data/data); "
                 "Android User held 0 on every row of the five images with rows. When "
                 "an extraction holds differing copies of user 0's database under data/data "
                 "and data/user/0, both are read and a row they share is listed once. No "
                 "image read has two copies; a unit test covers the case. No column says "
                 "which copy a row came from.",
        "paths": ('*/com.samsung.android.app.galaxyfinder/databases/Indexing.db*',),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "cookbook_a11": "Android 11 | 8 rows",
            "galaxys10_a10": "Android 10 | 6 rows",
            "s20fe_a13": "Android 13 | Finder 10.1.13.5 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows (no Finder Indexing.db)",
            "samsungs20_a13": "Android 13 | 0 rows (history_word_data empty)",
            "sharon_a13": "Android 13 | 1 row",
            "sharon_a14": "Android 14 | Finder 11.1.00.0 | 6 rows",
        },
    },
}

import sqlite3
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc

_UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _searched(value):
    '''time is Unix milliseconds (System.currentTimeMillis in the app); whole seconds, UTC.'''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return _UNIX_EPOCH + timedelta(seconds=value // 1000)
    except OverflowError:
        return ''


@artifact_processor
def samsungFinderSearchHistory(context):
    file_rows = []
    source_paths = []
    for file_found, user in user_files(context, 'Indexing.db', keep_differing_views=True):
        source_paths.append(file_found)
        try:
            # Raw time values, so copies that differ only below the second stay apart.
            rows = [(row[0], row[1], user) for row in get_sqlite_db_records(file_found, '''
                SELECT time, word
                FROM history_word_data
                ORDER BY time DESC
            ''')]
        except sqlite3.DatabaseError as ex:
            logfunc(f'Samsung Finder - History Words: {file_found} not read ({ex})')
            rows = []
        file_rows.append((file_found, rows))
    data_list = [(_searched(row[0]),) + tuple(row[1:])
                 for row in union_view_rows(context, file_rows)]

    data_headers = (('Last Added', 'datetime'), 'Word', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)
