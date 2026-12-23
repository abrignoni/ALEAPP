__artifacts_v2__ = {
    "fcm_outlook": {
        "name": "FCM-Outlook Notifications",
        "description": "Outlook (com.microsoft.office.outlook) new mail push messages from "
                       "fcm_queued_messages.ldb, with sender, topic and preview",
        "author": "Alex Caithness & @jfhyla",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-22",
        "last_updated": "2025-07-31",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Not exercised: the artifact produced no rows on the images listed in "
                 "sample_data. adams_ss135dl_a13 holds 135 Outlook records: 75 of type BadgeCount, "
                 "which name no mail, and 60 of type OutlookPushNotification whose list of new "
                 "mail is empty. 8 of the 60 also carry fields named encrypted, publicKeyId and "
                 "symmetricKeyAndSigningKey. They are not read, and what they hold is not "
                 "established. The log gives the count of each. Records are read from the store's "
                 "table and log files without resolving its current state, so a record a later "
                 "deletion marker removed is still listed. On pixel7a_a14, pixel3_a12 and "
                 "hickman_a13 every record read has such a marker. A record found in more than one "
                 "file of a store, or in more than one storage copy of it, is listed once for that "
                 "store, when the part of its key before the % sign, its package and its payload "
                 "are all equal. Stores are told apart by path, storage class and Android user. "
                 "FCM Timestamp is the number in the queue record's key, read as microseconds "
                 "since 1970-01-01 and shown in UTC. On hc_pixel8pro_a16 it was 0.02 to 0.4 "
                 "seconds later than the 13-digit Unix-millisecond value in the payload fields "
                 "sent_ts, push_ts and sts of three apps, on all 528 records that carry one. What "
                 "those payload values mark is not established. None of the three is Outlook. "
                 "Received / Renew Time is the notification's ReceivedOrRenewTime value as stored. "
                 "Android User is the user whose Google Play services data holds the store; every "
                 "store read on the images listed in sample_data was user 0's. FCM Key is the "
                 "record's key; for a record read from a .log file of the store it lacks the last "
                 "eight characters.",
        "paths": ("*/fcm_queued_messages.ldb/*"),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "artifact_icon": "database",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | com.google.android.gms | 0 rows",
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    }
}

"""
Copyright 2022, CCL Forensics

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies
of the Software, and to permit persons to whom the Software is furnished to do
so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

import json
from collections import Counter

from scripts.artifacts.fcmQueuedRecords import fcm_records
from scripts.ilapfuncs import artifact_processor, logfunc


@artifact_processor
def fcm_outlook(context):
    records, sources = fcm_records(context, ('com.microsoft.office.outlook',))
    data_list = []
    other_types = Counter()
    without_mail = unreadable = 0
    for record in records:
        if record.key_values.get('type') != 'OutlookPushNotification':
            other_types[str(record.key_values.get('type') or 'no type')] += 1
            continue
        try:
            message = json.loads(record.key_values['HxMessage'])
            notifications = message['NewMailNotifications'] or []
            mailbox = f"{message.get('TenantGuid', '')} / {message.get('MailboxGuid', '')}"
            rows = [(record.timestamp, notification.get('ReceivedOrRenewTime'), notification.get('Sender'),
                     notification.get('Topic'), notification.get('Preview'), mailbox, record.key, record.user)
                    for notification in notifications]
        except (KeyError, TypeError, ValueError, AttributeError):
            unreadable += 1
            continue
        if not rows:
            without_mail += 1
        data_list.extend(rows)

    if other_types:
        listed = ', '.join(f'{kind}: {count}' for kind, count in sorted(other_types.items()))
        logfunc(f'FCM Outlook: records of other types are not listed ({listed})')
    if without_mail:
        logfunc(f'FCM Outlook: {without_mail} OutlookPushNotification records list no new mail')
    if unreadable:
        logfunc(f'FCM Outlook: {unreadable} OutlookPushNotification records could not be read')

    data_headers = (('FCM Timestamp', 'datetime'), 'Received / Renew Time', 'Sender', 'Topic', 'Preview',
                    'Tenant / Mailbox GUID', 'FCM Key', 'Android User')
    return data_headers, data_list, sources
