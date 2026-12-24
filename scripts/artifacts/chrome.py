# pylint: disable=W0718
__artifacts_v2__ = {
    "get_chrome": {
        "name": "Chromium - Web History",
        "description": "Rows of the urls table of Chromium History databases: URL, title, visit count, typed count "
                       "and the last visit time",
        "author": "@abrignoni, @AlexisBrignoni, Claude",
        "creation_date": "2020-03-19",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per row of the urls table; Chromium - Web Visits reports each visit. Last Visit Time "
                 "is urls.last_visit_time, which Chromium writes as microseconds since 1601-01-01 UTC "
                 "(https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/components/history/core/browser/url_database.cc#L264 "
                 "and "
                 "https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/sql/statement.cc#L43-L45). "
                 "The source is Chromium's; the sources of the other browsers were not examined. A stored 0 or "
                 "NULL is shown blank. ID is the row's id in its own History database, so rows of two browsers "
                 "or two users can share one. Hidden is Yes when urls.hidden is 1. Browser Name comes from the "
                 "app package by a text match: brave, microsoft (shown as Edge), opera and android.chrome; the "
                 "app_sbrowser folder is shown as Samsung Internet, and any other app by its package name, or "
                 "Unknown when the path has none. Android User is the user in the path (0 for data/data) and "
                 "is blank for a file outside an app data folder.",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 94 rows",
            "cookbook_a11": "Android 11 | 96 rows",
            "dragna_pixel9a_a16": "Android 16 | 26 rows",
            "emu_a15_oss_v17": "Android 15 | 11 rows",
            "emu_a15_oss_v5": "Android 15 | com.android.chrome vc 733915533, com.brave.browser vc 429411704, org.cromite.cromite vc 777816802 | 14 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 191 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 20 rows",
            "hc_pixel8pro_a17": "Android 17 | 15 rows",
            "hickman_a13": "Android 13 | 106 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 46 rows",
            "pixel3_a11": "Android 11 | 75 rows",
            "pixel3_a12": "Android 12 | 120 rows",
            "pixel7a_a14": "Android 14 | 76 rows",
            "russell_a14": "Android 14 | 37 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 118 rows",
            "s20fe_a13": "Android 13 | 19 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 24 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 44 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 65 rows",
            "sharon_a13": "Android 13 | 190 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 137 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 31 rows",
        },
    },
    "get_chromeWebVisits": {
        "name": "Chromium - Web Visits",
        "description": "Parses Web Visits from Chromium based browsers",
        "author": "@abrignoni, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2020-03-19",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Transition (As Stored) reports the full visits.transition value with no bits masked. LAVA "
                 "stores the column as text. Core Transition Interpretation names the low byte of that value, "
                 "0 through 10, with the names Chromium's page_transition_types.h gives them at the commit "
                 "cited below, without the PAGE_TRANSITION_ prefix (0 is PAGE_TRANSITION_LINK there and 6 is "
                 "PAGE_TRANSITION_AUTO_TOPLEVEL). A low byte above 10 is left blank in that column and its "
                 "number can be read from Transition (As Stored). The names are those of the cited commit; "
                 "whether the browser version that wrote a row used the same names was not checked. "
                 "Qualifier(s) decodes nine qualifier bits above the low byte, 0x00800000 BLOCKED through "
                 "0x80000000 SERVER_REDIRECT. The 0xC0000000 IS_REDIRECT_MASK is a mask covering the "
                 "CLIENT_REDIRECT and SERVER_REDIRECT bits rather than a qualifier of its own, so it is not "
                 "reported as a separate qualifier. Reference: Chromium, 'ui/base/page_transition_types.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/ui/base/page_transition_types.h#L30-L161. "
                 "Visit Source is read from the visit_source table. At Chromium commit c1fafc37, Chromium "
                 "writes a row there only for a visit whose source is not browsed "
                 "(https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/visit_database.cc#L427-L439) "
                 "and reads a visit with no row as browsed, source 1 "
                 "(https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/visit_database.cc#L616-L617), "
                 "so a visit with no row is shown as BROWSED (no visit_source row). A stored integer is shown "
                 "as its name in Chromium's history_types.h without the SOURCE_ prefix, followed by the number "
                 "(https://github.com/chromium/chromium/blob/c1fafc37342668bcbc5c3aa4bd4a1d8a3ad61cc8/components/history/core/browser/history_types.h#L50-L59); "
                 "an integer not named there is shown as unknown (n), and any other stored value is shown in "
                 "Python's text form of it, blank for a NULL; only a text value is covered by the unit test. "
                 "Chromium 139.0.7258.154 named 0 to 5 "
                 "(https://github.com/chromium/chromium/blob/9e0d6b2b47ffb17007b713429c9a302f9e43847f/components/history/core/browser/history_types.h#L49-L56) "
                 "and 140.0.7339.0 names 6, ACTOR, and 7, OS_MIGRATION_IMPORTED, as well "
                 "(https://github.com/chromium/chromium/blob/6f88d301153935f5ea3ad43fbbb4096ddfe25685/components/history/core/browser/history_types.h#L49-L58); "
                 "the build that first named them was not identified. A 6 or 7 written by a build from before "
                 "those names existed has no Chromium name. The artifact does not check which build wrote a "
                 "row and shows ACTOR (6) or OS_MIGRATION_IMPORTED (7) either way. The names and the reading "
                 "of a missing row as browsed are Chromium's; the sources of Edge, Brave, Opera, Samsung "
                 "Internet and the other Chromium-based browsers were not examined. Visit Source is blank when "
                 "a History file has no visit_source table. Every History file read in a direct SQLite survey "
                 "of 53 corpus images had one, so that case was exercised only by the unit test in "
                 "test_chrome_visit_raw_transition.py. Of the 53 corpus images holding a History file these "
                 "paths match, read directly with SQLite, only pixel3_a11 had a visit_source row: 13 of the 46 "
                 "visits in its Chrome History (com.android.chrome vc 418310183), all SYNCED (0), which the "
                 "header describes as synchronized from somewhere else. That History file has no "
                 "visits.originator_cache_guid column, so those 13 were not checked against a second record of "
                 "where they came from. No other visit in the surveyed files had a visit_source row. In the "
                 "two artifact runs, on pixel3_a11 and samsungs20_a13, Visit Source held BROWSED (no "
                 "visit_source row) on every other row. Browser Name comes from the app package by a text "
                 "match: brave, microsoft (shown as Edge), opera and android.chrome; the app_sbrowser folder "
                 "is shown as Samsung Internet, and any other app by its package name, or Unknown when the "
                 "path has none. Android User is the user in the path (0 for data/data) and is blank for a "
                 "file outside an app data folder.",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 127 rows",
            "cookbook_a11": "Android 11 | 148 rows",
            "dragna_pixel9a_a16": "Android 16 | 41 rows",
            "emu_a15_oss_v17": "Android 15 | 14 rows",
            "emu_a15_oss_v5": "Android 15 | com.android.chrome vc 733915533, com.brave.browser vc 429411704, org.cromite.cromite vc 777816802 | 17 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 291 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 39 rows",
            "hc_pixel8pro_a17": "Android 17 | 33 rows",
            "hickman_a13": "Android 13 | 136 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 71 rows",
            "pixel3_a11": "Android 11 | com.android.chrome vc 418310183, com.microsoft.emmx vc 5059004, com.opera.browser vc 1905910604 | 100 rows",
            "pixel3_a12": "Android 12 | 179 rows",
            "pixel7a_a14": "Android 14 | 89 rows",
            "russell_a14": "Android 14 | 47 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 207 rows",
            "s20fe_a13": "Android 13 | 23 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 35 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 58 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 86 rows",
            "sharon_a13": "Android 13 | 294 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 198 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 38 rows",
        },
    },
    "get_chromeSearchTerms": {
        "name": "Chromium - Search Terms",
        "description": "Search terms in Chromium History databases, from the keyword_search_terms table and from "
                       "URLs that hold search?q=, each term of a URL once",
        "author": "@abrignoni, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2020-03-19",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Term Source says where a term was read. keyword_search_terms is the browser's own table, "
                 "whose term column Chromium calls the actual search term and whose keyword_id it calls the ID "
                 "of the TemplateURL "
                 "(https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/components/history/core/browser/url_database.cc#L570-L576); "
                 "a term stored for one URL under several keyword IDs is reported once. The source is "
                 "Chromium's; the sources of the other browsers were not examined. URL is a term read from a "
                 "URL that holds search?q= and reported only when the table does not hold the same term for "
                 "that URL. That text ends at the first ampersand or at a second search?q= and is decoded "
                 "once: a plus becomes a space and %2B becomes a plus. A fragment is kept when it comes before "
                 "an ampersand, and the marker may sit outside a query parameter. A URL of another form gives "
                 "no row unless the table names it. A row does not establish that the person typed the term. "
                 "Last Visit Time, Title and Visit Count are those of the URL. On the images in sample_data "
                 "every URL row came from galaxys10_a10 (6), pixel3_a12 (2), sharon_a13 (1) and sharon_a14 "
                 "(4). This artifact replaces Chromium - Keyword Search Terms, which reported the table alone. "
                 "Browser Name comes from the app package by a text match: brave, microsoft (shown as Edge), "
                 "opera and android.chrome; the app_sbrowser folder is shown as Samsung Internet, and any "
                 "other app by its package name, or Unknown when the path has none. Android User is the user "
                 "in the path (0 for data/data) and is blank for a file outside an app data folder.",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "search",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 14 rows",
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 54 rows",
            "cookbook_a11": "Android 11 | 14 rows",
            "dragna_pixel9a_a16": "Android 16 | 7 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 21 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 4 rows",
            "hc_pixel8pro_a17": "Android 17 | 1 row",
            "hickman_a13": "Android 13 | 5 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 3 rows",
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 12 rows",
            "pixel7a_a14": "Android 14 | 7 rows",
            "russell_a14": "Android 14 | 10 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 44 rows",
            "s20fe_a13": "Android 13 | 9 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 16 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 18 rows",
            "sharon_a13": "Android 13 | 30 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 27 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 8 rows",
        },
    },
    "get_chromeDownloads": {
        "name": "Chromium - Downloads",
        "description": "Rows of the downloads table of Chromium History databases: times, source URL chain, tab URL, "
                       "referrer, target path, type, stored state codes and sizes",
        "author": "@abrignoni, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2020-03-19",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Last Access (last_access_time) is downloads.last_access_time. Chromium sets it when the download is opened from the browser (https://github.com/chromium/chromium/blob/c23ff452476d1b6322d73b9b629420ef119d0388/components/download/internal/common/download_item_impl.cc#L738-L739), "
                 "so a blank does not show that the file was never opened. On sharon_a13 85 of the 87 Samsung Internet downloads are marked opened and have a blank time. The code of other browsers listed here "
                 "was not read. "
                 "Tab URL is the downloads.tab_url column, the page the download was started from. Source URL "
                 "Chain is the downloads_url_chains rows of the download in chain_index order, joined with ' "
                 "-> '. Chromium describes the first as the URL the request went to and the last as the URL "
                 "the data came from "
                 "(https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/components/history/core/browser/download_row.h#L41-L45). "
                 "Referrer is downloads.referrer, the URL that referred the download (download_row.h line 47), "
                 "and MIME Type is downloads.mime_type, which might be based on heuristics (line 70). On the "
                 "images in sample_data every download had a Source URL Chain, 14 of them with more than one "
                 "URL, and the 174 Samsung Internet rows with no Tab URL, on sharon_a13 and sharon_a14, all "
                 "had a Referrer. State, Danger Type and Interrupt Reason retain the stored downloads.state, "
                 "danger_type and interrupt_reason values without enum interpretation. They do not establish "
                 "completion, safety or user intent. Historical mapping research references (not verified "
                 "across browser versions): Chromium, 'components/history/core/browser/download_constants.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/history/core/browser/download_constants.h; "
                 "'download_interrupt_reason_values.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/download/public/common/download_interrupt_reason_values.h; "
                 "'download_row.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/history/core/browser/download_row.h#L58-L60. "
                 "ETag (as stored) and Last-Modified (as stored) are downloads.etag and "
                 "downloads.last_modified, which DownloadRow describes as the contents of the most recently "
                 "seen ETag and Last-Modified headers "
                 "(https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/components/history/core/browser/download_row.h#L82-L86). "
                 "The history schema migration from version 27 to 28 adds both columns as NOT NULL with an "
                 "empty default "
                 "(https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/components/history/core/browser/history_database.cc#L847-L850; "
                 "https://github.com/chromium/chromium/blob/030bb0851e6c8c0fdd53d2270d5ae905a9dbce07/components/history/core/browser/download_database.cc#L206-L208), "
                 "so on a History database from before that migration both are blank because the columns do "
                 "not exist (no registered image carries a database that old, so that path is not exercised), "
                 "and a blank on a later database means the column holds an empty string. The two as-stored "
                 "columns are reported as stored. Last-Modified reads the stored Last-Modified text as UTC "
                 "when it has the IMF-fixdate form, which RFC 9110 section 5.6.7 defines as UTC, marked by the "
                 "letters GMT (https://www.rfc-editor.org/rfc/rfc9110#section-5.6.7); text in another form "
                 "leaves it blank, and so does IMF-fixdate text with a second of 60 or a date that does not "
                 "exist. Every filled value on the tested images had that form. It is the time the server "
                 "reported for the file, not a time recorded by the device. On the tested images an ETag was "
                 "filled on 3 of 3 rows on adams_ss135dl_a13, 12 of 17 on cookbook_a11, 1 of 1 on hickman_a13, "
                 "2 of 4 on pixel7a_a14, 0 of 1 on russell_a14, 1 of 4 on s20fe_a13, 3 of 90 on sharon_a13, 4 "
                 "of 108 on sharon_a14 and 1 of 1 on userb2_a13, and Last-Modified on 3, 15, 1, 4, 0, 2, 89, "
                 "107 and 1 of those rows. Browser Name comes from the app package by a text match: brave, "
                 "microsoft (shown as Edge), opera and android.chrome; the app_sbrowser folder is shown as "
                 "Samsung Internet, and any other app by its package name, or Unknown when the path has none. "
                 "Android User is the user in the path (0 for data/data) and is blank for a file outside an "
                 "app data folder.",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 3 rows",
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 0 rows",
            "cookbook_a11": "Android 11 | 17 rows",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 1 row",
            "pixel7a_a14": "Android 14 | 4 rows",
            "russell_a14": "Android 14 | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 1 row",
            "s20fe_a13": "Android 13 | 4 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 0 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 2 rows",
            "sharon_a13": "Android 13 | 90 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 108 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 1 row",
        },
    },
    "get_chromeVisitAnnotations": {
        "name": "Chromium - Visit Annotations",
        "description": "One row per visit named in the content_annotations, context_annotations "
                       "or clusters_and_visits tables of Chromium History databases, with the "
                       "search terms, foreground time, page end reason, tab and window, and the "
                       "time Chromium kept in the visit's task ID.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads three tables of each History database that carry a visit ID, "
                 "content_annotations, context_annotations and clusters_and_visits "
                 "(CREATE TABLE statements in visit_annotations_database.cc lines 227 to 258, "
                 "https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/history/core/browser/visit_annotations_database.cc#L227-L258, "
                 "and 1559 to 1569), and gives one row per visit ID found in any of them. "
                 "Visit Time and a URL from the urls table are added when the visits table still "
                 "holds a row with that ID; Visits Row Present says whether it does, and is blank when "
                 "the database has no visits table. Visit Time is visits.visit_time, microseconds since "
                 "1601-01-01 UTC (visit_database.cc line 401 and sql/statement.cc lines 69 to 71, "
                 "https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/sql/statement.cc#L69-L71). Visits Row Present "
                 "held Yes on all 1,116 rows of the images in sample_data, so URL Source was urls on "
                 "every row. A "
                 "visit ID with no visits row, and the two fallbacks for its URL "
                 "(clusters_and_visits.normalized_url, then "
                 "content_annotations.search_normalized_url), are exercised only by the unit test "
                 "in test_chrome_visit_annotations.py. On emu_a15_kd_fsapi_s1_written Chrome's History "
                 "held 2 annotated visits (read directly with SQLite); after Chrome itself cleared the "
                 "last hour of history (emu_a15_kd_fsapi_s2_history_cleared) the three tables held no "
                 "rows, and neither did visits or urls. No image cleaned by another tool was "
                 "tested. "
                 "Task ID Time is context_annotations.task_id read as microseconds since "
                 "1601-01-01 UTC. When a tab records a visit, Chromium copies the task ID of the "
                 "navigation entry the tab had last committed, if there is one (history_tab_helper.cc "
                 "lines 326 to 335, "
                 "https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/chrome/browser/history/history_tab_helper.cc#L326-L335, "
                 "and task_tab_helper.cc lines 61 to 74), "
                 "and sets that ID once, when it is still -1, to the entry's timestamp since the "
                 "time origin in microseconds (task_tab_helper.cc lines 83 to 86, "
                 "https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/chrome/browser/complex_tasks/task_tab_helper.cc#L83-L86); "
                 "base::Time counts microseconds from 1601 "
                 "(https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/base/time/time.h#L539). "
                 "Several visits can share one Task ID Time. Of the 1,060 rows in sample_data that "
                 "have both times, Task ID Time was never later than Visit Time, was within one "
                 "second of it on 623, and was up to 388 days earlier on sharon_a14. A task_id of -1, the "
                 "table's default, is shown blank; no row in sample_data held it. Task ID Time is "
                 "also blank for a visit with no context_annotations row, as on 12 of the 107 rows "
                 "of anne_a15, and on all 5 rows of hickman_a13, whose Edge History database "
                 "(meta version 55) has a context_annotations table with no task_id, tab_id, "
                 "window_id or response_code column, so Tab ID, Window ID and Response Code (as "
                 "stored) are blank there too. "
                 "Search Terms, Alternative Title and Password State are content_annotations columns, "
                 "blank for a visit with no row there; Password State is named from url_row.h "
                 "(https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/history/core/browser/url_row.h#L240-L244). "
                 "Search Terms held a value on 66 of the 107 rows of anne_a15, and Alternative Title "
                 "on 2 rows of hc_pixel8pro_a16 and none elsewhere. "
                 "Foreground Duration (seconds) is total_foreground_duration and Seconds Since Last "
                 "Visit to URL is duration_since_last_visit, both written in microseconds "
                 "(visit_annotations_database.cc lines 361 to 365 and sql/statement.cc, "
                 "https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/sql/statement.cc#L344-L360) "
                 "and divided by one million here. history_types.h says the foreground duration is -1 "
                 "second when it was not recorded, and the time since the last visit is -1 second "
                 "when the user had not visited the URL before or the History service was unavailable "
                 "or slow to respond, and that a time over 30 days is recorded as 30 days "
                 "(https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/history/core/browser/history_types.h#L1008-L1028); "
                 "a negative value is shown blank. Both columns are also blank for a visit with no "
                 "context_annotations row. Page End Reason is named from page_end_reason.h "
                 "(https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/page_load_metrics/common/page_end_reason.h#L17-L62); "
                 "0, END_NONE, is also the value history_types.h gives the field before it is set, so "
                 "it does not show the page ended without a reason. Response Code (as stored) is the "
                 "HTTP status of the navigation, or 0 when the navigation had no response headers "
                 "(history_tab_helper.cc lines 285 to 290); 0 is also the column's default. Tab ID and Window ID are Chromium session "
                 "IDs, shown as stored, and blank when -1. Cluster ID and Cluster Interaction State "
                 "come from clusters_and_visits, the state named from history_types.h lines 1086 to "
                 "1093; that table's key is the cluster and visit pair, so a visit in several "
                 "clusters lists each, separated by commas, with one state per cluster in the same "
                 "order. Only samsungs20_a13 held clusters_and_visits rows: 9 Chrome visits, each in "
                 "one cluster, all kDefault (0); Cluster ID and Cluster Interaction State had no "
                 "value on any row of the other images. Not shown: browser_type, root_task_id, "
                 "parent_task_id, the context and content flags, visibility_score, floc_protected_score, the cluster score and engagement_score, categories, entities, "
                 "related_searches, page_topics_model_version, has_url_keyed_image, "
                 "url_for_deduping, url_for_display and page_language. "
                 "The source cited is Chromium's, at commit 4481a926e7a0232eef1826357fedf6ea61f945f2; "
                 "the sources of Brave, Edge, Opera and Samsung Internet were not examined. Samsung "
                 "Internet's History databases had the three tables with no rows on the 10 images in "
                 "sample_data that hold one. Browser Name is named as in Chromium - Web History, and Android User "
                 "is the user in the path (0 for data/data). Android User held 0 on every row "
                 "except on russell_a14 and russell_pixel6a_a13 (user 10) and samsungs20_a13 "
                 "(user 150). Each History database is read once per "
                 "Android user and storage class, and one that cannot be read is skipped.",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 28 rows",
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 107 rows",
            "cookbook_a11": "Android 11 | 53 rows",
            "dragna_pixel9a_a16": "Android 16 | 41 rows",
            "emu_a15_chrome_read_known_20261116": "Android 15 | Chrome 124.0.6367.219 | 8 rows",
            "emu_a15_kd_fsapi_s2_history_cleared": "Android 15 | Chrome 124.0.6367.219 | 0 rows (the tables held no rows after Chrome cleared the last hour of history)",
            "emu_a15_oss_v5": "Android 15 | com.android.chrome vc 733915533, com.brave.browser vc 429411704, org.cromite.cromite vc 777816802 | 12 rows",
            "falken_a326u_a13": "Android 13 | 1 row",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 0 rows (its History database has none of the three tables)",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 28 rows",
            "hc_pixel8pro_a17": "Android 17 | 22 rows",
            "hickman_a13": "Android 13 | 5 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 69 rows",
            "pixel3_a11": "Android 11 | com.android.chrome vc 418310183, com.microsoft.emmx vc 5059004, com.opera.browser vc 1905910604 | 0 rows (its History databases have none of the three tables)",
            "pixel7a_a14": "Android 14 | 39 rows",
            "russell_a14": "Android 14 | 41 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 169 rows",
            "s20fe_a13": "Android 13 | 18 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 12 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 54 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 67 rows",
            "sharon_a13": "Android 13 | 184 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 120 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 38 rows",
        },
    },
    "get_chromeVisitedLinks": {
        "name": "Chromium - Link History (visited_links)",
        "description": "Rows of the visited_links table of Chromium History databases: the link URL, "
                       "the top-level page a navigation to it started from, the frame URL that "
                       "started it, and how many visits share that URL, page and frame URL.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads the visited_links table of each History database; one row per row. While the "
                 "kPopulateVisitedLinkDatabase feature is on (its default, "
                 "https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/history/core/browser/features.cc#L75), "
                 "Chromium adds a row, or adds one to its visit_count, for each visit it records outside an "
                 "ephemeral context with a valid top-level URL and frame URL (history_backend.cc lines 288 to "
                 "302 and 1458 to 1485, "
                 "https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/history/core/browser/history_backend.cc#L1458-L1485). "
                 "Top-Level URL is the page the tab showed before the navigation. When there is none and the "
                 "navigation is a link, it is the opener's URL, or the URL at the root of the opener chain. "
                 "Frame URL is the origin that started the navigation, or the referrer when no origin was "
                 "given (history_tab_helper.cc lines 407 to 457, "
                 "https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/chrome/browser/history/history_tab_helper.cc#L407-L457). "
                 "Of the 380 rows in sample_data, 253 had a Frame URL that is a scheme and host followed by a "
                 "slash, and the other 127 a longer URL; which of the two cases wrote a row is not recorded. "
                 "URL ID is link_url_id, the ID of the link URL's row in the urls table "
                 "(visited_link_database.cc lines 16 to 26, "
                 "https://github.com/chromium/chromium/blob/4481a926e7a0232eef1826357fedf6ea61f945f2/components/history/core/browser/visited_link_database.cc#L16-L26), "
                 "and Link URL is that row's URL, blank when the urls table no longer holds the row. It was "
                 "found on every row in sample_data, so a blank Link URL is exercised only by the unit test in "
                 "test_chrome_visit_annotations.py. Visit Count is the number of visits that share the link "
                 "URL, Top-Level URL and Frame URL. The table records no time. The source cited is Chromium's, "
                 "at commit 4481a926e7a0232eef1826357fedf6ea61f945f2; the sources of Brave, Edge, Opera and "
                 "Samsung Internet were not examined, and Samsung Internet rows were found on anne_a15, "
                 "hc_pixel8pro_a16, hc_pixel8pro_a17, sharon_a14 and samsung_a166u_a16_known_20261116. History "
                 "databases without a visited_links table, as on russell_pixel6a_a13, sharon_a13 and "
                 "hickman_a13, give no rows. Browser Name and Android User are as in Chromium - Visit "
                 "Annotations; Android User held 0 on every row except the 15 Brave rows of samsungs20_a13 "
                 "(user 150).",
        "paths": ('*/app_chrome/Default/History*', '*/app_sbrowser/Default/History*', '*/app_opera/History*', '*/app_webview/Default/History*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "link",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | 23 rows",
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 69 rows",
            "cookbook_a11": "Android 11 | 23 rows",
            "dragna_pixel9a_a16": "Android 16 | 35 rows",
            "emu_a15_chrome_read_known_20261116": "Android 15 | Chrome 124.0.6367.219 | 1 row",
            "emu_a15_kd_fsapi_s2_history_cleared": "Android 15 | Chrome 124.0.6367.219 | 0 rows (the table held no rows after Chrome cleared the last hour of history)",
            "emu_a15_oss_v5": "Android 15 | com.android.chrome vc 733915533, com.brave.browser vc 429411704, org.cromite.cromite vc 777816802 | 0 rows (its visited_links tables held no rows)",
            "falken_a326u_a13": "Android 13 | 0 rows (its visited_links tables held no rows)",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 0 rows (its History database has no visited_links table)",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 17 rows",
            "hc_pixel8pro_a17": "Android 17 | 13 rows",
            "hickman_a13": "Android 13 | 0 rows (its History databases have no visited_links table)",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 26 rows",
            "pixel3_a11": "Android 11 | com.android.chrome vc 418310183, com.microsoft.emmx vc 5059004, com.opera.browser vc 1905910604 | 0 rows (its History databases have no visited_links table)",
            "pixel7a_a14": "Android 14 | 10 rows",
            "russell_a14": "Android 14 | 2 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 0 rows (its History databases have no visited_links table)",
            "s20fe_a13": "Android 13 | 12 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 1 row",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133, com.sec.android.app.sbrowser vc 1290059502 | 32 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 28 rows",
            "sharon_a13": "Android 13 | 0 rows (its History databases have no visited_links table)",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 81 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 7 rows",
        },
    }
}

