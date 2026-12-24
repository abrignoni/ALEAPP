__artifacts_v2__ = {
    "get_sms_mms": {
        "name": "SMS Messages",
        "description": "SMS messages from mmssms.db (incl. LG extended types and Samsung spam_sms)",
        "author": "@ydkhatri",
        "creation_date": "2020-03-10",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "date_sent need not be when a text was sent. In the AOSP Messaging app a received text gets the service-centre time carried in the message (https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/sms/MmsUtils.java#1035 and https://android.googlesource.com/platform/frameworks/base/+/1cdfff555f4a21f71ccc978290e2e212e2f8b168/telephony/java/com/android/internal/telephony/SmsMessageBase.java#214), and a sent text gets this phone's clock when a delivery report "
                 "arrives "
                 "(https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/datamodel/action/ProcessDeliveryReportAction.java#66). "
                 "It is blank for a stored 0. Google Messages and the messaging apps of phone makers were not "
                 "read. On pixel7a_a14 and galaxys10_a10 all 1,049 received texts hold a whole-second time there. The 14 sent ones, all on galaxys10_a10, hold 0 and none has a delivery status, so the delivery report case was not seen. "
                 "SMS date values are in milliseconds and MMS pdu.date values are in seconds; "
                 "the provider's own union query multiplies pdu.date by 1000 to line the two up. "
                 "Reference: AOSP, 'MmsSmsProvider.java, getConversations and "
                 "buildConversationQuery', "
                 "https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/MmsSmsProvider.java. "
                 "The LG extended sms.type values 7, 8 and 19 are labelled Blocked Number, "
                 "Scheduled Send and Broadcast Alert; that mapping is not vendor-documented and "
                 "no source for it is cited, so the labels are unverified. Any other value is "
                 "reported as stored."
                 " Read and Seen are sms.read and sms.seen as stored; AOSP types both as INTEGER (boolean). Seen is blank for a table without a seen column. AOSP defines read as 'Has the message been read?' and seen as 'Has the message been seen by the user? The \"seen\" flag determines whether we need to show a notification.' Reference: AOSP, 'Telephony.TextBasedSmsColumns READ and SEEN', https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#191. Tested with known data on emu_a15_messages_seen_known_20261206 (Android 15 emulator, Google Messages versionCode 242498063 as the SMS app, three texts sent to it, each step done with power key, swipe and tap input sent over adb): Seen was already 1 on the first text a minute after it arrived, with the screen off and nothing touched, and was 1 on all three at the end, so Seen 1 does not show that a person looked at the message or its notification. Read stayed 0 when the screen was woken to the lock screen, when the notification shade was opened and when the notification was swiped away. It became 1 only on the text whose notification was tapped, which opened its conversation. Other SMS apps, Android versions and real phones were not tested. On russell_a14 Seen held 1 on all 139 rows, 24 of them received with Read 0. Seen is shown so an examiner who finds seen = 1 in mmssms.db can see beside it that it is notification bookkeeping, and a Seen of 0, by the AOSP definition, marks a message still flagged as needing a notification."
                 " A mmssms.db that ALEX (Android Logical Extractor) rebuilt from content provider queries, recognised by user_version 0 and sms._id declared TEXT, is read with the same queries as a device copy, except that rows with _id 0 are left out of sms and their number is written to the log. ALEX from v0.6 to commit 9ef34bf0 (prosch88/ALEX, 2026-11-21) writes such a row, filled with its default values, when the provider returned no rows: the parser returns one empty row for the 'No result found.' text (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4406) and insert_data fills it with the defaults (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4926); commit 8f27e7a (2026-11-25) stopped that (https://github.com/prosch88/ALEX/blob/8f27e7aca2d8b0a6acd1c7918cfe4582963dead2/alex.py#L4932). ALEX from v0.6 to 8f27e7a also writes one when a text value held 'Row: <number>': that value is cut there and the columns after it go to the _id 0 row (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4392). From v0.6 to 8f27e7a its parsing of the query output can also trim text and store an empty value as NULL (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4401-L4402). From v0.6 to ed3d41eb it stores the text NULL as NULL (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4357). At ed3d41eb, when the query output has two or more rows, it cuts a text value at ', <column name>=' if that column is in every row, and moves the rest into that column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4331-L4357); with a single row it cuts at any ', <word>=', except that for sms and mms it checks the word against its bundled schema after a free-text column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4336-L4355). The NULL and the ', <column name>=' cases were reproduced on emu_a15_alex_prfs_nullcut_20261125. At ed3d41eb a value holding a line break followed by 'Row: <number> <column name>=' breaks the split of every row in that query's output (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4326): on emu_a15_alex_prfs_rowsplit_20261125 all 9 messages lost their body and their _id held row text, and one extra _id 0 row was written. Rows of a rebuilt table whose _id is not a whole number are therefore also left out, with a log line. A broken split that leaves _id a whole number is not detected; the raw query text, where the backup keeps it, is under extra/content_provider/. From v0.6 to ed3d41eb ALEX declares every column TEXT (https://github.com/prosch88/ALEX/blob/07ef1c1790152283d3fb83dcf52e2f87f91ed01b/alex.py#L3975, https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4877); on the known data backups every stored value is text or NULL. The rebuilt database is a new file written by ALEX, so it carries no free pages or write-ahead log from the device database. A time stored as the text 0 is shown blank, as a stored 0 is. On the known data emu_a15_alex_prfs_empty_20261125 and emu_a15_alex_prfs_sms_20261125 (ALEX backups of an Android 15 emulator, ALEAPP #2076) this left out one sms row each time: a default row on the empty emulator, and on the second backup the _id 0 row made from a message body that held 'Row: <number>'. It reported 0 rows and 6 rows for the 6 synthetic messages, where the version before this change reported 1 and 7. ALEX had cut or trimmed 3 of the 6 bodies and stored 1 empty body as NULL."
                 " On emu_a15_alex_prfs_fixed_20261125 (ALEX at ed3d41eb, the same emulator and messages) ALEX wrote no _id 0 row and stored the 6 synthetic message bodies as inserted, nothing was left out, and this artifact reported 6 rows, the 6 synthetic messages with their bodies as inserted."
                 " On emu_a15_alex_prfs_rowsplit_20261125 this artifact left out 9 sms rows whose _id was not a whole number and 1 with _id 0, and reported none; the version before this change reported the 9 with Date, Address and Body empty and row text in MSG ID and Read. On emu_a15_alex_prfs_nullcut_20261125 it reported the 8 messages. One has Body empty because ALEX stored NULL for a body that was the four letters NULL. One has its Body cut at ', read=' with the rest shown in Read. Both are shown as ALEX stored them."
                 " From Local User is Yes for the Type values Sent, Draft, Outbox, Failed and Queued, No for Received and blank for any other value. Local User means this phone's side of the conversation, not an identified person. AOSP counts sent, outbox, failed and queued as outgoing (https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#585). It leaves drafts out of that list; Draft is Yes here because AOSP describes that box as the drafts in the SMS app (https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#716). AOSP defines address as the address of the other party for every type (https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#174), so on a Yes row Address is the recipient by that definition. In LAVA's conversation view (LAVA main f1bd8c8, 2026-12-24) every message whose From Local User is not Yes is shown under its Address, including the ones left blank. On falken_a326u_a13, adams_ss135dl_a13, sharon_a14 and hc_pixel8pro_a17 only Received, Sent and Failed rows were present. The Draft, Outbox, Queued and blank cases were run on a made-up database only.",
        "paths": ('*/com.android.providers.telephony/databases/mmssms*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.providers.telephony | 25 rows",
            "galaxys10_a10": "Android 10 | com.android.providers.telephony | 32 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.providers.telephony | 62 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.providers.telephony | 87 rows",
            "pixel7a_a14": "Android 14 | com.android.providers.telephony | 1031 rows",
            "samsunga53_a14": "Android 14 | com.android.providers.telephony | 41 rows",
            "samsungs20_a13": "Android 13 | com.android.providers.telephony | 35 rows",
            "sharon_a14": "Android 14 | com.android.providers.telephony | 308 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.providers.telephony | 12 rows",
            "userb2_a13": "Android 13 | com.android.providers.telephony | 19 rows",
            "adams_ss135dl_a13": "Android 13 | com.android.providers.telephony | 51 rows",
            "cookbook_a11": "Android 11 | com.android.providers.telephony | 59 rows",
            "falken_a326u_a13": "Android 13 | com.android.providers.telephony | 16 rows",
            "hc_pixel8pro_a17": "Android 17 | com.android.providers.telephony | 68 rows",
            "pixel3_a11": "Android 11 | com.android.providers.telephony | 27 rows",
            "pixel3_a12": "Android 12 | com.android.providers.telephony | 32 rows",
            "russell_a14": "Android 14 | com.android.providers.telephony | 139 rows",
            "s20fe_a13": "Android 13 | com.android.providers.telephony | 0 rows",
            "sharon_a13": "Android 13 | com.android.providers.telephony | 107 rows",
            "emu_a15_oss_v1": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v2": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v3": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v4": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v5": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v6": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_alex_prfs_empty_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_sms_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 6 rows",
            "emu_a15_alex_prfs_fixed_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 6 rows",
            "emu_a15_alex_prfs_rowsplit_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_nullcut_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 8 rows",
            "emu_a15_messages_seen_known_20261206": "Android 15 | com.android.providers.telephony, Google Messages vc 242498063 as SMS app (known data) | 3 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread ID",
                "textColumn": "Body",
                "directionColumn": "From Local User",
                "directionSentValue": "Yes",
                "timeColumn": "Date",
                "senderColumn": "Address",
                "sentMessageStaticLabel": "Local User",
                "extraColumns": ["Type"]
            }
        },
    },
    "get_sms_mms_mms": {
        "name": "MMS Messages",
        "description": "MMS messages and attachments from mmssms.db",
        "author": "@ydkhatri",
        "creation_date": "2020-03-10",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "date_sent is pdu.date_sent, read as Unix seconds and shown in UTC. What sets it is "
                 "not established. "
                 "SMS date values are in milliseconds and MMS pdu.date values are in seconds; "
                 "the provider's own union query multiplies pdu.date by 1000 to line the two up. "
                 "Reference: AOSP, 'MmsSmsProvider.java, getConversations and "
                 "buildConversationQuery', "
                 "https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/MmsSmsProvider.java. "
                 "Attachment files are matched to part rows on the recorded _data path (storage "
                 "class, Android user, package and file name), never on the file name alone; a "
                 "part whose file is not in the extraction shows its stored path in Body. "
                 "Reference: AOSP, 'Telephony.BaseMmsColumns MESSAGE_BOX constants (ALL=0, "
                 "INBOX=1, SENT=2, DRAFTS=3, OUTBOX=4, FAILED=5)', "
                 "https://developer.android.com/reference/android/provider/Telephony.BaseMmsColumns"
                 " A mmssms.db that ALEX (Android Logical Extractor) rebuilt from content provider queries, recognised by user_version 0 and sms._id declared TEXT, is read with the same queries as a device copy, except that rows with _id 0 are left out of pdu and their number is written to the log. ALEX from v0.6 to commit 9ef34bf0 (prosch88/ALEX, 2026-11-21) writes such a row, filled with its default values, when the provider returned no rows: the parser returns one empty row for the 'No result found.' text (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4406) and insert_data fills it with the defaults (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4926); commit 8f27e7a (2026-11-25) stopped that (https://github.com/prosch88/ALEX/blob/8f27e7aca2d8b0a6acd1c7918cfe4582963dead2/alex.py#L4932). ALEX from v0.6 to 8f27e7a also writes one when a text value held 'Row: <number>': that value is cut there and the columns after it go to the _id 0 row (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4392). From v0.6 to 8f27e7a its parsing of the query output can also trim text and store an empty value as NULL (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4401-L4402). From v0.6 to ed3d41eb it stores the text NULL as NULL (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4357). At ed3d41eb, when the query output has two or more rows, it cuts a text value at ', <column name>=' if that column is in every row, and moves the rest into that column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4331-L4357); with a single row it cuts at any ', <word>=', except that for sms and mms it checks the word against its bundled schema after a free-text column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4336-L4355). The NULL and the ', <column name>=' cases were reproduced on emu_a15_alex_prfs_nullcut_20261125. At ed3d41eb a value holding a line break followed by 'Row: <number> <column name>=' breaks the split of every row in that query's output (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4326): on emu_a15_alex_prfs_rowsplit_20261125 all 9 messages lost their body and their _id held row text, and one extra _id 0 row was written. Rows of a rebuilt table whose _id is not a whole number are therefore also left out, with a log line. A broken split that leaves _id a whole number is not detected; the raw query text, where the backup keeps it, is under extra/content_provider/. From v0.6 to ed3d41eb ALEX declares every column TEXT (https://github.com/prosch88/ALEX/blob/07ef1c1790152283d3fb83dcf52e2f87f91ed01b/alex.py#L3975, https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4877); on the known data backups every stored value is text or NULL. The rebuilt database is a new file written by ALEX, so it carries no free pages or write-ahead log from the device database. A time stored as the text 0 is shown blank, as a stored 0 is. No real MMS row from an ALEX rebuild was available to test this. Direction reads msg_box as a number, so a msg_box stored as text decodes the same way; that was tested on a synthetic database only. On the known data emu_a15_alex_prfs_empty_20261125 and emu_a15_alex_prfs_sms_20261125 (ALEX backups of an Android 15 emulator, ALEAPP #2076) this left out one default pdu row each time, so no rows were reported, where the version before this change reported 1 dated 1970-01-01."
                 " On emu_a15_alex_prfs_fixed_20261125 (ALEX at ed3d41eb, the same emulator and messages) ALEX wrote no _id 0 row and stored the 6 synthetic message bodies as inserted, nothing was left out, and this artifact reported 0 rows."
                 " From Local User is Yes for the Direction values Sent, Draft, Outbox and Failed, No for Received and blank for any other value. Local User means this phone's side of the conversation, not an identified person. The AOSP Messaging app takes every MMS outside the inbox as outgoing (https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/datamodel/action/SyncMessageBatch.java#236). That app's import selects the inbox, outbox, sent and failed boxes and leaves drafts out (https://android.googlesource.com/platform/packages/apps/Messaging/+/de315b762312dd1a5d2bbd16e62ef2bd123f61e5/src/com/android/messaging/sms/MmsUtils.java#170); Draft is Yes here because AOSP describes that box as the MMS app's drafts folder (https://android.googlesource.com/platform/frameworks/base/+/ae7c8db0495fc8f83ed91aba9c610a3f7fb03e67/core/java/android/provider/Telephony.java#2409). In LAVA's conversation view (LAVA main f1bd8c8, 2026-12-24) every message whose From Local User is not Yes is shown under its From Address, including the ones left blank. On falken_a326u_a13, adams_ss135dl_a13, sharon_a14 and hc_pixel8pro_a17 only Received, Sent and Failed rows were present. The Draft, Outbox and blank cases were run on a made-up database only.",
        "paths": ('*/com.android.providers.telephony/databases/mmssms*',
                  '*/com.android.providers.telephony/app_parts/*',
                  '*/com.android.providers.telephony/parts/*'),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.providers.telephony | 67 rows",
            "galaxys10_a10": "Android 10 | com.android.providers.telephony | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.providers.telephony | 17 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.providers.telephony | 219 rows",
            "pixel7a_a14": "Android 14 | com.android.providers.telephony | 91 rows",
            "samsunga53_a14": "Android 14 | com.android.providers.telephony | 4 rows",
            "samsungs20_a13": "Android 13 | com.android.providers.telephony | 6 rows",
            "sharon_a14": "Android 14 | com.android.providers.telephony | 20 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.providers.telephony | 6 rows",
            "userb2_a13": "Android 13 | com.android.providers.telephony | 2 rows",
            "adams_ss135dl_a13": "Android 13 | com.android.providers.telephony | 47 rows",
            "cookbook_a11": "Android 11 | com.android.providers.telephony | 14 rows",
            "falken_a326u_a13": "Android 13 | com.android.providers.telephony | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.android.providers.telephony | 24 rows",
            "pixel3_a11": "Android 11 | com.android.providers.telephony | 2 rows",
            "pixel3_a12": "Android 12 | com.android.providers.telephony | 4 rows",
            "russell_a14": "Android 14 | com.android.providers.telephony | 65 rows",
            "s20fe_a13": "Android 13 | com.android.providers.telephony | 0 rows",
            "sharon_a13": "Android 13 | com.android.providers.telephony | 2 rows",
            "emu_a15_oss_v1": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v2": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v3": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v4": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v5": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v6": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_alex_prfs_empty_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_sms_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_fixed_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_rowsplit_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_nullcut_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread ID",
                "textColumn": "Body",
                "directionColumn": "From Local User",
                "directionSentValue": "Yes",
                "timeColumn": "Date",
                "senderColumn": "From Address",
                "sentMessageStaticLabel": "Local User",
                "mediaColumn": "Media",
                "extraColumns": ["Direction"]
            }
        },
    },
    "get_sms_mms_combined": {
        "name": "SMS and MMS Messages",
        "description": "SMS and MMS messages from mmssms.db in one table, with a Message Type column stating which each row is. Complements the separate SMS Messages and MMS Messages artifacts rather than replacing them.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Messaging",
        "notes": "date_sent need not be when a message was sent: for SMS rows see the SMS Messages notes, and for MMS rows what sets it is not established. "
                 "The rows of the SMS Messages and MMS Messages artifacts in one table, sorted by Date, so a thread that carries both transports reads in one place. Both tables key on the same thread_id and the provider itself tells the two apart in its unified queries with a transport_type discriminator column. Reference: AOSP, 'Telephony.MmsSms.TYPE_DISCRIMINATOR_COLUMN', https://developer.android.com/reference/android/provider/Telephony.MmsSms#TYPE_DISCRIMINATOR_COLUMN. Message Type is SMS or MMS, and Source Table names the table each row was read from (sms, spam_sms or pdu); both are uniform on an image holding only one transport. Address is sms.address for SMS rows (the other party, per Telephony.TextBasedSmsColumns.ADDRESS) and the From (PduHeaders.FROM, 0x89) addr entry for MMS rows. To Address, Cc and Bcc are filled for MMS rows only; Contact ID, Service Center and Error Code are filled for SMS rows only. MMS rows are one per non-SMIL part, so a multi-part MMS repeats its MSG ID, and MSG ID is sms._id or pdu._id, unique only together with Message Type. Media renders the part file when it is in the extraction, matched on the part's recorded _data path (storage class, Android user, package and file name) rather than on the file name alone, and is blank for SMS rows, for text parts, and for parts whose file is not in the image (the part's stored path is then shown in Body). Direction maps sms.type and pdu.msg_box through the same words from the AOSP constants (Received, Sent, Draft, Outbox, Failed; Queued exists for SMS only), with the LG extended sms.type values handled as in the SMS Messages artifact. A pdu.msg_box of 0 is shown as 'All messages' and any other msg_box value is shown as stored. References: AOSP, 'Telephony.TextBasedSmsColumns MESSAGE_TYPE constants', https://developer.android.com/reference/android/provider/Telephony.TextBasedSmsColumns; AOSP, 'Telephony.BaseMmsColumns MESSAGE_BOX constants', https://developer.android.com/reference/android/provider/Telephony.BaseMmsColumns. SMS date values are in milliseconds and MMS pdu.date values are in seconds; the provider's own union query multiplies pdu.date by 1000 to line the two up. Reference: AOSP, 'MmsSmsProvider.java, getConversations and buildConversationQuery', https://android.googlesource.com/platform/packages/providers/TelephonyProvider/+/bca387f553a4493c88e24455172225fd1049c91f/src/com/android/providers/telephony/MmsSmsProvider.java."
                 " Read is sms.read or pdu.read as stored. Seen is sms.seen as stored and is filled for SMS rows only: pdu.seen is not read, because no MMS was part of the known-data test. What the SMS Messages notes say about Read and Seen applies to the SMS rows here."
                 " A mmssms.db that ALEX (Android Logical Extractor) rebuilt from content provider queries, recognised by user_version 0 and sms._id declared TEXT, is read with the same queries as a device copy, except that rows with _id 0 are left out of sms and pdu and their number is written to the log. ALEX from v0.6 to commit 9ef34bf0 (prosch88/ALEX, 2026-11-21) writes such a row, filled with its default values, when the provider returned no rows: the parser returns one empty row for the 'No result found.' text (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4406) and insert_data fills it with the defaults (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4926); commit 8f27e7a (2026-11-25) stopped that (https://github.com/prosch88/ALEX/blob/8f27e7aca2d8b0a6acd1c7918cfe4582963dead2/alex.py#L4932). ALEX from v0.6 to 8f27e7a also writes one when a text value held 'Row: <number>': that value is cut there and the columns after it go to the _id 0 row (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4392). From v0.6 to 8f27e7a its parsing of the query output can also trim text and store an empty value as NULL (https://github.com/prosch88/ALEX/blob/9ef34bf02c7f7ff29e1ad1a1db3c7b2ac6e3f048/alex.py#L4401-L4402). From v0.6 to ed3d41eb it stores the text NULL as NULL (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4357). At ed3d41eb, when the query output has two or more rows, it cuts a text value at ', <column name>=' if that column is in every row, and moves the rest into that column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4331-L4357); with a single row it cuts at any ', <word>=', except that for sms and mms it checks the word against its bundled schema after a free-text column (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4336-L4355). The NULL and the ', <column name>=' cases were reproduced on emu_a15_alex_prfs_nullcut_20261125. At ed3d41eb a value holding a line break followed by 'Row: <number> <column name>=' breaks the split of every row in that query's output (https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4326): on emu_a15_alex_prfs_rowsplit_20261125 all 9 messages lost their body and their _id held row text, and one extra _id 0 row was written. Rows of a rebuilt table whose _id is not a whole number are therefore also left out, with a log line. A broken split that leaves _id a whole number is not detected; the raw query text, where the backup keeps it, is under extra/content_provider/. From v0.6 to ed3d41eb ALEX declares every column TEXT (https://github.com/prosch88/ALEX/blob/07ef1c1790152283d3fb83dcf52e2f87f91ed01b/alex.py#L3975, https://github.com/prosch88/ALEX/blob/ed3d41ebea64f73f86f4568f29ff6cf5a1a10cf1/alex.py#L4877); on the known data backups every stored value is text or NULL. The rebuilt database is a new file written by ALEX, so it carries no free pages or write-ahead log from the device database. A time stored as the text 0 is shown blank, as a stored 0 is. No real MMS row from an ALEX rebuild was available to test this. Direction reads msg_box as a number, so a msg_box stored as text decodes the same way; that was tested on a synthetic database only. On the known data emu_a15_alex_prfs_empty_20261125 and emu_a15_alex_prfs_sms_20261125 (ALEX backups of an Android 15 emulator, ALEAPP #2076) this gave 0 rows and 6 rows, where the version before this change reported 2 and 8."
                 " On emu_a15_alex_prfs_fixed_20261125 (ALEX at ed3d41eb, the same emulator and messages) ALEX wrote no _id 0 row and stored the 6 synthetic message bodies as inserted, nothing was left out, and this artifact reported 6 rows, the 6 synthetic messages with their bodies as inserted."
                 " On emu_a15_alex_prfs_rowsplit_20261125 this artifact reported none, after the sms rows were left out as in SMS Messages; on emu_a15_alex_prfs_nullcut_20261125 it reported the 8 messages."
                 " From Local User is worked out from Direction as the SMS Messages and MMS Messages notes describe, and is blank where Direction is not one of the values they list.",
        "paths": ('*/com.android.providers.telephony/databases/mmssms*',
                  '*/com.android.providers.telephony/app_parts/*',
                  '*/com.android.providers.telephony/parts/*'),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.providers.telephony | 92 rows",
            "galaxys10_a10": "Android 10 | com.android.providers.telephony | 32 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.providers.telephony | 79 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.providers.telephony | 306 rows",
            "pixel7a_a14": "Android 14 | com.android.providers.telephony | 1122 rows",
            "samsunga53_a14": "Android 14 | com.android.providers.telephony | 45 rows",
            "samsungs20_a13": "Android 13 | com.android.providers.telephony | 41 rows",
            "sharon_a14": "Android 14 | com.android.providers.telephony | 328 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.providers.telephony | 18 rows",
            "userb2_a13": "Android 13 | com.android.providers.telephony | 21 rows",
            "adams_ss135dl_a13": "Android 13 | com.android.providers.telephony | 98 rows",
            "cookbook_a11": "Android 11 | com.android.providers.telephony | 73 rows",
            "falken_a326u_a13": "Android 13 | com.android.providers.telephony | 16 rows",
            "hc_pixel8pro_a17": "Android 17 | com.android.providers.telephony | 92 rows",
            "pixel3_a11": "Android 11 | com.android.providers.telephony | 29 rows",
            "pixel3_a12": "Android 12 | com.android.providers.telephony | 36 rows",
            "russell_a14": "Android 14 | com.android.providers.telephony | 204 rows",
            "s20fe_a13": "Android 13 | com.android.providers.telephony | 0 rows",
            "sharon_a13": "Android 13 | com.android.providers.telephony | 109 rows",
            "emu_a15_oss_v1": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v2": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v3": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v4": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v5": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_oss_v6": "Android 15 | com.android.providers.telephony | 0 rows",
            "emu_a15_alex_prfs_empty_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_sms_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 6 rows",
            "emu_a15_alex_prfs_fixed_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 6 rows",
            "emu_a15_alex_prfs_rowsplit_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 0 rows",
            "emu_a15_alex_prfs_nullcut_20261125": "Android 15 | ALEX PRFS backup of an emulator (known data) | 8 rows",
            "emu_a15_messages_seen_known_20261206": "Android 15 | com.android.providers.telephony, Google Messages vc 242498063 as SMS app (known data) | 3 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread ID",
                "textColumn": "Body",
                "directionColumn": "From Local User",
                "directionSentValue": "Yes",
                "timeColumn": "Date",
                "senderColumn": "Address",
                "sentMessageStaticLabel": "Local User",
                "mediaColumn": "Media",
                "extraColumns": ["Direction", "Message Type"]
            }
        },
    },
    "get_sms_mms_attachments": {
        "name": "MMS Attachments",
        "description": "Telephony-provider part-file associations, known-layout unreferenced files and unresolved-layout file candidates from app_parts and parts.",
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-09-02",
        "last_update_date": "2026-10-12",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per part row that records a file path (part._data), joined to its pdu "
                 "row for Date, Direction and From Address, plus known-layout files not matched by a "
                 "returned part row and unresolved-layout file candidates. Association keys are indexed when "
                 "their path in the extraction sits under data/data, data/user/<n>, "
                 "data/user_de/<n>, the data_mirror/data_ce and data_mirror/data_de equivalents, or "
                 "userdata/data, userdata/user/<n> and userdata/user_de/<n>; "
                 "files in other layouts are appended as file candidates with unresolved storage identity, "
                 "without an asserted message association. Distinct evidence paths remain distinct "
                 "even if they share bytes or physical storage; repeated identical staged paths are "
                 "listed once. Candidate previews export the file itself. Status says which case a row "
                 "is: 'Referenced by message', 'Referenced by a part row with no message row' "
                 "(the part's mid names a pdu row that is not in the table, so Date, Direction, "
                 "MSG ID and Thread ID are blank), 'Referenced, file not in extraction', "
                 "'Referenced, no file at the recorded path, same-named file candidate in an "
                 "unresolved layout' (no file was found at the recorded path while a file with the "
                 "same folder and file name is listed as an unresolved-layout candidate; the two are "
                 "not associated here), 'Not "
                 "referenced by any part row', or 'File candidate, storage identity unresolved' "
                 "(a file in a layout not listed above). Files are matched to part rows on the recorded "
                 "_data path (storage class, Android user, package and file name); an unknown stored "
                 "layout already permits a unique app_parts/parts filename-tail fallback. No new "
                 "association is inferred for unresolved inventory candidates. Content Type is part.ct as stored and Detected Type is sniffed "
                 "independently from the file's own bytes; an ISO base media file (MP4, M4A, 3GP, "
                 "HEIC, AVIF) is reported by its ftyp brand, because the container does not say "
                 "whether its tracks are audio or video. On the 25 sample_data images 130 files on "
                 "13 images had both: 115 were equal and the other 15 were ISO base media files "
                 "reported by brand. Media is blank for "
                 "zero-byte files and for files not in the extraction; Size is the file's length "
                 "in bytes. On 18 of the 25 sample_data images the database held one part row with "
                 "no message row pointing at a zero-byte file, and three images carried one, five "
                 "and nine unreferenced files of real size (JPEG, PNG, GIF and HEIC-brand files). "
                 "Date, Direction and From Address are blank on rows with no message row, so on "
                 "an image with few referenced attachments the table can lead with blanks. Why a "
                 "file is on disk without a part row is not recorded in the database and is not "
                 "asserted here. Reference: AOSP, 'Telephony.Mms.Part' (_DATA, CONTENT_TYPE, "
                 "MSG_ID), "
                 "https://developer.android.com/reference/android/provider/Telephony.Mms.Part",
        "paths": ('*/com.android.providers.telephony/databases/mmssms*',
                  '*/com.android.providers.telephony/app_parts/*',
                  '*/com.android.providers.telephony/parts/*'),
        "output_types": "standard",
        "artifact_icon": "paperclip",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.providers.telephony | 11 rows",
            "galaxys10_a10": "Android 10 | com.android.providers.telephony | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.providers.telephony | 3 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.providers.telephony | 45 rows",
            "pixel7a_a14": "Android 14 | com.android.providers.telephony | 29 rows",
            "samsunga53_a14": "Android 14 | com.android.providers.telephony | 3 rows",
            "samsungs20_a13": "Android 13 | com.android.providers.telephony | 2 rows",
            "sharon_a14": "Android 14 | com.android.providers.telephony | 17 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.providers.telephony | 3 rows",
            "userb2_a13": "Android 13 | com.android.providers.telephony | 2 rows",
            "adams_ss135dl_a13": "Android 13 | com.android.providers.telephony | 5 rows",
            "cookbook_a11": "Android 11 | com.android.providers.telephony | 19 rows",
            "falken_a326u_a13": "Android 13 | com.android.providers.telephony | 1 rows",
            "hc_pixel8pro_a17": "Android 17 | com.android.providers.telephony | 4 rows",
            "pixel3_a11": "Android 11 | com.android.providers.telephony | 4 rows",
            "pixel3_a12": "Android 12 | com.android.providers.telephony | 4 rows",
            "russell_a14": "Android 14 | com.android.providers.telephony | 21 rows",
            "s20fe_a13": "Android 13 | com.android.providers.telephony | 0 rows",
            "sharon_a13": "Android 13 | com.android.providers.telephony | 1 rows",
            "emu_a15_oss_v1": "Android 15 | com.android.providers.telephony | 2 rows",
            "emu_a15_oss_v2": "Android 15 | com.android.providers.telephony | 2 rows",
            "emu_a15_oss_v3": "Android 15 | com.android.providers.telephony | 2 rows",
            "emu_a15_oss_v4": "Android 15 | com.android.providers.telephony | 2 rows",
            "emu_a15_oss_v5": "Android 15 | com.android.providers.telephony | 2 rows",
            "emu_a15_oss_v6": "Android 15 | com.android.providers.telephony | 2 rows",
        },
    }
}

