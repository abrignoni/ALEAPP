__artifacts_v2__ = {
    "get_chromePaymentsCustomerData": {
        "name": "Chromium - Payments Customer Data",
        "description": "Parses the payments customer data record from Chromium based browsers",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads the payments_customer_data table in Web Data and in Account Web Data. The table is "
                 "created with a single VARCHAR column, customer_id, and the browser writes it by deleting "
                 "every row and then inserting at most one, so each file stores at most one value here. "
                 "Chromium describes the struct backing this table as the Google Payments customer data and "
                 "describes customer_id as the identifier by which a Google Payments account is identified; "
                 "what account that is, and whose it is, is not recorded in this table and is not asserted "
                 "here. The value is reported as stored. Chromium clears this table alongside the other server "
                 "sourced payment tables in ClearAllServerData, so it is grouped with server data rather than "
                 "with locally entered payment details. An empty table is reported as no rows; that is not "
                 "evidence about whether an account exists, only that no record was stored in this file. "
                 "Across the 17 tested images carrying Web Data, 524 of 525 such files were readable, 383 of "
                 "those carried the table and 141 did not, so the table is checked for rather than assumed; "
                 "three Web Data files held a row, one row each, all three in the Chrome package. A Web Data "
                 "file left with a hot rollback journal cannot be recovered through a read-only handle; such a "
                 "file is logged and skipped so it does not end the run before the other browsers on the "
                 "device are read. One such file was found in the tested images, at a data_mirror path that "
                 "the storage view dedupe excludes before opening, so the skip was exercised by staging that "
                 "same file at an ordinary path, where it was logged and the run went on to report another "
                 "browser's row. Extractions carry the same database at more than one path (data_mirror, and "
                 "/data/data next to /data/user/0), so files are deduplicated on the evidence-relative path "
                 "before reading; one tested image carries the Chrome database at all three of those paths. "
                 "Measured 2026-11-04 by file name across the registered Android extractions: Account Web Data "
                 "is present on 38 of the 51 keys, and its payments_customer_data table held a row on two, "
                 "hc_pixel8pro_a16 and hc_pixel8pro_a17, one each, in the Chrome package, where the Web Data "
                 "beside it held none. The same constructed tree used for Saved Credit Cards (the dexter_ios18 "
                 "Chrome Account Web Data staged under /data/data, /data/user/0 and /data/user/10 beside the "
                 "pixel7a_a14 Web Data) returned three rows, one from Web Data and one per user from Account "
                 "Web Data. Releases through v2026.4.5 did not read Account Web Data. Account Web Data is the "
                 "second database Chromium keeps in the same profile folder as Web Data "
                 "(kAccountWebDataFilename). At the pinned source it is created with two table objects, the "
                 "autofill sync metadata table and the payments autofill table, each of which creates several "
                 "SQL tables (the measured files hold 21 to 34), and the wallet data sync controller is given "
                 "it for transport-only mode and Web Data for full Sync mode; sync_mode.h contrasts "
                 "transport-only mode with full Sync (Sync-the-feature) and says only a subset of data types "
                 "is allowed in it. That reading is verified against the pinned source, which writes schema "
                 "version 153; the measured Account Web Data files run from version 91 to 153, so the reading "
                 "is not established for each of those versions. Database names the file a row came from, Web "
                 "Data or Account Web Data, because Browser Name does not separate the two. Reference: "
                 "Chromium, 'webdata_constants.cc', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/webdata/common/webdata_constants.cc#L11-L12, "
                 "'web_data_service_wrapper.cc', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/webdata_services/web_data_service_wrapper.cc#L241-L261, "
                 "'common_controller_builder.cc', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/browser_sync/common_controller_builder.cc#L683-L686 "
                 "and "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/browser_sync/common_controller_builder.cc#L1324-L1356, "
                 "and 'sync_mode.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/sync/base/sync_mode.h#L10-L14 "
                 ". Reference: Chromium, 'payments_autofill_table.cc', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/autofill/core/browser/webdata/payments/payments_autofill_table.cc "
                 "and 'payments_customer_data.h', "
                 "https://github.com/chromium/chromium/blob/8f4baaae073181e7e0fea1807f8db6ad720dbcb7/components/autofill/core/browser/payments/payments_customer_data.h. "
                 "Android User is the Android user whose app data folder holds the file (0 for data/data); it "
                 "held 0 on the 5 rows of the tested images.",
        "paths": ('*/app_chrome/Default/Web Data*', '*/app_sbrowser/Default/Web Data*',
                  '*/data/*/app_opera/Web Data*', '*/app_webview/Default/Web Data*',
                  '*/app_chrome/Default/Account Web Data*', '*/app_sbrowser/Default/Account Web Data*',
                  '*/data/*/app_opera/Account Web Data*', '*/app_webview/Default/Account Web Data*'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "id",
        "sample_data": {
            "cookbook_a11": "Android 11 | 1 row",
            "pixel7a_a14": "Android 14 | 1 row",
            "sharon_a14": "Android 14 | 1 row",
            "anne_a15": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | 1 row",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    }
}

import os
import sqlite3

from scripts.ilapfuncs import logfunc, artifact_processor, open_sqlite_db_readonly
from scripts.artifacts.chrome import browser_label
from scripts.artifacts.storagePathViews import android_user, unique_files


def _table_exists(cursor, table):
    cursor.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,))
    return cursor.fetchone() is not None


# The two databases Chromium keeps in a profile folder that hold this table.
WEB_DATA_FILES = ('Web Data', 'Account Web Data')


def _unique_web_data(context):
    '''The context's Web Data and Account Web Data files, one copy per duplicate
    storage view, skipping .magisk mirror copies.'''
    kept = []
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if os.path.basename(file_found) not in WEB_DATA_FILES:  # skip -journal and other files
            continue
        relative = str(context.get_relative_path(file_found)).replace('\\', '/')
        if '.magisk' in relative and 'mirror' in relative:
            continue
        kept.append(file_found)
    return unique_files(context, kept)


@artifact_processor
def get_chromePaymentsCustomerData(context):
    all_data = []
    data_headers = ['Customer ID', 'Browser Name', 'Database', 'Android User']
    report_files = []

    for file_found in _unique_web_data(context):
        browser_name = browser_label(file_found)
        user = android_user(context.get_relative_path(file_found))

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue

        # One unreadable database must not end the artifact. A Web Data file
        # left with a hot rollback journal cannot be recovered through a
        # read-only handle, and a device carries one of these files per app
        # that embeds a WebView.
        rows = []
        try:
            cursor = db.cursor()
            if not _table_exists(cursor, 'payments_customer_data'):
                continue
            cursor.execute('SELECT customer_id FROM payments_customer_data')
            rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read {browser_name} payments customer data in {file_found}: {ex}')
            continue
        finally:
            db.close()

        if not rows:
            continue

        report_files.append(file_found)

        for row in rows:
            all_data.append((row[0], browser_name, os.path.basename(file_found), user))

    return data_headers, all_data, '\n'.join(report_files)
