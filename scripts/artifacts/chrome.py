# pylint: disable=W0718
__artifacts_v2__ = {
    "get_chrome": {
        "name": "Chromium - Web History",
        "description": "Parses Web History from Chromium based browsers",
        "author": "@abrignoni",
        "creation_date": "2020-03-19",
        "last_update_date": "2020-03-19",
        "requirements": "none",
        "category": "Browsers",
        "notes": "",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "emu_a15_oss_v5": "Android 15 | com.android.chrome vc 733915533, com.brave.browser vc 429411704, org.cromite.cromite vc 777816802 | 14 rows",
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 94 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 191 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 20 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 46 rows",
            "pixel7a_a14": "Android 14 | 76 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 44 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 65 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 137 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 118 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 31 rows",
        },
    },
    "get_chromeWebVisits": {
        "name": "Chromium - Web Visits",
        "description": "Parses Web Visits from Chromium based browsers",
        "author": "@abrignoni, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2020-03-19",
        "last_update_date": "2026-12-03",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Transition (As Stored) reports the full visits.transition value with no bits masked. "
                 "LAVA stores the column as text. "
                 "Core Transition Interpretation names the low byte of that value, 0 through 10, with the "
                 "names Chromium's page_transition_types.h gives them at the commit cited below, without "
                 "the PAGE_TRANSITION_ prefix (0 is PAGE_TRANSITION_LINK there and 6 is "
                 "PAGE_TRANSITION_AUTO_TOPLEVEL). A low byte above 10 is left blank in that column and "
                 "its number can be read from Transition (As Stored). The names are those of the cited "
                 "commit; whether the browser version that wrote a row used the same names was not "
                 "checked. Qualifier(s) decodes nine qualifier bits above the low byte, "
                 "0x00800000 BLOCKED through 0x80000000 SERVER_REDIRECT. The 0xC0000000 "
                 "IS_REDIRECT_MASK is a mask covering the CLIENT_REDIRECT and SERVER_REDIRECT bits "
                 "rather than a qualifier of its own, so it is not reported as a separate "
                 "qualifier. Reference: Chromium, 'ui/base/page_transition_types.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/ui/base/page_transition_types.h#L30-L161. "
                 "Visit Source is read from the visit_source table. At Chromium commit c1fafc37, Chromium writes a "
                 "row there only for a visit whose source is not browsed (https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/visit_database.cc#L427-L439) "
                 "and reads a visit with no row as browsed, source 1 (https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/visit_database.cc#L616-L617), "
                 "so a visit with no row is shown as BROWSED (no visit_source row). A stored integer is "
                 "shown as its name in Chromium's history_types.h without the SOURCE_ prefix, followed by "
                 "the number (https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/history_types.h#L50-L59); an integer not named there is shown as "
                 "unknown (n), and any other stored value is shown in Python's text form of it, blank for a NULL; only a text value is covered by the unit test. Chromium 139.0.7258.154 named 0 to 5 "
                 "(https://github.com/chromium/chromium/blob/9e0d6b2b47ffb17007b713429c9a302f9e43847f/components/history/core/browser/history_types.h#L49-L56) "
                 "and 140.0.7339.0 names 6, ACTOR, and 7, OS_MIGRATION_IMPORTED, as well "
                 "(https://github.com/chromium/chromium/blob/6f88d301153935f5ea3ad43fbbb4096ddfe25685/components/history/core/browser/history_types.h#L49-L58); "
                 "the build that first named them was not identified. A 6 or 7 written by a build from "
                 "before those names existed has no Chromium name. The artifact does not check which build "
                 "wrote a row and shows ACTOR (6) or OS_MIGRATION_IMPORTED (7) either way. The names and "
                 "the reading of a missing row as browsed are Chromium's; the sources of Edge, Brave, Opera, Samsung Internet and the other Chromium-based "
                 "browsers were not examined. Visit Source is blank when a History file has no "
                 "visit_source table. Every History file read in a direct SQLite survey of 53 corpus images "
                 "had one, so that case was exercised only by the unit test in "
                 "test_chrome_visit_raw_transition.py. Of the 53 corpus images holding a History file these "
                 "paths match, read directly with SQLite, only pixel3_a11 had a visit_source row: 13 of the 46 visits in its Chrome History "
                 "(com.android.chrome vc 418310183), all SYNCED (0), which the header describes as "
                 "synchronized from somewhere else. That History file has no visits.originator_cache_guid "
                 "column, so those 13 were not checked against a second record of where they came from. "
                 "No other visit in the surveyed files had a visit_source row. In the two artifact runs, on "
                 "pixel3_a11 and samsungs20_a13, Visit Source held BROWSED (no visit_source row) on every "
                 "other row.",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "emu_a15_oss_v5": "Android 15 | com.android.chrome vc 733915533, com.brave.browser vc 429411704, org.cromite.cromite vc 777816802 | 17 rows",
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 127 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 291 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 39 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 71 rows",
            "pixel7a_a14": "Android 14 | 89 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 58 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 86 rows",
            "pixel3_a11": "Android 11 | com.android.chrome vc 418310183, com.microsoft.emmx vc 5059004, com.opera.browser vc 1905910604 | 100 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 198 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 207 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 38 rows",
        },
    },
    "get_chromeSearchTerms": {
        "name": "Chromium - Search Terms",
        "description": "Extracts text after the first ASCII case-insensitive search?q= marker in selected Chromium History URLs and decodes it once with unquote_plus. Search URLs of other forms are not reported; the keyword_search_terms table is reported by Keyword Search Terms.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2020-03-19",
        "last_update_date": "2026-10-06",
        "requirements": "none",
        "category": "Browsers",
        "notes": "The existing SQLite LIKE substring selection is retained. The selected text "
                 "ends at a second literal search?q= marker or the first ampersand, and is "
                 "decoded once with unquote_plus: literal plus becomes space and %2B becomes "
                 "plus. The raw URL is retained. A fragment is retained if it occurs in the "
                 "selected text before an ampersand; the marker may occur outside a query "
                 "parameter. A row does not establish a typed search or provider ownership. "
                 "Other URL forms remain omitted. Original parser credit: @abrignoni.",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 44 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 20 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 3 rows",
            "pixel7a_a14": "Android 14 | 7 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 13 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 18 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 18 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 37 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 8 rows",
        },
    },
    "get_chromeDownloads": {
        "name": "Chromium - Downloads",
        "description": "Parses Downloads from Chromium based browsers",
        "author": "@abrignoni, @AlexisBrignoni, Codex",
        "creation_date": "2020-03-19",
        "last_update_date": "2026-10-31",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Tab URL is the downloads.tab_url column, the page the download was started from. The "
                 "source URL of the downloaded file is held in the downloads_url_chains table, which "
                 "this artifact does not parse. State, Danger Type and Interrupt Reason retain the "
                 "stored downloads.state, danger_type and interrupt_reason values without enum "
                 "interpretation. They do not establish completion, safety or user intent. "
                 "Historical mapping research references (not verified across browser versions): Chromium, "
                 "'components/history/core/browser/download_constants.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/history/core/browser/download_constants.h; "
                 "'download_interrupt_reason_values.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/download/public/common/download_interrupt_reason_values.h"
                 "; 'download_row.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/history/core/browser/download_row.h#L58-L60"
                 '. ETag (as stored) and Last-Modified (as stored) are downloads.etag and downloads.last_modified, which DownloadRow describes as the contents of the most recently seen ETag and Last-Modified headers (https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/components/history/core/browser/download_row.h#L82-L86). The history schema migration from version 27 to 28 adds both columns as NOT NULL with an empty default (https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/components/history/core/browser/history_database.cc#L847-L850; https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/components/history/core/browser/download_database.cc#L206-L208), so on a History database from before that migration both are blank because the columns do not exist (no registered image carries a database that old, so that path is not exercised), and a blank on a later database means the column holds an empty string. The values are reported as stored; nothing is parsed from them. On the tested images an ETag was filled on 3 of 3 rows on adams_ss135dl_a13, 12 of 17 on cookbook_a11, 1 of 1 on hickman_a13, 2 of 4 on pixel7a_a14, 0 of 1 on russell_a14, 1 of 4 on s20fe_a13, 3 of 90 on sharon_a13, 4 of 108 on sharon_a14 and 1 of 1 on userb2_a13, and Last-Modified on 3, 15, 1, 4, 0, 2, 89, 107 and 1 of those rows.',
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 0 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 0 rows",
            "pixel7a_a14": "Android 14 | 4 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 0 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 2 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 108 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 1 row",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 1 row",
            "adams_ss135dl_a13": "Android 13 | 3 rows",
            "cookbook_a11": "Android 11 | 17 rows",
            "hickman_a13": "Android 13 | 1 row",
            "russell_a14": "Android 14 | 1 row",
            "s20fe_a13": "Android 13 | 4 rows",
            "sharon_a13": "Android 13 | 90 rows",
        },
    },
    "get_chromeKeywordSearchTerms": {
        "name": "Chromium - Keyword Search Terms",
        "description": "Parses Keyword Search Terms from Chromium based browsers",
        "author": "@abrignoni",
        "creation_date": "2020-03-19",
        "last_update_date": "2020-03-19",
        "requirements": "none",
        "category": "Browsers",
        "notes": "",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 88 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 15 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 4 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 3 rows",
            "pixel7a_a14": "Android 14 | 7 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 16 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 18 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 23 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 44 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 8 rows",
        },
    }
}