import datetime
import os
import sqlite3

from scripts.ilapfuncs import (artifact_processor, open_sqlite_db_readonly, does_table_exist_in_db,
                               does_column_exist_in_db, check_in_media, alex_default_row_filter)
from scripts.artifacts.storagePathViews import canonical_path, unique_files
from scripts.filetype import guess_mime

_SMS_QUERY = '''
    SELECT _id as msg_id, thread_id, address, person, date, date_sent, read, {seen} as seen,
        CASE WHEN type=1 THEN 'Received' WHEN type=2 THEN 'Sent' WHEN type=3 THEN 'Draft'
             WHEN type=4 THEN 'Outbox' WHEN type=5 THEN 'Failed' WHEN type=6 THEN 'Queued'
             {extendedType} ELSE type END as type,
        body, service_center, error_code
    FROM {smsTableName}
    WHERE {keep}
    ORDER BY date
'''

_LG_EXTENDED_TYPES = '''
    WHEN type=7 THEN 'Blocked Number' WHEN type=8 THEN 'Scheduled Send'
    WHEN type=19 THEN 'Broadcast Alert'
'''

_MMS_QUERY = '''
    SELECT pdu._id as mms_id, thread_id, pdu.date as date, pdu.date_sent as date_sent, read, pdu.msg_box as msg_box,
        (SELECT address FROM addr WHERE pdu._id=addr.msg_id and addr.type=0x89) as "FROM",
        (SELECT address FROM addr WHERE pdu._id=addr.msg_id and addr.type=0x97) as "TO",
        (SELECT address FROM addr WHERE pdu._id=addr.msg_id and addr.type=0x82) as "CC",
        (SELECT address FROM addr WHERE pdu._id=addr.msg_id and addr.type=0x81) as "BCC",
        part._id as part_id, seq, ct, cl, _data, text
    FROM pdu LEFT JOIN part ON part.mid=pdu._id
    WHERE {keep}
    ORDER BY pdu._id, date, part_id
'''


