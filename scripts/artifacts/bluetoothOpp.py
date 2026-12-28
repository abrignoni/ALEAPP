__artifacts_v2__ = {
    "get_bluetooth_opp": {
        "name": "Bluetooth File Transfers",
        "description": "Rows of the btopp table in the Android Bluetooth app's btopp.db: transfer records with the Bluetooth device address stored in the destination column (in the AOSP source, the other device's address), the device_name value where the schema has that column, stored file path and file name hint, MIME type, direction, status and byte counts",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-25",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "One row per row of the btopp table of each btopp.db found (the Bluetooth app's database in "
                 "device encrypted storage; each Android user's copy is read separately; where an extraction holds "
                 "the same database under more than one storage path, only the copy under the preferred path is "
                 "read and the others are not compared). When rows come from more than one database a last column "
                 "names it: Android User, the user its path denotes, when each is a different Android user's, "
                 "and Source File otherwise. A copy found under "
                 "data/misc_de/<user>/rollback/<id>/<package>/ is left out when the live database of the same user "
                 "is present and the two are byte identical with the same -wal and -journal content. Otherwise it "
                 "is read as its own database. Its rows, if any, are named by that last column when another "
                 "database also has rows; when it is the only database with rows, the artifact's source path "
                 "names it. Columns read from the table, other than "
                 "Timestamp are reported as stored. Remote Device Address is the destination column. AOSP "
                 "describes it as the Bluetooth device address the transfer is associated with "
                 "(BluetoothShare.java, DESTINATION). For an outbound transfer the sending code stores the remote "
                 "device's address (BluetoothOppManager.java), and for an inbound transfer the receiving code "
                 "stores the remote address reported by the transport, or a fixed placeholder address when the "
                 "transport gives none (BluetoothOppObexServerSession.java), so the column's name does not mean "
                 "the file went to that address. Device Name is the device_name column. It is not in the AOSP "
                 "source cited here, so which device it names and when it is written were not established; it is "
                 "reported as stored. File Path is the _data column and URI the uri column; whether the file still "
                 "exists on the device is not checked. Direction, Visibility, Confirm, Status and Scanned are "
                 "integers reported as stored, not translated. In the AOSP Bluetooth source, direction 0 is "
                 "outbound and 1 inbound; visibility 0 is visible and 1 hidden; confirm 0 is pending, 1 confirmed, "
                 "2 auto-confirmed, 3 denied, 4 timed out and 5 handover-confirmed; status 190 is pending, 192 "
                 "running and 200 success, and codes 400 to 599 are errors (BluetoothShare.java); scanned 0 is not "
                 "media scanned, 1 media scanned and 2 media scan failed (Constants.java, MEDIA_SCANNED). The "
                 "provider fills timestamp with System.currentTimeMillis() when the inserting code gives none "
                 "(BluetoothOppProvider.java, insert). Reference: "
                 "https://android.googlesource.com/platform/packages/modules/Bluetooth/+/745ee92b87ed62b5a8a1bac47d5df8cad623bf59/android/app/src/com/android/bluetooth/opp/. "
                 "Whether a device maker's build uses the same codes was not examined. The two databases with rows "
                 "have a 16-column table with user_version 2, which the cited source does not create (it creates "
                 "14 columns), so the AOSP meanings are applied to rows from builds whose code was not read. "
                 "Timestamp is the timestamp column read as Unix time with the core's magnitude-based unit "
                 "detection (seconds, milliseconds, microseconds or nanoseconds). The value is cut to whole "
                 "seconds, and a zero or empty timestamp is reported as stored. AOSP describes the column as the "
                 "time the transfer was initialized (BluetoothShare.java, TIMESTAMP); whether a device maker's "
                 "build updates it later was not examined. A row is a record in the Bluetooth app's table and is "
                 "not by itself proof that a file reached the other device; the table being empty is not evidence "
                 "that no file was ever transferred over Bluetooth. The Bluetooth app deletes rows itself. In the "
                 "AOSP source a trim that runs each time the Bluetooth app's OPP service is created removes hidden "
                 "rows with a status above 200 and inbound rows still pending confirmation, and once more than 50 "
                 "hidden successful inbound rows exist it removes every row, of any direction or status, with a "
                 "lower ID than the oldest of the 50 kept (BluetoothOppService.java, trimDatabase; Constants.java, "
                 "MAX_RECORDS_IN_DATABASE). Other code paths in the same source also delete rows. The rows "
                 "reported are the ones still in the table. _id is AUTOINCREMENT in the AOSP source and in the two "
                 "databases with rows, so a missing lower ID is consistent with an earlier row having been "
                 "removed; on galaxys10_a10 the single row has ID 2. In the AOSP source the table is created and "
                 "written through the Bluetooth app's OPP content provider (BluetoothOppProvider.java). Whether a "
                 "device maker's build writes it another way was not examined. Transfers made through other "
                 "mechanisms, such as Quick Share, Nearby Share or messaging apps, were not examined, and whether "
                 "any of them leaves a row here is not established. Validation boundary: as of 2026-12-10, "
                 "btopp.db was read from the registered Android corpus images packaged as zip files; images "
                 "packaged as tar or other formats were not swept, and the figures here are for the 21 public "
                 "images among them that hold the database (private images are left out). Those 21 hold it under "
                 "com.android.bluetooth in 14 and com.google.android.bluetooth in 7, and two of them also hold a "
                 "rollback copy. Three schemas were seen: 14 columns (_id, uri, hint, _data, mimetype, direction, "
                 "destination, visibility, confirm, status, total_bytes, current_bytes, timestamp, scanned; "
                 "user_version 1) in 8 images, the same plus device_name and reserved (user_version 2) in 12 "
                 "images, and the 14 plus carrier_name (user_version 2, no device_name) in 1 image. Device Name is "
                 "blank where the column is absent. The carrier_name and reserved columns are not read; reserved "
                 "was NULL in both rows seen. Among those images two databases held rows, one row each (see "
                 "sample_data), both in the 16-column schema: each had direction 1, status 200, confirm 1, scanned "
                 "1 and a 13-digit timestamp, read here as milliseconds. In those images no row was seen in the "
                 "14- or 15-column schema, or in a second Android user's or rollback copy. Second-user row "
                 "handling was exercised on a constructed database (test case casesynthetic_btopp_users); rows in "
                 "the 14- or 15-column schema and in a rollback copy were not exercised, and go through the same "
                 "query with Device Name reported empty where the column is absent.",
        "paths": ('*/com.android.bluetooth/databases/btopp.db*',
                  '*/com.google.android.bluetooth/databases/btopp.db*'),
        "output_types": "standard",
        "artifact_icon": "bluetooth",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.android.bluetooth | 1 row",
            "cookbook_a11": "Android 11 | com.android.bluetooth | 1 row",
            "pixel7a_a14": "Android 14 | com.google.android.bluetooth | 0 rows",
            "russell_a14": "Android 14 | com.google.android.bluetooth | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.bluetooth | 0 rows",
        },
    }
}

