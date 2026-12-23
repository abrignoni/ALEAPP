__artifacts_v2__ = {
    "get_chromeCookies": {
        "name": "Chromium - Cookies",
        "description": "Cookies from Chromium based browsers and from the embedded WebView of other apps",
        "author": "@abrignoni, @AlexisBrignoni, Claude",
        "creation_date": "2020-03-21",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "On hickman_a13, pixel3_a11, pixel3_a12 and pixel7a_a14, Opera for Android keeps its cookie "
                 "database at app_opera/cookies, in lowercase. The artifact reads that name as well as "
                 "Cookies. Browser Name comes from the app package by a text match: brave, microsoft (shown as "
                 "Edge), opera and android.chrome. The app_sbrowser folder is shown as Samsung Internet. A "
                 "store in an app_webview folder is shown by its package name, also when the package is a "
                 "browser's. Any other app is shown by its package name, or Unknown when the path has none. "
                 "Android User is the user in the path (0 for data/data) and is blank for a file outside an "
                 "app data folder. Top-Level Site is top_frame_site_key as stored: when it is not empty, the "
                 "scheme and site of the topmost frame the cookie was created in, which can differ from the "
                 "cookie's own Host. Chromium says it is not the site for cookies at the time the cookie was "
                 "created "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/net/extras/sqlite/sqlite_persistent_cookie_store.cc#L251-L254). "
                 "It is blank for a cookie stored without one and for a database from before schema version "
                 "15, which has no such column. Encrypted Value Bytes is the length of the cookie's "
                 "encrypted_value column, which this artifact does not decrypt. Chromium's cookie store writes "
                 "an encrypted cookie with an empty value and the ciphertext in encrypted_value "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/net/extras/sqlite/sqlite_persistent_cookie_store.cc#L1363-L1379), "
                 "so a row with a blank Value and a filled Encrypted Value Bytes has its value only in that "
                 "column; Brave and Edge, which also wrote such rows, were not read at source. On anne_a15, "
                 "samsunga53_a14 and pixel7a_a14, the three images this was measured on, every row with a "
                 "blank Value and a filled Encrypted Value Bytes came from Chrome (anne_a15, samsunga53_a14) "
                 "or from Brave and Edge (pixel7a_a14), where Chrome kept its values in Value. On those three "
                 "images no WebView row, no Opera row (pixel7a_a14) and no Samsung Internet row (anne_a15) had "
                 "a filled Encrypted Value Bytes, and a few rows had both columns blank. Encrypted Value Bytes "
                 "is blank when encrypted_value is empty and when the database has no encrypted_value column; "
                 "no database on those three images lacked the column.",
        "paths": ('*/app_chrome/Default/Cookies*', '*/app_sbrowser/Default/Cookies*', '*/app_opera/[Cc]ookies*', '*/app_webview/Default/[Cc]ookies*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "anne_a15": "Android 15 | 1777 rows",
            "galaxys10_a10": "Android 10 | 800 rows",
            "hc_pixel8pro_a16": "Android 16 | 474 rows",
            "kevin_pocox7_a15": "Android 15 | 4170 rows",
            "pixel7a_a14": "Android 14 | 1687 rows",
            "samsunga53_a14": "Android 14 | 497 rows",
            "samsungs20_a13": "Android 13 | 670 rows",
            "sharon_a14": "Android 14 | 1842 rows",
            "russell_pixel6a_a13": "Android 13 | 1420 rows",
            "userb2_a13": "Android 13 | 316 rows",
            "pixel3_a12": "Android 12 | 1052 rows",
            "cookbook_a11": "Android 11 | 1462 rows",
            "sharon_a13": "Android 13 | 1541 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 289 rows",
            "dragna_pixel9a_a16": "Android 16 | 1202 rows",
            "hc_pixel8pro_a17": "Android 17 | 483 rows",
            "hickman_a13": "Android 13 | 1437 rows",
            "pixel3_a11": "Android 11 | 1025 rows",
            "russell_a14": "Android 14 | 1962 rows",
            "s20fe_a13": "Android 13 | 139 rows",
        },
    }
}

import os
import sqlite3

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, artifact_processor, convert_human_ts_to_utc
from scripts.artifacts.chrome import browser_label
from scripts.artifacts.storagePathViews import android_user, unique_files


@artifact_processor
def get_chromeCookies(context):
    files_found = unique_files(context)
    all_data = []

    data_headers = ['Last Access Date', 'Host', 'Name', 'Value', 'Encrypted Value Bytes', 'Created Date',
                    'Expiration Date', 'Path', 'Top-Level Site']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    lava_data_headers[4] = (lava_data_headers[4], 'number')
    lava_data_headers[5] = (lava_data_headers[5], 'datetime')
    lava_data_headers[6] = (lava_data_headers[6], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']

    report_files = []

    for file_found in files_found:
        file_found = str(file_found)
        # Opera names its file 'cookies' in lowercase; -journal and other files are skipped
        if os.path.basename(file_found) not in ('Cookies', 'cookies'):
            continue
        if 'app_sbrowser' not in file_found and '.magisk' in file_found and 'mirror' in file_found:
            continue  # Skip sbin/.magisk/mirror/data/.. , it should be duplicate data
        browser_name = browser_label(file_found)
        user = android_user(context.get_relative_path(file_found))

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue

        # One unreadable database must not end the artifact: a Cookies file left
        # with a non-empty rollback journal cannot be read through a read-only
        # handle, because SQLite has to write to replay and clear the journal.
        try:
            cursor = db.cursor()
            columns = {row[1] for row in cursor.execute('PRAGMA table_info(cookies)')}
            # Older schemas have no encrypted_value column
            encrypted = 'length(CAST(encrypted_value AS BLOB))' if 'encrypted_value' in columns else 'NULL'
            # Added in schema version 15
            top_level_site = 'top_frame_site_key' if 'top_frame_site_key' in columns else 'NULL'
            cursor.execute(f'''
        SELECT
        CASE
            last_access_utc
            WHEN
                "0"
            THEN
                ""
            ELSE
                datetime(last_access_utc / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        END AS "last_access_utc",
        host_key,
        name,
        value,
        {encrypted},
        CASE
            creation_utc
            WHEN
                "0"
            THEN
                ""
            ELSE
                datetime(creation_utc / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        END AS "creation_utc",
        CASE
            expires_utc
            WHEN
                "0"
            THEN
                ""
            ELSE
                datetime(expires_utc / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch")
        END AS "expires_utc",
        path,
        {top_level_site}
        FROM
        cookies
        ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read {browser_name} cookies in {file_found}: {ex}')
            continue
        finally:
            db.close()

        if len(all_rows) > 0:
            report_files.append(file_found)

            data_list = []
            for row in all_rows:
                data_list.append((convert_human_ts_to_utc(row[0]), row[1], row[2], row[3], row[4] or '',
                                  convert_human_ts_to_utc(row[5]), convert_human_ts_to_utc(row[6]), row[7], row[8] or ''))

            data_list = [row + (browser_name, user) for row in data_list]
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Cookies data available')

    return all_data_headers, all_data, '\n'.join(report_files)