_PARTS_QUERY = '''
    SELECT part._id as part_id, part.ct, part._data, pdu._id as mms_id, pdu.thread_id, pdu.date as date,
        pdu.msg_box as msg_box,
        (SELECT address FROM addr WHERE pdu._id=addr.msg_id and addr.type=0x89) as "FROM"
    FROM part LEFT JOIN pdu ON pdu._id=part.mid
    WHERE part._data IS NOT NULL
    ORDER BY part._id
'''

_STATUS_LINKED = 'Referenced by message'
_STATUS_NO_PDU = 'Referenced by a part row with no message row'
_STATUS_MISSING = 'Referenced, file not in extraction'
_STATUS_ORPHAN = 'Not referenced by any part row'
_STATUS_MISSING_CANDIDATE = ('Referenced, no file at the recorded path, same-named file '
                             'candidate in an unresolved layout')


# Telephony.Mms msg_box values; wording mirrors the SMS type CASE
_MMS_BOX_DIRECTION = {0: 'All messages', 1: 'Received', 2: 'Sent', 3: 'Draft', 4: 'Outbox', 5: 'Failed'}

def _mms_direction(msg_box):
    """The msg_box word; a database ALEX rebuilt stores msg_box as text."""
    try:
        return _MMS_BOX_DIRECTION.get(int(msg_box), msg_box)
    except (TypeError, ValueError):
        return msg_box


