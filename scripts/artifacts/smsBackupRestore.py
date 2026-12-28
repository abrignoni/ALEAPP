__artifacts_v2__ = {
    "smsbackuprestore_backup_sets": {
        "name": "SMS Backup and Restore Backup Sets",
        "description": "Backup files SMS Backup and Restore wrote, with the time of each and the number of items it recorded",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-06",
        "requirements": "none",
        "category": "Messaging",
        "sample_data": {
            "emu_a15_oss_v16": "SMS Backup & Restore 10.26.010 | 1 row",
        },
        "notes": "One row per backup file the app wrote, read from the file's own <smses> or "
                 "<calls> element. Backup Time is that element's backup_date attribute, Unix "
                 "milliseconds, reported as UTC; on the tested image it is 342 seconds after the "
                 "newest message in the file. Item Count is the count attribute the app wrote, and Items Parsed is "
                 "how many child elements this module actually read, so a disagreement between "
                 "the two is visible rather than hidden. Backup Set is the backup_set attribute "
                 "as stored. Backup Type is the type attribute, 'full' on the tested image. On "
                 "the tested device the backup location was the app's own files directory, which "
                 "is why the source path is inside the app container, and that is the only location "
                 "exercised here. A backup written to another folder, or held only by a cloud "
                 "service, would sit outside this glob and go unreported. A backup file records "
                 "the messages as they stood when it was written, so it can hold messages that "
                 "are no longer in the live message store. "
                 "Android User is the Android user id read from the backup file's path (0 for data/data), so two users' backups with the same file name stay apart; it is blank for a path outside the app data folders.",
        "paths": ('*/com.riteshsahu.SMSBackupRestore/files/sms-*.xml',
                  '*/com.riteshsahu.SMSBackupRestore/files/calls-*.xml'),
        "output_types": "standard",
        "artifact_icon": "archive",
    },
    "smsbackuprestore_messages": {
        "name": "SMS Backup and Restore Messages",
        "description": "Text messages recorded inside the backup files SMS Backup and Restore wrote",
        "author": "@AlexisBrignoni, Claude, @G33KF",
        "creation_date": "2026-09-06",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "sample_data": {
            "emu_a15_oss_v16": "SMS Backup & Restore 10.26.010 | 3 rows",
        },
        "notes": "date_sent is the element's attribute of that name, read as Unix milliseconds and shown in UTC to the second. What it marks is not "
                 "established. "
                 "One row per <sms> element inside a backup file the app wrote. These are "
                 "messages as they stood when the app backed them up, so a row can describe a message "
                 "that is no longer on the device. An archive backup also carries over the messages of the "
                 "earlier backup file, so a row can be older than the file's backup date. "
                 "Timestamp is the element's date attribute, Unix milliseconds, reported as UTC. "
                 "The file also carries the app's own readable_date, which is a local time string "
                 "with no zone, and it is reported as stored beside the converted value so the "
                 "two can be compared; on the tested image 1788675512995 and 'Sep 6, 2026 2:18:32 "
                 "AM' are the same moment at UTC-4, which is the America/New_York offset on that date. "
                 "Direction is decoded from the type attribute: 1 Received, 2 Sent, 3 Draft, 4 Outbox, 5 Failed and "
                 "6 Queued. In the decompiled code of app version 10.26.010 the attribute of an SMS is a copy of the "
                 "type column of content://sms, no SMS is left out for its type, and the code's own constants name "
                 "the six values inbox, sent, draft, outbox, failed and queued. On Samsung phones the app can also "
                 "write RCS chats as <sms> elements, marked s_chat=1 and read from content://im/chat. This module "
                 "gives their type the same labels, and what the values mean there is not established. Only type 1 was present on the tested image. Any other value is reported as stored. "
                 "From Local User is Yes for the Direction values Sent, Draft, Outbox, Failed and Queued, No for "
                 "Received and blank for any other value. Local User means the side of the phone the messages were "
                 "backed up from, not an identified person. AOSP counts sent, outbox, failed and queued as outgoing "
                 "(https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#585). It leaves drafts out of that list. Draft is shown as Yes here because a draft is an "
                 "unsent message held in the SMS app's draft box (https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#716). From Local User values of Yes and blank, "
                 "and Direction values other than Received, were run on a made-up file only. "
                 "Read is the read attribute as "
                 "stored. For an SMS the app copies it from the read column of content://sms. Contact Name is the contact_name attribute as stored; it read "
                 "'(Unknown)' on all three rows of the tested image, where no contacts were "
                 "saved. Whether it holds a name when the number is in contacts was not "
                 "exercised. Only <sms> elements are read here. <mms> elements and calls-*.xml "
                 "files are not parsed; neither was present on the tested image, and both are "
                 "named here so the gap is visible rather than silent. "
                 "The conversation view groups the rows by Number and shows a row whose From Local User "
                 "is Yes as the local user's and any other row, including one left blank, as one "
                 "received from Number. "
                 "Android User is the Android user id read from the backup file's path (0 for data/data), so two users' backups with the same file name stay apart; it is blank for a path outside the app data folders.",
        "paths": ('*/com.riteshsahu.SMSBackupRestore/files/sms-*.xml',),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Number",
                "textColumn": "Message",
                "directionColumn": "From Local User",
                "directionSentValue": "Yes",
                "timeColumn": "Timestamp",
                "senderColumn": "Number",
                "sentMessageStaticLabel": "Local User",
                "extraColumns": ["Direction"]
            }
        },
    },
}