import datetime
import os
import re
import sqlite3
import urllib.parse

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, does_column_exist_in_db, artifact_processor
from scripts.artifacts.storagePathViews import unique_files


def _package_from_path(file_name):
    """The app package directory an extraction path runs through, or '' if there is none.

    Chromium forks all write to app_chrome, so the layout does not name the browser and
    the package directory is the only thing in the path that does.
    """
    match = re.search(r'/([A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)+)/app_[^/]+/',
                      str(file_name).replace('\\', '/'))
    return match.group(1) if match else ''


def _app_folder(file_name):
    """(package, app_* folder) nearest the file, read from whole path segments.

    The name is tested segment by segment, nearest the file first, so a folder above the
    extraction (a case folder named after a vendor, say) cannot be taken for the browser.
    """
    segments = [s for s in re.split(r'[\\/]', str(file_name)) if s][:-1]  # folders only
    for index in range(len(segments) - 1, 0, -1):
        if segments[index].startswith('app_') and '.' in segments[index - 1]:
            return segments[index - 1], segments[index]
    return '', ''


def get_browser_name(file_name):
    package, folder = _app_folder(file_name)
    if folder == 'app_webview':
        # An app's embedded WebView, not a browser: name the app that holds it.
        return package or 'Unknown'
    lowered = package.lower()
    if 'brave' in lowered:
        return 'Brave'
    elif 'microsoft' in lowered:
        return 'Edge'
    elif 'opera' in lowered:
        return 'Opera'
    elif 'android.chrome' in lowered:
        return 'Chrome'
    # Any other Chromium build: name it by its own package rather than 'Unknown'.
    return package or _package_from_path(file_name) or 'Unknown'


