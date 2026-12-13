"""Android Memory: records decoded from an Android RAM dump (.bin).

A RAM dump has no file system. The decoding lives in scripts/android_memory/, which reads the dump
once per run and keeps each stage's tables for the artifacts below. Every row carries the byte offset
in the dump it was decoded from, so each value can be checked in a hex viewer.
"""

from datetime import datetime, timezone

from scripts import android_memory
from scripts.ilapfuncs import artifact_processor, logfunc

# The dump is the input itself, given as a single file (-t file, or "single file" in the window). That input
# matches the last part of a pattern against its own name, so this one finds the dump there, and in an
# extraction it names a folder that does not exist: the .bin files of a phone's apps are never read.
RAM_DUMP = 'ANDROID_RAM_DUMP/*.bin'

_COMMON_NOTES = (
    "Decoded from a physical RAM dump of an Android device, not from a file system. Each row's "
    "Offset is the byte position in the dump the record was read from. Memory holds whatever was "
    "resident at acquisition: a missing record is not evidence that it never existed, and a record "
    "present may be a stale copy of an earlier state. A record carved outside its database can be partly "
    "overwritten. Run on Samsung dumps (Android 9 and Android 13) only. Give the dump as a single .bin file: "
    "a .bin inside an extraction is not read, nor is one under 512 MiB or with no Linux kernel in it, and "
    "the run log says so. On one Android 13 dump the kernel's process list was not found, and only system "
    "properties, event and log entries and carved media were read.")


def _meta(name, description, notes):
    return {
        "name": "Memory - " + name,
        "description": description,
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Android Memory",
        "notes": _COMMON_NOTES + " " + notes,
        "paths": (RAM_DUMP,),
        "output_types": "standard",
        "artifact_icon": "cpu",
    }


