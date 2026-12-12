__artifacts_v2__ = {
    "meta_address_book_contacts": {
        "name": "Meta - Address Book Contacts",
        "description": "Contacts that Facebook, Messenger and Instagram keep in xccu_contacts.json (contact ID, "
                       "display, first and last name, and each phone number or email address with its type).",
        "author": "@BrunoFischerGermany, @AlexisBrignoni, Claude",
        "creation_date": "2026-12-11",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": ("Read from xccu_contacts.json under com.facebook.katana/files/addressbook_xccu/<number>/, "
                  "com.facebook.orca/files/addressbook/<number>/ and "
                  "com.instagram.android/files/addressbook_xccu/<number>/. Folder Number is that "
                  "number as stored; it is not established as an account ID. On "
                  "samsung_a166u_a16_known_20261117 the same number began the file name and both key "
                  "names of Instagram's files/datastore/<number>_xccu.preferences_pb. The file holds a "
                  "JSON object of contacts keyed by contact ID, either at the top level or under a "
                  "contacts key. Each contact's contactId, displayName, firstName and lastName are "
                  "reported as stored, and a JSON null is shown blank. Each entry of its contactPoints "
                  "is one row, with its value and type as stored (phone and email, or PHONE and EMAIL, "
                  "were seen). A contact with no contact point is reported on one row with the contact "
                  "point columns blank; no tested image held such a contact. The hash, "
                  "hashWithoutContactPoints and per-point hash values are not reported: how they are "
                  "computed is not established.\n"
                  "No time field was present in any file read, and what writes the file, and when, is "
                  "not sourced from the apps' code. On anne_a15 one contact in both files had no row in "
                  "the contacts, raw_contacts or data tables of the phone's contacts2.db, and its "
                  "contactId was not in deleted_contacts, which holds only contact IDs and deletion "
                  "times. Its phone number still occurs in that database's search_index_segdir blobs. So "
                  "the file can hold a contact that the phone's contact tables do not list; why is not "
                  "established. Contact ID is not established as the contacts2.db contact or raw "
                  "contact ID.\n"
                  "On anne_a15 Last Name had no value on any of 12 rows (lastName was empty or absent on "
                  "every contact), and Display Name and First Name were identical on all 12 rows. On "
                  "anne_a15 and sharon_a14 Folder Number held one value on every row. On sharon_a14 App "
                  "held one value, Messenger, on every row, as only Messenger's file is present there. On "
                  "samsung_a166u_a16_known_20261117 Contact Point Type held phone on every row."),
        "paths": ('*/com.facebook.katana/files/addressbook_xccu/*/xccu_contacts.json',
                  '*/com.facebook.orca/files/addressbook/*/xccu_contacts.json',
                  '*/com.instagram.android/files/addressbook_xccu/*/xccu_contacts.json'),
        "output_types": "standard",
        "artifact_icon": "users",
        "sample_data": {
            "anne_a15": "Android 15 | com.facebook.katana, com.facebook.orca | 12 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.facebook.katana, com.facebook.orca, "
                                                "com.instagram.android | 12 rows",
            "sharon_a14": "Android 14 | com.facebook.orca | 23 rows",
        },
    },
    "instagram_contact_sync_date": {
        "name": "Instagram - Contact Sync Date",
        "description": "The value Instagram stores under <number>_last_sync_date in "
                       "files/datastore/<number>_xccu.preferences_pb, read as a time.",
        "author": "@BrunoFischerGermany, @AlexisBrignoni, Claude",
        "creation_date": "2026-12-11",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Social Media",
        "notes": ("The file is an AndroidX DataStore preferences file: a protobuf map of key names to "
                  "values. One row per key ending in _last_sync_date. Last Sync Date reads its long value "
                  "as milliseconds since 1970 UTC, cut to whole seconds; the unit is not sourced from the "
                  "app's code. On samsung_a166u_a16_known_20261117 the value read this way equals the "
                  "file's modified time to the second. Last Sync Date (as stored) keeps the value. The "
                  "key name is the app's; what event sets the value is not sourced from the app's code. "
                  "Key Prefix is the part of the key before _last_sync_date, as stored. On "
                  "samsung_a166u_a16_known_20261117 it equalled the Folder Number of the Instagram rows "
                  "of Meta - Address Book Contacts. The <number>_xccu_root_hash key is not reported: how "
                  "it is computed is not established."),
        "paths": ('*/com.instagram.android/files/datastore/*_xccu.preferences_pb',),
        "output_types": "standard",
        "artifact_icon": "clock",
        "sample_data": {
            "samsung_a166u_a16_known_20261117": "Android 16 | com.instagram.android | 1 row",
        },
    },
}

