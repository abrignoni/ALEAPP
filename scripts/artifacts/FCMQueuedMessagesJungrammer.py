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
    "get_fcm_jungrammer": {
        "name": "FCM - Jungrammer",
        "description": "Jungrammer chat-app records (kr.jungrammer.bluetalk, randomchat, superranchat, talkchat) of type CONNECT, MESSAGE, DISCONNECT or NOTICE that carry a fromToken, from fcm_queued_messages.ldb",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Not exercised: the artifact produced no rows on the ten images listed in "
                 "sample_data. Records are read from the store's table and log files without "
                 "resolving its current state, so a record a later deletion marker removed is "
                 "still listed. On pixel7a_a14, pixel3_a12 and hickman_a13 every record read has "
                 "such a marker. A record found in more than one file of a store, or in more than "
                 "one storage copy of it, is listed once for that store, when the part of its key "
                 "before the % sign, its package and its payload are all equal. Stores are told "
                 "apart by path, storage class and Android user. Android User is the user whose "
                 "Google Play services data holds the store; every store read on the images listed "
                 "in sample_data was user 0's. Conversation Key is the package and fromToken "
                 "joined by the parser. It is not a stored value. Other Party Details holds the "
                 "userId, userKey, nickname, countryCode and clientType fields of CONNECT records. "
                 "Whose details they are was not checked against data or a source.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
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

from scripts.artifacts.fcmQueuedRecords import fcm_records
from scripts.ilapfuncs import artifact_processor

KNOWN_JUNGRAMMERS = {
    "kr.jungrammer.bluetalk",
    "kr.jungrammer.randomchat",
    "kr.jungrammer.superranchat",
    "kr.jungrammer.talkchat",
}
_RELEVANT_TYPES = {"CONNECT", "MESSAGE", "DISCONNECT", "NOTICE"}


def _annotation(kv):
    return (f"User ID: {kv.get('userId', '')} \n"
            f"User Key: {kv.get('userKey', '')} \n"
            f"Nickname: {kv.get('nickname', '')} \n"
            f"Country Code: {kv.get('countryCode', '')} \n"
            f"Client Type: {kv.get('clientType', '')}")


@artifact_processor
def get_fcm_jungrammer(context):
    records, sources = fcm_records(context, KNOWN_JUNGRAMMERS)
    # (Android user, package and token) -> {package, from_token, parties: [], messages: [(ts, type, text)]}
    conversations = {}

    for rec in records:
        rtype = rec.key_values.get("type")
        from_token = rec.key_values.get("fromToken")
        if rtype not in _RELEVANT_TYPES or not from_token:
            continue
        conv = conversations.setdefault(
            (rec.user, f"{rec.package}-{from_token}"),
            {"package": rec.package, "from_token": from_token, "parties": [], "messages": []})
        if rtype == "CONNECT":
            annotation = _annotation(rec.key_values)
            conv["parties"].append(annotation)
            conv["messages"].append((rec.timestamp, rtype, annotation))
        else:
            conv["messages"].append((rec.timestamp, rtype, rec.key_values.get("message")))

    data_list = []
    for (user, conv_key), conv in conversations.items():
        parties = "\n".join(conv["parties"])
        for ts, mtype, message in conv["messages"]:
            data_list.append((ts, conv_key, conv["package"], parties, conv["from_token"], mtype, message, user))

    data_headers = (('Timestamp', 'datetime'), 'Conversation Key', 'Package', 'Other Party Details',
                    'From Token', 'Message Type', 'Message', 'Android User')
    return data_headers, data_list, sources
