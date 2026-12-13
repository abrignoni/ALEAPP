__artifacts_v2__ = {
    "galleryvault_vault_files": {
        "name": "GalleryVault - Vault Files",
        "description": "Reports rebuilt GalleryVault object bytes and stored trailer fields. Status describes "
                       "the returned rebuilt length after the existing stored-size cap, without verifying "
                       "content or the parsed check byte.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Each vault object is a 2803-byte decoy PNG, followed by the tail of the original file, "
                 "followed by a trailer bounded by the markers >>tyfs>> and <<tyfs<<. The trailer holds "
                 "the relocated first 2803 bytes of the original, the original size, a DES-ECB wrapped XOR"
                 " key and a DES-ECB wrapped JSON block naming the file. Both DES blocks use the "
                 "hard-coded key 'tianxiaw' documented by S-RM; the relocated block is recovered with "
                 "keystream[i] = xor_key[i % key length] XOR (i AND 0xFF), which was derived and confirmed"
                 " against the corpora below. S-RM describes the unwrapped key as 4 bytes. The length of "
                 "the relocated block is read from the trailer. Recovery is reported per object, and an "
                 "object whose trailer cannot be parsed or rebuilt still gets a row; a file that cannot be"
                 " read is logged and gets none. Recovery Status compares the rebuilt length with the "
                 "stored original size and does not verify content. S-RM reports objects whose encrypted "
                 "block extends past the trailer, flagged by the check byte. This module reports that byte "
                 "in Check Byte (as stored) and does not act on it, so that case is not handled. Reference: S-RM, 'Cracking the "
                 "Vault: Exposing the weaknesses of encrypted apps', "
                 "https://www.s-rminform.com/latest-thinking/cracking-the-vault-exposing-the-weaknesses-of-encrypted-apps"
                 " Status wording distinguishes no nonempty rebuilt bytes from a returned rebuilt length "
                 "equal to or shorter than the stored size. The recovery helper slices output to the "
                 "stored size before this comparison; equal length does not prove content integrity or "
                 "that no truncation occurred. The existing non-object status, decryption, recovery bytes,"
                 " format fallback, admission, source and dates are unchanged. The parsed check byte "
                 "is reported as stored and not otherwise used; its layout implications remain unresolved. Original contribution "
                 "credited to Alexis Brignoni and Claude; cited S-RM research and historical sample claims"
                 " retained, not newly verified.",
        "paths": ('*/.galleryvault_*/files/*/*',),
        "output_types": "standard",
        "artifact_icon": "lock",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 27 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | 2 rows",
        },
    },
    "galleryvault_hidden_files": {
        "name": "GalleryVault - Hidden Files (database)",
        "description": "Files hidden in GalleryVault as recorded in the file_v1 table, including "
                       "the path each file was taken from",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "The file_v1 table can be empty while encrypted objects remain on external "
                 "storage; compare against the GalleryVault - Vault Files artifact."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/galleryvault.db*',),
        "output_types": "standard",
        "artifact_icon": "eye-off",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | 2 rows",
        },
    },
    "galleryvault_folders": {
        "name": "GalleryVault - Folders",
        "description": "GalleryVault folders, their child counts and creation times",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "The folder type labels come from the names the app gives its own default "
                 "folders in this table; a type of 0 matched no default folder name and is "
                 "labelled 'User created', a reading that is not sourced. A column the store "
                 "version does not have is reported empty; the pixel3_a12 store has no "
                 "child_folder_count column."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/galleryvault.db*',),
        "output_types": "standard",
        "artifact_icon": "folder",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | 15 rows",
            "pixel3_a12": "Android 12 | com.thinkyeah.galleryvault | 14 rows",
        },
    },
    "galleryvault_break_in_reports": {
        "name": "GalleryVault - Break-in Reports",
        "description": "Selected break_in_report rows from galleryvault.db, including stored "
                       "wrongly_attempt_code and is_new values and an optional reference to the file named by "
                       "photo_path.",
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per selected break_in_report query result, ordered by timestamp within each "
                 "selected galleryvault.db; all returned occurrences are retained. wrongly_attempt_code "
                 "(as stored) and is_new (as stored) retain their selected values and types without "
                 "establishing an entered-code, unread, attempt, or user-action meaning. Timestamp retains"
                 " the existing conversion and blank policy. Photo is the existing optional media "
                 "reference resolved from photo_path. The historically recorded hc_pixel8pro_a17 and "
                 "pixel7a_a14 samples each had zero rows; those observations are not fresh measurements or"
                 " positive event/photo coverage. A row does not establish who operated the app or what "
                 "caused its creation. Android User names the user whose database a row came from. "
                 "Alias-state equivalence, locking_type, location fields, and other app meanings "
                 "require separate review. Original contribution credited to @AlexisBrignoni and Claude."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/galleryvault.db*',),
        "output_types": "standard",
        "artifact_icon": "user-x",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | 0 rows",
        },
    },
    "galleryvault_break_in_images": {
        "name": "GalleryVault - Break-in Report Images",
        "description": "Images written to the BreakInReports folder on external storage, with the "
                       "time written in each file name",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-10-04",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "File names follow PS_YYYYMMDD_HHMMSS. The time in the file name carries no "
                 "zone and is reported as text in the File Name Time column, as written in the "
                 "name. The zone the app uses for the name was not sourced, and that the time "
                 "is when the image was captured is a reading of the name that was not sourced "
                 "either. A file whose name does not follow the pattern gets a blank File Name "
                 "Time. The images sit on external storage "
                 "and are "
                 "reported whether or not a matching database row exists.",
        "paths": ('*/.galleryvault_*/BreakInReports/*',),
        "output_types": "standard",
        "artifact_icon": "camera",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 4 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | no vault folder present",
        },
    },
    "galleryvault_locked_apps": {
        "name": "GalleryVault - Locked Apps",
        "description": "Rows of the locked_app table in GalleryVault's AppLock.db: package name and whether disguise_lock is set. No tested image held a row.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/AppLock.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "shield",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | AppLock.db not present",
        },
    },
    "galleryvault_applock_break_ins": {
        "name": "GalleryVault - AppLock Break-in Reports",
        "description": "Rows of the break_in_report_in_applock table in GalleryVault's AppLock.db: timestamp, package name, the wrongly_attempt_code and is_new values and the photo path, as stored. What wrongly_attempt_code and is_new mean is not established. No tested image held a row.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/AppLock.db*',),
        "output_types": "standard",
        "artifact_icon": "user-x",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | AppLock.db not present",
        },
    },
    "galleryvault_browser_history": {
        "name": "GalleryVault - Browser History",
        "description": "Entries in the browser_history table of the browser built into "
                       "GalleryVault, with the URL, host, title and last visit time the app "
                       "recorded",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/galleryvault.db*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | 0 rows",
        },
    },
    "galleryvault_browser_urls": {
        "name": "GalleryVault - Browser Start Pages",
        "description": "Entries in the web_url table used by the built-in browser start page",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Visit Count and the timestamps are reported as stored. Whether the table holds "
                 "entries the app ships with was not sourced, so a row is not by itself evidence "
                 "that the page was opened on the device."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/galleryvault.db*',),
        "output_types": "standard",
        "artifact_icon": "bookmark",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | 8 rows",
        },
    },
    "galleryvault_downloads": {
        "name": "GalleryVault - Downloads",
        "description": "Rows of the download_task table in galleryvault.db: begin and end time, name, URLs, local path, sizes, state and error code as stored. No tested image held a row.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "A column the store version does not have is reported empty."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/galleryvault.db*',),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | 0 rows",
        },
    },
    "galleryvault_unhide_history": {
        "name": "GalleryVault - Unhide and Export History",
        "description": "Rows of the export_unhidden_history table in galleryvault.db: action time, "
                       "file name, action type value, target path and original path as stored. No "
                       "tested image held a row.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "The export_unhidden_history table can be absent; when it is, no rows are "
                 "reported."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/galleryvault.db*',),
        "output_types": "standard",
        "artifact_icon": "upload",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | table absent",
        },
    },
    "galleryvault_recycle_bin": {
        "name": "GalleryVault - Recycle Bin",
        "description": "Rows of the recycle_bin_v1 table in galleryvault.db joined to file_v1: "
                       "the delete_time value and the file's name, original path, MIME type "
                       "and size. No tested image held a row.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/galleryvault.db*',),
        "output_types": "standard",
        "artifact_icon": "trash-2",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 0 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | 0 rows",
        },
    },
    "galleryvault_file_actions": {
        "name": "GalleryVault - File Action Log",
        "description": "Rows of the file_action table in GalleryVault's file_action_log.db, read "
                       "from the vault backup folder on shared storage and from the app's "
                       "databases folder: action time, action type value and file path.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-06",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Two copies of file_action_log.db are read: the one in the backup folder of "
                 "the vault on shared storage (Store: Vault backup) and the one in the app's own "
                 "databases folder (Store: App database). Every row of both is reported, so a row "
                 "present in both appears twice, once per store. On pixel7a_a14 the backup holds "
                 "2 rows and the app database 4, the 2 backup rows among them; hc_pixel8pro_a17 "
                 "has no app database copy, and why was not established. The "
                 "file_action_log.db.tmp beside the backup is not read. On pixel7a_a14 it is "
                 "byte-identical to the app database copy, and on hc_pixel8pro_a17 to the backup "
                 "copy; on another image it could differ, and its rows would not be reported. Android User is read from the "
                 "path of the database the row came from: data/data is user 0, data/user/<n> and "
                 "data/media/<n> are user <n>, and it is blank when the path names no user. "
                 "Reading more than one user's copy was tested on synthetic databases and on a "
                 "two-user input built from pixel7a_a14, which gave 12 rows, 6 for each user. "
                 "Neither pixel7a_a14 nor hc_pixel8pro_a17 holds the vault under more than one "
                 "user.",
        "paths": (
            '*/.galleryvault_*/backup/file_action_log.db*',
            '*/com.thinkyeah.galleryvault/databases/file_action_log.db*',
        ),
        "output_types": "standard",
        "artifact_icon": "list",
        "sample_data": {
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault vc 406018 | 3 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault vc 40309 | 6 rows",
        },
    },
    "galleryvault_preferences": {
        "name": "GalleryVault - Preferences",
        "description": (
            "Parses GalleryVault account, vault storage and lock-related "
            "preferences from Kidd.xml."
        ),
        "author": "@segumarc, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-13",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": (
            "Each row gives a label chosen for this report together with the original "
            "shared_prefs key. The labels are readings of the key names and are not sourced; "
            "rely on the Original Key column and the value as stored. The signature, "
            "is_unlocked, ActiveTimeMS, app_fresh_installer and "
            "unlock_successfully_profile_id keys are labelled with the words of the key "
            "alone, and what each one records was not sourced. The keys treated as times, "
            "ActiveTimeMS among them, are converted as Unix milliseconds; that unit was not "
            "sourced for each key. A LockPin of 72 "
            "hexadecimal characters is split into its first 40 characters and the remaining "
            "32, which S-RM describes as a SHA1 followed by an MD5 of the PIN. "
            "Icon Disguise Enabled and Calculator Disguise Shortcut ID are reported from the "
            "corresponding preference keys as stored. Last Android ID is the value used "
            "elsewhere in this parser "
            "to derive the DES key for AccountProfile.xml. Cloud Storage Type should "
            "be cross-referenced against galleryvault_cloud_account when cloud_cache.db "
            "is present. Android User is read from the path of the Kidd.xml the row came "
            "from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the "
            "path names no user. Each Kidd.xml is read once per app data directory, and every "
            "one that parsed is named in the source path. "
            "Reference: S-RM, 'Cracking the Vault: Exposing the weaknesses of "
            "encrypted apps', "
            "https://www.s-rminform.com/latest-thinking/cracking-the-vault-exposing-the-weaknesses-of-encrypted-apps"
        ),
        "paths": (
            '*/com.thinkyeah.galleryvault/shared_prefs/Kidd.xml*',
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "key",
    },
    "galleryvault_account_profile": {
        "name": "GalleryVault - Account Profile",
        "description": (
            "Decrypts each GalleryVault AccountProfile.xml with the DES key derived "
            "from the last_android_id in the Kidd.xml of the same app container."
        ),
        "author": "@segumarc, @AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-13",
        "last_update_date": "2026-09-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": (
            "GalleryVault stores its account fields DES-ECB encrypted in AccountProfile.xml. "
            "The 8-byte key is the first eight characters of the last_android_id value in "
            "Kidd.xml; this was confirmed by decryption on the two tested images that hold an "
            "AccountProfile.xml (pixel3_a11 and pixel3_a12), where "
            "AccountEmail, AccountId and the AccountInfo JSON recovered cleanly. "
            "AccountProfile.xml and Kidd.xml are paired within a single app container: the "
            "duplicate storage views of one container are collapsed first, then each "
            "container's profile is decrypted only with the Kidd.xml from the same "
            "container, so on a device with more than one Android user each user's profile "
            "is keyed on its own "
            "android_id rather than another user's. The Android User column is read from the "
            "path above the package directory: data/data is user 0, and data/user/N and "
            "data_mirror/data_ce/<volume>/N are user N; it is blank where the path shows none "
            "of these. A row is one decrypted field, so each account contributes eight rows, "
            "and Account Token is the token field of the decrypted AccountInfo where present. "
            "A container holding only one of the two files is skipped, since it cannot be "
            "decrypted. Every AccountProfile.xml and Kidd.xml that produced a row is named in "
            "the source path. The single-container decryption is proven on the corpora below; "
            "the two-user pairing was exercised on a constructed two-container input built "
            "from these images, as no tested extraction carried the app under more than one "
            "Android user."
        ),
        "paths": (
            '*/com.thinkyeah.galleryvault/shared_prefs/AccountProfile.xml*',
            '*/com.thinkyeah.galleryvault/shared_prefs/Kidd.xml*',
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "user",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.thinkyeah.galleryvault | 8 rows",
            "pixel3_a12": "Android 12 | com.thinkyeah.galleryvault | 8 rows",
            "pixel7a_a14": "Android 14 | com.thinkyeah.galleryvault | "
                           "Kidd.xml only, no AccountProfile.xml, 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.thinkyeah.galleryvault | "
                                "Kidd.xml only, no AccountProfile.xml, 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.thinkyeah.galleryvault | "
                                "Kidd.xml only, no AccountProfile.xml, 0 rows",
        },
    },
    "galleryvault_cloud_account": {
        "name": "GalleryVault - Cloud Account",
        "description": (
            "Cloud backup accounts recorded in cloud_cache.db, including provider, account "
            "identifier, drive status and monthly usage/quota."
        ),
        "author": "@segumarc, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-18",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": (
            "drive_account_id is the account identifier stored for the cloud provider, reported "
            "as stored. What the identifier refers to was not sourced. Whether any vault "
            "content reached a cloud account is "
            "not established by this table (see the Cloud Files and Cloud Upload Tasks "
            "artifacts). Each cloud_cache.db contributes its own block of rows."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user."
        ),
        "paths": ('*/com.thinkyeah.galleryvault/databases/cloud_cache.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "cloud",
    },
    "galleryvault_cloud_folders": {
        "name": "GalleryVault - Cloud Folders",
        "description": "Rows of the cloud_folders table in the app's local cloud_cache.db, with parent paths resolved from the same table",
        "author": "@segumarc, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-18",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Rows are the cloud_folders table entries with parent paths resolved from the "
                 "same table."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user.",
        "paths": ('*/com.thinkyeah.galleryvault/databases/cloud_cache.db*',),
        "output_types": "standard",
        "artifact_icon": "folder",
    },
    "galleryvault_cloud_files": {
        "name": "GalleryVault - Cloud Files",
        "description": (
            "Selected cloud_files rows from local cloud_cache.db, including the stored is_complete "
            "value without assigning an upload-completion meaning."
        ),
        "author": "@AlexisBrignoni, Codex",
        "creation_date": "2026-08-18",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": (
            "file_encryption_key is reported as stored; it is a per-file value distinct from the DES "
            "key used elsewhere in this parser, and what it encrypts was not sourced. is_complete (as"
            " stored) directly retains the selected is_complete value and native SQLite storage type;"
            " NULL, zero and empty values are not converted to Yes/No. No enum, completion, upload, "
            "user-action or ownership meaning is established. Each cloud_cache.db is read once per app data "
            "directory (duplicate storage views of one file are collapsed), and folder paths are"
            " resolved within the database each row came from. Reading more than one database "
            "was tested on synthetic databases only. Positive real cloud_files coverage has not been "
            "established. Original contribution credited to @segumarc. Other original module research"
            " credits are preserved."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user."
        ),
        "paths": ('*/com.thinkyeah.galleryvault/databases/cloud_cache.db*',),
        "output_types": "standard",
        "artifact_icon": "cloud",
    },
    "galleryvault_cloud_change_history": {
        "name": "GalleryVault - Cloud Change History",
        "description": (
            "Change history of cloud entries, resolved back to file or folder names "
            "where the entry still exists"
        ),
        "author": "@segumarc, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-18",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": (
            "Change Action Value is presented as the raw numeric code recorded by the "
            "app; the meaning of the codes was not sourced. Entry Type shows 1 as 'Folder' "
            "and 2 as 'File'; no tested image is recorded for that reading. Entry Name is "
            "blank when no row in "
            "cloud_files or cloud_folders in the same cloud_cache.db carries the entry's uuid."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user."
        ),
        "paths": ('*/com.thinkyeah.galleryvault/databases/cloud_cache.db*',),
        "output_types": "standard",
        "artifact_icon": "list",
    },
    "galleryvault_cloud_upload_tasks": {
        "name": "GalleryVault - Cloud Upload Tasks",
        "description": (
            "Sync tasks queued to upload vault files to the cloud, with the state and "
            "error codes as stored, joined to their raw-file/thumbnail parts"
        ),
        "author": "@segumarc, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-18",
        "last_update_date": "2026-11-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": (
            "Task State, Task Error Code, File Bytes Uploaded and File Bytes Total are reported "
            "as stored; the meaning of the state and error codes was not sourced, and a row here "
            "is a queued task record rather than a completed upload."
                 " Android User is read from the path of the database the row came from: data/data is user 0 and data/user/<n> is user <n>; it is blank when the path names no user."
        ),
        "paths": ('*/com.thinkyeah.galleryvault/databases/cloud_cache.db*',),
        "output_types": "standard",
        "artifact_icon": "upload-cloud",
    },
}

