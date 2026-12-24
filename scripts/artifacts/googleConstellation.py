__artifacts_v2__ = {
    "constellationSimVerifications": {
        "name": "Constellation SIM Verifications",
        "description": "Rows of the sim_verifications table kept by Google Play services "
                       "(constellation.db), with the phone number, IMSI and verification "
                       "time and method.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Device Information",
        "notes": "The sim_slot column can be absent and is reported empty when it is. The state "
                 "column is stored as a raw integer "
                 "and is reported as-is."
                 " When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user, and an Android User column names the user whose storage held each row (blank for a row read from a rollback snapshot, whose user the column does not resolve; no row on the 20 extractions run was read from such a snapshot). On the five tested extractions that read a second Android user's constellation.db (cookbook_a11, russell_a14, russell_pixel6a_a13, samsung_a166u_a16_known_20261117, samsungs20_a13) that user's store held no sim_verifications rows, so Android User held 0 on every tested row.",
        "paths": ('*/com.google.android.gms/databases/constellation.db*',),
        "output_types": "standard",
        "artifact_icon": "smartphone",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gms | 1 row",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 2 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 2 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 1 row",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 1 row",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 2 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    },
}


import sqlite3

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, does_column_exist_in_db, logfunc


@artifact_processor
def constellationSimVerifications(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('constellation.db')]:
        copy_rows = []
        user = android_user(context.get_relative_path(file_found))
        try:
            # older Play services versions do not have the sim_slot column
            slot_column = 'sim_slot' if does_column_exist_in_db(
                file_found, 'sim_verifications', 'sim_slot') else "''"
            db_records = get_sqlite_db_records(file_found, f'''
                SELECT verification_time, phone_number, imsi, sim_readable_number, state,
                       verification_method, {slot_column}
                FROM sim_verifications
                ORDER BY verification_time DESC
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
                    user,
                ))
        except sqlite3.Error as ex:
            logfunc(f'constellationSimVerifications: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('Verification Time', 'datetime'),
        ('Phone Number', 'phonenumber'),
        'IMSI',
        ('SIM Readable Number', 'phonenumber'),
        'State',
        'Verification Method',
        'SIM Slot',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