import datetime
import json
import re
import struct

from google.protobuf.message import DecodeError

from scripts import blackboxprotobuf
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

_APP_FOLDER = re.compile(r'/(com\.facebook\.katana|com\.facebook\.orca|com\.instagram\.android)/files/'
                         r'(?:addressbook_xccu|addressbook)/([^/]+)/xccu_contacts\.json$')
_APP_NAMES = {
    'com.facebook.katana': 'Facebook',
    'com.facebook.orca': 'Messenger',
    'com.instagram.android': 'Instagram',
}
_SYNC_SUFFIX = '_last_sync_date'


def _text(value):
    return '' if value is None else str(value)


def _contacts(payload):
    """The contacts object: the top level, or the value of a contacts key."""
    if not isinstance(payload, dict):
        return {}
    inner = payload.get('contacts')
    if isinstance(inner, dict) and len(payload) == 1:
        return inner
    return payload


def _points(contact):
    points = contact.get('contactPoints')
    if isinstance(points, dict):
        return [p for p in points.values() if isinstance(p, dict)]
    if isinstance(points, list):
        return [p for p in points if isinstance(p, dict)]
    return []


@artifact_processor
def meta_address_book_contacts(context):
    data_headers = ('App', 'Folder Number', 'Contact ID', 'Display Name', 'First Name', 'Last Name',
                    'Contact Point Type', 'Contact Point')
    data_list = []
    sources = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        rel_path = context.get_relative_path(file_found)
        match = _APP_FOLDER.search('/' + rel_path.replace('\\', '/'))
        if not match:
            continue
        try:
            with open(file_found, 'rb') as handle:
                payload = json.loads(handle.read())
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as ex:
            logfunc(f'Meta - Address Book Contacts: could not read {rel_path}: {type(ex).__name__}')
            continue
        sources.append(file_found)
        app = _APP_NAMES[match.group(1)]
        account = match.group(2)
        for contact in _contacts(payload).values():
            if not isinstance(contact, dict):
                continue
            base = (app, account, _text(contact.get('contactId')), _text(contact.get('displayName')),
                    _text(contact.get('firstName')), _text(contact.get('lastName')))
            points = _points(contact)
            if not points:
                data_list.append(base + ('', ''))
            for point in points:
                data_list.append(base + (_text(point.get('type')), _text(point.get('value'))))
    return data_headers, data_list, '\n'.join(sources)


def _preferences(raw):
    """{key: value message} from an AndroidX DataStore preferences file."""
    message, _types = blackboxprotobuf.decode_message(raw)
    entries = message.get('1', [])
    if isinstance(entries, dict):
        entries = [entries]
    found = {}
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        key = entry.get('1')
        if isinstance(key, bytes):
            key = key.decode('utf-8', 'replace')
        if isinstance(key, str) and isinstance(entry.get('2'), dict):
            found[key] = entry['2']
    return found


@artifact_processor
def instagram_contact_sync_date(context):
    data_headers = (('Last Sync Date', 'datetime'), 'Key Prefix', ('Last Sync Date (as stored)', 'number'))
    data_list = []
    sources = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        rel_path = context.get_relative_path(file_found)
        if not rel_path.endswith('_xccu.preferences_pb'):
            continue
        try:
            with open(file_found, 'rb') as handle:
                prefs = _preferences(handle.read())
        except (OSError, ValueError, KeyError, TypeError, IndexError, struct.error, DecodeError) as ex:
            logfunc(f'Instagram - Contact Sync Date: could not read {rel_path}: {type(ex).__name__}')
            continue
        sources.append(file_found)
        for key, value in prefs.items():
            if not key.endswith(_SYNC_SUFFIX):
                continue
            stored = value.get('4')
            when = ''
            if isinstance(stored, int) and stored > 0:
                when = datetime.datetime.fromtimestamp(stored // 1000, datetime.timezone.utc)
            data_list.append((when, key[:-len(_SYNC_SUFFIX)], stored if isinstance(stored, int) else ''))
    return data_headers, data_list, '\n'.join(sources)