import datetime
import re
import sqlite3
import urllib.parse

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, does_column_exist_in_db, artifact_processor
from scripts.artifacts.storagePathViews import user_files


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

_HTTP_DATE = re.compile(r'^(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun), (\d{2}) '
                        r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) (\d{4}) '
                        r'(\d{2}):(\d{2}):(\d{2}) GMT$')
_MONTHS = ('Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec')


def _http_date_to_utc(value):
    '''An HTTP date in the RFC 9110 IMF-fixdate form, which is always GMT, as UTC; else blank.'''
    match = _HTTP_DATE.match(value) if isinstance(value, str) else None
    if not match:
        return ''
    day, month, year, hour, minute, second = match.groups()
    try:
        return datetime.datetime(int(year), _MONTHS.index(month) + 1, int(day), int(hour), int(minute),
                                 int(second), tzinfo=datetime.timezone.utc)
    except ValueError:
        return ''


def browser_label(file_name):
    """The browser that wrote a file: get_browser_name, with Samsung Internet by its own name."""
    if _app_folder(file_name)[1] == 'app_sbrowser':
        return 'Samsung Internet'
    return get_browser_name(file_name)


def _history_files(context):
    '''Yield (file_found, browser_name, Android user) for the real History DBs, skipping mirrors.'''
    for file_found, user in user_files(context, 'History'):
        if file_found.find('.magisk') >= 0 and file_found.find('mirror') >= 0:
            continue  # Skip mirror, it should be duplicate data
        yield file_found, browser_label(file_found), user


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
    file instead of ending the whole artifact, or the rows read before a
    damaged page stopped the query. A History file left with a
    non-empty rollback journal is the case seen in practice: SQLite has to
    write to replay and clear the journal, which a read-only handle cannot do.
    '''
    db = open_sqlite_db_readonly(file_found)
    if db is None:
        return None
    rows = []
    try:
        for row in db.execute(query):
            rows.append(row)
        return rows
    except sqlite3.Error as ex:
        logfunc(f'Unable to read {browser_name} history in {file_found}: {ex}'
                + (f' ({len(rows)} rows read before that are reported)' if rows else ''))
        return rows or None
    finally:
        db.close()


@artifact_processor
def get_chrome(context):
    all_data = []
    data_headers = ['Last Visit Time', 'URL', 'Title', 'Visit Count', 'Typed Count', 'ID', 'Hidden']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']
    report_files = []

    for file_found, browser_name, user in _history_files(context):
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
            all_data.extend([row + (browser_name, user) for row in data_list])
        else:
            logfunc(f'No {browser_name} - Web History data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def get_chromeWebVisits(context):
    all_data = []
    data_headers = ['Visit Timestamp', 'URL', 'Title', 'Duration', 'Transition (As Stored)', 'Core Transition Interpretation', 'Qualifier(s)', 'Visit Source', 'From Visit URL']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']
    report_files = []

    for file_found, browser_name, user in _history_files(context):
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
            all_data.extend([row + (browser_name, user) for row in data_list])
        else:
            logfunc(f'No {browser_name} - Web Visits data available')

    return all_data_headers, all_data, '\n'.join(report_files)


def _url_search_term(url):
    """The text after search?q= in a URL, up to the next ampersand, decoded."""
    search = re.split(r'search\?q=', url, flags=re.IGNORECASE | re.ASCII)[1].split('&')[0]
    return urllib.parse.unquote_plus(search)


@artifact_processor
def get_chromeSearchTerms(context):
    all_data = []
    all_data_headers = [('Last Visit Time', 'datetime'), 'Search Term', 'URL', 'Title', 'Visit Count',
                        'Term Source', 'Browser Name', 'Android User']
    report_files = []

    for file_found, browser_name, user in _history_files(context):
        # The browser can store one term of one URL under several search engine IDs.
        stored = _history_rows(file_found, browser_name, '''
        SELECT DISTINCT urls.id, urls.last_visit_time, keyword_search_terms.term, urls.url, urls.title,
               urls.visit_count
        FROM keyword_search_terms, urls
        WHERE keyword_search_terms.url_id = urls.id
        ''') if _history_has_table(file_found, 'keyword_search_terms') else []
        in_url = _history_rows(file_found, browser_name, '''
        SELECT id, last_visit_time, url, title, visit_count
        FROM urls
        WHERE url like '%search?q=%'
        ''')
        if stored is None and in_url is None:
            continue
        report_files.append(file_found)

        rows = [(*r[1:], 'keyword_search_terms') for r in stored or []]
        known = {(r[0], r[2]) for r in stored or []}
        for url_id, visited, url, title, count in in_url or []:
            term = _url_search_term(url)
            if (url_id, term) not in known:
                rows.append((visited, term, url, title, count, 'URL'))
        if rows:
            all_data.extend((_webkit_to_utc(r[0]), *r[1:], browser_name, user) for r in rows)
        else:
            logfunc(f'No {browser_name} - Search Terms data available')

    return all_data_headers, all_data, '\n'.join(report_files)


@artifact_processor
def get_chromeDownloads(context):
    all_data = []
    data_headers = ['Start Time', 'End Time', 'Last Access (last_access_time)', 'Last-Modified', 'Source URL Chain', 'Tab URL',
                    'Referrer', 'Target Path', 'MIME Type', 'State (as stored)',
                    'Danger Type (as stored)', 'Interrupt Reason (as stored)', 'Opened?', 'Received Bytes', 'Total Bytes',
                    'ETag (as stored)', 'Last-Modified (as stored)']
    lava_data_headers = data_headers.copy()
    for i in (0, 1, 2, 3):
        lava_data_headers[i] = (lava_data_headers[i], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']
    report_files = []

    for file_found, browser_name, user in _history_files(context):
        # older chrome db (32) lacks last_access_time; pre-v65 lacks tab_url
        last_access_sel = 'last_access_time' if does_column_exist_in_db(file_found, 'downloads', 'last_access_time') else "'' as last_access_time"
        tab_url_sel = 'tab_url' if does_column_exist_in_db(file_found, 'downloads', 'tab_url') else "'' as tab_url"
        # etag and last_modified arrive with history schema 28
        etag_sel = 'etag' if does_column_exist_in_db(file_found, 'downloads', 'etag') else "'' as etag"
        last_modified_sel = ('last_modified' if does_column_exist_in_db(file_found, 'downloads', 'last_modified')
                             else "'' as last_modified")

        referrer_sel = 'referrer' if does_column_exist_in_db(file_found, 'downloads', 'referrer') else "'' as referrer"
        mime_sel = 'mime_type' if does_column_exist_in_db(file_found, 'downloads', 'mime_type') else "'' as mime_type"
        chains = {}
        if _history_has_table(file_found, 'downloads_url_chains'):
            for download_id, url in _history_rows(file_found, browser_name, '''
                    SELECT id, url FROM downloads_url_chains ORDER BY id, chain_index''') or []:
                chains.setdefault(download_id, []).append(url or '')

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
        {last_modified_sel},
        {referrer_sel},
        {mime_sel},
        id
        FROM downloads
        ''')
        if rows is None:
            continue
        report_files.append(file_found)

        data_list = []
        for r in rows:
            data_list.append((_webkit_to_utc(r[0]), _webkit_to_utc(r[1]), _webkit_to_utc(r[2]),
                              _http_date_to_utc(r[12]), ' -> '.join(chains.get(r[15], [])), r[3], r[13],
                              r[4], r[14], r[5], r[6], r[7], r[8], r[9], r[10], r[11] or '', r[12] or ''))

        if data_list:
            all_data.extend([row + (browser_name, user) for row in data_list])
        else:
            logfunc(f'No {browser_name} - Downloads data available')

    return all_data_headers, all_data, '\n'.join(report_files)