def _webkit_to_utc(value):
    '''Chromium/WebKit timestamp = microseconds since 1601-01-01 UTC'''
    if value in (None, 0, ''):
        return ''
    return datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(microseconds=int(value))


def _history_files(files_found):
    '''Yield (file_found, browser_name) for the real History DBs, skipping journals/mirrors.'''
    for file_found in files_found:
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'History':  # skip -journal and other files
            continue
        if file_found.find('.magisk') >= 0 and file_found.find('mirror') >= 0:
            continue  # Skip mirror, it should be duplicate data
        browser_name = get_browser_name(file_found)
        if file_found.find('app_sbrowser') >= 0:
            browser_name = 'Browser'
        yield file_found, browser_name


# Chromium components/history/core/browser/history_types.h, enum VisitSource.
_VISIT_SOURCES = {
    0: 'SYNCED', 1: 'BROWSED', 2: 'EXTENSION', 3: 'FIREFOX_IMPORTED', 4: 'IE_IMPORTED',
    5: 'SAFARI_IMPORTED', 6: 'ACTOR', 7: 'OS_MIGRATION_IMPORTED',
}


def _visit_source(has_table, source_row, source):
    """Visit Source as shown: '' without the table, BROWSED for a visit with no row."""
    if not has_table:
        return ''
    if source_row is None:
        return 'BROWSED (no visit_source row)'
    if isinstance(source, int) and not isinstance(source, bool):
        return f"{_VISIT_SOURCES.get(source, 'unknown')} ({source})"
    return '' if source is None else str(source)


def _history_has_table(file_found, table):
    db = open_sqlite_db_readonly(file_found)
    if db is None:
        return False
    try:
        return db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
                          (table,)).fetchone() is not None
    except sqlite3.Error:
        return False
    finally:
        db.close()