import json
import mimetypes
import os
import re
import struct
import xml.etree.ElementTree as ET

from Crypto.Cipher import DES

from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files

from scripts.ilapfuncs import (
    artifact_processor,
    check_in_embedded_media,
    check_in_media,
    convert_unix_ts_to_utc,
    get_sqlite_db_records,
    null_absent_columns,
    logfunc,
)

# Hard-coded DES key used by GalleryVault, documented by S-RM in "Cracking the Vault:
# Exposing the weaknesses of encrypted apps".
DES_KEY = b'tianxiaw'
START_MARKER = b'>>tyfs>>'
END_MARKER = b'<<tyfs<<'

# Labels taken from the names the app gives its own default folders in folder_v1.
FOLDER_TYPES = {
    -1: 'Recycle Bin',
    0: 'User created',
    1: 'From Share',
    2: 'From Download',
    3: 'From Camera',
    4: 'From Restore',
}

BREAK_IN_NAME = re.compile(r'PS_(\d{8})_(\d{6})')

# The Android user whose app data directory holds a shared_prefs file, read from the
# directories above the package directory in the evidence relative path: data/data is
# user 0, and data/user/N and data_mirror/data_ce/<volume>/N are user N. Anchored on the
# com.thinkyeah.galleryvault path segment, so it matches a directory name and not a
# substring. A layout that shows none of these leaves the user blank.
_ACCOUNT_USER_DIR = re.compile(
    r'(?:^|/)(?:(?:user)?data/(?:data|user/(\d+))|data_mirror/data_ce/[^/]+/(\d+))'
    r'/com\.thinkyeah\.galleryvault/shared_prefs/')