# components/history/core/browser/url_row.h, lines 240 to 244.
_PASSWORD_STATES = {0: 'kUnknown', 1: 'kNoPasswordField', 2: 'kHasPasswordField'}
# components/page_load_metrics/common/page_end_reason.h, lines 17 to 62.
_PAGE_END_REASONS = {
    0: 'END_NONE', 1: 'END_RELOAD', 2: 'END_FORWARD_BACK', 3: 'END_CLIENT_REDIRECT',
    4: 'END_NEW_NAVIGATION', 5: 'END_STOP', 6: 'END_CLOSE', 7: 'END_PROVISIONAL_LOAD_FAILED',
    8: 'END_RENDER_PROCESS_GONE', 9: 'END_OTHER', 10: 'END_HIDDEN',
    11: 'END_APP_ENTER_BACKGROUND',
}
# components/history/core/browser/history_types.h, lines 1086 to 1093.
_INTERACTION_STATES = {0: 'kDefault', 1: 'kHidden', 2: 'kDone'}

_CONTENT_COLUMNS = ('visit_id', 'search_terms', 'search_normalized_url', 'alternative_title',
                    'password_state')
_CONTEXT_COLUMNS = ('visit_id', 'task_id', 'total_foreground_duration',
                    'duration_since_last_visit', 'page_end_reason', 'response_code', 'tab_id',
                    'window_id')
