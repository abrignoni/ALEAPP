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
                 "speak for. Buffer comes from the number in the file name: 0 main, 1 radio, 2 events, 3 system. "
                 "First Record and Last Record are the lowest and highest record times in UTC. A first record years "
                 "before the last one, seen on four of the six images, was written while the clock was wrong. "
                 "Recorded UTC Offsets lists each offset stored in the file; the older form (cookbook_a11 and "
                 "sharon_a13) stores none, and there the Recorded UTC Offsets column is blank on every row. "
                 "Zero-Filled Bytes is the length of an end of the file holding only zeros, seen on anne_a15, "
                 "cookbook_a11 and sharon_a14, where records may have been lost. Three cookbook_a11 files hold only "
                 "zeros and one samsungs20_a13 file is empty; their rows show 0 records. The Parts Not Read column "
                 "held one value, 0, on every row of the six images. Logs of the same names can also sit in shared "
                 "storage (media/0/log/ewlogd on s20fe_a13, where three of six equal the ones in data/log/ewlogd and "
                 "three are shorter); they have their own rows here. The other Samsung ewlogd artifacts report "
                 "chosen entries, and this list of what they leave out is not complete. Most lines of the text "
                 "buffers (main, radio and system) are left out: on the six images those hold only warnings and "
                 "errors, among them the SIP and network time lines of the radio buffer, seen on anne_a15 only. The "
                 "larger groups left out of the events buffer are process deaths and freezes, the steps of opening "
                 "and closing app screens, window focus, notification panel events, mass notification removals, idle "
                 "phases, boot progress, steps of unlocking a user, mobile service state, push connection events, "
                 "storage state, battery, temperature, memory, jobs, crashes, Google service connections, account "
                 "sync, samples of changes made to the contacts, call log and voicemail stores (cookbook_a11 and "
                 "samsungs20_a13), app messages shown on screen, whose logged text is three characters long, and "
                 "most categories of sysui_multi_action. Events of category 1729, which Android's source names for "
                 "an emergency dialer call, carry a setting's name and value on three images, so Android's name for "
                 "a category may not hold on Samsung.",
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
        "description": "Samsung ewlogd entries about rejected and checked passcodes, fingerprint and face "
                       "authentication, the passcode screen, the lock screen going away and the user being present.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the ewlog files under log/ewlogd on the data partition. The format was described by Josh "
                 "Hickman (https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports "
                 "finding no public Samsung documentation of it. It was checked here on six test images, where every "
                 "chunk decoded. Timestamp is the record's own time in UTC. Recorded UTC Offset is the one stored "
                 "with the chunk that holds the record; logs of the older form (cookbook_a11 and sharon_a13) store "
                 "none, and there the Recorded UTC Offset column is blank on every row. The post reports that a zero "
                 "offset, shown here as +00:00, is also stored when the phone had not yet determined the time or its "
                 "zone. A record written while the clock was wrong can carry a date years off, seen on four of the "
                 "six images. Log File is the file the entry was read from; an entry also present in a copy of the "
                 "log is listed once. Event is this module's label for the entry. Tag and Message are as stored, "
                 "Message cut at its first line, except for events of the events buffer, where they are the event's "
                 "name and its reason or category. Passcode rejected and Passcode check throttled are Android's own "
                 "messages for a PIN, pattern or password that Weaver, the secure passcode check, refused "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/locksettings/SyntheticPasswordManager.java#L668-L678); "
                 "in Android's code they are not limited to the lock screen, and only a phone that uses Weaver "
                 "writes them. The other meanings come from the post and from the timing on the six images, not from "
                 "Samsung code. Passcode checked: 115 of 116 rows had a User present entry within about 3 seconds "
                 "after them. The post reports this message as an unlock by passcode. Fingerprint data handled and "
                 "Fingerprint not identified were seen on cookbook_a11 only. The first had a User present entry that "
                 "close on more than half of its rows; it does not say whether the finger matched. The post reports "
                 "the second as a failed fingerprint attempt; 10 of its 16 rows still had a User present entry that "
                 "close. Face entry (anne_a15 only) is one of two messages the post ties to face authentication; 28 "
                 "of 81 had a User present entry that close, and it does not say whether the face matched. Face not "
                 "matched (anne_a15 and cookbook_a11) had a User present entry that close on more than half of its "
                 "rows, so the phone may have been unlocked by a retry or another method. Lock screen going away is "
                 "Android's keyguardGoingAway event "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/wm/KeyguardController.java#L266-L274). "
                 "Passcode screen shown is the event Android's system interface writes while the PIN, pattern or "
                 "password screen is showing on the lock screen "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/packages/SystemUI/src/com/android/systemui/statusbar/phone/CentralSurfacesImpl.java#L2502-L2520). "
                 "One showing can give more than one row, and none shows an attempt. Fingerprint matched, "
                 "Fingerprint not matched, Face matched and Face not matched (lock screen) are its events for the "
                 "result of an authentication at the lock screen "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/packages/SystemUI/src/com/android/systemui/statusbar/phone/BiometricUnlockController.java#L395-L735), "
                 "seen on anne_a15 (face) and cookbook_a11 (both). A match unlocks the phone only if its settings "
                 "and state allow it. Its error events, such as a timeout or a cancel, are not listed. User present "
                 "is a MotionRecognitionService entry whose text says it received ACTION_USER_PRESENT. On sharon_a13 "
                 "the Event, Tag and Message columns held one value, User present and its text, on every row. No row "
                 "says who unlocked the phone. The post's finishUserUnlocking and Biometrics/AuthenticationClient "
                 "entries are not listed: the first also came after boots on all six images, and the second, seen on "
                 "anne_a15 only, also came with no unlock entry near it. The logs rotate and do not record every "
                 "event, so no row is not evidence that nothing happened; Samsung ewlogd - Log Files shows the "
                 "period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 432 rows",
            "cookbook_a11": "Android 11 | 848 rows",
            "s20fe_a13": "Android 13 | 145 rows",
            "samsungs20_a13": "Android 13 | 162 rows",
            "sharon_a13": "Android 13 | 238 rows",
            "sharon_a14": "Android 14 | 268 rows",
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
    "samsungEwlogdNotifications": {
        "name": "Samsung ewlogd - Notifications",
        "description": "Notifications posted, updated, alerted, tapped and removed according to the Samsung ewlogd "
                       "events log, with the app, channel, category and shortcut.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen on four of the six images. Posted and Updated are notification_enqueue events with "
                 "status 0 and 1; Android writes 1 when the same notification already exists "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/notification/NotificationManagerService.java#L7780-L7789). "
                 "An app can add a new message by updating a notification it already posted, and it can also update "
                 "one for other reasons. Alerted is a notification_alert event with 1 for vibration, sound or light "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/notification/NotificationManagerService.java#L8393); "
                 "Samsung also logs other numbers there, whose meaning is not established, and an event holding one "
                 "is left out. That Samsung's 1 means the same as Android's was not confirmed. Light was 0 on every "
                 "event of the six images. Tapped is notification_clicked, Button tapped is "
                 "notification_action_clicked, and Removed is notification_canceled. Removal Reason is Android's "
                 "name for the logged number "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/service/notification/NotificationListenerService.java#L229-L280): "
                 "Canceled by user is a swipe or similar on one notification, Click a removal because it was tapped, "
                 "App canceled one the app itself removed. A number with no name there is shown as logged. Channel, "
                 "Shortcut and Category come from the text Android logs for the notification; they are blank on "
                 "alerts, taps and removals, which carry no such text. That text holds no title or message. Shortcut "
                 "is an identifier chosen by the app; some apps put a conversation or contact in it. Notification ID "
                 "and Tag are set by whoever posted the notification, usually the app, and are reused, so equal "
                 "values on two rows do not prove one notification. Android itself posts some group summaries. "
                 "Android normally leaves posts by its own download provider out of this log. Android User is the "
                 "user number, and -1 stands for all users. No Shortcut was logged on s20fe_a13. The logs rotate and "
                 "do not record every event, so no row is not evidence that nothing happened; Samsung ewlogd - Log "
                 "Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 21193 rows",
            "cookbook_a11": "Android 11 | 32367 rows",
            "s20fe_a13": "Android 13 | 2390 rows",
            "samsungs20_a13": "Android 13 | 7244 rows",
            "sharon_a13": "Android 13 | 22008 rows",
            "sharon_a14": "Android 14 | 21154 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "bell",
    },
    "samsungEwlogdUserStates": {
        "name": "Samsung ewlogd - Users Started and Unlocked",
        "description": "When each Android user was started and unlocked, from the Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen on four of the six images. One row per am_user_state_changed event. State is this "
                 "module's label for Android's state number "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/am/UserState.java#L39-L51): "
                 "Started, storage locked is Android's running locked state, in which the user has not been unlocked "
                 "yet, as after a boot and before the first unlock. Unlocked means the user's credential-encrypted "
                 "storage was available. Stopping and Shutdown are named from Android's list and were not seen on "
                 "the six images. A user with no PIN, pattern or password also reaches Unlocked, with nobody "
                 "entering anything. Android User is the user number: 0 is the phone's main user, and other numbers "
                 "belong to extra users and profiles, which this log does not name. cookbook_a11 and samsungs20_a13 "
                 "also have user 150. Android User was 0 on every row of the other four images. The logs rotate and "
                 "do not record every event, so no row is not evidence that nothing happened; Samsung ewlogd - Log "
                 "Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 18 rows",
            "cookbook_a11": "Android 11 | 122 rows",
            "s20fe_a13": "Android 13 | 65 rows",
            "samsungs20_a13": "Android 13 | 78 rows",
            "sharon_a13": "Android 13 | 23 rows",
            "sharon_a14": "Android 14 | 51 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "unlock",
    },
    "samsungEwlogdPermissions": {
        "name": "Samsung ewlogd - App Permissions Granted and Revoked",
        "description": "Permissions granted to, denied to or revoked from an app according to the Samsung ewlogd "
                       "events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Installed Apps",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen on four of the six images. Rows come from sysui_multi_action events with Android's "
                 "categories for permissions requested, granted, denied and revoked "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/proto/src/metrics_constants/metrics_constants.proto#L5144-L5166). "
                 "Android's own comment there says a grant can follow a user's approval or be automatic, so a row "
                 "does not show that the user approved it. Only granted and revoked were seen on the six images; on "
                 "s20fe_a13 every row was granted. The logs rotate and do not record every event, so no row is not "
                 "evidence that nothing happened; Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 38 rows",
            "cookbook_a11": "Android 11 | 57 rows",
            "s20fe_a13": "Android 13 | 693 rows",
            "samsungs20_a13": "Android 13 | 1436 rows",
            "sharon_a13": "Android 13 | 62 rows",
            "sharon_a14": "Android 14 | 2 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "shield",
    },
    "samsungEwlogdSettings": {
        "name": "Samsung ewlogd - Settings Activity",
        "description": "Settings pages opened, preferences set, Quick Settings tiles tapped, Bluetooth, Wi-Fi and "
                       "uninstall actions in Settings, and screen lock types chosen, from the Samsung ewlogd events "
                       "log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen on four of the six images. All but the lock type rows come from sysui_multi_action "
                 "events; Android's list of categories gives their meaning "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/proto/src/metrics_constants/metrics_constants.proto). "
                 "Page opened: Item names the page. Pages whose number is not in this module's list, which include "
                 "Samsung's own, are left out. Preference set: Item is the preference's key as logged, on three "
                 "images with the page's class name and a slash before it, and Value is the logged value. Many were "
                 "logged within a second of a page opening, so a row alone does not prove that a person changed the "
                 "setting. Twelve keys logged as a group while a page opened are left out: window_animation_scale, "
                 "transition_animation_scale, animator_duration_scale, simulate_color_space, select_logd_size, "
                 "app_process_limit, ingress_rate_limit, autofill_logging_level, privacy, metered, eap_sim_select "
                 "and security_settings. Quick Settings tile tapped: Value is the state before the tap "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/packages/SystemUI/src/com/android/systemui/qs/tileimpl/QSTileImpl.java#L297-L343). "
                 "A tile not in this module's list is shown as Tile and its number. Connect to Wi-Fi network tapped "
                 "is Android's event for the Connect action on a network; Value says whether the network was already "
                 "saved, and the event does not name it. Bluetooth switched in Settings has the logged state, On or "
                 "Off, in Value. Uninstall tapped in App info does not name the app or show that the uninstall "
                 "finished. Build number tapped is logged for taps on the build number, the way to turn on Developer "
                 "options "
                 "(https://android.googlesource.com/platform/packages/apps/Settings/+/9bbd0af7052326fd01be2d4429592c96818de2bf/src/com/android/settings/deviceinfo/BuildNumberPreferenceController.java#173); "
                 "a row does not show that they were turned on. Lock type chosen is the lock_screen_type event, "
                 "which Android's Settings writes when a type is picked on the Choose screen lock page, before the "
                 "PIN, pattern or password is entered "
                 "(https://android.googlesource.com/platform/packages/apps/Settings/+/9bbd0af7052326fd01be2d4429592c96818de2bf/src/com/android/settings/password/ChooseLockGeneric.java#944), "
                 "so a row does not show that the lock was set. Value is as logged. The timing of the five rows on "
                 "the test images agrees with that. sharon_a13 has no rows here. The logs rotate and do not record "
                 "every event, so no row is not evidence that nothing happened; Samsung ewlogd - Log Files shows the "
                 "period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 64 rows",
            "cookbook_a11": "Android 11 | 73 rows",
            "s20fe_a13": "Android 13 | 140 rows",
            "samsungs20_a13": "Android 13 | 281 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 75 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "settings",
    },
    "samsungEwlogdCamera": {
        "name": "Samsung ewlogd - Camera Use",
        "description": "Uses of the camera, with the client, the side and the duration, as logged later in batches "
                       "in the Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Photos & Media",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Rows come from the camera event Android's CameraServiceProxy "
                 "logs "
                 "(https://android.googlesource.com/platform/frameworks/base/+/34a1b9c951c38537ab96b69bc308f6e0884823f5/services/core/java/com/android/server/camera/CameraServiceProxy.java#340). "
                 "Android does not write it when a use ends: it holds the finished uses and writes them together, in "
                 "shuffled order, once more than 100 are held or from a job that waits at least a day for an idle "
                 "phone "
                 "(https://android.googlesource.com/platform/frameworks/base/+/34a1b9c951c38537ab96b69bc308f6e0884823f5/services/core/java/com/android/server/camera/CameraStatsJobService.java#70). "
                 "Logged Time is when that happened, in UTC, so each use came before it and the row does not say "
                 "when. On cookbook_a11 the 160 rows came in 14 batches at least 24 hours apart. Duration is how "
                 "long the camera was in use. Client is the name as logged: an app's package, or vendor.client with "
                 "a process number, which was 133 of the 160 rows, all front camera, and does not say which app or "
                 "feature it was. A use does not show that a photo or video was taken. Rows were seen only on "
                 "cookbook_a11, the one Android 11 image, whose logs store no UTC offset, so the Recorded UTC Offset "
                 "column is blank on every row; the phones with Android 13 to 15 logged none. The logs rotate and do "
                 "not record every event, so no row is not evidence that nothing happened; Samsung ewlogd - Log "
                 "Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 160 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "camera",
    },
    "samsungEwlogdAudioOutput": {
        "name": "Samsung ewlogd - Audio Output Changes",
        "description": "Changes of the audio output for media and voice calls, such as speaker, earpiece or "
                       "Bluetooth, from the Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen on four of the six images. One row per stream_devices_changed event of the media and "
                 "voice call streams, with the output devices before and after, named from Android's list "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/media/java/android/media/AudioSystem.java#L977-L1056). "
                 "It shows where that stream would play, not that anything was playing or that a call was under way. "
                 "The other streams, such as ring and alarm, are left out, and so are events with no previous "
                 "output, which the six images show at most once per boot start for each stream. s20fe_a13 had no "
                 "such change, and on cookbook_a11 Stream was Media on every row. The logs rotate and do not record "
                 "every event, so no row is not evidence that nothing happened; Samsung ewlogd - Log Files shows the "
                 "period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 20 rows",
            "cookbook_a11": "Android 11 | 22 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsungs20_a13": "Android 13 | 6 rows",
            "sharon_a13": "Android 13 | 22 rows",
            "sharon_a14": "Android 14 | 18 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "headphones",
    },
    "samsungEwlogdProcesses": {
        "name": "Samsung ewlogd - App Processes Started",
        "description": "Each app process started, with its first and last start and the number of starts in the "
                       "Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Installed Apps",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. One row per process name and Android user, from am_proc_start "
                 "events "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/am/ProcessList.java#L2705-L2709). "
                 "First Start and Last Start are record times in UTC. A record written while the clock was wrong can "
                 "carry a date years off, seen on four of the six images. Such a record also sets First Start or "
                 "Last Start. By default a process has the name of the app's package; an app can set another, and a "
                 "colon with a suffix marks a process private to that app "
                 "(https://developer.android.com/guide/topics/manifest/application-element#proc). Android starts "
                 "processes on its own for services, broadcasts and data requests, so a start does not show that a "
                 "person used the app. A row shows that a process of that name was started in that period; whether "
                 "the logs keep starts of an app that was later removed was not tested. Android User was 0 on every "
                 "row on anne_a15, s20fe_a13, sharon_a13 and sharon_a14. The logs rotate and do not record every "
                 "event, so no row is not evidence that nothing happened; Samsung ewlogd - Log Files shows the "
                 "period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 402 rows",
            "cookbook_a11": "Android 11 | 535 rows",
            "s20fe_a13": "Android 13 | 323 rows",
            "samsungs20_a13": "Android 13 | 571 rows",
            "sharon_a13": "Android 13 | 455 rows",
            "sharon_a14": "Android 14 | 401 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "cpu",
    },
    "samsungEwlogdMotion": {
        "name": "Samsung ewlogd - Motion While Inactive or Idle",
        "description": "Times the motion sensor returned Android's idle service to its active state while the phone "
                       "was inactive or idle, from the Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen on four of the six images. One row per device_idle event that returned to the active "
                 "state with the reason motion. Android writes that when its motion sensor fires after the phone has "
                 "left the active state on its way into idle, which normally takes the screen off and the phone not "
                 "charging "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/apex/jobscheduler/service/java/com/android/server/DeviceIdleController.java#L4115-L4149; "
                 "the conditions are at L3497-L3516). It shows that the sensor reported motion, not who or what "
                 "moved the phone. On the six images 1,337 of the 1,885 rows came in the inactive wait before the "
                 "idle steps and the rest during those steps. Movement while the service is in its active state, as "
                 "when the phone is in use, gives no row. The logs rotate and do not record every event, so no row "
                 "is not evidence that nothing happened; Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 376 rows",
            "cookbook_a11": "Android 11 | 197 rows",
            "s20fe_a13": "Android 13 | 39 rows",
            "samsungs20_a13": "Android 13 | 547 rows",
            "sharon_a13": "Android 13 | 515 rows",
            "sharon_a14": "Android 14 | 211 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "move",
    },
    "samsungEwlogdCell": {
        "name": "Samsung ewlogd - Mobile Network Changes",
        "description": "Changes of the mobile network type used for voice, such as LTE to 5G, with the cell ID "
                       "logged with each change, from the Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Network & Connectivity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen on four of the six images. One row per gsm_rat_switched_new event, which Android writes "
                 "when the network type for voice changes "
                 "(https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/src/java/com/android/internal/telephony/ServiceStateTracker.java#3619). "
                 "A move to another cell on the same type gives no row. Cell ID is the primary cell as logged. The "
                 "event holds no operator or area code, so it takes other evidence to place the cell. Cell ID is "
                 "blank where Android logged -1, its value for no cell or none reported. The types are named from "
                 "Android's list "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/telephony/java/android/telephony/ServiceState.java#L175-L230); "
                 "Unknown is logged as 0. The event does not say which SIM it is about. The logs rotate and do not "
                 "record every event, so no row is not evidence that nothing happened; Samsung ewlogd - Log Files "
                 "shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 2695 rows",
            "cookbook_a11": "Android 11 | 23 rows",
            "s20fe_a13": "Android 13 | 33 rows",
            "samsungs20_a13": "Android 13 | 58 rows",
            "sharon_a13": "Android 13 | 67 rows",
            "sharon_a14": "Android 14 | 89 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "radio",
    },
    "samsungEwlogdBackups": {
        "name": "Samsung ewlogd - Backup Activity",
        "description": "Android backup runs and the packages handled in them, from the Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Cloud & Files",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen on four of the six images. Rows come from Android's backup and restore events "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/EventLogTags.logtags#L123-L146). "
                 "Backup started: Detail is the transport as logged; com.google.android.gms is Google Play services. "
                 "App data backed up: Size is the byte count Android logged for the package, and it is 0 when the "
                 "app had nothing new to send, in which case nothing went to the transport "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/backup/java/com/android/server/backup/keyvalue/KeyValueBackupTask.java#L1080-L1084); "
                 "443 of the 1,079 such rows on the six images have 0. Full backup of app finished is Android's "
                 "success event for a package's files. A failure event that carries a message has it in Detail; many "
                 "carry none. A package name of @pm@ is what Android's backup code calls the package manager's own "
                 "data (L605-L609 of that file). No restore event was seen on the six images, and s20fe_a13 had no "
                 "backup event. A row does not show which account was used or that the data is still held. The logs "
                 "rotate and do not record every event, so no row is not evidence that nothing happened; Samsung "
                 "ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 257 rows",
            "cookbook_a11": "Android 11 | 344 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsungs20_a13": "Android 13 | 215 rows",
            "sharon_a13": "Android 13 | 663 rows",
            "sharon_a14": "Android 14 | 841 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "upload-cloud",
    },
    "samsungEwlogdNetworkTime": {
        "name": "Samsung ewlogd - Network Time Checks",
        "description": "The phone's time checks against a time server, with the clock offset each check worked out, "
                       "from the Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Logs & Diagnostics",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. Timestamp is the phone's own clock: if the server's time was "
                 "right, a Timestamp with a large Clock Offset is wrong by that much. On the four rows with an "
                 "offset of a minute or more (s20fe_a13 and samsungs20_a13) the next record in the same log is at "
                 "Timestamp plus Clock Offset. Clock Offset is the correction the check worked out, in milliseconds: "
                 "positive when the phone's clock was behind the server, negative when it was ahead "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/net/SntpClient.java#L161-L239). "
                 "Round Trip is the time the exchange took, less the time the server reported spending on it. A "
                 "failed check has the logged error and no offset. On cookbook_a11 Result was Checked on every row, "
                 "so Error is blank there. A check does not show that the clock was then corrected. The logs rotate "
                 "and do not record every event, so no row is not evidence that nothing happened; Samsung ewlogd - "
                 "Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 44 rows",
            "cookbook_a11": "Android 11 | 47 rows",
            "s20fe_a13": "Android 13 | 42 rows",
            "samsungs20_a13": "Android 13 | 46 rows",
            "sharon_a13": "Android 13 | 59 rows",
            "sharon_a14": "Android 14 | 166 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "clock",
    },
    "samsungEwlogdTouches": {
        "name": "Samsung ewlogd - Screen Touches and Keys",
        "description": "The app window, keyboard or system panel that received touches or key presses, from the "
                       "Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen in the log files of four of the six images. One row per input_interaction event. Android "
                 "writes it when a touch or key press goes to a different set of windows than the one before "
                 "(https://android.googlesource.com/platform/frameworks/native/+/bfcf75076e562945bae131a4929f29a90d0d2481/services/inputflinger/dispatcher/InputDispatcher.cpp#3433), "
                 "so more touches in the same window give no row, and Timestamp is the first of them. Window is the "
                 "name of the window as logged, usually an app and its screen; App is the package read from it, "
                 "blank when the name holds none. InputMethod is the on-screen keyboard, NotificationShade the "
                 "notification panel and the lock screen, and NavigationBar0 the navigation bar "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/inputmethodservice/InputMethodService.java#L1629, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/packages/SystemUI/src/com/android/systemui/shade/NotificationShadeWindowControllerImpl.java#L254, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/packages/SystemUI/src/com/android/systemui/navigationbar/NavigationBar.java#L1705). "
                 "Bouncer is Android's word for the passcode screen (BOUNCER in metrics_constants.proto); no source "
                 "was found for Samsung's window of that name. Gesture monitors and the pointer dispatcher, which "
                 "receive touches meant for other windows, and the wallpaper, which gets touches on the home screen, "
                 "are left out, and events with no other window have no row. Row by row this shows the screen or "
                 "keys were used, not who used them. The log does not say what was typed or where the screen was "
                 "touched, a touch can be unintended, and software can send touches too. cookbook_a11 has no such "
                 "events. The logs rotate and do not record every event, so no row is not evidence that nothing "
                 "happened; Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 1676 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "s20fe_a13": "Android 13 | 1362 rows",
            "samsungs20_a13": "Android 13 | 3457 rows",
            "sharon_a13": "Android 13 | 2340 rows",
            "sharon_a14": "Android 14 | 1172 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "mouse-pointer",
    },
    "samsungEwlogdSuggestedReplies": {
        "name": "Samsung ewlogd - Suggested Replies",
        "description": "Replies the phone suggested for a notification, such as an incoming message, from the "
                       "Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Messaging",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen in the log files of four of the six images. One row per notification_adjusted event of "
                 "the text replies kind, which Android writes when its notification assistant attaches suggested "
                 "replies to a notification "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/notification/NotificationRecord.java#L725-L729). "
                 "The suggestions are made by the phone, so they hint at what the notification said, but they are "
                 "not its text and nobody wrote them. On the four images with rows, every row is from a messaging "
                 "app. A row does not show that a suggestion was seen or used. Suggested Replies is the list as "
                 "logged. Notification ID and Tag are the ones of the notification, as in Samsung ewlogd - "
                 "Notifications. The same notification and list can be logged more than once. Android User was 0 on "
                 "every row of the six images. cookbook_a11 and s20fe_a13 have no such events. The logs rotate and "
                 "do not record every event, so no row is not evidence that nothing happened; Samsung ewlogd - Log "
                 "Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 107 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsungs20_a13": "Android 13 | 20 rows",
            "sharon_a13": "Android 13 | 206 rows",
            "sharon_a14": "Android 14 | 86 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "samsungEwlogdMenuItems": {
        "name": "Samsung ewlogd - Menu Items Chosen",
        "description": "Titles of menu items chosen in app screens, such as Send or Delete, from the Samsung ewlogd "
                       "events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen in the log files of four of the six images. One row per menu_item_selected event, which "
                 "Android writes when an item of a screen's options menu or of a context menu (as after a long "
                 "press) is chosen "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/app/Activity.java#L4517-L4545). "
                 "Title is the item's text as logged. The event does not name the app; Samsung ewlogd - Activities "
                 "Resumed can show which screen was in front. A menu an app draws itself gives no row. Title can be "
                 "blank, seen once, on sharon_a13. A row does not show that the action was completed. Every row on "
                 "the six images came from an options menu. The logs rotate and do not record every event, so no row "
                 "is not evidence that nothing happened; Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 1 row",
            "cookbook_a11": "Android 11 | 7 rows",
            "s20fe_a13": "Android 13 | 3 rows",
            "samsungs20_a13": "Android 13 | 8 rows",
            "sharon_a13": "Android 13 | 16 rows",
            "sharon_a14": "Android 14 | 4 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "menu",
    },
    "samsungEwlogdVolume": {
        "name": "Samsung ewlogd - Volume Changes",
        "description": "Changes of the media, ring, call and other volumes, with what asked for them, from the "
                       "Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen in the log files of four of the six images. One row per volume_changed event "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/audio/AudioService.java#L8597-L8604), "
                 "with the levels before and after and the highest level. Caller is the package or part of Android "
                 "that asked for the change, as logged. Android also changes volumes on its own, as when a Bluetooth "
                 "device connects, so a row does not show that a person pressed a key. Volumes that follow another "
                 "one are not logged. Highest Level was 15 on every row on anne_a15, s20fe_a13, samsungs20_a13 and "
                 "sharon_a14, and on samsungs20_a13 Volume was Media on every row. The logs rotate and do not record "
                 "every event, so no row is not evidence that nothing happened; Samsung ewlogd - Log Files shows the "
                 "period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 98 rows",
            "cookbook_a11": "Android 11 | 30 rows",
            "s20fe_a13": "Android 13 | 58 rows",
            "samsungs20_a13": "Android 13 | 31 rows",
            "sharon_a13": "Android 13 | 34 rows",
            "sharon_a14": "Android 14 | 72 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "volume-2",
    },
    "samsungEwlogdAppStops": {
        "name": "Samsung ewlogd - Apps Updated, Removed, Cleared or Closed",
        "description": "Processes ended because an app was installed, updated, removed, had its data cleared, was "
                       "force stopped or had its task removed, from the Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Installed Apps",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen in the log files of four of the six images. Rows come from am_kill events, which Android "
                 "writes when it ends a running process and which hold a reason. An app with no process running at "
                 "that moment gives no row, and one with several gives several. App is the package named in the "
                 "reason. Process is the process ended, which can belong to another app, as when an update of Google "
                 "Play services ends an app that was using it. On Task removed rows, where the reason names no "
                 "package, App is the process name before any colon, which is usually the package. Reason is the "
                 "text as logged and Event is this module's label for it. App removed: the package manager was "
                 "deleting the package "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/pm/DeletePackageHelper.java#L241-L242). "
                 "Package removed or replaced: Android was told the package was removed "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/am/ActivityManagerService.java#L14668-L14676), "
                 "which also happens in an update; the rows on the six images are all of Google Play services and "
                 "the Play Store. App installed or updated: an install of the package was under way "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/pm/InstallPackageHelper.java#L1578-L1580). "
                 "App data cleared: the app's data was being cleared "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/am/ActivityManagerService.java#L3539, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/pm/PackageManagerService.java#L4736). "
                 "Force stopped: a program allowed to force stop apps asked Android to stop this one "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/am/ActivityManagerService.java#L3833). "
                 "Task removed: the app's task was removed, as when it is closed from the recent apps screen "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/am/ActivityManagerService.java#L17838-L17853). "
                 "The system and apps can do all of these without the user, so a row does not show who did it: on "
                 "the six images every App data cleared row is of one Facebook services package. On anne_a15 Event "
                 "was App installed or updated on every row. Android User was 0 on every row on anne_a15, s20fe_a13, "
                 "sharon_a13 and sharon_a14. The other reasons are left out; most of them are Android ending empty "
                 "processes. The logs rotate and do not record every event, so no row is not evidence that nothing "
                 "happened; Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 95 rows",
            "cookbook_a11": "Android 11 | 150 rows",
            "s20fe_a13": "Android 13 | 219 rows",
            "samsungs20_a13": "Android 13 | 220 rows",
            "sharon_a13": "Android 13 | 168 rows",
            "sharon_a14": "Android 14 | 118 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "trash-2",
    },
    "samsungEwlogdForegroundServices": {
        "name": "Samsung ewlogd - Foreground Services",
        "description": "Foreground services started and stopped, with the app and service name, from the Samsung "
                       "ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Device Activity",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen in the log files of four of the six images. Rows come from the "
                 "am_foreground_service_start and am_foreground_service_stop events "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/am/ActiveServices.java#L8146-L8171). "
                 "A foreground service is work an app keeps running, for which Android requires a notification, such "
                 "as a call or navigation, and the service's name often says which. On anne_a15 and sharon_a14 most "
                 "rows are of one System UI service, named EdgeLightingForegroundService. Duration is the time "
                 "Android logged for the service at its stop, and is blank on starts. The service's name is the "
                 "developer's, and a service can start without the user. Android User was 0 on every row on "
                 "anne_a15, s20fe_a13, sharon_a13 and sharon_a14. cookbook_a11 has no such events. The logs rotate "
                 "and do not record every event, so no row is not evidence that nothing happened; Samsung ewlogd - "
                 "Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 2956 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "s20fe_a13": "Android 13 | 105 rows",
            "samsungs20_a13": "Android 13 | 397 rows",
            "sharon_a13": "Android 13 | 5206 rows",
            "sharon_a14": "Android 14 | 3852 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "samsungEwlogdContactCounts": {
        "name": "Samsung ewlogd - Contact and Call Log Counts",
        "description": "Number of contacts, call log entries and message log entries each time one changed, from a "
                       "summary in the Samsung ewlogd events log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-20",
        "last_update_date": "2026-12-20",
        "requirements": "Python 3.14 or later, or the zstd package",
        "category": "Calls & Contacts",
        "notes": "Read from the events buffer in the ewlog files under log/ewlogd on the data partition. The format "
                 "was described by Josh Hickman "
                 "(https://thebinaryhick.blog/2026/12/19/samsung-logs-starting-from-zero/), who reports finding no "
                 "public Samsung documentation of it. Timestamp is the record's own time in UTC. Recorded UTC Offset "
                 "is the one stored with the chunk that holds the record; logs of the older form (cookbook_a11 and "
                 "sharon_a13) store none, and there the Recorded UTC Offset column is blank on every row. The post "
                 "reports that a zero offset, shown here as +00:00, is also stored when the phone had not yet "
                 "determined the time or its zone. A record written while the clock was wrong can carry a date years "
                 "off, seen in the log files of four of the six images. The content_query_sample events hold a "
                 "summary written under the user ID that Samsung's contacts provider shares with three other system "
                 "packages. A row is added when a count, the account list or the log type list differs from the "
                 "summary before it for that Android user, and the Previous columns hold the earlier numbers. No "
                 "Samsung documentation of the summary was found, so the last one was compared with contacts2.db and "
                 "calllog.db, read with their write-ahead logs. On cookbook_a11, samsungs20_a13 and sharon_a13 "
                 "Contacts equals the rows of the contacts table, and each account's number equals its raw contacts "
                 "not in trash. The trash count was compared on cookbook_a11 (0) and sharon_a13 (1) and agreed. The "
                 "call log counts by log type equal calllog.db on samsungs20_a13 and sharon_a13. On s20fe_a13 the "
                 "summary and both databases were empty. On cookbook_a11 the last summary counts 398 call log "
                 "entries and calllog.db holds 82, with the table's row ID sequence also at 398, so entries were "
                 "removed after that summary. A lower number than before does not say who or what removed the "
                 "entries. The older form of the summary (cookbook_a11) spells out contacts, data, accounts and "
                 "calls, and the newer form shortens the same words. Contact Accounts lists, as logged, each "
                 "account's type, a number in parentheses that equals the account's row ID in contacts2.db on the "
                 "three images compared, and its count. Contacts in Trash is blank when the summary does not name "
                 "any. Call Entries and Message Entries add up the call log's entries by log type; which types are "
                 "calls and which are messages comes from Samsung's contacts provider, as given in the notes of "
                 "ALEAPP's Call logs artifact. Log Types is the list as logged, and types in neither group appear "
                 "only there. Message entries are those of the call log database, not of the messages app. Android "
                 "user 150, seen on cookbook_a11 and samsungs20_a13, logged only zeros. On s20fe_a13 Call Entries "
                 "was 0 on every row, and on s20fe_a13 and sharon_a13 Android User was 0 on every row. anne_a15 and "
                 "sharon_a14 have no such events. The logs rotate and do not record every event, so no row is not "
                 "evidence that nothing happened; Samsung ewlogd - Log Files shows the period each log covers.",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 88 rows",
            "s20fe_a13": "Android 13 | 4 rows",
            "samsungs20_a13": "Android 13 | 17 rows",
            "sharon_a13": "Android 13 | 47 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "falken_a326u_a13": "Android 13 | 0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
        },
        "paths": ('*/log/ewlogd/ewlog*',),
        "output_types": "standard",
        "artifact_icon": "users",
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
_NOTIFICATION_ENQUEUE, _NOTIFICATION_CLICKED, _NOTIFICATION_ACTION, _NOTIFICATION_CANCELED = 2750, 27520, 27521, 27530
_DEVICE_IDLE, _STREAM_DEVICES, _NTP_SUCCESS, _NTP_FAILURE = 34000, 40001, 50080, 50081
# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/services/core/java/com/android/server/am/EventLogTags.logtags
_PROC_START, _USER_STATE = 30014, 30051
_KILL, _SERVICE_START, _SERVICE_STOP = 30023, 30100, 30102
_NOTIFICATION_ALERT, _NOTIFICATION_ADJUSTED, _VOLUME_CHANGED, _MENU_ITEM = 27532, 27535, 40000, 50000
_QUERY_SAMPLE, _INPUT_INTERACTION = 52002, 62000
# https://android.googlesource.com/platform/frameworks/opt/telephony/+/52d0b0676df388247e4399ef7b14695018519335/src/java/com/android/internal/telephony/EventLogTags.logtags#81
_RAT_SWITCHED = 50123
# https://android.googlesource.com/platform/packages/apps/Settings/+/9bbd0af7052326fd01be2d4429592c96818de2bf/src/com/android/settings/EventLogTags.logtags#5
_LOCK_SCREEN_TYPE = 90200
_BACKUP_EVENTS = {
    2821: 'Backup started', 2822: 'Backup transport failure', 2823: 'App data backup failed',
    2824: 'App data backed up', 2825: 'Backup finished', 2829: 'Backup over quota', 2830: 'Restore started',
    2831: 'Restore transport failure', 2832: 'App data restore failed', 2833: 'App data restored',
    2834: 'Restore finished', 2840: 'Full backup of app started', 2841: 'Full backup of app failed',
    2842: 'Full backup transport failure', 2843: 'Full backup of app finished', 2844: 'Full restore of app',
    2845: 'Full backup over quota', 2846: 'Full backup canceled'}
