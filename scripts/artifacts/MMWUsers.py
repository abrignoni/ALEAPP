__artifacts_v2__ = {
    "get_map_users": {
        "name": "MapUsers",
        "description": "Get Information related to the user from the Map My Walk app",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}",
        "creation_date": "2023-03-25",
        "last_update_date": "2026-12-08",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Last Login and Date Joined are the last_login and date_joined values read as Unix "
                 "milliseconds and shown in UTC; no source for that unit is recorded here. Birthdate "
                 "is reported as stored.",
        "paths": ('*com.mapmywalk.android2/databases/mmdk_user*',),
        "output_types": "standard",
        "artifact_icon": "map-pin",
        "html_columns": ['Profile Image URL'],
    }
}

import datetime

from scripts.html_safe import esc
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, is_sqlite_sidecar


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


@artifact_processor
def get_map_users(context):
    files_found = context.get_files_found()

    files_found = [x for x in files_found if not is_sqlite_sidecar(x)
                   and not str(x).endswith('_gear') and not str(x).endswith('_gear-journal')]
    source_path = str(files_found[0])
    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    cursor.execute('''
        Select id, username, email, display_name, birthdate, gender, height, weight, timezone,
               date_joined, last_login, location_country, profile_image_medium
        from user_entity
    ''')
    all_rows = cursor.fetchall()
    db.close()
    logfunc(f"Found {len(all_rows)} entries in users")

    data_list = []
    for row in all_rows:
        height = round(row[6], 2) if row[6] is not None else row[6]
        weight = round(row[7], 2) if row[7] is not None else row[7]
        if row[12]:
            # The avatar URL is remote, so an <img> here would make opening the report
            # fetch it and disclose the examination to the service. Report the URL as
            # escaped text instead; the evidence is preserved, nothing is fetched.
            image = esc(row[12])
        else:
            image = 'N/A'
        data_list.append((_ms_to_utc(row[10]), row[4], _ms_to_utc(row[9]), row[0], row[1], row[2],
                          row[3], row[5], height,
                          weight, row[8], row[11], image))

    data_headers = (('Last Login', 'datetime'), 'Birthdate', ('Date Joined', 'datetime'), 'ID', 'Username', 'Email', 'Name', 'Gender', 'Height', 'Weight', 'Timezone', 'Location Country', 'Profile Image URL')
    return data_headers, data_list, source_path
