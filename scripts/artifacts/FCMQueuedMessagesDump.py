__artifacts_v2__ = {
    "get_fcm_dump": {
        "name": "FCM Dump",
        "description": "Push message records from the Google Play services store "
                       "fcm_queued_messages.ldb, one row per record, with the package the record "
                       "names, its title and text where the payload names them, and the rest of "
                       "the payload.",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Records are read from the store's table and log files without resolving its "
                 "current state, so a record a later deletion marker removed is still listed. On "
                 "pixel7a_a14, pixel3_a12 and hickman_a13 every record read has such a marker. A "
                 "record found in more than one file of a store, or in more than one storage copy "
                 "of it, is listed once for that store, when the part of its key before the % "
                 "sign, its package and its payload are all equal. Stores are told apart by path, "
                 "storage class and Android user. Timestamp is the number in the record's key, "
                 "read as microseconds since 1970-01-01 in UTC. On hc_pixel8pro_a16 it was 0.02 to "
                 "0.4 seconds later than a 13-digit Unix-millisecond payload value on all 528 "
                 "records that carry one. What event the time marks is not established. The number "
                 "is kept in Record ID. Title and Text are the first filled payload field of these "
                 "names, in this order. Title: title, gcm.notification.title, "
                 "com.urbanairship.title, local_title, notificationTitle. Text: body, "
                 "gcm.notification.body, text, alert, com.urbanairship.push.ALERT, local_message, "
                 "message, notificationText. What a field of that name holds is each app's choice, "
                 "so it can be a code and not words. A value that is itself a JSON object or list "
                 "is not used for either. Every other payload field is in Other Fields (JSON), as "
                 "JSON text of the field names and values. Most messages name no title or text: on "
                 "the 23 images with rows, 7,048 of 52,037 messages have a Text and 5,346 a Title. "
                 "A row is a record in the queued-messages store for an app. Whether the app "
                 "received it or showed it to the user is not established. Android User is the "
                 "user whose Google Play services data holds the store; every store read on the "
                 "images listed in sample_data was user 0's. Record ID is the record's key; for a "
                 "record read from a .log file of the store it lacks the last eight characters.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | com.google.android.gms | 408 rows",
            "anne_a15": "Android 15 | com.google.android.gms | 1771 rows",
            "cookbook_a11": "Android 11 | com.google.android.gms | 1990 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.gms | 4866 rows",
            "falken_a326u_a13": "Android 13 | com.google.android.gms | 108 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 223 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 3099 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gms | 3459 rows",
            "hickman_a13": "Android 13 | com.google.android.gms | 3673 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 6284 rows",
            "pixel3_a11": "Android 11 | com.google.android.gms | 575 rows",
            "pixel3_a12": "Android 12 | com.google.android.gms | 827 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 5929 rows",
            "russell_a14": "Android 14 | com.google.android.gms | 7901 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 1775 rows",
            "s20fe_a13": "Android 13 | com.google.android.gms | 4 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.google.android.gms | 293 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.google.android.gms | 241 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 420 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 411 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 2088 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 5466 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 226 rows",
        },
    },
    "get_fcm_dump_verizon": {
        "name": "FCM Decoded - Verizon",
        "description": "Verizon (com.verizon.messaging.vzmsgs) push records from "
                       "fcm_queued_messages.ldb, one row per payload field, with the message field "
                       "decoded from base64 where it decodes.",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Not exercised: the artifact produced no rows on the ten images listed in "
                 "sample_data, so its base64 decoding was not run on real records. The message "
                 "field is shown decoded from base64 when it decodes to ASCII text, and as stored "
                 "when it does not. Records are read from the store's table and log files without "
                 "resolving its current state, so a record a later deletion marker removed is "
                 "still listed. On pixel7a_a14, pixel3_a12 and hickman_a13 every record read has "
                 "such a marker. A record found in more than one file of a store, or in more than "
                 "one storage copy of it, is listed once for that store, when the part of its key "
                 "before the % sign, its package and its payload are all equal. Stores are told "
                 "apart by path, storage class and Android user. Android User is the user whose "
                 "Google Play services data holds the store; every store read on the images listed "
                 "in sample_data was user 0's.",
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
    },
    "get_fcm_dump_tiktok": {
        "name": "FCM Decoded - TikTok",
        "description": "TikTok (com.zhiliaoapp.musically) push messages from "
                       "fcm_queued_messages.ldb that carry a title or text, with the link and "
                       "picture address each names",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Records are read from the store's table and log files without resolving its "
                 "current state, so a record a later deletion marker removed is still listed. On "
                 "pixel7a_a14, pixel3_a12 and hickman_a13 every record read has such a marker. A "
                 "record found in more than one file of a store, or in more than one storage copy "
                 "of it, is listed once for that store, when the part of its key before the % "
                 "sign, its package and its payload are all equal. Stores are told apart by path, "
                 "storage class and Android user. Timestamp is the number in the record's key, "
                 "read as microseconds since 1970-01-01 in UTC. On hc_pixel8pro_a16 it was 0.02 to "
                 "0.4 seconds later than a 13-digit Unix-millisecond payload value on all 528 "
                 "records that carry one. What event the time marks is not established. The number "
                 "is kept in Record ID. Title, Text, Link and Image URL are the title, text, "
                 "open_url and image_url of the JSON payload field. A record whose payload has "
                 "neither a title nor text is not listed here; the log gives how many there were, "
                 "and FCM Dump lists them. A record with no payload field is not listed and is not "
                 "counted in the log (1 of 3,977 on the tested images). Link (as stored) is the "
                 "payload's open_url value. What the app does with it is not established from a "
                 "source. It can name accounts or a conversation in its parameters. A row is a "
                 "record in the queued-messages store for the app. Whether the app received it or "
                 "showed it is not established. Android User is the user whose Google Play "
                 "services data holds the store; every store read on the images listed in "
                 "sample_data was user 0's. Record ID is the record's key; for a record read from "
                 "a .log file of the store it lacks the last eight characters.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gms | 117 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.gms | 311 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 19 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.gms | 82 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 293 rows",
            "pixel3_a11": "Android 11 | com.google.android.gms | 5 rows",
            "pixel3_a12": "Android 12 | com.google.android.gms | 24 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 122 rows",
            "russell_a14": "Android 14 | com.google.android.gms | 550 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 50 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.google.android.gms | 5 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 21 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 149 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 199 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 40 rows",
        },
    },
    "get_fcm_dump_instagram": {
        "name": "FCM Decoded - Instagram",
        "description": "Instagram (com.instagram.android) and Threads (com.instagram.barcelona) "
                       "push messages from fcm_queued_messages.ldb that hold a JSON object with a "
                       "c or collapse_key field",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com)",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Records are read from the store's table and log files without resolving its "
                 "current state, so a record a later deletion marker removed is still listed. On "
                 "pixel7a_a14, pixel3_a12 and hickman_a13 every record read has such a marker. A "
                 "record found in more than one file of a store, or in more than one storage copy "
                 "of it, is listed once for that store, when the part of its key before the % "
                 "sign, its package and its payload are all equal. Stores are told apart by path, "
                 "storage class and Android user. Timestamp is the number in the record's key, "
                 "read as microseconds since 1970-01-01 in UTC. On hc_pixel8pro_a16 it was 0.02 to "
                 "0.4 seconds later than a 13-digit Unix-millisecond payload value on all 528 "
                 "records that carry one. What event the time marks is not established. The number "
                 "is kept in Record ID. The column names follow the names an open source client "
                 "gives the payload's one letter fields (Reference: Nerixyz, instagram_mqtt, "
                 "https://github.com/Nerixyz/instagram_mqtt/blob/f2672ac2c1167859e4fcc3a2d0f6a4660a33250b/src/fbns/fbns.utilities.ts#L14-L59): "
                 "Title is t, Message is m, Push Category is c, Instagram Action is ig, Source "
                 "User ID is s, Intended Recipient User ID is u and Avatar URL is a. That client "
                 "reads Instagram's own push channel (FBNS). That the letters mean the same in an "
                 "FCM payload is taken from the matching field names and was not confirmed from a "
                 "source. Where c is missing Push Category holds collapse_key, which the reference "
                 "names separately. That did not occur on the tested images. That client covers "
                 "Instagram; the Threads payloads use the same letters, and that they mean the "
                 "same there was not confirmed from a source. Push Notification ID is PushNotifID. "
                 "Some messages carry no title or text. Other Instagram and Threads records are "
                 "not listed here, and FCM Dump lists them. In most of them the data field is text "
                 "that is not JSON and was not decoded. In the rest the data field is a JSON "
                 "object with no c or collapse_key, or is missing. Many carry a pim field, and so "
                 "do some listed records. What pim holds is not established. A row is a record in "
                 "the queued-messages store for the app. Whether the app received it or showed it "
                 "is not established. Android User is the user whose Google Play services data "
                 "holds the store; every store read on the images listed in sample_data was user "
                 "0's. Record ID is the record's key; for a record read from a .log file of the "
                 "store it lacks the last eight characters.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.google.android.gms | 1 row",
            "hickman_a13": "Android 13 | com.google.android.gms | 9 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 71 rows",
            "pixel3_a11": "Android 11 | com.google.android.gms | 5 rows",
            "pixel3_a12": "Android 12 | com.google.android.gms | 24 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 5 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 28 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    },
    "get_fcm_dump_gqsb": {
        "name": "FCM Decoded - Coordinate Payloads (Google Quick Search Box)",
        "description": "Latitude, longitude and place text carried in Google Quick Search Box push payloads (key casp) in fcm_queued_messages.ldb. What the coordinates refer to is not established; they are reported as stored.",
        "author": "Alex Caithness (research [at] cclsolutionsgroup.com), @AlexisBrignoni, Codex",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Firebase Cloud Messaging",
        "notes": "Coordinates and URL or place text are decoded from Google Quick Search Box casp "
                 "push payloads. The coordinates' referent is not established; these records do "
                 "not by themselves establish the phone's position. Records are read from the "
                 "store's table and log files without resolving its current state, so a record a "
                 "later deletion marker removed is still listed. On pixel7a_a14, pixel3_a12 and "
                 "hickman_a13 every record read has such a marker. A record found in more than one "
                 "file of a store, or in more than one storage copy of it, is listed once for that "
                 "store, when the part of its key before the % sign, its package and its payload "
                 "are all equal. Stores are told apart by path, storage class and Android user. "
                 "Timestamp is the number in the record's key, read as microseconds since "
                 "1970-01-01 in UTC. On hc_pixel8pro_a16 it was 0.02 to 0.4 seconds later than a "
                 "13-digit Unix-millisecond payload value on all 528 records that carry one. What "
                 "event the time marks is not established. Android User is the user whose Google "
                 "Play services data holds the store; every store read on the images listed in "
                 "sample_data was user 0's.",
        "paths": ('*/fcm_queued_messages.ldb/*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.gms | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.gms vc 210915037 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.gms vc 253830035 | 0 rows",
            "hickman_a13": "Android 13 | com.google.android.gms | 18 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.gms | 0 rows",
            "pixel7a_a14": "Android 14 | com.google.android.gms vc 242632038 | 29 rows",
            "russell_a14": "Android 14 | com.google.android.gms | 477 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.gms vc 232316044 | 54 rows",
            "samsunga53_a14": "Android 14 | com.google.android.gms | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.gms | 0 rows",
            "sharon_a13": "Android 13 | com.google.android.gms | 27 rows",
            "sharon_a14": "Android 14 | com.google.android.gms vc 242835039 | 53 rows",
            "userb2_a13": "Android 13 | com.google.android.gms | 0 rows",
        },
    }
}

