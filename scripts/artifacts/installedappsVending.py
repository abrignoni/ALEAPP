__artifacts_v2__ = {
    "get_installedappsVending": {
        "name": "InstalledappsVending",
        "description": "Parses application records (package, title, first download, last updated and install request times, install reason, requesting package and account) from the appstate table of the Play Store localappstate.db.",
        "author": "@abrignoni",
        "creation_date": "2020-03-01",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "A row records an application known to the appstate table. Auto Update? shows "
                 "Yes when auto_update is 1 and is blank for 0; any other stored value is "
                 "shown as stored, and a NULL is blank. What auto_update 1 means is not "
                 "established: every row in the runs checked held 1, including rows written after "
                 "the Play Store's data was cleared. Install Reason is reported as stored and is "
                 "blank where the table has no install_reason column. "
                 "Install Request Time is install_request_timestamp_ms read as Unix milliseconds; which "
                 "event sets it is not established. It can hold a time on a row whose First Download is "
                 "blank. Requesting Package is requesting_package_name as stored and is blank on most "
                 "rows. Whether the application "
                 "was still installed at the time of extraction is not established by its presence "
                 "here. Known data (Android 16 emulator, com.android.vending vc 85441140, one "
                 "free app, one Google account): First Download did not change across two "
                 "sequences, uninstalled from the Play Store page and reinstalled from that page, "
                 "then uninstalled with adb shell pm uninstall and reinstalled from the Play "
                 "Store's Manage apps list of apps not installed. The row was still in the table "
                 "when checked less than a minute after each uninstall. After the Play Store's "
                 "own data was cleared (adb shell pm clear), with the app still installed, the "
                 "table held a row for the app with First Download blank (stored as 0) and "
                 "Account blank (stored as NULL) when checked within two minutes. Known data with "
                 "two Google accounts (Android 16 emulator, two free apps; com.android.vending vc "
                 "85430840 at the start, updated itself to vc 85471140 during the run, before the "
                 "second account signed in): after the "
                 "first account was removed in Settings, both apps' rows were still in the table "
                 "with Account unchanged. An app uninstalled under the first account and "
                 "reinstalled under a second kept First Download from the first install, and its "
                 "Account changed to the second account. The row of an app left installed kept "
                 "the first account. Not tested: app updates, paid apps, two accounts signed in "
                 "at once, a second Android user, a device restore, a "
                 "physical device, other Android versions, other Play Store versions and an "
                 "uninstall from Settings or the launcher.",
        "paths": ('*/com.android.vending/databases/localappstate.db*',),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.vending vc 84801930 | 93 rows",
            "galaxys10_a10": "Android 10 | com.android.vending vc 82481710 | 56 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.vending vc 85180930 | 147 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.vending vc 84812830 | 97 rows",
            "pixel7a_a14": "Android 14 | com.android.vending vc 84191730 | 155 rows",
            "samsunga53_a14": "Android 14 | com.android.vending vc 84913330 | 68 rows",
            "samsungs20_a13": "Android 13 | com.android.vending vc 84962330 | 150 rows",
            "sharon_a14": "Android 14 | com.android.vending vc 84222730 | 122 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.vending vc 83631220 | 204 rows",
            "userb2_a13": "Android 13 | com.android.vending vc 84371930 | 107 rows",
        },
    }
}

import datetime
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, does_column_exist_in_db
from scripts.artifacts.storagePathViews import store_user, unique_files


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


@artifact_processor
def get_installedappsVending(context):
    files_found = unique_files(context)

    data_list = []
    source_paths = []
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('localappstate.db'):
            continue

        user = store_user(context.get_relative_path(file_found))

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            logfunc(f'InstalledappsVending: could not open {context.get_relative_path(file_found)}')
            continue
        source_paths.append(file_found)

        # Columns some Play Store versions lack are read as blank.
        optional = ', '.join(
            column if does_column_exist_in_db(file_found, 'appstate', column) else f"'' AS {column}"
            for column in ('install_reason', 'install_request_timestamp_ms', 'requesting_package_name'))

        try:
            cursor = db.cursor()
            cursor.execute(f'''
                SELECT first_download_ms, package_name, title, last_update_timestamp_ms,
                       CASE auto_update WHEN '0' THEN '' WHEN '1' THEN 'Yes' ELSE auto_update END AS 'Auto_Updated',
                       account, {optional}
                FROM appstate
            ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'InstalledappsVending: could not query {context.get_relative_path(file_found)}: {type(ex).__name__}')
            all_rows = []
        finally:
            db.close()

        for (first_download, package, title, last_updated, auto_update, account, reason, requested,
             requesting_package) in all_rows:
            data_list.append((_ms_to_utc(first_download), _ms_to_utc(last_updated), _ms_to_utc(requested), user,
                              package, title, reason, requesting_package, auto_update, account))

    data_headers = (('First Download', 'datetime'), ('Last Updated', 'datetime'),
                    ('Install Request Time', 'datetime'), 'User', 'Package Name', 'Title', 'Install Reason',
                    'Requesting Package', 'Auto Update?', 'Account')
    return data_headers, data_list, '\n'.join(source_paths)
