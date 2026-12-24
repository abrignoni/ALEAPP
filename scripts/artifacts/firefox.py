__artifacts_v2__ = {
    "get_firefox_history": {
        "name": "Firefox - Web History",
        "description": "Firefox places.sqlite web history",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Times are milliseconds since the Unix epoch, shown in UTC (Timestamp, "
                 "https://github.com/mozilla/application-services/blob/71d8b70bf62e6911d9d439a559aab56d8bef38b9/components/support/types/src/lib.rs#L16-L43). "
                 "Android User is the user whose app data holds the database, read from its path. "
                 "This artifact is not limited to org.mozilla.firefox: the path pattern is "
                 "anchored on the files/places.sqlite layout rather than on a package, so "
                 "Gecko-based forks that use that layout are read too, and the Browser column "
                 "names the package each row came from. Tor Browser also uses this layout and its "
                 "bookmarks are additionally reported by the dedicated Tor Browser artifact. On "
                 "emu_a15_oss_v5 org.mozilla.firefox and org.mozilla.fennec_fdroid are both "
                 "installed and both are reported. One row per moz_places page that has at least "
                 "one row in moz_historyvisits, matched on moz_historyvisits.place_id, which the "
                 "table declares as its foreign key to moz_places(id). Reference: Mozilla "
                 "application-services, 'create_shared_schema.sql', "
                 "https://github.com/mozilla/application-services/blob/71d8b70bf62e6911d9d439a559aab56d8bef38b9/components/places/sql/create_shared_schema.sql#L74-L86. "
                 "A page in moz_places with no visit row is not reported; Firefox - Web Visits "
                 "lists each visit. On pixel7a_a14 moz_places held 8 pages, each with a visit row, "
                 "and all 8 are reported. On emu_a15_oss_v5 all 8 pages are reported (5 in "
                 "org.mozilla.firefox and 3 in org.mozilla.fennec_fdroid). Last Visit Date and "
                 "Visit Count are the last_visit_date_local and visit_count_local columns. Hidden "
                 "and Typed show No or Yes for a stored 0 or 1 and any other stored value as "
                 "stored; every reported page on the images in sample_data stored 0 in both.",
        "paths": ('*/files/places.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "hickman_a13": "Android 13 | org.mozilla.firefox | 19 rows",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 8 rows",
            "pixel3_a12": "Android 12 | org.mozilla.firefox vc 2015839747 | 18 rows",
            "pixel3_a11": "Android 11 | org.mozilla.firefox | 9 rows",
            "emu_a15_oss_v5": "Android 15 | org.mozilla.fennec_fdroid vc 1540020, org.mozilla.firefox vc 2016180578 | 8 rows",
            "emu_a15_oss_v6": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 8 rows",
            "emu_a15_oss_v7": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 8 rows",
            "emu_a15_oss_v9": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 8 rows",
        },
    },
    "get_firefox_visits": {
        "name": "Firefox - Web Visits",
        "description": "Firefox places.sqlite individual page visits",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Times are milliseconds since the Unix epoch, shown in UTC (Timestamp, "
                 "https://github.com/mozilla/application-services/blob/71d8b70bf62e6911d9d439a559aab56d8bef38b9/components/support/types/src/lib.rs#L16-L43). "
                 "Reference: Mozilla, 'nsINavHistoryService TRANSITION_* constants', "
                 "https://github.com/mozilla-firefox/firefox/blob/6d751cf5d0af4b7fcc1b232b6c2ba0551afabe1d/toolkit/components/places/nsINavHistoryService.idl#L929-L977. "
                 "Any other stored visit_type is shown as stored, and Typed shows a stored value "
                 "other than 0 or 1 as stored; the images in sample_data stored visit types 1, 5 "
                 "and 6 and a typed value of 0 only. Android User is the user whose app data holds "
                 "the database, read from its path. This artifact is not limited to "
                 "org.mozilla.firefox: the path pattern is anchored on the files/places.sqlite "
                 "layout rather than on a package, so Gecko-based forks that use that layout are "
                 "read too, and the Browser column names the package each row came from. Tor "
                 "Browser also uses this layout and its bookmarks are additionally reported by the "
                 "dedicated Tor Browser artifact. On emu_a15_oss_v5 org.mozilla.firefox and "
                 "org.mozilla.fennec_fdroid are both installed and both are reported. Typed is the "
                 "page's own moz_places.typed value, not a property of the single visit. Local Visit is "
                 "moz_historyvisits.is_local, Yes for a stored 1 and No for 0. Mozilla's schema comment "
                 "says it is true for visits added locally and false for visits added by sync "
                 "(https://github.com/mozilla/application-services/blob/71d8b70bf62e6911d9d439a559aab56d8bef38b9/components/places/sql/create_shared_schema.sql#L74-L86), "
                 "so No does not show that the visit was made on this device. Any other stored value is "
                 "shown as stored. Every visit on "
                 "pixel7a_a14 and pixel3_a12 stored 1; a synced visit was not exercised on an image.",
        "paths": ('*/files/places.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "hickman_a13": "Android 13 | org.mozilla.firefox | 43 rows",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 8 rows",
            "pixel3_a12": "Android 12 | org.mozilla.firefox vc 2015839747 | 28 rows",
            "pixel3_a11": "Android 11 | org.mozilla.firefox | 9 rows",
            "emu_a15_oss_v5": "Android 15 | org.mozilla.fennec_fdroid vc 1540020, org.mozilla.firefox vc 2016180578 | 8 rows",
            "emu_a15_oss_v6": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 9 rows",
            "emu_a15_oss_v7": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 9 rows",
            "emu_a15_oss_v9": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 9 rows",
        },
    },
    "get_firefox_bookmarks": {
        "name": "Firefox - Bookmarks",
        "description": "Bookmarks and bookmark folders a person can add, from the places.sqlite of Firefox and browsers built on it",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Times are milliseconds since the Unix epoch, shown in UTC (Timestamp, "
                 "https://github.com/mozilla/application-services/blob/71d8b70bf62e6911d9d439a559aab56d8bef38b9/components/support/types/src/lib.rs#L16-L43). "
                 "Android User is the user whose app data holds the database, read from its path. "
                 "This artifact is not limited to org.mozilla.firefox: the path pattern is "
                 "anchored on the files/places.sqlite layout rather than on a package, so "
                 "Gecko-based forks that use that layout are read too, and the Browser column "
                 "names the package each row came from. Tor Browser also uses this layout and its "
                 "bookmarks are additionally reported by the dedicated Tor Browser artifact. "
                 "Bookmark Type shows URL, Folder or Separator for a stored type of 1, 2 or 3, "
                 "following BookmarkType in components/places/src/types.rs at the same "
                 "application-services commit (Bookmark = 1, Folder = 2, Separator = 3); any other "
                 "stored value is shown as stored. The five folders the browser makes itself (guid "
                 "root________, menu________, toolbar_____, unfiled_____ and mobile______) are not "
                 "listed; a folder a person made is. Reference: "
                 "https://github.com/mozilla/application-services/blob/71d8b70bf62e6911d9d439a559aab56d8bef38b9/components/places/src/storage/bookmarks/root_guid.rs#L51-L60. "
                 "Folder is the title of the folder the row sits in, as stored. Sync Status is the "
                 "stored number.",
        "paths": ('*/files/places.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "bookmark",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | org.torproject.torbrowser vc 2016173762 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | org.torproject.torbrowser vc 2016164570 | 1 row",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 0 rows",
            "cookbook_a11": "Android 11 | org.torproject.torbrowser | 1 row",
            "emu_a15_oss_v5": "Android 15 | org.mozilla.firefox vc 2016180578, org.mozilla.fennec_fdroid vc 1540020, org.torproject.torbrowser vc 2016179194 | 0 rows",
        },
    },
    "get_firefox_searches": {
        "name": "Firefox - Search Terms",
        "description": "Search terms the browser recorded, with the page each was used with and the time of that page record",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Claude",
        "creation_date": "2022-01-12",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row for each search term and page record it is linked to "
                 "(moz_places_metadata.search_query_id), so a term used with several pages has "
                 "several rows. Record Created is the created_at of that page record in Unix "
                 "milliseconds, shown in UTC: when the browser made the record of the page, not a "
                 "stored time of the search. Page URL and Page Title are the page viewed with that "
                 "term, which can be the results page or a page opened from it "
                 "(https://github.com/mozilla-mobile/firefox-android/blob/fe8a71cd70ad5674abe1824fe11dc78372b736c2/fenix/app/src/main/java/org/mozilla/fenix/historymetadata/HistoryMetadataMiddleware.kt#L163-L209). "
                 "A term with no page record is listed with those columns blank. Firefox - Page "
                 "Views has the view time of the same records. Android User is the user whose app "
                 "data holds the file, read from its path. The path pattern is not limited to "
                 "org.mozilla.firefox: browsers built on Firefox that use the same files are read "
                 "too, and Browser names the package each row came from.",
        "paths": ('*/files/places.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "hickman_a13": "Android 13 | org.mozilla.firefox | 14 rows",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 3 rows",
            "pixel3_a12": "Android 12 | org.mozilla.firefox vc 2015839747 | 3 rows",
            "emu_a15_oss_v5": "Android 15 | org.mozilla.firefox vc 2016180578, org.mozilla.fennec_fdroid vc 1540020 | 0 rows, checked: moz_places_metadata_search_queries is empty in both stores",
        },
    },
    "get_firefox_page_views": {
        "name": "Firefox - Page Views",
        "description": "Pages viewed in Firefox and browsers built on it, with the view time the browser recorded, the search term and the referring page",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per record of moz_places_metadata, the browser's own record of a page "
                 "being viewed. Record Created and Record Updated are its created_at and "
                 "updated_at in Unix milliseconds, shown in UTC. A view of the same page with the "
                 "same search term and referring page within two minutes of the last update is "
                 "added to the record; a later one makes a new record. Reference: "
                 "https://github.com/mozilla/application-services/blob/71d8b70bf62e6911d9d439a559aab56d8bef38b9/components/places/src/storage/history_metadata.rs#L317-L353. "
                 "View Time is total_view_time, a running total "
                 "(https://github.com/mozilla/application-services/blob/71d8b70bf62e6911d9d439a559aab56d8bef38b9/components/places/sql/create_shared_schema.sql#L259-L278), "
                 "shown in seconds. In the cited code Firefox for Android adds, in milliseconds, "
                 "the time from the tab's lastAccess to the moment it notes the view "
                 "(https://github.com/mozilla-mobile/firefox-android/blob/fe8a71cd70ad5674abe1824fe11dc78372b736c2/fenix/app/src/main/java/org/mozilla/fenix/historymetadata/HistoryMetadataService.kt#L92-L121). "
                 "lastAccess is set when the tab is selected, when the address of the selected tab "
                 "changes and when the browser restores its tabs. Whether a person was looking at "
                 "the page is not recorded, and a view time can be longer than the span between "
                 "Record Created and Record Updated. Search Term is the search recorded with the "
                 "page and Referring Page the page that led to it. A record names its page, not a "
                 "visit, so it is not matched to a row of Firefox - Web Visits. Android User is "
                 "the user whose app data holds the file, read from its path. The path pattern is "
                 "not limited to org.mozilla.firefox: browsers built on Firefox that use the same "
                 "files are read too, and Browser names the package each row came from.",
        "paths": ('*/files/places.sqlite*',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "hickman_a13": "Android 13 | org.mozilla.firefox | 20 rows",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 7 rows",
            "pixel3_a12": "Android 12 | org.mozilla.firefox vc 2015839747 | 16 rows",
            "emu_a15_oss_v5": "Android 15 | org.mozilla.fennec_fdroid vc 1540020, org.mozilla.firefox vc 2016180578 | 8 rows",
            "emu_a15_oss_v6": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 10 rows",
            "emu_a15_oss_v7": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 10 rows",
            "emu_a15_oss_v9": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 10 rows",
        },
    },
    "get_firefox_open_tabs": {
        "name": "Firefox - Open Tabs",
        "description": "Tabs that were open in Firefox and browsers built on it, with the stored picture of the page where one is held",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per tab in files/mozilla_components_session_storage_*.json, the file the "
                 "browser restores its tabs from. In the cited code private tabs are not written "
                 "to it "
                 "(https://github.com/mozilla-mobile/firefox-android/blob/fe8a71cd70ad5674abe1824fe11dc78372b736c2/android-components/components/browser/session-storage/src/main/java/mozilla/components/browser/session/storage/serialize/BrowserStateWriter.kt#L55). "
                 "Last Access is lastAccess, which the cited code sets when the tab is selected, "
                 "when the address of the selected tab changes and, for the selected tab, when the "
                 "browser restores its tabs "
                 "(https://github.com/mozilla-mobile/firefox-android/blob/fe8a71cd70ad5674abe1824fe11dc78372b736c2/android-components/components/feature/session/src/main/java/mozilla/components/feature/session/middleware/LastAccessMiddleware.kt#L51-L77). "
                 "Created At is createdAt. Both are Unix milliseconds, shown in UTC, and blank "
                 "when the file holds none. The file lists the tabs open when it was last written, "
                 "so a tab can date from long before the extraction. Thumbnail is the picture of "
                 "the page in the browser's own thumbnail folder, matched by the tab's ID, which "
                 "is its file name; the browser deletes it when the tab is closed "
                 "(https://github.com/mozilla-mobile/firefox-android/blob/fe8a71cd70ad5674abe1824fe11dc78372b736c2/android-components/components/browser/thumbnails/src/main/java/mozilla/components/browser/thumbnails/ThumbnailsMiddleware.kt#L43-L46). "
                 "The tabs file holds no time for the picture, and the picture file's modified "
                 "time is not reported here. A picture with no tab in the list has no row here; "
                 "those of Tor Browser are in TOR Thumbnails. Tab Pages is the addresses in the "
                 "tab's stored session history (history.entries of GECKO_STATE), in stored order; "
                 "which one is the current page is not marked. Selected Tab is Yes for the tab the "
                 "file names as selected, by selectedTabId or, in older files, "
                 "selectedSessionIndex. Search Term is the one stored with the tab, as searchTerm "
                 "or historyMetadataSearchTerm. Last Media URL is lastMediaUrl, which was blank on "
                 "every tab of the images in sample_data. Opened By App is externalPackageId as "
                 "stored. Android User is the user whose app data holds the file, read from its "
                 "path. The path pattern is not limited to org.mozilla.firefox: browsers built on "
                 "Firefox that use the same files are read too, and Browser names the package each "
                 "row came from.",
        "paths": ('*/files/mozilla_components_session_storage_*.json',
                  '*/mozac_browser_thumbnails/thumbnails/*.0'),
        "output_types": "standard",
        "multiline_columns": ["Tab Pages"],
        "artifact_icon": "layout",
        "sample_data": {
            "hickman_a13": "Android 13 | org.mozilla.firefox | 1 row",
            "hc_pixel8pro_a17": "Android 17 | org.torproject.torbrowser vc 2016173762 | 1 row",
            "pixel7a_a14": "Android 14 | org.mozilla.firefox vc 2016030615 | 2 rows",
            "pixel3_a12": "Android 12 | org.mozilla.firefox vc 2015839747 | 2 rows",
            "pixel3_a11": "Android 11 | org.mozilla.firefox | 1 row",
            "emu_a15_oss_v5": "Android 15 | org.mozilla.fennec_fdroid vc 1540020, org.mozilla.firefox vc 2016180578 | 7 rows",
            "emu_a15_oss_v6": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 8 rows",
            "emu_a15_oss_v7": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 8 rows",
            "emu_a15_oss_v9": "Android 15 | org.mozilla.fennec_fdroid, org.mozilla.firefox | 8 rows",
        },
    }
}

import datetime
import json
import os
import re
import sqlite3

from scripts.ilapfuncs import artifact_processor, check_in_media, does_table_exist_in_db, logfunc, open_sqlite_db_readonly, \
    is_sqlite_sidecar, null_absent_columns
from scripts.artifacts.storagePathViews import android_user, canonical_path, union_view_rows, unique_files


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _dbs(context):
    """Every places.sqlite the extraction holds, one per Gecko browser installed.

    Storage views are collapsed first: an extraction carries the same app directory
    under more than one path, so reading each match would report every row per view.
    """
    found = []
    for file_found in unique_files(context):
        file_found = str(file_found).replace('\\', '/')
        if is_sqlite_sidecar(file_found):
            continue
        if os.path.basename(file_found) == 'places.sqlite':
            found.append(file_found)
    return found


def _browser(file_found):
    """The package directory the store sits in, which is what names the browser."""
    match = re.search(r'/([A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)+)/files/places\.sqlite',
                      str(file_found).replace('\\', '/'))
    return match.group(1) if match else ''


def _user(context, file_found):
    return android_user(context.get_relative_path(file_found))


def read_rows(path, query):
    db = open_sqlite_db_readonly(path)
    if db is None:
        return []
    rows = []
    try:
        for row in db.execute(null_absent_columns(path, query)):
            rows.append(tuple(row))
    except sqlite3.Error as error:
        # Rows read before the error are kept.
        logfunc(f'Firefox: {os.path.basename(path)}: {error}')
    finally:
        db.close()
    return rows


def gecko_rows(context, name, query, extra=None):
    """(rows, paths read) of a query on every database called name, for every browser built on Gecko.

    Each row ends with the browser's package name and the Android user. A copy of a database under
    another storage path is read only when it differs, and a row the copies share is given once.
    query is the SQL, or a function that returns it for a path. extra(path, row) gives values to add
    to a row from the files beside that copy, before the copies are compared.
    """
    file_rows = []
    for path in unique_files(context, keep_differing_views=True):
        path = str(path).replace('\\', '/')
        if os.path.basename(path) != name:
            continue
        match = re.search(r'/([^/]+)/(?:files|databases)/', context.get_relative_path(path))
        browser = match.group(1) if match else ''
        sql = query(path) if callable(query) else query
        file_rows.append((path, [(*row, *(extra(path, row) if extra else ()), browser, _user(context, path))
                                 for row in read_rows(path, sql)]))
    return union_view_rows(context, file_rows), [path for path, _rows in file_rows]


def _run(source_path, sql):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except sqlite3.Error:
        rows = []
    db.close()
    return rows


@artifact_processor
def get_firefox_history(context):
    data_list = []
    sources = []
    for source_path in _dbs(context):
        browser = _browser(source_path)
        # A page is reported when moz_historyvisits holds a visit for it, through
        # place_id, the column the table declares as its foreign key to moz_places.
        rows = _run(source_path, '''
        SELECT moz_places.last_visit_date_local, moz_places.url, moz_places.title,
        moz_places.visit_count_local,
        CASE moz_places.hidden WHEN 0 THEN 'No' WHEN 1 THEN 'Yes' ELSE moz_places.hidden END,
        CASE moz_places.typed WHEN 0 THEN 'No' WHEN 1 THEN 'Yes' ELSE moz_places.typed END,
        moz_places.frecency, moz_places.preview_image_url
        FROM moz_places
        WHERE EXISTS (SELECT 1 FROM moz_historyvisits
                      WHERE moz_historyvisits.place_id = moz_places.id)
        ORDER BY moz_places.last_visit_date_local ASC
    ''')
        data_list.extend((_ms_to_utc(r[0]), r[1], r[2], r[3], r[4], r[5], r[6], r[7], browser, _user(context, source_path))
                         for r in rows)
        if rows:
            sources.append(context.get_relative_path(source_path))

    data_headers = (('Last Visit Date', 'datetime'), 'URL', 'Title', 'Visit Count',
                    'Hidden', 'Typed', 'Frecency', 'Preview Image URL', 'Browser', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_firefox_visits(context):
    data_list = []
    sources = []
    for source_path in _dbs(context):
        browser = _browser(source_path)
        rows = _run(source_path, null_absent_columns(source_path, '''
        SELECT moz_historyvisits.visit_date, moz_places.url, moz_places.title,
        moz_historyvisits.id,
        CASE moz_historyvisits.visit_type
            WHEN 1 THEN 'TRANSITION_LINK' WHEN 2 THEN 'TRANSITION_TYPED'
            WHEN 3 THEN 'TRANSITION_BOOKMARK' WHEN 4 THEN 'TRANSITION_EMBED'
            WHEN 5 THEN 'TRANSITION_REDIRECT_PERMANENT' WHEN 6 THEN 'TRANSITION_REDIRECT_TEMPORARY'
            WHEN 7 THEN 'TRANSITION_DOWNLOAD' WHEN 8 THEN 'TRANSITION_FRAMED_LINK'
            WHEN 9 THEN 'TRANSITION_RELOAD'
            ELSE moz_historyvisits.visit_type END,
        CASE moz_historyvisits.is_local WHEN 0 THEN 'No' WHEN 1 THEN 'Yes' ELSE moz_historyvisits.is_local END,
        CASE moz_places.typed WHEN 0 THEN 'No' WHEN 1 THEN 'Yes' ELSE moz_places.typed END
        FROM moz_historyvisits
        INNER JOIN moz_places ON moz_places.id = moz_historyvisits.place_id
        ORDER BY moz_historyvisits.visit_date ASC
    '''))
        data_list.extend((_ms_to_utc(r[0]), r[1], r[2], r[3], r[4], r[5], r[6], browser, _user(context, source_path))
                         for r in rows)
        if rows:
            sources.append(context.get_relative_path(source_path))

    data_headers = (('Visit Date', 'datetime'), 'URL', 'Title', 'Visit ID',
                    'Visit Type', 'Local Visit', 'Typed', 'Browser', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_firefox_bookmarks(context):
    data_list = []
    sources = []
    for source_path in _dbs(context):
        browser = _browser(source_path)
        rows = _run(source_path, '''
        SELECT moz_bookmarks.dateAdded, moz_bookmarks.lastModified, moz_bookmarks.title, moz_places.url,
        CASE moz_bookmarks.type WHEN 1 THEN 'URL' WHEN 2 THEN 'Folder' WHEN 3 THEN 'Separator'
            ELSE moz_bookmarks.type END,
        parent.title, moz_bookmarks.id, moz_bookmarks.parent, moz_bookmarks.position, moz_bookmarks.syncStatus
        FROM moz_bookmarks
        LEFT JOIN moz_places ON moz_bookmarks.fk = moz_places.id
        LEFT JOIN moz_bookmarks AS parent ON parent.id = moz_bookmarks.parent
        WHERE moz_bookmarks.guid IS NULL OR moz_bookmarks.guid NOT IN
            ('root________', 'menu________', 'toolbar_____', 'unfiled_____', 'mobile______')
        ORDER BY moz_bookmarks.id ASC
    ''')
        data_list.extend((_ms_to_utc(r[0]), _ms_to_utc(r[1]), r[2], r[3], r[4], r[5], r[6], r[7],
                          r[8], r[9], browser, _user(context, source_path)) for r in rows)
        if rows:
            sources.append(context.get_relative_path(source_path))

    data_headers = (('Added Timestamp', 'datetime'), ('Modified Timestamp', 'datetime'), 'Title',
                    'URL', 'Bookmark Type', 'Folder', 'ID', 'Parent ID', 'Position', 'Sync Status', 'Browser',
                    'Android User')
    return data_headers, data_list, '\n'.join(sources)


# One row of moz_places_metadata, with the page it belongs to, the page that led to it and
# the search term recorded with it.
_VIEWS = '''
    SELECT metadata.created_at, metadata.updated_at, metadata.total_view_time / 1000.0,
           page.url, page.title, queries.term, referrer.url
    FROM {source}
    LEFT JOIN moz_places AS page ON page.id = metadata.place_id
    LEFT JOIN moz_places AS referrer ON referrer.id = metadata.referrer_place_id
    ORDER BY {order}
'''


@artifact_processor
def get_firefox_page_views(context):
    data_list = []
    sources = []
    for source_path in _dbs(context):
        browser = _browser(source_path)
        if not does_table_exist_in_db(source_path, 'moz_places_metadata'):
            logfunc(f'moz_places_metadata not present in {browser}; this Firefox generation '
                    'records no page views table')
            continue
        rows = _run(source_path, _VIEWS.format(
            source='''moz_places_metadata AS metadata
    LEFT JOIN moz_places_metadata_search_queries AS queries ON queries.id = metadata.search_query_id''',
            order='metadata.created_at'))
        data_list.extend((_ms_to_utc(r[0]), _ms_to_utc(r[1]), *r[2:], browser, _user(context, source_path))
                         for r in rows)
        if rows:
            sources.append(context.get_relative_path(source_path))

    data_headers = (('Record Created', 'datetime'), ('Record Updated', 'datetime'), ('View Time (seconds)', 'number'), 'URL',
                    'Title', 'Search Term', 'Referring Page', 'Browser', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_firefox_searches(context):
    data_list = []
    sources = []
    for source_path in _dbs(context):
        browser = _browser(source_path)
        # Older Firefox databases have no search-queries table (community report,
        # PR #628).
        if not does_table_exist_in_db(source_path, 'moz_places_metadata_search_queries'):
            logfunc(f'moz_places_metadata_search_queries not present in {browser}; '
                    'this Firefox generation records no search terms table')
            continue
        rows = _run(source_path, _VIEWS.format(
            source='''moz_places_metadata_search_queries AS queries
    LEFT JOIN moz_places_metadata AS metadata ON metadata.search_query_id = queries.id''',
            order='metadata.created_at, queries.id'))
        data_list.extend((_ms_to_utc(r[0]), r[5], r[3], r[4], browser, _user(context, source_path))
                         for r in rows)
        if rows:
            sources.append(context.get_relative_path(source_path))

    data_headers = (('Record Created', 'datetime'), 'Search Term', 'Page URL', 'Page Title', 'Browser',
                    'Android User')
    return data_headers, data_list, '\n'.join(sources)


def _session_store(context, path):
    """The (app folder, Android user) key of a browser's open tabs file or tab thumbnail."""
    path = canonical_path(context.get_relative_path(path))[0]
    return re.split(r'/(?:files/mozilla_components_session_storage_|[^/]+/mozac_browser_thumbnails/)', path)[0]


def tab_pages(engine_session):
    """The addresses in a tab's own back and forward list, in its order."""
    try:
        state = (engine_session or {}).get('GECKO_STATE')
        state = json.loads(state) if isinstance(state, str) else state
        return [entry['url'] for entry in state['history']['entries'] if entry.get('url')]
    except (AttributeError, KeyError, TypeError, ValueError):
        return []


@artifact_processor
def get_firefox_open_tabs(context):
    data_list = []
    sources = []
    sessions = []
    thumbnails = {}
    for path in unique_files(context):
        path = str(path).replace('\\', '/')
        name = os.path.basename(path)
        if not os.path.isfile(path):
            continue
        if name.startswith('mozilla_components_session_storage_'):
            sessions.append(path)
        elif '/mozac_browser_thumbnails/' in path:
            thumbnails.setdefault((_session_store(context, path), name.removesuffix('.0')), path)
    for path in sessions:
        try:
            with open(path, encoding='utf-8') as handle:
                state = json.load(handle)
            tabs = state['sessionStateTuples']
        except (OSError, ValueError, KeyError, TypeError) as error:
            logfunc(f'Firefox: could not read {context.get_relative_path(path)}: {error}')
            continue
        store = _session_store(context, path)
        match = re.search(r'/([^/]+)/files/mozilla_components_session_storage_', path)
        sources.append(path)
        selected_id = state.get('selectedTabId')
        for index, entry in enumerate(tabs):
            tab = entry.get('session') or {}
            thumbnail = thumbnails.get((store, tab.get('uuid')))
            data_list.append((
                _ms_to_utc(tab.get('lastAccess')), _ms_to_utc(tab.get('createdAt')), tab.get('url') or '',
                tab.get('title') or '',
                (check_in_media(thumbnail, os.path.basename(thumbnail)) or '') if thumbnail else '',
                'Yes' if (tab.get('uuid') == selected_id if selected_id
                          else index == state.get('selectedSessionIndex')) else 'No',
                tab.get('searchTerm') or tab.get('historyMetadataSearchTerm') or '', '\n'.join(tab_pages(entry.get('engineSession'))),
                tab.get('lastMediaUrl') or '', tab.get('externalPackageId') or '',
                match.group(1) if match else '', _user(context, path)))
            if thumbnail:
                sources.append(thumbnail)

    data_headers = (('Last Access', 'datetime'), ('Created At', 'datetime'), 'URL', 'Title', ('Thumbnail', 'media'),
                    'Selected Tab', 'Search Term', 'Tab Pages', 'Last Media URL', 'Opened By App', 'Browser',
                    'Android User')
    return data_headers, data_list, '\n'.join(sources)
