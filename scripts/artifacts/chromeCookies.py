__artifacts_v2__ = {
    "get_chromeCookies": {
        "name": "Chromium - Cookies",
        "description": "Cookies from Chromium based browsers and from the embedded WebView of other apps",
        "author": "@abrignoni",
        "creation_date": "2020-03-21",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Browsers",
        "notes": "On pixel3_a12 and pixel7a_a14, Opera for Android keeps its cookie database at app_opera/cookies, in lowercase. The artifact reads that name as well as Cookies. Browser Name is the browser for Chrome, Brave, Edge and Opera, Browser for Samsung Internet, the package name for any other Chromium build (Unknown when the path has no package folder), and for an app's embedded WebView (app_webview) the package name of that app. Encrypted Value Bytes is the length of the cookie's encrypted_value column, which this artifact does not decrypt. Chromium's cookie store writes an encrypted cookie with an empty value and the ciphertext in encrypted_value (https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/net/extras/sqlite/sqlite_persistent_cookie_store.cc#L1363-L1379), so a row with a blank Value and a filled Encrypted Value Bytes has its value only in that column; Brave and Edge, which also wrote such rows, were not read at source. Every row with a blank Value and a filled Encrypted Value Bytes came from Chrome on anne_a15 and samsunga53_a14, and from Brave and Edge on pixel7a_a14, where Chrome kept its values in Value. On those three images no WebView row, no Opera row (pixel7a_a14) and no Samsung Internet row (anne_a15) had a filled Encrypted Value Bytes, and a few rows had both columns blank. Encrypted Value Bytes is blank when encrypted_value is empty and when the database has no encrypted_value column; no database on those three images lacked the column.",
        "paths": ('*/app_chrome/Default/Cookies*', '*/app_sbrowser/Default/Cookies*', '*/app_opera/[Cc]ookies*', '*/app_webview/Default/Cookies*'),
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
        },
    }
}

import os
import sqlite3

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, artifact_processor, convert_human_ts_to_utc
from scripts.artifacts.chrome import get_browser_name
from scripts.artifacts.storagePathViews import unique_files


@artifact_processor
def get_chromeCookies(context):
    files_found = unique_files(context)
    all_data = []

    data_headers = ['Last Access Date', 'Host', 'Name', 'Value', 'Encrypted Value Bytes', 'Created Date',
                    'Expiration Date', 'Path']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    lava_data_headers[4] = (lava_data_headers[4], 'number')
    lava_data_headers[5] = (lava_data_headers[5], 'datetime')
    lava_data_headers[6] = (lava_data_headers[6], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name']

    report_files = []

    for file_found in files_found:
        file_found = str(file_found)
        # Opera names its file 'cookies' in lowercase; -journal and other files are skipped
        if os.path.basename(file_found) not in ('Cookies', 'cookies'):
            continue
        browser_name = get_browser_name(file_found)
        if file_found.find('app_sbrowser') >= 0:
            browser_name = 'Browser'
        elif file_found.find('.magisk') >= 0 and file_found.find('mirror') >= 0:
            continue  # Skip sbin/.magisk/mirror/data/.. , it should be duplicate data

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
        path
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
                                  convert_human_ts_to_utc(row[5]), convert_human_ts_to_utc(row[6]), row[7]))

            data_list = [row + (browser_name,) for row in data_list]
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Cookies data available')

    return all_data_headers, all_data, '\n'.join(report_files)
