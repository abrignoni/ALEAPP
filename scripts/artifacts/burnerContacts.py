__artifacts_v2__ = {
    "get_burnerContacts": {
        "name": "Burner - Contacts",
        "description": "Contacts saved in the Burner app, from ContactEntity in burnerDatabase.db: name, "
                       "phone number, blocked setting and notes.",
        "author": "Heather Charpentier (With Tons of Help from Alexis Brignoni!), @AlexisBrignoni, Claude",
        "version": "0.0.2",
        "creation_date": "2024-02-15",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Notes is the stored notes object as JSON text, blank when it is empty. Notes was blank on "
                 "the one contact of the tested image.",
        "paths": ('*/com.adhoclabs.burner/databases/burnerDatabase.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "hickman_a13": "Android 13 | 0 rows (older app version, no burnerDatabase.db)",
            "pixel3_a12": "Android 12 | 0 rows (older app version, no burnerDatabase.db)",
            "pixel7a_a14": "Android 14 | com.adhoclabs.burner vc 2104 | 1 row",
        },
    }
}

import json

from scripts.artifacts.burner import databases
from scripts.artifacts.burnerMessages import json_records
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor


@artifact_processor
def get_burnerContacts(context):
    data_list = []
    source_paths = databases(unique_files(context), 'burnerDatabase.db')
    for database in source_paths:
        for record in json_records(database, 'ContactEntity'):
            notes = record.get('notes')
            data_list.append((record.get('name') or '', record.get('phoneNumber') or '',
                              str(record.get('blocked', '')),
                              json.dumps(notes, ensure_ascii=False) if notes else '',
                              record.get('id') or ''))

    data_headers = ('Contact Name', ('Phone Number', 'phonenumber'), 'Blocked', 'Notes', 'Contact ID')
    return data_headers, data_list, '\n'.join(source_paths)
