__artifacts_v2__ = {
    "fcm_kik": {
        "name": "FCM-KIK Notifications",
        "description": "Kik (kik.android) push messages from fcm_queued_messages.ldb that carry a "
                       "title or body",
        "author": "@jfhyla",
        "creation_date": "2025-07-31",
        "last_update_date": "2026-12-22",
        "last_updated": "2025-07-31",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Two payload shapes are read. One has the fields body, binId, sts and id, seen "
                 "once on each of hc_pixel8pro_a16 and hc_pixel8pro_a17. The other has the "
                 "Firebase notification fields gcm.notification.title and gcm.notification.body, "
                 "seen on 20 records on each of those two images and 1 on pixel3_a12. Composer "
                 "Label (as stored) is google.c.a.c_l, which the Firebase Android SDK names "
                 "COMPOSER_LABEL (Reference: "
                 "https://github.com/firebase/firebase-android-sdk/blob/d2f49144c966ccbb21da4f5850711b81342ed697/firebase-messaging/src/main/java/com/google/firebase/messaging/Constants.java#L252), "
                 "and Deep Link is deepLink. Records with neither a title nor a body are not "
                 "listed; FCM Dump lists them. Records are read from the store's table and log "
                 "files without resolving its current state, so a record a later deletion marker "
                 "removed is still listed. On pixel7a_a14, pixel3_a12 and hickman_a13 every record "
                 "read has such a marker. A record found in more than one file of a store, or in "
                 "more than one storage copy of it, is listed once for that store, when the part "
                 "of its key before the % sign, its package and its payload are all equal. Stores "
                 "are told apart by path, storage class and Android user. FCM Timestamp is the "
                 "number in the queue record's key, read as microseconds since 1970-01-01 and "
                 "shown in UTC. On hc_pixel8pro_a16 it was 0.02 to 0.4 seconds later than the "
                 "13-digit Unix-millisecond value in the payload fields sent_ts, push_ts and sts "
                 "of three apps, on all 528 records that carry one. What those payload values "
                 "mark, and what event the time marks, is not established. One of the three is "
                 "sts, which one Kik record on that image has. Android User is the user whose "
                 "Google Play services data holds the store; every store read on the images listed "
                 "in sample_data was user 0's. Record ID is the record's key; for a record read "
                 "from a .log file of the store it lacks the last eight characters. A row is a "
                 "record in the queued-messages store for the app. Whether the app received it or "
                 "showed it is not established.",
        "paths": ("*/fcm_queued_messages.ldb/*"),
        "output_types": "standard",  # or ["html", "tsv", "timeline", "lava"]
        "artifact_icon": "database",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 21 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gms | 21 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 0 rows",
            "pixel3_a12": "Android 12 | com.google.android.gms | 1 row",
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
from scripts.artifacts.fcmQueuedRecords import fcm_records
from scripts.ilapfuncs import artifact_processor


@artifact_processor
def fcm_kik(context):
    records, sources = fcm_records(context, ('kik.android',))
    data_list = []
    for record in records:
        values = record.key_values
        title = values.get('gcm.notification.title') or ''
        body = values.get('body') or values.get('gcm.notification.body') or ''
        if not title and not body:
            continue
        data_list.append((record.timestamp, title, body, values.get('binId') or '', values.get('sts') or '',
                          values.get('id') or '', values.get('google.c.a.c_l') or '', values.get('deepLink') or '',
                          record.key, record.user))
    data_headers = (('FCM Timestamp', 'datetime'), 'Title', 'Body', 'Bin ID', 'STS', 'ID',
                    'Composer Label (as stored)', 'Deep Link', 'Record ID', 'Android User')
    return data_headers, data_list, sources