# sysui_multi_action: a list of numbers and values in turn, 757 the category, 758 the type, 759 the subtype
# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/proto/src/metrics_constants/metrics_constants.proto
_MULTI_ACTION = 524292
_CATEGORY, _TYPE, _SUBTYPE, _PACKAGE, _LATENCY = 757, 758, 759, 806, 1359
_OPEN, _SUCCESS, _FAILURE = 1, 10, 11
_BOUNCER, _BIOMETRIC_AUTH, _CAMERA_EVENT = 197, 1697, 1032
_PAGE_CONTEXT, _PREFERENCE_NAME, _PREFERENCE_VALUE, _TILE_VALUE = 833, 854, 1089, 928
_PERMISSION_EVENTS = {1242: 'Requested', 1243: 'Granted', 1244: 'Denied', 1245: 'Revoked'}
_PERMISSION = 1241
_WIFI_CONNECT, _BLUETOOTH_TOGGLE, _BUILD_NUMBER, _PREFERENCE_CHANGE, _UNINSTALL, _TILE_CLICK = 135, 159, 848, 853, 872, 925
_SETTINGS_PAGES = {
    10: 'Choose account', 11: 'Manage accounts', 20: 'App info', 24: 'Bluetooth', 27: 'Choose screen lock',
    28: 'Choose screen lock password', 29: 'Choose screen lock pattern', 30: 'Confirm password', 31: 'Confirm pattern',
    35: 'Settings main page', 37: 'Data usage', 38: 'Date and time', 39: 'Developer options', 40: 'About phone',
    41: 'IMEI information', 43: 'SIM status', 44: 'Status', 46: 'Display', 53: 'App battery usage', 65: 'Manage apps',
    76: 'Do not disturb', 103: 'Wi-Fi', 110: 'Wireless', 336: 'Sound', 344: 'Languages', 351: 'Special app access',
    613: 'Bluetooth dialog', 849: 'Wi-Fi network details', 1009: 'Bluetooth device details',
    1222: 'USB debugging dialog', 1312: 'Default USB configuration'}
