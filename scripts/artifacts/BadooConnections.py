__artifacts_v2__ = {
    "get_badoo_conn": {
        "name": "BadooConnections",
        "description": "Rows from the Badoo CombinedConnectionsDatabase (com.badoo.mobile): name, "
                       "gender, origin, sort timestamp, avatar URL and display message",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}",
        "creation_date": "2023-05-03",
        "last_update_date": "2026-12-24",
        "requirements": "Python 3.7 or higher",
        "category": "Dating",
        "notes": "Sort Timestamp is read as Unix milliseconds and shown in UTC; no source for that "
                 "unit is recorded here. The other columns are as stored.",
        "sample_data": {
            "anne_a15": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "cookbook_a11": "Android 11 | com.badoo.mobile not in the file listing, 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss2_v3": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss_v17": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss_v6": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "emu_a15_oss_v9": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "galaxys10_a10": "Android 10 | com.badoo.mobile not in the file listing, 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.badoo.mobile not in the file listing, 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.badoo.mobile not in the file listing, 0 rows",
            "hickman_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.badoo.mobile not in the file listing, 0 rows",
            "pixel3_a11": "Android 11 | com.badoo.mobile not in the file listing, 0 rows",
            "pixel3_a12": "Android 12 | com.badoo.mobile not in the file listing, 0 rows",
            "pixel7a_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "russell_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "s20fe_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.badoo.mobile not in the file listing, 0 rows",
            "samsunga53_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "samsungs20_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "sharon_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
            "sharon_a14": "Android 14 | com.badoo.mobile not in the file listing, 0 rows",
            "userb2_a13": "Android 13 | com.badoo.mobile not in the file listing, 0 rows",
        },
        "paths": ('*com.badoo.mobile/databases/CombinedConnectionsDatabase*',),
        "output_types": "standard",
        "artifact_icon": "users",
    }
}

import datetime

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly


@artifact_processor
def get_badoo_conn(context):
    files_found = context.get_files_found()

    files_found = [x for x in files_found if not str(x).endswith('wal') and not str(x).endswith('shm')
                   and not str(x).endswith('journal')]
    source_path = str(files_found[0])
    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    cursor.execute('''
        Select id, name, gender, origin, sort_timestamp, avatar_url, display_message
        from connection
    ''')
    all_rows = cursor.fetchall()
    db.close()
    logfunc(f"Found {len(all_rows)} entries in connection")

    data_list = []
    for row in all_rows:
        sort_timestamp = datetime.datetime.fromtimestamp(int(row[4]) / 1000, datetime.timezone.utc) if row[4] else ''
        # The avatar URL is remote, so an <img> here would make opening the report
        # fetch it and disclose the examination to the service. Report the URL as
        # text instead; the evidence is preserved, nothing is fetched.
        avatar_url = row[5] or ''
        data_list.append((sort_timestamp, row[0], row[1], row[2], row[3], avatar_url, row[6]))

    data_headers = (('Sort Timestamp', 'datetime'), 'ID', 'Name', 'Gender', 'Origin', 'Avatar URL', 'Display Message')
    return data_headers, data_list, source_path