def _history_rows(file_found, browser_name, query):
    '''Run one query against a History database.

    Returns None when the database cannot be read, so the caller skips that
    file instead of ending the whole artifact. A History file left with a
    non-empty rollback journal is the case seen in practice: SQLite has to
    write to replay and clear the journal, which a read-only handle cannot do.
    '''
    db = open_sqlite_db_readonly(file_found)
    if db is None:
        return None
    try:
        cursor = db.cursor()
        cursor.execute(query)
        return cursor.fetchall()
    except sqlite3.Error as ex:
        logfunc(f'Unable to read {browser_name} history in {file_found}: {ex}')
        return None
    finally:
        db.close()


@artifact_processor
def get_chrome(context):
    files_found = unique_files(context)
    all_data = []
    data_headers = ['Last Visit Time', 'URL', 'Title', 'Visit Count', 'Typed Count', 'ID', 'Hidden']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name']
    report_files = []

    for file_found, browser_name in _history_files(files_found):
        rows = _history_rows(file_found, browser_name, '''
        SELECT last_visit_time, url, title, visit_count, typed_count, id,
        CASE hidden WHEN 0 THEN '' WHEN 1 THEN 'Yes' END as Hidden
        FROM urls
        ''')
        if rows is None:
            continue
        report_files.append(file_found)

        data_list = [(_webkit_to_utc(r[0]), r[1], r[2], r[3], r[4], r[5], r[6]) for r in rows]
        if data_list:
            all_data.extend([row + (browser_name,) for row in data_list])
        else:
            logfunc(f'No {browser_name} - Web History data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def get_chromeWebVisits(context):
    files_found = unique_files(context)
    all_data = []
    data_headers = ['Visit Timestamp', 'URL', 'Title', 'Duration', 'Transition (As Stored)', 'Core Transition Interpretation', 'Qualifier(s)', 'Visit Source', 'From Visit URL']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name']
    report_files = []

    for file_found, browser_name in _history_files(files_found):
        has_source = _history_has_table(file_found, 'visit_source')
        source_columns = 'visit_source.id, visit_source.source' if has_source else 'NULL, NULL'
        source_join = 'LEFT JOIN visit_source ON visit_source.id = visits.id' if has_source else ''
        rows = _history_rows(file_found, browser_name, f'''
        SELECT
        visits.visit_time,
        urls.url,
        urls.title,
        CASE visits.visit_duration
            WHEN 0 THEN ''
            ELSE strftime('%H:%M:%f', visits.visit_duration / 1000000.000,'unixepoch')
        END as Duration,
        CASE visits.transition & 0xff
            WHEN 0 THEN 'LINK'
            WHEN 1 THEN 'TYPED'
            WHEN 2 THEN 'AUTO_BOOKMARK'
            WHEN 3 THEN 'AUTO_SUBFRAME'
            WHEN 4 THEN 'MANUAL_SUBFRAME'
            WHEN 5 THEN 'GENERATED'
            WHEN 6 THEN 'AUTO_TOPLEVEL'
            WHEN 7 THEN 'FORM_SUBMIT'
            WHEN 8 THEN 'RELOAD'
            WHEN 9 THEN 'KEYWORD'
            WHEN 10 THEN 'KEYWORD_GENERATED'
            ELSE NULL
        END AS CoreTransitionType,
        trim((CASE WHEN visits.transition & 0x00800000 THEN 'BLOCKED, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x01000000 THEN 'FORWARD_BACK, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x02000000 THEN 'FROM_ADDRESS_BAR, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x04000000 THEN 'HOME_PAGE, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x08000000 THEN 'FROM_API, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x10000000 THEN 'CHAIN_START, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x20000000 THEN 'CHAIN_END, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x40000000 THEN 'CLIENT_REDIRECT, ' ELSE '' END ||
        CASE WHEN visits.transition & 0x80000000 THEN 'SERVER_REDIRECT, ' ELSE '' END),', ')
        AS Qualifiers,
        Query2.url AS FromURL,
        visits.transition AS RawTransition,
        {source_columns}
        FROM visits
        LEFT JOIN urls ON visits.url = urls.id
        LEFT JOIN (SELECT urls.url,urls.title,visits.visit_time,visits.id FROM visits LEFT JOIN urls ON visits.url = urls.id) Query2 ON visits.from_visit = Query2.id
        {source_join}
        ''')
        if rows is None:
            continue
        report_files.append(file_found)

        data_list = [(_webkit_to_utc(r[0]), r[1], r[2], r[3], r[7], r[4], r[5],
                      _visit_source(has_source, r[8], r[9]), r[6]) for r in rows]
        if data_list:
            all_data.extend([row + (browser_name,) for row in data_list])
        else:
            logfunc(f'No {browser_name} - Web Visits data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def get_chromeSearchTerms(context):
    files_found = unique_files(context)
    all_data = []
    data_headers = ['Last Visit Time', 'Search Term', 'URL', 'Title', 'Visit Count']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name']
    report_files = []

    for file_found, browser_name in _history_files(files_found):
        rows = _history_rows(file_found, browser_name, '''
        SELECT url, title, visit_count, last_visit_time
        FROM urls
        WHERE url like '%search?q=%'
        ''')
        if rows is None:
            continue
        report_files.append(file_found)

        data_list = []
        for r in rows:
            search = re.split(r'search\?q=', r[0], flags=re.IGNORECASE | re.ASCII)[1].split('&')[0]
            search = urllib.parse.unquote_plus(search)
            data_list.append((_webkit_to_utc(r[3]), search, r[0], r[1], r[2]))

        if data_list:
            all_data.extend([row + (browser_name,) for row in data_list])
        else:
            logfunc(f'No {browser_name} - Search Terms data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def get_chromeDownloads(context):
    files_found = unique_files(context)
    all_data = []
    data_headers = ['Start Time', 'End Time', 'Last Access Time', 'Tab URL', 'Target Path', 'State (as stored)',
                    'Danger Type (as stored)', 'Interrupt Reason (as stored)', 'Opened?', 'Received Bytes', 'Total Bytes',
                    'ETag (as stored)', 'Last-Modified (as stored)']
    lava_data_headers = data_headers.copy()
    for i in (0, 1, 2):
        lava_data_headers[i] = (lava_data_headers[i], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name']
    report_files = []

    for file_found, browser_name in _history_files(files_found):
        # older chrome db (32) lacks last_access_time; pre-v65 lacks tab_url
        last_access_sel = 'last_access_time' if does_column_exist_in_db(file_found, 'downloads', 'last_access_time') else "'' as last_access_time"
        tab_url_sel = 'tab_url' if does_column_exist_in_db(file_found, 'downloads', 'tab_url') else "'' as tab_url"
        # etag and last_modified arrive with history schema 28
        etag_sel = 'etag' if does_column_exist_in_db(file_found, 'downloads', 'etag') else "'' as etag"
        last_modified_sel = ('last_modified' if does_column_exist_in_db(file_found, 'downloads', 'last_modified')
                             else "'' as last_modified")

        rows = _history_rows(file_found, browser_name, f'''
        SELECT
        start_time,
        end_time,
        {last_access_sel},
        {tab_url_sel},
        target_path,
        state,
        danger_type,
        interrupt_reason,
        CASE opened WHEN 0 THEN '' WHEN 1 THEN 'Yes' END,
        received_bytes,
        total_bytes,
        {etag_sel},
        {last_modified_sel}
        FROM downloads
        ''')
        if rows is None:
            continue
        report_files.append(file_found)

        data_list = []
        for r in rows:
            data_list.append((_webkit_to_utc(r[0]), _webkit_to_utc(r[1]), _webkit_to_utc(r[2]),
                              r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11] or '', r[12] or ''))

        if data_list:
            all_data.extend([row + (browser_name,) for row in data_list])
        else:
            logfunc(f'No {browser_name} - Downloads data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def get_chromeKeywordSearchTerms(context):
    files_found = unique_files(context)
    all_data = []
    data_headers = ['Last Visit Time', 'Term', 'URL']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name']
    report_files = []

    for file_found, browser_name in _history_files(files_found):
        rows = _history_rows(file_found, browser_name, '''
        SELECT url_id, term, id, url, last_visit_time
        FROM keyword_search_terms, urls
        WHERE url_id = id
        ''')
        if rows is None:
            continue
        report_files.append(file_found)

        data_list = [(_webkit_to_utc(r[4]), r[1], r[3]) for r in rows]
        if data_list:
            all_data.extend([row + (browser_name,) for row in data_list])
        else:
            logfunc(f'No {browser_name} - Keyword Search Terms data available')

    return all_data_headers, all_data, '\n'.join(report_files)