_TILES = {112: 'Airplane mode', 113: 'Bluetooth', 115: 'Mobile data', 118: 'Do not disturb', 119: 'Flashlight',
          120: 'Hotspot', 122: 'Location', 123: 'Rotation lock', 126: 'Wi-Fi'}
# Keys logged together while a page opened, so not a sign of a change
_PAGE_LOAD_KEYS = {
    'window_animation_scale', 'transition_animation_scale', 'animator_duration_scale', 'simulate_color_space',
    'select_logd_size', 'app_process_limit', 'ingress_rate_limit', 'autofill_logging_level', 'privacy', 'metered',
    'eap_sim_select', 'security_settings'}
_MULTI_ACTIONS = {_BOUNCER, _BIOMETRIC_AUTH, _CAMERA_EVENT, _WIFI_CONNECT, _BLUETOOTH_TOGGLE, _BUILD_NUMBER,
                  _PREFERENCE_CHANGE, _UNINSTALL, _TILE_CLICK, *_PERMISSION_EVENTS, *_SETTINGS_PAGES}
_EVENT_TAGS = {_NEW_INTENT, _CREATE_ACTIVITY, _SET_RESUMED, _KEYGUARD, _BATTERY_STATUS, _SCREEN_TOGGLED,
               _INTERCEPT_POWER, _BOOT_START, _NOTIFICATION_ENQUEUE, _NOTIFICATION_CLICKED, _NOTIFICATION_ACTION,
               _NOTIFICATION_CANCELED, _DEVICE_IDLE, _STREAM_DEVICES, _NTP_SUCCESS, _NTP_FAILURE, _PROC_START,
               _USER_STATE, _RAT_SWITCHED, _LOCK_SCREEN_TYPE, _MULTI_ACTION, _KILL,
               _SERVICE_START, _SERVICE_STOP, _NOTIFICATION_ALERT, _NOTIFICATION_ADJUSTED, _VOLUME_CHANGED, _MENU_ITEM,
               _QUERY_SAMPLE, _INPUT_INTERACTION, *_BACKUP_EVENTS}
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
        value = _event_value(payload, 4)[0] if len(payload) > 4 else []   # some events carry no value
        if tag == _MULTI_ACTION:
            value = dict(zip(value[::2], value[1::2]))
            if value.get(_CATEGORY) not in _MULTI_ACTIONS:
                return None
            return tag, value
    except (ValueError, IndexError, TypeError, struct.error):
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
        except (AttributeError, IndexError, TypeError, ValueError):   # an event with fewer or other values than the ones known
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
        if entry.tag == _MULTI_ACTION:
            category, kind = entry.message[_CATEGORY], entry.message.get(_TYPE)
            if category == _BOUNCER and kind == _OPEN:
                return 'Passcode screen shown', 'sysui_multi_action', 'BOUNCER'
            if category == _BIOMETRIC_AUTH and kind in (_SUCCESS, _FAILURE):
                source = {0: 'Fingerprint', 1: 'Face', 2: 'Iris'}.get(entry.message.get(_SUBTYPE), 'Biometric')
                return (f"{source} {'matched' if kind == _SUCCESS else 'not matched'} (lock screen)",
                        'sysui_multi_action', 'BIOMETRIC_AUTH')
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


