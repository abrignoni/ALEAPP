__artifacts_v2__ = {
    "get_chromeTopSites": {
        "name": "Chromium - Top Sites",
        "description": "Parses Top Sites from Chromium Based Browsers",
        "author": "@abrignoni, @G33KF, Claude",
        "creation_date": "2020-03-21",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Browsers",
        "notes": "The top_sites table has a redirects column on galaxys10_a10 (Android 10), pixel3_a11 (Android 11) and pixel3_a12 (Android 12) and none on russell_pixel6a_a13, samsungs20_a13 and userb2_a13 (Android 13), pixel7a_a14, samsunga53_a14 and sharon_a14 (Android 14), anne_a15 and kevin_pocox7_a15 (Android 15) and hc_pixel8pro_a16 (Android 16). Where the column is absent the rows are kept and Redirects is shown blank; a blank Redirects cell alone does not establish the schema, since a stored NULL is also shown blank. A Top Sites file that cannot be opened is logged by the SQLite opener and gives no rows, and a file whose query fails is logged; both stay listed among the source paths, and the other files keep their rows.",
        "paths": ('*/app_chrome/Default/Top Sites*', '*/app_sbrowser/Default/Top Sites*', '*/app_opera/Top Sites*', '*/app_webview/Default/Top Sites*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "globe",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.chrome vc 733915533, com.sec.android.app.sbrowser vc 1280509502 | 1 row (Chrome 1)",
            "galaxys10_a10": "Android 10 | com.android.chrome vc 438910534 | 4 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.chrome vc 782711433, com.brave.browser vc 429117204, com.sec.android.app.sbrowser vc 1300067502 | 2 rows (Brave 1, Browser 1)",
            "kevin_pocox7_a15": "Android 15 | com.android.chrome vc 733920733 | 1 row (Chrome 1)",
            "pixel3_a11": "Android 11 | 3 rows (Chrome 2, Edge 1)",
            "pixel3_a12": "Android 12 | 5 rows (Chrome 4, Edge 1)",
            "pixel7a_a14": "Android 14 | com.android.chrome vc 616710133, com.brave.browser vc 426712324, com.microsoft.emmx vc 259210005 | 2 rows",
            "samsunga53_a14": "Android 14 | com.android.chrome vc 744417133 | 0 rows",
            "samsungs20_a13": "Android 13 | com.android.chrome vc 749919233, com.brave.browser vc 428414124, com.microsoft.emmx vc 365012523 | 0 rows",
            "sharon_a14": "Android 14 | com.android.chrome vc 653310333, com.sec.android.app.sbrowser vc 1260103502 | 1 row (Chrome 1)",
            "russell_pixel6a_a13": "Android 13 | com.android.chrome vc 573513033, com.brave.browser vc 415212624 | 1 row (Chrome 1)",
            "userb2_a13": "Android 13 | com.android.chrome vc 677808133 | 1 row",
        },
    }
}

import os
import sqlite3

from scripts.ilapfuncs import logfunc, open_sqlite_db_readonly, artifact_processor
from scripts.artifacts.chrome import get_browser_name
from scripts.artifacts.storagePathViews import unique_files


@artifact_processor
def get_chromeTopSites(context):
    files_found = unique_files(context)
    all_data = []

    data_headers = ['URL', 'Rank', 'Title', 'Redirects']
    lava_data_headers = data_headers.copy()
    all_data_headers = lava_data_headers + ['Browser Name']

    report_files = []

    for file_found in files_found:
        file_found = str(file_found)
        if not os.path.basename(file_found) == 'Top Sites':  # skip -journal and other files
            continue
        browser_name = get_browser_name(file_found)
        if file_found.find('app_sbrowser') >= 0:
            browser_name = 'Browser'
        elif file_found.find('.magisk') >= 0 and file_found.find('mirror') >= 0:
            continue  # Skip sbin/.magisk/mirror/data/.. , it should be duplicate data

        report_files.append(file_found)  # listed even when it cannot be opened
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            columns = {row[1] for row in cursor.execute('PRAGMA table_info(top_sites)')}
            redirects = 'redirects' if 'redirects' in columns else 'NULL'
            cursor.execute(f'''
            select
            url,
            url_rank,
            title,
            {redirects}
            FROM
            top_sites ORDER by url_rank asc
            ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read {context.get_relative_path(file_found)}: {type(ex).__name__}')
            continue
        finally:
            db.close()

        if len(all_rows) > 0:
            all_data.extend((row[0], row[1], row[2], row[3], browser_name) for row in all_rows)
        else:
            logfunc(f'No {browser_name} - Top Sites data available')

    return all_data_headers, all_data, '\n'.join(report_files)
