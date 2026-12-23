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
    "get_fcm_xbox": {
        "name": "FCM - Xbox Messages",
        "description": "Xbox (com.microsoft.xboxone.smartglass) message notifications from fcm_queued_messages.ldb",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "No image listed in sample_data has a record this artifact reads, so its payload "
                 "fields come from the module as first written and are not checked against a "
                 "record. Message Time (as stored) is the message's timestamp value; no source for "
                 "its unit is recorded here. Records are read from the store's table and log files "
                 "without resolving its current state, so a record a later deletion marker removed "
                 "is still listed. A record found in more than one file of a store, or in more "
                 "than one storage copy of it, is listed once. FCM Timestamp is the number in the "
                 "queue record's key, read as microseconds since 1970-01-01 and shown in UTC; what "
                 "event it marks is not established. Android User is the user whose Google Play "
                 "services data holds the store. A row is a record in the queued-messages store "
                 "for the app. Whether the app received it or showed it is not established.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "multiline_columns": ["Content"],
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
    "get_fcm_xbox_party": {
        "name": "FCM - Xbox Party Invites",
        "description": "Xbox party invite notifications from fcm_queued_messages.ldb",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-07-28",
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
        "artifact_icon": "user-plus",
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
    "get_fcm_xbox_presence": {
        "name": "FCM - Xbox Presence",
        "description": "Xbox presence notifications from fcm_queued_messages.ldb",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-07-28",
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
        "artifact_icon": "activity",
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

import base64
import json

from scripts.artifacts.fcmQueuedRecords import fcm_records
from scripts.ilapfuncs import artifact_processor, logfunc


def _process_payload(payload):
    processed = []
    for part in payload.get("parts", []):
        content_type = part.get("contentType")
        if content_type == "text":
            processed.append(part.get("text", ""))
        elif content_type == "image":
            processed.extend([
                f"Image attachment id: {part['attachmentId']}",
                f"File type: {part['filetype']}; hash: {base64.b64decode(part['hash']).hex()}; "
                f"dimensions: {part['width']}x{part['height']}",
                f"uri: {part['downloadUri']}"])
        elif content_type == "deeplink":
            processed.append(f"Link text: {part['buttonText']}")
            if part.get("appUri"):
                processed.append(f"App URI: {part['appUri']}")
            if part.get("webUri"):
                processed.append(f"Web URI: {part['webUri']}")
        else:
            logfunc(f"Xbox FCM: unhandled payload content type {content_type}")
    return "\n".join(processed)


def _load(context):
    records, source = fcm_records(context, ("com.microsoft.xboxone.smartglass",))
    messages, parties, presence = [], [], []
    for rec in records:
        ntype = rec.key_values.get("type")
        try:
            if ntype == "MESSAGE":
                obj = json.loads(rec.key_values["xbl"])
                content = _process_payload(json.loads(obj["messagePayload"]))
                messages.append((rec.timestamp, obj["timestamp"], rec.key, obj["conversationId"],
                                 f"{obj['senderGamerTag']} ({obj['senderXuid']})",
                                 obj.get("text", ""), content, rec.user))
            elif ntype == "partyInvite":
                obj = json.loads(rec.key_values["xbl"])["invite_handle"]
                if obj.get("type") != "invite":
                    logfunc("Xbox FCM: a partyInvite record that is not an invite was not listed")
                    continue
                parties.append((rec.timestamp, rec.key,
                                f"{obj['inviteInfo']['senderUniqueModernGamertag']} ({obj['senderXuid']})",
                                rec.user))
            elif ntype == "presence":
                presence.append((rec.timestamp, rec.key,
                                 f"{rec.key_values['gamertag']} ({rec.key_values['xuid']})", rec.user))
        except (AttributeError, KeyError, ValueError, TypeError) as exc:
            logfunc(f"Xbox FCM: could not parse {ntype} record: {type(exc).__name__}")
    return messages, parties, presence, source


@artifact_processor
def get_fcm_xbox(context):
    messages, _parties, _presence, source = _load(context)
    data_headers = (('FCM Timestamp', 'datetime'), 'Message Time (as stored)', 'FCM Key',
                    'Conversation ID', 'Sender', 'Text', 'Content', 'Android User')
    return data_headers, messages, source


@artifact_processor
def get_fcm_xbox_party(context):
    _messages, parties, _presence, source = _load(context)
    data_headers = (('FCM Timestamp', 'datetime'), 'FCM Key', 'Sender', 'Android User')
    return data_headers, parties, source


@artifact_processor
def get_fcm_xbox_presence(context):
    _messages, _parties, presence, source = _load(context)
    data_headers = (('FCM Timestamp', 'datetime'), 'FCM Key', 'User', 'Android User')
    return data_headers, presence, source
