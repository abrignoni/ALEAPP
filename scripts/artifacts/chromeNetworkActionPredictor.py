__artifacts_v2__ = {
    "get_chromeNetworkActionPredictor": {
        "name": 'Chromium - Network Action Predictor',
        "description": 'Parses the Network Action Predictor from Chromium Based Browsers',
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex, Claude",
        "creation_date": '2020-03-19',
        "last_update_date": "2026-12-22",
        "requirements": 'none',
        "category": 'Browsers',
        "notes": "Reads the network_action_predictor table from the Chromium profiles the declared paths "
                 "match, one storage view per file, and reports user_text, url, number_of_hits and "
                 "number_of_misses as stored. Selected Magisk mirror inputs are read consistently for every "
                 "browser; no equality of their contents or state is assumed. Repeated observations across "
                 "inputs are not distinct-event claims. The existing canonical path-only helper still "
                 "collapses known storage aliases without checking main/WAL/journal state; conflicting alias "
                 "selection remains unresolved. In the historical inventory, 1 registered corpus carries a "
                 "Magisk mirror path and holds no copy of this file, so genuine positive mirror coverage is "
                 "unavailable. Measured over all 42 registered Android corpora on 2026-09-11: 34 carry a file "
                 "named Network Action Predictor and every copy sits under app_chrome/Default or "
                 "app_sbrowser/Default. No copy sits under app_opera or app_webview on any of them, although 3 "
                 "carry an app_opera directory and 39 carry an app_webview directory, so both of those "
                 "declared patterns are unexercised. Row counts in sample_data come from a profile-driven run "
                 "over each listed image. Rows were reported from com.android.chrome and com.microsoft.emmx "
                 "copies; the per-corpus counts recorded for this artifact are in sample_data. The "
                 "com.brave.browser copy held the table and no rows on all 8 run corpora carrying it, and of "
                 "the 9 Samsung Internet copies read 6 hold no network_action_predictor table and 3 hold it "
                 "empty, so no Brave or Samsung Internet row was observed. An absent browser here is not "
                 "evidence that browser was unused. Browser Name comes from the app package by a text match: "
                 "brave, microsoft (shown as Edge), opera and android.chrome. The app_sbrowser folder is shown "
                 "as Samsung Internet. A store in an app_webview folder is shown by its package name, also "
                 "when the package is a browser's. Any other app is shown by its package name, or Unknown when "
                 "the path has none. Android User is the user in the path (0 for data/data) and is blank for a "
                 "file outside an app data folder. Browser Package is the package folder in the path. It "
                 "separates two packages that share one Browser Name; no tested image held such a pair with "
                 "rows. On russell_pixel6a_a13 the Android user 0 Chrome profile holds 273 rows and the user "
                 "10 profile holds none.",
        "paths": ('*/app_chrome/Default/Network Action Predictor*', '*/app_sbrowser/Default/Network Action Predictor*', '*/app_opera/Network Action Predictor*', '*/app_webview/Default/Network Action Predictor*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": 'wifi',
        "sample_data": {
            "galaxys10_a10": 'Android 10 | com.android.chrome vc 438910534 | 7 rows',
            "pixel3_a12": 'Android 12 | com.android.chrome vc 463805033, com.brave.browser vc 413211224, com.microsoft.emmx vc 96108015 | 483 rows',
            "russell_pixel6a_a13": 'Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 273 rows',
            "s20fe_a13": 'Android 13 | com.android.chrome vc 787112833, com.sec.android.app.sbrowser vc 1300067502 | 203 rows',
            "pixel7a_a14": 'Android 14 | com.android.chrome vc 616710133, com.brave.browser vc 426712324, com.microsoft.emmx vc 259210005 | 414 rows',
            "samsunga53_a14": 'Android 14 | com.android.chrome vc 744417133 | 0 rows',
            "sharon_a14": 'Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 0 rows',
            "anne_a15": 'Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 23 rows',
            "hc_pixel8pro_a16": 'Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 0 rows',
            "cookbook_a11": 'Android 11 | 70 rows',
            "dragna_pixel9a_a16": 'Android 16 | 0 rows',
            "hc_pixel8pro_a17": 'Android 17 | 0 rows',
            "hickman_a13": 'Android 13 | 577 rows',
            "kevin_pocox7_a15": 'Android 15 | 0 rows',
            "pixel3_a11": 'Android 11 | 201 rows',
            "russell_a14": 'Android 14 | 0 rows',
            "samsung_a166u_a16_known_20261117": 'Android 16 | 0 rows',
            "samsungs20_a13": 'Android 13 | 1546 rows',
            "sharon_a13": 'Android 13 | 0 rows',
            "userb2_a13": 'Android 13 | 0 rows',
        },
    }
}

import sqlite3

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, artifact_processor
from scripts.artifacts.chrome import _package_from_path, browser_label
from scripts.artifacts.storagePathViews import android_user, unique_files


@artifact_processor
def get_chromeNetworkActionPredictor(context):
    files_found = unique_files(context)
    all_data = []

    data_headers = ['User Text', 'URL', 'Number of Hits', 'Number of Misses']
    lava_data_headers = data_headers.copy()
    all_data_headers = lava_data_headers + ['Browser Name', 'Browser Package', 'Android User']

    source_paths = []

    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('Network Action Predictor'):
            continue  # Skip all other files

        browser_name = browser_label(file_found)
        relative = context.get_relative_path(file_found)

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue

        # One unreadable database must not end the artifact: a file left with a
        # non-empty rollback journal cannot be read through a read-only handle,
        # because SQLite has to write to replay and clear the journal.
        try:
            cursor = db.cursor()
            columns = [i[1] for i in cursor.execute('PRAGMA table_info(network_action_predictor)')]

            if not columns:
                # Some browser variants keep only resource_prefetch_predictor tables here
                logfunc(f'No network_action_predictor table available in {file_found}')
                continue

            cursor.execute('''
        select
        user_text,
        url,
        number_of_hits,
        number_of_misses
        from network_action_predictor
        ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read {browser_name} network action predictor in {file_found}: {ex}')
            continue
        finally:
            db.close()

        if len(all_rows) > 0:
            if file_found not in source_paths:
                source_paths.append(file_found)

            data_list = []
            for row in all_rows:
                data_list.append((row[0],row[1],row[2],row[3]))

            data_list = [row + (browser_name, _package_from_path(f'/{relative}'), android_user(relative))
                         for row in data_list]
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Network Action Predictor data available')

    return all_data_headers, all_data, '\n'.join(source_paths)