__artifacts_v2__ = {
    "androidMemoryKeyProperties": _meta(
        "Device Properties", "Selected Android system properties (model, build, serial, SIM and similar) "
        "found as property records in the dump, with how many copies of each value were seen.",
        "A property record is accepted only when the rest of its fixed-size value field is zero-filled, "
        "as the property area stores it; text that merely looks like name=value is not reported. Copies is the number of places in the dump it was found."),
    "androidMemorySystemProperties": _meta(
        "System Properties", "Android system property records found in the dump.",
        "Same acceptance rule as Device Properties. Source is the kind of record the value came from."),
    "androidMemoryAmEvents": _meta(
        "Activity Manager Events", "Activity Manager binary event-log records (am_*) with their "
        "decoded fields, writer PID/UID and time.",
        "Records are decoded against the event tag list found in the same dump. On some Android 11+ "
        "dumps the record headers are not resident and Time is empty."),
    "androidMemoryProcesses": _meta(
        "Kernel Process List", "Processes in the kernel task list at acquisition, with PID, parent, "
        "UID, start time and open file count.",
        "The kernel structure offsets are calibrated from the dump itself. Start Time places the "
        "kernel's start-since-boot on the wall clock using process starts seen in the event log or "
        "logd; it is empty when no anchor was found."),
    "androidMemoryOpenFiles": _meta(
        "Kernel Open Files", "Files each process had open at acquisition, with the path rebuilt from "
        "the kernel's directory entries and mounts.",
        "Paths are rebuilt by walking dentries and mounts; a path that could not be completed is "
        "reported as far as it was read."),
    "androidMemoryProcessChecks": _meta(
        "Process Cross-Checks", "Processes compared both ways between Activity Manager / logd process "
        "starts and the kernel process list.",
        "Status says whether a started process is still in the kernel list or the other way round. "
        "A process not in the kernel list may have ended before acquisition."),
    "androidMemoryDeviceTimeline": _meta(
        "Device Timeline", "Boot time and newest process start derived from the kernel and the logs.",
        "Boot time is the kernel's real start time of the anchored processes subtracted from their "
        "wall-clock start; Source says which log supplied the anchor."),
    "androidMemoryBootShutdown": _meta(
        "Boot and Shutdown", "Restart reasons, boot-completion times and shutdown requests found in memory.",
        "Rows from system property records describe the boot the dump was taken in. Rows marked 'text "
        "found in memory' are text matches, not decoded records: an app's note of when an earlier boot "
        "completed, or a kernel command line left from an earlier boot. Reset-reason codes are the "
        "vendor's own and are reported as found, not interpreted. Hits counts the copies seen."),
    "androidMemoryNetworkConnections": _meta(
        "Network Connections", "Internet sockets each process had open at acquisition: protocol, local and "
        "remote address and port, and TCP state (like netstat).",
        "Read from the kernel: each socket among a process's open files is followed to its struct sock, "
        "whose address and port fields are decoded. Field positions are found by voting on the dump's own "
        "sockets. Only IPv4 and IPv6 sockets are listed; the log gives the count of other kinds (unix, "
        "netlink...). A remote address of 0.0.0.0 or :: means none (listening or unconnected). An IPv6 socket's "
        "addresses are empty when where this kernel keeps them was not found; its family and ports are still read."),
    "androidMemoryKernelLog": _meta(
        "Kernel Log (dmesg)", "Kernel log lines from Samsung's kernel log buffer, including lines from "
        "earlier boots that survived a warm restart: uptime, level, CPU, process, PID and message.",
        "On the Samsung phones tested, the kernel log buffer holds text lines in a fixed format, <level>[uptime] "
        "[cpu:process:pid] message. A line is kept only when it is part of a run of lines that follow each other with "
        "no gap, as they do in the buffer. Uptime is seconds since the boot that wrote the line, not a date: Run "
        "Offset groups lines of one buffer, so lines from different boots can be told apart (a run whose uptimes are "
        "larger than the current boot's age is from an earlier boot). The same line found in another copy of the "
        "buffer is listed once; Copies is the number of places in the dump it was found. Kernel logs in any other "
        "format are not read."),
    "androidMemoryAppSettings": _meta(
        "App Settings (shared_prefs)", "Values in the apps' settings files (Android SharedPreferences) "
        "that were cached in RAM: app, file, setting name, type and value.",
        "Files are rebuilt from the kernel page cache, including files no app had open (found through each "
        "file system's list of cached inodes). The XML format is Android's own, so it is read the same way for any app; "
        "Android binary XML (ABX) is decoded too. Value As Time is a UTC reading of numbers that fall between "
        "2010 and 2035 as Unix seconds or milliseconds - a reading, not proof the value is a time. File "
        "Complete is 0 when pages of the file were missing; only entries before the gap are listed."),
    "androidMemoryCarvedRecords": _meta(
        'Carved App Records',
        "Records of app databases that were only partly in RAM, carved from anywhere in memory by each table's "
        "own layout: database, table and the record's values.",
        "For a database whose pages were not all in RAM, its table definitions (CREATE TABLE), when found in RAM, "
        "give each table's column count, types and NOT NULL columns. Records with that layout are searched in all "
        "memory that can hold them (not pages of complete files or of files that are not databases), and kept only "
        "if they decode in full with real text. Selecting this artifact searches every such table (slow: about "
        "12-16 minutes per dump); without it, only the tables other artifacts read are searched. Library tables shared "
        "by many apps, and tables whose columns are mostly untyped, are not searched. A record that fits several "
        "tables is given to one in a fixed order; Also In lists other databases with the same table layout, which a "
        "record may belong to instead. Records that fit an artifact (messages, calls, notes...) also appear there. Copies is the number of places in the dump it was found."),
    "androidMemoryPhotoVaultMedia": _meta(
        'Photo Vault Media',
        'Items stored in a photo vault app (Private Photo Vault, com.enchantedcloud.photovault): vault file, thumbnail, album, type, size, created, deleted and favourite flags, and whether the item is in the main or the decoy (fake PIN) vault.',
        "Read from the vault's database (ppv.db, table MediaFile) rebuilt from memory, or carved by the table's own "
        "layout from anywhere in RAM. The vault files themselves are encrypted; Encryption keys are not listed. Album "
        "and Vault come from the Album table (bucket albums_decoy = decoy vault). Source says whether a row was read "
        "from a database rebuilt from memory, carved from a loose SQLite page, or carved by table layout from RAM; "
        "Copies is the number of places in the dump the row was found; Other Offsets lists those places other than "
        "Offset."),
    "androidMemoryPhotoVaultAlbums": _meta(
        'Photo Vault Albums',
        'Albums of a photo vault app (Private Photo Vault), including those of the decoy (fake PIN) vault.',
        "Read from the vault's database (ppv.db, table Album) rebuilt from memory or carved by table layout. Source "
        "says whether a row was read from a database rebuilt from memory, carved from a loose SQLite page, or carved "
        "by table layout from RAM; Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemoryInstagramTimeInApp": _meta(
        "Instagram Time In App", "Periods the Instagram app was in use, from its time_in_app database: start, "
        "end and duration of each session.",
        "Read from Instagram's time_in_app_<user id>.db rebuilt from memory (or its pages carved from RAM). Start and "
        "end are the wall-clock times Instagram stored (Unix seconds, UTC). Start and end event are Instagram's own "
        "codes for what opened and closed the session, reported as stored; their meanings are not documented. Start "
        "and End Uptime are the stored start_uptime and end_uptime values; their unit is not documented. Source names "
        "the database the row came from. Copies is the number of places in the dump the row was found; Other Offsets "
        "lists those places other than Offset."),
    "androidMemoryZelloHistory": _meta(
        'Zello History',
        'Zello (walkie-talkie app) message history: voice and text messages, contact, direction, time and length.',
        "Read from Zello's history database (table items) rebuilt from memory or carved from RAM. Time is as stored "
        "(milliseconds, UTC). Type is Zello's own code, shown as stored (on the test phone every type 1 row had codec "
        "opus and no text). Source says whether a row was read from a database rebuilt from memory or carved from a "
        "loose SQLite page; Copies is the number of places in the dump the row was found; Other Offsets lists those "
        "places other than Offset."),
    "androidMemoryEvernoteNotes": _meta(
        'Evernote Notes',
        'Evernote notes: title, created and updated times, notebook, author, place and location.',
        "Read from Evernote's account database (user<id>-<time>-Evernote.db, table notes) rebuilt from memory or "
        "carved from RAM. Source says whether a row was read from a database rebuilt from memory or carved from a "
        "loose SQLite page; Copies is the number of places in the dump the row was found; Other Offsets lists those "
        "places other than Offset."),
    "androidMemoryEvernoteAttachments": _meta(
        'Evernote Attachments',
        'Files attached to Evernote notes: file name, type, size, camera make and model, location.',
        "Read from Evernote's account database (table resources) rebuilt from memory or carved from RAM. Note GUID "
        "links each attachment to Evernote Notes. Source says whether a row was read from a database rebuilt from "
        "memory or carved from a loose SQLite page; Copies is the number of places in the dump the row was found; "
        "Other Offsets lists those places other than Offset."),
    "androidMemoryEvernoteMessages": _meta(
        'Evernote Messages',
        'Evernote work-chat and note-sharing messages: time, thread, sender and body.',
        "Read from Evernote's account database (table messages) rebuilt from memory or carved from RAM. Sender names "
        "come from the same database's identities table, when present. Source says whether a row was read from a "
        "database rebuilt from memory or carved from a loose SQLite page; Copies is the number of places in the dump "
        "the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryEvernoteIdentities": _meta(
        'Evernote Contacts',
        'People known to the Evernote account (sharing and messaging): user ID, name, contact and type.',
        "Read from Evernote's account database (table identities) rebuilt from memory or carved from RAM. Contact type "
        "is Evernote's own code, reported as stored. Source says whether a row was read from a database rebuilt from "
        "memory or carved from a loose SQLite page; Copies is the number of places in the dump the row was found; "
        "Other Offsets lists those places other than Offset."),
    "androidMemoryPhotoVaultImports": _meta(
        'Photo Vault Imports',
        "Phone media the photo vault app last imported, resolved to the original file through Android's media catalog: original path, MIME type, size, and the catalog's added and taken times.",
        'The vault keeps the Android media links of its last successful import in its settings (APP_PREFERENCES.xml, lastSuccessfullyImportedFileList: content://media/external/images/media/<id>). Each id is looked up in the media catalog rows read from RAM (files table, by row id). Pairing an import with a vault item (Photo Vault Media) is not stored by the app; import order, size and dimensions can support it.'),
    "androidMemoryRecentAppScreenshots": _meta(
        'Recent App Screenshots',
        "Screenshots Android kept of recently used apps for the app switcher (task snapshots), with the app, "
        "when the task was last used, and the snapshot details.",
        "Read from files cached in RAM: /data/system_ce/<user>/snapshots/<task id>.jpg and _reduced.jpg (the "
        "screenshots), <task id>.proto (orientation, windowing mode, and on Android 10+ the top activity) and "
        "recent_tasks/<task id>_task.xml (activity, uid, last used). When neither names the app, Activity Manager "
        "events with the same task id are used (App From). Pages of a screenshot missing from RAM are filled with "
        "zeros, which shows as a grey band. Tasks with a record or details but no screenshot in RAM are listed too."),
    "androidMemoryClipboard": _meta(
        'Clipboard (Samsung)',
        "Items of the Samsung clipboard history: what was copied (text, image, HTML, link...), when, by which "
        "app (uid), its position in the history, and for images the image file and whether it was in RAM.",
        "Read from files cached in RAM: /data/clipboard/<id>/clip (or /data/semclipboard/ on newer phones), one "
        "serialized Java object per item, and clips.info, the history list (position 1 = newest). Copied is the item's "
        "own timestamp. In History 'no' means the item's file was in RAM but the history list no longer names it "
        "(removed). Caller UID 1000 is Android's system UID (AOSP Process.SYSTEM_UID)."),
    "androidMemoryNotificationLog": _meta(
        'Notification Log',
        "Android's own log of notifications: when each was posted, clicked, removed or dismissed, by which app, "
        "with its notification ID, tag, category and how long it was shown.",
        "Read from /data/system/notification_log.db (table log; AOSP NotificationUsageStats.SQLiteLog, Android 11 "
        "source, deletes rows older than one week, HORIZON_MS) and its journal: rebuilt from the page cache, carved "
        "from SQLite pages in RAM, or carved by the table's layout (record search). Event codes 1-4 = posted, clicked, "
        "removed, dismissed (EVENT_TYPE_POST, _CLICK, _REMOVE, _DISMISS in the same class). Time Since Posted is "
        "posttime_ms as stored: for removed and dismissed events AOSP writes the milliseconds since the notification "
        "was posted (SingleNotificationStats.getCurrentPosttimeMs), not a date. Key is user|app|notification "
        "id|tag|uid. Shown and expanded times are in milliseconds. Copies is the number of places in the dump the row "
        "was found; Other Offsets lists those places other than Offset."),
    "androidMemoryInstalledApps": _meta(
        'Installed Apps',
        'Apps installed on the device and their state for each user: app uid, third-party or system, installed for the user, enabled or disabled, stopped, never launched, hidden, suspended, and how it was installed.',
        "Read from files cached in RAM: /data/system/packages.list (one line per installed package: uid, data folder, signing "
        "class; 'third-party' = not signed by the platform, which includes updated Google apps), "
        "/data/system/users/<user>/package-restrictions.xml (per-user state; Never Launched is the stored nl "
        "attribute; Install Reason 'user' is PackageManager.INSTALL_REASON_USER) and, when in RAM, "
        "/data/system/packages.xml (version, first install and last update times, installer). User is empty for a "
        "package whose per-user file was not in RAM. Those files hold the app id; for a user other than 0, UID is "
        "user * 100000 + app id."),
    "androidMemoryDeviceUsers": _meta(
        'Device Users',
        'Users of the device: name, when the user was created and last logged in, and the build it last logged in on.',
        "Read from /data/system/users/<user>.xml cached in RAM. Flags is Android's user flag mask (for example 19 = "
        "primary, admin, initialized: UserInfo.FLAG_PRIMARY 1, FLAG_ADMIN 2, FLAG_INITIALIZED 0x10, AOSP Android 13 "
        "source)."),
    "androidMemoryAppUsageStats": _meta(
        'App Usage Stats',
        'Per-app usage totals for each daily, weekly, monthly and yearly interval: last time the app was active, time in the foreground, number of launches, time visible and time running a foreground service.',
        "Read from Android's usage statistics files cached in RAM: /data/system/usagestats/<user>/<interval>/<begin ms> (XML, Android 9 and older) or /data/system_ce/<user>/usagestats/<interval>/<begin ms> (protobuf, Android 10+; on Android 12+ package names come from the mappings file in the same folder, and a package missing from it, or every package when that file was not in RAM, shows as <token n>; which format a file has is read from the file itself). Times are stored as offsets from the interval's begin time (the file name). Only files whose pages are all in RAM are read; apps with no use in the interval are left out."),
    "androidMemoryUsageEvents": _meta(
        'Activity Events (Android Usage Stats)',
        "Timed events from Android's own usage statistics files (not Digital Wellbeing): activities resumed, paused and stopped, notifications, shortcuts, screen on and off, keyguard shown and hidden, device startup and shutdown, app standby changes.",
        "Read from the event log of the usage statistics interval files cached in RAM (see App Usage Stats). Class is "
        "the activity or service; Task Root Package is the app whose task the activity ran in (Android 10+). Standby "
        "Bucket is Android's app standby bucket number (10 active, 20 working set, 30 frequent, 40 rare, 45 "
        "restricted, 50 never: UsageStatsManager.STANDBY_BUCKET_*, AOSP Android 13 source). App Usage Events (Digital "
        "Wellbeing) is a different source: Samsung Digital Wellbeing's own database."),
    "androidMemoryGraphicsStats": _meta(
        'Daily App Graphics Stats',
        "Apps that drew on screen, per day: package and version, first and last time drawn in the day and number of frames, from Android's graphics statistics.",
        'Read from /data/system/graphicsstats/<day ms>/<package>/<version>/total files cached in RAM (protobuf: '
        'package, version code, stats start and end, frame summary). Stats Start and Stats End are the file\'s stats '
        'start and end, as stored. Days are UTC midnight.'),
    "androidMemoryBrowserHistory": _meta(
        'Browser History (Chromium)',
        'Web pages in Chromium browsing history: URL, title, last visit, visit and typed counts; and pages the browser kept a favicon for.',
        'Read from Chromium databases (Chrome, Samsung Internet, Edge, Brave and the web views inside apps) rebuilt '
        'from RAM, carved from their SQLite pages or found by their table layout. Source names the file (and so the '
        'app) a row came from. Chromium stores times as microseconds since 1601. Table urls of History (one row per '
        'URL); Table icon_mapping of Favicons gives pages that had a favicon even when the history was cleared or not '
        'in RAM (Kind: page with favicon). Copies is the number of places in the dump the row was found; Other Offsets '
        'lists those places other than Offset.'),
    "androidMemoryBrowserVisits": _meta(
        'Browser Visits (Chromium)',
        'Each visit to a web page in Chromium browsing history: time, URL, title, how the page was reached (typed, link, reload, redirect...) and time on the page.',
        "Read from Chromium databases (Chrome, Samsung Internet, Edge, Brave and the web views inside apps) rebuilt "
        "from RAM, carved from their SQLite pages or found by their table layout. Source names the file (and so the "
        "app) a row came from. Chromium stores times as microseconds since 1601. Table visits of History; URL and "
        "Title come from the urls row with the same id in the same file. Transition is Chromium's page transition "
        "(core type and qualifiers). Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemoryBrowserSearches": _meta(
        'Browser Searches (Chromium)',
        "Search terms typed into a Chromium browser's search engine.",
        'Read from Chromium databases (Chrome, Samsung Internet, Edge, Brave and the web views inside apps) rebuilt '
        'from RAM, carved from their SQLite pages or found by their table layout. Source names the file (and so the '
        'app) a row came from. Chromium stores times as microseconds since 1601. Table keyword_search_terms of '
        'History; URL ID is the urls row of the results page. Copies is the number of places in the dump the row was '
        'found; Other Offsets lists those places other than Offset.'),
    "androidMemoryBrowserDownloads": _meta(
        'Browser Downloads (Chromium)',
        'Files downloaded in a Chromium browser: where saved, from which URL and page, size, state and times.',
        "Read from Chromium databases (Chrome, Samsung Internet, Edge, Brave and the web views inside apps) rebuilt "
        "from RAM, carved from their SQLite pages or found by their table layout. Source names the file (and so the "
        "app) a row came from. Chromium stores times as microseconds since 1601. Table downloads of History; URL is "
        "the first URL of the download's chain (downloads_url_chains) in the same file. Copies is the number of places "
        "in the dump the row was found; Other Offsets lists those places other than Offset. Not yet tested on real "
        "data: none of the three test dumps held rows for it."),
    "androidMemoryBrowserCookies": _meta(
        'Browser Cookies (Chromium)',
        'Cookies stored by Chromium browsers and app web views: site, name, value, created, last accessed and expiry.',
        'Read from Chromium databases (Chrome, Samsung Internet, Edge, Brave and the web views inside apps) rebuilt '
        'from RAM, carved from their SQLite pages or found by their table layout. Source names the file (and so the '
        'app) a row came from. Chromium stores times as microseconds since 1601. Table cookies of Cookies '
        '(app_webview/Default/Cookies for web views inside apps). Copies is the number of places in the dump the row '
        'was found; Other Offsets lists those places other than Offset.'),
    "androidMemoryJsonFiles": _meta(
        'App JSON Files',
        'Values from JSON files of apps and of the system that were fully in RAM: app, file, key path and value (for example pending uploads, message statistics, app sessions and installation tokens).',
        "Files under /data/data, /data/user, /data/user_de, /data/system*, /data/misc and shared storage whose pages are all in RAM and whose content parses as JSON, with or without a .json extension. Each value is one row; Key is its path in the document (a.b[0].c). Time is filled when the value is a Unix time in seconds or milliseconds between 2000 and 2040 and the key's name refers to a time. At most 5000 values per file; values over 2000 characters are cut."),
    "androidMemoryPushMessages": _meta(
        'Push Messages (FCM)',
        "Push messages (Firebase Cloud Messaging) that apps received through Google Play services: app, when queued and sent, the data the app's server sent (often a notification's title and text or the sender), collapse key and message id.",
        "Read from Google Play services' LevelDB store /data/data/com.google.android.gms/files/fcm_queued_messages.ldb "
        "(log and table files cached in RAM; Snappy-compressed blocks are decompressed). Each value is a protobuf "
        "message decoded by field number. Google does not document this format; the field meanings below were worked "
        "out from the test phones' data: 1 queued time; 2 the message (3 sender id, 5 app, 6 collapse key, 7 data "
        "pairs, 9 message id, 17 time to live, 18 sent time). Text lists data values whose key names a title, body, "
        "message, sender..., including inside JSON values. Offset is where the log record (write batch) or table block "
        "holding the message starts. A message in several files or log records is listed once; "
        "Copies is the number of places in the dump it was found."),
    "androidMemoryLevelDB": _meta(
        'LevelDB Records',
        'Records of LevelDB stores of apps (Google Play services, web view Local Storage, IndexedDB...): store, key and value, decoded as text, UTF-16 text or protobuf where possible.',
        "NNNNNN.log, .ldb and .sst files under /data cached in RAM. Offset is where the log record (write batch) or table block holding the record starts. Log files are write batches in order (a value may have been overwritten or deleted later); table files are read through their index block, decompressing Snappy blocks; blocks with pages missing from RAM are skipped. State 'delete' is a deletion marker. Protobuf values are shown as a field tree by field number (no schema)."),
    "androidMemoryProtobufFiles": _meta(
        'Protobuf Files',
        'Protobuf files of apps and of the system (crash tombstones, task snapshots, Google app stores...) decoded without their schema: field tree and text values.',
        'Files under /data named *.pb, *.proto, *.protobuf, *.binarypb (and tombstone_NN.pb) whose pages are all in RAM and that parse in full as protobuf, from the start or after a 4-byte header. Fields are shown by number, as protoc --decode_raw does; Text Values lists every text field in order.'),
    "androidMemoryCommandLines": _meta(
        'Process Command Lines',
        "The command line of running processes found in the dump (the full app or service name and its arguments), read from each process's own memory.",
        "Offsets are worked out from the dump itself (no kernel symbols): see Processes. task_struct -> mm_struct; "
        "arg_start..arg_end is read through the process's page tables (arm64, 4 KiB pages; the RAM physical base is "
        "chosen as the one under which command lines read as text). Arguments Read 'no' = those pages could not be "
        "read (for example swapped out to zram, or not in the dump); Comm is then the kernel's 15-character name."),
    "androidMemoryLoadedLibraries": _meta(
        'Loaded Libraries and Mapped Files',
        "Libraries, app packages, compiled code, fonts and other files mapped into the memory of running processes, with the processes that map them.",
        "Offsets are worked out from the dump itself (no kernel symbols): see Processes. Each process's memory areas (mm_struct -> vm_area_struct list: vm_start, vm_end, vm_flags, vm_file) are walked; the file's path comes from its dentry and mount like Open Files. Executable = mapped with execute permission by at least one process. Processes lists name (pid). Offset is the "
        "vm_area_struct with the lowest dump offset among the processes that map the file."),
    "androidMemoryProcessMappedFiles": _meta(
        'Process Mapped Files',
        "Files outside the system partitions mapped into each running process: app packages and libraries under /data, databases' shared-memory files, downloaded or extracted code, data files.",
        'Offsets are worked out from the dump itself (no kernel symbols): see Processes. From the same memory-area walk as Loaded Libraries, one row per process and file, leaving out files under /system, /vendor, /product, /apex, /dev and other system locations. Permissions lists each distinct r/w/x and s(hared)/p(rivate) combination; First Address is the lowest mapping address. Offset is the first vm_area_struct '
        'found for the file in that process.'),
    "androidMemoryMounts": _meta(
        'Mounts',
        'Mounted file systems seen from open and mapped files: mount point, device, file system type.',
        "Offsets are worked out from the dump itself (no kernel symbols): see Processes. For each mount found holding a file that is open or mapped by a process: mount point (the path of the mount's root), device name (struct mount mnt_devname, voted on the dump) and file system type (super block -> file_system_type). Android gives apps their own mount namespaces, so the same mount appears in several (Mount Namespaces). Mounts with no open or mapped file are not listed."),
    "androidMemoryCachedNames": _meta(
        'Cached File Names',
        "File and folder names in the kernel's name cache for the data and system partitions, including names with no file behind them (deleted files, removed temporary and journal files, names an app looked for).",
        "Offsets are worked out from the dump itself (no kernel symbols): see Processes. Directory dentries' child lists (d_subdirs / d_child) are walked from each file system's root. Kind 'no file (negative entry)': the dentry has no inode, so the name was looked up, created or deleted and no file exists under it now. Size is the inode size of regular files. In Page Cache = the file's contents are among Rebuilt Files. File System is the mount point of the partition walked."),
    "androidMemoryNotificationHistory": _meta(
        'Notification History',
        "Notifications kept in Android's notification history (Android 11+; AOSP NotificationHistoryManager keeps it "
        "only while Settings.Secure.NOTIFICATION_HISTORY_ENABLED is on): app, posted time, title, text, channel and "
        "conversation.",
        "Read from /data/system_ce/<user>/notification_history/history/<ms> files whose pages are all in RAM (NotificationHistoryProto: string pool, then one entry per notification; package, channel and conversation are given as text or as an index into the string pool, counted from 1). File Started is the file's name (ms). For the notification log of older Android versions see Notification Log. Not yet tested on real data: none of the three test dumps held rows for it."),
    "androidMemoryNotificationChannels": _meta(
        'Notification Channels',
        "Each app's notification channels and settings: channel name and group, importance (and the importance the app set), blocked, fields the user changed, sound, vibration, badge; deleted channels with their deletion time (Android 13+). Apps known to the notification manager with no channel are listed once.",
        "Read from /data/system/notification_policy.xml cached in RAM (text XML up to Android 11, binary XML from "
        "Android 12). Blocked = importance none for the channel, its group or the app. User Changed decodes the "
        "channel's locked mask (NotificationChannel USER_LOCKED_* bits; other bits shown in hex). Deleted Time is "
        "shown when the file stores one. User is the app uid divided by 100000."),
    "androidMemoryNotificationAccess": _meta(
        'Notification Access & Do Not Disturb',
        'Apps with notification access (notification listeners), the notification assistant, apps with Do Not Disturb access, Do Not Disturb settings and rules, snoozed notifications and notification delegates.',
        "Read from /data/system/notification_policy.xml cached in RAM. Enabled 'yes' rows are the approved lists "
        "Android enforces (approval list primary or secondary, as in ManagedServices). Device Default = the entry is "
        "in the device's default list. Enabled 'no' rows are entries in user_set_services (Android 12+) that are not "
        "in the approved list now; the file does not say who set them or when. Do Not Disturb rule times are creation "
        "times. A delegate may post notifications on behalf of the app."),
    "androidMemoryAppOps": _meta(
        'App Ops (Permission Use)',
        "For each app and protected operation (camera, microphone, location, contacts, SMS, call log, clipboard, ...): the mode (allowed, denied, foreground only) and the last time the app used it or was refused, with how long and whether the app was on screen, in the background or acting through another app.",
        "Read from /data/system/appops.xml cached in RAM (text XML up to Android 11, binary XML from Android 12). Op "
        "names are AppOpsManager op codes as named in AOSP. Sensitive marks the operations in this tool's own list "
        "(location, camera, microphone, contacts, SMS, call log and similar); it is not an Android flag. Uid State is "
        "the app's state at the access (top = on screen). Access Via is the op flags (self, or through a trusted or "
        "untrusted proxy app given in Proxy Package). Rows marked (uid mode) are modes set for a whole uid. Android 9 "
        "and older store one time per operation; Android 10+ one per app state. Android writes this file at most every "
        "30 minutes and writes a pending change at shutdown (AOSP AppOpsService WRITE_DELAY and shutdown(), Android 13 "
        "source), so the newest uses may not be in it."),
    "androidMemoryAppOpEvents": _meta(
        'App Op Access Log',
        "Each recent use of a protected operation (camera, microphone, location and others) with its time and duration, from Android's timed access log (Android 12+), the source of the Privacy dashboard.",
        "Read from /data/system/appops/discrete/<ms>tl files cached in RAM (binary XML: uid, package, op, attribution "
        "tag, then one entry per access: note time, duration, uid state, op flags, proxy). AOSP keeps them for 24 "
        "hours by default on Android 12 and 7 days on Android 13; a device setting can raise this to at most 30 days "
        "(DiscreteRegistry DEFAULT_ and MAXIMUM_DISCRETE_HISTORY_CUTOFF). Op names as in App Ops (Permission Use)."),
    "androidMemoryRuntimePermissions": _meta(
        'Runtime Permissions',
        'Runtime permissions of each app (camera, microphone, location, contacts, SMS, storage, ...): granted or denied, and who decided (user, one-time, device policy, system, role, granted by default, auto-revoked because the app was unused).',
        "Read from runtime-permissions.xml cached in RAM: /data/system/users/<user>/ (Android 10 and older) or "
        "/data/misc_de/<user>/apexdata/com.android.permission/ (Android 11+). Flags are PackageManager "
        "FLAG_PERMISSION_* bits (stored in hex). AOSP runtime permissions an app requested are listed when the file holding them was in RAM; other "
        "permissions only when a flag is set. Decided By is read from the flags: 'user' = the user answered the prompt "
        "or changed it in Settings."),
    "androidMemoryBluetooth": _meta(
        'Bluetooth Devices',
        "The phone's Bluetooth adapter (name, address) and the devices it knows: name, address, type, device class, paired, time stamp, services.",
        "Read from /data/misc/bluedroid/bt_config.conf and its backup bt_config.bak cached in RAM (text, one section "
        "per device address). Paired = the section holds a link key; keys are not shown. Time Stamp is the stored "
        "Timestamp value, read as Unix seconds. In Files says which of the two files held the device: a device only in "
        "bt_config.bak is not in the newer file. For a device in both files, the values shown are those of "
        "bt_config.conf."),
    "androidMemoryAndroidSettings": _meta(
        'Android Settings',
        "Android system settings (global, system, secure and others): value, the app that last set it and the default value. Note names notable settings such as device name, accessibility services, default SMS app, USB debugging, location mode and screen lock message.",
        "Read from /data/system/users/<user>/settings_<namespace>.xml cached in RAM (text XML, or binary XML on "
        "Android 12+). Set By Package is the app that last wrote the value. Changed From Default = the value differs "
        "from the default stored with it. Within one settings file, a higher Id was assigned later: Android gives a "
        "setting the next id when its value, default or package changes, not when an unchanged value is written again "
        "(AOSP SettingsState mNextId, Android 13 source); ids of different files are not comparable. Value As Time is "
        "a reading of numeric values that fall in a plausible date range, not proof that the value is a time."),
    "androidMemoryScheduledJobs": _meta(
        'Scheduled Jobs',
        'Background jobs apps have scheduled with Android JobScheduler: app, service, how often, constraints (network, charging, idle), and the last successful and failed run.',
        "Read from /data/system/job/jobs.xml cached in RAM (persisted jobs only). Source Package is the app the job runs for when another app scheduled it. Extras are the values the app stored with the job."),
    "androidMemoryDeviceAdmins": _meta(
        'Device Admins & Owners',
        'Device admin apps and the policies they use (wipe data, reset password, force lock, disable camera ...), device-wide policy settings, and the device or profile owner (management apps).',
        "Read from /data/system/device_policies.xml and /data/system/device_owner_2.xml cached in RAM. Policies decodes the admin's policy flags (DeviceAdminInfo USES_POLICY_* bits)."),
    "androidMemoryWifiConfig": _meta(
        'Wi-Fi Networks (Config Store)',
        'Saved Wi-Fi networks with their security and password, the app that added or last changed each, whether it ever connected and its status; the phone\'s hotspot name and password; Passpoint providers.',
        "Read from WifiConfigStore.xml and WifiConfigStoreSoftAp.xml cached in RAM (/data/misc/wifi/ on Android 10 and "
        "older, /data/misc/apexdata/com.android.wifi/ and /data/misc_ce/<user>/apexdata/com.android.wifi/ on Android "
        "11+). Security is the allowed key management. For networks saved in Samsung's own database see Wi-Fi Networks."),
    "androidMemorySimInfo": _meta(
        'SIM Cards',
        'SIM cards the phone has used: ICCID, slot, name, phone number, IMSI, carrier (MCC/MNC), country, eSIM.',
        "Telephony provider database (/data/user_de/<user>/com.android.providers.telephony/databases/telephony.db, "
        "table siminfo). Slot is the stored sim_id; -1 is SubscriptionManager.INVALID_SIM_SLOT_INDEX (no slot assigned "
        "when the row was written). Read from the database rebuilt from RAM, carved from its SQLite pages or found by "
        "its table layout. Source says which; Copies is the number of places in the dump the row was found; Other "
        "Offsets lists those places other than Offset."),
    "androidMemoryDownloadManager": _meta(
        'Download Manager',
        'Files downloaded through Android DownloadManager (by browsers and apps): URL, where saved, title, type, size, status, last modified, the app that asked for it.',
        "Download provider database (com.android.providers.downloads downloads.db, table downloads). Status is "
        "DownloadManager's status code; Requested By is the app that asked for the download (notificationpackage). "
        "Deleted = removed from the downloads list. Read from the database rebuilt from RAM, carved from its SQLite "
        "pages or found by its table layout. Source says which; Copies is the number of places in the dump the row was "
        "found; Other Offsets lists those places other than Offset."),
    "androidMemoryLockSettings": _meta(
        'Lock Settings',
        'Lock screen settings: lock type (none, pattern, PIN, password), lock screen turned off, trust agents (Smart Lock), lockout. The PIN or password itself is not stored here.',
        "Lock settings database (/data/system/locksettings.db, table locksettings: name, user, value). Meaning "
        "explains known names; the lock type value is DevicePolicyManager's password quality. Android also stores the "
        "credential type with the synthetic password (/data/system_de/<user>/spblob/<handle>.pwd, not read here), and "
        "for those credentials that file decides the lock type; the stored quality is used only to tell PIN from "
        "password (AOSP LockSettingsService.getCredentialTypeInternal, Android 13 source). Read from the database "
        "rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; Copies is the "
        "number of places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryGmailThreads": _meta(
        'Gmail Threads',
        'Gmail conversations kept on the phone: time of the latest message, subject, senders, snippet, labels (inbox, sent, spam, trash, unread, categories) and message ids.',
        "Gmail database (com.google.android.gm databases/bigTopDataDB.<n>, table items). Each thread's summary "
        "(item_summary_proto) is decoded without its .proto definition: thread subject, snippet and time; per message "
        "the sender, labels and Message-ID header. Labels starting with ^ that are not known are left out. Only "
        "threads whose row was in RAM are listed. Read from the database rebuilt from RAM, carved from its SQLite "
        "pages or found by its table layout. Source says which; Copies is the number of places in the dump the row was "
        "found; Other Offsets lists those places other than Offset."),
    "androidMemoryGmailAttachments": _meta(
        'Gmail Attachments',
        'Attachments of Gmail messages: file name, download URL, when the message synced, and the message and thread subject when their rows are in RAM.',
        "Gmail database (bigTopDataDB.<n>, table item_message_attachments, linked through item_messages to items in "
        "the same database file). Read from the database rebuilt from RAM, carved from its SQLite pages or found by "
        "its table layout. Source says which; Copies is the number of places in the dump the row was found; Other "
        "Offsets lists those places other than Offset."),
    "androidMemoryBrowserAutofill": _meta(
        'Browser Autofill (Chromium)',
        'Values typed into web forms that a Chromium browser saved for autofill: field name, value, times used, first and last use.',
        "Chromium Web Data database (Chrome, Samsung Internet, app web views; table autofill). Times are Unix seconds. "
        "Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source "
        "says which; Copies is the number of places in the dump the row was found; Other Offsets lists those places "
        "other than Offset. Not yet tested on real data: none of the three test dumps held rows for it."),
    "androidMemoryBrowserAutofillProfiles": _meta(
        'Browser Autofill Addresses (Chromium)',
        'Addresses saved in a Chromium browser for autofill: name, e-mail, phone, company, street, city, state, zip, country, times used.',
        "Chromium Web Data database (tables autofill_profiles, with autofill_profile_names, _emails and _phones joined "
        "on guid in the same file). Card numbers are not read. Read from the database rebuilt from RAM, carved from "
        "its SQLite pages or found by its table layout. Source says which; Copies is the number of places in the dump "
        "the row was found; Other Offsets lists those places other than Offset. Not yet tested on real data: none of "
        "the three test dumps held rows for it."),
    "androidMemoryMms": _meta(
        'MMS Messages',
        'MMS (picture and group) messages: time, received or sent, from and to, subject, content type, size, read, thread, SIM.',
        "Telephony provider database (mmssms.db, table pdu, with addr for From and To: address types 137 from, 151 to, "
        "130 cc, 129 bcc, joined by message id in the same file). Times are Unix seconds. The text and pictures are in "
        "the part table and app_parts files, not read here. Read from the database rebuilt from RAM, carved from its "
        "SQLite pages or found by its table layout. Source says which; Copies is the number of places in the dump the "
        "row was found; Other Offsets lists those places other than Offset."),
    "androidMemorySamsungMessages": _meta(
        'Samsung Messages',
        "Messages listed by Samsung Messages: time, received or sent, SMS or MMS, address, text, read, whether the message is in the app's recycle bin and since when, conversation.",
        "Samsung Messages database (com.samsung.android.messaging message_content.db, table messages). Direction and "
        "Kind codes were matched against mmssms.db on a test device (box 100 received, 102 sent; type 10 SMS, 12 MMS); "
        "other codes are shown as numbers. Text comes from the SMS row named in Stored As (content://sms/<id>) when "
        "that row is in RAM, otherwise from Samsung's own parts table in the same database (text parts, joined by "
        "message id). A text part whose message row was not recovered is listed on its own, with Stored As saying so "
        "and no time. Conversation is the conversation's name or last snippet. Read from the database rebuilt from "
        "RAM, carved from its SQLite pages or found by its table layout. Source says which; Copies is the number of "
        "places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryPrivacyDashboard": _meta(
        'Samsung Privacy Dashboard',
        'Each time an app used a permission (location, camera, microphone, contacts, call log, phone, nearby devices ...), as recorded for Samsung Privacy dashboard: time, app, permission group, operation, background or not, through which app.',
        "Samsung Privacy dashboard database (com.samsung.android.privacydashboard permission_db, table "
        "permissionAccessInformations). Op names are AppOpsManager op codes as in App Ops. Rows carved by table layout "
        "can be older accesses no longer in the table. Read from the database rebuilt from RAM, carved from its SQLite "
        "pages or found by its table layout. Source says which; Copies is the number of places in the dump the row was "
        "found; Other Offsets lists those places other than Offset."),
    "androidMemoryPlayStoreApps": _meta(
        'Play Store Apps',
        'Apps the Google Play Store installed or updated: title, package, Google account, first download, install request, last update, install reason, the app that requested it, referrer.',
        "Play Store database (com.android.vending localappstate.db, table appstate). Install reason is the Play "
        "Store's own label, shown as stored (for example restore_vpa, early_update, unknown). Read from the database "
        "rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; Copies is the "
        "number of places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryGooglePhotosLocal": _meta(
        'Google Photos - Media on Device',
        'Photos and videos on the phone as Google Photos knows them: taken time and time zone, file path and folder, type, size, dimensions, location, the app that saved it, whether it is in the camera folder, hidden, favourite, trashed, and when it was first backed up.',
        "Google Photos database (com.google.android.apps.photos gphotos0.db, table local_media). Saved By is the app "
        "that created the file (owner_package_name). Read from the database rebuilt from RAM, carved from its SQLite "
        "pages or found by its table layout. Source says which; Copies is the number of places in the dump the row was "
        "found; Other Offsets lists those places other than Offset."),
    "androidMemoryGooglePhotosRemote": _meta(
        'Google Photos - Media in Cloud',
        'Photos and videos in the Google Photos account, including ones no longer on the phone: taken time, file name, type, size, dimensions, location (and location Google inferred), caption, number of faces, the app that saved it, upload time, shared, archived, trashed, and the media key and URL.',
        "Google Photos database (com.google.android.apps.photos gphotos0.db, table remote_media). Read from the "
        "database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; "
        "Copies is the number of places in the dump the row was found; Other Offsets lists those places other than "
        "Offset."),
    "androidMemoryKeystoreKeys": _meta(
        'Android Keystore Keys',
        'Cryptographic keys apps and the system created in the Android Keystore: alias, owner (app UID and user, or a system namespace), creation time, algorithm, key size, purposes, whether using the key needs the lock screen or biometrics, and origin. The key material itself is not in this table and is not shown.',
        "Keystore 2 database (/data/misc/keystore/persistent.sqlite, Android 12 and later: tables keyentry, "
        "keyparameter, keymetadata). Properties are KeyMint tags (Algorithm, Key Size, Purpose, User Secure ID / No "
        "Auth Required, Auth Timeout, Unlocked Device Required, Origin). Two dates are shown, both read as Unix ms: "
        "Keystore Date is the keymetadata entry with tag 0 of the key, and KeyMint Creation Tag is the key's own "
        "CREATION_DATETIME tag. They can differ (on one test phone two keys carry a KeyMint tag in 2089-2090 and a "
        "Keystore date in 2024); which tag 0 holds was not confirmed in AOSP source for this guide. App UID is the "
        "app's number within the user (match it to the package with the Installed Apps artifacts). On the test phones, "
        "many aliases name the app or feature (for example Samsung Pass, Google Pay, Find My Mobile). Read from the "
        "database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; "
        "Copies is the number of places in the dump the row was found; Other Offsets lists those places other than "
        "Offset."),
    "androidMemoryPlayProtect": _meta(
        'Play Protect Scanned Apps',
        'APKs Google Play Protect checked, by SHA-256, with the time of the check.',
        "Play Store database (com.android.vending verify_apps.db, table package_verdict_cache), for each user whose database was found. Each "
        "row is one APK; App is filled where Google Play services' app digests (App APK Digests) hold the same "
        "SHA-256, otherwise compare it with the APKs of installed or downloaded apps. Other Fields lists the record's "
        "remaining protobuf fields as stored; their meaning is not documented, so they are not named. On the phones "
        "tested nearly every record has the same values (8=2). Read from the database rebuilt from RAM, carved from "
        "its SQLite pages or found by its table layout. Source says which; Copies is the number of places in the dump "
        "the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryPlayStoreLibrary": _meta(
        'Play Store Library',
        "Apps and items in the Google account's Play Store library (acquired by the account, on any device): account, item, type, purchase time, subscription.",
        "Play Store database (com.android.vending library.db, table ownership). Doc Type 1 = app; other values are "
        "shown as numbers. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table "
        "layout. Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemoryPlayStoreInstallRequests": _meta(
        'Play Store Install Requests',
        'Install and update requests queued in the Google Play Store: package, reason (auto_update, bulk_update, restore ...), state.',
        "Play Store database (com.android.vending install_queue.db, table install_requests). State is the Play Store's "
        "own state number. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table "
        "layout. Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemoryBluetoothBonded": _meta(
        'Bluetooth Paired Devices (Samsung)',
        'Bluetooth devices the phone bonded with, from the Samsung Bluetooth database: address, name, device class, bond state, time stamps, services.',
        "Samsung Bluetooth database (/data/user_de/<user>/com.android.bluetooth/databases/bonddevice.db, table "
        "bonddevice). Device Class decodes the major class of the Bluetooth class of device. Time Stamp and Date are "
        "as stored by the Bluetooth app (milliseconds). For bt_config.conf see Bluetooth Devices. Read from the "
        "database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; "
        "Copies is the number of places in the dump the row was found; Other Offsets lists those places other than "
        "Offset."),
    "androidMemoryCarKey": _meta(
        'Samsung Digital Car Key Log',
        'Log of the Samsung digital car key: commands sent to and from the secure element and service events, with '
        'times.',
        "Samsung car key database (com.samsung.android.carkey ccc_database, table secommand_history). Messages are "
        "stored as the app writes them (CMD EXEC / RESP / RECV with the command, SYS EVENT ...). Read from the "
        "database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; "
        "Copies is the number of places in the dump the row was found; Other Offsets lists those places other than "
        "Offset."),
    "androidMemoryBrowserMemorySearches": _meta(
        'Browser Memory Searches',
        'Web searches held in the memory of browser apps at the time of capture, for each user found (including Secure Folder and work profiles), with whether each is also in that browser\'s history read from RAM. A search in memory but not in that history may have been made in a private / incognito tab or deleted from history, but other causes are possible (for example its history row was not in RAM, or the page never finished loading), so a no alone does not show either. Includes text typed into the search box one letter at a time.',
        "Read from each browser process's own memory (anonymous memory, through the process's page tables), including the browser's sandboxed processes; the browsers are the apps listed in browser_memory.BROWSERS (Chrome, Brave, Edge, Samsung Internet, Firefox, Opera, DuckDuckGo and others). Search terms are decoded from search URLs (Google, Bing, Brave Search, DuckDuckGo, Yahoo, Ecosia, Yandex, Baidu, Startpage, Qwant, and site searches on YouTube, Amazon, Wikipedia and other sites). Kind is read from the engine's URL parameters: 'search run' (Google oq=, the typed text; Brave Search summary=/conversation=, a results page that was loaded), 'link on a results page' (Google ved=/sa=: offered, not necessarily opened), 'search box entry or suggestion' (an entry of the search box list: typed text or a suggestion offered), 'suggestion request (typed text)'. Longer Query Starting With This: the longest query of the same browser and user that begins with this one (the text was typed further, or a suggestion was offered). In History: yes/no against the history rows of the same browser and user read from RAM; empty when no history of that browser and user was in RAM, so 'no' is meaningful only when the history was read. Pages of a process that were swapped out (zram) are not read. Memory holds no time for a search: use the history, Activity Events and the process start times for when. Copies is the number of places in the dump it was found."),
    "androidMemoryLogd": _meta(
        "Logcat (logd) Entries", "Log entries held by logd at acquisition: time, priority, tag, "
        "message, PID, TID and UID.",
        "Android 7-10 entries are read through logd's own page tables; Android 11+ entries are read "
        "from logd's chunk format, chained by sequence number. Compressed chunks are not read. An entry is kept only when "
        "its UID belongs to an Android user (UID / 100000) with a process in the dump, so entries of a user whose "
        "processes had all ended are not listed. PID Check "
        "and Process Now compare the entry's PID with the kernel process list. Status is ok when the message "
        "was read; otherwise it says why not (a binary event, decoded in the event artifacts; a message whose "
        "page was not in the dump; a logd notice that entries were dropped). Copies is the number of places in the dump it was found."),
    "androidMemoryCallLog": _meta(
        "Call Log", "Call log rows read from the call log database rebuilt from RAM, carved from its SQLite pages or found by its "
        "table layout.",
        "Carved rows are named with table definitions found in the same dump. Copies is the number of places in the "
        "dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemorySms": _meta(
        "SMS", "SMS rows read from the telephony database rebuilt from RAM, carved from its SQLite pages or found by its "
        "table layout.",
        "Same carving method as Call Log. Direction is the stored type mapped as in the Android Telephony provider (1 "
        "received, 2 sent, 3 draft, 4 outbox, 5 failed, 6 queued). Copies is the number of places in the dump the row "
        "was found; Other Offsets lists those places other than Offset."),
    "androidMemorySamsungMessageLog": _meta(
        "Samsung Message Log", "Rows of Samsung's message log (logs table with message content), read from the database rebuilt from RAM, "
        "carved from its SQLite pages or found by its table layout.",
        "The table keeps the first characters of each message; rows can remain after the message itself was deleted "
        "from the SMS store. Copies is the number of places in the dump the row was found; Other Offsets lists those "
        "places other than Offset."),
    "androidMemoryContacts": _meta(
        "Contacts", "Contact data rows (phone, email, name and other kinds) joined to contact names.",
        "Kind is the mimetype from the mimetypes rows of the same database (each database numbers its mimetypes "
        "itself); a kind shown as a number had no matching mimetype row in memory, or the copies found disagree. "
        "Device Owner is yes for the phone owner's own profile card (\"Me\"), recognised by its contact id (Android "
        "gives profile contacts ids from 9223372034707292160 up) or by coming from profile.db (Samsung: "
        "profile_sa.db); the same rows are listed on their own in Device Owner Profile. Copies is the number of places "
        "in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryWhatsAppMessages": _meta(
        "WhatsApp Messages", "WhatsApp message rows read from msgstore.db rebuilt from RAM, carved from its SQLite pages or found by its "
        "table layout, with the chat JID and group subject where the chat rows were also in memory.",
        "Both the legacy messages table and the 2022+ message table are read. Chat JID and Subject are filled only "
        "when the linked chat and jid rows were resident, in the same database (or loose pages), and all agree. Copies "
        "is the number of places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryWhatsAppChats": _meta(
        "WhatsApp Chats", "WhatsApp chat rows with their JID and subject.",
        "Joined to jid rows of the same database (or of loose pages), filled only when they all agree. Copies is the "
        "number of places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryViberMessages": _meta(
        "Viber Messages", "Viber message rows with the sender resolved through the participants rows.",
        "Sender is filled only when the participant rows were resident, in the same database (or loose pages), and all "
        "agree. Copies is the number of places in the dump the row was found; Other Offsets lists those places other "
        "than Offset."),
    "androidMemoryMediaStore": _meta(
        "MediaStore Files", "MediaStore files rows (path, MIME type, size, dates, location), read from the media database rebuilt from "
        "RAM, carved from its SQLite pages or found by its table layout.",
        "These are index rows of the media provider, not the media themselves. Copies is the number of places in the "
        "dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryAccounts": _meta(
        'Accounts', 'Accounts registered with the Android account manager.',
        'From accounts_ce.db and accounts_de.db. The stored password or token column is not shown. Source says whether '
        'a row was read from a database file rebuilt from memory or carved from a loose SQLite page; Copies is the '
        'number of places in the dump the row was found; Other Offsets lists those places other than Offset.'),
    "androidMemoryAccountAuthTokens": _meta(
        'Account Auth Tokens',
        'Sign-in tokens the Android account manager holds for each account, and which app asked for each one: the account, the app package, the SHA-1 of the app\'s signing certificate, and the token type (for Google, the OAuth scopes, which show what the app could reach: Gmail, Drive, location, YouTube and so on). Only the start and length of each token are shown.',
        "accounts_ce.db (table authtokens, joined to accounts by account id). The token type of a token an app "
        "requested through Google Play services is '<package>:<certificate SHA-1>:<type>'; other token types are shown "
        "whole. A token type starting EXP: holds a Unix time in seconds (Kind 'expiry time', shown in Expires) for the "
        "token type that follows EXP:; a listed EXP: row need not have its token listed. Rows carved from the accounts "
        "database's pages can be earlier states of the table. The token itself is not shown, as in the Accounts "
        "artifact. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table layout. "
        "Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists those "
        "places other than Offset."),
    "androidMemoryTelegramFilePaths": _meta(
        'Telegram Saved Files',
        'Where Telegram saved media it downloaded or sent, with the chat it came from: path, file type, Telegram document id and data centre, chat, message id.',
        "Telegram file_to_path.db (org.telegram.messenger files/file_to_path.db: tables paths and paths_by_dialog_id, "
        "joined by path). Chat is read from the dialog id as the Telegram Android client encodes it "
        "(DialogObject.getPeerDialogId): a user is positive; a group and a channel or supergroup are both negative, so "
        "they cannot be told apart from the id. Message Type is Telegram's number as stored. Read from the database "
        "rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; Copies is the "
        "number of places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryAppBadges": _meta(
        'App Icon Badges',
        'Badge counts Samsung\'s badge provider stored for app icons (unread messages, notifications); a carved row can '
        'be an older copy.',
        "Samsung badge provider (com.sec.android.provider.badge badge.db, table apps). Badge 'dot (no number)' is a "
        "dot without a count (-1); 0 means no badge. Activity is the app screen the badge belongs to. Read from the "
        "database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; "
        "Copies is the number of places in the dump the row was found; Other Offsets lists those places other than "
        "Offset."),
    "androidMemorySamsungWeather": _meta(
        'Samsung Weather Locations',
        'Places the Samsung Weather app and widget showed weather for, with the time of the last update: place, state, country, coordinates when stored, time zone and the weather then.',
        "Samsung Weather (com.sec.android.daemonapp WeatherClock, table TABLE_WEATHER_INFO). Location Key is "
        "COL_WEATHER_KEY as stored. Updated is COL_WEATHER_UPDATE_TIME and Observed is COL_WEATHER_TIME, as stored "
        "(Unix ms). Temperature is shown as stored: the values -1 and 999 appear in this column and their meaning is "
        "not documented. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table "
        "layout. Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemoryFacebookFeed": _meta(
        'Facebook Feed Stories',
        'Stories the Facebook app loaded into the news feed and Reels (fb_shorts) on the phone, when they were '
        'fetched, Facebook\'s seen flag for each, with the photos of each story.',
        "Facebook (com.facebook.katana ssus.<Facebook user id>.android_facebook_newsfeed_db, tables home_stories and "
        "home_stories_media joined by dedup key). Facebook User ID is the signed-in account, from the database file "
        "name. The story text and author are in the cache file named, not in this database. Seen is Facebook's own "
        "seen flag. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table "
        "layout. Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemoryBoostMobileLines": _meta(
        'Boost Mobile Lines',
        'Phone lines of the Boost Mobile account signed in on the phone: phone number, status, plan, activation time, SIM ICCID, IMEI, eSIM, network, ZIP code and device.',
        "Boost Mobile app (com.dish.wireless.boostone infinite-database, table subscriptions). Read from the database "
        "rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; Copies is the "
        "number of places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryBoostMobileOrders": _meta(
        'Boost Mobile Orders',
        "Orders of the Boost Mobile account signed in on the phone: time, total, the card's type and last 4 digits, autopay, billing name, email, phone and address, shipping name and address, and the items.",
        "Boost Mobile app (com.dish.wireless.boostone infinite-database, table orders). Card Type is the app's code, "
        "as stored. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table "
        "layout. Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemorySamsungAppBattery": _meta(
        'Samsung App Battery Use',
        'Per app and measuring period (minutes to hours), from Samsung Device Care: time in the foreground and '
        'background, CPU, audio, camera and GPS time, network packets, and Samsung\'s power value.',
        "Samsung Device Care (com.sec.android.sdhms sec_batterystats): one table per app, named by the app's UID; only "
        "tables read from the database's own structure are used (a carved page could belong to any app). Condition and "
        "State are Samsung's numbers as stored. Times are durations (h:mm:ss); the ms columns are as stored. App Power "
        "is Samsung's app_power value as stored; its unit is not documented. Read from the database rebuilt from RAM, "
        "carved from its SQLite pages or found by its table layout. Source says which; Copies is the number of places "
        "in the dump the row was found; Other Offsets lists those places other than Offset. App is named from the "
        "package names the Samsung database pairs with a UID, else from the apps running at capture (their process "
        "command lines); an app that was not running may have no name (match the UID with Installed Apps or another "
        "extraction). User = UID / 100000 (Android's UID range per user, AOSP UserHandle.PER_USER_RANGE)."),
    "androidMemorySamsungAppDaily": _meta(
        'Samsung App Daily Usage',
        'Per app and day, from Samsung Device Care: screen time, foreground and background time, CPU, audio and GPS time, and Samsung\'s Wi-Fi data, mobile data and power values.',
        "Samsung Device Care (com.sec.android.sdhms sec_batterystats_ext): one table per day, named by the day's start "
        "time; one row per app UID. Each value is the sum over Samsung's split by app state and screen state (fg_on_, "
        "fg_off_, fg_un_, bg_on_ ...). Wi-Fi Data, Mobile Data and Power are the sums of Samsung's columns ending "
        "_wifi_data, _mobile_data and _on_power, as stored; their units are not documented. Day Start is the start of "
        "Samsung's measuring day, not midnight. Read from the database rebuilt from RAM, carved from its SQLite pages "
        "or found by its table layout. Source says which; Copies is the number of places in the dump the row was "
        "found; Other Offsets lists those places other than Offset. App is named from the package names the Samsung "
        "database pairs with a UID, else from the apps running at capture (their process command lines); an app that "
        "was not running may have no name (match the UID with Installed Apps or another extraction). User = UID / "
        "100000 (Android's UID range per user, AOSP UserHandle.PER_USER_RANGE)."),
    "androidMemorySamsungScreenPeriods": _meta(
        'Samsung Screen On-Off Periods',
        'Periods (and days) with the time the screen was on and off and the battery change Samsung stored, from Samsung Device Care.',
        "Samsung Device Care (com.sec.android.sdhms sec_batterystats, table all: short periods; sec_batterystats_ext, "
        "table BATTERYSTATS: days). Battery Delta is Samsung's batterydelta / battery_delta value as stored; its unit "
        "is not documented. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its "
        "table layout. Source says which; Copies is the number of places in the dump the row was found; Other Offsets "
        "lists those places other than Offset."),
    "androidMemorySamsungProcessCPU": _meta(
        'Samsung Process CPU Log',
        'CPU time of the busiest processes in each period Samsung logged (usually one minute, sometimes three or five), with process name, UID, user and PID: which apps and processes were running at what time.',
        "Samsung Device Care thermal log (com.sec.android.sdhms thermal_log, table CPUSTAT). Start and End are the "
        "period as stored. CPU (ms) is the process's CPU time in that period; All Processes is the total of the "
        "period. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table layout. "
        "Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists those "
        "places other than Offset."),
    "androidMemorySamsungDeviceCareEvents": _meta(
        'Samsung Overheating and Battery Anomalies',
        'Overheating periods with the apps Samsung recorded for them (and their share), and battery anomalies Samsung '
        'detected with the app.',
        "Samsung Device Care (thermal_log table OVERHEAT; sec_batterystats_ext table ANOMALY). Type is Samsung's "
        "number as stored. App for overheating lists process (share %) as Samsung recorded them. Read from the "
        "database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; "
        "Copies is the number of places in the dump the row was found; Other Offsets lists those places other than "
        "Offset."),
    "androidMemoryWhatsAppLinkPreviews": _meta(
        'WhatsApp Link Previews',
        'Links sent or received in WhatsApp with the preview WhatsApp showed: URL, page title and description, with the message, chat, direction and time.',
        "WhatsApp msgstore.db (table message_text, joined to message by message row id, and to chat). Read from the "
        "database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; "
        "Copies is the number of places in the dump the row was found; Other Offsets lists those places other than "
        "Offset."),
    "androidMemoryWhatsAppEdits": _meta(
        'WhatsApp Edited Messages',
        'Messages that were edited after sending: when, in which chat, by whom (direction), and the text as it is now.',
        "WhatsApp msgstore.db (table message_edit_info, joined to message). Original Key ID is the id of the message "
        "as first sent. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table "
        "layout. Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemoryWhatsAppChannelMessages": _meta(
        'WhatsApp Channel Messages',
        'Posts of WhatsApp channels (newsletters) stored on the phone: channel, time, text, views, comments and '
        'forwards.',
        "WhatsApp msgstore.db (table newsletter_message, joined to message and chat). Read from the database rebuilt "
        "from RAM, carved from its SQLite pages or found by its table layout. Source says which; Copies is the number "
        "of places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemorySavedPasswordSites": _meta(
        'Google Password Manager Sites',
        'Websites and apps with a password saved in Google Password Manager, and the user name; the password itself is not in this table and is not shown.',
        "Google Play services (com.google.android.gms chromesync.data_store, table password_index), for each user whose database was found. "
        "App sign-ins are stored as android://<certificate hash>@<package>/; several rows for one site are several "
        "saved entries. Google Account ID is the account's numeric id. Read from the database rebuilt from RAM, carved "
        "from its SQLite pages or found by its table layout. Source says which; Copies is the number of places in the "
        "dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryGmailLabelCounts": _meta(
        'Gmail Label Counts',
        'Unread and total conversations per Gmail label and category (Inbox, Important, Updates, Promotions, user labels ...).',
        "Gmail (com.google.android.gm bigTopDataDB.<account hash>, table label_counts). Known system label ids are "
        "named (^i Inbox, ^iim Important, ^f Sent, ^smartlabel_notification Updates ...); others are shown as stored. "
        "Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source "
        "says which; Copies is the number of places in the dump the row was found; Other Offsets lists those places "
        "other than Offset."),
    "androidMemoryAppDigests": _meta(
        'App APK Digests',
        'Installed apps with version and the SHA-256 of their APK, as Google Play services recorded them; the same hashes are matched in Play Protect Scanned Apps.',
        "Google Play services (com.google.android.gms gass.db, table app_info). One row per APK version recorded; a "
        "package can have several rows, told apart by Version Code. Read from the database rebuilt from RAM, carved "
        "from its SQLite pages or found by its table layout. Source says which; Copies is the number of places in the "
        "dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemorySnapchatCache": _meta(
        'Snapchat Cached Media',
        'Media Snapchat stored in its own cache, by category (the cache folder name, for example story_snap, snap_first_frame, bitmoji_avatar, chat_wallpaper_media): when each entry was last updated and last read, its size, and its cache key.',
        "Snapchat (com.snapchat.android databases/journal.db: table journal_entry, with the category from table "
        "journal, joined by journal id). Category is the name of the cache folder (files/file_manager/<category>); the "
        "cached file is named after the key. Last Updated and Last Read are the entry's last_update_time and "
        "last_read_time as stored. The media itself is not in this database: look for the key in Carved Media or a "
        "file system extraction. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its "
        "table layout. Source says which; Copies is the number of places in the dump the row was found; Other Offsets "
        "lists those places other than Offset."),
    "androidMemoryGoogleMessages": _meta(
        'Google Messages',
        'Messages in Google Messages: time received and sent, sent or received, SMS or MMS, the number, the conversation, the text and attachments, read and seen.',
        "Google Messages (com.google.android.apps.messaging databases/bugle_db: table messages, with the text and "
        "attachments from table parts joined by message id, and the conversation name and number from table "
        "conversations). Direction: a message whose sender is the phone's own participant (sender_id equals self_id) "
        "was sent, any other was received. Kind comes from Stored As (content://sms or content://mms); Status and "
        "Protocol are shown as stored. Number is the message's send destination as stored. A text part whose message "
        "row was not recovered is listed on its own, with Stored As saying so. Read from the database rebuilt from "
        "RAM, carved from its SQLite pages or found by its table layout. Source says which; Copies is the number of "
        "places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryGoogleMessagesConversations": _meta(
        'Google Messages Conversations',
        'Conversations in Google Messages: name, number, the last message snippet and its time, when the conversation was last read, number of participants, archived.',
        "Google Messages (com.google.android.apps.messaging databases/bugle_db, table conversations). The snippet is "
        "the text of the conversation's latest message, so it can hold text whose message row is not in RAM. Archived "
        "is shown as stored (0 = not archived). Read from the database rebuilt from RAM, carved from its SQLite pages "
        "or found by its table layout. Source says which; Copies is the number of places in the dump the row was "
        "found; Other Offsets lists those places other than Offset."),
    "androidMemorySamsungAppUsageLog": _meta(
        'Samsung App Usage Log',
        "App events (each app's event 1 is followed by its event 2) logged by Samsung's device-data service, with the phone's state at that moment: battery, screen, Wi-Fi, mobile data, airplane mode, ringer, and the three apps used before.",
        "Samsung Smart Insights device data (com.samsung.android.app.si files/databases/DeviceData.db or "
        "DeviceData_core.db, table CUPADataTable). Time is as stored: the database keeps it as text with no time zone, "
        "so it is not converted (text in an unexpected form is shown unchanged). Event is shown as stored (1 or 2); "
        "their meaning is not documented. In the rows seen, each app's 1 is followed by its 2. The previous apps are "
        "named from the app table of the same database (AppInfoTable, by app id). Ringer uses Android's ringer modes "
        "(0 silent, 1 vibrate, 2 normal: AudioManager.RINGER_MODE_*); Charging Type and Activity are shown as stored. "
        "Latitude and longitude are shown as stored; the value -312 appears and its meaning is not documented. Read "
        "from the database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says "
        "which; Copies is the number of places in the dump the row was found; Other Offsets lists those places other "
        "than Offset."),
    "androidMemorySamsungGalleryStories": _meta(
        'Samsung Gallery Stories',
        'Stories (albums) in Samsung Gallery: title, the time span of the photos and videos, how many there are, whether the user made it or the Gallery did, shared, and when it was made.',
        "Samsung Gallery media database (com.samsung.cmh databases/cmh.db, table story). Start and End are the times "
        "of the first and last photo or video in the story. Latitude and longitude are as stored (0 = none). Type is "
        "shown as stored. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table "
        "layout. Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemorySamsungGalleryTags": _meta(
        'Samsung Gallery Tags',
        "What Samsung Gallery recognised in the user's pictures: scene and sub-scene tags (for example documents, electronics).",
        "Samsung Gallery media database (com.samsung.cmh databases/cmh.db, table tags). The tags say what the Gallery "
        "found in at least one picture; which pictures carry each tag is in another table that was not recovered. Only "
        "rows known to come from cmh.db are listed, because many apps have a table named tags. Source says where the "
        "row was read; Copies is the number of places in the dump the row was found; Other Offsets lists those places "
        "other than Offset."),
    "androidMemoryGoogleContactIndex": _meta(
        'Google Contact Index',
        "Google Play services' search index of the contacts: name, phone numbers and email addresses with their labels, nickname, organisation, address, note, times contacted, starred.",
        "Google Play services (com.google.android.gms databases/icing_contacts.db: table contacts, with each phone and "
        "email and its label from tables phones and emails, joined by contact id). It is a copy of the phone's "
        "contacts made for search, so it can hold contacts that are no longer, or not in RAM, in the contacts "
        "database. Read from the database rebuilt from RAM, carved from its SQLite pages or found by its table layout. "
        "Source says which; Copies is the number of places in the dump the row was found; Other Offsets lists those "
        "places other than Offset."),
    "androidMemorySamsungRoutines": _meta(
        'Samsung Modes and Routines',
        'Modes and routines set up in Samsung Modes and Routines: name, whether it was running, what starts it and what it does.',
        "Samsung Modes and Routines (com.samsung.android.app.routines databases/routine.db: table routine, with its "
        "conditions and actions from tables condition_instance and action_instance, joined by routine id). Conditions "
        "and actions are Samsung's own tags (for example manual_execute, LifeStyle/DND for Do Not Disturb); 'not' "
        "marks a negative condition or action. Only rows known to come from routine.db are listed. Source says where "
        "the row was read; Copies is the number of places in the dump the row was found; Other Offsets lists those "
        "places other than Offset."),
    "androidMemoryAppSearchIndex": _meta(
        'Google On-Device Search Index',
        "Content apps handed to Google's on-device search index: for example messages, emails, contacts and music, with their title or subject, text, sender, recipient, conversation, phone numbers and email addresses, and when each was indexed.",
        "Google Play services search index (com.google.android.gms files/AppDataSearch/<index>/cur/ds.docs), read from "
        "its pages cached in RAM. Each document is a protobuf header (the item's URI and the time it was indexed) "
        "followed by a zlib-compressed schema.org Thing (Message, EmailMessage, Person, MusicRecording ...) whose "
        "named properties fill the columns: Name (for an email, its subject), Text, Sender, Recipient (people's names "
        "and addresses), Conversation (isPartOf), Phone, Email and Keywords. Every other property is in Other "
        "Properties. App is the authority of the item's URI (for example com.google.android.apps.messaging; gmail-ofls "
        "is Gmail). For Gmail, Keywords are Gmail's own label codes. Indexed is the time stored with the index entry. "
        "Sender 'participant N' is the app's own participant number. Documents whose pages are not in RAM cannot be "
        "read. Identical documents are listed once; Copies is the number of places in the dump they were found."),
    "androidMemoryCalendarEvents": _meta(
        'Calendar Events',
        'Events in the phone calendar: start and end, title, location (address and coordinates) and description.',
        "Android calendar (com.android.providers.calendar databases/calendar.db, table Events). Latitude and longitude "
        "are stored by Samsung's calendar in millionths of a degree and shown in degrees; 0 means none. Read from the "
        "database rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; "
        "Copies is the number of places in the dump the row was found; Other Offsets lists those places other than "
        "Offset."),
    "androidMemoryAllLocations": _meta(
        'Locations',
        'Locations (latitude and longitude) found by the other Android Memory artifacts, in one list sorted by time, each with what it is and which artifact it came from.',
        "Built from the artifacts that hold coordinates: MediaStore Files and Google Photos (photo and video GPS, and Google's inferred locations), Wi-Fi Locations, Samsung Weather Locations, Samsung App Usage Log, Samsung Gallery Stories, Evernote notes and attachments, and Calendar Events. Nothing is read here that those artifacts do not show; see each for how its rows were read. A location of 0,0 or -1 is left out. Time is the time of the item the location belongs to (for a photo, when it was taken; for a calendar event, its start); the Samsung App Usage Log keeps its time with no time zone, so that time is given in Description instead. Source, Copies and Other Offsets are those of the row the location came from."),
    "androidMemoryLauncherShortcuts": _meta(
        'Home Screen Apps and Shortcuts',
        'Apps and shortcuts placed by the launcher: name, app, its container (home screen, dock, a folder, or as stored), and the screen and position.',
        "Launcher database (for example com.sec.android.app.launcher databases/launcher.db, table favorites). App is "
        "the package named in the item's intent. Placement decodes the container: -100 home screen, -101 dock (AOSP "
        "Launcher3 LauncherSettings CONTAINER_DESKTOP, CONTAINER_HOTSEAT), a positive number is the folder the item is "
        "in (the folder's own row id); -102 is a Samsung value whose meaning is not documented, shown as container "
        "-102. Screen and Cell X / Y are the page and grid position as stored (-1 = none). Read from the database "
        "rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; Copies is the "
        "number of places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryWhatsAppContacts": _meta(
        'WhatsApp Contacts',
        'Contacts and groups known to WhatsApp and WhatsApp Business: WhatsApp ID, phone number, name in the address book, WhatsApp name, about text and when it was set, and whether the number uses WhatsApp.',
        "WhatsApp contacts database (com.whatsapp or com.whatsapp.w4b databases/wa.db, table wa_contacts). A JID "
        "ending @g.us is a group, @broadcast a broadcast list or status. Read from the database rebuilt from RAM, "
        "carved from its SQLite pages or found by its table layout. Source says which, and its path says whether it "
        "was WhatsApp or WhatsApp Business; Copies is the number of places in the dump the row was found; Other "
        "Offsets lists those places other than Offset."),
    "androidMemoryEvernoteNotebooks": _meta(
        'Evernote Notebooks',
        'Evernote notebooks: name, stack, number of notes, deleted.',
        "Evernote database (com.evernote databases/user<id>-...-Evernote.db, table notebooks). Read from the database "
        "rebuilt from RAM, carved from its SQLite pages or found by its table layout. Source says which; Copies is the "
        "number of places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemoryDeviceOwnerProfile": _meta(
        'Device Owner Profile',
        "The phone owner's own contact card (the profile, or \"Me\" card): name, phone numbers, email addresses, nickname, organisation, birthday and other details.",
        "Contacts provider profile database (com.samsung.android.providers.contacts or com.android.providers.contacts "
        "databases/profile.db; Samsung phones may use profile_sa.db), tables raw_contacts and data. A row is the "
        "owner's when its contact id is in the range Android reserves for the profile (from 9223372034707292160 up, "
        "ContactsContract.Profile.MIN_ID) or when it comes from profile.db or profile_sa.db, so it is found even when "
        "the copy kept in RAM was a loose page with no file name. Kind is the mimetype from the profile database's own "
        "mimetypes rows, shown as a number when those rows were not in RAM; Type decodes Android's standard type "
        "numbers for phone, email, address and event (for example 2 = mobile, 3 = birthday), other values are shown as "
        "stored; Custom Label is free text stored with the entry. Source says where the row was read; Copies is the number of "
        "places in the dump the row was found; Other Offsets lists those places other than Offset."),
    "androidMemorySamsungCloudSync": _meta(
        'Samsung Cloud Sync Settings',
        'The kinds of data the phone is set to sync to Samsung Cloud (contacts, calendar, gallery, Samsung Notes, Samsung Pass, Internet ...) and whether automatic sync is on for each.',
        "Samsung Cloud (com.samsung.android.scloud databases/sync_setting.db, table categories). Auto Sync and "
        "Syncable are as stored (1 yes, 0 no); Network is the stored network_option value, shown as stored; its "
        "meaning is not documented. The setting says the data type was set to sync, not that a sync happened. A data "
        "type can appear more than once with different settings when copies of the database's pages in RAM differ; "
        "which copy is newest is not recorded. Only rows known to come from sync_setting.db are listed. Source says "
        "where the row was read; Copies is the number of places in the dump the row was found; Other Offsets lists "
        "those places other than Offset."),
    "androidMemoryWifiNetworks": _meta(
        'Wi-Fi Networks', 'Saved Wi-Fi networks (Samsung WifiConfigStore.db).',
        'One row per network and security type. The network key is split into SSID and security type. Source says '
        'whether a row was read from a database file rebuilt from memory or carved from a loose SQLite page; Copies is '
        'the number of places in the dump the row was found; Other Offsets lists those places other than Offset.'),
    "androidMemoryWifiLocations": _meta(
        'Wi-Fi Locations', 'Locations Samsung recorded for saved Wi-Fi networks (wifigeofence.db).',
        'Time, latitude and longitude are the "major" (main) fix; the latest fix is shown when one is stored. A value '
        'of -1 means none was stored. Source says whether a row was read from a database file rebuilt from memory or '
        'carved from a loose SQLite page; Copies is the number of places in the dump the row was found; Other Offsets '
        'lists those places other than Offset.'),
    "androidMemoryWifiToggleHistory": _meta(
        'Wi-Fi On-Off History', 'Which app last turned Wi-Fi on or off, and how often (WifiHistory.db).',
        'Time is the last time the package changed the Wi-Fi state. Source says whether a row was read from a database '
        'file rebuilt from memory or carved from a loose SQLite page; Copies is the number of places in the dump the '
        'row was found; Other Offsets lists those places other than Offset.'),
    "androidMemoryAppUsageEvents": _meta(
        'App Usage Events (Digital Wellbeing)', 'Usage events kept by Samsung Digital Wellbeing (dwbCommon.db), including device shutdown and startup.',
        'Not the same source as Activity Events (Android Usage Stats), which reads Android\'s own usage statistics '
        'files. Event codes are Android UsageEvents codes, named as in AOSP. Package ID points to a table that may not '
        'be in memory; Class Name names the activity when stored. Source says whether a row was read from a database '
        'file rebuilt from memory or carved from a loose SQLite page; Copies is the number of places in the dump the '
        'row was found; Other Offsets lists those places other than Offset.'),
    "androidMemoryBatteryEvents": _meta(
        'Battery Events', 'Battery events from Samsung device care (sec_batterystats_history).',
        'Event type and value are reported as stored; their meaning is not documented. Source says whether a row was '
        'read from a database file rebuilt from memory or carved from a loose SQLite page; Copies is the number of '
        'places in the dump the row was found; Other Offsets lists those places other than Offset.'),
    "androidMemoryDevicePowerHistory": _meta(
        'Device Power History', 'Periods of screen-on and screen-off time, with Samsung\'s power value (sec_batterystats_history).',
        'Times in milliseconds as stored. All Power is Samsung\'s all_power value as stored; its unit is not '
        'documented. Source says whether a row was read from a database file rebuilt from memory or carved from a '
        'loose SQLite page; Copies is the number of places in the dump the row was found; Other Offsets lists those '
        'places other than Offset.'),
    "androidMemoryRoutinesHistory": _meta(
        'Samsung Routines History', 'Samsung Routines (Modes and Routines) history log.',
        "Entries are the app's own log text. Source says whether a row was read from a database file rebuilt from "
        "memory or carved from a loose SQLite page; Copies is the number of places in the dump the row was found; "
        "Other Offsets lists those places other than Offset."),
    "androidMemoryCalendars": _meta(
        'Calendars', 'Calendars set up on the device (calendar.db).',
        'Source says whether a row was read from a database file rebuilt from memory or carved from a loose SQLite '
        'page; Copies is the number of places in the dump the row was found; Other Offsets lists those places other '
        'than Offset.'),
    "androidMemoryRebuiltFiles": _meta(
        "Rebuilt Files", "Files whose pages were in the kernel page cache (open files, and closed files found through the inode cache), "
        "rebuilt from their pages in RAM and saved under data/rebuilt_from_RAM/files in the output folder, by original "
        "path.",
        "Each file is put back together from the kernel's record of which of its pages were in memory "
        "(the page cache). Pages that were not in RAM are written as zeros: Complete is 1 only when every "
        "page was found. SHA-256 is of the file as saved. Saved As is relative to "
        "data/rebuilt_from_RAM in the output folder."),
    "androidMemoryRebuiltDatabases": _meta(
        "Rebuilt Databases", "A merged copy of the SQLite databases rebuilt from RAM, ready to open in "
        "a SQLite viewer, saved under data/rebuilt_from_RAM/databases in the output folder.",
        "Each copy is the rebuilt database with the committed changes in its -wal file applied, and its "
        "header set to rollback-journal mode so a viewer does not look for a -wal file. Pages not in "
        "RAM are zeros. SQLite Check is SQLite's own quick_check of the copy: 'ok', or the first "
        "problem (usually a page that was not in RAM). The unmerged files are in Rebuilt Files."),
    "androidMemoryCarvedMedia": _meta(
        "Carved Media", "Photos, images and videos carved from the dump by their file structure, with "
        "camera make and model, date taken and GPS location from EXIF where present.",
        "Each file is found by its signature and followed through its own structure (JPEG markers, PNG chunk CRCs, GIF "
        "blocks, WebP and MP4 box sizes) to its end. RAM keeps files in 4 KB pages that are often not next to each "
        "other, so a file larger than a page may be cut short or mixed with other data: Status says what was "
        "confirmed. On the test phones most carved images were app icons and interface graphics; rows with EXIF camera "
        "data are the likeliest to be photos. Files are saved under data/carved_media in the output folder; identical "
        "copies are counted, not repeated. Images at least 96 pixels wide and high are shown in the report. Copies is the number of places in the dump it was found."),
    "androidMemorySamsungNotes": _meta(
        "Samsung Notes", "Samsung Notes rows (sdoc and text_search tables) with title, text, folder, "
        "trash state and times.",
        "Read from the notes database (sdoc.db, table sdoc) rebuilt from RAM, carved from its SQLite pages or by "
        "its table layout (Table: sdoc, folder names from category_tree); and from records found by the note's "
        "file path (SDocData/<ms>.sdocx), decoded as a SQLite record whose filePath column starts at that path, "
        "with column names from the table definitions in the same dump. Several versions of one note can appear, one per saved state "
        "still in memory. In Trash is yes when the folder is trash:/// or a recycle-bin time is set. Copies is the number of places in the dump it was found."),
}


_STAGE = {
    'androidMemoryKeyProperties': 'props',
    'androidMemorySystemProperties': 'props',
    'androidMemoryAmEvents': 'events',
    'androidMemoryProcesses': 'kernel',
    'androidMemoryOpenFiles': 'kernel',
    'androidMemoryProcessChecks': 'kernel',
    'androidMemoryDeviceTimeline': 'kernel',
    'androidMemoryBootShutdown': 'props',
    'androidMemoryNetworkConnections': 'kernel',
    'androidMemoryKernelLog': 'kernel',
    'androidMemoryAppSettings': 'kernel',
    'androidMemoryInstagramTimeInApp': 'sqlite',
    'androidMemoryZelloHistory': 'sqlite',
    'androidMemoryEvernoteNotes': 'sqlite',
    'androidMemoryEvernoteAttachments': 'sqlite',
    'androidMemoryEvernoteMessages': 'sqlite',
    'androidMemoryEvernoteIdentities': 'sqlite',
    'androidMemoryPhotoVaultMedia': 'sqlite',
    'androidMemoryPhotoVaultAlbums': 'sqlite',
    'androidMemoryPhotoVaultImports': 'sqlite',
    'androidMemoryCarvedRecords': ('records', 'sqlite'),
    'androidMemoryRecentAppScreenshots': 'kernel',
    'androidMemoryClipboard': 'kernel',
    'androidMemoryAppSearchIndex': 'kernel',
    'androidMemoryNotificationLog': 'sqlite',
    'androidMemoryInstalledApps': 'kernel',
    'androidMemoryDeviceUsers': 'kernel',
    'androidMemoryAppUsageStats': 'kernel',
    'androidMemoryUsageEvents': 'kernel',
    'androidMemoryGraphicsStats': 'kernel',
    'androidMemoryBrowserHistory': 'sqlite',
    'androidMemoryBrowserVisits': 'sqlite',
    'androidMemoryBrowserSearches': 'sqlite',
    'androidMemoryBrowserDownloads': 'sqlite',
    'androidMemoryBrowserMemorySearches': ('kernel', 'sqlite'),
    'androidMemoryMms': 'sqlite',
    'androidMemorySamsungMessages': 'sqlite',
    'androidMemoryPrivacyDashboard': 'sqlite',
    'androidMemoryPlayStoreApps': 'sqlite',
    'androidMemoryGooglePhotosLocal': 'sqlite',
    'androidMemoryGooglePhotosRemote': 'sqlite',
    'androidMemoryKeystoreKeys': 'sqlite',
    'androidMemoryPlayProtect': 'sqlite',
    'androidMemoryPlayStoreLibrary': 'sqlite',
    'androidMemoryPlayStoreInstallRequests': 'sqlite',
    'androidMemoryBluetoothBonded': 'sqlite',
    'androidMemoryCarKey': 'sqlite',
    'androidMemorySimInfo': 'sqlite',
    'androidMemoryDownloadManager': 'sqlite',
    'androidMemoryLockSettings': 'sqlite',
    'androidMemoryGmailThreads': 'sqlite',
    'androidMemoryGmailAttachments': 'sqlite',
    'androidMemoryBrowserAutofill': 'sqlite',
    'androidMemoryBrowserAutofillProfiles': 'sqlite',
    'androidMemoryBrowserCookies': 'sqlite',
    'androidMemoryJsonFiles': 'kernel',
    'androidMemoryPushMessages': 'kernel',
    'androidMemoryLevelDB': 'kernel',
    'androidMemoryProtobufFiles': 'kernel',
    'androidMemoryCommandLines': 'kernel',
    'androidMemoryLoadedLibraries': 'kernel',
    'androidMemoryProcessMappedFiles': 'kernel',
    'androidMemoryMounts': 'kernel',
    'androidMemoryCachedNames': 'kernel',
    'androidMemoryNotificationHistory': 'kernel',
    'androidMemoryNotificationChannels': 'kernel',
    'androidMemoryNotificationAccess': 'kernel',
    'androidMemoryAppOps': 'kernel',
    'androidMemoryAppOpEvents': 'kernel',
    'androidMemoryRuntimePermissions': 'kernel',
    'androidMemoryBluetooth': 'kernel',
    'androidMemoryAndroidSettings': 'kernel',
    'androidMemoryScheduledJobs': 'kernel',
    'androidMemoryDeviceAdmins': 'kernel',
    'androidMemoryWifiConfig': 'kernel',
    'androidMemoryLogd': 'logd',
    'androidMemoryCallLog': 'sqlite',
    'androidMemorySms': 'sqlite',
    'androidMemorySamsungMessageLog': 'sqlite',
    'androidMemoryContacts': 'sqlite',
    'androidMemoryWhatsAppMessages': 'sqlite',
    'androidMemoryWhatsAppChats': 'sqlite',
    'androidMemoryViberMessages': 'sqlite',
    'androidMemoryMediaStore': 'sqlite',
    'androidMemorySamsungNotes': 'sqlite',
    'androidMemoryRebuiltFiles': 'kernel',
    'androidMemoryCarvedMedia': 'props',
    'androidMemoryRebuiltDatabases': 'kernel',
    'androidMemoryAccounts': 'sqlite',
    'androidMemoryDeviceOwnerProfile': 'sqlite',
    'androidMemorySamsungCloudSync': 'sqlite',
    'androidMemoryLauncherShortcuts': 'sqlite',
    'androidMemoryWhatsAppContacts': 'sqlite',
    'androidMemoryEvernoteNotebooks': 'sqlite',
    'androidMemoryCalendarEvents': 'sqlite',
    'androidMemoryAllLocations': 'sqlite',
    'androidMemoryGoogleMessages': 'sqlite',
    'androidMemoryGoogleMessagesConversations': 'sqlite',
    'androidMemorySamsungAppUsageLog': 'sqlite',
    'androidMemorySamsungGalleryStories': 'sqlite',
    'androidMemorySamsungGalleryTags': 'sqlite',
    'androidMemoryGoogleContactIndex': 'sqlite',
    'androidMemorySamsungRoutines': 'sqlite',
    'androidMemorySnapchatCache': 'sqlite',
    'androidMemorySamsungAppBattery': ('kernel', 'sqlite'),
    'androidMemorySamsungAppDaily': ('kernel', 'sqlite'),
    'androidMemorySamsungScreenPeriods': 'sqlite',
    'androidMemorySamsungProcessCPU': 'sqlite',
    'androidMemorySamsungDeviceCareEvents': 'sqlite',
    'androidMemoryWhatsAppLinkPreviews': 'sqlite',
    'androidMemoryWhatsAppEdits': 'sqlite',
    'androidMemoryWhatsAppChannelMessages': 'sqlite',
    'androidMemorySavedPasswordSites': 'sqlite',
    'androidMemoryGmailLabelCounts': 'sqlite',
    'androidMemoryAppDigests': 'sqlite',
    'androidMemoryAppBadges': 'sqlite',
    'androidMemorySamsungWeather': 'sqlite',
    'androidMemoryFacebookFeed': 'sqlite',
    'androidMemoryBoostMobileLines': 'sqlite',
    'androidMemoryBoostMobileOrders': 'sqlite',
    'androidMemoryAccountAuthTokens': 'sqlite',
    'androidMemoryTelegramFilePaths': 'sqlite',
    'androidMemoryWifiNetworks': 'sqlite',
    'androidMemoryWifiLocations': 'sqlite',
    'androidMemoryWifiToggleHistory': 'sqlite',
    'androidMemoryAppUsageEvents': 'sqlite',
    'androidMemoryBatteryEvents': 'sqlite',
    'androidMemoryDevicePowerHistory': 'sqlite',
    'androidMemoryRoutinesHistory': 'sqlite',
    'androidMemoryCalendars': 'sqlite',
}


def _time(v):
    if not v:
        return ''
    try:
        return datetime.fromisoformat(str(v).replace('Z', '')).replace(tzinfo=timezone.utc)
    except ValueError:
        return v


def _uid_names(dump):
    """UID -> app package from the kernel stage's process tables (for databases that store only a UID)."""
    from scripts.android_memory import artifact_parsers
    if not hasattr(dump, '_uid_names'):
        dump._uid_names = artifact_parsers.uid_names_from_processes(  # pylint: disable=protected-access
            dump.rows('processes', ['uid', 'comm', 'full_name_from_am_proc_start']),
            dump.rows('process_command_lines', ['uid', 'command_line']))
    return dump._uid_names  # pylint: disable=protected-access


def _rows(context, table, cols, times=(), order=None, app_from_uid=False):
    """Rows for one artifact. cols: output columns of the stage table; times: those holding UTC times.
    app_from_uid: fill an empty 'app' column from the 'uid' column with the apps of running processes."""
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    if not files:
        return [], ''
    if len(files) > 1:
        logfunc('Android Memory: %d RAM dumps found; reading %s' % (len(files), files[0]))
    path = files[0]
    func = context.get_artifact_func_name()
    stage = _STAGE[func]
    try:
        dump = android_memory.get(path, *(stage if isinstance(stage, tuple) else (stage,)))
    except (OSError, ValueError) as ex:
        logfunc('Android Memory: could not read %s: %s' % (path, ex))
        return [], path
    from scripts.android_memory import artifact_parsers
    out = []
    names, ia, iu = None, None, None
    if app_from_uid:
        names, ia, iu = _uid_names(dump), cols.index('app') + 1, cols.index('uid') + 1
    for r in dump.rows(table, ['offset_hex'] + cols, order):
        if names is not None and not r[ia]:
            r[ia] = artifact_parsers.app_for_uid(names, r[iu])
        out.append([_time(v) if c in times else v for c, v in zip(['offset_hex'] + cols, r)])
    return out, path


@artifact_processor
def androidMemoryKeyProperties(context):
    rows, src = _rows(context, 'key_properties', ['name', 'value', 'hits', 'source'])
    return ('Offset', 'Property', 'Value', ('Copies', 'number'), 'Source'), rows, src


@artifact_processor
def androidMemorySystemProperties(context):
    rows, src = _rows(context, 'system_properties', ['name', 'value', 'source'], order='name')
    return ('Offset', 'Property', 'Value', 'Source'), rows, src


@artifact_processor
def androidMemoryAmEvents(context):
    cols = ['time_utc', 'event', 'f_user', 'f_pid', 'f_uid', 'f_process', 'f_package', 'f_component',
            'f_reason', 'writer_pid', 'writer_uid', 'values']
    rows, src = _rows(context, 'events', cols, times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'Event', 'User', 'PID', 'UID', 'Process', 'Package',
            'Component', 'Reason', 'Writer PID', 'Writer UID', 'All Values'), rows, src


@artifact_processor
def androidMemoryProcesses(context):
    cols = ['pid', 'ppid', 'uid', 'comm', 'full_name_from_am_proc_start', 'parent_comm', 'start_utc',
            'start_since_boot_s', 'open_fd_count', 'am_proc_start_seen']
    rows, src = _rows(context, 'processes', cols, times=('start_utc',), order='pid')
    return ('Offset', ('PID', 'number'), ('Parent PID', 'number'), ('UID', 'number'), 'Command',
            'Full Name (from am_proc_start)', 'Parent Command', ('Start Time', 'datetime'),
            'Start Since Boot (s)', ('Open Files', 'number'), 'am_proc_start Seen'), rows, src


@artifact_processor
def androidMemoryOpenFiles(context):
    cols = ['pid', 'comm', 'fd', 'path', 'fs_type', 'also_open_in_pids']
    rows, src = _rows(context, 'open_files', cols, order='pid, fd')
    return ('Offset', ('PID', 'number'), 'Command', ('FD', 'number'), 'Path', 'File System',
            'Also Open In PIDs'), rows, src


@artifact_processor
def androidMemoryProcessChecks(context):
    cols = ['direction', 'time_utc', 'pid', 'uid', 'name', 'status']
    rows, src = _rows(context, 'process_checks', cols, times=('time_utc',))
    return ('Offset', 'Direction', ('Start Time', 'datetime'), ('PID', 'number'), ('UID', 'number'),
            'Name', 'Status'), rows, src


@artifact_processor
def androidMemoryDeviceTimeline(context):
    rows, src = _rows(context, 'device_timeline', ['time_utc', 'item', 'source'], times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'Item', 'Source'), rows, src


@artifact_processor
def androidMemoryBootShutdown(context):
    cols = ['time_utc', 'item', 'value', 'meaning', 'evidence', 'hits', 'other_offsets']
    rows, src = _rows(context, 'boot_shutdown', cols, times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'Item', 'Value', 'Meaning', 'Evidence', ('Hits', 'number'),
            'Other Offsets'), rows, src


@artifact_processor
def androidMemoryLogd(context):
    cols = ['time_utc', 'buffer', 'priority', 'tag', 'message', 'pid', 'tid', 'uid', 'process_now',
            'pid_check', 'status', 'format', 'copies']
    rows, src = _rows(context, 'logd', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Buffer', 'Priority', 'Tag', 'Message', ('PID', 'number'),
            ('TID', 'number'), ('UID', 'number'), 'Process Now', 'PID Check', 'Status', 'Format',
            ('Copies', 'number')), rows, src


@artifact_processor
def androidMemoryCallLog(context):
    cols = ['time_utc', 'number', 'name', 'direction', 'duration_s', 'own_number', 'location', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'call_log', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Number', 'Name', 'Direction', ('Duration (s)', 'number'),
            'Own Number', 'Location', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySms(context):
    cols = ['time_utc', 'sent_utc', 'address', 'direction', 'body', 'read', 'thread_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'sms', cols, times=('time_utc', 'sent_utc'), order='time_utc')
    return ('Offset', ('Time', 'datetime'), ('Sent Time', 'datetime'), 'Address', 'Direction', 'Body',
            'Read (as stored)', 'Thread ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungMessageLog(context):
    cols = ['time_utc', 'number', 'name', 'direction', 'text_first_50_chars', 'samsung_logtype', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_message_log', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Number', 'Name', 'Direction', 'Text (first characters)',
            'Log Type (as stored)', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryContacts(context):
    rows, src = _rows(context, 'contact_details', ['contact', 'kind', 'value', 'label', 'device_owner', 'copies', 'other_offsets', 'source'])
    return ('Offset', 'Contact', 'Kind', 'Value', 'Label (as stored)', 'Device Owner', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWhatsAppMessages(context):
    cols = ['time_utc', 'chat_jid', 'chat_subject', 'direction', 'text', 'media_caption', 'status', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_messages', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Chat JID', 'Chat Subject', 'Direction', 'Text',
            'Media Caption', 'Status (as stored)', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWhatsAppChats(context):
    cols = ['chat_jid', 'subject', 'created_utc', 'hidden', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_chats', cols, times=('created_utc',))
    return ('Offset', 'Chat JID', 'Subject', ('Created', 'datetime'), 'Hidden (as stored)',
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryViberMessages(context):
    cols = ['time_utc', 'conversation_id', 'direction', 'sender_number', 'sender_name', 'body',
            'description', 'deleted', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'viber_messages', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Conversation ID', 'Direction', 'Sender Number', 'Sender Name',
            'Body', 'Description', 'Deleted (as stored)', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryMediaStore(context):
    cols = ['added_utc', 'modified_utc', 'taken_utc', 'path', 'mime_type', 'size', 'latitude', 'longitude',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'media_files', cols, times=('added_utc', 'modified_utc', 'taken_utc'))
    return ('Offset', ('Added', 'datetime'), ('Modified', 'datetime'), ('Taken', 'datetime'), 'Path',
            'MIME Type', ('Size', 'number'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungNotes(context):
    cols = ['note_uuid', 'source_table', 'title', 'text', 'folder', 'in_trash', 'deleted_flag', 'created_utc',
            'modified_utc', 'moved_to_trash_utc', 'file_path', 'copies']
    rows, src = _rows(context, 'samsung_notes', cols,
                      times=('created_utc', 'modified_utc', 'moved_to_trash_utc'))
    more, src2 = _rows(context, 'samsung_notes_db', cols, times=('created_utc', 'modified_utc', 'moved_to_trash_utc'))
    rows += more
    src = src or src2
    return ('Offset', ('Note UUID', 'hash'), 'Table', 'Title', 'Text', 'Folder', 'In Trash',
            'isDeleted (as stored)', ('Created', 'datetime'), ('Modified', 'datetime'),
            ('Moved to Trash', 'datetime'), 'File Path', ('Copies', 'number')), rows, src


@artifact_processor
def androidMemoryAccounts(context):
    cols = ['account', 'account_type', 'last_password_entry_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'android_accounts', cols, times=('last_password_entry_utc',), order=None)
    return ('Offset', 'Account', 'Account Type', ('Last Password Entry', 'datetime'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWifiNetworks(context):
    cols = ['ssid', 'security', 'captive_portal', 'no_internet_expected', 'disable_reason', 'network_score', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'wifi_networks', cols, times=(), order=None)
    return ('Offset', 'SSID', 'Security', ('Captive Portal', 'number'), ('No Internet Expected', 'number'), ('Disable Reason', 'number'), ('Network Score', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWifiLocations(context):
    cols = ['time_utc', 'ssid', 'bssid', 'latitude', 'longitude', 'latest_time_utc', 'latest_latitude', 'latest_longitude', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'wifi_locations', cols, times=('time_utc', 'latest_time_utc'), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'SSID', 'BSSID', ('Latitude', 'latitude'), ('Longitude', 'longitude'), ('Latest Time', 'datetime'), 'Latest Latitude', 'Latest Longitude', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWifiToggleHistory(context):
    cols = ['time_utc', 'package', 'times_enabled', 'times_disabled', 'first_control_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'wifi_toggle_history', cols, times=('time_utc', 'first_control_utc'), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Package', ('Times Enabled', 'number'), ('Times Disabled', 'number'), ('First Control', 'datetime'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryAppUsageEvents(context):
    cols = ['time_utc', 'event', 'package_id', 'class_name', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'app_usage_events', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Event', ('Package ID', 'number'), 'Class Name', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBatteryEvents(context):
    cols = ['time_utc', 'event_type', 'event_value', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'battery_events', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), ('Event Type', 'number'), ('Event Value', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryDevicePowerHistory(context):
    cols = ['start_utc', 'end_utc', 'screen_on_ms', 'screen_off_ms', 'screen_on_count', 'all_power', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'device_power_history', cols, times=('start_utc', 'end_utc'), order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), ('Screen On (ms)', 'number'), ('Screen Off (ms)', 'number'), ('Screen On Count', 'number'), ('All Power (as stored)', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryRoutinesHistory(context):
    cols = ['time_utc', 'entry', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_routines_history', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Entry', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryCalendars(context):
    cols = ['name', 'account', 'account_type', 'owner', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'calendars', cols, times=(), order=None)
    return ('Offset', 'Name', 'Account', 'Account Type', 'Owner', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


def _rebuilt(context):
    """The dump and its page-cache map, after the kernel stage. (None, None, path) when there is none."""
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    if not files:
        return None, None, ''
    try:
        dump = android_memory.get(files[0], 'kernel')
    except (OSError, ValueError) as ex:
        logfunc('Android Memory: could not read %s: %s' % (files[0], ex))
        return None, None, files[0]
    return dump, dict(dump.page_cache), files[0]


def _rebuilt_folder(context):
    """Where rebuilt files go: <output>/data/rebuilt_from_RAM, beside the copied input."""
    import os
    base = context.get_data_folder() or context.get_report_folder()
    return os.path.join(str(base), 'rebuilt_from_RAM')


@artifact_processor
def androidMemoryRebuiltFiles(context):
    from scripts.android_memory import page_cache
    dump, cache, src = _rebuilt(context)
    if not cache:
        return ('Offset',), [], src
    saved = page_cache.save_files(dump.m, cache, _rebuilt_folder(context))
    rows = []
    for r in dump.rows('cached_files', ['offset_hex', 'path', 'size', 'pages', 'pages_in_ram', 'holes',
                                        'complete', 'found_via', 'first_page_offset_hex'], 'path'):
        rel, digest = saved.get(r[1], ('', ''))
        rows.append(list(r) + [rel, digest])
    return ('Offset', 'Path', ('Size', 'number'), ('Pages', 'number'), ('Pages in RAM', 'number'),
            ('Pages Missing', 'number'), ('Complete', 'number'), 'Found Via', 'First Page Offset', 'Saved As',
            ('SHA-256', 'hash')), rows, src


@artifact_processor
def androidMemoryRebuiltDatabases(context):
    from scripts.android_memory import page_cache
    dump, cache, src = _rebuilt(context)
    if not cache:
        return ('Offset',), [], src
    rows = []
    for r in page_cache.save_databases(dump.m, cache, _rebuilt_folder(context), log=logfunc):
        rows.append(['0x%X' % r['offset'], r['path'], r['pages'], r['pages_missing'], r['pages_from_wal'],
                     r['wal_applied'], r['sqlite_check'], r['missing_pages'], r['saved_as'], r['sha256']])
    return ('Offset', 'Path', ('Pages', 'number'), ('Pages Missing', 'number'), ('Pages From WAL', 'number'),
            'WAL Applied', 'SQLite Check', 'Missing Pages', 'Saved As', ('SHA-256', 'hash')), rows, src


@artifact_processor
def androidMemoryCarvedMedia(context):
    import os
    from scripts.android_memory import media_carve
    from scripts.ilapfuncs import check_in_embedded_media
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    if not files:
        return ('Offset',), [], ''
    dump = android_memory.get(files[0])
    base = os.path.join(str(context.get_data_folder() or context.get_report_folder()), 'carved_media')
    rows = []
    for r in sorted(media_carve.carve(dump.m, base, progress=logfunc, path=dump.abspath),
                    key=lambda r: r['offset']):
        thumb = ''
        if r['type'] in ('jpg', 'png', 'gif', 'webp') and r.get('decodes') == 'yes' \
                and (r.get('width') or 0) >= 96 and (r.get('height') or 0) >= 96:
            with open(os.path.join(base, r['file']), 'rb') as fh:
                thumb = check_in_embedded_media(files[0], fh.read(), r['file']) or ''
        lat, lon = r.get('exif_latitude'), r.get('exif_longitude')
        rows.append(['0x%X' % r['offset'], thumb, r['type'], r['size'], r.get('width'), r.get('height'),
                     r['status'], r.get('decodes'), r.get('exif_make'), r.get('exif_model'),
                     r.get('exif_datetime_original'), lat, lon, r.get('exif_gps_time_utc'), r.get('duration_s'),
                     r['copies'], r['sha256'], 'carved_media/' + r['file']])
    return ('Offset', ('Media', 'media'), 'Type', ('Size', 'number'), ('Width', 'number'), ('Height', 'number'),
            'Status', 'Decodes', 'Camera Make', 'Camera Model', 'Date Taken (EXIF, local)', ('Latitude', 'latitude'),
            ('Longitude', 'longitude'), 'GPS Time (UTC)', 'Duration (s)', ('Copies', 'number'), ('SHA-256', 'hash'),
            'Saved As'), rows, files[0]


@artifact_processor
def androidMemoryNetworkConnections(context):
    cols = ['pid', 'process', 'uid', 'fd', 'family', 'protocol', 'local_address', 'local_port', 'remote_address',
            'remote_port', 'state']
    rows, src = _rows(context, 'network_connections', cols, order='pid, fd')
    return ('Offset', ('PID', 'number'), 'Process', ('UID', 'number'), ('FD', 'number'), 'Family', 'Protocol',
            'Local Address', ('Local Port', 'number'), 'Remote Address', ('Remote Port', 'number'), 'State'), rows, src


@artifact_processor
def androidMemoryKernelLog(context):
    cols = ['run_offset_hex', 'run_lines', 'uptime_s', 'level', 'cpu', 'process', 'pid', 'message', 'copies']
    rows, src = _rows(context, 'kernel_log', cols, order='offset')
    return ('Offset', 'Run Offset', ('Run Lines', 'number'), ('Uptime (s)', 'number'), 'Level', ('CPU', 'number'),
            'Process', ('PID', 'number'), 'Message', ('Copies', 'number')), rows, src


@artifact_processor
def androidMemoryAppSettings(context):
    cols = ['app', 'file', 'name', 'type', 'value', 'value_as_time_utc', 'file_complete', 'path']
    rows, src = _rows(context, 'app_settings', cols, times=('value_as_time_utc',), order='app, file, name')
    return ('Offset', 'App', 'File', 'Setting', 'Type', 'Value', ('Value As Time (UTC)', 'datetime'),
            ('File Complete', 'number'), 'Path'), rows, src


@artifact_processor
def androidMemoryInstagramTimeInApp(context):
    cols = ['start_utc', 'end_utc', 'start_event', 'end_event', 'start_uptime_s', 'end_uptime_s', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'instagram_time_in_app', cols, times=('start_utc', 'end_utc'), order='start_utc')
    for r in rows:
        r.insert(3, int((r[2] - r[1]).total_seconds()) if r[1] and r[2] and not isinstance(r[1], str) else '')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), ('Duration (s)', 'number'), ('Start Event', 'number'),
            ('End Event', 'number'), ('Start Uptime (as stored)', 'number'), ('End Uptime (as stored)', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryZelloHistory(context):
    cols = ['time_utc', 'direction', 'type', 'contact_name', 'author', 'author_full_name', 'duration_ms', 'codec', 'text', 'read', 'message_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'zello_history', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Direction', ('Type', 'number'), 'Contact', 'Author', 'Author Full Name', ('Duration (ms)', 'number'), 'Codec', 'Text', ('Read', 'number'), 'Message ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryEvernoteNotes(context):
    cols = ['created_utc', 'updated_utc', 'title', 'notebook_guid', 'deleted', 'author', 'note_source', 'source_url', 'place_name', 'latitude', 'longitude', 'content_length', 'note_guid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_notes', cols, times=('created_utc', 'updated_utc'), order='created_utc')
    return ('Offset', ('Created', 'datetime'), ('Updated', 'datetime'), 'Title', 'Notebook GUID', 'Deleted', 'Author', 'Note Source', 'Source URL', 'Place', 'Latitude', 'Longitude', ('Content Length', 'number'), 'Note GUID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryEvernoteAttachments(context):
    cols = ['note_guid', 'filename', 'mime', 'length', 'width', 'height', 'camera_make', 'camera_model', 'timestamp_utc', 'latitude', 'longitude', 'source_url', 'attachment_guid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_attachments', cols, times=('timestamp_utc',), order='note_guid')
    return ('Offset', 'Note GUID', 'File Name', 'MIME Type', ('Size', 'number'), ('Width', 'number'), ('Height', 'number'), 'Camera Make', 'Camera Model', ('Timestamp', 'datetime'), 'Latitude', 'Longitude', 'Source URL', 'Attachment GUID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryEvernoteMessages(context):
    cols = ['sent_utc', 'received_utc', 'thread_id', 'sender_id', 'sender', 'body', 'message_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_messages', cols, times=('sent_utc', 'received_utc'), order='sent_utc')
    return ('Offset', ('Sent', 'datetime'), ('Received', 'datetime'), 'Thread ID', 'Sender ID', 'Sender', 'Body', 'Message ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryEvernoteIdentities(context):
    cols = ['user_id', 'name', 'contact_id', 'contact_type', 'blocked', 'blocked_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_identities', cols, times=('blocked_utc',), order='name')
    return ('Offset', 'User ID', 'Name', 'Contact', 'Contact Type', 'Blocked', ('Blocked Time', 'datetime'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPhotoVaultMedia(context):
    cols = ['created', 'vault_kind', 'album_name', 'file_path', 'thumbnail_path', 'mime_type', 'image_width',
            'image_height', 'is_deleted', 'deleted_time', 'trashed_date', 'is_favourite', 'view_count', 'uid',
            'album_id', 'legacy_file_path', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'vault_media', cols, order='created')
    return ('Offset', 'Created', 'Vault', 'Album', 'Vault File', 'Thumbnail', 'MIME Type', ('Width', 'number'),
            ('Height', 'number'), ('Deleted', 'number'), 'Deleted Time', 'Trashed Date', ('Favourite', 'number'),
            ('View Count', 'number'), 'Item ID', 'Album ID', 'Legacy File Path', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPhotoVaultAlbums(context):
    cols = ['created', 'vault_kind', 'name', 'bucket_id', 'kind', 'is_deleted', 'deleted_time', 'uid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'vault_albums', cols, order='created')
    return ('Offset', 'Created', 'Vault', 'Album', 'Bucket', ('Kind', 'number'), ('Deleted', 'number'), 'Deleted Time',
            'Album ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPhotoVaultImports(context):
    import re as _re
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    if not files:
        return ('Offset',), [], ''
    try:
        dump = android_memory.get(files[0], 'sqlite')
    except (OSError, ValueError) as ex:
        logfunc('Android Memory: could not read %s: %s' % (files[0], ex))
        return ('Offset',), [], files[0]
    media = {}
    for r in dump.rows('media_files', ['rowid', 'path', 'mime_type', 'size', 'added_utc', 'taken_utc'], 'copies DESC'):
        media.setdefault(r[0], r[1:])
    rows = []
    for off, app, name, value, path in dump.rows('app_settings', ['offset_hex', 'app', 'name', 'value', 'path'], 'app'):
        if name != 'lastSuccessfullyImportedFileList' or not value:
            continue
        for n, uri in enumerate(value.split(','), 1):
            x = _re.search(r'/(\d+)$', uri.strip())
            m = media.get(int(x.group(1))) if x else None
            rows.append([off, app, n, uri.strip()] + (list(m[:2]) + [m[2], _time(m[3]), _time(m[4])] if m else ['', '', '', '', ''])
                        + [path])
    return ('Offset', 'App', ('Import Order', 'number'), 'Media Link', 'Original Path', 'MIME Type', ('Size', 'number'),
            ('Added To Catalog', 'datetime'), ('Taken', 'datetime'), 'Settings File'), rows, files[0]


@artifact_processor
def androidMemoryCarvedRecords(context):
    cols = ['database', 'table', 'columns', 'copies', 'also_in']
    rows, src = _rows(context, 'carved_records', cols, order='database, "table"')
    return ('Offset', 'Database', 'Table', 'Values', ('Copies', 'number'), 'Also In'), rows, src


@artifact_processor
def androidMemoryRecentAppScreenshots(context):
    from scripts.android_memory import page_cache
    from scripts.ilapfuncs import check_in_embedded_media
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    if not files:
        return ('Offset',), [], ''
    try:
        dump = android_memory.get(files[0], 'kernel')
        events = android_memory.get(files[0], 'events')
    except (OSError, ValueError) as ex:
        logfunc('Android Memory: could not read %s: %s' % (files[0], ex))
        return ('Offset',), [], files[0]
    by_task = {}
    for tid, comp in events.rows('events', ['f_task_id', 'f_component'], 'time_utc'):
        if str(tid or '').isdigit() and comp:
            by_task.setdefault(int(tid), comp)
    cache = dict(dump.page_cache)
    cols = ['user', 'task_id', 'app', 'activity', 'last_used_utc', 'image', 'image_kind', 'width', 'height',
            'image_pages', 'image_pages_in_ram', 'image_sha256', 'orientation', 'windowing_mode', 'is_real_snapshot',
            'effective_uid', 'calling_package', 'image_path']
    rows = []
    for r in dump.rows('task_snapshots', ['offset_hex'] + cols, 'task_id, image_kind'):
        d = dict(zip(['offset_hex'] + cols, r))
        src = ''
        if not d['app'] and d['task_id'] in by_task:
            d['activity'] = by_task[d['task_id']]
            d['app'] = d['activity'].split('/')[0]
            src = 'Activity Manager events'
        elif d['app']:
            src = 'task record or snapshot details'
        thumb = ''
        if d['image_path'] and d['image_path'] in cache:
            size, pages = cache[d['image_path']]
            data = page_cache.file_bytes(dump.m, size, pages)
            thumb = check_in_embedded_media(files[0], data, 'task_%s_%s' % (d['task_id'], d['image'])) or ''
        rows.append([d['offset_hex'], thumb, d['user'], d['task_id'], d['app'], d['activity'], src,
                     _time(d['last_used_utc']), d['image'], d['image_kind'], d['width'], d['height'],
                     d['image_pages'], d['image_pages_in_ram'], d['orientation'], d['windowing_mode'],
                     d['is_real_snapshot'], d['effective_uid'], d['calling_package'], d['image_sha256'], d['image_path']])
    return ('Offset', ('Screenshot', 'media'), ('User', 'number'), ('Task ID', 'number'), 'App', 'Activity', 'App From',
            ('Last Used', 'datetime'), 'Image File', 'Image Kind', ('Width', 'number'), ('Height', 'number'),
            ('Pages', 'number'), ('Pages In RAM', 'number'), 'Orientation', 'Windowing Mode', 'Real Snapshot',
            'Effective UID', 'Launched By', ('SHA-256', 'hash'), 'Path'), rows, files[0]


@artifact_processor
def androidMemoryClipboard(context):
    cols = ['history_position', 'copied_utc', 'kind', 'content', 'image_path', 'image_in_ram', 'caller_uid',
            'protected', 'clip_id', 'label', 'in_history', 'other_fields', 'clip_file']
    rows, src = _rows(context, 'clipboard', cols, times=('copied_utc',))
    return ('Offset', ('History Position', 'number'), ('Copied', 'datetime'), 'Kind', 'Content', 'Image Path',
            'Image In RAM', ('Caller UID', 'number'), 'Protected', 'Clip ID', 'Label', 'In History', 'Other Fields',
            'Clip File'), rows, src


@artifact_processor
def androidMemoryNotificationLog(context):
    cols = ['time_utc', 'event', 'app', 'user', 'notification_id', 'tag', 'category', 'since_posted_ms',
            'notification_when_utc', 'shown_ms', 'expanded_count', 'expanded_shown_ms', 'first_expanded_ms',
            'action_count', 'importance', 'noisy', 'muted', 'key', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'notification_log', cols, times=('time_utc', 'notification_when_utc'),
                      order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Event', 'App', ('User', 'number'), ('Notification ID', 'number'), 'Tag',
            'Category', ('Time Since Posted (ms)', 'number'), ('Notification When', 'datetime'), ('Shown ms', 'number'),
            ('Expanded Count', 'number'), ('Expanded Shown ms', 'number'), ('First Expanded ms', 'number'),
            ('Action Count', 'number'), ('Importance', 'number'), ('Noisy', 'number'), ('Muted', 'number'), 'Key',
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryInstalledApps(context):
    cols = ['user', 'package', 'uid', 'kind', 'installed_for_user', 'enabled_state', 'stopped', 'never_launched',
            'hidden', 'suspended', 'install_reason', 'first_install_utc', 'last_update_utc', 'version', 'installer',
            'code_path', 'data_dir', 'debuggable', 'target_sdk', 'disabled_components', 'source']
    rows, src = _rows(context, 'installed_apps', cols, times=('first_install_utc', 'last_update_utc'), order='package')
    return ('Offset', ('User', 'number'), 'Package', ('UID', 'number'), 'Kind', 'Installed For User', 'Enabled State',
            'Stopped', 'Never Launched', 'Hidden', 'Suspended', 'Install Reason', ('First Install', 'datetime'),
            ('Last Update', 'datetime'), 'Version', 'Installer', 'Code Path', 'Data Folder', 'Debuggable',
            ('Target SDK', 'number'), ('Disabled Components', 'number'), 'Source'), rows, src


@artifact_processor
def androidMemoryDeviceUsers(context):
    cols = ['user', 'name', 'created_utc', 'last_logged_in_utc', 'last_logged_in_build', 'flags', 'serial', 'source']
    rows, src = _rows(context, 'device_users', cols, times=('created_utc', 'last_logged_in_utc'), order='user')
    return ('Offset', ('User', 'number'), 'Name', ('Created', 'datetime'), ('Last Logged In', 'datetime'),
            'Last Logged In Build', 'Flags', 'Serial', 'Source'), rows, src


@artifact_processor
def androidMemoryAppUsageStats(context):
    cols = ['user', 'interval', 'interval_begin_utc', 'package', 'last_time_active_utc', 'time_active_s',
            'app_launch_count', 'last_time_visible_utc', 'time_visible_s', 'last_time_service_used_utc',
            'time_service_used_s', 'format', 'source']
    rows, src = _rows(context, 'usage_stats_apps', cols,
                      times=('interval_begin_utc', 'last_time_active_utc', 'last_time_visible_utc',
                             'last_time_service_used_utc'))
    return ('Offset', ('User', 'number'), 'Interval', ('Interval Begin', 'datetime'), 'Package',
            ('Last Time Active', 'datetime'), ('Time Active (s)', 'number'), ('App Launch Count', 'number'),
            ('Last Time Visible', 'datetime'), ('Time Visible (s)', 'number'), ('Last Time Service Used', 'datetime'),
            ('Time Service Used (s)', 'number'), 'Format', 'Source'), rows, src


@artifact_processor
def androidMemoryUsageEvents(context):
    cols = ['user', 'interval', 'time_utc', 'event', 'package', 'class', 'task_root_package', 'standby_bucket', 'source']
    rows, src = _rows(context, 'usage_stats_events', cols, times=('time_utc',))
    return ('Offset', ('User', 'number'), 'Interval', ('Time', 'datetime'), 'Event', 'Package', 'Class',
            'Task Root Package', ('Standby Bucket', 'number'), 'Source'), rows, src


@artifact_processor
def androidMemoryGraphicsStats(context):
    cols = ['day_utc', 'package', 'version', 'stats_start_utc', 'stats_end_utc', 'frames', 'janky_frames', 'source']
    rows, src = _rows(context, 'graphics_stats', cols, times=('stats_start_utc', 'stats_end_utc'))
    return ('Offset', 'Day', 'Package', 'Version', ('Stats Start', 'datetime'), ('Stats End', 'datetime'),
            ('Frames', 'number'), ('Janky Frames', 'number'), 'Source'), rows, src


@artifact_processor
def androidMemoryBrowserHistory(context):
    cols = ['last_visit_utc', 'url', 'title', 'visit_count', 'typed_count', 'source_table', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_history', cols, times=('last_visit_utc',))
    fav, src2 = _rows(context, 'browser_favicon_pages', ['page_url', 'source_table', 'copies', 'other_offsets', 'source'])
    rows = [r[:1] + ['history'] + r[1:] for r in rows]
    rows += [[r[0], 'page with favicon', '', r[1], '', '', '', r[2], r[3], r[4], r[5]] for r in fav]
    return ('Offset', 'Kind', ('Last Visit', 'datetime'), 'URL', 'Title', ('Visit Count', 'number'),
            ('Typed Count', 'number'), 'Table', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src or src2


@artifact_processor
def androidMemoryBrowserVisits(context):
    cols = ['visit_utc', 'url', 'title', 'transition', 'visit_duration_s', 'from_visit', 'url_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_visits', cols, times=('visit_utc',))
    return ('Offset', ('Visit Time', 'datetime'), 'URL', 'Title', 'Transition', ('Time On Page (s)', 'number'),
            ('From Visit', 'number'), ('URL ID', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBrowserSearches(context):
    cols = ['term', 'url_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_search_terms', cols)
    return ('Offset', 'Search Term', ('URL ID', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBrowserDownloads(context):
    cols = ['start_utc', 'end_utc', 'target_path', 'url', 'tab_url', 'referrer', 'mime_type', 'received_bytes',
            'total_bytes', 'state', 'opened', 'last_access_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_downloads', cols, times=('start_utc', 'end_utc', 'last_access_utc'))
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Saved To', 'URL', 'Page URL', 'Referrer',
            'MIME Type', ('Received Bytes', 'number'), ('Total Bytes', 'number'), 'State', 'Opened',
            ('Last Access', 'datetime'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBrowserCookies(context):
    cols = ['created_utc', 'host', 'name', 'value', 'path', 'last_access_utc', 'expires_utc', 'secure', 'http_only',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_cookies', cols, times=('created_utc', 'last_access_utc', 'expires_utc'))
    return ('Offset', ('Created', 'datetime'), 'Host', 'Name', 'Value', 'Path', ('Last Access', 'datetime'),
            ('Expires', 'datetime'), 'Secure', 'HTTP Only', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryJsonFiles(context):
    cols = ['app', 'path', 'key', 'value', 'value_type', 'time_utc', 'file_size', 'values_in_file']
    rows, src = _rows(context, 'json_files', cols, times=('time_utc',))
    return ('Offset', 'App', 'Path', 'Key', 'Value', 'Value Type', ('Time', 'datetime'), ('File Size', 'number'),
            ('Values In File', 'number')), rows, src


@artifact_processor
def androidMemoryPushMessages(context):
    cols = ['queued_utc', 'sent_utc', 'app', 'text', 'data', 'collapse_key', 'message_id', 'sender_id', 'ttl_s',
            'copies', 'store_file']
    rows, src = _rows(context, 'fcm_messages', cols, times=('queued_utc', 'sent_utc'))
    return ('Offset', ('Queued', 'datetime'), ('Sent', 'datetime'), 'App', 'Text', 'Data', 'Collapse Key',
            'Message ID', 'Sender ID', ('Time To Live (s)', 'number'), ('Copies', 'number'), 'Store File'), rows, src


@artifact_processor
def androidMemoryLevelDB(context):
    cols = ['app', 'store', 'store_note', 'file', 'kind', 'sequence', 'state', 'key', 'value', 'value_format',
            'value_size']
    rows, src = _rows(context, 'leveldb_records', cols)
    return ('Offset', 'App', 'Store', 'Store Note', 'File', 'Kind', ('Sequence', 'number'), 'State', 'Key', 'Value',
            'Value Format', ('Value Size', 'number')), rows, src


@artifact_processor
def androidMemoryProtobufFiles(context):
    cols = ['app', 'path', 'file_size', 'text_values', 'fields', 'decoded']
    rows, src = _rows(context, 'protobuf_files', cols)
    return ('Offset', 'App', 'Path', ('File Size', 'number'), 'Text Values', 'Fields', 'Decoded'), rows, src


@artifact_processor
def androidMemoryCommandLines(context):
    cols = ['pid', 'ppid', 'uid', 'comm', 'command_line', 'arguments_read']
    rows, src = _rows(context, 'process_command_lines', cols, order='pid')
    return ('Offset', ('PID', 'number'), ('PPID', 'number'), ('UID', 'number'), 'Comm', 'Command Line',
            'Arguments Read'), rows, src


@artifact_processor
def androidMemoryLoadedLibraries(context):
    cols = ['path', 'kind', 'process_count', 'mappings', 'executable', 'processes']
    rows, src = _rows(context, 'loaded_libraries', cols, order='path')
    return ('Offset', 'Path', 'Kind', ('Process Count', 'number'), ('Mappings', 'number'), 'Executable',
            'Processes'), rows, src


@artifact_processor
def androidMemoryProcessMappedFiles(context):
    cols = ['pid', 'process', 'uid', 'path', 'mappings', 'size_kb', 'permissions', 'first_address']
    rows, src = _rows(context, 'process_mapped_files', cols)
    return ('Offset', ('PID', 'number'), 'Process', ('UID', 'number'), 'Path', ('Mappings', 'number'),
            ('Size (KB)', 'number'), 'Permissions', 'First Address'), rows, src


@artifact_processor
def androidMemoryMounts(context):
    cols = ['mount_point', 'device', 'fs_type', 'mount_namespaces', 'files_seen']
    rows, src = _rows(context, 'mounts', cols)
    return ('Offset', 'Mount Point', 'Device', 'File System', ('Mount Namespaces', 'number'),
            ('Files Seen', 'number')), rows, src


@artifact_processor
def androidMemoryCachedNames(context):
    cols = ['path', 'name', 'kind', 'size', 'in_page_cache', 'file_system']
    rows, src = _rows(context, 'cached_names', cols)
    return ('Offset', 'Path', 'Name', 'Kind', ('Size', 'number'), 'In Page Cache', 'File System'), rows, src


@artifact_processor
def androidMemoryNotificationHistory(context):
    cols = ['posted_utc', 'app', 'title', 'text', 'channel_name', 'channel_id', 'conversation_id', 'uid', 'user',
            'file_started_utc', 'source']
    rows, src = _rows(context, 'notification_history', cols, times=('posted_utc', 'file_started_utc'))
    return ('Offset', ('Posted', 'datetime'), 'App', 'Title', 'Text', 'Channel Name', 'Channel ID', 'Conversation ID',
            ('UID', 'number'), ('User', 'number'), ('File Started', 'datetime'), 'Source'), rows, src


@artifact_processor
def androidMemoryNotificationChannels(context):
    cols = ['user', 'package', 'uid', 'channel_id', 'channel_name', 'description', 'channel_group', 'importance',
            'importance_set_by_app', 'blocked', 'user_changed', 'deleted', 'deleted_utc', 'sound', 'vibration',
            'lights', 'show_badge', 'source']
    rows, src = _rows(context, 'notification_channels', cols, times=('deleted_utc',), order='package')
    return ('Offset', ('User', 'number'), 'App', ('UID', 'number'), 'Channel ID', 'Channel Name', 'Description',
            'Channel Group', 'Importance', 'Importance Set By App', 'Blocked', 'User Changed', 'Deleted',
            ('Deleted Time', 'datetime'), 'Sound', 'Vibration', 'Lights', 'Show Badge', 'Source'), rows, src


@artifact_processor
def androidMemoryNotificationAccess(context):
    cols = ['user', 'setting', 'app', 'component', 'enabled', 'device_default', 'detail', 'time_utc', 'source']
    rows, src = _rows(context, 'notification_access', cols, times=('time_utc',))
    return ('Offset', 'User', 'Setting', 'App', 'Component', 'Enabled', 'Device Default', 'Detail',
            ('Time', 'datetime'), 'Source'), rows, src


@artifact_processor
def androidMemoryAppOps(context):
    cols = ['last_access_utc', 'package', 'op', 'sensitive', 'mode', 'last_reject_utc', 'duration_s', 'uid_state',
            'access_via', 'proxy_package', 'attribution_tag', 'uid', 'user', 'source']
    rows, src = _rows(context, 'app_ops', cols, times=('last_access_utc', 'last_reject_utc'))
    return ('Offset', ('Last Access', 'datetime'), 'App', 'Op', 'Sensitive', 'Mode', ('Last Rejected', 'datetime'),
            ('Duration (s)', 'number'), 'Uid State', 'Access Via', 'Proxy Package', 'Attribution Tag',
            ('UID', 'number'), 'User', 'Source'), rows, src


@artifact_processor
def androidMemoryAppOpEvents(context):
    cols = ['time_utc', 'duration_s', 'package', 'op', 'sensitive', 'uid_state', 'access_via', 'proxy_package',
            'proxy_uid', 'attribution_tag', 'uid', 'user', 'source']
    rows, src = _rows(context, 'app_op_events', cols, times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), ('Duration (s)', 'number'), 'App', 'Op', 'Sensitive', 'Uid State',
            'Access Via', 'Proxy Package', 'Proxy UID', 'Attribution Tag', ('UID', 'number'), 'User', 'Source'), rows, src


@artifact_processor
def androidMemoryRuntimePermissions(context):
    cols = ['package', 'permission', 'granted', 'decided_by', 'flags', 'user', 'source']
    rows, src = _rows(context, 'runtime_permissions', cols, order='package')
    return ('Offset', 'App', 'Permission', 'Granted', 'Decided By', 'Flags', ('User', 'number'), 'Source'), rows, src


@artifact_processor
def androidMemoryBluetooth(context):
    cols = ['kind', 'address', 'name', 'device_type', 'device_class', 'paired', 'timestamp_utc', 'manufacturer',
            'services', 'other', 'in_files', 'source']
    rows, src = _rows(context, 'bluetooth_devices', cols, times=('timestamp_utc',))
    return ('Offset', 'Kind', 'Address', 'Name', 'Device Type', 'Device Class', 'Paired', ('Time Stamp', 'datetime'),
            'Manufacturer', 'Services', 'Other', 'In Files', 'Source'), rows, src


@artifact_processor
def androidMemoryAndroidSettings(context):
    cols = ['namespace', 'name', 'value', 'note', 'set_by_package', 'default_value', 'changed_from_default', 'id',
            'value_as_time_utc', 'user', 'source']
    rows, src = _rows(context, 'android_settings', cols, times=('value_as_time_utc',))
    return ('Offset', 'Namespace', 'Name', 'Value', 'Note', 'Set By Package', 'Default Value', 'Changed From Default',
            ('Id', 'number'), ('Value As Time', 'datetime'), ('User', 'number'), 'Source'), rows, src


@artifact_processor
def androidMemoryScheduledJobs(context):
    cols = ['package', 'source_package', 'service', 'tag', 'schedule', 'constraints', 'last_successful_run_utc',
            'last_failed_run_utc', 'priority', 'job_id', 'uid', 'user', 'extras', 'source']
    rows, src = _rows(context, 'scheduled_jobs', cols, times=('last_successful_run_utc', 'last_failed_run_utc'),
                      order='package')
    return ('Offset', 'App', 'Source Package', 'Service', 'Tag', 'Schedule', 'Constraints',
            ('Last Successful Run', 'datetime'), ('Last Failed Run', 'datetime'), 'Priority', 'Job ID',
            ('UID', 'number'), 'User', 'Extras', 'Source'), rows, src


@artifact_processor
def androidMemoryDeviceAdmins(context):
    cols = ['kind', 'package', 'component', 'policies', 'settings', 'user', 'source']
    rows, src = _rows(context, 'device_admins', cols)
    return ('Offset', 'Kind', 'App', 'Component', 'Policies', 'Settings', ('User', 'number'), 'Source'), rows, src


@artifact_processor
def androidMemoryWifiConfig(context):
    cols = ['kind', 'ssid', 'security', 'password', 'hidden', 'created_by', 'last_updated_by', 'has_ever_connected',
            'status', 'disable_reason', 'ip_assignment', 'proxy', 'randomized_mac', 'other', 'source']
    rows, src = _rows(context, 'wifi_config', cols)
    return ('Offset', 'Kind', 'SSID', 'Security', 'Password', 'Hidden', 'Created By', 'Last Updated By',
            'Has Ever Connected', 'Status', 'Disable Reason', 'IP Assignment', 'Proxy', 'Randomized MAC', 'Other',
            'Source'), rows, src


@artifact_processor
def androidMemorySimInfo(context):
    cols = ['iccid', 'slot', 'display_name', 'carrier_name', 'number', 'imsi', 'mcc', 'mnc', 'country', 'carrier_id',
            'card_id', 'esim', 'data_roaming', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'sim_info', cols)
    return ('Offset', 'ICCID', 'Slot', 'Display Name', 'Carrier Name', 'Number', 'IMSI', 'MCC', 'MNC', 'Country',
            'Carrier ID', 'Card ID', 'eSIM', 'Data Roaming', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryDownloadManager(context):
    cols = ['last_modified_utc', 'title', 'url', 'file_path', 'mime_type', 'total_bytes', 'current_bytes', 'status',
            'requested_by', 'uid', 'referer', 'description', 'deleted', 'media_uri', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'download_manager', cols, times=('last_modified_utc',))
    return ('Offset', ('Last Modified', 'datetime'), 'Title', 'URL', 'Saved To', 'MIME Type', ('Total Bytes', 'number'),
            ('Current Bytes', 'number'), 'Status', 'Requested By', ('UID', 'number'), 'Referer', 'Description',
            'Deleted', 'Media URI', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryLockSettings(context):
    cols = ['user', 'name', 'value', 'meaning', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'lock_settings', cols)
    return ('Offset', ('User', 'number'), 'Name', 'Value', 'Meaning', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryGmailThreads(context):
    cols = ['time_utc', 'subject', 'senders', 'snippet', 'labels', 'messages', 'thread_id', 'message_ids', 'hidden',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'gmail_threads', cols, times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'Subject', 'Senders', 'Snippet', 'Labels', ('Messages', 'number'),
            'Thread ID', 'Message IDs', 'Hidden', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryGmailAttachments(context):
    cols = ['synced_utc', 'file_name', 'subject', 'message_id', 'url', 'message_row_id', 'synced', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'gmail_attachments', cols, times=('synced_utc',))
    return ('Offset', ('Message Synced', 'datetime'), 'File Name', 'Thread Subject', 'Message ID', 'URL',
            ('Message Row', 'number'), 'Synced', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBrowserAutofill(context):
    cols = ['last_used_utc', 'created_utc', 'field', 'value', 'times_used', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_autofill', cols, times=('last_used_utc', 'created_utc'))
    return ('Offset', ('Last Used', 'datetime'), ('Created', 'datetime'), 'Field', 'Value', ('Times Used', 'number'),
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBrowserAutofillProfiles(context):
    cols = ['modified_utc', 'last_used_utc', 'name', 'email', 'phone', 'company', 'street_address', 'city', 'state',
            'zip', 'country', 'times_used', 'guid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_autofill_profiles', cols, times=('modified_utc', 'last_used_utc'))
    return ('Offset', ('Modified', 'datetime'), ('Last Used', 'datetime'), 'Name', 'E-mail', 'Phone', 'Company',
            'Street Address', 'City', 'State', 'Zip', 'Country', ('Times Used', 'number'), 'GUID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryMms(context):
    cols = ['time_utc', 'sent_utc', 'direction', 'from', 'to', 'subject', 'content_type', 'size', 'read', 'thread_id',
            'message_id', 'sim_imsi', 'created_by', 'content_location', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'mms', cols, times=('time_utc', 'sent_utc'))
    return ('Offset', ('Time', 'datetime'), ('Sent', 'datetime'), 'Direction', 'From', 'To', 'Subject', 'Content Type',
            ('Size', 'number'), 'Read', ('Thread', 'number'), 'Message ID', 'SIM IMSI', 'Created By', 'Content Location',
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungMessages(context):
    cols = ['time_utc', 'sent_utc', 'kind', 'direction', 'address', 'text', 'subject', 'read', 'in_recycle_bin',
            'moved_to_bin_utc', 'delivered_utc', 'conversation', 'conversation_id', 'status', 'spam', 'locked', 'favorite',
            'secret', 'sim_imsi', 'stored_as', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_messages', cols, times=('time_utc', 'sent_utc', 'moved_to_bin_utc', 'delivered_utc'))
    return ('Offset', ('Time', 'datetime'), ('Sent', 'datetime'), 'Kind', 'Direction', 'Address', 'Text', 'Subject',
            'Read', 'In Recycle Bin', ('Moved To Bin', 'datetime'), ('Delivered', 'datetime'), 'Conversation',
            ('Conversation ID', 'number'), 'Status', 'Spam', 'Locked', 'Favorite', 'Secret', 'SIM IMSI', 'Stored As',
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPrivacyDashboard(context):
    cols = ['time_utc', 'app', 'permission_group', 'op', 'background', 'proxy_app', 'attribution_tag', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'privacy_dashboard', cols, times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'App', 'Permission Group', 'Op', 'Background', 'Through App',
            'Attribution Tag', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPlayStoreApps(context):
    cols = ['first_download_utc', 'title', 'package', 'account', 'install_requested_utc', 'last_update_utc',
            'install_reason', 'requested_by', 'referrer', 'auto_update', 'installer_state', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'play_store_apps', cols,
                      times=('first_download_utc', 'install_requested_utc', 'last_update_utc'))
    return ('Offset', ('First Download', 'datetime'), 'Title', 'Package', 'Account', ('Install Requested', 'datetime'),
            ('Last Update', 'datetime'), 'Install Reason', 'Requested By', 'Referrer', 'Auto Update', 'Installer State',
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPlayStoreLibrary(context):
    cols = ['account', 'item', 'doc_type', 'purchase_utc', 'library_id', 'offer_type', 'subscription_valid_until_utc',
            'auto_renewing', 'preordered', 'shared_by_me', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'play_store_library', cols, times=('purchase_utc', 'subscription_valid_until_utc'))
    return ('Offset', 'Account', 'Item', 'Doc Type', ('Purchased', 'datetime'), 'Library ID', 'Offer Type',
            ('Subscription Valid Until', 'datetime'), 'Auto Renewing', 'Preordered', 'Shared By Me', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPlayStoreInstallRequests(context):
    cols = ['package', 'reason', 'state', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'play_store_install_requests', cols)
    return ('Offset', 'Package', 'Reason', 'State', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBluetoothBonded(context):
    cols = ['time_utc', 'date_utc', 'address', 'name', 'device_class', 'bond_state', 'link_type', 'services', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'bluetooth_bonded', cols, times=('time_utc', 'date_utc'))
    return ('Offset', ('Time Stamp', 'datetime'), ('Date', 'datetime'), 'Address', 'Name', 'Device Class', 'Bond State',
            'Link Type', 'Services', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryCarKey(context):
    cols = ['time_utc', 'message', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'car_key_commands', cols, times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'Message', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBrowserMemorySearches(context):
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    headers = ('Offset', 'Browser', 'Package', ('User', 'number'), 'Search Engine / Site', 'Kind', 'Query',
               'Longer Query Starting With This', 'In History', 'URL', ('Copies', 'number'), 'Processes')
    if not files:
        return headers, [], ''
    try:
        dump = android_memory.get(files[0], 'kernel', 'sqlite')
    except (OSError, ValueError) as ex:
        logfunc('Android Memory: could not read %s: %s' % (files[0], ex))
        return headers, [], files[0]
    from scripts.android_memory import artifact_parsers, browser_memory
    cols = ['offset', 'offset_hex'] + browser_memory.COLUMNS
    rows = [dict(zip(cols, r)) for r in dump.rows('browser_memory_searches', cols)]
    # the database path only when the source names one (a record whose layout several databases share names none)
    history = [(u, artifact_parsers.known_db(s)) for u, s in dump.rows('browser_history', ['url', 'source'])]
    browser_memory.mark_history(rows, history)
    out = [[r['offset_hex'], r['browser'], r['package'], r['user'], r['engine'], r['kind'], r['query'],
            r['typed_on_the_way_to'], r['in_history'], r['url'], r['copies'], r['processes']] for r in rows]
    return headers, out, files[0]


@artifact_processor
def androidMemoryGooglePhotosLocal(context):
    cols = ['taken_utc', 'timezone_offset_h', 'filename', 'path', 'folder', 'kind', 'mime_type', 'size', 'width', 'height',
            'latitude', 'longitude', 'saved_by', 'in_camera_folder', 'screenshot', 'hidden', 'favorite', 'edited',
            'trashed_utc', 'purged_utc', 'added_utc', 'first_backup_utc', 'media_store_id', 'dedup_key', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_photos_local', cols,
                      times=('taken_utc', 'trashed_utc', 'purged_utc', 'added_utc', 'first_backup_utc'))
    return ('Offset', ('Taken', 'datetime'), 'Time Zone Offset (h)', 'File Name', 'Path', 'Folder', 'Type', 'MIME Type',
            ('Size', 'number'), 'Width', 'Height', 'Latitude', 'Longitude', 'Saved By', 'In Camera Folder', 'Screenshot',
            'Hidden', 'Favorite', 'Edited', ('Trashed', 'datetime'), ('Purged', 'datetime'), ('Added', 'datetime'),
            ('First Backup', 'datetime'), 'Media Store ID', 'Dedup Key', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryGooglePhotosRemote(context):
    cols = ['taken_utc', 'timezone_offset_h', 'filename', 'kind', 'mime_type', 'size', 'width', 'height', 'latitude',
            'longitude', 'inferred_latitude', 'inferred_longitude', 'caption', 'faces', 'saved_by', 'uploaded_utc',
            'hidden', 'favorite', 'shared', 'archived', 'trashed_utc', 'media_key', 'url', 'dedup_key', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_photos_remote', cols, times=('taken_utc', 'uploaded_utc', 'trashed_utc'))
    return ('Offset', ('Taken', 'datetime'), 'Time Zone Offset (h)', 'File Name', 'Type', 'MIME Type', ('Size', 'number'),
            'Width', 'Height', 'Latitude', 'Longitude', 'Inferred Latitude', 'Inferred Longitude', 'Caption',
            ('Faces', 'number'), 'Saved By', ('Uploaded', 'datetime'), 'Hidden', 'Favorite', 'Shared', 'Archived',
            ('Trashed', 'datetime'), 'Media Key', 'URL', 'Dedup Key', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryKeystoreKeys(context):
    cols = ['created_utc', 'creation_tag_utc', 'alias', 'owner', 'uid_or_namespace', 'user', 'app_uid', 'algorithm', 'key_size', 'purposes',
            'needs_user_auth', 'origin', 'key_type', 'state', 'key_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'keystore_keys', cols, times=('created_utc', 'creation_tag_utc'))
    return ('Offset', ('Keystore Date (metadata tag 0)', 'datetime'), ('KeyMint Creation Tag', 'datetime'), 'Alias', 'Owner', 'UID or Namespace', ('User', 'number'), 'App UID',
            'Algorithm', ('Key Size', 'number'), 'Purposes', 'Needs User Authentication', 'Origin', 'Key Type', 'State',
            'Key ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPlayProtect(context):
    cols = ['checked_utc', 'apk_sha256', 'app', 'other_fields', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'play_protect', cols, times=('checked_utc',))
    return ('Offset', ('Checked', 'datetime'), 'APK SHA-256', 'App (from App APK Digests)', 'Other Fields', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryAccountAuthTokens(context):
    cols = ['account', 'account_type', 'app', 'kind', 'expires_utc', 'app_certificate_sha1', 'token_type', 'token_start',
            'token_length', 'account_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'account_authtokens', cols, times=('expires_utc',))
    return ('Offset', 'Account', 'Account Type', 'App', 'Kind', ('Expires', 'datetime'), 'App Certificate SHA-1',
            'Token Type', 'Token Start', ('Token Length', 'number'), 'Account ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryTelegramFilePaths(context):
    cols = ['path', 'file_type', 'chat', 'dialog_id', 'message_id', 'message_type', 'document_id', 'data_center',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'telegram_file_paths', cols, times=())
    return ('Offset', 'Path', 'File Type', 'Chat', 'Dialog ID', 'Message ID', 'Message Type', 'Document ID',
            'Data Center', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryAppBadges(context):
    cols = ['package', 'badge', 'activity', 'hidden', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'app_badges', cols, times=())
    return ('Offset', 'App', 'Badge', 'Activity', 'Hidden', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungWeather(context):
    cols = ['updated_utc', 'observed_utc', 'place', 'state', 'country', 'latitude', 'longitude', 'time_zone',
            'location_key', 'weather', 'temperature', 'forecast', 'provider', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_weather_locations', cols, times=('updated_utc', 'observed_utc'))
    return ('Offset', ('Updated', 'datetime'), ('Observed', 'datetime'), 'Place', 'State', 'Country', 'Latitude',
            'Longitude', 'Time Zone', 'Location Key', 'Weather', 'Temperature', 'Forecast', 'Provider', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryFacebookFeed(context):
    cols = ['fetched_utc', 'ranked_utc', 'feed', 'row_type', 'story_type', 'seen', 'media_count', 'media_urls',
            'facebook_user_id', 'story_id', 'cache_file', 'dedup_key', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'facebook_feed_stories', cols, times=('fetched_utc', 'ranked_utc'))
    return ('Offset', ('Fetched', 'datetime'), ('Ranked', 'datetime'), 'Feed', 'Row Type', 'Story Type', 'Seen',
            ('Photos', 'number'), 'Photo URLs', 'Facebook User ID', 'Story ID', 'Cache File', 'Dedup Key', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBoostMobileLines(context):
    cols = ['activated_utc', 'phone_number', 'status', 'state', 'plan', 'plan_price', 'iccid', 'imei', 'esim', 'network',
            'zip_code', 'device', 'own_device', 'disconnect_date', 'order_id', 'line_number', 'subscription_id',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'boost_lines', cols, times=('activated_utc',))
    return ('Offset', ('Activated', 'datetime'), 'Phone Number', 'Status', 'State', 'Plan', 'Plan Price', 'ICCID', 'IMEI',
            'eSIM', 'Network', 'ZIP Code', 'Device', 'Own Device', 'Disconnect Date', 'Order ID', 'Line',
            'Subscription ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBoostMobileOrders(context):
    cols = ['requested_utc', 'order_id', 'status', 'channel', 'total', 'card_type', 'card_last_4', 'autopay',
            'bill_to_first', 'bill_to_last', 'bill_to_email', 'bill_to_phone', 'bill_to_address', 'bill_to_city',
            'bill_to_state', 'bill_to_zip', 'ship_to_first', 'ship_to_last', 'ship_to_address', 'ship_to_city',
            'ship_to_state', 'ship_to_zip', 'items', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'boost_orders', cols, times=('requested_utc',))
    return ('Offset', ('Requested', 'datetime'), 'Order ID', 'Status', 'Channel', 'Total', 'Card Type', 'Card Last 4',
            'Autopay', 'Bill To First Name', 'Bill To Last Name', 'Bill To Email', 'Bill To Phone', 'Bill To Address',
            'Bill To City', 'Bill To State', 'Bill To ZIP', 'Ship To First Name', 'Ship To Last Name', 'Ship To Address',
            'Ship To City', 'Ship To State', 'Ship To ZIP', 'Items', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungAppBattery(context):
    cols = ['period_start_utc', 'period_end_utc', 'app', 'uid', 'user', 'foreground', 'background', 'cpu', 'audio',
            'camera', 'gps', 'wifi_packets', 'mobile_packets', 'killed', 'app_power', 'condition', 'state',
            'foreground_ms', 'background_ms', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_app_battery', cols, times=('period_start_utc', 'period_end_utc'),
                      order='period_start_utc', app_from_uid=True)
    return ('Offset', ('Period Start', 'datetime'), ('Period End', 'datetime'), 'App', 'UID', ('User', 'number'),
            'Foreground', 'Background', 'CPU', 'Audio', 'Camera', 'GPS', 'Wi-Fi Packets', 'Mobile Packets', 'Killed',
            'App Power (as stored)', 'Condition', 'State', ('Foreground (ms)', 'number'), ('Background (ms)', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungAppDaily(context):
    cols = ['day_start_utc', 'app', 'uid', 'user', 'screen_time', 'foreground', 'background', 'cpu', 'audio', 'gps',
            'wifi_data', 'mobile_data', 'power', 'screen_time_ms', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_app_daily', cols, times=('day_start_utc',), order='day_start_utc',
                      app_from_uid=True)
    return ('Offset', ('Day Start', 'datetime'), 'App', 'UID', ('User', 'number'), 'Screen Time', 'Foreground',
            'Background', 'CPU', 'Audio', 'GPS', ('Wi-Fi Data (as stored)', 'number'), ('Mobile Data (as stored)', 'number'), 'Power (as stored)',
            ('Screen Time (ms)', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungScreenPeriods(context):
    cols = ['period_start_utc', 'period_end_utc', 'kind', 'screen_on', 'screen_off', 'battery_delta', 'condition',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_screen_periods', cols, times=('period_start_utc', 'period_end_utc'),
                      order='period_start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Kind', 'Screen On', 'Screen Off', 'Battery Delta (as stored)',
            'Condition', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungProcessCPU(context):
    cols = ['start_utc', 'end_utc', 'process', 'uid', 'user', 'pid', 'cpu_ms', 'all_processes_cpu_ms', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_process_cpu', cols, times=('start_utc', 'end_utc'), order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Process', 'UID', ('User', 'number'), 'PID',
            ('CPU (ms)', 'number'), ('All Processes CPU (ms)', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungDeviceCareEvents(context):
    cols = ['start_utc', 'end_utc', 'event', 'type', 'uid', 'app', 'action', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_device_care_events', cols, times=('start_utc', 'end_utc'), order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Event', 'Type', 'UID', 'App', 'Action', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWhatsAppLinkPreviews(context):
    cols = ['time_utc', 'chat', 'direction', 'url', 'page_title', 'description', 'message', 'message_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_link_previews', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Chat', 'Direction', 'URL', 'Page Title', 'Description', 'Message',
            'Message ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWhatsAppEdits(context):
    cols = ['edited_utc', 'sent_utc', 'chat', 'direction', 'text_now', 'original_key_id', 'message_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_edits', cols, times=('edited_utc', 'sent_utc'), order='edited_utc')
    return ('Offset', ('Edited', 'datetime'), ('Sent', 'datetime'), 'Chat', 'Direction', 'Text Now', 'Original Key ID',
            'Message ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWhatsAppChannelMessages(context):
    cols = ['time_utc', 'channel', 'text', 'views', 'comments', 'forwards', 'server_message_id', 'chat_row_id',
            'message_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_channel_messages', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Channel', 'Text', 'Views', 'Comments', 'Forwards', 'Server Message ID',
            'Chat Row ID', 'Message ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySavedPasswordSites(context):
    cols = ['site', 'app', 'username', 'signon_realm', 'google_account_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'saved_password_sites', cols)
    return ('Offset', 'Website', 'App', 'User Name', 'Sign-on Realm', 'Google Account ID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryGmailLabelCounts(context):
    cols = ['label', 'label_id', 'unread', 'total', 'unseen', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'gmail_label_counts', cols)
    return ('Offset', 'Label', 'Label ID', ('Unread', 'number'), ('Total', 'number'), 'Unseen', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryAppDigests(context):
    cols = ['package', 'version_code', 'apk_sha256', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'app_digests', cols, order='package')
    return ('Offset', 'Package', 'Version Code', 'APK SHA-256', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySnapchatCache(context):
    cols = ['last_updated_utc', 'last_read_utc', 'category', 'key', 'size', 'files', 'status', 'cache_folder', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'snapchat_cache_entries', cols, times=('last_updated_utc', 'last_read_utc'), order='last_updated_utc')
    return ('Offset', ('Last Updated', 'datetime'), ('Last Read', 'datetime'), 'Category', 'Key', ('Size', 'number'), 'Files',
            'Status', 'Cache Folder', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryGoogleMessages(context):
    cols = ['time_utc', 'sent_utc', 'direction', 'kind', 'number', 'conversation', 'text', 'attachments', 'subject', 'read',
            'seen', 'status', 'protocol', 'stored_as', 'conversation_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_messages', cols, times=('time_utc', 'sent_utc'), order='time_utc')
    return ('Offset', ('Received', 'datetime'), ('Sent', 'datetime'), 'Direction', 'Kind', 'Number', 'Conversation', 'Text',
            'Attachments', 'Subject', 'Read', 'Seen', 'Status', 'Protocol', 'Stored As', ('Conversation ID', 'number'),
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryGoogleMessagesConversations(context):
    cols = ['last_message_utc', 'name', 'number', 'snippet', 'last_read_utc', 'participants', 'archived', 'thread_id',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_message_conversations', cols, times=('last_message_utc', 'last_read_utc'),
                      order='last_message_utc')
    return ('Offset', ('Last Message', 'datetime'), 'Name', 'Number', 'Snippet', ('Last Read', 'datetime'),
            ('Participants', 'number'), 'Archived', ('Thread ID', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungAppUsageLog(context):
    cols = ['time', 'event', 'app', 'previous_app', 'second_previous_app', 'third_previous_app', 'battery_percent',
            'screen_on', 'wifi_on', 'data_connected', 'airplane_mode', 'ringer', 'charging_type', 'activity', 'latitude',
            'longitude', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_app_usage_log', cols, times=(), order='time')
    return ('Offset', 'Time (as stored, no time zone)', 'Event (as stored)', 'App', 'Previous App', 'Second Previous App',
            'Third Previous App', ('Battery %', 'number'), 'Screen On', 'Wi-Fi On', 'Mobile Data Connected', 'Airplane Mode',
            'Ringer', 'Charging Type', 'Activity', 'Latitude', 'Longitude', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungGalleryStories(context):
    cols = ['start_utc', 'end_utc', 'title', 'photos_and_videos', 'made_by_user', 'shared', 'created_utc', 'modified_utc',
            'latitude', 'longitude', 'type', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_gallery_stories', cols, times=('start_utc', 'end_utc', 'created_utc', 'modified_utc'),
                      order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Title', ('Photos and Videos', 'number'), 'Made By User',
            'Shared', ('Created', 'datetime'), ('Modified', 'datetime'), 'Latitude', 'Longitude', 'Type', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungGalleryTags(context):
    cols = ['tag_kind', 'tag', 'tag_type', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_gallery_tags', cols, times=(), order='tag_kind')
    return ('Offset', 'Tag Kind', 'Tag', 'Tag Type', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryGoogleContactIndex(context):
    cols = ['name', 'phone_numbers', 'emails', 'nickname', 'organization', 'address', 'note', 'times_contacted', 'starred',
            'updated_utc', 'contact_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_contact_index', cols, times=('updated_utc',), order='name')
    return ('Offset', 'Name', 'Phone Numbers', 'Emails', 'Nickname', 'Organization', 'Address', 'Note',
            ('Times Contacted', 'number'), 'Starred', ('Updated', 'datetime'), ('Contact ID', 'number'), ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungRoutines(context):
    cols = ['name', 'running', 'kind', 'conditions', 'actions', 'manual', 'favorite', 'switched_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_routines', cols, times=('switched_utc',), order='name')
    return ('Offset', 'Name', 'Running', 'Kind', 'Conditions', 'Actions', 'Manual', 'Favorite', ('Switched', 'datetime'),
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryAppSearchIndex(context):
    cols = ['indexed_utc', 'app', 'type', 'name', 'text', 'sender', 'recipient', 'conversation', 'phone', 'email',
            'keywords', 'other_properties', 'uri', 'user', 'copies', 'index_file']
    rows, src = _rows(context, 'app_search_index', cols, times=('indexed_utc',), order='indexed_utc')
    return ('Offset', ('Indexed', 'datetime'), 'App', 'Type', 'Name', 'Text', 'Sender', 'Recipient', 'Conversation', 'Phone',
            'Email', 'Keywords', 'Other Properties', 'URI', ('User', 'number'), ('Copies', 'number'), 'Index File'), rows, src


@artifact_processor
def androidMemoryCalendarEvents(context):
    cols = ['start_utc', 'end_utc', 'title', 'location', 'latitude', 'longitude', 'description', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'calendar_events', cols, times=('start_utc', 'end_utc'), order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Title', 'Location', 'Latitude', 'Longitude', 'Description',
            ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryAllLocations(context):
    cols = ['time_utc', 'latitude', 'longitude', 'kind', 'description', 'from_artifact', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'all_locations', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Latitude', 'Longitude', 'Kind', 'Description', 'From Artifact', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryLauncherShortcuts(context):
    cols = ['title', 'app', 'placement', 'screen', 'cell_x', 'cell_y', 'intent', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'launcher_shortcuts', cols, times=(), order='placement')
    return ('Offset', 'Name', 'App', 'Placement', 'Screen', 'Cell X', 'Cell Y', 'Intent', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWhatsAppContacts(context):
    cols = ['jid', 'number', 'display_name', 'wa_name', 'status', 'status_utc', 'is_whatsapp_user', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_contacts', cols, times=('status_utc',), order='display_name')
    return ('Offset', 'JID', 'Number', 'Name (Address Book)', 'WhatsApp Name', 'About', ('About Set', 'datetime'),
            'Uses WhatsApp', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryEvernoteNotebooks(context):
    cols = ['name', 'stack', 'note_count', 'deleted', 'notebook_guid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_notebooks', cols, times=(), order='name')
    return ('Offset', 'Name', 'Stack', ('Notes', 'number'), 'Deleted', 'Notebook GUID', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryDeviceOwnerProfile(context):
    cols = ['name', 'kind', 'value', 'type', 'custom_label', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'device_owner_profile', cols, times=(), order=None)
    return ('Offset', 'Name', 'Kind', 'Value', 'Type', 'Custom Label', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungCloudSync(context):
    cols = ['data', 'auto_sync', 'syncable', 'app', 'authority', 'network', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_cloud_sync', cols, times=(), order='data')
    return ('Offset', 'Data', 'Auto Sync', 'Syncable', 'App', 'Authority', 'Network', ('Copies', 'number'),'Other Offsets', 'Source'), rows, src
