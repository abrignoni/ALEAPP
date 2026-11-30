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
                 "Application.db (launch_app_info is read by Samsung Finder - App "
                 "Launches; alias_info held 867 rows on each of five of the six images, "
                 "not mapped), "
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
    "samsungFinderAppLaunches": {
        "name": "Samsung Finder - App Launches",
        "description": "Rows of the launch_app_info table in the Application.db of Samsung "
                       "Finder (com.samsung.android.app.galaxyfinder): app launches Finder "
                       "recorded, with the stored launch time. A row shows Finder started "
                       "to open the app, not that the app ran.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-11-30",
        "last_update_date": "2026-11-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Writer read in Finder 10.1.13.5 from s20fe_a13. The search screen's model (log "
                 "message insertSuggestedAppInfo) adds a row through the app's applications "
                 "provider in two cases. The first is when an app item is opened: an action of "
                 "type LAUNCH_APP that carries no intent, once the app's launch intent resolves "
                 "to an activity. The items that build this action include the suggested apps "
                 "Finder shows before a query is typed, so a row does not show that a search was "
                 "made. The second is when one of the task items Finder shows for an app is "
                 "opened, in which case the row names that app. The row is written before the "
                 "launch is started, so it shows that Finder started to open the app, not that "
                 "the app ran. The provider is exported under a permission with protection level "
                 "signatureOrSystem; whether any other app writes through it was not checked. In "
                 "10.1.13.5 every call inserts a new row. The provider refuses delete and update, "
                 "and the only code found that removes rows is Room's clear-all and the drop of "
                 "every table when the database is opened from schema version 1, 2 or 3 or from a "
                 "newer version. In Finder 9.5.28 (galaxys10_a10, whose table has the older "
                 "CREATE TABLE text with launch_time LONG) the provider instead updates the row "
                 "holding the same package, class and user, so a row that version wrote is the "
                 "only one for its package, class and user, and its time is the one sent by the "
                 "latest call. When 10.1.13.5 opens a schema version 5 database it renames the "
                 "table, creates the new one and copies the rows across; if the copy fails the "
                 "old rows are dropped. The Finder builds on the other images were not read. "
                 "Launch Time is launch_time: Finder's own caller sends "
                 "System.currentTimeMillis() (read in 10.1.13.5 and 9.5.28), and the provider "
                 "stores the value the caller sends. It is read as Unix milliseconds and shown in "
                 "UTC to the second (13 digits on every row of the images read). App Name is the "
                 "name the same file's package_list table holds for the same package, class and "
                 "user. The provider builds that list from the launcher's activities for each "
                 "user profile, and stores the activity class name there when the launcher label "
                 "is empty, so the name is what that list held in the extraction, not necessarily "
                 "the label at the launch, and it is blank when the app is not in the list. Some "
                 "package_list keys held two rows on cookbook_a11 and galaxys10_a10, and each "
                 "pair held the same name; differing names would be joined with ' | '. Package "
                 "and Activity Class are reported as stored. App User ID is the user value stored "
                 "with the row, the Android user id of the opened item, and held 0 on every row "
                 "of the images read. Android User is the user whose storage holds the database "
                 "(0 under data/data), and is blank when the path does not show a user's storage "
                 "(an app folder directly under data/); it held 0 on every row of the images "
                 "named in sample_data. No reference to Application.db or launch_app_info was found in the "
                 "decompiled Finder 11.1.00.0 from sharon_a14, and its manifest declares no "
                 "applications provider. The 4 rows on sharon_a14 end on 2023-09-01, so they may "
                 "have been written by an earlier build. A database that cannot be read is named "
                 "in the log and gives no rows, and the other copies are still read; when only "
                 "package_list cannot be read, App Name is blank. When an extraction holds "
                 "differing copies of user 0's database under data/data and data/user/0, both "
                 "are read and a row they share is listed once, compared without App Name and "
                 "shown with the name from the first copy read; no image read has two copies, "
                 "and unit tests cover these cases.",
        "paths": ('*/com.samsung.android.app.galaxyfinder/databases/Application.db*',),
        "output_types": "standard",
        "artifact_icon": "layout-grid",
        "sample_data": {
            "cookbook_a11": "Android 11 | 21 rows",
            "galaxys10_a10": "Android 10 | Finder 9.5.28 | 4 rows",
            "s20fe_a13": "Android 13 | Finder 10.1.13.5 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows (no Finder Application.db)",
            "samsungs20_a13": "Android 13 | 0 rows (launch_app_info empty)",
            "sharon_a13": "Android 13 | 1 row",
            "sharon_a14": "Android 14 | Finder 11.1.00.0 | 4 rows",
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


def _names(file_found):
    '''{(package, class, user): ' | '.join(distinct names)} from package_list.

    name uses the LOCALIZED collation Android defines, so it is never compared in SQL.
    '''
    names = {}
    try:
        records = list(get_sqlite_db_records(file_found, '''
            SELECT package, class, user, name FROM package_list ORDER BY _id
        '''))
    except sqlite3.DatabaseError as ex:
        logfunc(f'Samsung Finder - App Launches: package_list in {file_found} '
                f'not read ({ex})')
        return {}
    for package, class_name, user, name in records:
        listed = names.setdefault((package, class_name, user), [])
        if name and name not in listed:
            listed.append(name)
    return {key: ' | '.join(value) for key, value in names.items()}


@artifact_processor
def samsungFinderAppLaunches(context):
    file_rows = []
    source_paths = []
    for file_found, user in user_files(context, 'Application.db', keep_differing_views=True):
        source_paths.append(file_found)
        try:
            records = list(get_sqlite_db_records(file_found, '''
                SELECT launch_time, package, class, user
                FROM launch_app_info
                ORDER BY launch_time DESC
            '''))
        except sqlite3.DatabaseError as ex:
            logfunc(f'Samsung Finder - App Launches: {file_found} not read ({ex})')
            records = []
        names = _names(file_found) if records else {}
        rows = [(row[0], names.get((row[1], row[2], row[3]), ''), row[1], row[2],
                 '' if row[3] is None else row[3], user) for row in records]
        file_rows.append((file_found, rows))
    # App Name is looked up per copy, so it is left out when copies are compared.
    data_list = [(_searched(row[0]),) + tuple(row[1:])
                 for row in union_view_rows(context, file_rows, ignore=(1,))]
    data_list.sort(key=lambda row: row[0] or _UNIX_EPOCH, reverse=True)

    data_headers = (('Launch Time', 'datetime'), 'App Name', 'Package', 'Activity Class',
                    'App User ID', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)