def _null(value):
    return '' if value in ('NULL', 'null') else value


# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/service/notification/NotificationListenerService.java#L229-L280
_REMOVAL_REASONS = dict(enumerate((
    'Click', 'Canceled by user', 'Canceled by user (clear all)', 'Error', 'Package changed', 'User stopped',
    'Package banned', 'App canceled', 'App canceled all', 'Listener canceled', 'Listener canceled all',
    'Group summary canceled', 'Group optimization', 'Package suspended', 'Profile turned off', 'Unautobundled',
    'Channel banned', 'Snoozed', 'Timeout', 'Channel removed', 'App data cleared', 'Assistant canceled',
    'Lockdown'), 1))
# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/core/java/android/app/Notification.java#L3531-L3537
_NOTIFICATION = re.compile(r'(?s)Notification\(channel=(.*?) shortcut=(.*?) contentView=(.*)')
_KEY_TAG = re.compile(r'(?s)(.*)\|\d+(?:\|[^|]*)?')


def _notification_key(key):
    """Package, ID, tag and Android user of a StatusBarNotification key: user|package|id|tag|uid, and a group key
    after it on some group summaries."""
    user, package, number, rest = key.split('|', 3)
    tag = _KEY_TAG.fullmatch(rest)
    return package, number, _null(tag[1] if tag else rest), user