_CLUSTER_VISIT_COLUMNS = ('visit_id', 'cluster_id', 'normalized_url', 'interaction_state')


def _table_columns(db, table):
    """The column names of `table`, or an empty set when it does not exist."""
    return {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}


def _select_list(present, wanted):
    """A SELECT list naming each wanted column, with NULL for any the table lacks."""
    return ', '.join(column if column in present else f'NULL AS {column}' for column in wanted)


def _enum_label(names, value):
    """'NAME (n)' for a stored enum value, 'unknown (n)' when the value is not in `names`."""
    if value is None or value == '':
        return ''
    try:
        number = int(value)
    except (TypeError, ValueError):
        return str(value)
    return f"{names.get(number, 'unknown')} ({number})"


def _chromium_time(value):
    """Microseconds since 1601-01-01 UTC as a datetime, '' for a missing, zero, negative or out of range value."""
    try:
        microseconds = int(value)
    except (TypeError, ValueError):
        return ''
    if microseconds <= 0:
        return ''
    try:
        return _webkit_to_utc(microseconds)
    except OverflowError:
        return ''


def _recorded_seconds(microseconds):
    """A TimeDelta column in seconds. Blank for a negative value, which includes Chromium's -1 second, and for a missing one.

    A value that is not an integer is returned as stored.
    """
    if microseconds is None or microseconds == '':
        return ''
    try:
        number = int(microseconds)
    except (TypeError, ValueError):
        return str(microseconds)
    return '' if number < 0 else number / 1_000_000


