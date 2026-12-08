__artifacts_v2__ = {
    "samsungPrivacyDashboardAccess": {
        "name": "Samsung Privacy Dashboard Permission Access",
        "description": "Permission accesses logged by the Samsung Privacy Dashboard "
                       "(permission_db, permissionAccessInformations table): the accessing "
                       "package, permission group, access time and the BACKGROUND value as stored. "
                       "The operation code is stored as a raw integer and is reported as-is.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "More info: https://blog.digital-forensics.it/2025/11/beyond-known-call-to-forensic-research.html. "
                 "Where a permission_db has no UID column the UID cell is left empty."
                 " When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.samsung.android.privacydashboard/databases/permission_db*',),
        "output_types": "standard",
        "artifact_icon": "eye",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.privacydashboard | 3758 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.privacydashboard | 326 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.privacydashboard | 239 rows",
            "sharon_a14": "Android 14 | com.samsung.android.privacydashboard | 2232 rows",
        },
    },
}


import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, does_column_exist_in_db, logfunc


@artifact_processor
def samsungPrivacyDashboardAccess(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('permission_db')]:
        copy_rows = []
        try:
            # older One UI versions do not have the UID column
            uid_column = 'UID' if does_column_exist_in_db(
                file_found, 'permissionAccessInformations', 'UID') else "''"
            db_records = get_sqlite_db_records(file_found, f'''
                SELECT ACCESS_TIME, PACKAGE_NAME, PERMISSION_GROUP_ID, OPERATION_CODE,
                       BACKGROUND, PROXY_NAME, PROXY_ATTRIBUTION_TAG, {uid_column}
                FROM permissionAccessInformations
                ORDER BY ACCESS_TIME DESC, permissionAccessInformations.rowid
            ''')

            for row in db_records:
                copy_rows.append((
                    convert_unix_ts_to_utc(row[0]),
                    row[1],
                    row[2],
                    row[3],
                    row[4],
                    row[5],
                    row[6],
                    row[7],
                ))
        except sqlite3.Error as ex:
            logfunc(f'samsungPrivacyDashboardAccess: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('Access Time', 'datetime'),
        'Package Name',
        'Permission Group',
        'Operation Code',
        'Background',
        'Proxy Name',
        'Proxy Attribution Tag',
        'UID',
    )
    return data_headers, data_list, '\n'.join(sources)
