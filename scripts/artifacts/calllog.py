__artifacts_v2__ = {
    "get_calllog": {
        "name": "Call logs ",
        "description": "Parses the call log (date, number, type, the call features bit mask with its bits named, duration, the geocoded location stored for the number and transcription) from the contacts provider calllog.db, or calls.db where a vendor build keeps the calls table there, with the ICCID of the SIM account each call was placed or received on, where the extraction records the link.",
        "author": "@abrignoni, @AlexisBrignoni, Codex, Claude, @G33KF",
        "creation_date": "2020-03-02",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "Android User is the Android user whose storage holds the database the call was read from. It does not say which user placed or received the call. On russell_a14 81 calls, and on russell_pixel6a_a13 20 calls, are held in both user 0's and user 10's database with the same date, number, type and duration. The Android reference documents the DATE column as milliseconds since epoch and DURATION as seconds, and this parser decodes them that way, so the Call Date column is a converted millisecond timestamp and Duration in Secs is the stored value unchanged. The Type column decodes the AOSP CallLog.Calls codes 1 Incoming, 2 Outgoing, 3 Missed, 4 Voicemail, 5 Rejected, 6 Blocked and 7 Answered Externally. Any other stored value is shown as Unknown. Raw Call Type (as stored) preserves the source value beside the interpreted label. The same codes are applied to the Samsung contacts provider's calllog.db; whether Samsung stores other type values there is not established. That provider's calls table can also hold message log rows (the six message log types listed below); on the images in sample_data only 200 and 300 were present, as SMS, MMS and RCS rows, and Samsung Messages writes the message's remote_db_id to messageid on the rows it inserts. In a calllog.db under com.samsung.android.providers.contacts they are left out here and reported by the Samsung Message Logs artifact. Rows with any other logtype, or from a calls table with no logtype column, are kept as calls. The logtype values are defined in Samsung's contacts provider. In SamsungContactsProvider.apk from the system partition of sharon_a14 (Android 14, SHA-256 28d3adc264d65bd3226a2d3f3e55af3e2a81ff94774050c70dee70bbf1e501a8, decompiled with jadx 1.5.6), LogsColumn.Logs lists 100, 110, 150, 500, 800, 900, 950, 1000, 1050, 1100, 1150, 1350, 1400, 1450 and 1500 as call log types (LogTypeCall), 200, 300, 250, 350, 1250 and 1300 as message log types (LogTypeMessage), and 400 and 700 as email log types (LogTypeEmail). In SecCallLogApiSupport and CallLogProvider, a row inserted through content://logs/sms is given logtype 300, whatever logtype the caller gave, and one through content://logs/mms is given 200; a row inserted through content://call_log/calls is given 100, as is one inserted through logs/call, logs/addcall or logs/from_vvm that carries no logtype, and one inserted through logs/historys keeps the logtype its caller gives, which the provider accepts only if it is one of the listed values. VoicemailContentTable also writes 950, a call log type. A query through content://call_log/calls returns only the call log types, so an app that reads the call log through that address does not see the message log rows; this artifact reads calllog.db itself and sees them. This is source-verified on that one Android 14 build only. The provider code of the other images in sample_data was not read; the samsung_a166u_a16_known_20261116 extraction does not hold the provider's APK. Which app wrote a given logtype 100 or 1000 row is not established. The email log types (400, 700) are not left out here and would be listed as calls; the calls tables of the Samsung images in sample_data held only 100, 200, 300 and 1000, so leaving out 250, 350, 1250 and 1300 is unexercised. Earlier versions of this artifact kept those four as calls. Versions of this artifact before 2026-11-16 listed those message rows as calls: 324 of 397 rows on sharon_a14. Reference: Android Developers, 'CallLog.Calls' API reference, https://developer.android.com/reference/android/provider/CallLog.Calls (read 2026-10-03)\n\nSIM ICCID and Phone Account Package. SIM ICCID is the ICCID of the SIM account the call was placed or received on, filled only where the extraction records the link (the stored phone account id equals a siminfo icc_id, equals one once a trailing F is removed from both, or is a subscription id under com.android.phone's TelephonyConnectionService that equals a siminfo _id); otherwise it is blank, and a blank means no recorded link was found, not that no SIM was used. Phone Account Package is the package part (before the slash) of subscription_component_name, the component of the account used to place or receive the call; In AOSP this is the ConnectionService that handles calls for the account (PhoneAccountHandle). The package is not necessarily the app the user dialled from. Phone Account Package held com.android.phone on all 73 rows of sharon_a14. A NULL is shown blank. How each ICCID was resolved, with the stored id, the full component and the first and last call per account, is in the Call Log Phone Accounts artifact.\n\n"
                 "Call Features names the bits set in the calls table's features column, which AOSP's CallLog.Calls defines as a bit mask describing features of the call. The names are those of the FEATURES_ constants at tag android-14.0.0_r50 (https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/CallLog.java#965, lines 965 to 993): 1 Video, 2 Pulled Externally, 4 HD, 8 Wi-Fi, 16 Assisted Dialing (FEATURES_ASSISTED_DIALING_USED), 32 RTT and 64 VoLTE. AOSP main at commit 1cdfff555f4a21f71ccc978290e2e212e2f8b168, read 2026-11-30, defines the same seven and no others. Several bits are listed together, separated by commas, and 0 is shown as None set. Set bits that AOSP does not define are listed together as Other bits, with their combined value in hexadecimal: 0x100 on 6 of the 12 rows of kevin_pocox7_a15 and 0x80 on 1 of the 712 rows of hc_pixel8pro_a17, both under com.android.providers.contacts. What those bits record is not established. Raw Call Features (as stored) keeps the stored value beside the names. A stored value that is not a whole number of 0 or more is shown in Raw Call Features with Call Features left blank. Where a calls table has no features column, as in the calllog.db of anne_a15, galaxys10_a10, samsunga53_a14 and samsungs20_a13, both columns are blank. The same names are applied to the Samsung contacts provider's calllog.db; whether Samsung sets these bits with the AOSP meanings is not established. The names say which bits are set, not why: a call with HD, Wi-Fi and VoLTE all set (stored 76, on 2 rows of russell_a14) is listed with all three names."
                 " A calllog.db that ALEX (Android Logical Extractor) rebuilt from content provider queries, recognised by user_version 0 and calls._id declared TEXT, is read with the same queries as a device copy, except that rows with _id 0 are left out of calls and their number is written to the log. ALEX from v0.6 to commit 9ef34bf0 (prosch88/ALEX, 2026-11-21) writes such a row, filled with its default values, when the provider returned no rows: the parser returns one empty row for the 'No result found.' text (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4406) and insert_data fills it with the defaults (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4926); commit 8f27e7a (2026-11-25) stopped that (https://github.com/prosch88/ALEX/blob/8f27e7aca2d8b0a6acd1c7918cfe4582963dead2/alex.py#L4932). ALEX from v0.6 to 8f27e7a also writes one when a text value held 'Row: <number>': that value is cut there and the columns after it go to the _id 0 row (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4392). From v0.6 to 8f27e7a its parsing of the query output can also trim text and store an empty value as NULL (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4401-L4402). From v0.6 to ed3d41eb it stores the text NULL as NULL (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4357). At ed3d41eb, when the query output has two or more rows, it cuts a text value at ', <column name>=' if that column is in every row, and moves the rest into that column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4331-L4357); with a single row it cuts at any ', <word>=', except that for sms and mms it checks the word against its bundled schema after a free-text column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4336-L4355). The NULL and the ', <column name>=' cases were reproduced on emu_a15_alex_prfs_nullcut_20261125. At ed3d41eb a value holding a line break followed by 'Row: <number> <column name>=' breaks the split of every row in that query's output (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4326): on emu_a15_alex_prfs_rowsplit_20261125 all 9 messages lost their body and their _id held row text, and one extra _id 0 row was written. Rows of a rebuilt table whose _id is not a whole number are therefore also left out, with a log line. A broken split that leaves _id a whole number is not detected; the raw query text, where the backup keeps it, is under extra/content_provider/. From v0.6 to ed3d41eb ALEX declares every column TEXT (https://github.com/prosch88/ALEX/blob/07ef1c1790152283d3fb83dcf52e2f87f91ed01b/alex.py#L3975, https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4877); on the known data backups every stored value is text or NULL. The rebuilt database is a new file written by ALEX, so it carries no free pages or write-ahead log from the device database. A time stored as the text 0 is shown blank, as a stored 0 is. No real call row from an ALEX rebuild was available to test this. On the known data emu_a15_alex_prfs_empty_20261125 and emu_a15_alex_prfs_sms_20261125 (ALEX backups of an Android 15 emulator, ALEAPP #2076) this left out one default calls row each time, so no rows were reported, where the version before this change reported 1 call dated 1970-01-01 with Type Unknown."
                 " On emu_a15_alex_prfs_fixed_20261125 (ALEX at ed3d41eb, the same emulator and messages) ALEX wrote no _id 0 row and stored the 6 synthetic message bodies as inserted, nothing was left out, and this artifact reported 0 rows."
                 "\n\ncalls.db. Some vendor builds keep the calls table in the contacts provider's calls.db instead of calllog.db; it is read with the same query, and none of its rows is left out as an ALEX row, since ALEX writes calllog.db. Seen on a private sample. Because the schema of another vendor's calls.db is not known, a queried column its calls table lacks is read as empty and the rows are kept, as for the account columns; a database that cannot be opened or has no calls table is written to the log and skipped, stays in the source paths, and the other files are still read.",
        "paths": ('*/com.android.providers.contacts/databases/calllog.db*', '*/com.samsung.android.providers.contacts/databases/calllog.db*',
                  '*/com.android.providers.contacts/databases/calls.db*',
                  '*/user_de/*/com.android.providers.telephony/databases/telephony.db*'),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.providers.contacts | 11 rows",
            "galaxys10_a10": "Android 10 | com.samsung.android.providers.contacts | 5 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.providers.contacts | 705 rows",
            "hc_pixel8pro_a17": "Android 17 | com.android.providers.contacts | 712 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.providers.contacts | 12 rows",
            "pixel7a_a14": "Android 14 | com.android.providers.contacts | 2655 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.contacts | 23 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.contacts | 2 rows",
            "sharon_a14": "Android 14 | com.samsung.android.providers.contacts | 73 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.providers.contacts | 42 rows",
            "russell_a14": "Android 14 | com.android.providers.contacts | 228 rows",
            "userb2_a13": "Android 13 | com.android.providers.contacts | 0 rows",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.contacts | 1 row",
            "falken_a326u_a13": "Android 13 | com.samsung.android.providers.contacts | 1 row",
            "sharon_a13": "Android 13 | com.samsung.android.providers.contacts | 56 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.samsung.android.providers.contacts | 2 rows",
            "emu_a15_alex_prfs_empty_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_sms_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_fixed_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_rowsplit_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_nullcut_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
        },
        "html_columns": ['Type'],
    },
    "get_calllog_phone_accounts": {
        "name": "Call Log Phone Accounts",
        "description": "One row per Android user and phone account in the contacts provider call log, with the ICCID of the SIM where the extraction records the link, how it was resolved, and the first and last call on the account in that user's database.",
        "author": "@AlexisBrignoni, Claude, @G33KF",
        "creation_date": "2026-10-29",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Calls & Contacts",
        "notes": "One row per Android user and distinct phone account recorded in the call log, keyed on the Android user whose storage holds the database, the stored subscription_id and subscription_component_name, over every calllog.db and calls.db read. A call held in two users' databases is counted on each user's row: on russell_a14 the 4 rows are 2 accounts under users 0 and 10. First Call and Last Call are the earliest and latest call DATE for that Android user and account, converted from milliseconds since epoch to UTC. A call row with no DATE is counted but does not set either. Calls is the number of call rows for it. Rows are ordered by First Call. A change in the stored account id or component starts a new row. The same SIM can appear on more than one row: on pixel7a_a14 two rows resolve to one ICCID. CallLog.Calls keeps the call's phone account id in subscription_id and the account's component name in subscription_component_name. Both are shown as stored in Phone Account ID (as stored) and Phone Account Component; a NULL is shown blank, and call rows with no account recorded are counted together on one row per Android user. In AOSP the SIM phone account id is built by PhoneUtils.makePstnPhoneAccountHandleWithPrefix, which uses the full ICC serial number on the android12-release branch and the subscription id on the android13-release branch. The Android version alone does not tell which form a device stores: the pixel7a_a14 call log holds both forms across the same months, and why is not established. SIM ICCID is filled only from a link the extraction records, and ICCID Resolved Via names it. 'Stored value (matches siminfo)': the stored id equals an icc_id in the siminfo table of the telephony provider's telephony.db. 'Stored value, trailing F removed (matches siminfo)': where the stored id ends in F, it equals a siminfo icc_id once trailing F characters are removed from both values, and only one siminfo value matches that way. AOSP's getFullIccSerialNumber returns the ICC ID including hex digits; on pixel7a_a14 the ICCID-form stored ids carried a trailing F and the siminfo icc_id did not. 'siminfo subscription id': the component is com.android.phone's TelephonyConnectionService and the stored id equals a siminfo _id, which the Telephony provider defines as the subscription id. A subscription id under any other component, an id siminfo does not hold, an _id that maps to two different ICCIDs across telephony.db copies, and an extraction without telephony.db all leave SIM ICCID blank. A blank SIM ICCID means no recorded link was found, not that no SIM was used. On the corpora listed in sample_data every call under the TelephonyConnectionService component resolved. The Samsung contacts provider's message log rows (the six message log types listed in the Call logs notes) are not calls and are not counted here; with them left out, every call on the Samsung images in sample_data was under the TelephonyConnectionService component and every account row resolved a SIM ICCID. References: Telephony PhoneUtils.java at android12-release commit 7be6599cbdfecbe0c01438478492deb015846fa8 and android13-release commit 838fd09d2f8ddbce1330bfceae8ea24d85cc9182 (https://android.googlesource.com/platform/packages/services/Telephony/+/7be6599cbdfecbe0c01438478492deb015846fa8/src/com/android/phone/PhoneUtils.java, https://android.googlesource.com/platform/packages/services/Telephony/+/838fd09d2f8ddbce1330bfceae8ea24d85cc9182/src/com/android/phone/PhoneUtils.java); frameworks/opt/telephony GsmCdmaPhone.java and uicc/IccRecords.java at android12-release commit 51302ef5e1a2f5c13b4db2650a1c52735ccca992; frameworks/base core/java/android/provider/CallLog.java and Telephony.java (SimInfo) at android14-release commit 6e47c7075b91983ae501114425ea25e6df7690c8 (all read 2026-10-29)"
                 " A calllog.db that ALEX (Android Logical Extractor) rebuilt from content provider queries, recognised by user_version 0 and calls._id declared TEXT, is read with the same queries as a device copy, except that rows with _id 0 are left out of calls and their number is written to the log. ALEX from v0.6 to commit 9ef34bf0 (prosch88/ALEX, 2026-11-21) writes such a row, filled with its default values, when the provider returned no rows: the parser returns one empty row for the 'No result found.' text (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4406) and insert_data fills it with the defaults (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4926); commit 8f27e7a (2026-11-25) stopped that (https://github.com/prosch88/ALEX/blob/8f27e7aca2d8b0a6acd1c7918cfe4582963dead2/alex.py#L4932). ALEX from v0.6 to 8f27e7a also writes one when a text value held 'Row: <number>': that value is cut there and the columns after it go to the _id 0 row (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4392). From v0.6 to 8f27e7a its parsing of the query output can also trim text and store an empty value as NULL (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4401-L4402). From v0.6 to ed3d41eb it stores the text NULL as NULL (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4357). At ed3d41eb, when the query output has two or more rows, it cuts a text value at ', <column name>=' if that column is in every row, and moves the rest into that column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4331-L4357); with a single row it cuts at any ', <word>=', except that for sms and mms it checks the word against its bundled schema after a free-text column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4336-L4355). The NULL and the ', <column name>=' cases were reproduced on emu_a15_alex_prfs_nullcut_20261125. At ed3d41eb a value holding a line break followed by 'Row: <number> <column name>=' breaks the split of every row in that query's output (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4326): on emu_a15_alex_prfs_rowsplit_20261125 all 9 messages lost their body and their _id held row text, and one extra _id 0 row was written. Rows of a rebuilt table whose _id is not a whole number are therefore also left out, with a log line. A broken split that leaves _id a whole number is not detected; the raw query text, where the backup keeps it, is under extra/content_provider/. From v0.6 to ed3d41eb ALEX declares every column TEXT (https://github.com/prosch88/ALEX/blob/07ef1c1790152283d3fb83dcf52e2f87f91ed01b/alex.py#L3975, https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4877); on the known data backups every stored value is text or NULL. The rebuilt database is a new file written by ALEX, so it carries no free pages or write-ahead log from the device database. A time stored as the text 0 is shown blank, as a stored 0 is. No real call row from an ALEX rebuild was available to test this. On the known data emu_a15_alex_prfs_empty_20261125 and emu_a15_alex_prfs_sms_20261125 (ALEX backups of an Android 15 emulator, ALEAPP #2076) this left out one default calls row each time, so no rows were reported, where the version before this change reported 1 account with Calls 1."
                 " On emu_a15_alex_prfs_fixed_20261125 (ALEX at ed3d41eb, the same emulator and messages) ALEX wrote no _id 0 row and stored the 6 synthetic message bodies as inserted, nothing was left out, and this artifact reported 0 rows."
                 " A contacts provider calls.db, which some vendor builds keep instead of calllog.db, is read as in the Call logs artifact, and a database that cannot be read is written to the log and skipped.",
        "paths": ('*/com.android.providers.contacts/databases/calllog.db*', '*/com.samsung.android.providers.contacts/databases/calllog.db*',
                  '*/com.android.providers.contacts/databases/calls.db*',
                  '*/user_de/*/com.android.providers.telephony/databases/telephony.db*'),
        "output_types": "standard",
        "artifact_icon": "phone",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.providers.contacts | 1 row",
            "galaxys10_a10": "Android 10 | com.samsung.android.providers.contacts | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.android.providers.contacts | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.android.providers.contacts | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.android.providers.contacts | 2 rows",
            "pixel7a_a14": "Android 14 | com.android.providers.contacts | 3 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.contacts | 2 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.contacts | 1 row",
            "sharon_a14": "Android 14 | com.samsung.android.providers.contacts | 2 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.providers.contacts | 2 rows",
            "russell_a14": "Android 14 | com.android.providers.contacts | 4 rows",
            "userb2_a13": "Android 13 | com.android.providers.contacts | 0 rows",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.contacts | 1 row",
            "falken_a326u_a13": "Android 13 | com.samsung.android.providers.contacts | 1 row",
            "sharon_a13": "Android 13 | com.samsung.android.providers.contacts | 1 row",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.samsung.android.providers.contacts | 1 row",
            "emu_a15_alex_prfs_empty_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_sms_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_fixed_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_rowsplit_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_nullcut_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
        },
    }
}

