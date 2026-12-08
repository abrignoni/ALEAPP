__artifacts_v2__ = {
    "get_samsungSmartThings": {
        "name": "samsungSmartThings",
        "description": "Rows of the devices table in the Samsung SmartThings QcDb.db: timeStamp (as UTC), deviceName, deviceType, netType and the three MAC columns as stored. What event timeStamp marks is not established.",
        "author": "Kevin Pagano (@stark4n6), @AlexisBrignoni, Codex",
        "creation_date": "2022-06-13",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Smart Home & Connected Devices",
        "notes": "The first column is the devices table's timeStamp column, read as Unix milliseconds and shown as UTC. What event that value marks is not established, and the column carries the stored field's name for that reason. The database is named QcDb.db on the five registered images found to hold it (anne_a15, cookbook_a11, sharon_a13, sharon_a14, samsung_a166u_a16_known_20261117); not every registered image was listed. The module reads that name and QcDB.db, the only name it read before. The devices table held no rows on any of the five, so the millisecond reading is the module's existing conversion and was not measured.",
        "paths": ('*/com.samsung.android.oneconnect/databases/QcD[Bb].db*',),
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "output_types": "standard",
        "artifact_icon": "file",
    }
}

# Samsung SmartThings
# Author: Kevin Pagano (@stark4n6)
# Date: 2022-06-13
# Artifact version: 0.0.1
# Requirements: none

import os
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, convert_human_ts_to_utc
from scripts.artifacts.storagePathViews import union_view_rows, unique_files


@artifact_processor
def get_samsungSmartThings(context):
    # A copy under another storage spelling is kept when it reads differently,
    # and union_view_rows reports the rows the copies share once.
    files_found = unique_files(context, keep_differing_views=True)
    file_rows = []
    source_paths = []

    for file_found in files_found:
        file_found = str(file_found)
        # QcDb.db on every image seen; QcDB.db is the name the module first read
        if os.path.basename(file_found) not in ('QcDb.db', 'QcDB.db'):
            continue  # Skip all other files

        source_paths.append(file_found)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            cursor.execute('''
            select
            datetime(timeStamp/1000,'unixepoch'),
            deviceName,
            deviceType,
            netType,
            wifiP2pMac,
            btMac,
            bleMac
            from devices
            ''')
            all_rows = cursor.fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Unable to read SmartThings devices in {file_found}: {ex}')
            continue
        finally:
            db.close()
        file_rows.append((file_found, [
            (convert_human_ts_to_utc(row[0]),row[1],row[2],row[3],row[4],row[5],row[6])
            for row in all_rows]))

    data_list = union_view_rows(context, file_rows)

    data_headers = (
        ('timeStamp', 'datetime'),
        'Device Name',
        'Device Type',
        'Net Type',
        'Wifi P2P MAC',
        'Bluetooth MAC',
        'Bluetooth (LE) MAC',
    )
    return data_headers, data_list, '\n'.join(source_paths)
