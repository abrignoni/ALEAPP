__artifacts_v2__ = {
    "get_burnerUser": {
        "name": "Burner - User",
        "description": "Phone numbers held in the Burner app, from BurnerEntity in burnerDatabase.db: number, "
                       "name, creation and expiration times and the auto reply message.",
        "author": "Heather Charpentier (With Tons of Help from Alexis Brignoni!), @AlexisBrignoni, Claude",
        "version": "0.0.2",
        "creation_date": "2024-02-15",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "These are the numbers Burner supplied. Burner - Account has the number on the app account. "
                 "Auto Reply Active says whether the auto reply was on. On pixel7a_a14 the message was stored "
                 "with the auto reply off.",
        "paths": ('*/com.adhoclabs.burner/databases/burnerDatabase.db*',),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "hickman_a13": "Android 13 | 0 rows (older app version, no burnerDatabase.db)",
            "pixel3_a12": "Android 12 | 0 rows (older app version, no burnerDatabase.db)",
            "pixel7a_a14": "Android 14 | com.adhoclabs.burner vc 2104 | 1 row",
        },
    },
    "get_burnerAccount": {
        "name": "Burner - Account",
        "description": "The Burner app account kept on the device: account creation time, the phone number and user "
                       "id on the account, and the stored total count of Burner numbers.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Read from the User record the app saves, in GeneralPreferences.xml in older versions and in "
                 "data_store.preferences_pb in newer ones. Account Phone Number is the record's phoneNumber. "
                 "On the three tested images it differs from the Burner numbers in Burner - Numbers and "
                 "Burner - User. Total Burner Numbers is the stored totalNumberBurners. The sign-in tokens "
                 "kept in the same files are not reported.",
        "paths": ('*/com.adhoclabs.burner/shared_prefs/GeneralPreferences.xml',
                  '*/com.adhoclabs.burner/files/datastore/data_store.preferences_pb'),
        "output_types": "standard",
        "artifact_icon": "user-check",
        "sample_data": {
            "hickman_a13": "Android 13 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "pixel7a_a14": "Android 14 | com.adhoclabs.burner vc 2104 | 1 row",
        },
    }
}

import json
import os
import struct
import xml.etree.ElementTree as ET

from google.protobuf.message import DecodeError

from scripts.artifacts.burner import databases, ms_to_utc
from scripts.artifacts.burnerMessages import json_records
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, decode_protobuf, logfunc


@artifact_processor
def get_burnerUser(context):
    data_list = []
    source_paths = databases(unique_files(context), 'burnerDatabase.db')
    for database in source_paths:
        for record in json_records(database, 'BurnerEntity'):
            settings = record.get('settings') or {}
            reply = settings.get('autoReplyMessage') or {}
            data_list.append((
                ms_to_utc(record.get('dateCreated')), ms_to_utc(record.get('expirationDate')),
                record.get('phoneNumber') or record.get('phoneNumberId') or '',
                settings.get('name') or record.get('name') or '',
                reply.get('text') or record.get('autoReplyText') or '',
                str(reply.get('active', record.get('autoReplyActive', ''))), record.get('id') or ''))

    data_headers = (('Timestamp', 'datetime'), ('Expiration Date', 'datetime'),
                    ('Burner Number', 'phonenumber'), 'Number Name', 'Auto Reply Message',
                    'Auto Reply Active', 'Burner ID')
    return data_headers, data_list, '\n'.join(source_paths)


# Jetpack preferences.proto: repeated entry 1, key 1, value 2, string value 5.
_PREFERENCES = {'1': {'type': 'message', 'message_typedef': {
    '1': {'type': 'bytes'},
    '2': {'type': 'message', 'message_typedef': {'5': {'type': 'bytes'}}}}}}


def _saved_user(path):
    """The JSON text of the User entry in either settings file, or None."""
    if path.endswith('.xml'):
        for entry in ET.parse(path).getroot().iter('string'):
            if entry.get('name') == 'User':
                return entry.text
        return None
    with open(path, 'rb') as handle:
        message, _ = decode_protobuf(handle.read(), _PREFERENCES)
    entries = message.get('1') or []
    for entry in entries if isinstance(entries, list) else [entries]:
        if entry.get('1') == b'User':
            return entry['2']['5']
    return None


@artifact_processor
def get_burnerAccount(context):
    data_list = []
    source_paths = []
    for path in map(str, unique_files(context)):
        try:
            saved = _saved_user(path)
            user = json.loads(saved) if saved else None
        except (OSError, ET.ParseError, DecodeError, ValueError, KeyError, IndexError, TypeError,
                AttributeError, struct.error) as error:
            logfunc(f'Burner: could not read {os.path.basename(path)}: {error}')
            continue
        if not isinstance(user, dict):
            continue
        source_paths.append(path)
        data_list.append((ms_to_utc(user.get('dateCreated')), user.get('phoneNumber') or '',
                          user.get('id') or '', user.get('totalNumberBurners', '')))

    data_headers = (('Account Creation Time', 'datetime'), ('Account Phone Number', 'phonenumber'),
                    'Account User ID', 'Total Burner Numbers')
    return data_headers, data_list, '\n'.join(source_paths)