import os
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc
from scripts.artifacts.storagePathViews import android_user, unique_files

BACKUP_DIR = 'com.riteshsahu.SMSBackupRestore/files/'
# The type column of content://sms, which the app copies for an SMS. Samsung RCS rows (s_chat=1) come
# from content://im/chat instead. Anything else is reported as stored.
DIRECTIONS = {'1': 'Received', '2': 'Sent', '3': 'Draft', '4': 'Outbox', '5': 'Failed', '6': 'Queued'}


def _from_local_user(kind):
    """Yes for the local user's own messages, sent or not, No for received ones, else blank.

    LAVA's conversation view takes one value as the sent one, so the types are folded here."""
    if kind == '1':
        return 'No'
    return 'Yes' if kind in DIRECTIONS else ''


def _backup_files(context, prefix):
    out = []
    for found in unique_files(context):
        path = str(found).replace('\\', '/')
        if BACKUP_DIR in path and os.path.basename(path).startswith(prefix) and path.endswith('.xml'):
            out.append(path)
    return out


def _root(path):
    """The parsed root element, or None when the file will not parse."""
    try:
        return ET.parse(path).getroot()
    except (OSError, ET.ParseError) as error:
        logfunc(f'SMS Backup and Restore: could not read {os.path.basename(path)}: {error}')
        return None


def _ms(value):
    if not value:
        return ''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return convert_unix_ts_to_utc(value // 1000)
    except (OverflowError, OSError, ValueError):
        return ''


@artifact_processor
def smsbackuprestore_backup_sets(context):
    data_list = []
    sources = []
    for path in _backup_files(context, 'sms-') + _backup_files(context, 'calls-'):
        root = _root(path)
        if root is None:
            continue
        parsed = len(list(root))
        data_list.append((
            _ms(root.get('backup_date')),
            os.path.basename(path),
            root.get('count') or '',
            parsed,
            root.get('type') or '',
            root.get('backup_set') or '',
            android_user(context.get_relative_path(path))))
        if path not in sources:
            sources.append(path)

    data_list.sort(key=lambda row: row[0], reverse=True)
    data_headers = (
        ('Backup Time', 'datetime'), 'Backup File', 'Item Count (as stored)',
        'Items Parsed', 'Backup Type', 'Backup Set', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def smsbackuprestore_messages(context):
    data_list = []
    sources = []
    for path in _backup_files(context, 'sms-'):
        root = _root(path)
        if root is None:
            continue
        seen = False
        for sms in root.findall('sms'):
            seen = True
            kind = sms.get('type') or ''
            data_list.append((
                _ms(sms.get('date')),
                _ms(sms.get('date_sent')),
                _from_local_user(kind),
                sms.get('address') or '',
                sms.get('body') or '',
                DIRECTIONS.get(kind, f'{kind} (as stored)' if kind else ''),
                sms.get('contact_name') or '',
                sms.get('readable_date') or '',
                sms.get('read') or '',
                os.path.basename(path),
                android_user(context.get_relative_path(path))))
        if seen and path not in sources:
            sources.append(path)

    data_list.sort(key=lambda row: row[0], reverse=True)
    data_headers = (
        ('Timestamp', 'datetime'), ('date_sent', 'datetime'), 'From Local User', 'Number', 'Message', 'Direction',
        'Contact Name (as stored)', 'Readable Date (as stored)', 'Read (as stored)',
        'Backup File', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
