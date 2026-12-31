__artifacts_v2__ = {
    "get_burner": {
        "name": "Burner - Numbers",
        "description": "Phone numbers held in Burner, an app that provides extra phone numbers, from the "
                       "burners table of burners.db: name, number, creation, update and expiration times, "
                       "and the minutes and texts allotted and remaining.",
        "author": "Josh Hickman (josh@thebinaryhick.blog)",
        "creation_date": "2021-02-05",
        "last_update_date": "2026-12-20",
        "requirements": "None",
        "category": "Messaging",
        "notes": "burners.db is the store on hickman_a13 and pixel3_a12. Burner - User reads the number "
                 "records of burnerDatabase.db, the store on pixel7a_a14.",
        "paths": ('*/com.adhoclabs.burner/databases/burners.db*',),
        "output_types": "standard",
        "artifact_icon": "shield",
        "sample_data": {
            "hickman_a13": "Android 13 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "pixel7a_a14": "Android 14 | com.adhoclabs.burner vc 2104 | 0 rows (no burners.db)",
        },
    },
    "get_burner_communications": {
        "name": "Burner - Communications",
        "description": "Calls and text messages from the messages table of burners.db in the Burner app, with "
                       "the other party's number and contact name, the Burner number used, and the attached "
                       "picture when its cached copy is on the device.",
        "author": "Josh Hickman (josh@thebinaryhick.blog), @AlexisBrignoni, Claude",
        "creation_date": "2021-02-05",
        "last_update_date": "2026-12-31",
        "requirements": "None",
        "category": "Messaging",
        "notes": "Direction, type, state and send status labels are the constants in the Message class of the "
                 "app installed on hickman_a13: direction 1 inbound and 2 outbound, type 1 voice and 2 text, "
                 "state 1 delivered, 2 error, 3 completed, 4 missed call and 5 voicemail, send status 1 failed"
                 " and 2 sending. Send status is added to State only for those two values. Other send status "
                 "values, including 0 (sent), are not shown. Any other direction, type or state value is shown"
                 " as stored. Contact Name is blank when the number has no contacts row. The unit of Call "
                 "Duration was not found in the app. The app's Glide image cache names a cached download by "
                 "the SHA-256 of its address (SafeKeyGenerator in the app), so Attachment shows the cached "
                 "file named by the hash of the stored address. A blank Attachment beside an address means no "
                 "such file was in the cache. Conversation Key is the Android user, the stored burner_id and "
                 "the other party's number, joined by colons. For a "
                 "store in a rollback snapshot the user part also names the snapshot, so its messages are a "
                 "separate conversation from those of the live store. Where the path names no user, the "
                 "store's folder takes its place. No tested image had such a store. The conversation "
                 "view groups by the key, so messages and calls with one number on two Burner numbers are "
                 "two conversations. hickman_a13 and pixel3_a12 each hold one Burner number, so that case was not seen.",
        "paths": ('*/com.adhoclabs.burner/databases/burners.db*',
                  '*/com.adhoclabs.burner/cache/image_manager_disk_cache/*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "hickman_a13": "Android 13 | 16 rows",
            "pixel3_a12": "Android 12 | 14 rows",
            "pixel7a_a14": "Android 14 | com.adhoclabs.burner vc 2104 | 0 rows (no burners.db)",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Other Party Number",
                "textColumn": "Message",
                "directionColumn": "Communication Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Communication Time",
                "senderColumn": "Other Party Contact Name",
                "mediaColumn": "Attachment",
                "sentMessageStaticLabel": "Local User",
                "extraColumns": ["Burner Number"]
            }
        },
    }
}

import datetime
import hashlib
import os
import sqlite3

from scripts.artifacts.storagePathViews import canonical_path, store_user, unique_files
from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc, open_sqlite_db_readonly

_DIRECTIONS = {1: 'Incoming', 2: 'Outgoing'}
_TYPES = {1: 'Call', 2: 'Text Message'}
_STATES = {1: 'Delivered', 2: 'Error', 3: 'Completed', 4: 'Missed Call', 5: 'Voicemail'}
_SEND_STATUSES = {1: 'Send Failed', 2: 'Sending'}


