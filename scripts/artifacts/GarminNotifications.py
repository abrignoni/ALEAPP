__artifacts_v2__ = {
    "get_garmin_notifications": {
        "name": "Garmin - Notifications",
        "description": "Get Information relative to the notifications stored in the database of the Garmin Connect Mobile application",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-08",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Status Timestamp is statusTimestamp read as Unix milliseconds. It is blank "
                 "where the stored value is 0 or less, which would read as 1970-01-01 00:00:00 "
                 "or earlier; what a stored 0 records is not established.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/notification-database*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 45 rows",
            "pixel3_a12": "Android 12 | 106 rows, 8 with a blank Status Timestamp",
            "hickman_a13": "Android 13 | 17 rows, 3 with a blank Status Timestamp",
        },
    }
}

# Get Information relative to the notifications stored in the database of the Garmin Connect Mobile application
# Author: Fabian Nunes {fabiannunes12@gmail.com}
# Date: 2023-02-24
# Version: 1.0
# Requirements: Python 3.7 or higher

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, convert_human_ts_to_utc


@artifact_processor
def get_garmin_notifications(context):
    files_found = context.get_files_found()
    logfunc("Processing data for Garmin Notifications")
    source_path = str(files_found[0])
    db = open_sqlite_db_readonly(source_path)

    cursor = db.cursor()
    cursor.execute('''
        Select
        status,
        CASE WHEN statusTimestamp > 0
            THEN datetime("statusTimestamp"/1000,'unixepoch') END,
        title,
        message,
        type,
        category,
        packageName
        from notification_info
    ''')

    all_rows = cursor.fetchall()
    data_list = []
    for row in all_rows:
        data_list.append((convert_human_ts_to_utc(row[1]), row[0], row[2], row[3], row[4], row[5], row[6]))

    db.close()

    data_headers = (
        ('Status Timestamp', 'datetime'),
        'Status',
        'Title',
        'Message',
        'Type',
        'Category',
        'Package Name',
    )
    return data_headers, data_list, source_path
