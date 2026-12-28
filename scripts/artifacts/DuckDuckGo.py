__artifacts_v2__ = {
    "duckduckgo_bookmarks": {
        "name": "DuckDuckGo - Bookmarks",
        "description": "Parses DuckDuckGo Bookmarks",
        "author": "Damien Attoe {damien.attoe@spyderforensics.com}, @AlexisBrignoni, Codex",
        "creation_date": "2025-05-21",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Tested by the module author on app version 5.237.0 (3 June 2025). The two images listed in sample_data produced no rows, so the query is not exercised on registered data.",
        "paths": ('*/com.duckduckgo.mobile.android/databases/app.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "bookmark",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 0 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 0 rows",
        }
    },
    "duckduckgo_favorites": {
        "name": "DuckDuckGo - Favorited Sites",
        "description": "Parses DuckDuckGo favorite Sites",
        "author": "Damien Attoe {damien.attoe@spyderforensics.com}, @AlexisBrignoni, Codex",
        "creation_date": "2025-05-30",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Tested by the module author on app version 5.237.0 (3 June 2025). The two images listed in sample_data produced no rows, so the query is not exercised on registered data.",
        "paths": ('*/com.duckduckgo.mobile.android/databases/app.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "star",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 0 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 0 rows",
        }
    },
    "duckduckgo_history": {
        "name": "DuckDuckGo - Web Browser History",
        "description": "Parses DuckDuckGo Web Browsing History",
        "author": "Damien Attoe {damien.attoe@spyderforensics.com}, @AlexisBrignoni, Codex",
        "creation_date": "2025-05-21",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": (
            "Tested by the module author on app version 5.237.0 (3 June 2025). Visit Date "
            "is the stored visits_list.timestamp string as recorded, reported as text "
            "and not as a UTC date and time, because the store records no time zone "
            "for it. "
            "DuckDuckGo's DatabaseDateFormatter.timestamp formats a LocalDateTime with "
            "the pattern yyyy-MM-dd'T'HH:mm:ss and takes LocalDateTime.now() when no "
            "value is passed, so the string is a wall clock reading with no zone "
            "written beside it ("
            "https://github.com/duckduckgo/Android/blob/b523dd8fd563ecc7248a14a8dfa9245371343055/common/common-utils/src/main/java/com/duckduckgo/common/utils/formatters/time/DatabaseDateFormatter.kt#L30-L42"
            "). "
            "The history writer passes LocalDateTime.now() ("
            "https://github.com/duckduckgo/Android/blob/b523dd8fd563ecc7248a14a8dfa9245371343055/history/history-impl/src/main/java/com/duckduckgo/history/impl/HistoryRepository.kt#L76-L83"
            "; "
            "https://github.com/duckduckgo/Android/blob/b523dd8fd563ecc7248a14a8dfa9245371343055/history/history-impl/src/main/java/com/duckduckgo/history/impl/store/HistoryDao.kt#L43-L61"
            "). That source was read at one commit of the develop branch, which may be "
            "newer than the app versions on the images in sample_data. Every stored "
            "value on those images has the shape YYYY-MM-DDTHH:MM:SS. Which zone the device was set to when a value was "
            "written is not recorded in this table. "
            "History Type shows the stored isSerp flag as 'DuckDuckGo Search' for "
            "1 and 'Web Page Visit' for 0. Opened As Custom Tab is Yes when the stored tab "
            "id begins with CustomTab-, the prefix the app gives a page opened in its Custom "
            "Tab window, which Android lets other apps use to show a web page without the "
            "person switching to the browser ("
            "https://github.com/duckduckgo/Android/blob/a0a368cfe1fa01dc84df0c8b86f2d4c0963f42a1/app/src/main/java/com/duckduckgo/app/browser/customtabs/CustomTabViewModel.kt#L44"
            " and #L72). It is No for any other stored id and blank when the row has no tab id "
            "or the app version has no tab id column. The app that opened the page is not in "
            "this table."
        ),
        "paths": ('*/com.duckduckgo.mobile.android/databases/history.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "globe",
        "sample_data": {
            "emu_a15_oss_v6": "Android 15 | com.duckduckgo.mobile.android | 7 rows",
            "emu_a15_oss_v7": "Android 15 | com.duckduckgo.mobile.android | 7 rows",
            "emu_a15_oss_v9": "Android 15 | com.duckduckgo.mobile.android | 7 rows",
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 12 rows",
            "hc_pixel8pro_a17": "Android 17 | com.duckduckgo.mobile.android | 10 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 12 rows",
        }
    },
    "duckduckgo_opentabs": {
        "name": "DuckDuckGo - Open Tabs",
        "description": "Parses DuckDuckGo Open Tab Information",
        "author": "Damien Attoe {damien.attoe@spyderforensics.com}, @AlexisBrignoni, Codex",
        "creation_date": "2025-05-21",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": (
            "Tested on version 5.255.0 (Oct, 31st 2025). Cached Tab Preview Time (UTC) is "
            "decoded from the tab preview file name, which is a number read as a Unix time in "
            "milliseconds; that reading is not documented and the file name is its only "
            "basis. It is rendered in UTC. Tab Last Accessed is the stored "
            "tabs.lastAccessTime string as recorded, reported as text and not as a UTC "
            "date and time, because the store records no time zone for it. "
            "DuckDuckGo's DatabaseDateFormatter.timestamp formats a LocalDateTime with "
            "the pattern yyyy-MM-dd'T'HH:mm:ss and takes LocalDateTime.now() when no "
            "value is passed, so the string is a wall clock reading with no zone "
            "written beside it ("
            "https://github.com/duckduckgo/Android/blob/b523dd8fd563ecc7248a14a8dfa9245371343055/common/common-utils/src/main/java/com/duckduckgo/common/utils/formatters/time/DatabaseDateFormatter.kt#L30-L42"
            "). "
            "The tab writer passes LocalDateTime.now() through a converter that calls "
            "that function ("
            "https://github.com/duckduckgo/Android/blob/b523dd8fd563ecc7248a14a8dfa9245371343055/common/common-utils/src/main/java/com/duckduckgo/common/utils/CurrentTimeProvider.kt#L39"
            "; "
            "https://github.com/duckduckgo/Android/blob/b523dd8fd563ecc7248a14a8dfa9245371343055/app/src/main/java/com/duckduckgo/app/tabs/model/TabDataRepository.kt#L331-L333"
            "; "
            "https://github.com/duckduckgo/Android/blob/b523dd8fd563ecc7248a14a8dfa9245371343055/browser-api/src/main/java/com/duckduckgo/app/tabs/model/TabEntitiy.kt#L65-L67"
            "). That source was read at one commit of the develop branch, which may be "
            "newer than the app versions on the images in sample_data. On "
            "hc_pixel8pro_a16 both tabs store a Tab Last Accessed value 4 hours "
            "behind that tab's Cached Tab Preview Time (UTC), to within 2 seconds, so "
            "on that image the stored value is not a UTC reading. Which zone the "
            "device was set to when a value was written is not recorded in this "
            "table. Tab Last Accessed is reported as 'Unavailable' on versions "
            "whose tabs table has no lastAccessTime column, which is the case on "
            "pixel7a_a14."
        ),
        "paths": (
            '*/com.duckduckgo.mobile.android/databases/app.db*',
            '*/com.duckduckgo.mobile.android/cache/tabPreviews/*/*.jpg'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "book",
        "sample_data": {
            "emu_a15_oss_v6": "Android 15 | com.duckduckgo.mobile.android | 3 rows",
            "emu_a15_oss_v7": "Android 15 | com.duckduckgo.mobile.android | 3 rows",
            "emu_a15_oss_v9": "Android 15 | com.duckduckgo.mobile.android | 3 rows",
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 2 rows",
            "hc_pixel8pro_a17": "Android 17 | com.duckduckgo.mobile.android | 3 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 3 rows",
        }
    },
    "duckduckgo_fireproof": {
        "name": "DuckDuckGo - FireProof Sites",
        "description": "Parses DuckDuckGo FireProof Sites",
        "author": "Damien Attoe {damien.attoe@spyderforensics.com}, @AlexisBrignoni, Codex",
        "creation_date": "2025-11-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Tested by the module author on app version 5.255.0 (31 October 2025). The two images listed in sample_data produced no rows, so the query is not exercised on registered data.",
        "paths": ('*/com.duckduckgo.mobile.android/databases/app.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "globe",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 0 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 0 rows",
        }
    },
    "duckduckgo_downloads": {
        "name": "DuckDuckGo - Downloads",
        "description": "Parses DuckDuckGo Downloads",
        "author": "Damien Attoe {damien.attoe@spyderforensics.com}, @AlexisBrignoni, Codex",
        "creation_date": "2025-11-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Tested by the module author on app version 5.255.0 (31 October 2025). The two images listed in sample_data produced no rows, so the query is not exercised on registered data. Reference: DuckDuckGo Android, 'DownloadStatus (STARTED=0, FINISHED=1)', https://github.com/duckduckgo/Android/blob/ce9fb1ffde1f76cea97f78bbc97fab05e5e74ea9/downloads/downloads-store/src/main/java/com/duckduckgo/downloads/store/DownloadStatus.kt#L20-L21. Download Date is the stored downloads.createdAt string as recorded, reported as text and not as a UTC date and time, because the store records no time zone for it. The app's DownloadEntity gives createdAt the default DatabaseDateFormatter.timestamp() (https://github.com/duckduckgo/Android/blob/b523dd8fd563ecc7248a14a8dfa9245371343055/downloads/downloads-store/src/main/java/com/duckduckgo/downloads/store/DownloadEntity.kt#L32), which formats LocalDateTime.now() with the pattern yyyy-MM-dd'T'HH:mm:ss, a wall clock reading with no zone written beside it (https://github.com/duckduckgo/Android/blob/b523dd8fd563ecc7248a14a8dfa9245371343055/common/common-utils/src/main/java/com/duckduckgo/common/utils/formatters/time/DatabaseDateFormatter.kt#L30-L42). That source was read at one commit of the develop branch. Neither image in sample_data holds a downloads row, so the stored shape was not observed.",
        "paths": ('*/com.duckduckgo.mobile.android/databases/downloads.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "download",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 0 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 0 rows",
        }
    },
    "duckduckgo_thumbnails": {
        "name": "DuckDuckGo - Tab Thumbnails",
        "description": "Parses DuckDuckGo Tab thumbnail Information",
        "author": "@abrignoni & @stark4n6, @AlexisBrignoni, Codex",
        "creation_date": "2022-05-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": (
            "Timestamp (UTC) is decoded from the thumbnail file name, which is a number read "
            "as a Unix time in milliseconds; that reading is not documented and the "
            "file name is its only basis. It is rendered in UTC. Referenced In Tabs Table "
            "records whether the file name appears in the tabs table of app.db; it describes "
            "that reference only and does not establish whether a tab is open or closed. "
            "A nonnumeric or out-of-range file name is retained with a blank timestamp and logged."
        ),
        "paths": (
            '*/com.duckduckgo.mobile.android/cache/tabPreviews/*/*.jpg',
            '*/com.duckduckgo.mobile.android/databases/app.db*'),
        "output_types": ["html", "tsv", "timeline", "lava"],
        "artifact_icon": "photo",
        "sample_data": {
            "emu_a15_oss_v6": "Android 15 | com.duckduckgo.mobile.android | 1 row",
            "emu_a15_oss_v7": "Android 15 | com.duckduckgo.mobile.android | 1 row",
            "emu_a15_oss_v9": "Android 15 | com.duckduckgo.mobile.android | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 5 rows",
            "hc_pixel8pro_a17": "Android 17 | com.duckduckgo.mobile.android | 7 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 5 rows",
        }
    },
    "duckduckgo_duckai": {
        "name": "DuckDuckGo - Duck AI",
        "description": "Parses Duck AI conversations stored in the WebView Local Storage LevelDB",
        "author": "Damien Attoe {damien.attoe@spyderforensics.com}, @AlexisBrignoni, Codex",
        "creation_date": "2025-11-13",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Tested by the module author on app version 5.255.0 (31 October 2025). The two images listed in sample_data produced no rows, so the reader is not exercised on registered data.",
        "paths": ('*com.duckduckgo.mobile.android/app_webview/Default/Local Storage/leveldb/*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "message",
        "sample_data": {
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 0 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 0 rows",
        }
    },
    "duckduckgo_tab_pages": {
        "name": "DuckDuckGo - Pages In Open Tabs",
        "description": "Pages saved from the back and forward list of DuckDuckGo tabs that have a stored WebView session, with the time each was last loaded",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Read from the webview_sessions table of app.db, one row per page saved from a tab's back "
                 "and forward list. Chromium writes the newest pages first and can stop at a size limit or "
                 "leave out the forward pages, so older or forward pages can be missing. The app deletes "
                 "the record when the tab row is deleted. The stored value is an Android Bundle holding "
                 "the state the Chromium WebView wrote.\n"
                 "Load Time is the page's timestamp, which Chromium describes as the time the last known "
                 "navigation to it completed, so a reload replaces it. The value is microseconds since "
                 "1601-01-01 UTC. Tab Saved Time is when the app wrote the tab's session record. Position "
                 "counts from the oldest saved page, and Current Page marks the one the tab was on. Status "
                 "Code is the HTTP status. The page state, which can hold form data, is not reported. A "
                 "record that does not follow the format is skipped and logged. Format versions 20151204 "
                 "and 20260226 were read from the tested images, 20130814 and 20250213 from constructed "
                 "records only. The DuckDuckGo source was read at one commit of the develop branch, which "
                 "may be newer than the app versions on the images in sample_data.\n"
                 "References: DuckDuckGo Android, RoomWebViewSessionStorage.kt, "
                 "https://github.com/duckduckgo/Android/blob/a0a368cfe1fa01dc84df0c8b86f2d4c0963f42a1/app/src/main/java/com/duckduckgo/app/browser/session/RoomWebViewSessionStorage.kt#L42-L58; "
                 "WebViewSessionEntity.kt, "
                 "https://github.com/duckduckgo/Android/blob/a0a368cfe1fa01dc84df0c8b86f2d4c0963f42a1/app-database/src/main/java/com/duckduckgo/app/browser/session/WebViewSessionEntity.kt#L24-L34; "
                 "Chromium, state_serializer.cc, "
                 "https://chromium.googlesource.com/chromium/src/+/81d0dfcc24c9892cf47bd57326b7c49d155afca1/android_webview/browser/state_serializer.cc#157; "
                 "base/time/time.h, "
                 "https://chromium.googlesource.com/chromium/src/+/81d0dfcc24c9892cf47bd57326b7c49d155afca1/base/time/time.h#539; "
                 "navigation_entry.h, "
                 "https://chromium.googlesource.com/chromium/src/+/81d0dfcc24c9892cf47bd57326b7c49d155afca1/content/public/browser/navigation_entry.h#209.",
        "paths": ('*/com.duckduckgo.mobile.android/databases/app.db*',),
        "output_types": "standard",
        "artifact_icon": "layers",
        "sample_data": {
            "emu_a15_oss_v6": "Android 15 | com.duckduckgo.mobile.android | 4 rows",
            "emu_a15_oss_v7": "Android 15 | com.duckduckgo.mobile.android | 4 rows",
            "emu_a15_oss_v9": "Android 15 | com.duckduckgo.mobile.android | 4 rows",
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.duckduckgo.mobile.android | 2 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 0 rows",
        },
    },
    "duckduckgo_days_used": {
        "name": "DuckDuckGo - Days Used",
        "description": "Days on which the DuckDuckGo app came to the screen",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Read from the app_days_used table of app.db. The app adds the day when it comes to the "
                 "screen, using the current date in the time zone the app process held, so Day is a local "
                 "date and no time or time zone is stored. It keeps one row per day and does not count how "
                 "often the app was opened. A day can also be added when another app shows a page in a "
                 "DuckDuckGo Custom Tab. The DuckDuckGo source was read at one commit of the develop "
                 "branch, which may be newer than the app versions on the images in sample_data. "
                 "References: DuckDuckGo Android, AppDaysUsedRecorder.kt, "
                 "https://github.com/duckduckgo/Android/blob/a0a368cfe1fa01dc84df0c8b86f2d4c0963f42a1/app/src/main/java/com/duckduckgo/app/usage/app/AppDaysUsedRecorder.kt#L40-L45; "
                 "AppDaysUsedEntity.kt, "
                 "https://github.com/duckduckgo/Android/blob/a0a368cfe1fa01dc84df0c8b86f2d4c0963f42a1/app-database/src/main/java/com/duckduckgo/app/usage/app/AppDaysUsedEntity.kt#L25-L32.",
        "paths": ('*/com.duckduckgo.mobile.android/databases/app.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "calendar",
        "sample_data": {
            "emu_a15_oss_v6": "Android 15 | com.duckduckgo.mobile.android | 1 row",
            "emu_a15_oss_v7": "Android 15 | com.duckduckgo.mobile.android | 1 row",
            "emu_a15_oss_v9": "Android 15 | com.duckduckgo.mobile.android | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.duckduckgo.mobile.android vc 52831000 | 24 rows",
            "hc_pixel8pro_a17": "Android 17 | com.duckduckgo.mobile.android | 31 rows",
            "pixel7a_a14": "Android 14 | com.duckduckgo.mobile.android vc 52072000 | 1 row",
        },
    },
}

import json
import datetime
import os
import pathlib
import sqlite3
import struct
from pathlib import Path
from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files, user_files
from scripts.ilapfuncs import (
    artifact_processor, check_in_media, does_column_exist_in_db, does_table_exist_in_db,
    get_sqlite_db_records, logfunc)
from scripts.vendor.ccl import ccl_leveldb


def _read(path, query):
    """The rows of a query. A damaged database is logged and keeps the rows read before the damage,
    so it does not cost the other databases their rows."""
    rows = []
    try:
        for row in get_sqlite_db_records(path, query):
            rows.append(row)
    except sqlite3.Error as error:
        logfunc(f'DuckDuckGo: {os.path.basename(path)} not read completely: {error}')
    return rows


def _user_rows(context, name, query):
    """(rows, source paths) of a query on every user's copy of a database, the user last on each row."""
    file_rows = [(path, [(*row, user) for row in _read(path, query)])
                 for path, user in user_files(context, name, keep_differing_views=True)]
    return union_view_rows(context, file_rows), '\n'.join(path for path, _ in file_rows)


class _PaddedReader:
    """Little-endian reader of values padded to 4 bytes, as an Android Parcel and a Chromium Pickle are."""

    def __init__(self, data):
        self.data = data
        self.position = 0

    def raw(self, size):
        end = self.position + size
        if size < 0 or end > len(self.data):
            raise ValueError('value runs past the end')
        value = self.data[self.position:end]
        self.position = min(len(self.data), end + -size % 4)
        return value

    def int32(self):
        return struct.unpack('<i', self.raw(4))[0]

    def int64(self):
        return struct.unpack('<q', self.raw(8))[0]

    def text(self):
        return self.raw(self.int32()).decode('utf-8', 'replace')

    def text16(self):
        return self.raw(self.int32() * 2).decode('utf-16-le', 'replace')


def _webview_state(parcel):
    """The WEBVIEW_CHROMIUM_STATE byte array of a marshalled Bundle."""
    reader = _PaddedReader(parcel)
    reader.int32()  # length
    if reader.raw(4) != b'BNDL' or reader.int32() < 1:
        raise ValueError('not a Bundle')
    key = reader.raw((reader.int32() + 1) * 2)[:-2].decode('utf-16-le', 'replace')
    if key != 'WEBVIEW_CHROMIUM_STATE' or reader.int32() != 13:  # Parcel.VAL_BYTEARRAY
        raise ValueError('no WebView state')
    return reader.raw(reader.int32())


def _webview_pages(state):
    """[(current, url, referrer, title, original url, time, status)] oldest first, from a WebView state.

    The versions and fields are those of Chromium's android_webview state_serializer.cc.
    """
    reader = _PaddedReader(state)
    reader.int32()  # Pickle payload size
    version = reader.int32()
    if version not in (20130814, 20151204, 20250213, 20260226):
        raise ValueError(f'WebView state version {version} is not known')
    newest_first = version >= 20250213
    count = selected = None
    if not newest_first:
        count, selected = reader.int32(), reader.int32()
    pages = []
    while reader.position < len(state) if newest_first else len(pages) < count:
        current = bool(reader.int32()) if newest_first else len(pages) == selected
        url = reader.text()
        reader.text()  # virtual URL
        referrer = reader.text()
        reader.int32()  # referrer policy
        title = reader.text16()
        reader.raw(reader.int32())  # page state
        reader.int32()  # has post data
        original = reader.text()
        reader.text()  # base URL for a data URL
        if version >= 20151204:
            reader.raw(reader.int32())  # data URL
        reader.int32()  # overrides the user agent
        loaded = reader.int64()
        status = reader.int32()
        if version >= 20260226:
            reader.text()  # extra headers
        pages.append((current, url, referrer, title, original, loaded, status))
    return pages[::-1] if newest_first else pages


def _utc(value, epoch_year=1970, unit='milliseconds'):
    """A stored count since the epoch year as UTC, or None when there is no usable time."""
    try:
        if not value:
            return None
        return (datetime.datetime(epoch_year, 1, 1, tzinfo=datetime.timezone.utc)
                + datetime.timedelta(**{unit: int(value)}))
    except (TypeError, ValueError, OverflowError):
        return None


@artifact_processor
def duckduckgo_tab_pages(context):
    file_rows = []
    for path, user in user_files(context, 'app.db', keep_differing_views=True):
        data_list = []
        file_rows.append((path, data_list))
        if not does_table_exist_in_db(path, 'webview_sessions'):
            continue
        for tab_id, bundle, saved in _read(
                path, 'SELECT tabId, sessionBundle, savedAt FROM webview_sessions'):
            try:
                pages = _webview_pages(_webview_state(bundle))
            except (TypeError, ValueError) as error:
                logfunc(f'DuckDuckGo: the saved pages of a tab were not read: {error}')
                continue
            for number, page in enumerate(pages, 1):
                current, url, referrer, title, original, loaded, status = page
                data_list.append((
                    _utc(loaded, 1601, 'microseconds'), _utc(saved), title, url,
                    'Yes' if current else 'No', f'{number} of {len(pages)}', referrer,
                    original if original != url else '', status, tab_id, user))

    data_headers = (('Load Time', 'datetime'), ('Tab Saved Time', 'datetime'), 'Title', 'URL',
                    'Current Page', 'Position', 'Referrer', 'Requested URL (If Different)',
                    'Status Code', 'Tab ID', 'Android User')
    return data_headers, union_view_rows(context, file_rows), '\n'.join(path for path, _ in file_rows)


@artifact_processor
def duckduckgo_days_used(context):
    data_list, sources = _user_rows(context, 'app.db', 'SELECT date FROM app_days_used ORDER BY date')
    return ('Day', 'Android User'), data_list, sources


@artifact_processor
def duckduckgo_bookmarks(context):
    query = '''
        -- CTE to rebuild bookmark folder path
        WITH RECURSIVE folder_paths AS (
            SELECT
                entities.entityId AS folderId,
                entities.title AS path
            FROM entities
            WHERE entities.type = 'FOLDER'
              AND entities.entityId NOT IN (SELECT entityId FROM relations)

            UNION ALL

            SELECT
                child.entityId AS folderId,
                folder_paths.path || ' > ' || child.title AS path
            FROM entities AS child
            JOIN relations ON child.entityId = relations.entityId
            JOIN folder_paths ON relations.folderId = folder_paths.folderId
            WHERE child.type = 'FOLDER'
        ),

        -- CTE to store bookmark and folder information
        bookmark_locations AS (
            SELECT
                entities.rowid,
                entities.entityId,
                entities.type,
                entities.title,
                entities.url,
                entities.lastModified,
                entities.deleted,
                relations.folderId
            FROM entities
            LEFT JOIN relations ON entities.entityId = relations.entityId
        )
        -- Main Query
        SELECT
            bookmark_locations.entityId AS "Entity ID",
            CASE bookmark_locations.deleted
                WHEN 1 THEN 'YES'
                ELSE 'NO'
            END AS Deleted,
            folder_paths.path AS "Folder Path",
            bookmark_locations.title AS "Title",
            bookmark_locations.url,
            SUBSTR(REPLACE(REPLACE(bookmark_locations.lastModified, 'T', ' '), 'Z', ''), 1, 19) AS "Last Modified"
        FROM bookmark_locations
        LEFT JOIN folder_paths ON bookmark_locations.folderId = folder_paths.folderId
        WHERE bookmark_locations.type LIKE 'BOOKMARK'
        GROUP BY bookmark_locations.entityId
        ORDER BY bookmark_locations.ROWID;
        '''

    data_headers = ('Entity ID', 'Deleted', 'Folder Path', 'Title', 'URL', ('Last Modified', 'datetime'), 'Android User')
    data_list, sources = _user_rows(context, 'app.db', query)

    return data_headers, data_list, sources


@artifact_processor
def duckduckgo_favorites(context):
    query = '''
    -- CTE to identify folder name using the folderId

    WITH folder_titles AS (
        SELECT
            entities.entityId AS folderId,
            entities.title AS folderTitle
        FROM entities
        WHERE entities.type = 'FOLDER'
    ),
    -- CTE to identify bookmark favorites
    bookmark_favorites AS (
        SELECT
            relations.entityId
        FROM relations
        WHERE relations.folderId = 'favorites_root'
    )
    -- Main Query
    SELECT
        entities.entityId,
        entities.title,
        entities.url
    FROM entities
    LEFT JOIN relations ON entities.entityId = relations.entityId
    LEFT JOIN folder_titles ON relations.folderId = folder_titles.folderId
    LEFT JOIN bookmark_favorites ON entities.entityId = bookmark_favorites.entityId
    WHERE entities.type LIKE 'BOOKMARK' AND bookmark_favorites.entityId IS NOT NULL
    GROUP BY entities.entityId
    '''

    data_headers = ('Entity ID', 'Title', 'URL', 'Android User')
    data_list, sources = _user_rows(context, 'app.db', query)

    return data_headers, data_list, sources


@artifact_processor
def duckduckgo_history(context):
    query = '''
        SELECT
            visits_list.rowid,
            history_entries.url,
            history_entries.title,
            visits_list.timestamp AS 'Visit Date',
            CASE history_entries.isSerp
                WHEN 1 THEN 'DuckDuckGo Search'
                WHEN 0 THEN 'Web Page Visit'
            END AS 'History Type',
            history_entries.query,
            {custom_tab},
            {tab_id}
        FROM visits_list
        LEFT JOIN history_entries ON visits_list.historyEntryId = history_entries.id;
        '''

    data_headers = ('Visit ID', 'URL', 'Title', 'Visit Date', 'History Type', 'Search Query',
                    'Opened As Custom Tab', 'Tab ID', 'Android User')
    file_rows = []
    for path, user in user_files(context, 'history.db', keep_differing_views=True):
        if does_column_exist_in_db(path, 'visits_list', 'tabId'):
            fields = {'custom_tab': "CASE WHEN visits_list.tabId LIKE 'CustomTab-%' THEN 'Yes' "
                                    "WHEN visits_list.tabId <> '' THEN 'No' ELSE '' END",
                      'tab_id': 'visits_list.tabId'}
        else:
            fields = {'custom_tab': "''", 'tab_id': "''"}
        file_rows.append((path, [(*row, user) for row in _read(path, query.format(**fields))]))

    return data_headers, union_view_rows(context, file_rows), '\n'.join(path for path, _ in file_rows)

def _open_tab_rows(source_path, user, thumb_lookup):
    data_list = []
    if does_column_exist_in_db(source_path, 'tabs', 'lastAccessTime'):
        query = '''
            SELECT
                tabs.tabid,
                CASE
                    WHEN tab_selection.tabid IS NOT NULL THEN 'Yes'
                    ELSE 'No'
                END AS 'Current Tab',
                tabs.title,
                tabs.url,
                tabs.tabPreviewFile,
                DATETIME(RTRIM(tabs.tabPreviewFile, '.jpg') / 1000, 'unixepoch')
                 AS 'Cached Tab Preview Time (UTC)',
                tabs.lastAccessTime AS 'Tab Last Accessed'
            FROM tabs
            LEFT JOIN tab_selection ON tabs.tabid = tab_selection.tabid;
        '''
    else:
        query = '''
            SELECT
                tabs.tabid,
                CASE
                    WHEN tab_selection.tabid IS NOT NULL THEN 'Yes'
                    ELSE 'No'
                END AS 'Current Tab',
                tabs.title,
                tabs.url,
                tabs.tabPreviewFile,
                DATETIME(RTRIM(tabs.tabPreviewFile, '.jpg') / 1000, 'unixepoch')
                 AS 'Cached Tab Preview Time (UTC)',
                'Unavailable' AS 'Tab Last Accessed'
            FROM tabs
            LEFT JOIN tab_selection ON tabs.tabid = tab_selection.tabid;
        '''

    db_records = _read(source_path, query)

    for row in db_records:
        tab_id = row[0]  # Tab ID
        current_tab = row[1]  # Current Tab
        title = row[2]  # Title
        url = row[3]  # URL
        cached_filename = row[4]  # Cached Tab Filename
        cached_time = row[5]  # Cached Tab Preview Time (UTC)
        last_accessed = row[6]  # Tab Last Accessed

        tab_thumbnail_media = None

        if cached_filename:
            thumb_path = thumb_lookup.get((user, cached_filename))
            if thumb_path:
                tab_thumbnail_media = check_in_media(
                    thumb_path,
                    cached_filename
                )

        data_list.append(
            (tab_id, current_tab, title, url, last_accessed, cached_filename, cached_time, tab_thumbnail_media,
             user))

    return data_list


@artifact_processor
def duckduckgo_opentabs(context):
    thumb_lookup = {}
    for file_found in unique_files(context):
        p = Path(file_found)
        if p.is_file() and p.suffix.lower() == '.jpg':
            thumb_lookup[(android_user(context.get_relative_path(str(file_found))), p.name)] = file_found

    file_rows = [(path, _open_tab_rows(path, user, thumb_lookup))
                 for path, user in user_files(context, 'app.db', keep_differing_views=True)]

    data_headers = (
        'Tab ID',
        'Current Tab',
        'Title',
        'URL',
        'Tab Last Accessed',
        'Cached Tab Filename',
        ('Cached Tab Preview Time (UTC)', 'datetime'),
        ('Cached Tab Preview', 'media'),
        'Android User'
    )

    return data_headers, union_view_rows(context, file_rows), '\n'.join(path for path, _ in file_rows)


@artifact_processor
def duckduckgo_fireproof(context):
    query = '''
        SELECT
            fireproofWebsites.domain
        FROM fireProofWebsites;
    '''

    data_headers = ('Fireproof Site', 'Android User')
    data_list, sources = _user_rows(context, 'app.db', query)

    return data_headers, data_list, sources


@artifact_processor
def duckduckgo_downloads(context):
    query = '''
        SELECT
            downloads.downloadId AS "Download ID",
            CASE downloads.downloadStatus
                WHEN 0 THEN 'Download Started'
                WHEN 1 THEN 'Download Completed'
                ELSE 'Unknown (' || downloads.downloadStatus || ')'
            END AS "Download Status",
            downloads.fileName AS "File Name",
            downloads.contentLength,
            downloads.filePath AS "Download Path",
            downloads.createdAt AS "Download Date"
        FROM downloads;
        '''

    data_headers = ('Download ID', 'Download Status', 'File Name', 'Size (Bytes)', 'Download Path',
                    'Download Date', 'Android User')
    data_list, sources = _user_rows(context, 'downloads.db', query)

    return data_headers, data_list, sources


@artifact_processor
def duckduckgo_thumbnails(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = set()
    open_preview_files = set()
    for source_path, user in user_files(context, 'app.db', keep_differing_views=True):
        source_paths.add(source_path)
        for row in _read(source_path, 'SELECT tabPreviewFile FROM tabs'):
            if row[0]:
                open_preview_files.add((user, Path(str(row[0])).name))

    for file_found in files_found:
        media_path = Path(file_found)
        if media_path.suffix.lower() != '.jpg':
            continue
        source_paths.add(str(file_found))
        filename = media_path.name
        user = android_user(context.get_relative_path(str(file_found)))
        timestamp = None
        try:
            utctime = int(media_path.stem)
            timestamp = datetime.datetime.fromtimestamp(
                utctime/1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
        except (ValueError, OverflowError, OSError):
            logfunc(f'DuckDuckGo thumbnail: timestamp unavailable for '
                    f'{context.get_relative_path(str(file_found))}')
        media_item = check_in_media(file_found, filename)

        if media_item:
            referenced_in_tabs = 'Yes' if (user, filename) in open_preview_files else 'No'

            data_list.append(
                (timestamp, referenced_in_tabs, media_item, filename, user))

    data_headers = (
        ('Timestamp (UTC)', 'datetime'), 'Referenced In Tabs Table', ('Thumbnail', 'media'),
        'File Name', 'Android User')

    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def duckduckgo_duckai(context):
    file_rows = []
    source_paths = set()

    duckchats = "_https://duckduckgo.com savedAIChats"

    def clean_iso_timestamp(ts):
        if not ts:
            return ts

        ts = ts.rstrip("Z")

        try:
            dt = datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S.%f")
        except ValueError:
            dt = datetime.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%S")

        return dt.strftime("%Y-%m-%d %H:%M:%S")

    def clean_key_bytes(value):
        if isinstance(value, (bytes, bytearray)):
            s = value.decode('utf-8', errors='replace')
        else:
            s = str(value)

        if s and ord(s[0]) < 32:
            s = s[1:]

        cleaned = []
        for ch in s:
            if ch.isprintable():
                cleaned.append(ch)
            elif ch in '\t\n\r':
                cleaned.append(ch)
            else:
                cleaned.append(' ')

        s = ''.join(cleaned)

        s = ' '.join(s.split())

        return s

    def decode_json_bytes(value):
        if isinstance(value, (bytes, bytearray)):
            b = bytes(value)
        else:
            b = str(value).encode('utf-8', errors='ignore')

        if b and b[0] < 32:
            b = b[1:]

        return b.decode('utf-8', errors='ignore')

    for in_db_dir in dict.fromkeys(
            pathlib.Path(path).parent for path in unique_files(context, keep_differing_views=True)):
        data_list = []
        file_rows.append((in_db_dir / 'CURRENT', data_list))
        user = android_user(context.get_relative_path(str(in_db_dir / 'CURRENT')))
        try:
            leveldb_records = ccl_leveldb.RawLevelDb(in_db_dir)
        except Exception as error:  # pylint: disable=broad-exception-caught
            logfunc(f'DuckDuckGo: a LevelDB folder was not read: {type(error).__name__}')
            continue

        for record in leveldb_records.iterate_records_raw():
            record_sequence = record.seq
            record_key_raw = record.user_key
            record_value_raw = record.value
            origin = str(record.origin_file)

            record_key = clean_key_bytes(record_key_raw)
            if record_key != duckchats:
                continue

            json_text = decode_json_bytes(record_value_raw)
            try:
                parsed = json.loads(json_text)
            except ValueError:
                continue

            source_paths.add(origin)
            chats = parsed.get("chats", [])
            parent_folder = pathlib.Path(origin).parent.name
            origin_filename = pathlib.Path(origin).name
            origin_path_short = f"{parent_folder}/{origin_filename}"

            for chat in chats:
                chat_id = chat.get("chatId")
                title = chat.get("title")
                model = chat.get("model")
                messages = chat.get("messages", [])

                for m in messages:
                    role = m.get("role")
                    created_at_raw = m.get("createdAt")
                    created_at = clean_iso_timestamp(created_at_raw)
                    content = m.get("content", "") or ""
                    if not content and isinstance(m.get("parts"), list):
                        text_parts = [
                            p.get("text", "")
                            for p in m["parts"]
                            if isinstance(p, dict) and p.get("type") == "text"
                        ]
                        content = " ".join(tp for tp in text_parts if tp)

                    data_list.append((
                        chat_id,            # Chat ID
                        title,              # Title
                        model,              # LLM Model
                        role,               # Message Role
                        created_at,         # Message Time
                        content,            # Message Content
                        origin_path_short,  # Origin File
                        record_sequence,    # Sequence Number
                        user                # Android User
                    ))

    data_headers = (
        "Chat ID",
        "Title",
        "Model",
        "Message Role",
        ("Message Time", "datetime"),
        "Message Content",
        "Origin File",
        "Sequence Number",
        "Android User"
    )

    # The Origin File path differs between storage copies, so it is left out of the comparison.
    rows = union_view_rows(context, file_rows, ignore=(data_headers.index('Origin File'),))
    return data_headers, rows, '\n'.join(sorted(source_paths))