def ms_to_utc(value):
    """A stored Unix millisecond value as a UTC datetime, or '' when it holds none."""
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def app_folder(context, file_path):
    """The Burner data folder a file belongs to: one per Android user, whichever storage view kept the file."""
    key, _rank = canonical_path(context.get_relative_path(file_path))
    head, package, _ = key.rpartition('/com.adhoclabs.burner/')
    return head + package


def owner(context, database):
    """The Android user a store belongs to, or its folder where the path names none."""
    relative = context.get_relative_path(database)
    return store_user(relative) or os.path.dirname(relative)


def cached_images(context, files_found):
    """Glide cache files keyed by (app folder, file name without its suffix)."""
    return {(app_folder(context, path), os.path.splitext(os.path.basename(path))[0]): path
            for path in map(str, files_found)
            if os.path.basename(os.path.dirname(path)) == 'image_manager_disk_cache'
            and path.endswith('.0')}


def cached_attachment(context, database, url, images, source_paths):
    """The media reference of the cached copy of a stored address, or ''."""
    if not url:
        return ''
    digest = hashlib.sha256(str(url).encode('utf-8')).hexdigest()
    path = images.get((app_folder(context, database), digest))
    if not path:
        return ''
    if path not in source_paths:
        source_paths.append(path)
    return check_in_media(path, os.path.basename(path)) or ''


def read_rows(database, sql):
    """The rows of one query, or [] with a log line when the database cannot answer it."""
    db = open_sqlite_db_readonly(database)
    if db is None:
        return []
    try:
        return db.execute(sql).fetchall()
    except sqlite3.Error as error:
        logfunc(f'Burner: could not read {os.path.basename(database)}: {error}')
        return []
    finally:
        db.close()


def databases(files_found, name):
    """The found files with exactly this name."""
    return [str(path) for path in files_found if os.path.basename(str(path)) == name]


@artifact_processor
def get_burner(context):
    data_list = []
    source_paths = databases(unique_files(context), 'burners.db')
    for database in source_paths:
        for r in read_rows(database, '''
            SELECT date_created, name, phone_number_id, last_updated_date, expiration_date,
            total_minutes, remaining_minutes, total_texts, remaining_texts
            FROM burners
            ORDER BY date_created ASC
        '''):
            data_list.append((ms_to_utc(r[0]), r[1], r[2], ms_to_utc(r[3]), ms_to_utc(r[4]),
                              r[5], r[6], r[7], r[8]))
    data_headers = (('Number Creation Time', 'datetime'), 'Number Name', ('Number', 'phonenumber'),
                    ('Number Time Last Updated', 'datetime'), ('Number Expiration Time', 'datetime'),
                    'Phone Minutes Allotment', 'Phone Minutes Remaining', 'Text Messages Allotment',
                    'Text Messages Remaining')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_burner_communications(context):
    files_found = unique_files(context)
    images = cached_images(context, files_found)
    data_list = []
    source_paths = databases(files_found, 'burners.db')
    for database in list(source_paths):
        user = owner(context, database)
        for r in read_rows(database, '''
            SELECT date_created, direction, contact_phone_number,
            (SELECT group_concat(DISTINCT name) FROM contacts
             WHERE contacts.phone_number = messages.contact_phone_number),
            message, message_type, state, send_status, asset_url, voice_url, duration,
            (SELECT phone_number_id FROM burners WHERE burners.burner_id = messages.burner_id),
            burner_id
            FROM messages
            ORDER BY date_created ASC
        '''):
            state = str(_STATES.get(r[6], r[6]))
            if r[7] in _SEND_STATUSES:
                state = f'{state}, {_SEND_STATUSES[r[7]]}'
            url = r[8] or r[9]
            data_list.append((ms_to_utc(r[0]), _DIRECTIONS.get(r[1], r[1]), r[3] or '', r[2], r[4],
                              cached_attachment(context, database, url, images, source_paths),
                              _TYPES.get(r[5], r[5]), state, url or '',
                              r[10], r[11] or '', f"{user}:{r[12] or ''}:{r[2] or ''}"))
    data_headers = (('Communication Time', 'datetime'), 'Communication Direction',
                    'Other Party Contact Name', ('Other Party Number', 'phonenumber'), 'Message',
                    ('Attachment', 'media'), 'Communication Type', 'State', 'Attachment URL',
                    'Call Duration (as stored)', ('Burner Number', 'phonenumber'),
                    'Conversation Key')
    return data_headers, data_list, '\n'.join(source_paths)