def _session_id(value):
    """A SessionID as stored, blank for the -1 the table defaults to."""
    if value is None or value == '':
        return ''
    try:
        return '' if int(value) == -1 else value
    except (TypeError, ValueError):
        return str(value)


def _rows_by_visit(db, table, wanted):
    present = _table_columns(db, table)
    if 'visit_id' not in present:
        return {}
    return {row[0]: row[1:] for row in
            db.execute(f'SELECT {_select_list(present, wanted)} FROM "{table}"')}


def _clusters_by_visit(db):
    """Visit ID to (cluster IDs, normalized URL, interaction states); a visit can be in several."""
    present = _table_columns(db, 'clusters_and_visits')
    if 'visit_id' not in present:
        return {}
    clusters = {}
    for visit_id, cluster_id, normalized_url, interaction in db.execute(
            f'SELECT {_select_list(present, _CLUSTER_VISIT_COLUMNS)} FROM clusters_and_visits '
            f'ORDER BY visit_id, cluster_id'):
        ids, url, states = clusters.setdefault(visit_id, ([], normalized_url, []))
        ids.append('' if cluster_id is None else str(cluster_id))
        states.append(_enum_label(_INTERACTION_STATES, interaction))
        if not url and normalized_url:
            clusters[visit_id] = (ids, normalized_url, states)
    return {visit_id: (', '.join(ids), url, ', '.join(states))
            for visit_id, (ids, url, states) in clusters.items()}


