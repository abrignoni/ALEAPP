__artifacts_v2__ = {
    "bugreport_device_policy_admins": {
        "name": "Bug Report - Device Policy Admins",
        "description": "The Enabled Device Admins entries of each Android user in the device_policy dump of an Android bug "
                       "report text, with the admin component, uid, declared policies and the password and lock values as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per admin component printed under an Enabled Device Admins (User N, provisioningState: P) "
                 "heading of the device_policy service dump. Admin Component is the component as printed (package, a "
                 "slash and the class); Package is the part before the slash. Declared Policies are the lines "
                 "printed under policies: for the entry, in the order printed, and are the platform's own policy "
                 "names. Password Quality (as stored), Minimum Password Length, Max Failed Passwords For Wipe, "
                 "Encryption Requested, Disabled Keyguard Features (as stored), Network Logging, VPN Package and VPN "
                 "Lockdown (the mAlwaysOnVpnPackage and mAlwaysOnVpnLockdown values), Is Parent and Common Criteria "
                 "Mode are the values printed on the entry (null stays null; the two hexadecimal or numeric values "
                 "are not decoded). Source Dir is the first sourceDir= line in the application info of the entry and "
                 "is empty where the entry prints none (the Motorola entry prints no application info). A row says "
                 "that the device policy service listed the component as an enabled admin with the printed declared "
                 "policies; it does not say what the admin did, and a declared policy is not an action taken. Device "
                 "owner and profile owner entries are rows of Bug Report - Device and Profile Owners.\n"
                 "The two Android 10 reports (Huawei and the Transsion-brand phone) print the heading with no admin "
                 "under it, so the table is empty for them, which says nothing about the device. The dump is the "
                 "state when it ran. Not read: the eas it policies, the device admin info block, the keys of the "
                 "entry that are not shown here (for example the cross profile lists) and the per-user keys printed "
                 "after the entries.\n"
                 "Evidence tiers. Data-proven on three of five real bug reports: a Samsung A-series phone (1 row) "
                 "and a Samsung S-series phone (1 row) on Android 16 and a Motorola phone on Android 15 (1 row, user "
                 "11), each equal to a count of admin component lines in the raw text; none on the two Android 10 "
                 "reports, which print none. Test Only, Is Parent, Common Criteria Mode, Password Quality, Minimum "
                 "Password Length, Max Failed Passwords For Wipe, Encryption Requested, Disabled Keyguard Features, "
                 "Network Logging and the two VPN columns held one value on all three rows. Not examined: Android "
                 "11, 12 and 14, an entry for a device owner, a second admin for one user, other vendors. Control "
                 "characters in a value read from the report text are shown as spaces.\n"
                 "On the corpus the run gave s20fe_a13 1 row; samsungs20_a13, sharon_a14 and userb2_a13 gave none. "
                 "An independent count of the raw text gave the same number.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "shield",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 1 row",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_device_policy_state": {
        "name": "Bug Report - Device and Profile Owners",
        "description": "The Device Owner and Profile Owner entries in the device_policy dump of an Android bug report "
                       "text: the admin app that manages the device or a user, as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per name and value line of a Device Owner or Profile Owner entry of the device_policy "
                 "service dump. Group is the heading of the entry. User is the user printed in a Profile Owner "
                 "heading; it is empty for a Device Owner, whose user is a User ID row. Name and Value are as "
                 "printed (Value is empty where the line has none): OwnersData.java (platform/frameworks/base, "
                 "android-16.0.0_r1, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/99b01a65cc4c104933788b3143285ab6bae65827/services/devicepolicy/java/com/android/server/devicepolicy/OwnersData.java#L631-L635) "
                 "prints admin, package and isOrganizationOwnedDevice for each owner, and a User ID line under "
                 "Device Owner.\n"
                 "An owner entry says that the named app held that management role when the dump ran. It does not "
                 "say who set it or what it did. No row means that no owner entry was found in the text. It does not "
                 "show that the device had no owner. The other lines of the dump are not shown in this table.\n"
                 "A Motorola report on Android 15 printed a Profile Owner entry for user 11. A Device Owner entry "
                 "was not seen on a real report and is tested on constructed text. None of the images in sample_data "
                 "prints an owner entry. Control characters in a value read from the report text are shown as "
                 "spaces.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "shield",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_device_policies": {
        "name": "Bug Report - Device Policies",
        "description": "The Local Policies and Global Policies of the device_policy dump of an Android bug report text, with the "
                       "policy key, the admin, the value each admin set and the resolved value as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per admin printed under Per-admin Policy of a policy, or one row for a policy that prints "
                 "null there. Scope is Local (User holds the user printed above the policy) or Global (User is "
                 "empty). Policy Key is the key type and key as printed. Admin Package and Admin Authorities come "
                 "from the EnforcingAdmin text; Admin Value is the value line printed under it. Resolved Mechanism "
                 "is the word in brackets after Resolved Policy (for example MostRestrictive, MostRecent) and "
                 "Resolved Value the line under it, empty where null is printed. The words and values are the "
                 "platform's own and are not decoded. A row says what the policy engine printed; it does not say "
                 "when the policy was set or why.\n"
                 "Entries under Local Policies or Global Policies were seen on two Samsung Android 16 reports only. "
                 "The emulator and Motorola reports print both headings with no entry and the two Android 10 reports "
                 "do not print them. An empty table says nothing about the device. The policy size limit lines are "
                 "not read.\n"
                 "Evidence tiers. Data-proven on two real Android 16 bug reports (Samsung A-series 1 row, Samsung "
                 "S-series 3 rows). Not examined: other Android versions and vendors, a policy with more than one "
                 "admin and a policy value other than an integer. Control characters in a value read from the report "
                 "text are shown as spaces.\n"
                 "On the corpus none of s20fe_a13, samsungs20_a13, sharon_a14 and userb2_a13 gave a row; the "
                 "device_policy dump of s20fe_a13 (Android 13) prints no Local Policies or Global Policies section "
                 "(its admin's declared policies are in Bug Report - Device Policy Admins).\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "shield",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_lock_settings_users": {
        "name": "Bug Report - Lock Settings Users",
        "description": "The credential state of each Android user in the lock_settings dump of an Android bug report text, with "
                       "the protector ids, the last change time, the credential type and the counters as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per User N entry of the lock_settings service dump. The Android 14 and later layout (User "
                 "State) prints Protector ID, LSKF last changed with the previous protector, Backup protector, SI "
                 "Checker, Secure Mode, SID, Quality, CredentialType, SeparateChallenge, Metrics and failed attempt; "
                 "the Android 10 layout prints only SP Handle and SID. A key this reader does not know is kept in "
                 "Other as name: value. The hexadecimal ids are as printed. Credential Type is the word the platform "
                 "prints (for example PIN); the dump does not print the credential, a hash of it or its length. "
                 "Quality and Secure Mode are the printed numbers (as stored). Last Changed As Printed is a device "
                 "wall-clock time without a zone; Last Changed (UTC) converts it with the zone shown in Bug Report - "
                 "Device Facts and is empty, with a Time Note, where the report records no zone or the time was not "
                 "set. Backup Protector keeps its own printed times (1970-01-01 when not set). The Android 13 "
                 "layout (s20fe_a13) prints Last changed, read like LSKF last changed; there the time is followed by "
                 "a number in parentheses, which is kept in Last Changed As Printed and not decoded, and Last "
                 "Changed (UTC) is taken from the time before it.\n"
                 "A row says what the lock settings service printed when the dump ran. It does not say how the "
                 "credential was chosen or whether a screen lock is on: a Credential Type of PIN is the printed "
                 "word. The log of credential enrollments and verifications that the Samsung reports print is in Bug "
                 "Report - Lock Settings Log.\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, "
                 "Huawei and a Transsion-brand phone on Android 10, Motorola on Android 15): 1, 1, 1, 1 and 2 rows "
                 "(the Motorola report lists users 0 and 11), each equal to a count of User N lines in the raw text. "
                 "The two Android 10 reports print the short layout, so Protector ID, Last Changed and Credential "
                 "Type are empty for them. Not examined: Android 11 and 12, other vendors, a user with a pattern or "
                 "password credential.\n"
                 "On the corpus the run gave s20fe_a13 1 row, whose Last changed time is the unset 1970-01-01 time, "
                 "so Last Changed (UTC) is empty with the not set note; samsungs20_a13, sharon_a14 and userb2_a13 "
                 "gave none. Not compared with a second count.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "lock",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 1 row",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 1 row",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 1 row",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 1 row",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_lock_settings_log": {
        "name": "Bug Report - Lock Settings Log",
        "description": "The Enroll entries and the per-user Verify entries of the LSSLog of the lock_settings dump of an "
                       "Android bug report text, which by their wording are credential enrollments and unlock attempts, "
                       "with the time, message and detail lines as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per timestamped entry of the LSSLog part of the lock_settings service dump, which Samsung "
                 "prints, that sits in the Enroll part and starts with Enroll, or sits in the Verify part and starts "
                 "with User and a user number. Those are the messages of a credential enrollment and of an unlock "
                 "attempt or its result, by the wording of two Samsung Android 16 reports. Verify entries about the "
                 "password file list (PWFilelist, list updated) and the other parts of the log (Events, Restore, "
                 "Keyguard, Summary, KeystoreErr, Unknown) are left out. State is the part the entry sits in. "
                 "Message is the first line as printed after the time; Detail joins the lines that follow it and are "
                 "not call stack frames (up to 50 lines, 1,000 characters) with ' | '; Stack Frames counts the call "
                 "stack lines, which are not listed. Time As Printed has no zone. Time (UTC) reads it as device "
                 "local time in the zone shown in Bug Report - Device Facts. That the service prints local time is "
                 "not established here. For a time printed without a year it uses the latest year, the one of the "
                 "report or the one before, that does not put the time more than a day after the report time. It is "
                 "empty, with a Time Note, where the report records no time or zone. The numbers in square brackets "
                 "are not decoded.\n"
                 "The wording (for example INCORRECT_KEY, PIN Fail) is as printed. A row does not say who was "
                 "entering what, or why. How many entries the log keeps is not established here, so an attempt that "
                 "is not listed says nothing about whether it happened.\n"
                 "The Lock Settings log of s20fe_a13 holds three entries, none of them an enrollment or an attempt, "
                 "and the other images print no such log. Control characters in a value read from the report text "
                 "are shown as spaces.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "lock",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_biometric_statistics": {
        "name": "Bug Report - Biometric Statistics",
        "description": "The statistics JSON of the fingerprint and face service dumps of an Android bug report text, with the "
                       "counters of each print entry as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per entry of the prints list in the {\"service\": ...} line of the fingerprint and face "
                 "service dumps. Service is the dump (fingerprint or face); Sensor ID and Provider come from the "
                 "Dumping for sensorId line (empty on the Android 10 layout, which prints none); Provider Service is "
                 "the service text of the JSON line. ID (as printed) is the id of the entry; in the tested reports "
                 "it matches a user id listed in the same report (0, and 11 on the Motorola phone). Count, Accept, "
                 "Reject, Quality, Acquire, Lockout and Permanent Lockout and the Crypto counters are the numbers "
                 "printed and are not decoded; a counter the line does not print is empty, and a key this reader "
                 "does not know is kept in Other Counters. HAL Deaths is the number printed after HAL deaths since "
                 "last reboot (or HAL Deaths). Count is a number the platform prints for the entry; the dump holds "
                 "no biometric template or image.\n"
                 "The counters accumulate in the service since its start or since the platform last reset them, so a "
                 "count of 0 is not a statement about earlier use, and a row says nothing about who was trying to "
                 "authenticate. The authentication session coordinator log of the same dumps is in Bug Report - "
                 "Biometric Authentication Events.\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, "
                 "Huawei and a Transsion-brand phone on Android 10, Motorola on Android 15): 2, 2, 1, 2 and 4 rows, "
                 "each equal to a count of id entries in the raw JSON lines. Not examined: Android 11 and 12, other "
                 "vendors, a device with more than one sensor of a kind.\n"
                 "On the corpus the run gave s20fe_a13 2 rows; samsungs20_a13, sharon_a14 and userb2_a13 gave none. "
                 "An independent count of the raw text gave the same number.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "fingerprint",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 2 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 2 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 2 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 2 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_biometric_events": {
        "name": "Bug Report - Biometric Authentication Events",
        "description": "The authentications that started or ended and the lockouts in the AuthSessionCoordinator log of "
                       "the fingerprint and face dumps of an Android bug report text, as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per authStartedFor, authEndedFor, lockOutFor or lockOutTimedFor line after the "
                 "AuthSessionCoordinator logs begin line. The names are the ones AuthSessionCoordinator.java "
                 "(platform/frameworks/base, android-16.0.0_r1, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/99b01a65cc4c104933788b3143285ab6bae65827/services/core/java/com/android/server/biometrics/sensors/AuthSessionCoordinator.java#L118-L170) "
                 "writes. Its session start and end lines (internal) and its resetLockoutFor lines name no "
                 "authentication and are left out. Service says which dump printed the line. Sequence is the number "
                 "after #. User, Sensor ID, Request ID, Biometric Strength and Was Successful are the values printed "
                 "in the parentheses and are empty where the line prints none. As Printed keeps the text after the "
                 "number (up to 300 characters). The log prints no times, so the rows can be ordered only by "
                 "Sequence.\n"
                 "Was Successful is the printed word. A row does not say who was authenticating or by what means, "
                 "and the log holds a limited number of lines. Two Samsung reports on Android 16 print the same log "
                 "in both dumps, so each line appears there once for each Service.\n"
                 "moto_g_play_2026_a16_bugreport_known_20261116 prints 14 resetLockoutFor lines in each of the "
                 "fingerprint and face dumps and no other line, and the other images in sample_data print no line of "
                 "the four kinds. Control characters in a value read from the report text are shown as spaces.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "fingerprint",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_trust_agents": {
        "name": "Bug Report - Trust Agents",
        "description": "The user entries and enabled trust agents of the trust manager dump of an Android bug report text, with "
                       "the trust state values as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per enabled trust agent of each User entry in the trust service dump, or one row for a "
                 "user entry that prints no agent (Agent is empty; Note holds the sentence the dump prints for it). "
                 "User ID, User Name, Flags (as stored) and the words in brackets (Qualifiers, for example current) "
                 "are as printed; the name is the display name of the Android user and is shown as printed, "
                 "including any invisible text-direction characters. Trust State, Trusted, Trust Managed, Device "
                 "Locked, Active Unlock Running and Strong Auth Required are the values printed after the colon "
                 "(Trust State appears on the newer layout and Trusted on the Android 10 layout, so one of them is "
                 "empty). Agent, Bound, Connected, Managing Trust and Agent Trusted are the values printed for the "
                 "agent.\n"
                 "A row records the trust manager state when the dump ran. It does not say that a trusted place or "
                 "device was set up, and the agent list is what is enabled, not what happened. The Samsung reports "
                 "print no trust service dump, so the table is empty for them. The events of the same dump are in "
                 "Bug Report - Trust Events.\n"
                 "Evidence tiers. Data-proven on three of five real bug reports (Huawei and Transsion-brand on "
                 "Android 10, 1 row each; Motorola on Android 15, 3 rows for two users), each equal to a count of "
                 "agent and user lines in the raw text; none on the two Samsung Android 16 reports. Not examined: "
                 "Android 11, 12 and 14, other vendors, a user whose agent is trusted.\n"
                 "On the corpus the run gave s20fe_a13 1 row; samsungs20_a13, sharon_a14 and userb2_a13 gave none. "
                 "Not compared with a second count.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "shield",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 1 row",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 1 row",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 2 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 1 row",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_trust_events": {
        "name": "Bug Report - Trust Events",
        "description": "The trust granted, revoked and timed out events of each user in the trust manager dump of an "
                       "Android bug report text, with the time and detail as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per GrantTrust, RevokeTrust or TrustTimeout line under Events: of a user entry in the "
                 "trust service dump. The names are the ones TrustArchive.java (platform/frameworks/base, "
                 "android-16.0.0_r1, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/99b01a65cc4c104933788b3143285ab6bae65827/services/core/java/com/android/server/trust/TrustArchive.java#L176-L194) "
                 "prints. The other events it prints (an agent connecting, stopping or dying, an agent told to "
                 "manage trust, a device policy change) are left out. Sequence is the number after # and Detail the "
                 "text after the event name. Time As Printed is month, day and clock time without a year or zone. "
                 "Time (UTC) uses the latest year, the one of the report or the one before, that does not put the "
                 "event more than a day after the report time, and converts with the zone shown in Bug Report - "
                 "Device Facts. It is empty with a Time Note where the report has no time or zone.\n"
                 "A row says that the trust service recorded that event for that user. The printed time is worked "
                 "out at dump time from the elapsed time of the event (TrustArchive.java), so it follows the clock "
                 "as it was set when the dump ran. It does not say what caused it. The platform keeps a limited "
                 "list, so an event that is not listed says nothing.\n"
                 "None of the three events was on a real report: the Events lists seen held only AgentConnected "
                 "lines or were empty, so the kept lines are tested on constructed text. Control characters in a "
                 "value read from the report text are shown as spaces.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "shield",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_adb_state": {
        "name": "Bug Report - ADB Manager State",
        "description": "The ADB manager state in the adb dump of an Android bug report text: the connected_to_adb value as "
                       "printed and the public keys the phone holds as authorized, with the comment stored in each key.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per key=value line of the ADB MANAGER STATE text of the adb service dump, and one row per "
                 "public key where user_keys or system_keys lists several. Path joins the names of the enclosing "
                 "blocks with dots (for example debugging_manager.connected_to_adb). For a key line, Value is the "
                 "base64 public key and Key Comment is the text after it, often a user name and a computer name "
                 "(user@computer). The computer that made the key writes that text, so it can be anything.\n"
                 "A key in the list says that the phone held that key when the dump ran. It does not say when the "
                 "computer was connected. In AOSP android-16.0.0_r1 (AdbDebuggingManager.java, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/99b01a65cc4c104933788b3143285ab6bae65827/services/core/java/com/android/server/adb/AdbDebuggingManager.java#L1787) "
                 "connected_to_adb prints whether the manager's thread to the adb daemon on the phone exists. It "
                 "does not say whether a computer was connected, or when. A vendor build can differ. Whether ADB "
                 "debugging is enabled is the adb_enabled row of Bug Report - Settings. The keystore value, which "
                 "holds the time of the last connection of each key, is a binary XML file printed as text. The "
                 "printing damages it, so it is not reported.\n"
                 "The two emulator reports print one user key and one system key and "
                 "moto_g_play_2026_a16_bugreport_known_20261116 prints two user keys. s20fe_a13 prints only "
                 "connected_to_adb. Control characters in a value read from the report text are shown as spaces.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "settings",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 3 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 3 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 3 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 1 row",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_vendor_guard_log": {
        "name": "Bug Report - knoxguard_service State Lines",
        "description": "The kgState lines and the lines that start with a word and blocked (ADB blocked, DO blocked) of "
                       "the knoxguard_service dump of a Samsung bug report text, as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per line of the knoxguard_service dump that prints the word kgState or starts with a word "
                 "and blocked (ADB blocked, DO blocked). Those lines were seen on two Samsung reports on Android 16. "
                 "What DO stands for is not established here. The rest of the dump, the service's own running log, "
                 "is left out. Kind is Log for a line with a time and State for the others. Tag is the text in "
                 "square brackets and Message the text after it (cut at 600 characters). For a line printed as time "
                 ": pid|tid : message, Message keeps the ids and the tag. Time As Printed has no zone. Time (UTC) "
                 "reads it as device local time in the zone shown in Bug Report - Device Facts. That the service "
                 "prints local time is not established here. It is empty, with a Time Note, where the report has no "
                 "zone or the time was not set.\n"
                 "The values are Samsung's and are shown as printed. What each kgState value means is not "
                 "established here. Nothing is masked.\n"
                 "The dump of s20fe_a13 (Android 13) prints 12 log lines, none of them of these two kinds, and the "
                 "other images print no knoxguard_service dump. Control characters in a value read from the report "
                 "text are shown as spaces.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "shield",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_file_systems": {
        "name": "Bug Report - File Systems",
        "description": "The df output (FILESYSTEMS & FREE SPACE) of an Android bug report text, with the blocks, used, "
                       "available, use percentage and mount point of each file system as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per line of the FILESYSTEMS & FREE SPACE (df) command section, after the header line. "
                 "Filesystem, 1K-blocks, Used, Available, Use% and Mounted On are as printed (the counts are in 1K "
                 "blocks as the header says; a number larger than SQLite can hold is shown as printed text). The "
                 "sizes are the state when the command ran. A line that does not have the six columns is not read "
                 "and is counted in the log of the run.\n"
                 "A row says how much space the file system reported when the report was made. It does not say what "
                 "the space holds, and a figure for a mount point that is a copy or an overlay of another is the "
                 "figure the command printed.\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, "
                 "Huawei and a Transsion-brand phone on Android 10, Motorola on Android 15): 70, 78, 41, 15 and 55 "
                 "rows, each equal to a count of lines after the header in the raw text. Not examined: Android 11 "
                 "and 12, other vendors. Control characters in a value read from the report text are shown as "
                 "spaces.\n"
                 "On the corpus the run gave s20fe_a13 186 rows (62 from the dumpState text, 62 from an "
                 "automatically generated dump, 62 from an automatically generated dump), samsungs20_a13 57 rows and "
                 "sharon_a14 126 rows; userb2_a13 gave none. An independent count of the raw text gave the same "
                 "numbers. The sharon_a14 text prints this section twice, a FILESYSTEMS & FREE SPACE (vendor) copy "
                 "run by /vendor/bin/sh -c /vendor/bin/df and the standard (df) section, so its 126 rows are 63 "
                 "lines each printed twice.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 52 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 52 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 72 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 186 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 57 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 126 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_mount_points": {
        "name": "Bug Report - Read-Write System and Removable Mounts",
        "description": "The system partitions mounted read-write and the cards or USB drives mounted in the MOUNT POINT "
                       "DUMP of an Android bug report text, with the device, file system type and options as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per line of the MOUNT POINT DUMP (mount) command section whose mount point is /, /system, "
                 "/vendor, /product, /system_ext or a folder of one of the last four and whose options hold rw, or "
                 "whose mount point is one folder under /mnt/media_rw or /storage other than emulated and self. The "
                 "first rule is based on the mounts check of MVT "
                 "(https://github.com/mvt-project/mvt/blob/420534b5211484a226fa109bfc49c7a0aecc2f84/src/mvt/android/artifacts/mounts.py), "
                 "which reports a system partition mounted read-write as a sign of root or of system modification. "
                 "MVT does not list / and matches by prefix; this module adds / and matches the mount point or a "
                 "folder under it, so /system_dlkm and /vendor_dlkm are not matched. The second is meant to find the "
                 "mounts of a card or USB drive and is tested on constructed text only. The other mounts of the "
                 "build are not listed. Device, Mount Point, FS Type and Options are as printed.\n"
                 "A row says what the mount command printed when the report was made. It does not say who mounted "
                 "the partition or when.\n"
                 "s20fe_a13, samsungs20_a13 and sharon_a14 print the section and none has such a mount. The adb bug "
                 "reports of the emulator and the Motorola phone do not print the section. Control characters in a "
                 "value read from the report text are shown as spaces.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_storage_volumes": {
        "name": "Bug Report - Removable Storage Volumes",
        "description": "The volumes and disks in the mount service dump of an Android bug report text that are not the "
                       "phone's internal storage, such as a card or USB drive, with the state, label, file system and path "
                       "as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per StorageVolume, VolumeInfo and DiskInfo entry of the mount service dump, except the "
                 "emulated volumes and the volume whose id is private, the internal storage in VolumeInfo.java "
                 "(platform/frameworks/base, android-16.0.0_r1, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/99b01a65cc4c104933788b3143285ab6bae65827/core/java/android/os/storage/VolumeInfo.java#L288). "
                 "The emulated volume of an adopted card is left out too; the card still shows as its disk and its "
                 "private volume. Kind says which entry it is. ID is the id printed. State, Path, Internal Path, "
                 "Description, Primary, Removable, Emulated, Mount Flags, Mount User ID, Disk ID, FS Type, FS UUID, "
                 "FS Label and Volume Type are the values printed with those names, empty where the entry prints "
                 "none. The rest is kept in Other Attributes as name=value.\n"
                 "A row says what the mount service listed when the dump ran. The Records part of the dump, which "
                 "names volumes seen before, is not read; it was empty in the reports examined.\n"
                 "The four reports in sample_data that print the mount service dump list only the emulated internal "
                 "volume and no disk. The other three print no such dump. The rows are tested on constructed text. "
                 "Control characters in a value read from the report text are shown as spaces.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_vold_log": {
        "name": "Bug Report - Vold Log",
        "description": "The VOLD LAST LOG lines of the mount service dump of an Android bug report text, with the time, process "
                       "and thread ids, component and message as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per line after a VOLD LAST LOG BUF#n line in the mount service dump. Buffer is the BUF "
                 "heading. Time As Printed is year/month/day-hour:minute:second followed by the label (GMT or UTC); "
                 "Time (UTC) is that time read as UTC. PID, TID, Component and Message are as printed. A line "
                 "without a time (92 rows of the Samsung A-series report and 530 of the S-series report: "
                 "continuation lines of a message) is kept with an empty time and the text as Message. The messages "
                 "are the platform's own text (for example trim and garbage collection of file systems, unmounting a "
                 "volume) and a row records that vold logged the message; it does not say why.\n"
                 "The log is a ring of lines and its times span 26 days (Samsung A-series) and about three years and "
                 "nine months (Samsung S-series) as printed. The label after the time is (GMT) or (UTC) and both "
                 "are read as UTC. Only the two Samsung reports (Android 16) print it; the other three do not, so "
                 "the table is empty for them. Evidence tiers. Data-proven on two real bug reports (Samsung A-series "
                 "3,265 rows, Samsung S-series 5,663 rows), each equal to a count of lines after the BUF heading in "
                 "the raw text. Not examined: other vendors and Android versions, a log with more than one BUF "
                 "heading. Control characters in a value read from the report text are shown as spaces.\n"
                 "On the corpus the run gave s20fe_a13 566 rows; samsungs20_a13, sharon_a14 and userb2_a13 gave "
                 "none. The 566 equals the 532 timed lines and the 34 lines without a time of its vold log.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 566 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_storage_io": {
        "name": "Bug Report - Storage IO Counters",
        "description": "The STORAGED IO INFO (storaged -u -p) output of an Android bug report text, with the counters of each "
                       "package or uid under the column names the section prints.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per line of the STORAGED IO INFO (storaged -u -p) command section after its name/uid "
                 "header. Name/UID is as printed (a package name, a shared:... uid name or a number). The ten "
                 "columns are named as the section's own header names them (fg_rchar to bg_fsync) and are shown as "
                 "printed numbers, not decoded or converted to other units; a value larger than SQLite can hold is "
                 "shown as printed text. A line that does not have ten numbers after the name is not read. The "
                 "counters accumulate for a period the dump does not state, so a row says nothing about a time "
                 "window, and a name that is not listed says nothing about whether it wrote.\n"
                 "The three lines headed I/O perf history that follow the table in the tested reports (last 24 "
                 "hours, last 7 days, last 52 weeks) are rows of Bug Report - Disk Statistics. The storaged service "
                 "dump of the same reports (three of five) prints numbers without column names and is not read.\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, "
                 "Huawei and a Transsion-brand phone on Android 10, Motorola on Android 15): 266, 275, 117, 86 and "
                 "224 rows, each equal to a count of lines after the header in the raw text. Not examined: Android "
                 "11 and 12, other vendors. Control characters in a value read from the report text are shown as "
                 "spaces.\n"
                 "On the corpus the run gave s20fe_a13 404 rows (152 from the dumpState text, 89 from an "
                 "automatically generated dump, 163 from an automatically generated dump), samsungs20_a13 156 rows "
                 "and sharon_a14 187 rows; userb2_a13 gave none. An independent count of the raw text gave the same "
                 "numbers.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 60 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 60 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 186 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 404 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 156 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 187 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_disk_statistics": {
        "name": "Bug Report - Disk Statistics",
        "description": "The diskstats service dump and the scalar lines of the mount service dump of an Android bug report text "
                       "(free space, size totals, storage totals), as item and value as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per line of the diskstats service dump other than the per-package lists (Latency, Recent "
                 "Disk Write Speed, the Data-Free, Cache-Free, System-Free and Metadata-Free lines, File-based "
                 "Encryption and the App, App Data, App Cache, Photos, Videos, Audio, Downloads, System and Other "
                 "size lines), one row per I/O perf history line printed under the storaged -u -p table (Source "
                 "Section storaged -u -p; the numbers are the platform's, most recent first, and no unit of time is "
                 "printed for each), and one row per scalar line of the mount service dump (Primary storage UUID, "
                 "Internal storage total size, CE unlocked users, System unlocked users and the sharing lines). "
                 "Source Section says which dump. Item and Value are as printed (Value keeps the units, for example "
                 "18231280K / 868525705K total = 22% free); a line of the form name = number is split at the equals "
                 "sign. The size lines carry no unit in the dump and are shown as printed. The per-package lists are "
                 "in Bug Report - Package Sizes. A row says what the service printed when the dump ran.\n"
                 "The Internal storage total size line printed a MiB figure that is not consistent with its byte "
                 "figure on the Huawei and Transsion-brand reports (Android 10); both are shown as printed.\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, "
                 "Huawei and a Transsion-brand phone on Android 10, Motorola on Android 15): 25, 25, 21, 21 and 23 "
                 "rows. Not examined: Android 11 and 12, other vendors.\n"
                 "On the corpus the run gave s20fe_a13 19 rows (14 from the dumpState text, 2 from an automatically "
                 "generated dump, 3 from an automatically generated dump), samsungs20_a13 3 rows and sharon_a14 3 "
                 "rows; userb2_a13 gave none. Not compared with a second count.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 13 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 13 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 14 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 19 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 3 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 3 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_package_sizes": {
        "name": "Bug Report - Package Sizes",
        "description": "The Package Names, App Sizes, App Data Sizes and Cache Sizes lists of the diskstats service dump of an "
                       "Android bug report text, joined by position, as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per entry of the Package Names list of the diskstats service dump, joined by position with "
                 "the same position of the App Sizes, App Data Sizes and Cache Sizes lists. Index is the position "
                 "(from 0). The sizes are the numbers printed; the dump states no unit and no user. If the lists "
                 "have different lengths the shortest is used and the run's log says so; a list cut by the "
                 "65,536-character line limit gives its complete items and the log says so. A package that is not "
                 "listed says nothing about whether it is installed.\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, "
                 "Huawei and a Transsion-brand phone on Android 10, Motorola on Android 15): 495, 629, 292, 240 and "
                 "587 rows, each equal to the number of names in the raw list and to the length of each size list. "
                 "Not examined: Android 11 and 12, other vendors, a device with a list longer than the line limit. "
                 "Control characters in a value read from the report text are shown as spaces.\n"
                 "On the corpus none of s20fe_a13, samsungs20_a13, sharon_a14 and userb2_a13 gave a row; the "
                 "diskstats dump of s20fe_a13 prints no package sizes.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 0 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_open_databases": {
        "name": "Bug Report - Open Databases",
        "description": "The Connection pool entries of the dbinfo service dump of an Android bug report text, with the process, "
                       "database path, configuration and statement counters as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per Connection pool for <path> entry of the dbinfo service dump, under the ** Database "
                 "info for pid N [process] ** heading it follows. Open, Max Connections, Total Execution Time (the "
                 "number printed, in ms on the newer layout and with no unit on the Android 10 layout), Total "
                 "Statements, Average Time Per Statement, Configuration, Read Only and Secure are as printed; WAL is "
                 "yes where the entry prints Use WAL mode; Connections and Operations Listed are counts made from "
                 "the entry (connections listed and operation lines read); a line the reader does not know is kept "
                 "in Other. A row says that the process had the database open with that pool when the dump ran. The "
                 "dump is a snapshot of the processes running at that time, so a database that is not listed says "
                 "nothing about whether it exists or was used.\n"
                 "The dbinfo dump of the Samsung S-series report was cut by the platform's 10,000 ms limit, so its "
                 "rows may be partial; this is written to the log of the run. Evidence tiers. Data-proven on five "
                 "real bug reports (Samsung A-series 210 rows and S-series 64 rows on Android 16, Huawei 219 and "
                 "Transsion-brand 151 on Android 10, Motorola 211 on Android 15), each equal to a count of "
                 "Connection pool for lines in the raw text. Not examined: Android 11 and 12, other vendors.\n"
                 "On the corpus the run gave s20fe_a13 161 rows; samsungs20_a13, sharon_a14 and userb2_a13 gave "
                 "none. An independent count of the raw text gave the same number.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 98 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 103 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 179 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 161 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_database_files": {
        "name": "Bug Report - Database Files",
        "description": "The Database files in <directory> listings of the dbinfo service dump of an Android bug report text, with "
                       "the size and the ctime, mtime and atime of each file as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per file line of a Database files in <directory>: listing of the dbinfo service dump. "
                 "Process and PID come from the ** Database info for pid N [process] ** heading above the listing. "
                 "Directory is the path printed, File Name and Size (bytes) are as printed (the size is the number "
                 "before the b). ctime, mtime and atime are the three times the line prints, as ISO text ending in "
                 "Z; each (UTC) column reads that text as UTC. The listing names, sizes and times only; the file "
                 "contents are not in a bug report. ctime is shown as the dump prints it; it is not a creation time. "
                 "A time of 1970-01-01 is shown as printed. A row records what the listing printed for a file when "
                 "the dump ran, for the processes that were running; a file that is not listed says nothing about "
                 "whether it exists.\n"
                 "The dbinfo dump of the Samsung S-series report was cut by the platform's 10,000 ms limit, so its "
                 "listings may be partial; this is written to the log of the run. The Huawei report (Android 10) "
                 "prints no file listing. Evidence tiers. Data-proven on four of five real bug reports (Samsung "
                 "A-series 1,120 rows and S-series 373 rows on Android 16, Transsion-brand 543 on Android 10, "
                 "Motorola 1,614 on Android 15), each equal to a count of file lines in the raw text. Not examined: "
                 "Android 11 and 12, other vendors.\n"
                 "On the corpus the run gave s20fe_a13 628 rows; samsungs20_a13, sharon_a14 and userb2_a13 gave "
                 "none. An independent count of the raw text gave the same number.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 577 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 558 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 985 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 628 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },
    "bugreport_platform_compat": {
        "name": "Bug Report - Platform Compat Overrides",
        "description": "The app compatibility changes in the platform_compat dump of an Android bug report text that are "
                       "overridden for named apps, with the packages and values as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-20",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per ChangeId line of the platform_compat service dump that prints packageOverrides or "
                 "rawOverrides. ChangeId lines that print no override are left out. CompatChange.java "
                 "(platform/frameworks/base, android-16.0.0_r1, "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/99b01a65cc4c104933788b3143285ab6bae65827/services/core/java/com/android/server/compat/CompatChange.java#L379-L382) "
                 "prints packageOverrides from its evaluated map and rawOverrides from its raw map.\n"
                 "A package in either list is not proof that the app was installed or used. The three rows of each "
                 "emulator report carry camera and focus change names and name 154 packages, 149 of which are not in "
                 "the package list of the same report. Where those lists come from is not established here. MVT "
                 "(https://github.com/mvt-project/mvt/blob/420534b5211484a226fa109bfc49c7a0aecc2f84/src/mvt/android/artifacts/dumpsys_platform_compat.py) "
                 "reads rawOverrides and describes it as a parser for uninstalled apps listed in this dump.\n"
                 "moto_g_play_2026_a16_bugreport_known_20261116 and s20fe_a13 print the dump with no override. "
                 "Control characters in a value read from the report text are shown as spaces.\n"
                 "Source File is shown when the rows come from more than one bug report, or from a text inside a zip "
                 "(it then names the zip member); with one plain text, that text is the source file of the "
                 "artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "settings",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 3 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip after an adb reboot (known data) | 3 rows",
            "moto_g_play_2026_a16_bugreport_known_20261116": "Android 16 | Motorola adb bugreport zip (known data) | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        },
    },}

import re
from datetime import timezone

from scripts import dumpstate_reader
from scripts import dumpstate_securitystorage as storage_reader
from scripts.ilapfuncs import artifact_processor, logfunc

_TIME_WITH_SUFFIX = re.compile(r'^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d \([^()\s]*\)$')
NOTE_NO_YEAR = ('no UTC value: the report has no time, or the text is not a month, day and clock time')


def _reports(context):
    """The bug report texts among the staged files, as (Source File label, Report) pairs."""
    return dumpstate_reader.load_reports(context.get_files_found(), context.get_relative_path, logfunc)


def _log_cuts(label, report, service, lines):
    """Say so when the platform cut a dump of ``service`` that holds the rows (or when it cut one and there are no rows)."""
    cut = [section for section in report.sections if section.kind == 'service' and section.name == service and section.timeout_ms]
    if lines:
        cut = [section for section in cut if any(section.line < number < section.end_line for number in lines)]
    if cut:
        dumpstate_reader.say_once(logfunc, f'Bug report {label}: the {service} service dump was cut by a {cut[0].timeout_ms} ms '
                                           f'timeout, the rows from it may be partial')


def _collect(context, headers, table, services, make_row):
    """``(headers, rows, source path)`` of one reader table of every report: ``make_row(report, item, label)`` builds each row."""
    rows = []
    reports = _reports(context)
    for label, report in reports:
        items = getattr(report, table, [])
        for service in services:
            _log_cuts(label, report, service, [item.line for item in items])
        rows.extend(make_row(report, item, label) for item in items)
    return dumpstate_reader.name_reports(headers, rows, reports, context.get_files_found())


def wall_time(report, text):
    """``(UTC datetime or None, note)`` for a device wall-clock time printed in the report."""
    value = str(text).strip()
    if not value:
        return None, ''
    if value in dumpstate_reader.UNSET_WALL_TIMES:
        return None, dumpstate_reader.NOTE_UNSET
    if dumpstate_reader.parse_wall_time(value) is None:
        return None, dumpstate_reader.NOTE_NOT_A_TIME
    if not report.clock.known:
        return None, dumpstate_reader.NOTE_NO_ZONE
    moment = report.clock.to_utc(value)
    return moment, '' if moment else dumpstate_reader.NOTE_NONEXISTENT


def no_year_time(report, text):
    """``(UTC datetime or None, note)`` for a time printed as ``MM-DD HH:MM:SS.mmm`` (the year is derived, see the notes)."""
    full, moment = report.setting_change_time(str(text).strip())
    if not full:
        return None, NOTE_NO_YEAR
    if moment is None:
        return None, dumpstate_reader.NOTE_NO_ZONE
    return moment, ''


def _printed_time(text):
    """The ``YYYY-MM-DD HH:MM:SS`` part of a time printed with a bracketed word after it, as ``... (0)``; other text unchanged."""
    value = str(text).strip()
    return value[:19] if _TIME_WITH_SUFFIX.match(value) else value


def either_time(report, text):
    """A time with a year as ``YYYY-MM-DD ...`` or without one as ``MM-DD ...``."""
    value = str(text).strip()
    if len(value) > 5 and value[4:5] == '-' and value[:4].isdigit():
        return wall_time(report, value)
    return no_year_time(report, value) if value else (None, '')


def iso_utc(text):
    """UTC datetime for ``2026-04-27T15:30:05.259227Z`` text, or None."""
    return storage_reader.utc_from_iso(text)


def gmt_time(text):
    """UTC datetime for the vold log time ``2026/10/04-03:07:02(GMT)`` (the label is GMT or UTC), or None."""
    value = str(text).strip()[:19]
    if len(value) != 19:
        return None
    moment = dumpstate_reader.parse_wall_time(value[:10].replace('/', '-') + ' ' + value[11:])
    return moment.replace(tzinfo=timezone.utc) if moment is not None else None


# ---------------------------------------------------------------------------------------------
# device policy
# ---------------------------------------------------------------------------------------------
@artifact_processor
def bugreport_device_policy_admins(context):
    headers = ('User', 'Provisioning State', 'Admin Component', 'Package', 'UID', 'Test Only', 'Declared Policies',
               'Password Quality (as stored)', 'Minimum Password Length', 'Max Failed Passwords For Wipe',
               'Encryption Requested', 'Disabled Keyguard Features (as stored)', 'Network Logging', 'VPN Package',
               'VPN Lockdown', 'Is Parent', 'Common Criteria Mode', 'Source Dir', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_dp_admins', ('device_policy',), lambda _r, i, label: (
        i.user, i.provisioning, i.component, i.package, i.uid, i.test_only, i.policies, i.password_quality, i.min_length,
        i.wipe_after, i.encryption_requested, i.keyguard_disabled, i.network_logging, i.vpn_package, i.vpn_lockdown,
        i.is_parent, i.common_criteria, i.source_dir, i.line, label))


@artifact_processor
def bugreport_device_policy_state(context):
    headers = ('Group', 'User', 'Name', 'Value', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_dp_state', ('device_policy',), lambda _r, i, label: (
        i.group, i.user, i.name, i.value, i.line, label))


@artifact_processor
def bugreport_device_policies(context):
    headers = ('Scope', 'User', 'Policy Key', 'Admin Package', 'Admin Authorities', 'Admin Value', 'Resolved Mechanism',
               'Resolved Value', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_dp_policies', ('device_policy',), lambda _r, i, label: (
        i.scope, i.user, i.key, i.package, i.authorities, i.admin_value, i.mechanism, i.resolved_value, i.line, label))


# ---------------------------------------------------------------------------------------------
# lock settings
# ---------------------------------------------------------------------------------------------
@artifact_processor
def bugreport_lock_settings_users(context):
    headers = (('Last Changed (UTC)', 'datetime'), 'Last Changed As Printed', 'Time Note', 'User', 'Protector ID',
               'Previous Protector', 'Backup Protector', 'SI Checker', 'Secure Mode (as stored)', 'SID', 'Quality (as stored)',
               'Credential Type', 'Separate Challenge', 'Metrics', 'Failed Attempts', 'SP Handle', 'Other', 'Source Line',
               'Source File')

    def make(report, item, label):
        moment, note = wall_time(report, _printed_time(item.changed_text))
        return (moment, item.changed_text, note, item.user, item.protector_id, item.previous_protector, item.backup_protector,
                item.si_checker, item.secure_mode, item.sid, item.quality, item.credential_type, item.separate_challenge,
                item.metrics, item.failed_attempts, item.sp_handle, item.other, item.line, label)
    return _collect(context, headers, 'ss_lock_users', ('lock_settings',), make)


@artifact_processor
def bugreport_lock_settings_log(context):
    headers = (('Time (UTC)', 'datetime'), 'Time As Printed', 'Time Note', 'State', 'Message', 'Detail', 'Stack Frames',
               'Source Line', 'Source File')

    def make(report, item, label):
        moment, note = either_time(report, item.time_text)
        return moment, item.time_text, note, item.state, item.message, item.detail, item.frames, item.line, label
    return _collect(context, headers, 'ss_lock_log', ('lock_settings',), make)


# ---------------------------------------------------------------------------------------------
# biometrics and trust
# ---------------------------------------------------------------------------------------------
@artifact_processor
def bugreport_biometric_statistics(context):
    headers = ('Service', 'Sensor ID', 'Provider', 'Provider Service', 'ID (as printed)', 'Count', 'Accept', 'Reject',
               'Quality', 'Acquire', 'Lockout', 'Permanent Lockout', 'Accept (Crypto)', 'Reject (Crypto)', 'Quality (Crypto)',
               'Acquire (Crypto)', 'Lockout (Crypto)', 'Permanent Lockout (Crypto)', 'HAL Deaths', 'Other Counters',
               'Source Line', 'Source File')

    def make(_report, item, label):
        counters = item.counters
        return (item.service, item.sensor_id, item.provider, item.provider_service, item.print_id, counters.get('count'),
                counters.get('accept'), counters.get('reject'), counters.get('quality'), counters.get('acquire'),
                counters.get('lockout'), counters.get('permanentLockout'), counters.get('acceptCrypto'),
                counters.get('rejectCrypto'), counters.get('qualityCrypto'), counters.get('acquireCrypto'),
                counters.get('lockoutCrypto'), counters.get('permanentLockoutCrypto'), item.hal_deaths,
                counters.get('other', ''), item.line, label)
    return _collect(context, headers, 'ss_bio_stats', ('fingerprint', 'face'), make)


@artifact_processor
def bugreport_biometric_events(context):
    headers = ('Service', 'Sequence', 'Event', 'User', 'Sensor ID', 'Request ID', 'Biometric Strength (as stored)',
               'Was Successful', 'As Printed', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_bio_events', ('fingerprint', 'face'), lambda _r, i, label: (
        i.service, i.sequence, i.event, i.user, i.sensor_id, i.request_id, i.strength, i.successful, i.text, i.line, label))


@artifact_processor
def bugreport_trust_agents(context):
    headers = ('User ID', 'User Name', 'Flags (as stored)', 'Qualifiers', 'Trust State', 'Trusted', 'Trust Managed',
               'Device Locked', 'Active Unlock Running', 'Strong Auth Required', 'Note', 'Agent', 'Bound', 'Connected',
               'Managing Trust', 'Agent Trusted', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_trust_agents', ('trust',), lambda _r, i, label: (
        i.user_id, i.user_name, i.flags, i.qualifiers, i.trust_state, i.trusted, i.trust_managed, i.device_locked,
        i.active_unlock, i.strong_auth, i.note, i.agent, i.bound, i.connected, i.managing, i.agent_trusted, i.line, label))


@artifact_processor
def bugreport_trust_events(context):
    headers = (('Time (UTC)', 'datetime'), 'Time As Printed', 'Time Note', 'User ID', 'User Name', 'Sequence', 'Event',
               'Detail', 'Source Line', 'Source File')

    def make(report, item, label):
        moment, note = no_year_time(report, item.time_text)
        return moment, item.time_text, note, item.user_id, item.user_name, item.sequence, item.event, item.detail, item.line, label
    return _collect(context, headers, 'ss_trust_events', ('trust',), make)


@artifact_processor
def bugreport_adb_state(context):
    headers = ('Path', 'Key Comment (as printed)', 'Value', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_adb', ('adb',), lambda _r, i, label: (
        i.path, i.comment, i.value, i.line, label))


# ---------------------------------------------------------------------------------------------
# vendor security services
# ---------------------------------------------------------------------------------------------
@artifact_processor
def bugreport_vendor_guard_log(context):
    headers = (('Time (UTC)', 'datetime'), 'Time As Printed', 'Time Note', 'Kind', 'Tag', 'Message', 'Source Line',
               'Source File')

    def make(report, item, label):
        moment, note = wall_time(report, item.time_text)
        return moment, item.time_text, note, item.kind, item.tag, item.message, item.line, label
    return _collect(context, headers, 'ss_knox_log', ('knoxguard_service',), make)


# ---------------------------------------------------------------------------------------------
# storage
# ---------------------------------------------------------------------------------------------
@artifact_processor
def bugreport_file_systems(context):
    headers = ('Filesystem', '1K-blocks', 'Used', 'Available', 'Use%', 'Mounted On', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_df', (), lambda _r, i, label: (
        i.filesystem, i.blocks, i.used, i.available, i.use_percent, i.mount, i.line, label))


@artifact_processor
def bugreport_mount_points(context):
    headers = ('Device', 'Mount Point', 'FS Type', 'Options', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_mounts', (), lambda _r, i, label: (
        i.device, i.mount_point, i.fs_type, i.options, i.line, label))


@artifact_processor
def bugreport_storage_volumes(context):
    headers = ('Kind', 'ID', 'State', 'Path', 'Internal Path', 'Description', 'Primary', 'Removable', 'Emulated',
               'Mount Flags', 'Mount User ID', 'Disk ID', 'FS Type', 'FS UUID', 'FS Label', 'Volume Type',
               'Other Attributes', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_volumes', ('mount',), lambda _r, i, label: (
        i.kind, i.volume_id, i.state, i.path, i.internal_path, i.description, i.primary, i.removable, i.emulated,
        i.mount_flags, i.mount_user, i.disk_id, i.fs_type, i.fs_uuid, i.fs_label, i.volume_type, i.other, i.line, label))


@artifact_processor
def bugreport_vold_log(context):
    headers = (('Time (UTC)', 'datetime'), 'Time As Printed', 'PID', 'TID', 'Component', 'Message', 'Buffer', 'Source Line',
               'Source File')
    return _collect(context, headers, 'ss_vold', ('mount',), lambda _r, i, label: (
        gmt_time(i.time_text), i.time_text, i.pid, i.tid, i.component, i.message, i.buffer, i.line, label))


@artifact_processor
def bugreport_storage_io(context):
    headers = ('Name/UID', 'fg_rchar', 'fg_wchar', 'fg_rbytes', 'fg_wbytes', 'bg_rchar', 'bg_wchar', 'bg_rbytes',
               'bg_wbytes', 'fg_fsync', 'bg_fsync', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_storage_io', (), lambda _r, i, label: (i.name, *i.values, i.line, label))


@artifact_processor
def bugreport_disk_statistics(context):
    headers = ('Source Section', 'Item', 'Value', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_disk_items', ('diskstats', 'mount'), lambda _r, i, label: (
        i.section, i.item, i.value, i.line, label))


@artifact_processor
def bugreport_package_sizes(context):
    headers = ('Index', 'Package', 'App Size (as printed)', 'App Data Size (as printed)', 'Cache Size (as printed)',
               'Source Line', 'Source File')
    return _collect(context, headers, 'ss_package_sizes', ('diskstats',), lambda _r, i, label: (
        i.index, i.package, i.app_size, i.data_size, i.cache_size, i.line, label))


# ---------------------------------------------------------------------------------------------
# open databases
# ---------------------------------------------------------------------------------------------
@artifact_processor
def bugreport_open_databases(context):
    headers = ('Process', 'PID', 'Database Path', 'Open', 'Max Connections', 'Total Execution Time (as printed)',
               'Total Statements', 'Average Time Per Statement', 'Configuration', 'Read Only', 'Secure', 'WAL',
               'Connections', 'Operations Listed', 'Other', 'Source Line', 'Source File')
    return _collect(context, headers, 'ss_db_pools', ('dbinfo',), lambda _r, i, label: (
        i.process, i.pid, i.path, i.open, i.max_connections, i.total_time, i.total_statements, i.average_time,
        i.configuration, i.read_only, i.secure, i.wal, i.connections, i.operations, i.other, i.line, label))


@artifact_processor
def bugreport_database_files(context):
    headers = (('mtime (UTC)', 'datetime'), 'mtime As Printed', ('ctime (UTC)', 'datetime'), 'ctime As Printed',
               ('atime (UTC)', 'datetime'), 'atime As Printed', 'Process', 'PID', 'Directory', 'File Name', 'Size (bytes)',
               'Source Line', 'Source File')
    return _collect(context, headers, 'ss_db_files', ('dbinfo',), lambda _r, i, label: (
        iso_utc(i.mtime), i.mtime, iso_utc(i.ctime), i.ctime, iso_utc(i.atime), i.atime, i.process, i.pid, i.directory,
        i.name, i.size, i.line, label))


# ---------------------------------------------------------------------------------------------
# platform compat overrides
# ---------------------------------------------------------------------------------------------
@artifact_processor
def bugreport_platform_compat(context):
    headers = ('Change ID', 'Name', 'Package Overrides (as printed)', 'Raw Overrides (as printed)', 'Source Line',
               'Source File')
    return _collect(context, headers, 'ss_compat', ('platform_compat',), lambda _r, i, label: (
        i.change_id, i.name, i.packages, i.raw, i.line, label))
