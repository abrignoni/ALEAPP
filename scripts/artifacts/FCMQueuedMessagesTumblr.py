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
__artifacts_v2__ = {
    "get_fcm_tumblr": {
        "name": "FCM - Tumblr Messages",
        "description": "Tumblr message notifications from fcm_queued_messages.ldb (com.tumblr)",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-01-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "No image listed in sample_data has a record this artifact reads, so its payload "
                 "fields come from the module as first written and are not checked against a "
                 "record. Records are read from the store's table and log files without resolving "
                 "its current state, so a record a later deletion marker removed is still listed. "
                 "A record found in more than one file of a store, or in more than one storage "
                 "copy of it, is listed once. FCM Timestamp is the number in the queue record's "
                 "key, read as microseconds since 1970-01-01 and shown in UTC; what event it marks "
                 "is not established. Android User is the user whose Google Play services data "
                 "holds the store. A row is a record in the queued-messages store for the app. "
                 "Whether the app received it or showed it is not established.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms vc 253830035 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.gms | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.gms vc 263933035 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.gms vc 243233038 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gms vc 262634035 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 262031035 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 0 rows",
            "pixel3_a12": "Android 12 | com.google.android.gms vc 214516044 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.gms | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
            "cookbook_a11": "Android 11 | com.google.android.gms | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 0 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.google.android.gms | 0 rows",
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "s20fe_a13": "Android 13 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    },
    "get_fcm_tumblr_flagged": {
        "name": "FCM - Tumblr Flagged Posts",
        "description": "Tumblr flagged-post / appeal notifications from fcm_queued_messages.ldb",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-01-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "No image listed in sample_data has a record this artifact reads, so its payload "
                 "fields come from the module as first written and are not checked against a "
                 "record. Records are read from the store's table and log files without resolving "
                 "its current state, so a record a later deletion marker removed is still listed. "
                 "A record found in more than one file of a store, or in more than one storage "
                 "copy of it, is listed once. FCM Timestamp is the number in the queue record's "
                 "key, read as microseconds since 1970-01-01 and shown in UTC; what event it marks "
                 "is not established. Android User is the user whose Google Play services data "
                 "holds the store. A row is a record in the queued-messages store for the app. "
                 "Whether the app received it or showed it is not established.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "standard",
        "artifact_icon": "flag",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms vc 253830035 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.gms | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.gms vc 263933035 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.gms vc 243233038 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gms vc 262634035 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 262031035 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 0 rows",
            "pixel3_a12": "Android 12 | com.google.android.gms vc 214516044 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.gms | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
            "cookbook_a11": "Android 11 | com.google.android.gms | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 0 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.google.android.gms | 0 rows",
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "s20fe_a13": "Android 13 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    },
    "get_fcm_tumblr_notifications": {
        "name": "FCM - Tumblr Notifications",
        "description": "Tumblr general (deeplink) notifications from fcm_queued_messages.ldb",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-01-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "No image listed in sample_data has a record this artifact reads, so its payload "
                 "fields come from the module as first written and are not checked against a "
                 "record. Records are read from the store's table and log files without resolving "
                 "its current state, so a record a later deletion marker removed is still listed. "
                 "A record found in more than one file of a store, or in more than one storage "
                 "copy of it, is listed once. FCM Timestamp is the number in the queue record's "
                 "key, read as microseconds since 1970-01-01 and shown in UTC; what event it marks "
                 "is not established. Android User is the user whose Google Play services data "
                 "holds the store. A row is a record in the queued-messages store for the app. "
                 "Whether the app received it or showed it is not established.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms vc 253830035 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.gms | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.gms vc 263933035 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.gms vc 243233038 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gms vc 262634035 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 262031035 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 0 rows",
            "pixel3_a12": "Android 12 | com.google.android.gms vc 214516044 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.gms | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
            "cookbook_a11": "Android 11 | com.google.android.gms | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 0 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.google.android.gms | 0 rows",
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "s20fe_a13": "Android 13 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    },
    "get_fcm_tumblr_logs": {
        "name": "FCM - Tumblr Logs",
        "description": "Tumblr logging_data push records from fcm_queued_messages.ldb",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-01-01",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "No image listed in sample_data has a record this artifact reads, so its payload "
                 "fields come from the module as first written and are not checked against a "
                 "record. Records are read from the store's table and log files without resolving "
                 "its current state, so a record a later deletion marker removed is still listed. "
                 "A record found in more than one file of a store, or in more than one storage "
                 "copy of it, is listed once. FCM Timestamp is the number in the queue record's "
                 "key, read as microseconds since 1970-01-01 and shown in UTC; what event it marks "
                 "is not established. Android User is the user whose Google Play services data "
                 "holds the store. A row is a record in the queued-messages store for the app. "
                 "Whether the app received it or showed it is not established.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms vc 253830035 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.gms | 0 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.gms vc 263933035 | 0 rows",
            "russell_a14": "Android 14 | com.google.android.gms vc 243233038 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gms vc 262634035 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 262031035 | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 0 rows",
            "pixel3_a12": "Android 12 | com.google.android.gms vc 214516044 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 0 rows",
            "pixel3_a11": "Android 11 | com.google.android.gms | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
            "cookbook_a11": "Android 11 | com.google.android.gms | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 0 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.google.android.gms | 0 rows",
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "s20fe_a13": "Android 13 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    }
}

import json

from scripts.artifacts.fcmQueuedRecords import fcm_records
from scripts.ilapfuncs import artifact_processor, logfunc

_FLAG_LABELS = {"post_flagged": "Post Flagged", "appeal_verdict_granted": "Appeal granted",
                "appeal_verdict_denied": "Appeal denied"}


def _load(context):
    records, source = fcm_records(context, ('com.tumblr',))
    messages, flagged, notifications, logs = [], [], [], []
    for rec in records:
        for key, value in rec.key_values.items():
            if key not in ('logging_data', 'message'):
                continue
            try:
                payload = json.loads(value)
                if key == 'logging_data':
                    logs.append((rec.timestamp, rec.key, payload.get('push_id'), payload.get('push_type'),
                                 rec.user))
                    continue
                mtype = payload.get('type')
                if mtype == 'Message':
                    messages.append((rec.timestamp, rec.key, payload.get('title'), payload.get('body'),
                                     payload.get('notification'), payload.get('recipient'),
                                     payload.get('uuid'),
                                     (payload.get('conversation') or {}).get('unread'), rec.user))
                elif mtype == 'DEEPLINK_CATEGORY':
                    notifications.append((rec.timestamp, rec.key, payload.get('body'), rec.user))
                elif mtype in _FLAG_LABELS:
                    flagged.append((rec.timestamp, rec.key, payload.get('to_tumblelog_name'),
                                    payload.get('post_id'), _FLAG_LABELS[mtype], rec.user))
                # NewPost / untyped / unknown types are not listed here; FCM Dump lists them
            except (AttributeError, ValueError, TypeError) as exc:
                logfunc(f"Tumblr FCM: could not parse '{key}' record: {type(exc).__name__}")
    return messages, flagged, notifications, logs, source


@artifact_processor
def get_fcm_tumblr(context):
    messages, _flagged, _notifications, _logs, source = _load(context)
    data_headers = (('FCM Timestamp', 'datetime'), 'FCM Key', 'Title', 'Body', 'Notification',
                    'Recipient', 'Uuid', 'Unread Count', 'Android User')
    return data_headers, messages, source


@artifact_processor
def get_fcm_tumblr_flagged(context):
    _messages, flagged, _notifications, _logs, source = _load(context)
    data_headers = (('FCM Timestamp', 'datetime'), 'FCM Key', 'Blog Name', 'Post ID', 'Type', 'Android User')
    return data_headers, flagged, source


@artifact_processor
def get_fcm_tumblr_notifications(context):
    _messages, _flagged, notifications, _logs, source = _load(context)
    data_headers = (('FCM Timestamp', 'datetime'), 'FCM Key', 'Notification', 'Android User')
    return data_headers, notifications, source


@artifact_processor
def get_fcm_tumblr_logs(context):
    _messages, _flagged, _notifications, logs, source = _load(context)
    data_headers = (('FCM Timestamp', 'datetime'), 'FCM Key', 'Push ID', 'Push Type', 'Android User')
    return data_headers, logs, source