# entry_type values in entry_change_history, confirmed against cloud_folders/cloud_files uuids.
CLOUD_ENTRY_TYPES = {
    1: 'Folder',
    2: 'File',
}


def _unpad(data):
    """Strip PKCS#5 padding when the trailing byte describes a valid pad length."""
    if data and 1 <= data[-1] <= 8 and data[-data[-1]:] == bytes([data[-1]]) * data[-1]:
        return data[:-data[-1]]
    return data


def _des_decrypt(data):
    if not data or len(data) % 8:
        return b''
    return DES.new(DES_KEY, DES.MODE_ECB).decrypt(data)


def _parse_vault_object(raw):
    """Split a GalleryVault object into its trailer fields.

    Layout confirmed against the corpora listed in sample_data:
        [decoy PNG of block_len bytes][original[block_len:]]
        >>tyfs>>
        [relocated first bytes, XOR encrypted]
        [8 bytes big endian: block_len][8 bytes big endian: original size]
        [1 byte: check][wrapped XOR key][8 bytes big endian: wrapped key length]
        [wrapped JSON metadata][8 bytes big endian: JSON length][2 bytes: version]
        <<tyfs<<
    """
    start = raw.find(START_MARKER)
    end = raw.rfind(END_MARKER)
    if start < 0 or end < 0 or end < start:
        return None

    tail = raw[start + len(START_MARKER):end]
    if len(tail) < 10:
        return None
    json_len = struct.unpack('>Q', raw[end - 10:end - 2])[0]
    version = raw[end - 2:end]
    fields_end = len(tail) - (json_len + 10)
    if fields_end < 25:
        return None

    key_len = struct.unpack('>Q', tail[fields_end - 8:fields_end])[0]
    block_start = fields_end - 25 - key_len
    if block_start < 0 or key_len > len(tail):
        return None

    wrapped_key = tail[fields_end - 8 - key_len:fields_end - 8]
    check_byte = tail[fields_end - 9 - key_len]
    original_size = struct.unpack('>Q', tail[fields_end - 17 - key_len:fields_end - 9 - key_len])[0]
    block_len = struct.unpack('>Q', tail[fields_end - 25 - key_len:fields_end - 17 - key_len])[0]

    metadata = {}
    decrypted = _unpad(_des_decrypt(tail[-(json_len + 10):-10]))
    if decrypted:
        try:
            metadata = json.loads(decrypted.decode('utf-8', 'replace'))
        except ValueError:
            metadata = {}

    return {
        'marker_offset': start,
        'encrypted_block': tail[:block_start],
        'wrapped_key': wrapped_key,
        'check_byte': check_byte,
        'original_size': original_size,
        'block_len': block_len,
        'version': version.hex(),
        'metadata': metadata,
    }


