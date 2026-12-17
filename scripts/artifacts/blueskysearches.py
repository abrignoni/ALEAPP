__artifacts_v2__ = {
    "get_blueskysearches": {
        "name": "Bluesky - Searches",
        "description": "Search terms stored by the Bluesky app",
        "author": "DFIRcon 2025 Miami",
        "creation_date": "2024-11-15",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Social Media",
        "notes": "None of the 21 images in sample_data holds this app's package; they are checked absences.",
        "paths": ('*/xyz.blueskyweb.app/databases/RKStorage*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "search",
        "sample_data": {
            "anne_a15": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "cookbook_a11": "Android 11 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "dragna_pixel9a_a16": "Android 16 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "emu_a15_oss_v7": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "galaxys10_a10": "Android 10 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hc_pixel8pro_a16": "Android 16 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hc_pixel8pro_a17": "Android 17 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "hickman_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "kevin_pocox7_a15": "Android 15 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel3_a11": "Android 11 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel3_a12": "Android 12 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "pixel7a_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "russell_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "russell_pixel6a_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "s20fe_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 166 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsunga53_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "samsungs20_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "sharon_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "sharon_a14": "Android 14 | no xyz.blueskyweb.app package in the file listing, 0 rows",
            "userb2_a13": "Android 13 | no xyz.blueskyweb.app package in the file listing, 0 rows",
        },
    }
}

import json

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly


@artifact_processor
def get_blueskysearches(context):
    files_found = context.get_files_found()

    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('RKStorage'):
            continue

        source_path = file_found
        db = open_sqlite_db_readonly(file_found)
        cursor = db.cursor()
        cursor.execute('''
            SELECT key, value
            FROM catalystLocalStorage
            WHERE key like 'searchHistory'
        ''')
        all_rows = cursor.fetchall()
        db.close()

        for row in all_rows:
            searches = json.loads(row[1])
            for item in searches:
                data_list.append((item,))

    data_headers = ('Searches',)
    return data_headers, data_list, source_path