@artifact_processor
def samsungEwlogdNotifications(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Event', 'App', 'Removal Reason', 'Channel',
                    'Category', 'Shortcut', 'Notification ID', 'Tag', 'Android User', 'Log File')
    events = {_NOTIFICATION_CLICKED: 'Tapped', _NOTIFICATION_ACTION: 'Button tapped', _NOTIFICATION_CANCELED: 'Removed'}

    def select(entry):
        values = entry.message
        if entry.tag == _NOTIFICATION_ENQUEUE:
            package, number, tag, user, text, status = values[2:8]
            match = _NOTIFICATION.match(text)
            channel, shortcut, rest = match.groups() if match else ('', '', '')
            # publicVersion is a second notification inside the text, with a category of its own
            category = re.search(r' category=(\S+)', rest.partition(' publicVersion=')[0])
            event = {0: 'Posted', 1: 'Updated'}.get(status, f'Status {status}')
            return (event, package, '', _null(channel), category[1] if category else '', _null(shortcut), number,
                    _null(tag), user)
        if entry.tag == _NOTIFICATION_ALERT:
            how = [name for name, given in zip(('vibration', 'sound', 'light'), values[1:4]) if given == 1]
            if not how or not all(given in (0, 1) for given in values[1:4]):
                return None
            package, number, tag, user = _notification_key(values[0])
            return f"Alerted ({', '.join(how)})", package, '', '', '', '', number, tag, user
        if entry.tag in events:
            package, number, tag, user = _notification_key(values[0])
            reason = values[1] if entry.tag == _NOTIFICATION_CANCELED else ''
            return (events[entry.tag], package, _REMOVAL_REASONS.get(reason, reason), '', '', '', number,
                    tag, user)
        return None

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdUserStates(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'State', 'Android User', 'Log File')
    states = {0: 'Booting', 1: 'Started, storage locked', 2: 'Unlocking', 3: 'Unlocked', 4: 'Stopping', 5: 'Shutdown'}

    def select(entry):
        if entry.tag != _USER_STATE:
            return None
        user, state = entry.message[:2]
        return states.get(state, f'State {state}'), user

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdPermissions(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'App', 'Permission', 'Event', 'Log File')

    def select(entry):
        event = entry.tag == _MULTI_ACTION and _PERMISSION_EVENTS.get(entry.message[_CATEGORY])
        return (entry.message.get(_PACKAGE, ''), entry.message.get(_PERMISSION, ''), event) if event else None

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


