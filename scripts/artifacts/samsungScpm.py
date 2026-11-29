__artifacts_v2__ = {
    "samsungScpmDevices": {
        "name": "Samsung Cloud Platform Devices",
        "description": "Devices recorded by the Samsung Cloud Platform Manager (scpmv2.db, "
                       "devices table): device alias, model, OS version, country and SIM "
                       "codes, with the registration and last access times.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-07-30",
        "requirements": "none",
        "category": "Device Information",
        "notes": "When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user.",
        "paths": ('*/com.samsung.android.scpm/databases/scpmv2.db*',),
        "output_types": "standard",
        "artifact_icon": "cloud",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.scpm | 1 row",
            "samsunga53_a14": "Android 14 | com.samsung.android.scpm | 1 row",
            "samsungs20_a13": "Android 13 | com.samsung.android.scpm | 1 row",
            "sharon_a14": "Android 14 | com.samsung.android.scpm | 1 row",
        },
    },
}


import sqlite3

from scripts.artifacts.storagePathViews import union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, does_table_exist_in_db, logfunc


@artifact_processor
def samsungScpmDevices(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('scpmv2.db')]:
        copy_rows = []
        try:
            # some One UI builds (seen on an SM-G991B image) ship scpmv2.db without a
            # devices table; skip those rather than raising "no such table: devices"
            if not does_table_exist_in_db(file_found, 'devices'):
                continue
            db_records = get_sqlite_db_records(file_found, '''
                SELECT registration_time, last_access_time, alias, type, model_name,
                       model_code, os_type, os_version, platform_version, country_code,
                       sim_mcc, sim_mnc, csc, id
                FROM devices
                ORDER BY registration_time DESC
            ''')

            for row in db_records:
                copy_rows.append((
                    convert_unix_ts_to_utc(row[0]),
                    convert_unix_ts_to_utc(row[1]),
                    row[2],
                    row[3],
                    row[4],
                    row[5],
                    row[6],
                    row[7],
                    row[8],
                    row[9],
                    row[10],
                    row[11],
                    row[12],
                    row[13],
                ))
        except sqlite3.Error as ex:
            logfunc(f'samsungScpmDevices: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('Registration Time', 'datetime'),
        ('Last Access Time', 'datetime'),
        'Alias',
        'Type',
        'Model Name',
        'Model Code',
        'OS Type',
        'OS Version',
        'Platform Version',
        'Country Code',
        'SIM MCC',
        'SIM MNC',
        'CSC',
        'Device ID',
    )
    return data_headers, data_list, '\n'.join(sources)