def _recover_vault_file(raw, parsed):
    """Rebuild the original bytes of a vault object, or return None."""
    xor_key = _unpad(_des_decrypt(parsed['wrapped_key']))
    if not xor_key:
        return None
    block = parsed['encrypted_block']
    head = bytes(block[i] ^ xor_key[i % len(xor_key)] ^ (i & 0xFF) for i in range(len(block)))
    recovered = head + raw[parsed['block_len']:parsed['marker_offset']]
    return recovered[:parsed['original_size']]


def _sniff(data, name=''):
    """Return (label, mime, extension) for recovered bytes, falling back to the file name."""
    if data[:3] == b'\xff\xd8\xff':
        return 'JPEG', 'image/jpeg', 'jpg'
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return 'PNG', 'image/png', 'png'
    if data[:4] in (b'GIF8',) or data[:6] in (b'GIF87a', b'GIF89a'):
        return 'GIF', 'image/gif', 'gif'
    if data[4:8] == b'ftyp':
        return 'MP4', 'video/mp4', 'mp4'
    if data[:4] == b'RIFF':
        return 'RIFF', 'video/x-msvideo', 'avi'
    if data[:4] == b'%PDF':
        return 'PDF', 'application/pdf', 'pdf'
    guessed_type, _ = mimetypes.guess_type(name) if name else (None, None)
    if guessed_type:
        return 'By file name', guessed_type, os.path.splitext(name)[1].lstrip('.') or None
    return 'Unknown', None, None


