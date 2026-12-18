# pylint: disable=W0718
__artifacts_v2__ = {
    "get_browserlocation": {
        "name": "Browser Location",
        "description": "Parses cached geolocation positions (timestamp read as Unix milliseconds and shown as UTC, latitude, longitude and accuracy) from the Android Browser CachedGeoposition.db.",
        "author": "@markmckinnon",
        "creation_date": "2021-03-17",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "The store is CachedGeoposition.db in the app_geolocation folder of the stock Android Browser "
                 "(com.android.browser). None of the images in sample_data holds it, so no row has been checked "
                 "against real data.",
        "paths": ('*/com.android.browser/app_geolocation/CachedGeoposition.db*',),
        "output_types": "standard",
        "artifact_icon": "map-pin",
        "sample_data": {
            "anne_a15": "Android 15 | no com.android.browser package in the file listing, 0 rows",
            "cookbook_a11": "Android 11 | no com.android.browser package in the file listing, 0 rows",
            "dragna_pixel9a_a16": "Android 16 | no com.android.browser package in the file listing, 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | no com.android.browser package in the file listing, 0 rows",
            "emu_a15_bugreport_known_20261116": "Android 15 | no com.android.browser package in the file listing, 0 rows",
            "galaxys10_a10": "Android 10 | no com.android.browser package in the file listing, 0 rows",
            "hc_pixel8pro_a17": "Android 17 | no com.android.browser package in the file listing, 0 rows",
            "hickman_a13": "Android 13 | no com.android.browser package in the file listing, 0 rows",
            "kevin_pocox7_a15": "Android 15 | no com.android.browser package in the file listing, 0 rows",
            "pixel3_a11": "Android 11 | no com.android.browser package in the file listing, 0 rows",
            "pixel3_a12": "Android 12 | no com.android.browser package in the file listing, 0 rows",
            "pixel7a_a14": "Android 14 | no com.android.browser package in the file listing, 0 rows",
            "russell_a14": "Android 14 | no com.android.browser package in the file listing, 0 rows",
            "russell_pixel6a_a13": "Android 13 | no com.android.browser package in the file listing, 0 rows",
            "s20fe_a13": "Android 13 | no com.android.browser package in the file listing, 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | no com.android.browser package in the file listing, 0 rows",
            "samsunga53_a14": "Android 14 | no com.android.browser package in the file listing, 0 rows",
            "samsungs20_a13": "Android 13 | no com.android.browser package in the file listing, 0 rows",
            "sharon_a13": "Android 13 | com.android.browser appears only as a folder under shared storage pictures, no app data folder, 0 rows",
            "sharon_a14": "Android 14 | com.android.browser appears only as a folder under shared storage pictures, no app data folder, 0 rows",
            "userb2_a13": "Android 13 | no com.android.browser package in the file listing, 0 rows",
        },
    }
}

import datetime

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, is_sqlite_sidecar


@artifact_processor
def get_browserlocation(context):
    files_found = context.get_files_found()

    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if file_found.endswith('-db'):
            continue

        source_path = file_found
        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        try:
            cursor.execute('SELECT timestamp/1000, latitude, longitude, accuracy FROM CachedPosition;')
            all_rows = cursor.fetchall()
        except Exception as e:
            logfunc(str(e))
            all_rows = []
        db.close()

        for row in all_rows:
            timestamp = datetime.datetime.fromtimestamp(int(row[0]), datetime.timezone.utc) if row[0] else ''
            data_list.append((timestamp, row[1], row[2], row[3]))

    data_headers = (('timestamp', 'datetime'), 'latitude', 'longitude', 'accuracy')
    return data_headers, data_list, source_path
