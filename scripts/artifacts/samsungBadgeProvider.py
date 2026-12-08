__artifacts_v2__ = {
    "samsungBadgeApps": {
        "name": "Samsung Badge Provider",
        "description": "App icon badge counts recorded by the Samsung badge provider "
                       "(badge.db, apps table): the package and activity each badge belongs "
                       "to, its count, and the hidden and extraData columns as stored.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "More info: https://blog.digital-forensics.it/2025/11/beyond-known-call-to-forensic-research.html"
                 " When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.sec.android.provider.badge/databases/badge.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "bell",
        "sample_data": {
            "anne_a15": "Android 15 | com.sec.android.provider.badge | 18 rows",
            "galaxys10_a10": "Android 10 | com.sec.android.provider.badge | 11 rows",
            "samsunga53_a14": "Android 14 | com.sec.android.provider.badge | 10 rows",
            "samsungs20_a13": "Android 13 | com.sec.android.provider.badge | 19 rows",
            "sharon_a14": "Android 14 | com.sec.android.provider.badge | 24 rows",
        },
    },
}


import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, logfunc


@artifact_processor
def samsungBadgeApps(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('badge.db')]:
        copy_rows = []
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT package, class, badgecount, hidden, extraData
                FROM apps
                ORDER BY package
            ''')

            for row in db_records:
                copy_rows.append((row[0], row[1], row[2], row[3], row[4]))
        except sqlite3.Error as ex:
            logfunc(f'samsungBadgeApps: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        'Package',
        'Class',
        'Badge Count',
        'Hidden',
        'Extra Data',
    )
    return data_headers, data_list, '\n'.join(sources)
