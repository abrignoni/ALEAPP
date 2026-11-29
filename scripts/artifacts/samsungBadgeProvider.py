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
        "notes": "More info: https://blog.digital-forensics.it/2025/11/beyond-known-call-to-forensic-research.html",
        "paths": ('*/com.sec.android.provider.badge/databases/badge.db*',),
        "output_types": "standard",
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


from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records


@artifact_processor
def samsungBadgeApps(context):
    data_list = []
    source_path = ''

    for file_found in [f for f in unique_files(context) if f.endswith('badge.db')]:
        db_records = get_sqlite_db_records(file_found, '''
            SELECT package, class, badgecount, hidden, extraData
            FROM apps
            ORDER BY package
        ''')

        for row in db_records:
            source_path = file_found
            data_list.append((row[0], row[1], row[2], row[3], row[4]))

    data_headers = (
        'Package',
        'Class',
        'Badge Count',
        'Hidden',
        'Extra Data',
    )
    return data_headers, data_list, source_path