def read_visit_annotations(db):
    """One row per visit ID in the three annotation tables, or None when none of them exists."""
    if not (_table_columns(db, 'content_annotations') or _table_columns(db, 'context_annotations')
            or _table_columns(db, 'clusters_and_visits')):
        return None
    content = _rows_by_visit(db, 'content_annotations', _CONTENT_COLUMNS)
    context_rows = _rows_by_visit(db, 'context_annotations', _CONTEXT_COLUMNS)
    clustered = _clusters_by_visit(db)
    visit_ids = sorted(set(content) | set(context_rows) | set(clustered))
    if not visit_ids:
        return []
    has_visits = bool(_table_columns(db, 'visits'))
    visits = {}
    if has_visits:
        url_join = 'LEFT JOIN urls ON urls.id = visits.url' if _table_columns(db, 'urls') else ''
        url_column = 'urls.url' if url_join else 'NULL'
        visits = {row[0]: row[1:] for row in db.execute(
            f'SELECT visits.id, visits.visit_time, {url_column} FROM visits {url_join}')}
    rows = []
    for visit_id in visit_ids:
        search_terms, search_url, alternative_title, password_state = content.get(
            visit_id, (None,) * 4)
        (task_id, foreground, since_last, end_reason, response_code, tab_id,
         window_id) = context_rows.get(visit_id, (None,) * 7)
        cluster_ids, normalized_url, interaction = clustered.get(visit_id, (None,) * 3)
        visit_row = visits.get(visit_id)
        visit_time, url = visit_row if visit_row else (None, None)
        if url:
            url_source = 'urls'
        elif normalized_url:
            url, url_source = normalized_url, 'clusters_and_visits.normalized_url'
        elif search_url:
            url, url_source = search_url, 'content_annotations.search_normalized_url'
        else:
            url, url_source = '', ''
        if has_visits:
            present = 'Yes' if visit_row else 'No'
        else:
            present = ''
        rows.append((_chromium_time(visit_time), _chromium_time(task_id), url, url_source,
                     search_terms or '', alternative_title or '',
                     _enum_label(_PASSWORD_STATES, password_state),
                     _recorded_seconds(foreground), _recorded_seconds(since_last),
                     _enum_label(_PAGE_END_REASONS, end_reason),
                     '' if response_code is None else response_code,
                     _session_id(tab_id), _session_id(window_id), cluster_ids or '',
                     interaction or '', present, visit_id))
    return rows


