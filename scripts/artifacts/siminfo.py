__artifacts_v2__ = {
    "get_siminfo": {
        "name": "siminfo",
        "description": "SIM card details (slot, numbers, IMSI, ICCID, carrier) from the telephony "
                       "provider database",
        "author": "@abrignoni, @G33KF, Claude",
        "creation_date": "2020-03-02",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Read from the siminfo table of telephony.db. Number is the number column. Number "
                 "From Carrier and Number From IMS are the phone_number_source_carrier and "
                 "phone_number_source_ims columns, reported as stored and not compared with Number; "
                 "they are blank where the table has no such column or the value is NULL. Of the seven public test images "
                 "galaxys10_a10, hickman_a13, pixel3_a11, pixel3_a12, pixel7a_a14, samsunga53_a14 and "
                 "userb2_a13, hickman_a13, pixel7a_a14, samsunga53_a14 and userb2_a13 have them, and "
                 "on those four 3 rows had a blank Number and a value in at least one of the two.\n"
                 "SIM Slot (sim_id) is the slot index as stored. AOSP defines -1 in that column as "
                 "SIM not inserted (Reference: AOSP Telephony.java, COLUMN_SIM_SLOT_INDEX and "
                 "SIM_NOT_INSERTED, https://android.googlesource.com/platform/frameworks/base/+/"
                 "299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/provider/"
                 "Telephony.java#4305). A row with -1 is a subscription the table recorded as not "
                 "inserted; nothing here establishes when or why a row got that value. On the seven "
                 "images 8 of 15 rows had -1.\n"
                 "IMSI, ISO Code and Carrier ID are blank where the value is NULL. A table missing any "
                 "one of imsi, iso_country_code or carrier_id is read with all three blank, including "
                 "any of the three it does have. No test image has such a table; a unit test covers "
                 "that path.\n"
                 "MCC and MNC are the siminfo mcc_string and mnc_string values as stored, text, so a "
                 "leading zero is kept; blank where the table has no such column or the value is NULL. "
                 "They are not checked against the IMSI prefix. On the seven images every siminfo "
                 "table had both columns; they were filled on 13 of 15 rows, including 2 of the 4 rows "
                 "with a blank IMSI (one on hickman_a13, one on pixel3_a11), and galaxys10_a10 stored "
                 "an MNC of 01.",
        "paths": ('*/user_de/*/com.android.providers.telephony/databases/telephony.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "info-circle",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.providers.telephony | 1 row",
            "galaxys10_a10": "Android 10 | com.android.providers.telephony | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.android.providers.telephony | 2 rows",
            "hickman_a13": "Android 13 | com.android.providers.telephony | 4 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.providers.telephony | 3 rows",
            "pixel3_a11": "Android 11 | com.android.providers.telephony | 4 rows",
            "pixel3_a12": "Android 12 | com.android.providers.telephony | 2 rows",
            "pixel7a_a14": "Android 14 | com.android.providers.telephony | 1 row",
            "samsunga53_a14": "Android 14 | com.android.providers.telephony | 2 rows",
            "samsungs20_a13": "Android 13 | com.android.providers.telephony | 2 rows",
            "sharon_a14": "Android 14 | com.android.providers.telephony | 2 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.providers.telephony | 2 rows",
            "userb2_a13": "Android 13 | com.android.providers.telephony | 1 row",
        },
    }
}

import sqlite3

from scripts.ilapfuncs import artifact_processor, logdevinfo, open_sqlite_db_readonly, is_sqlite_sidecar

# The {placeholders} are column names chosen by codes_columns() from the table's own columns.
OPTIONAL = '{mcc}, {mnc}, {sim_id}, {carrier_number}, {ims_number}'

PRIMARY_SQL = '''
    SELECT number, imsi, display_name, carrier_name, iso_country_code, carrier_id, icc_id, ''' + OPTIONAL + '''
    FROM siminfo
'''

# An older table has no imsi, iso_country_code or carrier_id; those slots are read as NULL.
FALLBACK_SQL = '''
    SELECT number, NULL, display_name, carrier_name, NULL, NULL, icc_id, ''' + OPTIONAL + '''
    FROM siminfo
'''

OPTIONAL_COLUMNS = {
    'mcc': 'mcc_string',
    'mnc': 'mnc_string',
    'sim_id': 'sim_id',
    'carrier_number': 'phone_number_source_carrier',
    'ims_number': 'phone_number_source_ims',
}


def codes_columns(cursor):
    '''Each optional column where the table has it, else NULL.'''
    cols = {row[1].lower() for row in cursor.execute('PRAGMA table_info(siminfo)')}
    return {key: name if name in cols else 'NULL' for key, name in OPTIONAL_COLUMNS.items()}


@artifact_processor
def get_siminfo(context):
    files_found = context.get_files_found()
    data_list = []
    source_paths = []
    for file_found in files_found:
        file_found = str(file_found).replace('\\', '/')
        # The glob collects the database's -wal/-shm sidecars so SQLite can apply
        # them; they are not databases themselves and must not be opened as one.
        if is_sqlite_sidecar(file_found):
            continue
        # Skip mirrored copies (e.g. magisk mirror) which duplicate the data
        if '/mirror/' in file_found:
            continue
        # Path layout: .../user_de/<uid>/com.android.providers.telephony/databases/telephony.db
        parts = file_found.split('/')
        try:
            uid = parts[-4]
            int(uid)  # uid must be numeric
        except (IndexError, ValueError):
            continue

        db = open_sqlite_db_readonly(file_found)
        if db is None:
            # open_sqlite_db_readonly returns None (and logs the reason) when the
            # database cannot be opened; skip it rather than crashing the artifact.
            continue
        cursor = db.cursor()
        codes = codes_columns(cursor)
        try:
            cursor.execute(PRIMARY_SQL.format(**codes))
        except sqlite3.Error:
            cursor.execute(FALLBACK_SQL.format(**codes))
        all_rows = cursor.fetchall()
        db.close()

        for row in all_rows:
            imsi, iso_code, carrier_id = ('' if value is None else value for value in (row[1], row[4], row[5]))
            mcc, mnc, sim_slot, carrier_number, ims_number = (
                '' if value is None else value for value in row[7:12])
            data_list.append((uid, sim_slot, row[0], carrier_number, ims_number, imsi, row[2], row[3],
                              iso_code, carrier_id, row[6], mcc, mnc))
            logdevinfo(f"<b>SIM Number & IMSI: </b>{row[0] or ''} - {imsi}")
            logdevinfo(f"<b>SIM Display Name: </b>{row[2]}")
        source_paths.append(file_found)

    data_headers = (
        'User ID', 'SIM Slot (sim_id)', ('Number', 'phonenumber'),
        ('Number From Carrier', 'phonenumber'), ('Number From IMS', 'phonenumber'), 'IMSI',
        'Display Name', 'Carrier Name', 'ISO Code', 'Carrier ID', 'ICC ID', 'MCC', 'MNC')
    return data_headers, data_list, '\n'.join(source_paths)