import os

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, get_sqlite_db_records, null_absent_columns


def _name_store(data_headers, data_list):
    """Drop the trailing Source File column unless rows come from more than one store.

    With several stores the column becomes Android User when each store is a different
    Android user's, and stays Source File when the users do not tell the stores apart.
    """
    stores = {row[-1] for row in data_list}
    if len(stores) < 2:
        return data_headers[:-1], [row[:-1] for row in data_list]
    users = {store: android_user(store) for store in stores}
    if all(users.values()) and len(set(users.values())) == len(stores):
        return (data_headers[:-1] + ('Android User',),
                [row[:-1] + (users[row[-1]],) for row in data_list])
    return data_headers, data_list


@artifact_processor
def get_bluetooth_opp(context):
    data_headers = (('Timestamp', 'datetime'), 'ID', 'Direction (as stored)', 'Remote Device Address', 'Device Name',
                    'File Path', 'Hint', 'URI', 'MIME Type', 'Status (as stored)', 'Total Bytes',
                    'Current Bytes', 'Visibility (as stored)', 'Confirm (as stored)', 'Scanned (as stored)',
                    'Source File')
    data_list = []
    sources = []
    query = '''
    SELECT
    timestamp,
    _id,
    direction,
    destination,
    device_name,
    _data,
    hint,
    uri,
    mimetype,
    status,
    total_bytes,
    current_bytes,
    visibility,
    confirm,
    scanned
    FROM btopp
    ORDER BY _id;
    '''
    for file_found in unique_files(context):
        if os.path.basename(file_found) != 'btopp.db':
            continue
        relative = context.get_relative_path(file_found)
        before = len(data_list)
        for record in get_sqlite_db_records(file_found, null_absent_columns(file_found, query)):
            data_list.append((convert_unix_ts_to_utc(record[0]),) + tuple(record[1:]) + (relative,))
        if len(data_list) > before:
            sources.append(file_found)

    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)