def _settings_entry(entry):
    if entry.tag == _LOCK_SCREEN_TYPE:
        return 'Lock type chosen', 'Screen lock', entry.message[0]
    if entry.tag != _MULTI_ACTION:
        return None
    values = entry.message
    category = values[_CATEGORY]
    if category in _SETTINGS_PAGES:
        if values.get(_TYPE) == _OPEN and _PAGE_CONTEXT in values:
            return 'Page opened', _SETTINGS_PAGES[category], ''
        return None
    if category == _PREFERENCE_CHANGE:
        key = str(values.get(_PREFERENCE_NAME, ''))
        if key.rpartition('/')[2] in _PAGE_LOAD_KEYS:
            return None
        return 'Preference set', key, values.get(_PREFERENCE_VALUE, '')
    if category == _TILE_CLICK:
        tile = values.get(_SUBTYPE)
        return ('Quick Settings tile tapped', _TILES.get(tile, f'Tile {tile}'),
                {0: 'Off before the tap', 1: 'On before the tap'}.get(values.get(_TILE_VALUE), ''))
    if category == _BUILD_NUMBER:
        return 'Build number tapped', 'Build number', ''
    if category == _BLUETOOTH_TOGGLE:
        switched = values.get(_SUBTYPE, '')
        return 'Bluetooth switched in Settings', 'Bluetooth', {0: 'Off', 1: 'On'}.get(switched, switched)
    if category == _WIFI_CONNECT:
        saved = {0: 'Not a saved network', 1: 'Saved network'}
        return 'Connect to Wi-Fi network tapped', 'Wi-Fi', saved.get(values.get(_SUBTYPE), '')
    if category == _UNINSTALL:
        return 'Uninstall tapped in App info', 'App info', ''
    return None