def read_visited_links(db):
    """The visited_links rows with the link URL where urls still holds it, or None."""
    if not _table_columns(db, 'visited_links'):
        return None
    url_join = ('LEFT JOIN urls ON urls.id = visited_links.link_url_id'
                if _table_columns(db, 'urls') else '')
    url_column = 'urls.url' if url_join else 'NULL'
    rows = db.execute(
        f'SELECT visited_links.id, visited_links.link_url_id, {url_column}, '
        f'visited_links.top_level_url, visited_links.frame_url, visited_links.visit_count '
        f'FROM visited_links {url_join} ORDER BY visited_links.id').fetchall()
    return [(url or '', top_level_url, frame_url, visit_count, link_url_id, row_id)
            for row_id, link_url_id, url, top_level_url, frame_url, visit_count in rows]


def _history_store_rows(context, label, reader):
    """Rows from every History database, one per Android user and storage class."""
    data_list = []
    sources = []
    for file_found, browser_name, user in _history_files(context):
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            rows = reader(db)
        except sqlite3.Error as ex:
            logfunc(f'{label}: could not read {context.get_relative_path(file_found)}: {ex}')
            continue
        finally:
            db.close()
        if rows is None:
            continue
        sources.append(file_found)
        data_list.extend(row + (browser_name, user) for row in rows)
    return data_list, '\n'.join(sources)


@artifact_processor
def get_chromeVisitAnnotations(context):
    data_list, sources = _history_store_rows(context, 'Chromium - Visit Annotations',
                                             read_visit_annotations)
    data_headers = (('Visit Time', 'datetime'), ('Task ID Time', 'datetime'), 'URL',
                    'URL Source', 'Search Terms', 'Alternative Title', 'Password State',
                    'Foreground Duration (seconds)', 'Seconds Since Last Visit to URL',
                    'Page End Reason', 'Response Code (as stored)', 'Tab ID', 'Window ID',
                    'Cluster ID', 'Cluster Interaction State', 'Visits Row Present',
                    'Visit ID', 'Browser Name', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_chromeVisitedLinks(context):
    data_list, sources = _history_store_rows(context, 'Chromium - Link History',
                                             read_visited_links)
    data_headers = ('Link URL', 'Top-Level URL', 'Frame URL', 'Visit Count', 'URL ID',
                    'Visited Link ID', 'Browser Name', 'Android User')
    return data_headers, data_list, sources