def _table_exists(db_path, table):
    # get_sqlite_db_records returns a cursor, so the rows have to be pulled out of it.
    rows = list(get_sqlite_db_records(
        db_path, f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'"))
    return len(rows) > 0


def _columns(db_path, table):
    return {row[0] for row in get_sqlite_db_records(
        db_path, f"SELECT name FROM pragma_table_info('{table}')")}


def _query(db_path, table, query):
    """Run a query only when its table is present, so older schemas stay quiet."""
    if not db_path or not _table_exists(db_path, table):
        return []
    return get_sqlite_db_records(db_path, query)


def _ms(value):
    """GalleryVault stores epoch milliseconds; empty and zero values stay blank."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    return convert_unix_ts_to_utc(value)


def _galleryvault_dbs(files_found):
    """Every galleryvault.db in the extraction, sorted: a second Android user
    has their own vault database, and each one is separate evidence. The
    exact-suffix test never returns a -wal/-shm/-journal sidecar."""
    return sorted(str(f) for f in files_found
                  if str(f).endswith('galleryvault.db'))


# The Android user of a shared storage path: data/media/<n> and its
# storage/emulated/<n> spelling. App data directories are read by android_user.
_SHARED_STORAGE_USER = re.compile(r'(?:^|/)(?:data/media|storage/emulated)/(\d+)/')


def _store_user(context, path):
    """The Android user whose storage holds path, read from the evidence relative path,
    or '' when its layout names no user."""
    relative = str(context.get_relative_path(path)).replace('\\', '/')
    user = android_user(relative)
    if user:
        return user
    match = _SHARED_STORAGE_USER.search(relative)
    return match.group(1) if match else ''


def _file_action_store(relative_path):
    """Which copy of file_action_log.db a path is: the one in the vault backup folder on
    shared storage, or the one in the app's own databases folder."""
    path = str(relative_path).replace('\\', '/')
    if '/.galleryvault_' in path and '/backup/' in path:
        return 'Vault backup'
    if '/com.thinkyeah.galleryvault/databases/' in path:
        return 'App database'
    return ''


def _user_rows(context, db_paths, table, query, drift=False):
    """(Android user, record) for the query's rows from every database, in db path order.
    With drift, columns a store version lacks are read as NULL."""
    for db_path in db_paths:
        user = _store_user(context, db_path)
        db_query = null_absent_columns(db_path, query) if drift else query
        for record in _query(db_path, table, db_query):
            yield user, record


def _dbs_named(files_found, name):
    """Every database with this exact basename, sorted. The basename is compared in
    full, so a -wal/-shm/-journal sidecar or the file_action_log.db.tmp found beside
    file_action_log.db is never read as the database."""
    return sorted(str(f) for f in files_found
                  if str(f).replace('\\', '/').rsplit('/', 1)[-1] == name)


def _cloud_cache_dbs(context):
    return _dbs_named(unique_files(context), 'cloud_cache.db')


def _cloud_folder_map(db_path):
    """Return {entry_id: (name, parent_folder_id)} for every row in cloud_folders."""
    folder_map = {}
    for record in _query(
            db_path, 'cloud_folders',
            'SELECT entry_id, name, parent_folder_id FROM cloud_folders'):
        folder_map[record[0]] = (record[1] or '', record[2])
    return folder_map


def _cloud_folder_path(folder_id, folder_map, path_cache):
    """Resolve a cloud_folders entry_id to a '/'-joined path below the drive root.

    parent_folder_id 0 marks the drive root itself, which is not included in the
    returned path, so a top-level folder's path is just its own name.
    """
    if folder_id in path_cache:
        return path_cache[folder_id]
    if folder_id not in folder_map or not folder_map[folder_id][1]:
        path_cache[folder_id] = ''
        return ''

    name, parent_id = folder_map[folder_id]
    parent_path = _cloud_folder_path(parent_id, folder_map, path_cache)
    path = f'{parent_path}/{name}' if parent_path else name
    path_cache[folder_id] = path
    return path


def _get_xml_value(root, name):
    for elem in root:
        if elem.attrib.get('name') != name:
            continue

        if elem.tag == 'string':
            return elem.text or ''

        return elem.attrib.get('value', '')

    return ''


def _galleryvault_des_decrypt(value, key):
    if not value or not key:
        return ''

    try:
        encrypted = bytes.fromhex(value)

        if len(encrypted) % 8:
            return ''

        decrypted = DES.new(
            key.encode('utf-8'),
            DES.MODE_ECB,
        ).decrypt(encrypted)

        return _unpad(decrypted).decode('utf-8', 'replace')

    except (ValueError, UnicodeDecodeError) as error:
        logfunc(
            f'GalleryVault: could not decrypt account value: {error}'
        )
        return ''


def _account_container(relative_path):
    """Key shared by every storage view of one app container and distinct between
    Android users, so AccountProfile.xml and Kidd.xml pair only within one container.

    canonical_path folds the storage view (data/data, data/user/N,
    data_mirror/data_ce/<volume>/N) to its storage class and Android user and keeps
    the full path including the com.thinkyeah.galleryvault segment, so two users never
    share a key and the package cannot collide with another by substring. Dropping the
    basename keys on the shared_prefs directory the two files sit in.
    """
    key, _rank = canonical_path(relative_path)
    return key.rsplit('/', 1)[0]


def _account_user(relative_path):
    match = _ACCOUNT_USER_DIR.search(str(relative_path).replace('\\', '/'))
    if not match:
        return ''
    return match.group(1) or match.group(2) or '0'


@artifact_processor
def galleryvault_vault_files(context):
    files_found = context.get_files_found()
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        if not os.path.isfile(file_found):
            continue
        source_path = os.path.dirname(file_found)
        try:
            with open(file_found, 'rb') as vault_object:
                raw = vault_object.read()
        except OSError as error:
            logfunc(f'GalleryVault: could not read {file_found}: {error}')
            continue

        parsed = _parse_vault_object(raw)
        uuid = os.path.basename(file_found)
        is_thumbnail = uuid.endswith('_t')
        if parsed is None:
            data_list.append(('', '', '', 'Not a GalleryVault object', '', '', '', '',
                              uuid, context.get_relative_path(file_found), '', ''))
            continue

        metadata = parsed['metadata']
        recovered = _recover_vault_file(raw, parsed)
        media = ''
        kind = ''
        status = 'No nonempty rebuilt bytes'
        if recovered:
            kind, mime, extension = _sniff(recovered, metadata.get('name', ''))
            if len(recovered) == parsed['original_size']:
                status = 'Rebuilt length equals stored size (capped to stored size; content not verified)'
            else:
                status = f'Rebuilt length {len(recovered)} of {parsed["original_size"]} bytes (capped to stored size; content not verified)'
            name = metadata.get('name') or f'{uuid}.{extension or "bin"}'
            if mime:
                media = check_in_embedded_media(file_found, recovered, name,
                                                force_type=mime, force_extension=extension) or ''

        data_list.append((
            _ms(metadata.get('create_time_utc')),
            metadata.get('name', ''),
            media,
            status,
            kind,
            'Thumbnail' if is_thumbnail else 'File',
            parsed['original_size'],
            metadata.get('email', ''),
            metadata.get('uuid', ''),
            context.get_relative_path(file_found),
            parsed['version'],
            parsed['check_byte'],
        ))

    data_headers = (
        ('Create Time', 'datetime'),
        'Original File Name',
        ('Recovered File', 'media'),
        'Recovery Status',
        'Recovered Format',
        'Object Role',
        'Original Size (bytes)',
        'Account Email',
        'UUID',
        'Vault Object Path',
        'Trailer Version',
        'Check Byte (as stored)',
    )
    return data_headers, data_list, source_path


@artifact_processor
def galleryvault_hidden_files(context):
    source_paths = _galleryvault_dbs(unique_files(context))
    data_list = []
    # The query is built per database: each Android user's copy can carry a
    # different schema generation, so delete_state is resolved per store.
    for source_path in source_paths:
        user = _store_user(context, source_path)
        columns = _columns(source_path, 'file_v1')
        delete_state = 'file_v1.delete_state' if 'delete_state' in columns else "''"

        query = f'''
        SELECT file_v1.added_time_utc, file_v1.file_last_modified_time_utc, file_v1.name,
               folder_v1.name, file_v1.original_path, file_v1.mime_type, file_v1.file_size,
               file_v1.image_width, file_v1.image_height, file_v1.video_duration,
               file_v1.file_type, file_v1.encrypt_state, file_v1.storage_type,
               file_v1.complete_state, {delete_state}, file_v1.uuid, file_v1.source
        FROM file_v1
        LEFT JOIN folder_v1 ON file_v1.folder_id = folder_v1._id
        ORDER BY file_v1.added_time_utc
        '''
        for record in _query(source_path, 'file_v1', query):
            dimensions = f'{record[7]} x {record[8]}' if record[7] or record[8] else ''
            data_list.append((
                _ms(record[0]), _ms(record[1]), user, record[2], record[3], record[4],
                record[5], record[6], dimensions, record[9], record[10], record[11],
                record[12], record[13], record[14], record[15], record[16],
            ))

    data_headers = (
        ('Added Time', 'datetime'),
        ('File Last Modified Time', 'datetime'),
        'Android User',
        'File Name',
        'Folder',
        'Original Path',
        'MIME Type',
        'File Size',
        'Dimensions',
        'Video Duration',
        'File Type Value',
        'Encrypt State',
        'Storage Type',
        'Complete State',
        'Delete State',
        'UUID',
        'Source',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_folders(context):
    source_paths = _galleryvault_dbs(unique_files(context))
    data_list = []
    query = '''
    SELECT create_time_utc, name, folder_type, child_file_count, child_folder_count,
           parent_folder_id, password_hash, uuid, _id
    FROM folder_v1
    ORDER BY create_time_utc, folder_v1.rowid
    '''
    # Older stores lack child_folder_count; an absent column is reported empty.
    for user, record in _user_rows(context, source_paths, 'folder_v1', query, drift=True):
        data_list.append((
            _ms(record[0]), user, record[1], FOLDER_TYPES.get(record[2], record[2]),
            record[3], record[4], record[5], 'Yes' if record[6] else 'No', record[7],
            record[8],
        ))

    data_headers = (
        ('Create Time', 'datetime'),
        'Android User',
        'Folder Name',
        'Folder Type',
        'Child File Count',
        'Child Folder Count',
        'Parent Folder ID',
        'Folder Password Set',
        'UUID',
        'Folder ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_break_in_reports(context):
    source_paths = _galleryvault_dbs(unique_files(context))
    data_list = []
    query = '''
    SELECT timestamp, wrongly_attempt_code, locking_type, photo_path, location_latitude,
           location_longitude, address, is_new
    FROM break_in_report
    ORDER BY timestamp
    '''
    for user, record in _user_rows(context, source_paths, 'break_in_report', query):
        media = check_in_media(record[3], os.path.basename(record[3] or '')) or '' if record[3] else ''
        data_list.append((
            _ms(record[0]), user, record[1], record[2], media, record[3], record[4],
            record[5], record[6], record[7],
        ))

    data_headers = (
        ('Timestamp', 'datetime'),
        'Android User',
        'wrongly_attempt_code (as stored)',
        'Locking Type',
        ('Photo', 'media'),
        'Photo Path',
        'Latitude',
        'Longitude',
        'Address',
        'is_new (as stored)',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_break_in_images(context):
    files_found = context.get_files_found()
    data_list = []
    source_path = ''

    for file_found in files_found:
        file_found = str(file_found)
        if not os.path.isfile(file_found):
            continue
        source_path = os.path.dirname(file_found)
        name = os.path.basename(file_found)
        match = BREAK_IN_NAME.search(name)
        captured = ''
        if match:
            day, clock = match.groups()
            captured = f'{day[0:4]}-{day[4:6]}-{day[6:8]} {clock[0:2]}:{clock[2:4]}:{clock[4:6]}'
        media = check_in_media(file_found, name) or ''
        data_list.append((captured, media, name, os.path.getsize(file_found),
                          context.get_relative_path(file_found)))

    data_headers = (
        'File Name Time',
        ('Image', 'media'),
        'File Name',
        'File Size',
        'Path',
    )
    return data_headers, data_list, source_path


@artifact_processor
def galleryvault_locked_apps(context):
    source_paths = _dbs_named(unique_files(context), 'AppLock.db')
    data_list = []
    for user, record in _user_rows(
            context, source_paths, 'locked_app',
            'SELECT package_name, disguise_lock, _id FROM locked_app ORDER BY package_name'):
        data_list.append((user, record[0], 'Yes' if record[1] else 'No', record[2]))

    data_headers = ('Android User', 'Package Name', 'Disguise Lock', 'Row ID')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_applock_break_ins(context):
    source_paths = _dbs_named(unique_files(context), 'AppLock.db')
    data_list = []
    query = '''
    SELECT timestamp, package_name, wrongly_attempt_code, locking_type, photo_path, is_new
    FROM break_in_report_in_applock
    ORDER BY timestamp
    '''
    for user, record in _user_rows(context, source_paths, 'break_in_report_in_applock', query):
        media = check_in_media(record[4], os.path.basename(record[4] or '')) or '' if record[4] else ''
        data_list.append((_ms(record[0]), user, record[1], record[2], record[3], media,
                          record[4], record[5]))

    data_headers = (
        ('Timestamp', 'datetime'),
        'Android User',
        'Package Name',
        'wrongly_attempt_code (as stored)',
        'Locking Type',
        ('Photo', 'media'),
        'Photo Path',
        'is_new (as stored)',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_browser_history(context):
    source_paths = _galleryvault_dbs(unique_files(context))
    data_list = []
    query = 'SELECT last_visit_time_utc, title, url, host FROM browser_history ORDER BY last_visit_time_utc'
    for user, record in _user_rows(context, source_paths, 'browser_history', query):
        data_list.append((_ms(record[0]), user, record[1], record[2], record[3]))

    data_headers = (
        ('Last Visit Time', 'datetime'),
        'Android User',
        'Title',
        'URL',
        'Host',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_browser_urls(context):
    source_paths = _galleryvault_dbs(unique_files(context))
    data_list = []
    query = '''
    SELECT last_visit_time_utc, create_time_utc, title, url, visit_count, fav_icon_url
    FROM web_url
    ORDER BY _id
    '''
    for user, record in _user_rows(context, source_paths, 'web_url', query):
        data_list.append((_ms(record[0]), _ms(record[1]), user, record[2], record[3], record[4],
                          record[5]))

    data_headers = (
        ('Last Visit Time', 'datetime'),
        ('Create Time', 'datetime'),
        'Android User',
        'Title',
        'URL',
        'Visit Count',
        'Favicon URL',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_downloads(context):
    source_paths = _galleryvault_dbs(unique_files(context))
    data_list = []
    query = '''
    SELECT begin_time, end_time, name, url, web_url, local_path, mime_type, total_size,
           downloaded_size, download_percentage, state, error_code, thumbnail_url
    FROM download_task
    ORDER BY begin_time
    '''
    # Older stores lack web_url and download_percentage; an absent column is reported empty.
    for user, record in _user_rows(context, source_paths, 'download_task', query, drift=True):
        data_list.append((
            _ms(record[0]), _ms(record[1]), user, record[2], record[3], record[4], record[5],
            record[6], record[7], record[8], record[9], record[10], record[11], record[12],
        ))

    data_headers = (
        ('Begin Time', 'datetime'),
        ('End Time', 'datetime'),
        'Android User',
        'Name',
        'Download URL',
        'Page URL',
        'Local Path',
        'MIME Type',
        'Total Size',
        'Downloaded Size',
        'Percentage',
        'State',
        'Error Code',
        'Thumbnail URL',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_unhide_history(context):
    source_paths = _galleryvault_dbs(unique_files(context))
    data_list = []
    query = '''
        SELECT action_time, create_time, name, action_type, file_type, target_path,
               original_path, mime_type, size, duration, uuid, file_id
        FROM export_unhidden_history
        ORDER BY action_time
        '''
    for user, record in _user_rows(context, source_paths, 'export_unhidden_history', query):
        data_list.append((
            _ms(record[0]), _ms(record[1]), user, record[2], record[3], record[4], record[5],
            record[6], record[7], record[8], record[9], record[10], record[11],
        ))

    data_headers = (
        ('Action Time', 'datetime'),
        ('Create Time', 'datetime'),
        'Android User',
        'File Name',
        'Action Type Value',
        'File Type Value',
        'Target Path',
        'Original Path',
        'MIME Type',
        'Size',
        'Duration',
        'UUID',
        'File ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_recycle_bin(context):
    source_paths = _galleryvault_dbs(unique_files(context))
    data_list = []
    query = '''
    SELECT recycle_bin_v1.delete_time, file_v1.name, file_v1.original_path, file_v1.mime_type,
           file_v1.file_size, file_v1.uuid, recycle_bin_v1.file_id
    FROM recycle_bin_v1
    LEFT JOIN file_v1 ON recycle_bin_v1.file_id = file_v1._id
    ORDER BY recycle_bin_v1.delete_time
    '''
    for user, record in _user_rows(context, source_paths, 'recycle_bin_v1', query):
        data_list.append((_ms(record[0]), user, record[1], record[2], record[3], record[4],
                          record[5], record[6]))

    data_headers = (
        ('Delete Time', 'datetime'),
        'Android User',
        'File Name',
        'Original Path',
        'MIME Type',
        'File Size',
        'UUID',
        'File ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_file_actions(context):
    # The log is read from the vault backup folder on each user's shared storage and from
    # the app's own databases folder. Both are kept, so a row held by only one is reported.
    source_paths = _dbs_named(unique_files(context), 'file_action_log.db')
    data_list = []
    query = 'SELECT action_time, action_type, file_path, _id FROM file_action ORDER BY action_time'
    for source_path in source_paths:
        user = _store_user(context, source_path)
        store = _file_action_store(context.get_relative_path(source_path))
        for record in _query(source_path, 'file_action', query):
            data_list.append((_ms(record[0]), user, store, record[1], record[2], record[3]))

    data_headers = (
        ('Action Time', 'datetime'),
        'Android User',
        'Store',
        'Action Type Value',
        'Vault File Path',
        'Row ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_preferences(context):
    # Kidd.xml can appear under more than one storage view of the same app
    # directory; read each preference file once, not once per spelling.
    files_found = unique_files(context)

    data_list = []
    source_paths = []

    # (friendly label, raw shared_prefs key, is a millisecond timestamp)
    preference_fields = (
        ('Authentication Email', 'AuthenticationEmail', False),
        ('Gallery Vault Folder', 'gallery_vault_folder', False),
        ('First Open Time', 'first_open_time', True),
        ('Last Recycle Bin Cleanup Time', 'last_clear_expire_recycle_bin_file_time', True),
        ('Cloud Storage Type', 'use_cloud_storage_type', False),
        ('Icon Disguise Enabled', 'icon_disguise_enabled', False),
        ('Calculator Disguise Shortcut ID', 'calculator_short_cut_id', False),
        ('Icon Disguise Enabled Time', 'last_enable_icon_disguise_time', True),
        ('App Fresh Installer', 'app_fresh_installer', False),
        ('Signature', 'signature', False),
        ('Is Unlocked', 'is_unlocked', False),
        ('Active Time', 'ActiveTimeMS', True),
        ('App Version Code', 'VersionCode', False),
        ('Fresh Install Version Code', 'FreshInstallVersionCode', False),
        ('Launch Count', 'launch_times', False),
        ('Add File Count', 'add_file_times', False),
        ('Unlock Successfully Profile ID', 'unlock_successfully_profile_id', False),
        ('Last Android ID (DES key source)', 'last_android_id', False),
    )

    for file_found in files_found:
        file_found = str(file_found)

        if os.path.basename(file_found) != 'Kidd.xml':
            continue

        try:
            root = ET.parse(file_found).getroot()
        except (ET.ParseError, OSError) as error:
            logfunc(
                f'GalleryVault: could not parse Kidd.xml '
                f'{file_found}: {error}'
            )
            continue

        source_paths.append(file_found)
        user = _store_user(context, file_found)
        first_row = len(data_list)

        for label, raw_key, is_timestamp in preference_fields:
            value = _get_xml_value(root, raw_key)

            if is_timestamp:
                value = _ms(value)

            data_list.append((
                label,
                value,
                raw_key,
            ))

        lock_pin = _get_xml_value(root, 'LockPin')
        lock_pin_part_1 = ''
        lock_pin_part_2 = ''

        if (
            lock_pin
            and len(lock_pin) == 72
            and all(c in '0123456789abcdefABCDEF' for c in lock_pin)
        ):
            lock_pin_part_1 = lock_pin[:40]
            lock_pin_part_2 = lock_pin[40:]

        data_list.extend([
            (
                'LockPin',
                lock_pin,
                'LockPin',
            ),
            (
                'LockPin Part 1 SHA1 (40 hex)',
                lock_pin_part_1,
                'LockPin',
            ),
            (
                'LockPin Part 2 MD5 (32 hex)',
                lock_pin_part_2,
                'LockPin',
            ),
        ])
        data_list[first_row:] = [(user,) + row for row in data_list[first_row:]]

    data_headers = (
        'Android User',
        'Preference',
        'Value',
        'Original Key',
    )

    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_account_profile(context):
    # AccountProfile.xml is decrypted with a key derived from last_android_id in the
    # Kidd.xml sitting next to it. A device with more than one Android user holds one
    # pair per user, each with its own android_id, so the two files must be paired
    # inside a single container. Group by the container the storage views collapse to
    # (unique_files removes the duplicate spellings first), then decrypt each container's
    # profile only with its own Kidd, so one user's profile is never keyed on another's.
    containers = {}

    for file_found in unique_files(context):
        file_found = str(file_found)
        basename = os.path.basename(file_found)
        if basename not in ('AccountProfile.xml', 'Kidd.xml'):
            continue
        relative = context.get_relative_path(file_found)
        slot = containers.setdefault(_account_container(relative), {})
        slot['profile' if basename == 'AccountProfile.xml' else 'kidd'] = file_found

    data_list = []
    source_paths = []

    for container in sorted(containers):
        slot = containers[container]
        profile_path = slot.get('profile')
        kidd_path = slot.get('kidd')

        if not profile_path or not kidd_path:
            present = profile_path or kidd_path
            logfunc('GalleryVault: AccountProfile.xml and Kidd.xml are not both present '
                    f'for container {context.get_relative_path(present)}; skipping')
            continue

        try:
            kidd_root = ET.parse(kidd_path).getroot()
            profile_root = ET.parse(profile_path).getroot()
        except (ET.ParseError, OSError) as error:
            logfunc(f'GalleryVault: could not parse account preferences: {error}')
            continue

        android_id = _get_xml_value(kidd_root, 'last_android_id').strip()
        if len(android_id) < 8:
            logfunc('GalleryVault: last_android_id not found or invalid in '
                    f'{context.get_relative_path(kidd_path)}')
            continue

        source_paths.extend((kidd_path, profile_path))

        # GalleryVault's DES helper uses an 8-byte DES key.
        des_key = android_id[:8]

        account_email = _galleryvault_des_decrypt(
            _get_xml_value(profile_root, 'AccountEmail'), des_key)
        account_id = _galleryvault_des_decrypt(
            _get_xml_value(profile_root, 'AccountId'), des_key)
        account_info_raw = _galleryvault_des_decrypt(
            _get_xml_value(profile_root, 'AccountInfo'), des_key)

        account_info = {}
        if account_info_raw:
            try:
                account_info = json.loads(account_info_raw)
            except ValueError:
                logfunc('GalleryVault: decrypted AccountInfo is not valid JSON')

        user = _account_user(context.get_relative_path(kidd_path))
        data_list.extend([
            (user, 'Account Email', account_email),
            (user, 'Account ID', account_id),
            (user, 'Account Name', account_info.get('name', '')),
            (user, 'Account Active', str(account_info.get('active', ''))),
            (user, 'OAuth Login', str(account_info.get('is_oauth_login', ''))),
            (user, 'OAuth Provider', account_info.get('oauth_provider', '')),
            (user, 'OAuth User Email', account_info.get('oauth_user_email', '')),
            (user, 'Account Token', account_info.get('token', '')),
        ])

    data_headers = (
        'Android User',
        'Name',
        'Value',
    )

    return (
        data_headers,
        data_list,
        '\n'.join(source_paths),
    )

@artifact_processor
def galleryvault_cloud_account(context):
    source_paths = _cloud_cache_dbs(context)
    data_list = []

    drive_query = '''
    SELECT drive_provider, drive_account_id, drive_id, drive_identity_id, is_primary,
           status, space_used, drive_storage_size, root_folder_internal_id
    FROM user_cloud_drive
    ORDER BY is_primary DESC
    '''
    for source_path in source_paths:
        user = _store_user(context, source_path)
        rows = []
        for record in _query(source_path, 'user_cloud_drive', drive_query):
            rows.extend([
                ('Cloud Provider', record[0]),
                ('Cloud Account', record[1]),
                ('Drive ID', record[2]),
                ('Drive Identity ID', record[3]),
                ('Primary Drive', 'Yes' if record[4] else 'No'),
                ('Drive Status', record[5]),
                ('Space Used (bytes)', record[6]),
                ('Drive Storage Size (bytes)', record[7]),
                ('Root Folder Internal ID', record[8]),
            ])

        for record in _query(
                source_path, 'user_cloud_storage_property',
                'SELECT storage_level_type, status FROM user_cloud_storage_property'):
            rows.extend([
                ('Storage Level Type', record[0]),
                ('Storage Property Status', record[1]),
            ])

        for record in _query(
                source_path, 'user_cloud_monthly_usage',
                'SELECT added_file_count, add_file_quota, is_upload_exceed_max '
                'FROM user_cloud_monthly_usage'):
            rows.extend([
                ('Files Added This Month', record[0]),
                ('Monthly File Quota', record[1]),
                ('Quota Exceeded', 'Yes' if record[2] else 'No'),
            ])
        data_list.extend((user, name, value) for name, value in rows)

    data_headers = ('Android User', 'Name', 'Value')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_cloud_folders(context):
    source_paths = _cloud_cache_dbs(context)
    data_list = []

    query = '''
    SELECT create_date_utc, name, folder_uuid, files_count, revision_id,
           parent_folder_id, entry_id, cloud_drive_id
    FROM cloud_folders
    ORDER BY create_date_utc
    '''
    for source_path in source_paths:
        # Parent ids resolve only within the database that holds them.
        folder_map = _cloud_folder_map(source_path)
        path_cache = {}
        user = _store_user(context, source_path)
        for record in _query(source_path, 'cloud_folders', query):
            parent_path = _cloud_folder_path(record[5], folder_map, path_cache)
            data_list.append((
                _ms(record[0]), user, record[1], parent_path or '/', record[2], record[3],
                record[4], record[6], record[7],
            ))

    data_headers = (
        ('Create Time', 'datetime'),
        'Android User',
        'Folder Name',
        'Parent Path',
        'Folder UUID',
        'Files Count',
        'Revision ID',
        'Entry ID',
        'Cloud Drive ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_cloud_files(context):
    source_paths = _cloud_cache_dbs(context)
    data_list = []

    query = '''
    SELECT file_add_time_utc, file_org_create_time_utc, name, file_uuid, mime_type,
           size, image_width, image_height, parent_folder_id, is_complete, has_thumb,
           cloud_file_storage_key, file_encryption_key, move_to_recycle_bin_time_utc,
           file_content_hash, cloud_drive_id
    FROM cloud_files
    ORDER BY file_add_time_utc
    '''
    for source_path in source_paths:
        # Parent ids resolve only within the database that holds them.
        folder_map = _cloud_folder_map(source_path)
        path_cache = {}
        user = _store_user(context, source_path)
        for record in _query(source_path, 'cloud_files', query):
            folder_path = _cloud_folder_path(record[8], folder_map, path_cache) or '/'
            dimensions = f'{record[6]} x {record[7]}' if record[6] or record[7] else ''
            encryption_key = record[12].hex() if record[12] else ''
            data_list.append((
                _ms(record[0]), _ms(record[1]), user, record[2], folder_path, record[3],
                record[4], record[5], dimensions, record[9],
                'Yes' if record[10] else 'No', _ms(record[13]), record[11],
                encryption_key, record[14], record[15],
            ))

    data_headers = (
        ('Cloud Add Time', 'datetime'),
        ('Original Create Time', 'datetime'),
        'Android User',
        'File Name',
        'Cloud Folder Path',
        'File UUID',
        'MIME Type',
        'Size (bytes)',
        'Dimensions',
        'is_complete (as stored)',
        'Has Thumbnail',
        ('Moved to Recycle Bin', 'datetime'),
        'Cloud Storage Key',
        'File Encryption Key (hex)',
        'File Content Hash',
        'Cloud Drive ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_cloud_change_history(context):
    source_paths = _cloud_cache_dbs(context)
    data_list = []

    query = '''
    SELECT modify_date_utc, entry_type, entry_uuid, change_action, revision_id,
           entry_id, cloud_drive_id
    FROM entry_change_history
    ORDER BY modify_date_utc
    '''
    for source_path in source_paths:
        # Entry names resolve only within the database that holds the entry.
        name_by_uuid = {}
        for record in _query(
                source_path, 'cloud_folders', 'SELECT folder_uuid, name FROM cloud_folders'):
            if record[0]:
                name_by_uuid[record[0]] = record[1]
        for record in _query(
                source_path, 'cloud_files', 'SELECT file_uuid, name FROM cloud_files'):
            if record[0]:
                name_by_uuid[record[0]] = record[1]
        user = _store_user(context, source_path)
        for record in _query(source_path, 'entry_change_history', query):
            data_list.append((
                _ms(record[0]), user, CLOUD_ENTRY_TYPES.get(record[1], record[1]),
                name_by_uuid.get(record[2], ''), record[2], record[3], record[4],
                record[5], record[6],
            ))

    data_headers = (
        ('Modify Time', 'datetime'),
        'Android User',
        'Entry Type',
        'Entry Name',
        'Entry UUID',
        'Change Action Value',
        'Revision ID',
        'Entry ID',
        'Cloud Drive ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def galleryvault_cloud_upload_tasks(context):
    source_paths = _cloud_cache_dbs(context)
    data_list = []

    query = '''
    SELECT cloud_file_upload_tasks.begin_time, cloud_files.name,
           cloud_file_upload_tasks.bytes_current, cloud_file_upload_tasks.bytes_total,
           cloud_file_upload_tasks.state, cloud_file_upload_tasks.error_code,
           cloud_upload_part_tasks.type, cloud_upload_part_tasks.bytes_current,
           cloud_upload_part_tasks.bytes_total, cloud_upload_part_tasks.error_code,
           cloud_file_upload_tasks.cloud_file_storage_key,
           cloud_file_upload_tasks.cloud_file_encryption_key,
           cloud_file_upload_tasks._id
    FROM cloud_file_upload_tasks
    LEFT JOIN cloud_files ON cloud_file_upload_tasks.cloud_file_id = cloud_files.entry_id
    LEFT JOIN cloud_upload_part_tasks
           ON cloud_upload_part_tasks.cloud_file_transfer_task_id = cloud_file_upload_tasks._id
    ORDER BY cloud_file_upload_tasks.begin_time
    '''
    for user, record in _user_rows(context, source_paths, 'cloud_file_upload_tasks', query):
        percent = ''
        if record[8]:
            percent = f'{(record[7] or 0) / record[8] * 100:.1f}%'
        encryption_key = record[11].hex() if record[11] else ''
        data_list.append((
            _ms(record[0]), user, record[1], record[2], record[3], record[4], record[5],
            record[6], record[7], record[8], percent, record[9], record[10],
            encryption_key, record[12],
        ))

    data_headers = (
        ('Begin Time', 'datetime'),
        'Android User',
        'File Name',
        'File Bytes Uploaded',
        'File Bytes Total',
        'Task State',
        'Task Error Code',
        'Part Type',
        'Part Bytes Uploaded',
        'Part Bytes Total',
        'Part Percent Complete',
        'Part Error Code',
        'Cloud Storage Key',
        'File Encryption Key (hex)',
        'Task ID',
    )
    return data_headers, data_list, '\n'.join(source_paths)
