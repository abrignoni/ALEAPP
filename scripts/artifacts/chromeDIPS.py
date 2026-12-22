__artifacts_v2__ = {
    "get_chromeDIPS": {
        "name": "ChromeDIPS",
        "description": "Parses the bounces table of the Chromium DIPS (Detect Incidental Party State) database. Column names differ between Chromium versions; each header names the stored columns it can hold. The User Interaction or Activation headers hold first_user_interaction_time and last_user_interaction_time, or first_user_activation_time and last_user_activation_time when the former are absent. The Stateless Bounce or Bounce headers hold first_stateless_bounce_time and last_stateless_bounce_time, or first_bounce_time and last_bounce_time when the former are absent. Whether the two column names in a pair record the same event is not established here.",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Claude",
        "creation_date": "2023-04-07",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "The time columns are read as microseconds since 1601-01-01 UTC and shown in UTC, with 0 or "
                 "an empty value left blank. Chromium writes the table's times that way "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/content/browser/btm/btm_database.cc#L87-L88 "
                 "and "
                 "https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/sql/statement.cc#L69-L71). "
                 "That source holds the activation and bounce columns, not the interaction and site storage "
                 "ones, which Chromium 120.0.6099.230 writes the same way "
                 "(https://github.com/chromium/chromium/blob/cd2ca78927de15f20169009a0799d02aa5120b4c/chrome/browser/dips/dips_database.cc#L70-L76 "
                 "and "
                 "https://github.com/chromium/chromium/blob/cd2ca78927de15f20169009a0799d02aa5120b4c/chrome/browser/dips/dips_database.cc#L554-L557). "
                 "Browser Name comes from the app package by a text match: brave, microsoft (shown as Edge), "
                 "opera and android.chrome. The app_sbrowser folder is shown as Samsung Internet. A store in "
                 "an app_webview folder is shown by its package name, also when the package is a browser's. "
                 "Any other app is shown by its package name, or Unknown when the path has none. Android User "
                 "is the user in the path (0 for data/data) and is blank for a file outside an app data "
                 "folder.",
        "paths": ('*/app_chrome/Default/DIPS*', '*/app_sbrowser/Default/DIPS*', '*/app_opera/DIPS*', '*/app_webview/Default/DIPS*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.chrome vc 733915533 | 13 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 19 rows",
            "pixel7a_a14": "Android 14 | com.android.chrome vc 616710133, com.microsoft.emmx vc 259210005 | 36 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333 | 19 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 3 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133 | 5 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 13 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033 | 19 rows",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 5 rows",
            "cookbook_a11": "Android 11 | 44 rows",
            "dragna_pixel9a_a16": "Android 16 | 1 row",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 2 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "russell_a14": "Android 14 | 34 rows",
            "s20fe_a13": "Android 13 | 5 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 3 rows",
            "sharon_a13": "Android 13 | 21 rows",
        },
    }
}

# Thanks to Ryan Benson for awareness https://github.com/obsidianforensics/hindsight/pull/146/commits/015ee189c97c0a4e48deb59568dfe4f536ace8aa

import datetime
import sqlite3

from scripts.ilapfuncs import logfunc, artifact_processor, open_sqlite_db_readonly
from scripts.artifacts.chrome import browser_label
from scripts.artifacts.storagePathViews import android_user, unique_files


def _webkit_to_utc(value):
    if value in (None, 0, ''):
        return ''
    return datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(microseconds=int(value))


def _first_column(columns, candidates):
    """Returns the first candidate column present in the table, or NULL —
    the bounces schema varies between Chromium versions."""
    return next((column for column in candidates if column in columns), 'NULL')


@artifact_processor
def get_chromeDIPS(context):
    files_found = unique_files(context)
    # all_data is a consolidated list of all browsers with an extra column to discriminate the browser
    all_data = []

    data_headers = [
        'Last User Interaction or Activation Timestamp',
        'First Site Storage Timestamp',
        'Last Site Storage Timestamp',
        'First User Interaction or Activation Timestamp',
        'First Stateful Bounce Timestamp',
        'Last Stateful Bounce Timestamp',
        'First Stateless Bounce or Bounce Timestamp',
        'Last Stateless Bounce or Bounce Timestamp',
        'Site',
    ]

    # Every column except Site is a time.
    lava_data_headers = [header if header == 'Site' else (header, 'datetime')
                         for header in data_headers]

    all_data_headers = lava_data_headers + ['Browser Name', 'Android User']

    report_files = []

    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('DIPS'):
            continue  # Skip all other files
        if file_found.find('.magisk') >= 0 and file_found.find('mirror') >= 0:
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
            columns = [i[1] for i in cursor.execute('PRAGMA table_info(bounces)')]

            if not columns:
                logfunc(f'No bounces table available in {file_found}')
                continue

            first_user_col = _first_column(columns, ('first_user_interaction_time', 'first_user_activation_time'))
            last_user_col = _first_column(columns, ('last_user_interaction_time', 'last_user_activation_time'))
            first_bounce_col = _first_column(columns, ('first_stateless_bounce_time', 'first_bounce_time'))
            last_bounce_col = _first_column(columns, ('last_stateless_bounce_time', 'last_bounce_time'))

            cursor.execute(f'''
            select
            site,
            {_first_column(columns, ('first_site_storage_time',))},
            {_first_column(columns, ('last_site_storage_time',))},
            {first_user_col},
            {last_user_col},
            {_first_column(columns, ('first_stateful_bounce_time',))},
            {_first_column(columns, ('last_stateful_bounce_time',))},
            {first_bounce_col},
            {last_bounce_col}
            from bounces
        ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read {browser_name} DIPS bounces in {file_found}: {ex}')
            continue
        finally:
            db.close()

        report_files.append(file_found)

        data_list = []
        for row in all_rows:
            data_list.append((_webkit_to_utc(row[4]), _webkit_to_utc(row[1]), _webkit_to_utc(row[2]),
                              _webkit_to_utc(row[3]), _webkit_to_utc(row[5]), _webkit_to_utc(row[6]),
                              _webkit_to_utc(row[7]), _webkit_to_utc(row[8]), row[0]))

        if len(data_list) > 0:
            data_list = [row + (browser_name, user) for row in data_list]
            all_data.extend(data_list)
        else:
            logfunc(f'No {browser_name} - Detect Incidental Party State data available')

    return all_data_headers, all_data, '\n'.join(report_files)
