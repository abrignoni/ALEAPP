__artifacts_v2__ = {
    "samsungEwlogdFiles": {
        "name": "Samsung ewlogd - Log Files",
        "description": "Each Samsung ewlogd log file found, with the buffer it holds, the number of records and the "
                       "first and last record time.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Logs & Diagnostics",
        "notes": "Read from the ewlog files under log/ewlogd on the data partition. The format was described by Josh "
                 "Hickman (https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports "
                 "finding no public Samsung documentation of it. It was checked here on six test images, where every "
                 "chunk decoded. One row per file. Use it to see which period the other Samsung ewlogd artifacts can "
                 "speak for. Buffer comes from the number in the file name: 0 main, 1 radio, 2 events, 3 system. First "
                 "Record and Last Record are the lowest and highest record times in UTC. A first record years before "
                 "the last one, seen on four of the six images, was written while the clock was wrong. Recorded UTC "
                 "Offsets lists each offset stored in the file; the older form (cookbook_a11 and sharon_a13) stores "
                 "none, and there the Recorded UTC Offsets column is blank on every row. Zero-Filled Bytes is the "
                 "length of an end of the file holding only zeros, seen on anne_a15, cookbook_a11 and sharon_a14, "
                 "where records may have been lost. Three cookbook_a11 files hold only zeros and one samsungs20_a13 "
                 "file is empty; their rows show 0 records. The Parts Not Read column held one value, 0, on every row "
                 "of the six images. Logs of the same names can also sit in shared storage (media/0/log/ewlogd on "
                 "s20fe_a13, where three of six equal the ones in data/log/ewlogd and three are shorter); they have "
                 "their own rows here.",
        "sample_data": {
            "anne_a15": "Android 15 | 53 rows",
            "cookbook_a11": "Android 11 | 241 rows",
            "s20fe_a13": "Android 13 | 87 rows",
            "samsungs20_a13": "Android 13 | 70 rows",
            "sharon_a13": "Android 13 | 49 rows",
            "sharon_a14": "Android 14 | 50 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "file-text",
    },
    "samsungEwlogdUnlock": {
        "name": "Samsung ewlogd - Lock Screen Entries",
        "description": "Samsung ewlogd entries about rejected and checked passcodes, entries tied to fingerprint and "
                       "face authentication, the lock screen going away and the user being present.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the ewlog files under log/ewlogd on the data partition. The format was described by Josh "
                 "Hickman (https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports "
                 "finding no public Samsung documentation of it. It was checked here on six test images, where every "
                 "chunk decoded. Timestamp is the record's own time in UTC. Recorded UTC Offset is the one stored with "
                 "the chunk that holds the record; logs of the older form (cookbook_a11 and sharon_a13) store none, "
                 "and there the Recorded UTC Offset column is blank on every row. The post reports that a zero offset, "
                 "shown here as +00:00, is also stored when the phone had not yet determined the time or its zone. A "
                 "record written while the clock was wrong can carry a date years off, seen on four of the six images. "
                 "Log File is the file the entry was read from; an entry also present in a copy of the log is listed "
                 "once. Event is this module's label for the entry. Tag and Message are as stored, Message cut at its "
                 "first line, except for Lock screen going away, where they are the event's name and reason. Passcode "
                 "rejected and Passcode check throttled are Android's own messages for a PIN, pattern or password that "
                 "Weaver, the secure passcode check, refused "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/locksettings/SyntheticPasswordManager.java#L668-L678); "
                 "in Android's code they are not limited to the lock screen, and only a phone that uses Weaver writes "
                 "them. The other meanings come from the post and from the timing on the six images, not from Samsung "
                 "code. Passcode checked: 115 of 116 rows had a User present entry within about 3 seconds after them. "
                 "The post reports this message as an unlock by passcode. Fingerprint data handled and Fingerprint not "
                 "identified were seen on cookbook_a11 only. The first had a User present entry that close on more "
                 "than half of its rows; it does not say whether the finger matched. The post reports the second as a "
                 "failed fingerprint attempt; 10 of its 16 rows still had a User present entry that close. Face entry "
                 "(anne_a15 only) is one of two messages the post ties to face authentication; 28 of 81 had a User "
                 "present entry that close, and it does not say whether the face matched. Face not matched (anne_a15 "
                 "and cookbook_a11) had a User present entry that close on more than half of its rows, so the phone "
                 "may have been unlocked by a retry or another method. Lock screen going away is Android's "
                 "keyguardGoingAway event "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/wm/KeyguardController.java#L266-L274). "
                 "User present is a MotionRecognitionService entry whose text says it received ACTION_USER_PRESENT. On "
                 "sharon_a13 the Event, Tag and Message columns held one value, User present and its text, on every "
                 "row. No row says who unlocked the phone. The post's finishUserUnlocking and "
                 "Biometrics/AuthenticationClient entries are not listed: the first also came after boots on all six "
                 "images, and the second, seen on anne_a15 only, also came with no unlock entry near it. The logs "
                 "rotate and do not record every event, so no row is not evidence that nothing happened; Samsung "
                 "ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 263 rows",
            "cookbook_a11": "Android 11 | 699 rows",
            "s20fe_a13": "Android 13 | 132 rows",
            "samsungs20_a13": "Android 13 | 109 rows",
            "sharon_a13": "Android 13 | 238 rows",
            "sharon_a14": "Android 14 | 178 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "lock",
    },
    "samsungEwlogdDeviceEvents": {
        "name": "Samsung ewlogd - Screen, Power Key, Charger and Boot Events",
        "description": "Screen on and off, lock screen shown and hidden, power key presses, charger changes and boot "
                       "starts from the events buffer of the Samsung ewlogd logs.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the ewlog files under log/ewlogd on the data partition. The format was described by Josh "
                 "Hickman (https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports "
                 "finding no public Samsung documentation of it. It was checked here on six test images, where every "
                 "chunk decoded. Timestamp is the record's own time in UTC. Recorded UTC Offset is the one stored with "
                 "the chunk that holds the record; logs of the older form (cookbook_a11 and sharon_a13) store none, "
                 "and there the Recorded UTC Offset column is blank on every row. The post reports that a zero offset, "
                 "shown here as +00:00, is also stored when the phone had not yet determined the time or its zone. A "
                 "record written while the clock was wrong can carry a date years off, seen on four of the six images. "
                 "Log File is the file the entry was read from; an entry also present in a copy of the log is listed "
                 "once. The events are Android's own: screen_toggled and intercept_power "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/policy/PhoneWindowManager.java#L4245-L4249, "
                 "#L4850, #L4893), wm_set_keyguard_shown "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/wm/KeyguardController.java#L190-L196), "
                 "battery_status "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/BatteryService.java#L577-L583) "
                 "and boot_progress_start "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/jni/AndroidRuntime.cpp#L1197-L1201). "
                 "Screen on is written when the phone starts waking up and Screen off when it has finished going to "
                 "sleep; they do not say whether the panel was lit. Lock screen and charger rows are listed only when "
                 "the state changes; the first one shows the first state seen. States are compared in Timestamp order, "
                 "so a row with a wrong date can be kept or dropped against the wrong neighbour. Power key pressed is "
                 "the key going down; releases are not listed. Samsung also writes screen_toggled values other than 0 "
                 "and 1, whose meaning is not established; they are not listed. Boot started is written when the "
                 "Android runtime starts: at a boot, and also when the runtime restarts without one. A screen can turn "
                 "on without anyone touching the phone. The logs rotate and do not record every event, so no row is "
                 "not evidence that nothing happened; Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 995 rows",
            "cookbook_a11": "Android 11 | 1832 rows",
            "s20fe_a13": "Android 13 | 563 rows",
            "samsungs20_a13": "Android 13 | 789 rows",
            "sharon_a13": "Android 13 | 1013 rows",
            "sharon_a14": "Android 14 | 3792 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "smartphone",
    },
    "samsungEwlogdActivitiesResumed": {
        "name": "Samsung ewlogd - Activities Resumed",
        "description": "App screens (activities) set as the resumed activity, from the events buffer of the Samsung "
                       "ewlogd logs.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the ewlog files under log/ewlogd on the data partition. The format was described by Josh "
                 "Hickman (https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports "
                 "finding no public Samsung documentation of it. It was checked here on six test images, where every "
                 "chunk decoded. Timestamp is the record's own time in UTC. Recorded UTC Offset is the one stored with "
                 "the chunk that holds the record; logs of the older form (cookbook_a11 and sharon_a13) store none, "
                 "and there the Recorded UTC Offset column is blank on every row. The post reports that a zero offset, "
                 "shown here as +00:00, is also stored when the phone had not yet determined the time or its zone. A "
                 "record written while the clock was wrong can carry a date years off, seen on four of the six images. "
                 "Log File is the file the entry was read from; an entry also present in a copy of the log is listed "
                 "once. Each row is Android's wm_set_resumed_activity event "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/wm/ActivityTaskManagerService.java#L4863), "
                 "written when the system makes that app screen the resumed one. Activity is package/class as stored. "
                 "One switch of app can give several rows. Rows also follow a boot start within two minutes on all six "
                 "images, so a row alone does not show that a person used the app. On the four images where it was "
                 "compared (anne_a15, cookbook_a11, samsungs20_a13 and sharon_a14) these rows begin weeks or months "
                 "before the first activity resume that UsageStats still held. Android User 0 is the main user; other "
                 "numbers are other Android users or profiles. Android User held 0 on every row of four of the six "
                 "images; cookbook_a11 and samsungs20_a13 also have user 150, whose rows include Secure Folder "
                 "activities. The logs rotate and do not record every event, so no row is not evidence that nothing "
                 "happened; Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 1082 rows",
            "cookbook_a11": "Android 11 | 1321 rows",
            "s20fe_a13": "Android 13 | 1091 rows",
            "samsungs20_a13": "Android 13 | 3238 rows",
            "sharon_a13": "Android 13 | 2411 rows",
            "sharon_a14": "Android 14 | 937 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "layers",
    },
    "samsungEwlogdActivityIntents": {
        "name": "Samsung ewlogd - Activity Launches",
        "description": "App screens (activities) created or sent a new intent, with the action, data URI and caller "
                       "text logged, from the events buffer of the Samsung ewlogd logs.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the ewlog files under log/ewlogd on the data partition. The format was described by Josh "
                 "Hickman (https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports "
                 "finding no public Samsung documentation of it. It was checked here on six test images, where every "
                 "chunk decoded. Timestamp is the record's own time in UTC. Recorded UTC Offset is the one stored with "
                 "the chunk that holds the record; logs of the older form (cookbook_a11 and sharon_a13) store none, "
                 "and there the Recorded UTC Offset column is blank on every row. The post reports that a zero offset, "
                 "shown here as +00:00, is also stored when the phone had not yet determined the time or its zone. A "
                 "record written while the clock was wrong can carry a date years off, seen on four of the six images. "
                 "Log File is the file the entry was read from; an entry also present in a copy of the log is listed "
                 "once. Each row is Android's wm_create_activity or wm_new_intent event "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/wm/ActivityRecord.java#L4709-L4717). "
                 "Activity is package/class. Data URI is what the app was asked to open, as Android logged it. The "
                 "Android source read here masks tel, sip, sms, smsto, mailto and nfc values with x, keeping only the "
                 "- @ and . characters, and for every other scheme logs only the scheme, host and port "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/net/Uri.java#L399-L435). "
                 "cookbook_a11 (Android 11) kept the path or query on 9 of its 21 Data URI values. Caller (as logged) "
                 "is a value Samsung adds; the event-log-tags file of four of these images (cookbook_a11, s20fe_a13, "
                 "sharon_a13 and sharon_a14) names it launchedFromPackage on Activity created rows and callingInfo on "
                 "New intent rows, and this module does not interpret its parts. The Caller (as logged) column is "
                 "blank on every row of sharon_a13, which does not store it. Android User 0 is the main user. Android "
                 "User held 0 on every row of four of the six images; cookbook_a11 and samsungs20_a13 also have user "
                 "150. The logs rotate and do not record every event, so no row is not evidence that nothing happened; "
                 "Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 623 rows",
            "cookbook_a11": "Android 11 | 724 rows",
            "s20fe_a13": "Android 13 | 512 rows",
            "samsungs20_a13": "Android 13 | 1508 rows",
            "sharon_a13": "Android 13 | 907 rows",
            "sharon_a14": "Android 14 | 474 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "external-link",
    },
    "samsungEwlogdAirplaneMode": {
        "name": "Samsung ewlogd - Airplane Mode",
        "description": "Samsung ewlogd entries reading 'Airplane Mode Changed', with the value logged.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the ewlog files under log/ewlogd on the data partition. The format was described by Josh "
                 "Hickman (https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports "
                 "finding no public Samsung documentation of it. It was checked here on six test images, where every "
                 "chunk decoded. Timestamp is the record's own time in UTC. Recorded UTC Offset is the one stored with "
                 "the chunk that holds the record; logs of the older form (cookbook_a11 and sharon_a13) store none, "
                 "and neither image has rows here. The post reports that a zero offset, shown here as +00:00, is also "
                 "stored when the phone had not yet determined the time or its zone. A record written while the clock "
                 "was wrong can carry a date years off, seen on four of the six images. Log File is the file the entry "
                 "was read from; an entry also present in a copy of the log is listed once. One row per text entry "
                 "starting 'Airplane Mode Changed' with a value in brackets, true or false as logged; on these images "
                 "every one came from the main buffer. The post reports true as airplane mode on and false as off. Two "
                 "rows in a row can hold the same value (seen on anne_a15 and s20fe_a13), so a row alone is not proof "
                 "of a change, and a change can be missing. The logs rotate and do not record every event, so no row "
                 "is not evidence that nothing happened; Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 4 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "s20fe_a13": "Android 13 | 23 rows",
            "samsungs20_a13": "Android 13 | 10 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 1 row",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "radio",
    },
    "samsungEwlogdClockChanges": {
        "name": "Samsung ewlogd - Clock Changes",
        "description": "Changes of the device clock logged by the usage statistics service in the Samsung ewlogd logs, "
                       "with the time the old clock would have shown.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the ewlog files under log/ewlogd on the data partition. The format was described by Josh "
                 "Hickman (https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports "
                 "finding no public Samsung documentation of it. It was checked here on six test images, where every "
                 "chunk decoded. Timestamp is the record's own time in UTC. Recorded UTC Offset is the one stored with "
                 "the chunk that holds the record; logs of the older form (cookbook_a11 and sharon_a13) store none, so "
                 "the Recorded UTC Offset column is blank on every row of sharon_a13; cookbook_a11 has no rows here. "
                 "The post reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen on four of the six images. Log File is the file the entry was read from; an entry also "
                 "present in a copy of the log is listed once. Each row is an onTimeChanged entry of "
                 "UsageStatsService. In Android that service compares the clock with the time it expected and acts on "
                 "a difference over 2 seconds, taken as the new time minus the old one "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/usage/java/com/android/server/usage/UserUsageStatsService.java#L266-L291). "
                 "Difference (ms) is the number logged: negative when the clock went back. Old Clock at Timestamp is "
                 "Timestamp minus the difference: what the clock would have read at that moment without the change. At "
                 "six of the eight changes of 20 seconds or more (s20fe_a13, samsungs20_a13 and sharon_a13) the record "
                 "times themselves jump by about that amount (within 1 second) in that direction. The other two, on "
                 "samsungs20_a13, are an hour back and an hour forward 42 ms apart, and the record times show no jump "
                 "there. Timestamp is when the service noticed, which can be later than the change. Most differences "
                 "on these images were under 10 seconds; the post describes a few thousand milliseconds as normal "
                 "drift. A row does not say whether a person or the phone changed the clock. The logs rotate and do "
                 "not record every event, so no row is not evidence that nothing happened; Samsung ewlogd - Log Files "
                 "shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "s20fe_a13": "Android 13 | 4 rows",
            "samsungs20_a13": "Android 13 | 13 rows",
            "sharon_a13": "Android 13 | 23 rows",
            "sharon_a14": "Android 14 | 16 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "clock",
    },
}

import collections
import os
import re
import struct
from datetime import datetime, timedelta, timezone

from scripts.ilapfuncs import artifact_processor, logfunc

try:
    from compression import zstd   # Python 3.14 and later
    _ZSTD_ERROR = zstd.ZstdError
except ImportError:
    try:
        import zstd                # the zstd package, installed with ALEAPP's requirements
        _ZSTD_ERROR = zstd.Error   # pylint: disable=c-extension-no-member
    except ImportError:
        zstd = None
        _ZSTD_ERROR = ValueError

_FILE_NAME = re.compile(r'^ewlog(\d)_.*\.log$')
_ZSTD_MAGIC = b'\x28\xb5\x2f\xfd'
_RECORD = struct.Struct('<IIIIIIIH')   # uid, pid, tid, sequence, unknown, seconds, nanoseconds, payload length
_TAG = struct.Struct('<I')
# log_id_t, https://developer.android.com/ndk/reference/group/logging
_BUFFERS = {0: 'main', 1: 'radio', 2: 'events', 3: 'system'}
_EVENTS = 2
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

# Text entries: (event, tag pattern, message pattern).
_LOCK_TEXT = tuple((event, re.compile(tag), re.compile(message)) for event, tag, message in (
    # https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/locksettings/SyntheticPasswordManager.java#L668-L678
    ('Passcode rejected', r'SyntheticPasswordManager$', r'weaver read failed \(INCORRECT_KEY'),
    ('Passcode check throttled', r'SyntheticPasswordManager$', r'weaver read failed \(THROTTLE\)'),
    ('Passcode checked', r'KeyguardSecAbsKeyInputView', r'onPasswordChecked$'),
    ('Fingerprint data handled', r'ContextImpl$', r'(?s).*AnalyticsManager\.fpHandleData'),
    ('Fingerprint not identified', r'bauth_FPBAuthService$', r'BAuth_Identify_Do Fail'),
    ('Face entry', r'SemFace$', r'getWrappedData : data is null'),
    ('Face entry', r'sec_fr_NativeFaceService$', r'getWrappedObject is failed'),
    ('Face not matched', r'sec_fr_FaceRecognizer$', r'No match count'),
    ('User present', r'MotionRecognitionService$', r'.*ACTION_USER_PRESENT'),
))
_AIRPLANE = re.compile(r'Airplane Mode Changed \((\w+)\)')
_CLOCK = re.compile(r'onTimeChanged\w* diff=(-?\d+)')
# A chunk of a text buffer without any of these holds no entry the rules above select.
_WANTED = re.compile(rb'weaver read failed|onPasswordChecked|fpHandleData|BAuth_Identify_Do|getWrapped|No match count|'
                     rb'ACTION_USER_PRESENT|Airplane Mode Changed|onTimeChanged')

# Numbers of the event tags read, the same in each /system/etc/event-log-tags and AOSP .logtags file checked.
# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/wm/EventLogTags.logtags
_NEW_INTENT, _CREATE_ACTIVITY, _SET_RESUMED, _KEYGUARD = 30003, 30005, 30043, 30067
# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/EventLogTags.logtags
_BATTERY_STATUS = 2723
# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/policy/EventLogTags.logtags
_SCREEN_TOGGLED, _INTERCEPT_POWER = 70000, 70001
_BOOT_START = 3000
_EVENT_TAGS = {_NEW_INTENT, _CREATE_ACTIVITY, _SET_RESUMED, _KEYGUARD, _BATTERY_STATUS, _SCREEN_TOGGLED,
               _INTERCEPT_POWER, _BOOT_START}
# BatteryManager.BATTERY_PLUGGED_*
_PLUGGED = {0: 'Charger disconnected', 1: 'Charger connected (AC)', 2: 'Charger connected (USB)',
            4: 'Charger connected (wireless)', 8: 'Charger connected (dock)'}

_LogFile = collections.namedtuple('_LogFile', 'path buffer records first last zero_bytes unread offsets')
# One entry a rule can select: tag and message of a text buffer, or tag number and list of values of the events buffer
_Entry = collections.namedtuple('_Entry', 'time offset buffer tag message log_file')


def _chunks(data):
    """(UTC offset in seconds or None, decompressed bytes or None when it did not decode) of each chunk, then
    ('end', bytes left): the zero-filled rest of the file as a count, or None when what is left is not a chunk."""
    newer = data[8:12] == b'EWLD'
    pos, header = (16, 16) if newer else (0, 8)
    while pos < len(data):
        start = pos + header
        length = int.from_bytes(data[pos:pos + 8], 'little')
        frame = data[start:start + length]
        if not frame.startswith(_ZSTD_MAGIC) or len(frame) < length:
            yield 'end', None if any(data[pos:]) else len(data) - pos
            return
        offset = int.from_bytes(data[pos + 8:start], 'little', signed=True) if newer else None
        try:
            yield offset, zstd.decompress(frame)  # pylint: disable=c-extension-no-member
        except _ZSTD_ERROR:
            yield offset, None
        pos = start + length


def _event_value(data, pos):
    """One value of an Android binary event record (int, long, string, list or float) and the offset after it."""
    kind = data[pos]
    pos += 1
    if kind == 2:
        end = pos + 4 + _TAG.unpack_from(data, pos)[0]
        return data[pos + 4:end].decode('utf-8', 'replace'), end
    if kind == 3:
        values = []
        count = data[pos]
        pos += 1
        for _ in range(count):
            value, pos = _event_value(data, pos)
            values.append(value)
        return values, pos
    form = {0: '<i', 1: '<q', 4: '<f'}.get(kind)
    if form is None:
        raise ValueError('unknown event value type')
    return struct.unpack_from(form, data, pos)[0], pos + struct.calcsize(form)


def _tag_and_message(buffer, payload):
    """Tag and message of a payload, or None when it is an event this module does not read or it does not decode."""
    if buffer != _EVENTS:
        tag, _, message = payload[1:].partition(b'\0')   # the first byte is the priority
        return tag.decode('utf-8', 'replace'), message.rstrip(b'\0').decode('utf-8', 'replace')
    try:
        tag = _TAG.unpack_from(payload)[0]
        if tag not in _EVENT_TAGS:
            return None
        value = _event_value(payload, 4)[0]
    except (ValueError, IndexError, struct.error):
        return None
    return tag, value if isinstance(value, list) else [value]


def _read_file(path, buffer):
    """The _LogFile of a file and its entries that a rule can select."""
    with open(path, 'rb') as handle:
        data = handle.read()
    name = os.path.basename(path)
    entries = []
    offsets = set()
    records = unread = zero_bytes = 0
    first = last = None
    for offset, chunk in _chunks(data):
        if offset == 'end':
            zero_bytes, unread = (chunk, unread) if chunk is not None else (0, unread + 1)
            break
        if chunk is None:
            unread += 1
            continue
        offsets.add(offset)
        wanted = buffer == _EVENTS or _WANTED.search(chunk)
        pos = 0
        while pos + _RECORD.size <= len(chunk):
            _, _, _, _, _, seconds, nanoseconds, length = _RECORD.unpack_from(chunk, pos)
            pos += _RECORD.size + length
            if pos > len(chunk):
                break
            records += 1
            stamp = (seconds, nanoseconds)
            first = stamp if first is None or stamp < first else first
            last = stamp if last is None or stamp > last else last
            if not wanted:
                continue
            found = _tag_and_message(buffer, chunk[pos - length:pos])
            if found:
                entries.append(_Entry(stamp, offset, buffer, *found, name))
        unread += pos != len(chunk)   # the records do not end where the chunk does
    return _LogFile(path, buffer, records, first, last, zero_bytes, unread, offsets - {None}), entries


def _time(stamp):
    return _EPOCH + timedelta(seconds=stamp[0], microseconds=stamp[1] // 1000) if stamp else ''


def _offset_text(seconds):
    if seconds is None:
        return ''
    minutes = abs(seconds) // 60
    return f"{'-' if seconds < 0 else '+'}{minutes // 60:02d}:{minutes % 60:02d}"


_CACHE = {}


def _read(context):
    """The log files and their entries in time order, read once per run whichever artifact asks first. An entry also
    found in a copy of its log is kept once."""
    found = sorted({str(path) for path in context.get_files_found()
                    if _FILE_NAME.match(os.path.basename(str(path))) and os.path.isfile(str(path))})
    key = tuple(found)
    if key not in _CACHE:
        files = []
        entries = {}
        if found and zstd is None:
            logfunc(f'Samsung ewlogd: {len(found)} log file(s) not read, no zstd decoder is installed')
        for path in found if zstd else ():
            try:
                log_file, selected = _read_file(path, int(_FILE_NAME.match(os.path.basename(path))[1]))
            except OSError as error:
                logfunc(f'Samsung ewlogd: could not read {context.get_relative_path(path)}: {type(error).__name__}')
                continue
            if log_file.unread:
                logfunc(f'Samsung ewlogd: {log_file.unread} part(s) of {os.path.basename(path)} not fully read')
            files.append(log_file)
            for entry in selected:
                entries.setdefault((entry.time, entry.buffer, entry.tag, str(entry.message)), entry)
        _CACHE.clear()
        _CACHE[key] = files, sorted(entries.values(), key=lambda entry: entry.time)
    return _CACHE[key]


def _rows(context, select):
    """A row for each entry `select` returns a tuple of columns for, and the paths of the files read."""
    files, entries = _read(context)
    rows = []
    skipped = 0
    for entry in entries:
        try:
            columns = select(entry)
        except (IndexError, TypeError, ValueError):   # an event with fewer or other values than the ones known
            skipped += 1
            continue
        if columns:
            rows.append((_time(entry.time), _offset_text(entry.offset), *columns, entry.log_file))
    if skipped:
        logfunc(f'Samsung ewlogd: {skipped} event(s) skipped, their values are not in a known form')
    return rows, '\n'.join(item.path for item in files)


@artifact_processor
def samsungEwlogdFiles(context):
    data_headers = (('First Record', 'datetime'), ('Last Record', 'datetime'), 'Source File', 'Buffer',
                    ('Records', 'number'), 'Recorded UTC Offsets', ('Zero-Filled Bytes', 'number'),
                    ('Parts Not Read', 'number'))
    files, _ = _read(context)
    data_list = [(_time(item.first), _time(item.last), context.get_relative_path(item.path),
                  _BUFFERS.get(item.buffer, str(item.buffer)), item.records,
                  ', '.join(_offset_text(value) for value in sorted(item.offsets)), item.zero_bytes, item.unread)
                 for item in files]
    return data_headers, data_list, '\n'.join(item.path for item in files)


def _lock_entry(entry):
    if entry.buffer == _EVENTS:
        if entry.tag == _KEYGUARD and entry.message[-1] == 'keyguardGoingAway':
            return 'Lock screen going away', 'wm_set_keyguard_shown', 'keyguardGoingAway'
        return None
    for event, tag, message in _LOCK_TEXT:
        if tag.match(entry.tag) and message.match(entry.message):
            return event, entry.tag, entry.message.split('\n')[0]
    return None


@artifact_processor
def samsungEwlogdUnlock(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Event', 'Tag', 'Message', 'Log File')
    data_list, sources = _rows(context, _lock_entry)
    return data_headers, data_list, sources


def _device_events():
    """A selector that drops the lock screen and charger entries that repeat the state before them."""
    state = {}

    def changed(key, value):
        previous, state[key] = state.get(key), value
        return value != previous

    def select(entry):
        if entry.buffer != _EVENTS:
            return None
        values = entry.message
        event = None
        if entry.tag == _SCREEN_TOGGLED:
            event = {0: 'Screen off', 1: 'Screen on'}.get(values[0])
        elif entry.tag == _INTERCEPT_POWER and values[0] == 'ACTION_DOWN':
            event = 'Power key pressed'
        elif entry.tag == _BOOT_START:
            event = 'Boot started'
        elif entry.tag == _BATTERY_STATUS and changed('plugged', values[3]):
            event = _PLUGGED.get(values[3], f'Charger state {values[3]}')
        elif entry.tag == _KEYGUARD and values[-1] == 'setKeyguardShown':
            # Android 11 logs no display id; later versions log it first
            display, shown = (values[0], values[1]) if len(values) > 4 else (0, values[0])
            if display == 0 and changed('keyguard', shown):
                event = 'Lock screen shown' if shown else 'Lock screen hidden'
        return (event,) if event else None

    return select


@artifact_processor
def samsungEwlogdDeviceEvents(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Event', 'Log File')
    data_list, sources = _rows(context, _device_events())
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdActivitiesResumed(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Activity', 'Android User', 'Log File')

    def select(entry):
        if entry.tag != _SET_RESUMED:
            return None
        user, activity = entry.message[:2]
        return activity, user

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdActivityIntents(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Event', 'Activity', 'Action', 'Data URI',
                    'MIME Type', 'Caller (as logged)', 'Android User', 'Log File')
    events = {_CREATE_ACTIVITY: 'Activity created', _NEW_INTENT: 'New intent'}

    def select(entry):
        if entry.tag not in events:
            return None
        user, _, _, activity, action, mime, uri = ('' if value == 'NULL' else value for value in entry.message[:7])
        caller = entry.message[8] if len(entry.message) > 8 else ''
        return events[entry.tag], activity, action, uri, mime, caller, user

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdAirplaneMode(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Airplane Mode (as logged)', 'Log File')

    def select(entry):
        match = entry.buffer != _EVENTS and _AIRPLANE.match(entry.message)
        return (match[1],) if match else None

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdClockChanges(context):
    data_headers = (('Timestamp', 'datetime'), ('Old Clock at Timestamp', 'datetime'), 'Recorded UTC Offset',
                    ('Difference (ms)', 'number'), 'Log File')
    files, entries = _read(context)
    data_list = []
    for entry in entries:
        match = entry.tag == 'UsageStatsService' and _CLOCK.match(entry.message)
        if match:
            time = _time(entry.time)
            data_list.append((time, time - timedelta(milliseconds=int(match[1])), _offset_text(entry.offset),
                              int(match[1]), entry.log_file))
    return data_headers, data_list, '\n'.join(item.path for item in files)