import datetime
import functools
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, alex_default_row_filter
from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.artifacts.samsungMessageLogs import MESSAGE_LOGTYPES

TELEPHONY_COMPONENT = 'com.android.phone/com.android.services.telephony.TelephonyConnectionService'
# MESSAGE_LOGTYPES: the message log rows Samsung's contacts provider keeps in the calls table;
# the Samsung Message Logs artifact reports them, so they are not calls here
SAMSUNG_PROVIDER = '/com.samsung.android.providers.contacts/'
# CallLog.Calls FEATURES_* bits, android-14.0.0_r50 core/java/android/provider/CallLog.java lines 972-993
CALL_FEATURE_BITS = ((1, 'Video'), (2, 'Pulled Externally'), (4, 'HD'), (8, 'Wi-Fi'),
                     (16, 'Assisted Dialing'), (32, 'RTT'), (64, 'VoLTE'))

CALL_TYPE_ICONS = {
    'Incoming': ' <i data-feather="phone-incoming" stroke="green"></i>',
    'Outgoing': ' <i data-feather="phone-outgoing" stroke="green"></i>',
    'Missed': ' <i data-feather="phone-missed" stroke="red"></i>',
    'Voicemail': ' <i data-feather="voicemail" stroke="brown"></i>',
    'Rejected': ' <i data-feather="x" stroke="red"></i>',
    'Blocked': ' <i data-feather="phone-off" stroke="red"></i>',
    'Answered Externally': ' <i data-feather="phone-forwarded"></i>',
}


