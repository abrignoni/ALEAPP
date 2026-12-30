__artifacts_v2__ = {
    "get_installedappsLibrary": {
        "name": "InstalledappsLibrary",
        "description": "Parses rows of the ownership table (purchase_time, account, library_id and doc_id) from the Play Store library.db. A row does not establish that the item is an application or that it was installed on the device.",
        "author": "@abrignoni",
        "creation_date": "2020-03-01",
        "last_update_date": "2026-12-28",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Library Entry Time is ownership.purchase_time. A free app has one too, so it does not show a "
                 "payment. "
                 "Library ID is library_id as stored; its meaning is not established. On the tested "
                 "images it was '3' on all but 58 of 2,420 rows, and each of those 58 held 'licensing' "
                 "or 'u-tpl' and repeated the User, Account and Doc ID of a '3' row that carried a "
                 "Library Entry Time, while the 58 themselves had a blank one. "
                 "Known data (Android 16 emulator, com.android.vending vc 85441140, one free app, "
                 "one Google account): the row was created at the first install, with Library "
                 "Entry Time 1.5 seconds before First Download in the InstalledappsVending artifact. "
                 "Its row and its Library Entry Time did not change across two sequences, uninstalled "
                 "from the Play Store page and reinstalled from that page, then uninstalled with "
                 "adb shell pm uninstall and reinstalled from the Play Store's Manage apps list of "
                 "apps not installed. After the Play Store's own data was cleared (adb shell pm "
                 "clear), the rebuilt library.db held a row for the app with the same Library "
                 "Entry Time to the millisecond. After a second clear done with no network, the table "
                 "had no rows. It stayed empty after the network returned and was filled again, "
                 "with the same value, once the Play Store was force-stopped and started online. "
                 "Source (decompiled base APK of the same build, read, not stepped through): on "
                 "the paths traced (library sync and app acquire), the Play Store copies the value "
                 "unchanged from a field of the library entry in Google's server response and "
                 "does not compute it. Licensing and Play Pass rows are the exception: the app "
                 "writes 0 for them, shown here as a blank Library Entry Time. Other update paths and "
                 "the split APKs were not traced. A library update replaces the row of each entry "
                 "it carries, so the stored value is the one from the most recent update that "
                 "carried the entry. How the server sets the value (which event, which clock) is "
                 "not established. Known data with two Google accounts (Android 16 emulator, two "
                 "free apps; com.android.vending vc 85430840 at the start, updated itself to vc "
                 "85471140 during the run, before the second account signed in): after the first "
                 "account was removed in Settings, the table held no rows. The Play Store updated "
                 "itself within seconds of that check, so the two events are not separated. After "
                 "a second account signed in, the table held only rows for that account. An app "
                 "installed and uninstalled under the first account, then reinstalled under the "
                 "second, got a row for the second account with Library Entry Time during the "
                 "reinstall, about 13 seconds before Android's install time for it. That is later "
                 "than its First Download, which kept the value from the install under the first "
                 "account. An app left installed had no row for the second account at any check, "
                 "the last one within three minutes of a Play Store restart. Not "
                 "tested: app updates, paid apps, in-app purchases, two accounts signed in at "
                 "once, a second "
                 "Android user, a device restore, a physical device, other Android versions, "
                 "other Play Store versions and an uninstall from Settings or the launcher.",
        "paths": ('*/com.android.vending/databases/library.db*',),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.vending vc 84801930 | 73 rows",
            "galaxys10_a10": "Android 10 | com.android.vending vc 82481710 | 62 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.vending vc 85180930 | 116 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.vending vc 84812830 | 69 rows",
            "pixel7a_a14": "Android 14 | com.android.vending vc 84191730 | 145 rows",
            "samsunga53_a14": "Android 14 | com.android.vending vc 84913330 | 128 rows",
            "samsungs20_a13": "Android 13 | com.android.vending vc 84962330 | 162 rows",
            "sharon_a14": "Android 14 | com.android.vending vc 84222730 | 99 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.vending vc 83631220 | 160 rows",
            "userb2_a13": "Android 13 | com.android.vending vc 84371930 | 89 rows",
        },
    }
}

import datetime
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import store_user, unique_files


@artifact_processor
def get_installedappsLibrary(context):
    files_found = unique_files(context)

    data_list = []
    source_paths = []

    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('library.db'):
            continue

        user = store_user(context.get_relative_path(file_found))

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            logfunc(f'InstalledappsLibrary: could not open {context.get_relative_path(file_found)}')
            continue
        source_paths.append(file_found)
        try:
            cursor = db.cursor()
            cursor.execute('''
                SELECT purchase_time, account, library_id, doc_id
                FROM ownership
            ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'InstalledappsLibrary: could not query {context.get_relative_path(file_found)}: {type(ex).__name__}')
            all_rows = []
        finally:
            db.close()

        for row in all_rows:
            purchase_time = datetime.datetime.fromtimestamp(int(row[0]) / 1000, datetime.timezone.utc) if row[0] else ''
            data_list.append((purchase_time, user, row[1], row[2], row[3]))

    data_headers = (('Library Entry Time', 'datetime'), 'User', 'Account', 'Library ID', 'Doc ID')
    return data_headers, data_list, '\n'.join(source_paths)
