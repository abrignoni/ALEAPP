__artifacts_v2__ = {
    "get_chromeOfflinePages": {
        "name": "Chromium - Offline Pages",
        "description": "Rows of the offlinepages_v1 table of Chromium based browsers: web pages saved on the device, "
                       "with the page address, title, file, times and the client that saved each page",
        "author": "@abrignoni, @AlexisBrignoni, Claude",
        "creation_date": "2020-04-02",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Client Namespace is client_namespace as stored, the part of the browser a page was saved "
                 "for, followed by the lifetime Chromium's policy gives it "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/components/offline_pages/core/offline_page_client_policy.cc#L26-L88); "
                 "a namespace that policy does not name is shown alone. Chromium's source calls a temporary "
                 "page one that is automatically downloaded and cleaned up, and a persistent page one the user "
                 "downloads, which only the user can delete "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/components/offline_pages/core/offline_page_client_policy.h#L21-L30). "
                 "last_n pages are snapshots the browser makes of recent pages shown in a tab, removing the "
                 "oldest "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/chrome/browser/offline_pages/recent_tab_helper.h#L28-L31). "
                 "File Path is the saved page's path as stored in the database, which names the file on the "
                 "device; a content URI is stored for some pages. Browser Name comes from the app package by a "
                 "text match: brave, microsoft (shown as Edge), opera and android.chrome. The app_sbrowser "
                 "folder is shown as Samsung Internet. A store in an app_webview folder is shown by its "
                 "package name, also when the package is a browser's. Any other app is shown by its package "
                 "name, or Unknown when the path has none. Android User is the user in the path (0 for "
                 "data/data) and is blank for a file outside an app data folder.",
        "paths": ('*/app_chrome/Default/Offline Pages/metadata/OfflinePages.db*', '*/app_sbrowser/Default/Offline Pages/metadata/OfflinePages.db*', '*/app_webview/Default/Offline Pages/metadata/OfflinePages.db*'),
        "output_types": "standard",
        "artifact_icon": "cloud-download",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.chrome vc 733915533 | 7 rows",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 4 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204 | 2 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 2 rows",
            "pixel7a_a14": "Android 14 | com.android.chrome vc 616710133, com.brave.browser vc 426712324, com.microsoft.emmx vc 259210005 | 8 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133 | 4 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 7 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333 | 38 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 9 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 4 rows",
            "cookbook_a11": "Android 11 | 11 rows",
            "dragna_pixel9a_a16": "Android 16 | 2 rows",
            "hc_pixel8pro_a17": "Android 17 | 3 rows",
            "hickman_a13": "Android 13 | 4 rows",
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 7 rows",
            "russell_a14": "Android 14 | 19 rows",
            "s20fe_a13": "Android 13 | 2 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 1 row",
            "sharon_a13": "Android 13 | 16 rows",
        },
    }
}

import os
import sqlite3

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, artifact_processor, convert_human_ts_to_utc
from scripts.artifacts.chrome import browser_label
from scripts.artifacts.storagePathViews import android_user, unique_files


# Chromium offline_page_client_policy.cc, BuildPolicies: the lifetime of each client's pages.
_LIFETIMES = {
    'bookmark': 'temporary', 'last_n': 'temporary', 'async_loading': 'persistent',
    'custom_tabs': 'temporary', 'download': 'persistent', 'ntp_suggestions': 'persistent',
    'browser_actions': 'persistent', 'live_page_sharing': 'temporary',
    'auto_async_loading': 'temporary', 'default': 'temporary',
}


def _client(namespace):
    """client_namespace as stored, with its lifetime when Chromium's policy names it."""
    lifetime = _LIFETIMES.get(namespace)
    return f'{namespace} ({lifetime})' if lifetime else namespace or ''


@artifact_processor
def get_chromeOfflinePages(context):
    files_found = unique_files(context)
    all_data = []

    data_headers = ['Creation Time', 'Last Access Time', 'Online URL', 'File Path', 'Title', 'Access Count', 'File Size', 'Client Namespace']
    lava_data_headers = data_headers.copy()
    lava_data_headers[0] = (lava_data_headers[0], 'datetime')
    lava_data_headers[1] = (lava_data_headers[1], 'datetime')
    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']

    report_files = []

    for file_found in files_found:
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'OfflinePages.db':  # skip -journal and other files
            continue
        if 'app_sbrowser' not in file_found and '.magisk' in file_found and 'mirror' in file_found:
            continue  # Skip sbin/.magisk/mirror/data/.. , it should be duplicate data
        browser_name = browser_label(file_found)
        user = android_user(context.get_relative_path(file_found))

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue

        # One unreadable database must not end the artifact: a file left with a
        # non-empty rollback journal cannot be read through a read-only handle,
        # because SQLite has to write to replay and clear the journal.
        try:
            cursor = db.cursor()
            cursor.execute('''
        SELECT
        datetime(creation_time / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch") as creation_time,
        datetime(last_access_time / 1000000 + (strftime('%s', '1601-01-01')), "unixepoch") as last_access_time,
        online_url,
        file_path,
        title,
        access_count,
        file_size,
        client_namespace
        from offlinepages_v1
        ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read {browser_name} offline pages in {file_found}: {ex}')
            continue
        finally:
            db.close()

        report_files.append(file_found)

        if len(all_rows) > 0:
            data_list = []
            for row in all_rows:
                data_list.append((convert_human_ts_to_utc(row[0]),convert_human_ts_to_utc(row[1]),row[2],row[3],row[4],row[5],row[6],_client(row[7])))

            data_list = [row + (browser_name, user) for row in data_list]
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Offline Pages data available')

    return all_data_headers, all_data, '\n'.join(report_files)
