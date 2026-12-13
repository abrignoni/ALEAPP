__artifacts_v2__ = {
    "extract_android_auto": {
        "name": "Android Auto - Allowed Cars",
        "description": "Rows of the allowedcars table in Android Auto's carservicedata.db: car and head unit details, with the connectiontime column read as a Unix millisecond time",
        "author": "its5Q, @AlexisBrignoni, Codex",
        "creation_date": "2025-07-28",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "One row per row of the allowedcars table. On every copy examined the same database also has a rejectedcars "
                 "table with the same columns; the Android Auto - Rejected Cars artifact reads it. Android Auto is closed source and what places "
                 "a car in allowedcars, or what event the connectiontime column marks, is not established; a row is "
                 "not by itself shown to be a completed connection. The connectiontime column is declared INTEGER and "
                 "held a 13-digit value on all 15 rows found in 8 of the 11 corpus images that hold the database, and on all 8 rows of one further Android 16 image, read here as Unix milliseconds and shown "
                 "in UTC to the second. Each carservicedata.db is read once per Android user; duplicate storage views of one copy are collapsed to one. Android User is the Android user number taken from the path of the copy a row came from. data/data is read as user 0. It is blank when the path is not under an app data folder, as for a rollback snapshot.",
        "paths": ('*/com.google.android.projection.gearhead/databases/carservicedata.db*'),
        "output_types": "standard",
        "artifact_icon": "truck",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.projection.gearhead vc 151653424 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.google.android.projection.gearhead vc 152653624 | 3 rows",
            "pixel7a_a14": "Android 14 | com.google.android.projection.gearhead vc 123642624 | 1 row",
            "samsunga53_a14": "Android 14 | com.google.android.projection.gearhead vc 156654484 | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.projection.gearhead vc 124642854 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.projection.gearhead vc 97632214 | 2 rows",
            "userb2_a13": "Android 13 | com.google.android.projection.gearhead vc 132644464 | 0 rows",
        },
    },
    "extract_android_auto_rejected": {
        "name": "Android Auto - Rejected Cars",
        "description": "Rows of the rejectedcars table in Android Auto's carservicedata.db: car and head unit details, with the connectiontime column read as a Unix millisecond time",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-25",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Travel & Vehicles",
        "notes": "One row per row of the rejectedcars table, which has the same columns as allowedcars and is read "
                 "with the same code as Android Auto - Allowed Cars, whose notes describe the connectiontime column. Android Auto "
                 "is closed source and what places a car in rejectedcars, or what event the connectiontime column "
                 "marks, is not established; the table name is the only thing the database says about why a row is "
                 "there. Validation boundary: in the three Android 16 databases examined, and in all 20 copies of the "
                 "database in 11 corpus images (database user_version 10 to 13, 16 to 24 columns), the rejectedcars "
                 "table was present with the same columns as allowedcars and held no rows, so the stored values of a rejectedcars "
                 "row (including whether connectiontime and the Wi-Fi columns are filled the way allowedcars rows "
                 "are) have not been decoded from real data, and the row handling was exercised on a constructed "
                 "database only. An empty table is not evidence that no car was ever rejected. Each carservicedata.db is read once per Android user; duplicate storage views of one copy are collapsed to one. Android User is the Android user number taken from the path of the copy a row came from. data/data is read as user 0. It is blank when the path is not under an app data folder, as for a rollback snapshot.",
        "paths": ('*/com.google.android.projection.gearhead/databases/carservicedata.db*',),
        "output_types": "standard",
        "artifact_icon": "truck",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.projection.gearhead vc 151653424 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.projection.gearhead vc 152653624 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.projection.gearhead vc 123642624 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.projection.gearhead vc 97632214 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.projection.gearhead vc 132644464 | 0 rows",
        },
    }
}

import os

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, null_absent_columns, convert_unix_ts_to_utc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import android_user, unique_files

_CARS_QUERY = '''
    SELECT
    connectiontime,
    manufacturer,
    model,
    modelyear,
    bluetoothaddress,
    wifissid,
    wifibssid,
    wifipassword,
    headUnitMake,
    headUnitModel,
    headUnitSoftwareVersion,
    vehicleidclient
    FROM {table};
    '''


def _has_table(source_path, table):
    db = open_sqlite_db_readonly(source_path)
    if not db:
        return False
    try:
        return db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone() is not None
    finally:
        db.close()


def _car_rows(context, table):
    """(rows, source paths) of one table in every carservicedata.db found.

    table is one of two fixed names below, never a value from the evidence. A database
    without the table (an older one) contributes no rows.
    """
    query = _CARS_QUERY.format(table=table)
    data_list = []
    sources = []
    for source_path in unique_files(context):
        if os.path.basename(source_path) != 'carservicedata.db':
            continue
        sources.append(source_path)
        if not _has_table(source_path, table):
            continue
        user = android_user(context.get_relative_path(source_path))
        for record in get_sqlite_db_records(source_path, null_absent_columns(source_path, query)):
            connectiontime = convert_unix_ts_to_utc(record[0])
            data_list.append((connectiontime, record[1], record[2], record[3], record[4], record[5], record[6], record[7], record[8], record[9], record[10], record[11], user))
    return data_list, '\n'.join(sources)


@artifact_processor
def extract_android_auto(context):
    data_headers = (('connectiontime', 'datetime'), 'Manufacturer', 'Model', 'Year', 'Bluetooth MAC', 'Wi-Fi SSID', 'Wi-Fi BSSID', 'Wi-Fi Password', 'Head Unit Make', 'Head Unit Model', 'Head Unit Software Version', 'Vehicle Client ID', 'Android User')
    data_list, source_path = _car_rows(context, 'allowedcars')

    return data_headers, data_list, source_path


@artifact_processor
def extract_android_auto_rejected(context):
    data_headers = (('connectiontime', 'datetime'), 'Manufacturer', 'Model', 'Year', 'Bluetooth MAC', 'Wi-Fi SSID', 'Wi-Fi BSSID', 'Wi-Fi Password', 'Head Unit Make', 'Head Unit Model', 'Head Unit Software Version', 'Vehicle Client ID', 'Android User')
    data_list, source_path = _car_rows(context, 'rejectedcars')

    return data_headers, data_list, source_path
