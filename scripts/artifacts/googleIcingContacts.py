__artifacts_v2__ = {
    "gmsIcingContacts": {
        "name": "Icing Contacts",
        "description": "Rows of the contacts table in Google Play services' icing_contacts.db. "
                       "Kept separately from the Contacts "
                       "database.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user, and an Android User column names the user whose storage held each row (blank for a row read from a rollback snapshot, whose user the column does not resolve; no row on the 20 extractions run was read from such a snapshot). On russell_a14 and russell_pixel6a_a13 the column took the values 0 and 10, separating two Android users' contacts. On the other 16 tested extractions with rows Android User held 0 on every row; three of them (cookbook_a11, samsung_a166u_a16_known_20261117, samsungs20_a13) hold a second user's icing_contacts.db with no contacts rows.",
        "paths": ('*/com.google.android.gms/databases/icing_contacts.db*',),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gms | 7 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 3 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 9 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 4 rows",
            "russell_a14": "Android 14 | com.google.android.gms | 9 rows across 2 Android users (0, 10)",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 3 rows across 2 Android users (0, 10)",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 4 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 5 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 19 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    },
    "gmsIcingContactMethods": {
        "name": "Icing Contact Methods",
        "description": "Individual phone numbers, e-mail addresses and postal addresses "
                       "from the Google Play services contacts index (icing_contacts.db, "
                       "phones/emails/postals tables). The type is stored as a raw integer "
                       "and is reported as-is.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "When the extraction holds this database under more than one storage path for the same Android user (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is not repeated for each copy, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. Each Android user's copy is read on its own, so a row two users both hold is reported for each user, and an Android User column names the user whose storage held each row (blank for a row read from a rollback snapshot, whose user the column does not resolve; no row on the 20 extractions run was read from such a snapshot). On russell_a14 the column took the values 0 and 10, separating two Android users' contact methods. On the other 17 tested extractions with rows Android User held 0 on every row; four of them hold a second user's icing_contacts.db with no phones, emails or postals rows (cookbook_a11, russell_pixel6a_a13, samsung_a166u_a16_known_20261117, samsungs20_a13).",
        "paths": ('*/com.google.android.gms/databases/icing_contacts.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "book",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gms | 8 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 3 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 2 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 19 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 16 rows",
            "russell_a14": "Android 14 | com.google.android.gms | 24 rows across 2 Android users (0, 10)",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 4 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 4 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 6 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 26 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    },
}


import sqlite3

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, does_column_exist_in_db, logfunc


@artifact_processor
def gmsIcingContacts(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('icing_contacts.db')]:
        copy_rows = []
        user = android_user(context.get_relative_path(file_found))
        try:
            # older Play services versions lack the last_updated_timestamp and starred columns
            updated_column = 'last_updated_timestamp' if does_column_exist_in_db(
                file_found, 'contacts', 'last_updated_timestamp') else "''"
            starred_column = 'starred' if does_column_exist_in_db(
                file_found, 'contacts', 'starred') else "''"
            db_records = get_sqlite_db_records(file_found, f'''
                SELECT {updated_column}, contact_id, display_name, given_names, nickname,
                       organization, note, emails, phone_numbers, postal_address,
                       times_contacted, {starred_column}, lookup_key
                FROM contacts
                ORDER BY display_name
            ''')

            for row in db_records:
                copy_rows.append((
                    convert_unix_ts_to_utc(row[0]) if row[0] else '',
                    row[1],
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
                    user,
                ))
        except sqlite3.Error as ex:
            logfunc(f'gmsIcingContacts: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('Last Updated', 'datetime'),
        'Contact ID',
        'Display Name',
        'Given Names',
        'Nickname',
        'Organization',
        'Note',
        'Emails',
        'Phone Numbers',
        'Postal Address',
        'Times Contacted',
        'Starred',
        'Lookup Key',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def gmsIcingContactMethods(context):
    file_rows = []
    sources = []

    for file_found in [f for f in unique_files(context, keep_differing_views=True) if f.endswith('icing_contacts.db')]:
        copy_rows = []
        user = android_user(context.get_relative_path(file_found))
        try:
            db_records = get_sqlite_db_records(file_found, '''
                SELECT m.kind, m.value, m.label, m.type, m.contact_id, c.display_name
                FROM (
                    SELECT 'Phone' AS kind, phone AS value, label, type, contact_id FROM phones
                    UNION ALL
                    SELECT 'Email' AS kind, email AS value, label, type, contact_id FROM emails
                    UNION ALL
                    SELECT 'Postal' AS kind, postal AS value, label, type, contact_id FROM postals
                ) AS m
                LEFT JOIN contacts AS c ON c.contact_id = m.contact_id
                ORDER BY c.display_name, m.kind, m.contact_id, m.value, m.label, m.type
            ''')

            for row in db_records:
                copy_rows.append((row[5], row[0], row[1], row[2], row[3], row[4], user))
        except sqlite3.Error as ex:
            logfunc(f'gmsIcingContactMethods: stopped reading {context.get_relative_path(file_found)} after {len(copy_rows)} row(s): {type(ex).__name__}: {ex}')
        sources.append(file_found)
        file_rows.append((file_found, copy_rows))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        'Display Name',
        'Kind',
        'Value',
        'Label',
        'Type',
        'Contact ID',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