@artifact_processor
def samsungEwlogdSettings(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Event', 'Item', 'Value', 'Log File')
    data_list, sources = _rows(context, _settings_entry)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdCamera(context):
    data_headers = (('Logged Time', 'datetime'), 'Recorded UTC Offset', 'Client', 'Camera', ('Duration (ms)', 'number'),
                    'Log File')
    cameras = {0: 'Back', 1: 'Front', 2: 'External'}

    def select(entry):
        if entry.tag != _MULTI_ACTION or entry.message[_CATEGORY] != _CAMERA_EVENT:
            return None
        camera = entry.message.get(_SUBTYPE)
        return entry.message.get(_PACKAGE, ''), cameras.get(camera, camera), entry.message.get(_LATENCY, '')

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/media/java/android/media/AudioSystem.java#L977-L1056
_AUDIO_DEVICES = {
    0x1: 'Earpiece', 0x2: 'Speaker', 0x4: 'Wired headset', 0x8: 'Wired headphones', 0x10: 'Bluetooth SCO',
    0x20: 'Bluetooth SCO headset', 0x40: 'Bluetooth SCO car kit', 0x80: 'Bluetooth A2DP',
    0x100: 'Bluetooth A2DP headphones', 0x200: 'Bluetooth A2DP speaker', 0x400: 'HDMI', 0x800: 'Analog dock',
    0x1000: 'Digital dock', 0x2000: 'USB accessory', 0x4000: 'USB device', 0x8000: 'Remote submix',
    0x4000000: 'USB headset', 0x8000000: 'Hearing aid', 0x20000000: 'Bluetooth LE headset'}


def _audio_devices(mask):
    names = [name for bit, name in _AUDIO_DEVICES.items() if mask & bit]
    other = mask & ~sum(_AUDIO_DEVICES)
    return ', '.join(names + ([f'Other (0x{other:x})'] if other else [])) or 'None'


@artifact_processor
def samsungEwlogdAudioOutput(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Stream', 'Previous Output', 'New Output',
                    'Log File')
    streams = {0: 'Voice call', 3: 'Media'}

    def select(entry):
        if entry.tag != _STREAM_DEVICES:
            return None
        stream, previous, current = entry.message[:3]
        if stream not in streams or not previous:
            return None
        return streams[stream], _audio_devices(previous), _audio_devices(current)

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdProcesses(context):
    data_headers = (('First Start', 'datetime'), ('Last Start', 'datetime'), 'Process', ('Starts', 'number'),
                    'Android User')
    files, entries = _read(context)
    starts = {}
    for entry in entries:
        if entry.tag != _PROC_START or len(entry.message) < 4:
            continue
        user, process = entry.message[0], entry.message[3]
        if isinstance(user, int) and isinstance(process, str):
            starts.setdefault((process, user), []).append(entry.time)
    data_list = [(_time(times[0]), _time(times[-1]), process, len(times), user)
                 for (process, user), times in starts.items()]
    return data_headers, data_list, '\n'.join(item.path for item in files)


@artifact_processor
def samsungEwlogdMotion(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Log File')

    files, entries = _read(context)
    data_list = [(_time(entry.time), _offset_text(entry.offset), entry.log_file) for entry in entries
                 if entry.tag == _DEVICE_IDLE and entry.message == [0, 'motion']]
    return data_headers, data_list, '\n'.join(item.path for item in files)


# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/telephony/java/android/telephony/ServiceState.java#L175-L230
_RADIO = {0: 'Unknown', 1: 'GPRS', 2: 'EDGE', 3: 'UMTS', 4: 'IS-95A', 5: 'IS-95B', 6: '1xRTT', 7: 'EVDO rev. 0',
          8: 'EVDO rev. A', 9: 'HSDPA', 10: 'HSUPA', 11: 'HSPA', 12: 'EVDO rev. B', 13: 'eHRPD', 14: 'LTE', 15: 'HSPA+',
          16: 'GSM', 17: 'TD-SCDMA', 18: 'IWLAN', 19: 'LTE CA', 20: 'NR (5G)'}


@artifact_processor
def samsungEwlogdCell(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Cell ID', 'Previous Network Type',
                    'New Network Type', 'Log File')

    def select(entry):
        if entry.tag != _RAT_SWITCHED:
            return None
        cell, previous, current = entry.message[:3]
        return '' if cell == -1 else cell, _RADIO.get(previous, previous), _RADIO.get(current, current)

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdBackups(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Event', 'Package', ('Size (bytes)', 'number'),
                    'Detail', 'Log File')

    def select(entry):
        event = _BACKUP_EVENTS.get(entry.tag)
        if not event:
            return None
        first, second = (*entry.message, '', '')[:2]
        if entry.tag in (2821, 2830):
            return event, '', '', first
        if entry.tag in (2825, 2834):
            return event, '', '', f'{first} package(s), {second} ms'
        if entry.tag in (2824, 2833):
            return event, first, second, ''
        return event, first, '', second

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdNetworkTime(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Result', ('Clock Offset (ms)', 'number'),
                    ('Round Trip (ms)', 'number'), 'Server', 'Error', 'Log File')

    def select(entry):
        if entry.tag == _NTP_SUCCESS:
            server, round_trip, offset = entry.message[:3]
            return 'Checked', offset, round_trip, server, ''
        if entry.tag == _NTP_FAILURE:
            server, error = entry.message[:2]
            return 'Failed', '', '', server, error
        return None

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


_WINDOW_ID = re.compile(r'^[0-9a-f]+ ')
# package/screen, a package alone, or either after a prefix such as Panel:
_WINDOW_APP = re.compile(r'(?:\w+:)?(android(?=/)|[A-Za-z]\w*(?:\.\w+)+)(?:/|$)')
_EVERY_TOUCH = re.compile(r'\[Gesture Monitor\]|PointerEventDispatcher|com\.android\.systemui\.\S*[wW]allpaper|<none>')


@artifact_processor
def samsungEwlogdTouches(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'App', 'Window', 'Log File')

    def select(entry):
        if entry.tag != _INPUT_INTERACTION:
            return None
        names = [_WINDOW_ID.sub('', name.strip())
                 for name in entry.message[0].removeprefix('Interaction with: ').split(' (server), ')]
        names = [name for name in names if name and not _EVERY_TOUCH.match(name)]
        apps = dict.fromkeys(match[1] for match in map(_WINDOW_APP.match, names) if match)
        return (', '.join(apps), ', '.join(names)) if names else None

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdSuggestedReplies(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'App', 'Suggested Replies', 'Notification ID',
                    'Tag', 'Android User', 'Log File')

    def select(entry):
        if entry.tag != _NOTIFICATION_ADJUSTED or entry.message[1] != 'key_text_replies':
            return None
        package, number, tag, user = _notification_key(entry.message[0])
        return package, entry.message[2], number, tag, user

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdMenuItems(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Title', 'Log File')

    def select(entry):
        if entry.tag != _MENU_ITEM:
            return None
        return (entry.message[1],)

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


# https://github.com/aosp-mirror/platform_frameworks_base/blob/299fe6f5d6fc6f1af7c3411dcf4e5efdf7217368/media/java/android/media/AudioSystem.java#L80-L108
_STREAMS = ('Voice call', 'System', 'Ring', 'Media', 'Alarm', 'Notification', 'Bluetooth SCO', 'System enforced', 'DTMF',
            'Text to speech', 'Accessibility', 'Assistant')


@artifact_processor
def samsungEwlogdVolume(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Volume', ('Previous Level', 'number'),
                    ('New Level', 'number'), ('Highest Level', 'number'), 'Caller', 'Log File')

    def select(entry):
        if entry.tag != _VOLUME_CHANGED:
            return None
        stream, previous, current, highest, caller = entry.message[:5]
        return _STREAMS[stream] if 0 <= stream < len(_STREAMS) else stream, previous, current, highest, caller

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


_STOP_REASON = re.compile(r'stop (\S+) due to (.*)')
_STOP_EVENTS = {'deletePackageX': 'App removed', 'pkg removed': 'Package removed or replaced', 'clear data': 'App data cleared',
                'clearApplicationUserData': 'App data cleared', 'installPackageLI': 'App installed or updated'}


@artifact_processor
def samsungEwlogdAppStops(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Event', 'App', 'Process', 'Reason',
                    'Android User', 'Log File')

    def select(entry):
        if entry.tag != _KILL:
            return None
        user, _, process, _, reason = entry.message[:5]
        if reason == 'remove task':
            return 'Task removed', process.partition(':')[0], process, reason, user
        stop = _STOP_REASON.fullmatch(reason)
        if not stop:
            return None
        event = 'Force stopped' if stop[2].startswith('from pid ') else _STOP_EVENTS.get(stop[2])
        return (event, stop[1], process, reason, user) if event else None

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


@artifact_processor
def samsungEwlogdForegroundServices(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', 'Event', 'App', 'Service',
                    ('Duration (ms)', 'number'), 'Android User', 'Log File')

    def select(entry):
        if entry.tag not in (_SERVICE_START, _SERVICE_STOP):
            return None
        app, _, service = entry.message[1].partition('/')
        stopped = entry.tag == _SERVICE_STOP
        return ('Stopped' if stopped else 'Started', app, service, entry.message[8] if stopped else '',
                entry.message[0])

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources


_CONTACT_STATE = re.compile(r'(?s)\[CONTACT con(?:tacts)?\((\d+)\) dat(?:a)?\((\d+)\) acc(?:ounts)?\(\{(.*?)\}\)'
                            r'(.*?) calls\(\[(.*?)\]\).*? (?:uId|userId)\((\d+)\)')
_TRASH = re.compile(r'trash\((?:in_trash\()?(\d+)\)')
_LOG_TYPE = re.compile(r'logtype:(\d+) cnt:(\d+)')
# Named in the notes of the Call logs artifact (calllog.py), from Samsung's contacts provider
_CALL_TYPES = {100, 110, 150, 500, 800, 900, 950, 1000, 1050, 1100, 1150, 1350, 1400, 1450, 1500}
_MESSAGE_TYPES = {200, 250, 300, 350, 1250, 1300}


@artifact_processor
def samsungEwlogdContactCounts(context):
    data_headers = (('Timestamp', 'datetime'), 'Recorded UTC Offset', ('Contacts', 'number'),
                    ('Previous Contacts', 'number'), ('Call Entries', 'number'), ('Previous Call Entries', 'number'),
                    ('Message Entries', 'number'), ('Previous Message Entries', 'number'), ('Contacts in Trash', 'number'),
                    'Contact Accounts', 'Log Types', 'Android User', 'Log File')
    last = {}

    def select(entry):
        match = entry.tag == _QUERY_SAMPLE and _CONTACT_STATE.search(entry.message[0])
        if not match:
            return None
        contacts, _, accounts, more, logs, user = match.groups()
        trash = _TRASH.search(more)
        trash = int(trash[1]) if trash else ''
        types = [(int(kind), int(count)) for kind, count in _LOG_TYPE.findall(logs)]
        counts = (int(contacts), sum(count for kind, count in types if kind in _CALL_TYPES),
                  sum(count for kind, count in types if kind in _MESSAGE_TYPES))
        before, last[user] = last.get(user), (counts, trash, accounts, logs)
        if before == last[user]:
            return None
        old = before[0] if before else ('', '', '')
        return counts[0], old[0], counts[1], old[1], counts[2], old[2], trash, accounts, logs, user

    data_list, sources = _rows(context, select)
    return data_headers, data_list, sources