def read_siminfo(files_found):
    """Map each siminfo subscription id to its ICCID, over every telephony.db read."""
    iccids = {}
    read_paths = []
    for file_found in files_found:
        if not file_found.endswith('telephony.db'):
            continue
        db = None
        try:
            db = open_sqlite_db_readonly(file_found)
            if db is None:
                continue
            rows = db.execute('SELECT _id, icc_id FROM siminfo').fetchall()
        except Exception as e:  # pylint: disable=broad-exception-caught
            logfunc(f'siminfo not read from {file_found}: {e}')
            continue
        finally:
            if db is not None:
                db.close()
        read_paths.append(file_found)
        for sub_id, icc_id in rows:
            if sub_id is not None and icc_id:
                iccids.setdefault(str(sub_id), set()).add(str(icc_id))
    return iccids, read_paths


def resolve_iccid(account_id, component, iccids):
    """The SIM ICCID for a call's phone account id, and how it was found."""
    if account_id is None or str(account_id) == '':
        return '', ''
    account_id = str(account_id)
    known = {icc for values in iccids.values() for icc in values}
    if account_id in known:
        return account_id, 'Stored value (matches siminfo)'
    stripped = account_id.rstrip('Ff')
    if stripped != account_id:
        matches = [icc for icc in known if icc.rstrip('Ff') == stripped]
        if len(matches) == 1:
            return matches[0], 'Stored value, trailing F removed (matches siminfo)'
    if component == TELEPHONY_COMPONENT and len(iccids.get(account_id, ())) == 1:
        return next(iter(iccids[account_id])), 'siminfo subscription id'
    return '', ''