_LOCAL_USER_BOXES = ('Sent', 'Draft', 'Outbox', 'Failed', 'Queued')


def _from_local_user(box):
    """Yes for the boxes holding the local user's own messages, No for the inbox, else blank.

    LAVA's conversation view takes one value as the sent one, so the boxes are folded here.
    """
    if box in _LOCAL_USER_BOXES:
        return 'Yes'
    return 'No' if box == 'Received' else ''


# rows with no Date sort after every dated row in the combined table
_UNDATED = datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)


def _ms_to_utc(value):
    # int() first: a database ALEX rebuilt stores every value as text, so 0 arrives as '0'
    try:
        number = int(value)
        return datetime.datetime.fromtimestamp(number / 1000, datetime.timezone.utc) if number else ''
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _sec_to_utc(value):
    try:
        number = int(value)
        return datetime.datetime.fromtimestamp(number, datetime.timezone.utc) if number else ''
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _rows(source_path, sql):
    db = open_sqlite_db_readonly(source_path)
    db.row_factory = sqlite3.Row
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except sqlite3.Error:
        rows = []
    db.close()
    return rows


def _seen_column(source_path, table):
    """seen, or NULL for a table that lacks it, so the table still returns its rows."""
    return 'seen' if does_column_exist_in_db(source_path, table, 'seen') else 'NULL'


