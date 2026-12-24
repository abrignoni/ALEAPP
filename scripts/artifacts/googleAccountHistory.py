__artifacts_v2__ = {
    "gmsAccountHistory": {
        "name": "Google Account History",
        "description": "History of Google accounts on the device recorded by Google Play "
                       "services (google_account_history.db, AccountHistory table). The "
                       "change type is stored as a raw integer and is reported as-is.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "The description of the store follows the cited post. Reference: Mattia Epifani, "
                 "'A first look at Android 14 forensics', "
                 "https://blog.digital-forensics.it/2024/01/a-first-look-at-android-14-forensics.html"
                 " When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user, and an Android User column names the user whose storage held each row (blank for a row read from a rollback snapshot, whose user the column does not resolve; no tested image carried such a snapshot of this store). Change Data held no value (NULL) on every row read in testing.",
        "paths": ('*/com.google.android.gms/databases/google_account_history.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gms | 1 row",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 1 row",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 2 rows across 2 Android users",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 2 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 2 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 1 row",
            "userb2_a13": "Android 13 | com.google.android.gms | 1 row",
        },
    },
}


import sqlite3

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc


@artifact_processor
def gmsAccountHistory(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('google_account_history.db')]:
        copy_rows = []
        user = android_user(context.get_relative_path(file_found))
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT account_name, change_type, event_index, change_data
                FROM AccountHistory
                ORDER BY id
            ''')

            for row in db_records:
                copy_rows.append((row[0], user, row[1], row[2], row[3]))
        except sqlite3.Error as ex:
            logfunc(f'gmsAccountHistory: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        'Account Name',
        'Android User',
        'Change Type',
        'Event Index',
        'Change Data',
    )
    return data_headers, data_list, '\n'.join(sources)
