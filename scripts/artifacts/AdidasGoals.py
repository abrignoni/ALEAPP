__artifacts_v2__ = {
    "get_adidas_goals": {
        "name": "AdidasGoals",
        "description": "Parses the rows of the goalV2 table in the Adidas Running app's goals database.",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}",
        "creation_date": "2023-04-21",
        "last_update_date": "2026-12-08",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Columns of goalV2 are read by position over 'Select * from goalV2'; the mapping was "
                 "written against one app version, which is not recorded here, and may not hold "
                 "on other versions. The eighth column of the table is not reported. The Start "
                 "Date and End Date values are stored as plain integers and are split into "
                 "YYYY-MM-DD by this parser; that interpretation is not documented by the app "
                 "and is not established."
                 " Created At, Updated At and Deleted At are read as Unix milliseconds and shown in "
                 "UTC; no source for that unit is recorded here.",
        "paths": ('*/com.runtastic.android/databases/goals*',),
        "output_types": "standard",
        "artifact_icon": "activity",
    }
}

import datetime

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, is_sqlite_sidecar


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


def _yyyymmdd(value):
    if value:
        s = str(value)
        return s[:4] + '-' + s[4:6] + '-' + s[6:]
    return ''


@artifact_processor
def get_adidas_goals(context):
    files_found = context.get_files_found()
    logfunc("Processing data for Adidas Goals")
    files_found = [x for x in files_found if not is_sqlite_sidecar(x)]
    source_path = str(files_found[0])
    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    cursor.execute('''
        Select *
        from goalV2
    ''')
    all_rows = cursor.fetchall()
    db.close()

    data_list = []
    for row in all_rows:
        data_list.append((_ms_to_utc(row[11]), _yyyymmdd(row[8]), _yyyymmdd(row[9]), _ms_to_utc(row[12]), _ms_to_utc(row[13]), row[0],
                          row[1], row[2],
                          row[3], row[4], row[5],
                          row[6], row[10]))

    data_headers = (('Created At', 'datetime'), 'Start Date', 'End Date', ('Updated At', 'datetime'), ('Deleted At', 'datetime'), 'ID', 'Metric', 'Remote ID', 'User ID', 'Version', 'Target', 'Recurrence', 'Sport Types')
    return data_headers, data_list, source_path