def _sms_tables(source_path):
    """(table, extended CASE text) pairs to read from one mmssms.db."""
    extended = _LG_EXTENDED_TYPES if does_column_exist_in_db(source_path, 'sms', 'lgeSiid') else ''
    tables = [('sms', extended)]
    if does_table_exist_in_db(source_path, 'spam_sms'):
        tables.append(('spam_sms', ''))
    return tables


def _storage_key(relative_path):
    """The storage class, Android user and in-package path of a file, or None.

    Every spelling of one file (data/user_de/0/..., data_mirror/data_de/null/0/...) and
    the absolute path the provider records in part._data all reduce to the same key.
    """
    key, _rank = canonical_path(relative_path)
    if '\x00' not in key:
        return None
    return key.split('\x00', 1)[1]


def _part_files(context, files_found):
    """Index the attachment files the seeker found by recorded identity.

    Returns (by_key, by_tail): by_key maps the storage key of each file under app_parts
    or parts to its staged path; by_tail maps 'app_parts/<name>' to the staged path only
    where exactly one file carries that tail, and to None where the tail is ambiguous.
    """
    by_key = {}
    by_tail = {}
    for file_found in files_found:
        file_found = str(file_found)
        posix = file_found.replace('\\', '/')
        parent = posix.rsplit('/', 2)
        if len(parent) < 3 or parent[-2] not in ('app_parts', 'parts') or os.path.isdir(file_found):
            continue
        key = _storage_key(context.get_relative_path(file_found))
        if key is not None:
            by_key.setdefault(key, file_found)
        tail = f'{parent[-2]}/{parent[-1]}'
        by_tail[tail] = None if tail in by_tail else file_found
    return by_key, by_tail