def _ms(value):
    """The stored milliseconds as an int, 0 when absent. A database ALEX rebuilt stores
    every value as text, so 0 arrives as '0'."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def decode_features(value):
    """Name the CallLog.Calls FEATURES bits set in a stored value. Bits AOSP does not define are
    listed as other bits; a value that is not a whole number of 0 or more is left blank."""
    if isinstance(value, bool):
        return ''
    try:
        number = int(value) if not isinstance(value, float) or value.is_integer() else None
    except (TypeError, ValueError):
        return ''
    if number is None or number < 0:
        return ''
    if number == 0:
        return 'None set'
    names = [name for bit, name in CALL_FEATURE_BITS if number & bit]
    other = number & ~sum(bit for bit, _ in CALL_FEATURE_BITS)
    if other:
        names.append(f'Other bits 0x{other:X}')
    return ', '.join(names)


def _utc(value):
    value = _ms(value)
    return datetime.datetime.fromtimestamp(value / 1000, datetime.timezone.utc) if value else ''


def _column(columns, name):
    """A queried column the calls table lacks is read as NULL, so the rows are kept."""
    return name if name in columns else 'NULL'


def _text(value):
    """A stored value as text; a NULL or missing column is blank, not 'None'."""
    return '' if value is None else str(value)


def _shown(columns, name):
    """The column, or a single space when it is NULL or missing."""
    return f"CASE WHEN {_column(columns, name)} is NULL THEN ' ' ELSE {_column(columns, name)} END"


def read_calls(context):
    """Every calls row with its resolved SIM ICCID and Android user, the files read and the siminfo files used."""
    files_found = [str(file_found) for file_found in unique_files(context)]
    iccids, siminfo_paths = read_siminfo(files_found)

    calls = []
    source_paths = []
    for file_found in files_found:
        if not file_found.endswith(('calllog.db', 'calls.db')):
            continue

        source_paths.append(file_found)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            cursor = db.cursor()
            columns = {row[1] for row in cursor.execute('PRAGMA table_info(calls)')}
            if not columns:
                logfunc(f'Call log: no calls table in {context.get_relative_path(file_found)}')
                continue

            column = functools.partial(_column, columns)
            shown = functools.partial(_shown, columns)
            call_type = column('type')
            # ALEX rebuilds calllog.db only; a vendor calls.db is a device database
            keep = alex_default_row_filter(file_found, 'calls') if file_found.endswith('calllog.db') else '1'
            cursor.execute(f'''
                SELECT
                {column('date')} as date,
                {shown('phone_account_address')} as phone_account_address,
                {column('number')} as number,
                CASE
                    WHEN {call_type} = 1 THEN  'Incoming'
                    WHEN {call_type} = 2 THEN  'Outgoing'
                    WHEN {call_type} = 3 THEN  'Missed'
                    WHEN {call_type} = 4 THEN  'Voicemail'
                    WHEN {call_type} = 5 THEN  'Rejected'
                    WHEN {call_type} = 6 THEN  'Blocked'
                    WHEN {call_type} = 7 THEN  'Answered Externally'
                    ELSE 'Unknown'
                END as types,
                {column('duration')} as duration,
                {shown('geocoded_location')} as geocoded_location,
                {column('countryiso')} as countryiso,
                {shown('_data')} as _data,
                {shown('mime_type')} as mime_type,
                {shown('transcription')} as transcription,
                {column('deleted')} as deleted,
                {call_type} as type,
                {column('subscription_id')} as subscription_id,
                {column('subscription_component_name')} as subscription_component_name,
                {column('logtype')} as logtype,
                {column('features')} as features
                FROM calls
                WHERE {keep}
            ''')
            rows = cursor.fetchall()
        except sqlite3.Error as error:
            logfunc(f'Call log: could not read {context.get_relative_path(file_found)}: {type(error).__name__}')
            continue
        finally:
            db.close()
        samsung = SAMSUNG_PROVIDER in file_found.replace('\\', '/')
        user = android_user(context.get_relative_path(file_found))
        for row in rows:
            if samsung and row[14] in MESSAGE_LOGTYPES:
                continue
            calls.append((row, resolve_iccid(row[12], row[13], iccids), user))

    if not any(iccid for _, (iccid, _), _ in calls):
        siminfo_paths = []
    return calls, source_paths, siminfo_paths


@artifact_processor
def get_calllog(context):
    calls, source_paths, siminfo_paths = read_calls(context)

    data_list = []
    for row, (iccid, _), user in calls:
        call_type = row[3]
        call_type_html = call_type + CALL_TYPE_ICONS.get(call_type, '')
        package = row[13].split('/')[0] if row[13] else ''
        data_list.append((_utc(row[0]), user, row[1], iccid, package, row[2], row[11], call_type_html,
                          row[15], decode_features(row[15]), _text(row[4]),
                          row[5], row[6], row[7], row[8], row[9], _text(row[10])))

    data_headers = (('Call Date', 'datetime'), 'Android User', 'Phone Account Address', 'SIM ICCID', 'Phone Account Package',
                    ('Partner', 'phonenumber'), 'Raw Call Type (as stored)', 'Type',
                    'Raw Call Features (as stored)', 'Call Features', 'Duration in Secs',
                    'Partner Location', 'Country ISO', 'Data', 'Mime Type', 'Transcription', 'Deleted')
    return data_headers, data_list, '\n'.join(source_paths + siminfo_paths)


@artifact_processor
def get_calllog_phone_accounts(context):
    calls, source_paths, siminfo_paths = read_calls(context)

    accounts = {}
    for row, (iccid, resolved_via), user in calls:
        account_id = row[12] if row[12] is not None else ''
        component = row[13] if row[13] is not None else ''
        account = accounts.setdefault((user, str(account_id), component),
                                      {'dates': [], 'count': 0, 'iccid': iccid, 'via': resolved_via,
                                       'stored': account_id})
        account['count'] += 1
        if _ms(row[0]):
            account['dates'].append(_ms(row[0]))

    data_list = []
    for (user, _, component), account in accounts.items():
        dates = account['dates']
        data_list.append((_utc(min(dates)) if dates else '', _utc(max(dates)) if dates else '', user, account['iccid'],
                          account['via'], account['stored'], component, account['count']))
    data_list.sort(key=lambda row: (row[0] == '', str(row[0])))

    data_headers = (('First Call', 'datetime'), ('Last Call', 'datetime'), 'Android User', 'SIM ICCID', 'ICCID Resolved Via',
                    'Phone Account ID (as stored)', 'Phone Account Component', 'Calls')
    return data_headers, data_list, '\n'.join(source_paths + siminfo_paths)