import base64
import gzip
import json

from scripts.artifacts.fcmQueuedRecords import fcm_records
from scripts.ilapfuncs import artifact_processor, decode_protobuf, logfunc

GQSB_TYPEDEF = {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'int', 'name': ''}, '3': {'type': 'fixed64', 'name': ''}}, 'name': ''}, '2': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}, '3': {'type': 'int', 'name': ''}, '4': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'int', 'name': ''}, '3': {'type': 'fixed64', 'name': ''}}, 'name': ''}, '2': {'type': 'message', 'message_typedef': {}, 'name': ''}, '6': {'type': 'int', 'name': ''}}, 'name': ''}, '5': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'bytes', 'name': ''}}, 'name': ''}, '6': {'type': 'message', 'message_typedef': {'3': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}, '4': {'type': 'int', 'name': ''}}, 'name': ''}, '7': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '7': {'type': 'int', 'name': ''}, '8': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '7': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'message', 'message_typedef': {'1': {'type': 'double', 'name': ''}, '2': {'type': 'double', 'name': ''}, '3': {'type': 'bytes', 'name': ''}}, 'name': ''}, '3': {'type': 'bytes', 'name': ''}, '8': {'type': 'bytes', 'name': ''}, '11': {'type': 'bytes', 'name': ''}}, 'name': ''}}, 'name': ''}, '12': {'type': 'bytes', 'name': ''}, '15': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}, '16': {'type': 'int', 'name': ''}, '17': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}, '20': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '8': {'type': 'message', 'message_typedef': {'5': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '2': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '3': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'message', 'message_typedef': {'1': {'type': 'fixed64', 'name': ''}, '2': {'type': 'fixed64', 'name': ''}, '3': {'type': 'bytes', 'name': ''}}, 'name': ''}, '3': {'type': 'bytes', 'name': ''}, '8': {'type': 'bytes', 'name': ''}, '11': {'type': 'bytes', 'name': ''}}, 'name': ''}}, 'name': ''}, '3': {'type': 'int', 'name': ''}, '6': {'type': 'int', 'name': ''}, '10': {'type': 'message', 'message_typedef': {}, 'name': ''}, '11': {'type': 'message', 'message_typedef': {'5': {'type': 'message', 'message_typedef': {'2': {'type': 'int', 'name': ''}, '13': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}}, 'name': ''}, '15': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '14': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}, '3': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'bytes', 'name': ''}, '3': {'type': 'bytes', 'name': ''}, '4': {'type': 'message', 'message_typedef': {'5': {'type': 'message', 'message_typedef': {'2': {'type': 'int', 'name': ''}, '13': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}}, 'name': ''}, '15': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '5': {'type': 'message', 'message_typedef': {'5': {'type': 'message', 'message_typedef': {'2': {'type': 'int', 'name': ''}, '13': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}}, 'name': ''}, '15': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '6': {'type': 'message', 'message_typedef': {'5': {'type': 'message', 'message_typedef': {'2': {'type': 'int', 'name': ''}, '13': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}}, 'name': ''}, '15': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '7': {'type': 'message', 'message_typedef': {'5': {'type': 'message', 'message_typedef': {'2': {'type': 'int', 'name': ''}, '13': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}}, 'name': ''}, '15': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '8': {'type': 'message', 'message_typedef': {'5': {'type': 'message', 'message_typedef': {'2': {'type': 'int', 'name': ''}, '13': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}}, 'name': ''}, '15': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '9': {'type': 'message', 'message_typedef': {'5': {'type': 'message', 'message_typedef': {'2': {'type': 'int', 'name': ''}, '13': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}}, 'name': ''}, '15': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '10': {'type': 'message', 'message_typedef': {'5': {'type': 'message', 'message_typedef': {'2': {'type': 'int', 'name': ''}, '13': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'fixed32', 'name': ''}, '3': {'type': 'fixed32', 'name': ''}}, 'name': ''}}, 'name': ''}, '15': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '18': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}}

# The payload keys whose names say they hold a notification's title or its text, in the
# order they are tried. A value that is itself a JSON object or list is left in Other Fields.
_TITLE_KEYS = ('title', 'gcm.notification.title', 'com.urbanairship.title', 'local_title', 'notificationTitle')
_TEXT_KEYS = ('body', 'gcm.notification.body', 'text', 'alert', 'com.urbanairship.push.ALERT', 'local_message',
              'message', 'notificationText')


def _first(values, keys):
    """(key, value) of the first key holding plain text, or ('', '')."""
    for key in keys:
        value = values.get(key)
        if value and not _is_json(value):
            return key, value
    return '', ''


def _is_json(value):
    """True for a JSON object or list; text that only starts with a bracket is not one."""
    try:
        return isinstance(json.loads(value), (dict, list))
    except (TypeError, ValueError):
        return False


def _json_object(value):
    try:
        value = json.loads(value)
    except (TypeError, ValueError):
        return None
    return value if isinstance(value, dict) else None


@artifact_processor
def get_fcm_dump(context):
    records, sources = fcm_records(context)
    data_list = []
    for record in records:
        title_key, title = _first(record.key_values, _TITLE_KEYS)
        text_key, text = _first(record.key_values, _TEXT_KEYS)
        others = {key: value for key, value in record.key_values.items() if key not in (title_key, text_key)}
        data_list.append((record.timestamp, record.package, title, text,
                          json.dumps(others, ensure_ascii=False) if others else '', record.key, record.user))
    data_headers = (('Timestamp', 'datetime'), 'Package', 'Title', 'Text', 'Other Fields (JSON)', 'Record ID',
                    'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_fcm_dump_verizon(context):
    records, sources = fcm_records(context, ('com.verizon.messaging.vzmsgs',))
    data_list = []
    for record in records:
        for key, value in record.key_values.items():
            if key == 'message':
                try:
                    value = base64.b64decode(str(value).encode('ascii')).decode('ascii')
                except ValueError:
                    pass
            data_list.append((record.timestamp, key, value, record.user))
    data_headers = (('Timestamp', 'datetime'), 'Key', 'Value', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_fcm_dump_tiktok(context):
    records, sources = fcm_records(context, ('com.zhiliaoapp.musically',))
    data_list = []
    without_text = unreadable = 0
    for record in records:
        if 'payload' not in record.key_values:
            continue
        payload = _json_object(record.key_values['payload'])
        if payload is None:
            unreadable += 1
            continue
        title, text = payload.get('title') or '', payload.get('text') or ''
        if not title and not text:
            without_text += 1
            continue
        data_list.append((record.timestamp, title, text, payload.get('open_url') or '',
                          payload.get('image_url') or '', record.key, record.user))
    if without_text:
        logfunc(f'FCM TikTok: {without_text} records with no title or text are not listed; FCM Dump holds them')
    if unreadable:
        logfunc(f'FCM TikTok: {unreadable} records hold a payload that is not a JSON object')
    data_headers = (('Timestamp', 'datetime'), 'Title', 'Text', 'Link (as stored)', 'Image URL', 'Record ID',
                    'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_fcm_dump_instagram(context):
    records, sources = fcm_records(context, ('com.instagram.android', 'com.instagram.barcelona'))
    data_list = []
    for record in records:
        for value in record.key_values.values():
            push = _json_object(value)
            if push is None or not ('collapse_key' in push or 'c' in push):
                continue
            source_user = push.get('s') or ''
            if source_user == 'None':  # the text the payload holds for no user
                source_user = ''
            data_list.append((
                record.timestamp, record.package, push.get('t') or '', push.get('m') or '',
                push.get('c') or push.get('collapse_key') or '', push.get('ig') or '', source_user,
                push.get('u') or '', push.get('a') or '', push.get('PushNotifID') or '', record.key, record.user))
    data_headers = (('Timestamp', 'datetime'), 'Package', 'Title', 'Message', 'Push Category', 'Instagram Action',
                    'Source User ID', 'Intended Recipient User ID', 'Avatar URL', 'Push Notification ID',
                    'Record ID', 'Android User')
    return data_headers, data_list, sources


@artifact_processor
def get_fcm_dump_gqsb(context):
    records, sources = fcm_records(context, ('com.google.android.googlequicksearchbox',))
    data_list = []
    for record in records:
        if 'casp' not in record.key_values:
            continue
        datos = record.key_values['casp']
        try:
            datos = base64.b64decode(datos)
            values, _ = decode_protobuf(datos)
            values = values['3']
            try:
                smartspacecheck = values['3'].decode()
            except Exception:  # pylint: disable=broad-exception-caught
                smartspacecheck = values['3']
            if 'Smartspace' in smartspacecheck:
                values = values['14']['2']['13']['2']
                values = gzip.decompress(values)
                values, _ = decode_protobuf(values)
                url = values['2']['14'].decode()
                lat = url.split('?')[1].split('lat=')[1].split('&')[0]
                lon = url.split('?')[1].split('lat=')[1].split('&')[1].split('lon=')[1]
                data_list.append((record.timestamp, lat, lon, url, record.user))

            tomorrow = values.get('12', None)
            if tomorrow is not None:
                tomorrow = values['12']['1']
                if isinstance(tomorrow, bytes):
                    tomorrow = tomorrow.decode()
                    if 'Tomorrow' in tomorrow:
                        try:
                            values = values['14']['2']['20']
                            values = gzip.decompress(values)
                            values, _ = decode_protobuf(values, GQSB_TYPEDEF)
                            lat = values['1']['7']['1']['8']['7']['2']['1']
                            lon = values['1']['7']['1']['8']['7']['2']['2']
                            city = values['1']['7']['1']['8']['7']['2']['3'].decode()
                            data_list.append((record.timestamp, lat, lon, city, record.user))
                        except Exception:  # pylint: disable=broad-exception-caught
                            pass
        except Exception:  # pylint: disable=broad-exception-caught
            pass

    data_headers = (('Timestamp', 'datetime'), 'Latitude', 'Longitude', 'URL or Place Text', 'Android User')
    return data_headers, data_list, sources