def _unresolved_part_files(context, files_found, referenced):
    """Selected file origins outside known storage layouts, without inferred ownership."""
    normalized = lambda path: os.path.normpath(str(path)).replace('\\', '/')
    seen = {normalized(path) for path in referenced}
    candidates = sorted((str(path) for path in files_found),
                        key=lambda path: (context.get_relative_path(path), normalized(path)))
    result = []
    for path in candidates:
        physical = normalized(path)
        parent = physical.rsplit('/', 2)
        if physical in seen or len(parent) < 3 or parent[-2] not in ('app_parts', 'parts'):
            continue
        if os.path.isdir(path) or _storage_key(context.get_relative_path(path)) is not None:
            continue
        seen.add(physical)
        result.append(path)
    return result


def _unresolved_tails(context, files_found):
    """The 'app_parts/<name>' and 'parts/<name>' tails of files outside known layouts."""
    tails = set()
    for file_found in files_found:
        file_found = str(file_found)
        parent = file_found.replace('\\', '/').rsplit('/', 2)
        if len(parent) < 3 or parent[-2] not in ('app_parts', 'parts') or os.path.isdir(file_found):
            continue
        if _storage_key(context.get_relative_path(file_found)) is None:
            tails.add(f'{parent[-2]}/{parent[-1]}')
    return tails


