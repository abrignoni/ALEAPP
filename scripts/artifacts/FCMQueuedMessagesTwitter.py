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
    "get_fcm_twitter": {
        "name": "FCM - Twitter DMs",
        "description": "Twitter push records on the dms channel in the fcm_queued_messages.ldb leveldb (not exercised on the tested images)",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com), @AlexisBrignoni, Codex",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "No image listed in sample_data has a record this artifact reads, so its payload "
                 "fields come from the module as first written and are not checked against a "
                 "record. Sender Details is the payload's users.sender object as JSON; it does not "
                 "say which participant owns the examined account. Message Time (as stored) is the "
                 "message's time value; no source for its unit is recorded here. Records are read "
                 "from the store's table and log files without resolving its current state, so a "
                 "record a later deletion marker removed is still listed. A record found in more "
                 "than one file of a store, or in more than one storage copy of it, is listed "
                 "once. FCM Timestamp is the number in the queue record's key, read as "
                 "microseconds since 1970-01-01 and shown in UTC; what event it marks is not "
                 "established. Android User is the user whose Google Play services data holds the "
                 "store. A row is a record in the queued-messages store for the app. Whether the "
                 "app received it or showed it is not established.",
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
    }
}

import json

from scripts.artifacts.fcmQueuedRecords import fcm_records
from scripts.ilapfuncs import artifact_processor, logfunc


def _process_dm(rec):
    user_obj = json.loads(rec.key_values["users"])
    msg = json.loads(rec.key_values["notification_event_data"])["message"]["message_data"]
    sender = f"{user_obj['sender']['screen_name']} ({user_obj['sender']['id']})"
    recipient = f"{user_obj['recipient']['screen_name']} ({user_obj['recipient']['id']})"
    conv_key = f"{user_obj['sender']['id']}, {user_obj['recipient']['id']}"
    other_party = json.dumps(user_obj['sender'], ensure_ascii=False)

    entities = []
    if "entities" in msg:
        for url in msg["entities"].get("urls") or []:
            entities.append(f"Url: {url['url']} (Expanded: {url['expanded_url']})")
        for label, key in (("Hashtags", "hashtags"), ("Symbols", "symbols"),
                           ("User mentions", "user_mentions")):
            if msg["entities"].get(key):
                logfunc(f"Twitter FCM: {label} present in DMs, not currently processed")

    attachments = []
    for att_key, att_item in (msg.get("attachment") or {}).items():
        if att_key == "card":
            attachments.extend([
                f"URL: {att_item['url']}",
                f"URL Title: {att_item['binding_values']['title']['string_value']}",
                f"URL Description: {att_item['binding_values']['description']['string_value']}"])
        elif att_key == "photo":
            attachments.extend([
                f"Photo ID: {att_item['id']}",
                f"Photo Media URL: {att_item['media_url']}",
                f"Photo URL: {att_item['url']} (Expanded: {att_item['expanded_url']})",
                f"Photo Dimensions: {att_item['original_info']['width']}, {att_item['original_info']['height']}"])
        else:
            logfunc(f"Twitter FCM: unknown attachment type {att_key} in DMs")

    return (rec.timestamp, msg["time"], conv_key, other_party, sender, recipient,
            msg.get("text", ""), "; ".join(entities), "; ".join(attachments), rec.user)


@artifact_processor
def get_fcm_twitter(context):
    records, source = fcm_records(context, ('com.twitter.android',))
    data_list = []
    for rec in records:
        if rec.key_values.get("channel") != "dms":
            continue
        try:
            data_list.append(_process_dm(rec))
        except (AttributeError, KeyError, ValueError, TypeError) as exc:
            logfunc(f"Twitter FCM: could not parse DM record: {type(exc).__name__}")

    data_headers = (('FCM Timestamp', 'datetime'), 'Message Time (as stored)', 'Conversation Key',
                    'Sender Details', 'Sender', 'Recipient', 'Text', 'Entities', 'Attachments',
                    'Android User')
    return data_headers, data_list, source