def _find_part_file(data_path, part_files):
    """The staged file a part row's recorded _data path names, or None."""
    by_key, by_tail = part_files
    posix = str(data_path).replace('\\', '/')
    key = _storage_key(posix.lstrip('/'))
    if key is not None and key in by_key:
        return by_key[key]
    if key is None:
        # a storage layout canonical_path does not know: accept the in-package tail when
        # exactly one found file carries it, and refuse to guess between several
        parent = posix.rsplit('/', 2)
        if len(parent) == 3:
            return by_tail.get(f'{parent[-2]}/{parent[-1]}')
    return None


def _mms_body_and_media(part_row, part_files):
    """Body text and media reference for one pdu/part row."""
    data_path = part_row['_data']
    media_ref = ''
    body = ''
    if data_path:
        match = _find_part_file(data_path, part_files)
        if match:
            media_ref = check_in_media(match, os.path.basename(str(data_path))) or ''
        else:
            body = str(data_path)
    else:
        body = part_row['text'] or ''
    return body, media_ref


def _mmssms_dbs(files_found):
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('mmssms.db') and '/mirror/' not in file_found.replace('\\', '/'):
            yield file_found


@artifact_processor
def get_sms_mms(context):
    files_found = unique_files(context)
    data_list = []
    source_paths = []
    for source_path in _mmssms_dbs(files_found):
        source_paths.append(source_path)
        for table, ext in _sms_tables(source_path):
            for r in _rows(source_path, _SMS_QUERY.format(
                    smsTableName=table, extendedType=ext, seen=_seen_column(source_path, table),
                    keep=alex_default_row_filter(source_path, table))):
                data_list.append((
                    _ms_to_utc(r['date']),
                    _ms_to_utc(r['date_sent']),
                    _from_local_user(r['type']),
                    r['address'],
                    r['body'],
                    r['type'],
                    r['msg_id'],
                    r['thread_id'],
                    r['person'],
                    r['read'],
                    r['seen'],
                    r['service_center'],
                    r['error_code'],
                ))

    data_headers = (
        ('Date', 'datetime'),
        ('date_sent', 'datetime'),
        'From Local User',
        'Address',
        'Body',
        'Type',
        'MSG ID',
        'Thread ID',
        'Contact ID',
        'Read',
        'Seen',
        'Service Center',
        'Error Code',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_sms_mms_mms(context):
    files_found = unique_files(context)
    part_files = _part_files(context, files_found)
    data_list = []
    source_paths = []
    for source_path in _mmssms_dbs(files_found):
        source_paths.append(source_path)
        for r in _rows(source_path, _MMS_QUERY.format(keep=alex_default_row_filter(source_path, 'pdu'))):
            if r['ct'] == 'application/smil':  # presentation layer, not content
                continue
            body, media_ref = _mms_body_and_media(r, part_files)
            direction = _mms_direction(r['msg_box'])
            data_list.append((
                _sec_to_utc(r['date']),
                _sec_to_utc(r['date_sent']),
                _from_local_user(direction),
                r['FROM'],
                body,
                media_ref,
                direction,
                r['mms_id'],
                r['thread_id'],
                r['read'],
                r['TO'],
                r['CC'],
                r['BCC'],
            ))

    data_headers = (
        ('Date', 'datetime'),
        ('date_sent', 'datetime'),
        'From Local User',
        'From Address',
        'Body',
        ('Media', 'media'),
        'Direction',
        'MSG ID',
        'Thread ID',
        'Read',
        'To Address',
        'Cc',
        'Bcc',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_sms_mms_combined(context):
    files_found = unique_files(context)
    part_files = _part_files(context, files_found)
    data_list = []
    source_paths = []
    for source_path in _mmssms_dbs(files_found):
        source_paths.append(source_path)
        for table, ext in _sms_tables(source_path):
            for r in _rows(source_path, _SMS_QUERY.format(
                    smsTableName=table, extendedType=ext, seen=_seen_column(source_path, table),
                    keep=alex_default_row_filter(source_path, table))):
                data_list.append((
                    _ms_to_utc(r['date']),
                    _ms_to_utc(r['date_sent']),
                    _from_local_user(r['type']),
                    r['address'],
                    r['body'],
                    '',
                    r['type'],
                    'SMS',
                    r['msg_id'],
                    r['thread_id'],
                    r['read'],
                    r['seen'],
                    '',
                    '',
                    '',
                    r['person'],
                    r['service_center'],
                    r['error_code'],
                    table,
                ))
        for r in _rows(source_path, _MMS_QUERY.format(keep=alex_default_row_filter(source_path, 'pdu'))):
            if r['ct'] == 'application/smil':  # presentation layer, not content
                continue
            body, media_ref = _mms_body_and_media(r, part_files)
            direction = _mms_direction(r['msg_box'])
            data_list.append((
                _sec_to_utc(r['date']),
                _sec_to_utc(r['date_sent']),
                _from_local_user(direction),
                r['FROM'],
                body,
                media_ref,
                direction,
                'MMS',
                r['mms_id'],
                r['thread_id'],
                r['read'],
                '',
                r['TO'],
                r['CC'],
                r['BCC'],
                '',
                '',
                '',
                'pdu',
            ))
    data_list.sort(key=lambda row: row[0] or _UNDATED)

    data_headers = (
        ('Date', 'datetime'),
        ('date_sent', 'datetime'),
        'From Local User',
        'Address',
        'Body',
        ('Media', 'media'),
        'Direction',
        'Message Type',
        'MSG ID',
        'Thread ID',
        'Read',
        'Seen',
        'To Address',
        'Cc',
        'Bcc',
        'Contact ID',
        'Service Center',
        'Error Code',
        'Source Table',
    )
    return data_headers, data_list, '\n'.join(source_paths)


def _sniff(file_found):
    """(size, detected type) of a staged file; the type is '' for an empty file.

    An ISO base media file (MP4, M4A, 3GP, HEIC) is reported by the brand its ftyp box
    records, because the container alone does not say whether its tracks are audio or
    video and a mime type would assert that.
    """
    size = os.path.getsize(file_found)
    if not size:
        return 0, ''
    with open(file_found, 'rb') as handle:
        data = handle.read()
    if data[4:8] == b'ftyp' and len(data) >= 12:
        return size, f"ISO media (ftyp brand {data[8:12].decode('ascii', 'replace').strip()})"
    return size, guess_mime(data) or ''


@artifact_processor
def get_sms_mms_attachments(context):
    files_found = unique_files(context)
    part_files = _part_files(context, files_found)
    unresolved_tails = _unresolved_tails(context, files_found)
    referenced = set()
    data_list = []
    source_paths = []
    for source_path in _mmssms_dbs(files_found):
        source_paths.append(source_path)
        for r in _rows(source_path, _PARTS_QUERY):
            data_path = str(r['_data'])
            match = _find_part_file(data_path, part_files)
            if match:
                referenced.add(match)
                size, detected = _sniff(match)
                media_ref = (check_in_media(match, os.path.basename(data_path)) or '') if size else ''
                status = _STATUS_LINKED if r['mms_id'] is not None else _STATUS_NO_PDU
                file_path = context.get_relative_path(match)
            else:
                size, detected, media_ref, file_path = '', '', '', ''
                status = _STATUS_MISSING
                # a file of the same name sits under app_parts or parts in a layout whose
                # storage class and user are not known: say so, and associate nothing
                recorded = data_path.replace('\\', '/').rsplit('/', 2)
                if len(recorded) == 3 and f'{recorded[-2]}/{recorded[-1]}' in unresolved_tails:
                    status = _STATUS_MISSING_CANDIDATE
            data_list.append((
                _sec_to_utc(r['date']),
                _mms_direction(r['msg_box']) if r['mms_id'] is not None else '',
                r['FROM'],
                os.path.basename(data_path),
                media_ref,
                r['ct'],
                detected,
                status,
                size,
                r['mms_id'],
                r['thread_id'],
                r['part_id'],
                data_path,
                file_path,
            ))
    for file_found in sorted(set(part_files[0].values()) - referenced):
        size, detected = _sniff(file_found)
        media_ref = (check_in_media(file_found, os.path.basename(file_found)) or '') if size else ''
        data_list.append((
            '', '', '',
            os.path.basename(file_found),
            media_ref,
            '',
            detected,
            _STATUS_ORPHAN,
            size,
            '', '', '', '',
            context.get_relative_path(file_found),
        ))

    for file_found in _unresolved_part_files(context, files_found, referenced):
        size, detected = _sniff(file_found)
        media_ref = (check_in_media(file_found, os.path.basename(file_found)) or '') if size else ''
        data_list.append((
            '', '', '', os.path.basename(file_found), media_ref, '', detected,
            'File candidate, storage identity unresolved', size,
            '', '', '', '', context.get_relative_path(file_found),
        ))
        if file_found not in source_paths:
            source_paths.append(file_found)

    data_headers = (
        ('Date', 'datetime'),
        'Direction',
        'From Address',
        'File Name',
        ('Media', 'media'),
        'Content Type (as stored)',
        'Detected Type',
        'Status',
        'Size (bytes)',
        'MSG ID',
        'Thread ID',
        'Part ID',
        'Stored Path',
        'File Path',
    )
    return data_headers, data_list, '\n'.join(source_paths)
