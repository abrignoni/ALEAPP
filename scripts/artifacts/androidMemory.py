"""Android Memory: records decoded from an Android RAM dump (.bin).

A RAM dump has no file system. The decoding lives in scripts/android_memory/, which reads the dump
once per run and keeps each stage's tables for the artifacts below. Every row carries the byte offset
in the dump it was decoded from, so each value can be checked in a hex viewer.
"""

from datetime import datetime, timezone
from functools import wraps

from scripts import android_memory
from scripts.ilapfuncs import artifact_processor, logfunc

# "paths": the dump is the input itself, given as a single file (-t file, or "single file" in the window). That input
# matches the last part of a pattern against its own name, so the pattern finds the dump there, and in an extraction
# it names a folder that does not exist: the .bin files of a phone's apps are never read. A file under 512 MiB or with
# no Linux kernel in it is refused, and the run log says so.
__artifacts_v2__ = {
    "androidMemorySystemProperties": {
        "name": "Memory - System Properties",
        "description": (
            "Android system properties found as property records in the dump: model, build, serial, SIM operator, time "
            "zone and others, with how many copies of each value were seen."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. That dump's memory is damaged (a large share of the kernel "
            "addresses sampled have a wrong bit), so what these rows hold can be wrong there; the run log says when a "
            "dump is damaged. A property record is accepted only when the rest of its fixed-size value field is "
            "zero-filled, as the property area stores it; text that merely looks like name=value is not reported. A "
            "property can have more than one value when an older record is still in memory. Copies is the number of "
            "records with that name and value; Offset is the first."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "settings",
    },
    "androidMemoryAmEvents": {
        "name": "Memory - Activity Manager Events",
        "description": (
            "Activity Manager binary event-log records (am_*) with their decoded fields and, when a record header was "
            "found in front of the record, its time and the writer's UID or PID."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. That dump's memory is damaged (a large share of the kernel "
            "addresses sampled have a wrong bit), so what these rows hold can be wrong there; the run log says when a "
            "dump is damaged. Records are decoded with the event tag list found in the same dump; a tag missing from it "
            "is read with a short built-in AOSP list. Time is empty when no record header was found in front of the "
            "record, which was the case for half the rows or more on each test dump. A record is found by its tag "
            "number and value types, so a row, most likely one with no Time, can be a chance match: check an "
            "implausible value at its offset."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "androidMemoryProcesses": {
        "name": "Memory - Kernel Process List",
        "description": (
            "Processes in the kernel task list at acquisition, with PID, parent, UID, start time and open file count."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. The kernel structure offsets are calibrated from the dump "
            "itself. Start Time is the kernel's real start time of the process (a different field from Start Since "
            "Boot) added to the boot time, which is worked out from process starts seen in the event log or logd; it is "
            "empty when no such start was found."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "cpu",
    },
    "androidMemoryOpenFiles": {
        "name": "Memory - Kernel Open Files",
        "description": (
            "Files each process had open at acquisition, with the path rebuilt from the kernel's directory entries and "
            "mounts."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Paths are rebuilt by walking dentries and mounts. When the "
            "mounts could not be followed, the path starts at its file system's root, without the mount point; when a "
            "directory entry is not in the dump, the path is empty. Sockets, pipes and other descriptors with no file "
            "name have no path."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "folder",
    },
    "androidMemoryDeviceTimeline": {
        "name": "Memory - Device Timeline",
        "description": (
            "Boot time and newest process start derived from the kernel and the logs."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Boot time is the kernel's real start time of the anchored "
            "processes subtracted from their wall-clock start; Source says which log supplied the anchor."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "clock",
    },
    # ahead of every other artifact that reads the databases: its full record search then serves them all
    "androidMemoryCarvedRecords": {
        "name": "Memory - Carved App Records",
        "description": (
            "Records of app databases that were only partly in RAM, carved from anywhere in memory by each table's own "
            "layout: database, table and the record's values."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. For a database whose pages were not all in RAM, its table "
            "definitions (CREATE TABLE), when found in RAM, give each table's column count, types and NOT NULL columns. "
            "Records with that layout are searched in all memory that can hold them (not pages of complete files or of "
            "files that are not databases), and kept only if they decode in full with real text. Selecting this "
            "artifact searches every such table with 8 to 100 columns, which took about 7 to 8 minutes on the two test "
            "dumps that reach this step; without it, only the tables other artifacts read are searched. Library tables "
            "shared by many apps, and tables whose columns are mostly untyped, are not searched. A record that fits "
            "several tables is given to one in a fixed order; Also In lists other databases with the same table layout, "
            "which a record may belong to instead. A record is matched by layout, so it can be a chance match. Records "
            "that fit an artifact (messages, calls, notes...) also appear there. Copies is the number of places in the "
            "dump it was found."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "database",
    },
    "androidMemoryBootShutdown": {
        "name": "Memory - Boot and Shutdown",
        "description": (
            "Restart reasons, boot-completion times, shutdown requests and earlier restarts found in memory."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Rows from system property records are the values in memory, "
            "some of which Android keeps across reboots; Item describes the property, whose own name is in Evidence. "
            "Rows marked 'text found in memory' are text matches, not decoded records: a boot_completed_time value, a "
            "reset_reason on a kernel command line, or a 'Last boot reason' line. Which boot a text match belongs to is "
            "not established. Reset-reason codes are the vendor's own and are reported as found, not interpreted. Rows "
            "from the Samsung Routines log (routine.db, table routine_history) are its entries for Android's "
            "boot-completed broadcast, so they also give earlier restarts; entries within a minute of each other are "
            "one row. Hits counts the copies or entries seen."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "power",
    },
    "androidMemoryNetworkConnections": {
        "name": "Memory - Network Connections",
        "description": (
            "Internet sockets each process had open at acquisition: protocol, local and remote address and port, and TCP "
            "state (like netstat)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from the kernel: each socket among a process's open files "
            "is followed to its struct sock, whose address and port fields are decoded. Field positions are found by "
            "voting on the dump's own sockets. Protocol is taken from the socket type (stream shown as TCP, datagram as "
            "UDP), and State is given for TCP only. Only IPv4 and IPv6 sockets are listed; the log gives the count of "
            "other kinds (unix, netlink...). A remote address of 0.0.0.0 or :: means none (listening or unconnected). "
            "An IPv6 socket's addresses are empty when where this kernel keeps them was not found; its family and ports "
            "are still read."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "network",
    },
    "androidMemoryKernelLog": {
        "name": "Memory - Kernel Log (dmesg)",
        "description": (
            "Kernel log lines in Samsung's text format found in memory: uptime, level, CPU, process, PID and message."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. The format is <level>[uptime] [cpu:process:pid] message. A line "
            "is kept only when it is part of a run of 8 or more lines that follow each other in the dump with no gap. "
            "Such a run is cut where it goes on in a memory page that is not shown to follow, so Run Lines can be less "
            "than 8: such a line rests on a run that crosses an unproven page edge. Uptime is seconds since the boot "
            "that wrote the line, not a date. Run Offset is the first line of the part of the run, after that cut, that "
            "the line is in. Lines of an earlier boot can be present, and which boot wrote a line is not established. A "
            "line with the same uptime, CPU, process, PID and text found again is listed once, with the first copy's "
            "Run Offset; Copies is the number of places in the dump it was found. Kernel logs in any other format are "
            "not read."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "terminal",
    },
    "androidMemoryAppSettings": {
        "name": "Memory - App Settings (shared_prefs)",
        "description": (
            "Values in the apps' settings files (Android SharedPreferences) that were cached in RAM: app, file, setting "
            "name, type and value."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Files are rebuilt from the kernel page cache, including files "
            "no app had open (found through each file system's list of cached inodes). The XML format is Android's own, "
            "so it is read the same way for any app; Android binary XML (ABX) is decoded too. Value As Time is a UTC "
            "reading of numbers that fall between 2010 and 2035 as Unix seconds or milliseconds - a reading, not proof "
            "the value is a time. File Complete is 0 when pages of the file were missing; only entries before the gap "
            "are listed. No settings file read on the test dumps had a page missing."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "sliders",
    },
    "androidMemoryPhotoVaultMedia": {
        "name": "Memory - Photo Vault Media",
        "description": (
            "Items stored in a photo vault app (Private Photo Vault, com.enchantedcloud.photovault): vault file, "
            "thumbnail, album, type, width and height, created, deleted and favourite flags, and whether the item is in "
            "the main or the decoy vault."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from the vault's database (ppv.db, table MediaFile) "
            "rebuilt from memory, or carved by the table's own layout from anywhere in RAM. The table's encryption_key "
            "column is not listed. Album and Vault come from the Album table: Vault is 'decoy vault' when the bucket's "
            "name contains decoy, else 'main vault'; what the app does with each was not checked. Rows come from the "
            "database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "lock",
    },
    "androidMemoryPhotoVaultAlbums": {
        "name": "Memory - Photo Vault Albums",
        "description": (
            "Albums of a photo vault app (Private Photo Vault), including those of the decoy vault (a bucket with decoy "
            "in its name)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from the vault's database (ppv.db, table Album) rebuilt "
            "from memory or carved by table layout. Rows come from the database rebuilt from RAM, its loose SQLite "
            "pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "lock",
    },
    "androidMemoryInstagramTimeInApp": {
        "name": "Memory - Instagram Time In App",
        "description": (
            "Intervals Instagram recorded in its time_in_app database: start and end time, start and end uptime, and "
            "event codes."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from Instagram's time_in_app_<user id>.db rebuilt from "
            "memory (or its pages carved from RAM). Start and end are the wall-clock times Instagram stored (Unix "
            "seconds, UTC). Start and end event are Instagram's own codes, reported as stored; their meanings are not "
            "established. On the one test dump with rows, all but one of 1,097 had the same start and end second, so a "
            "row is not shown to be a period of use. Start and End Uptime are the stored start_uptime and end_uptime "
            "values; their unit is not established. Rows come from the database rebuilt from RAM, its loose SQLite "
            "pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "clock",
    },
    "androidMemoryZelloHistory": {
        "name": "Memory - Zello History",
        "description": (
            "Zello (walkie-talkie app) message history: voice and text messages, contact, direction, time and length."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from Zello's history database (table items) rebuilt from "
            "memory or carved from RAM. Time is as stored (milliseconds, UTC). Type is Zello's own code, shown as "
            "stored. Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the "
            "table's layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead "
            "log. Where the file a page or record belongs to is not known, its layout and values alone decided. Copies "
            "is the number of places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "radio",
    },
    "androidMemoryEvernoteNotes": {
        "name": "Memory - Evernote Notes",
        "description": (
            "Evernote notes: title, created and updated times, notebook, author, place and location."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from Evernote's account database "
            "(user<id>-<time>-Evernote.db, table notes) rebuilt from memory or carved from RAM. The one note on the "
            "test dumps had no author, place or coordinates, so those columns have not been run on real values. Rows "
            "come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: "
            "Source says which, and marks a row from an older or uncommitted part of the write-ahead log. Where the "
            "file a page or record belongs to is not known, its layout and values alone decided. Copies is the number "
            "of places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "book-open",
    },
    "androidMemoryEvernoteAttachments": {
        "name": "Memory - Evernote Attachments",
        "description": (
            "Files attached to Evernote notes: file name, type, size, camera make and model, location."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from Evernote's account database (table resources) rebuilt "
            "from memory or carved from RAM. The attachments on the test dumps had no time or coordinates, so those "
            "columns have not been run on real values. Note GUID links each attachment to Evernote Notes. Rows come "
            "from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source "
            "says which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a "
            "page or record belongs to is not known, its layout and values alone decided. Copies is the number of "
            "places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "paperclip",
    },
    "androidMemoryEvernoteMessages": {
        "name": "Memory - Evernote Messages",
        "description": (
            "Evernote work-chat and note-sharing messages: time, thread, sender and body."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from Evernote's account database (table messages) rebuilt "
            "from memory or carved from RAM. Sender names come from the same database's identities table, when present. "
            "Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's "
            "layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead log. Where "
            "the file a page or record belongs to is not known, its layout and values alone decided. Copies is the "
            "number of places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "androidMemoryEvernoteIdentities": {
        "name": "Memory - Evernote Contacts",
        "description": (
            "People known to the Evernote account (sharing and messaging): user ID, name, contact and type."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from Evernote's account database (table identities) "
            "rebuilt from memory or carved from RAM. Contact type is Evernote's own code, reported as stored. Blocked "
            "Timestamp held a value on rows with Blocked 0, so it is not shown to be when a contact was blocked. Rows "
            "come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: "
            "Source says which, and marks a row from an older or uncommitted part of the write-ahead log. Where the "
            "file a page or record belongs to is not known, its layout and values alone decided. Copies is the number "
            "of places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "androidMemoryPhotoVaultImports": {
        "name": "Memory - Photo Vault Imports",
        "description": (
            "Phone media the photo vault app last imported, matched by id to Android's media catalog: original path, "
            "MIME type, size, and the catalog's added and taken times."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. The vault keeps the Android media links of its last successful "
            "import in its settings (APP_PREFERENCES.xml, lastSuccessfullyImportedFileList: "
            "content://media/external/images/media/<id>). Each id is looked up in the media catalog rows read from RAM "
            "(files table, by row id), whichever of its databases the row came from; when several share an id, the one "
            "found most often is shown, so check the path against the link. Pairing an import with a vault item (Photo "
            "Vault Media) is not stored by the app; import order, size and dimensions can support it."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "download",
    },
    "androidMemoryRecentAppScreenshots": {
        "name": "Memory - Recent App Screenshots",
        "description": (
            "Screenshots Android kept of recently used apps for the app switcher (task snapshots), with the app, the "
            "task's last_time_moved, and the snapshot details."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from files cached in RAM: "
            "/data/system_ce/<user>/snapshots/<task id>.jpg and _reduced.jpg (the screenshots), <task id>.proto "
            "(orientation, windowing mode, and on Android 10+ the top activity) and recent_tasks/<task id>_task.xml "
            "(activity, uid, last_time_moved, calling_package). When neither names the app, Activity Manager events "
            "with the same task id are used (App From). Pages of a screenshot missing from RAM are filled with zeros, "
            "and SHA-256 is of the bytes as rebuilt. No test dump had a screenshot with a missing page or a task named "
            "only by Activity Manager events. Tasks with a record or details but no screenshot in RAM are listed too."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "smartphone",
    },
    "androidMemoryClipboard": {
        "name": "Memory - Clipboard (Samsung)",
        "description": (
            "Items of the Samsung clipboard history: kind (text, image, HTML, link...), content, the item's time, the "
            "caller UID stored with it, its position in the history, and for images the image file and whether it was in "
            "RAM."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from files cached in RAM: /data/clipboard/<id>/clip (or "
            "/data/semclipboard/ on newer phones), one serialized Java object per item, and clips.info, the history "
            "list (position 1 = newest). Copied is the item's mTimestamp. In History 'no' means the item's file was in "
            "RAM but the copy of the history list in RAM does not name it. The items on the test dumps were all images "
            "with the system UID as caller, so the other kinds have not been run on real rows. Caller UID 1000 is "
            "Android's system UID (AOSP Process.SYSTEM_UID)."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "clipboard",
    },
    "androidMemoryNotificationLog": {
        "name": "Memory - Notification Log",
        "description": (
            "Android's own log of notifications: when each was posted, clicked, removed or dismissed, by which app, with "
            "its notification ID, tag, category and how long it was shown."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/notification_log.db (table log; AOSP "
            "android-11.0.0_r1 NotificationUsageStats.SQLiteLog, deletes rows older than one week, HORIZON_MS) and its "
            "journal: rebuilt from the page cache, carved from SQLite pages in RAM, or carved by the table's layout "
            "(record search). Event codes 1-4 = posted, clicked, removed, dismissed (EVENT_TYPE_POST, _CLICK, _REMOVE, "
            "_DISMISS in the same class). Time Since Posted is posttime_ms as stored: for every event other than a post "
            "AOSP writes the milliseconds since the notification was posted "
            "(SingleNotificationStats.getCurrentPosttimeMs), not a date. Key is user|app|notification id|tag|uid. Shown "
            "and expanded times are in milliseconds. The test dumps held posted and removed events only. Rows come from "
            "the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "bell",
    },
    "androidMemoryInstalledApps": {
        "name": "Memory - Installed Apps",
        "description": (
            "Apps installed on the device and their state for each user: app uid, signing class, installed for the user, "
            "enabled or disabled, stopped, never launched, hidden, suspended, and how it was installed."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from files cached in RAM: /data/system/packages.list (one "
            "line per installed package: uid, data folder, signing class; 'third-party' = the class is default or "
            "untrusted, so not signed with a platform key, which includes preinstalled apps signed with another key), "
            "/data/system/users/<user>/package-restrictions.xml (per-user state; Never Launched is the stored nl "
            "attribute; Install Reason 'user' is PackageManager.INSTALL_REASON_USER) and, when in RAM, "
            "/data/system/packages.xml (version code, first install and last update times, installer). User is empty "
            "for a package whose per-user file was not in RAM. Those files hold the app id; for a user other than 0, "
            "UID is user * 100000 + app id."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "package",
    },
    "androidMemoryDeviceUsers": {
        "name": "Memory - Device Users",
        "description": (
            "Users of the device: name, when the user was created and last logged in, and the build it last logged in on."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/users/<user>.xml cached in RAM. Flags is "
            "Android's user flag mask (for example 19 = primary, admin, initialized: UserInfo.FLAG_PRIMARY 1, "
            "FLAG_ADMIN 2, FLAG_INITIALIZED 0x10, AOSP android-13.0.0_r1). User Serial Number is Android's number for "
            "the user, not a device serial. Created was empty on the test dumps."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "androidMemoryAppUsageStats": {
        "name": "Memory - App Usage Stats",
        "description": (
            "Per-app usage totals for each daily, weekly, monthly and yearly interval: last time the app was active, "
            "time in the foreground, number of launches, time visible and time running a foreground service."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from Android's usage statistics files cached in RAM: "
            "/data/system/usagestats/<user>/<interval>/<begin ms> (XML, Android 9 and older) or "
            "/data/system_ce/<user>/usagestats/<interval>/<begin ms> (protobuf, Android 10+; on Android 12+ package "
            "names come from the mappings file in the same folder, and a package missing from it, or every package when "
            "that file was not in RAM, shows as <token n>; which format a file has is read from the file itself). Times "
            "are stored as offsets from the interval's begin time (the file name). Only files whose pages are all in "
            "RAM are read; apps with no use in the interval are left out. The Android 10 and 11 format has not been run "
            "on real files."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "bar-chart-2",
    },
    "androidMemoryUsageEvents": {
        "name": "Memory - Activity Events (Android Usage Stats)",
        "description": (
            "Timed events from Android's own usage statistics files (not Digital Wellbeing): activities resumed, paused "
            "and stopped, notifications, shortcuts, screen on and off, keyguard shown and hidden, device startup and "
            "shutdown, app standby changes."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from the event log of the usage statistics interval files "
            "cached in RAM (see App Usage Stats). Class is the activity or service; Task Root Package is the app whose "
            "task the activity ran in (Android 10+). The stored standby value packs the bucket and the reason (AOSP "
            "android-13.0.0_r1 UsageEvents.Event.getAppStandbyBucket and getStandbyReason): Standby Bucket is the upper "
            "16 bits (5 exempted, 10 active, 20 working set, 30 frequent, 40 rare, 45 restricted, 50 never) and Standby "
            "Reason the lower 16, as stored. Events were read from one file of one test dump (Android 13). App Usage "
            "Events (Digital Wellbeing) is a different source: Samsung Digital Wellbeing's own database."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "androidMemoryGraphicsStats": {
        "name": "Memory - Daily App Graphics Stats",
        "description": (
            "Apps that drew on screen, per day: package, version code, the file's stats start and end, and frame counts, "
            "from Android's graphics statistics."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/graphicsstats/<day "
            "ms>/<package>/<version>/total files cached in RAM (protobuf: package, version code, stats start and end, "
            "frame summary). Stats Start and Stats End are the file's stats start and end, as stored. Days are UTC "
            "midnight."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "bar-chart",
    },
    "androidMemoryBrowserHistory": {
        "name": "Memory - Browser History (Chromium)",
        "description": (
            "Web pages in Chromium browsing history: URL, title, last visit, visit and typed counts; and pages the "
            "browser kept a favicon for."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from any database named History, Cookies or Favicons that "
            "holds Chromium's tables, in any app's folder. Source names the file, and so the app, when it is known. "
            "Chromium stores times as microseconds since 1601. Table urls of History (one row per URL); Table "
            "icon_mapping of Favicons gives pages that had a favicon, whether or not a urls row was found for them "
            "(Kind: page with favicon). Rows come from the database rebuilt from RAM, its loose SQLite pages or records "
            "that fit the table's layout: Source says which, and marks a row from an older or uncommitted part of the "
            "write-ahead log. Where the file a page or record belongs to is not known, its layout and values alone "
            "decided. Copies is the number of places in the dump the row was found; Other Offsets lists up to 10 of the "
            "others. No rows were read for it from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "globe",
    },
    "androidMemoryBrowserVisits": {
        "name": "Memory - Browser Visits (Chromium)",
        "description": (
            "Each visit to a web page in Chromium browsing history: time, URL, title, how the page was reached (typed, "
            "link, reload, redirect...) and the stored visit duration."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from any database named History, Cookies or Favicons that "
            "holds Chromium's tables, in any app's folder. Source names the file, and so the app, when it is known. "
            "Chromium stores times as microseconds since 1601. Table visits of History; URL and Title come from the "
            "urls row with the same id in the same file. Transition is Chromium's page transition (core type and "
            "qualifiers). Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the "
            "table's layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead "
            "log. Where the file a page or record belongs to is not known, its layout and values alone decided. Copies "
            "is the number of places in the dump the row was found; Other Offsets lists up to 10 of the others. No rows "
            "were read for it from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "globe",
    },
    "androidMemoryBrowserSearches": {
        "name": "Memory - Browser Searches (Chromium)",
        "description": (
            "Search terms recorded in a Chromium browser's history (table keyword_search_terms)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from any database named History, Cookies or Favicons that "
            "holds Chromium's tables, in any app's folder. Source names the file, and so the app, when it is known. "
            "Chromium stores times as microseconds since 1601. Table keyword_search_terms of History; URL ID is the "
            "urls row of the results page. Rows come from the database rebuilt from RAM, its loose SQLite pages or "
            "records that fit the table's layout: Source says which, and marks a row from an older or uncommitted part "
            "of the write-ahead log. Where the file a page or record belongs to is not known, its layout and values "
            "alone decided. Copies is the number of places in the dump the row was found; Other Offsets lists up to 10 "
            "of the others. No rows were read for it from any of the three test dumps, so it has not been run on real "
            "rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "search",
    },
    "androidMemoryBrowserDownloads": {
        "name": "Memory - Browser Downloads (Chromium)",
        "description": (
            "Files downloaded in a Chromium browser: where saved, from which URL and page, size, state and times."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from any database named History, Cookies or Favicons that "
            "holds Chromium's tables, in any app's folder. Source names the file, and so the app, when it is known. "
            "Chromium stores times as microseconds since 1601. Table downloads of History; URL is the first URL of the "
            "download's chain (downloads_url_chains) in the same file. Rows come from the database rebuilt from RAM, "
            "its loose SQLite pages or records that fit the table's layout: Source says which, and marks a row from an "
            "older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, "
            "its layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others. No rows were read for it from any of the three test dumps, so it has "
            "not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "download",
    },
    "androidMemoryBrowserCookies": {
        "name": "Memory - Browser Cookies (Chromium)",
        "description": (
            "Cookies stored by Chromium browsers and app web views: site, name, value, created, last accessed and expiry."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from any database named History, Cookies or Favicons that "
            "holds Chromium's tables, in any app's folder. Source names the file, and so the app, when it is known. "
            "Chromium stores times as microseconds since 1601. Table cookies of Cookies (app_webview/Default/Cookies "
            "for web views inside apps). Rows come from the database rebuilt from RAM, its loose SQLite pages or "
            "records that fit the table's layout: Source says which, and marks a row from an older or uncommitted part "
            "of the write-ahead log. Where the file a page or record belongs to is not known, its layout and values "
            "alone decided. Copies is the number of places in the dump the row was found; Other Offsets lists up to 10 "
            "of the others. No rows were read for it from any of the three test dumps, so it has not been run on real "
            "rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "globe",
    },
    "androidMemoryPushMessages": {
        "name": "Memory - Push Messages (FCM)",
        "description": (
            "Push messages (Firebase Cloud Messaging) in Google Play services' queue: app, two stored times, the data "
            "the app's server sent (often a notification's title and text or the sender), collapse key and message id."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from Google Play services' LevelDB store "
            "/data/data/com.google.android.gms/files/fcm_queued_messages.ldb (log and table files cached in RAM; "
            "Snappy-compressed blocks are decompressed). Each value is a protobuf message decoded by field number. No "
            "published description of this format was found; the field meanings below were worked out from the test "
            "phones' data and are not established, the two times included: 1 queued time; 2 the message (3 sender id, 5 "
            "app, 6 collapse key, 7 data pairs, 9 message id, 17 time to live, 18 sent time). Text lists data values "
            "whose key names a title, body, message, sender..., including inside JSON values. Offset is where the log "
            "record (write batch) or table block holding the message starts. Rows with the same app, message id and "
            "queued time are listed once, and an entry the app has since taken from the queue is not told apart; Copies "
            "is the number of places in the dump it was found."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "inbox",
    },
    "androidMemoryCommandLines": {
        "name": "Memory - Process Command Lines",
        "description": (
            "The command line of user processes found in the dump (the full app or service name and its arguments), read "
            "from each process's own memory."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Kernel structure offsets are worked out from the dump itself, "
            "without symbols. task_struct -> mm_struct; arg_start..arg_end is read through the process's page tables "
            "(arm64, 4 KiB pages; the RAM physical base is chosen as the one under which command lines read as text). "
            "Arguments Read 'no' = the arguments could not be read (for example swapped out to zram, or not in the "
            "dump) or did not read as text; 'in part' = the end of them could not be read, or they are longer than the "
            "4,096 bytes read; it did not occur on the test dumps. The run log says how many page table entries of the "
            "processes are of swapped-out pages (a page shared by several processes counts once for each). Comm is the "
            "kernel's 15-character name."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "terminal",
    },
    "androidMemoryProcessMappedFiles": {
        "name": "Memory - Process Mapped Files",
        "description": (
            "Files outside the system partitions mapped into each running process: app packages and libraries under "
            "/data, databases' shared-memory files, downloaded or extracted code, data files."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Kernel structure offsets are worked out from the dump itself, "
            "without symbols. Each process's memory areas (mm_struct -> vm_area_struct list, kernels before 6.1) are "
            "walked, and the file's path comes from its directory entry and mount as in Kernel Open Files. One row per "
            "process and file, leaving out files under /system, /vendor, /product, /apex, /dev and other system "
            "locations, and /data folders Android itself fills (dalvik-cache, resource-cache, misc/apexdata, "
            "misc/shared_relro, system/package_cache). Mapped Size is the sum of the mappings' lengths. Permissions "
            "lists each distinct r/w/x and s(hared)/p(rivate) combination, and is empty when the field that holds them "
            "was not found in the dump; First Address is the lowest mapping address. Offset is the first vm_area_struct "
            "found for the file in that process."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "file",
    },
    "androidMemoryRemovableStorage": {
        "name": "Memory - Removable Storage",
        "description": (
            "SD cards and USB drives mounted on the phone when the dump was taken: mount point, device and file system."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from the kernel's mount records. Listed are mounts where "
            "Android's volume daemon puts removable storage: /mnt/media_rw, /mnt/expand and /mnt/runtime/<view> or "
            "/storage with the volume's name, or a /dev/block/vold/public: device (AOSP android-14.0.0_r1, system/vold "
            "PublicVolume.cpp and PrivateVolume.cpp). A mount is seen only when a process had a file on it open or "
            "mapped, so a card or drive nothing was using is not listed. Kernel structure offsets are worked out from "
            "the dump itself, without symbols. No rows were read for it from any of the three test dumps, so it has not "
            "been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "hard-drive",
    },
    "androidMemoryCachedNames": {
        "name": "Memory - Cached File Names",
        "description": (
            "File and folder names in the kernel's name cache for the ext4 and f2fs file systems that had an open file, "
            "including names with no file behind them (looked up, created or deleted)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Kernel structure offsets are worked out from the dump itself, "
            "without symbols. Directory dentries' child lists (d_subdirs / d_child) are walked from each file system's "
            "root. Kind 'no file (negative entry)': the dentry has no inode, so the name was looked up, created or "
            "deleted and no file exists under it now. Size is the inode size of regular files. In Page Cache = the "
            "file's contents are among Rebuilt Files. File System is the mount point of the partition walked."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "folder",
    },
    "androidMemoryNotificationHistory": {
        "name": "Memory - Notification History",
        "description": (
            "Notifications kept in Android's notification history (Android 11+): app, posted time, title, text, channel "
            "and conversation."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from "
            "/data/system_ce/<user>/notification_history/history/<ms> files whose pages are all in RAM "
            "(NotificationHistoryProto: string pool, then one entry per notification; package, channel and conversation "
            "are given as text or as an index into the string pool, counted from 1). File Started is the file's name "
            "(ms). For the notification log of older Android versions see Notification Log. No rows were read for it "
            "from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "bell",
    },
    "androidMemoryNotificationChannels": {
        "name": "Memory - Notification Channels",
        "description": (
            "Each app's notification channels and settings: channel name and group, importance (and the importance the "
            "app set), blocked, fields the user changed, sound, vibration, badge; deleted channels with their deletion "
            "time (Android 13+). Apps known to the notification manager with no channel are listed once."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/notification_policy.xml cached in RAM "
            "(text XML on the Android 9 test dump, binary XML on the Android 13 one). Blocked = importance none for the "
            "channel or the app, or a blocked channel group. User Changed decodes the channel's locked mask "
            "(NotificationChannel USER_LOCKED_* bits; other bits shown in hex); for an app listed with no channel it is "
            "the app's own mask (importance or bubbles; PreferencesHelper.LockableAppFields, android-13.0.0_r1). "
            "Deleted Time is shown when the file stores one. User is the app uid divided by 100000."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "bell",
    },
    "androidMemoryNotificationAccess": {
        "name": "Memory - Notification Access & Do Not Disturb",
        "description": (
            "Apps with notification access (notification listeners), the notification assistant, apps with Do Not "
            "Disturb access, Do Not Disturb settings and rules, snoozed notifications and notification delegates."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/notification_policy.xml cached in RAM. "
            "For the three access settings, Enabled 'yes' means the entry is in the approved list (primary or "
            "secondary), and 'no' that it is in user_set_services, or the older user_set, and not in the approved list "
            "now; the file does not say who set it or when. For a Do Not Disturb rule and a delegate, Enabled is the "
            "entry's own value. Newer Android versions keep the Do Not Disturb manual rule in the file at all times, so "
            "its presence does not show Do Not Disturb was on. Device Default = the entry is in the device's default "
            "list. Time is a rule's creationTime or the stored time of a snoozed notification, read as Unix "
            "milliseconds. No test dump held a snoozed notification, so those rows have not been run on real data. A "
            "delegate may post notifications on behalf of the app."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "bell",
    },
    "androidMemoryAppOps": {
        "name": "Memory - App Ops (Permission Use)",
        "description": (
            "For each app and protected operation (camera, microphone, location, contacts, SMS, call log, clipboard, "
            "...): the mode (allowed, denied, foreground only) and the last time the app used it or was refused, with "
            "how long and whether the app was on screen, in the background or acting through a proxy app."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/appops.xml cached in RAM (text XML up to "
            "Android 11, binary XML from Android 12). Op names are AppOpsManager op codes as named in AOSP. Sensitive "
            "marks the operations in this tool's own list (location, camera, microphone, contacts, SMS, call log and "
            "similar); it is not an Android flag. Uid State is the app's state at the access (top = on screen). Mode "
            "'not stored' means the file gives no mode, so the operation's own default applies. Access Via names the "
            "stored op flags as AOSP does (self, trusted proxy, untrusted proxy, trusted proxied, untrusted proxied); "
            "Proxy Package is the stored proxy package, which can be present with no flag. Rows marked (uid mode) are "
            "modes set for a whole uid. Android 9 and older store one time per operation; Android 10+ one per app "
            "state. Android delays an ordinary write by 30 minutes and a fast write by 10 seconds, and writes a pending "
            "change at shutdown (AOSP android-13.0.0_r1 AppOpsService), so the newest uses may not be in it. Times are "
            "read as Unix milliseconds, UTC. Rows were produced on the Android 13 test dump only; the older format has "
            "not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "shield",
    },
    "androidMemoryAppOpEvents": {
        "name": "Memory - App Op Access Log",
        "description": (
            "Uses of the operations Android keeps a timed history for (camera, microphone, location and others): app, "
            "time, how it was accessed and, when stored, the duration, from the discrete access history (Android 12+)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/appops/discrete/<ms>tl files cached in "
            "RAM (binary XML: uid, package, op, attribution tag, then one entry per access: note time, duration, uid "
            "state, op flags, proxy). On Android 13 AOSP keeps them for 7 days by default, and a device setting can "
            "raise this to at most 30 days (AOSP android-13.0.0_r1 DiscreteRegistry, DEFAULT_ and "
            "MAXIMUM_DISCRETE_HISTORY_CUTOFF). Op names as in App Ops (Permission Use). Times are read as Unix "
            "milliseconds, UTC. The 6 rows on the test dumps held no duration or proxy."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "shield",
    },
    "androidMemoryRuntimePermissions": {
        "name": "Memory - Runtime Permissions",
        "description": (
            "Runtime permissions of each app (camera, microphone, location, contacts, SMS, storage, ...): granted or "
            "denied, and a reading of the stored flags as who decided (user, one-time, device policy, system, role, "
            "granted by default, auto-revoked because the app was unused)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from runtime-permissions.xml cached in RAM: "
            "/data/system/users/<user>/ (Android 10 and older) or /data/misc_de/<user>/apexdata/com.android.permission/ "
            "(Android 11+). Flags are PackageManager FLAG_PERMISSION_* bits (stored in hex). AOSP runtime permissions "
            "an app requested are listed when the file holding them was in RAM; other permissions only when a flag is "
            "set. Decided By is the first flag set in this order: auto-revoked, one-time, device policy, system, role, "
            "user, granted by default; it is empty when none is. A shared-user entry is listed with its shared user "
            "name in App. Rows were produced on the Android 13 test dump only, so the older path has not been run on "
            "real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "shield-check",
    },
    "androidMemoryBluetooth": {
        "name": "Memory - Bluetooth Devices",
        "description": (
            "The phone's Bluetooth adapter (name, address) and the devices it knows: name, address, type, device class, "
            "paired, time stamp, services."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/misc/bluedroid/bt_config.conf and its backup "
            "bt_config.bak cached in RAM (text, one section per device address). Paired = the section holds a link key "
            "or an LE key; keys are not shown. Time Stamp is the stored Timestamp value, read as Unix seconds. In Files "
            "says which of the two files held the device: a device only in bt_config.bak was not in the bt_config.conf "
            "found in RAM. For a device in both files, the values shown are those of bt_config.conf. No test dump held "
            "a device section (only the adapter's), so device rows have not been run on real data."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "bluetooth",
    },
    "androidMemoryAndroidSettings": {
        "name": "Memory - Android Settings",
        "description": (
            "Android system settings (global, system, secure and others): value, the app that last set it and the "
            "default value. Note names what some settings control, such as device name, accessibility services, default "
            "SMS app, USB debugging, location mode and screen lock message."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/users/<user>/settings_<namespace>.xml "
            "cached in RAM (text XML, or binary XML on Android 12+). Set By Package is the app that last wrote the "
            "value. Note names the setting; read Value for its state. Changed From Default = the value differs from the "
            "default stored with it. Within one settings file, a higher Id was assigned later: Android gives a setting "
            "the next id when its value, default, package, tag or default-from-system flag changes, not when an "
            "unchanged value is written again (AOSP android-13.0.0_r1 SettingsState); ids of different files are not "
            "comparable. Value As Time is a reading of numeric values that fall in a plausible date range, not proof "
            "that the value is a time."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "settings",
    },
    "androidMemoryScheduledJobs": {
        "name": "Memory - Scheduled Jobs",
        "description": (
            "Background jobs apps have scheduled with Android JobScheduler: app, service, how often, constraints "
            "(network, charging, idle), and the last successful and failed run."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/job/jobs.xml cached in RAM (persisted "
            "jobs only). Source Package is the stored sourcePackageName; it equals App unless the job was scheduled on "
            "another app's behalf. Extras are the values the app stored with the job. Times are read as Unix "
            "milliseconds, UTC."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "calendar",
    },
    "androidMemoryDeviceAdmins": {
        "name": "Memory - Device Admins & Owners",
        "description": (
            "Device admin apps and the policies they use (wipe data, reset password, force lock, disable camera ...), "
            "device-wide policy settings, and the device or profile owner (management apps)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from /data/system/device_policies.xml and "
            "/data/system/device_owner_2.xml cached in RAM. Policies decodes the admin's policy flags (DeviceAdminInfo "
            "USES_POLICY_* bits). No test dump held a device or profile owner, so those rows have not been run on real "
            "data."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "shield-lock",
    },
    "androidMemoryWifiConfig": {
        "name": "Memory - Wi-Fi Networks (Config Store)",
        "description": (
            "Saved Wi-Fi networks with their security and password, the app that added or last changed each, whether it "
            "ever connected and its status; the phone's hotspot name and password; Passpoint providers."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from WifiConfigStore.xml and WifiConfigStoreSoftAp.xml "
            "cached in RAM (/data/misc/wifi/ on Android 10 and older, /data/misc/apexdata/com.android.wifi/ and "
            "/data/misc_ce/<user>/apexdata/com.android.wifi/ on Android 11+). Security is the allowed key management of "
            "a saved network, or the hotspot's SecurityType. A Wi-Fi settings row lists the store's own settings in "
            "Other. Rows were produced on the Android 13 test dump only. For networks saved in Samsung's own database "
            "see Wi-Fi Networks."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "wifi",
    },
    "androidMemorySimInfo": {
        "name": "Memory - SIM Cards",
        "description": (
            "Subscriptions (SIM cards and eSIM profiles) in the phone's telephony database: ICCID, slot, name, phone "
            "number, IMSI, carrier (MCC/MNC), country, eSIM."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Telephony provider database "
            "(/data/user_de/<user>/com.android.providers.telephony/databases/telephony.db, table siminfo). Slot is the "
            "stored sim_id; -1 is SubscriptionManager.INVALID_SIM_SLOT_INDEX. Rows come from the database rebuilt from "
            "RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a row "
            "from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is "
            "not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "smartphone",
    },
    "androidMemoryDownloadManager": {
        "name": "Memory - Download Manager",
        "description": (
            "Files downloaded through Android DownloadManager (by browsers and apps): URL, where saved, title, type, "
            "size, status, last modified, the stored notification package."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Download provider database (com.android.providers.downloads "
            "downloads.db, table downloads). Status is DownloadManager's status code; Notification Package and Deleted "
            "are the notificationpackage and deleted columns as stored (Deleted was 0 in every test row). Times are "
            "read as Unix milliseconds, UTC. Rows come from the database rebuilt from RAM, its loose SQLite pages or "
            "records that fit the table's layout: Source says which, and marks a row from an older or uncommitted part "
            "of the write-ahead log. Where the file a page or record belongs to is not known, its layout and values "
            "alone decided. Copies is the number of places in the dump the row was found; Other Offsets lists up to 10 "
            "of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "download",
    },
    "androidMemoryLockSettings": {
        "name": "Memory - Lock Settings",
        "description": (
            "Lock screen settings: lock type (none, pattern, PIN, password), whether the lock screen is disabled, trust "
            "agents (Smart Lock), lockout."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Lock settings database (/data/system/locksettings.db, table "
            "locksettings: name, user, value). Meaning names what a known setting controls, so read Value for its "
            "state; password history hashes and salt, when present, are listed as stored; the lock type value is "
            "DevicePolicyManager's password quality. Android also stores the credential type with the synthetic "
            "password (/data/system_de/<user>/spblob/<handle>.pwd, not read here), and for those credentials that file "
            "decides the lock type; the stored quality is used only to tell PIN from password (AOSP "
            "LockSettingsService.getCredentialTypeInternal, android-13.0.0_r1). Rows come from the database rebuilt "
            "from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a "
            "row from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to "
            "is not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "lock",
    },
    "androidMemoryGmailThreads": {
        "name": "Memory - Gmail Threads",
        "description": (
            "Gmail conversations kept on the phone: a time from the thread's summary, subject, senders, snippet, labels "
            "(inbox, sent, spam, trash, unread, categories) and message ids."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Gmail database (com.google.android.gm "
            "databases/bigTopDataDB.<n>, table items). Each thread's summary (item_summary_proto) is decoded without "
            "its .proto definition: thread subject, snippet and time (field 4, read as Unix milliseconds; what it marks "
            "is not established); per message the sender, labels and Message-ID header. Labels starting with ^ that are "
            "not known are left out. Only threads whose row was in RAM are listed. The field numbers were mapped from "
            "the Android 9 test dump, the only one with rows. Rows come from the database rebuilt from RAM, its loose "
            "SQLite pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "mail",
    },
    "androidMemoryGmailAttachments": {
        "name": "Memory - Gmail Attachments",
        "description": (
            "Attachments of Gmail messages: file name, download URL, when the message synced, and the message and thread "
            "subject when their rows are in RAM."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Gmail database (bigTopDataDB.<n>, table "
            "item_message_attachments, linked through item_messages to items in the same database file). Rows come from "
            "the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "paperclip",
    },
    "androidMemoryBrowserAutofill": {
        "name": "Memory - Browser Autofill (Chromium)",
        "description": (
            "Values typed into web forms that a Chromium browser saved for autofill: field name, value, times used, "
            "first and last use."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Chromium Web Data database (Chrome, Samsung Internet, app web "
            "views; table autofill). Times are Unix seconds. Rows come from the database rebuilt from RAM, its loose "
            "SQLite pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others. No rows were read for it from any of the three test dumps, so it has "
            "not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "edit",
    },
    "androidMemoryBrowserAutofillProfiles": {
        "name": "Memory - Browser Autofill Addresses (Chromium)",
        "description": (
            "Addresses saved in a Chromium browser for autofill: name, e-mail, phone, company, street, city, state, zip, "
            "country, times used."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Chromium Web Data database (tables autofill_profiles, with "
            "autofill_profile_names, _emails and _phones joined on guid in the same file). Card numbers are not read. "
            "Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's "
            "layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead log. Where "
            "the file a page or record belongs to is not known, its layout and values alone decided. Copies is the "
            "number of places in the dump the row was found; Other Offsets lists up to 10 of the others. No rows were "
            "read for it from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "address-book",
    },
    "androidMemoryMms": {
        "name": "Memory - MMS Messages",
        "description": (
            "MMS (picture and group) messages: time, received or sent, from and to, subject, content type, size, read, "
            "thread, SIM."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Telephony provider database (mmssms.db, table pdu, with addr "
            "for From and To: address types 137 from, 151 to, 130 cc, 129 bcc, joined by message id in the same file). "
            "To lists the to, cc and bcc addresses together. Times are Unix seconds. The text and pictures are in the "
            "part table and app_parts files, not read here. Rows come from the database rebuilt from RAM, its loose "
            "SQLite pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "androidMemorySamsungMessages": {
        "name": "Memory - Samsung Messages",
        "description": (
            "Messages listed by Samsung Messages: time, received or sent, SMS or MMS, address, text, read, whether the "
            "message is in the app's recycle bin and since when, conversation."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Messages database (com.samsung.android.messaging "
            "message_content.db, table messages). Direction and Kind read box 100 as received and 102 as sent, type 10 "
            "as SMS and 12 as MMS: on the Android 13 test dump 53 SMS and 6 MMS rows paired with mmssms.db rows and the "
            "direction agreed in all 59. Other codes are shown as numbers. Text comes from the SMS row named in Stored "
            "As (content://sms/<id>) when that row is in RAM (matched by row id only, so with more than one mmssms.db "
            "in RAM it can come from the other one), otherwise from Samsung's own parts table in the same database "
            "(text parts, joined by message id). A text part whose message row was not recovered is listed on its own, "
            "with Stored As saying so and no time; no test dump produced such a row. Times are read as Unix "
            "milliseconds, UTC. Conversation is the conversation's name or last snippet. Rows come from the database "
            "rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and "
            "marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or record "
            "belongs to is not known, its layout and values alone decided. Copies is the number of places in the dump "
            "the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "androidMemoryPrivacyDashboard": {
        "name": "Memory - Samsung Privacy Dashboard",
        "description": (
            "Permission uses (location, camera, microphone, contacts, call log, phone, nearby devices ...) recorded for "
            "Samsung Privacy dashboard: time, app, permission group, operation, background or not, through which app."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Privacy dashboard database "
            "(com.samsung.android.privacydashboard permission_db, table permissionAccessInformations). Operation codes "
            "are named as AOSP op codes; on the Android 13 test dump the names fit the permission group in 193 of 198 "
            "rows. A row carved by table layout can be an older access or hold text from another record: the other 5 "
            "rows had a Permission Group that is not a group name. Times are read as Unix milliseconds, UTC. Rows come "
            "from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source "
            "says which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a "
            "page or record belongs to is not known, its layout and values alone decided. Copies is the number of "
            "places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "eye",
    },
    "androidMemoryPlayStoreApps": {
        "name": "Memory - Play Store Apps",
        "description": (
            "Apps in the Google Play Store's local app state table: title, package, Google account, first download, "
            "install request, last update, install reason, the app that requested it, referrer."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Play Store database (com.android.vending localappstate.db, "
            "table appstate). Install reason is the Play Store's own label, shown as stored (for example restore_vpa, "
            "early_update, unknown). Times are read as Unix milliseconds, UTC. Rows come from the database rebuilt from "
            "RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a row "
            "from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is "
            "not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "shopping-bag",
    },
    "androidMemoryGooglePhotosLocal": {
        "name": "Memory - Google Photos - Media on Device",
        "description": (
            "Photos and videos on the phone as Google Photos knows them: taken time and time zone, file path and folder, "
            "type, size, dimensions, location, the owner package, whether it is in the camera folder, hidden, favourite, "
            "trashed, and when it was first backed up."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Google Photos database (com.google.android.apps.photos "
            "gphotos0.db, table local_media). Saved By is owner_package_name. Type codes 1, 2 and 3 are shown as photo, "
            "video and animation and the time zone offset is read as milliseconds; neither reading is sourced. Rows "
            "come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: "
            "Source says which, and marks a row from an older or uncommitted part of the write-ahead log. Where the "
            "file a page or record belongs to is not known, its layout and values alone decided. Copies is the number "
            "of places in the dump the row was found; Other Offsets lists up to 10 of the others. No rows were read for "
            "it from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "image",
    },
    "androidMemoryGooglePhotosRemote": {
        "name": "Memory - Google Photos - Media in Cloud",
        "description": (
            "Photos and videos in the Google Photos account, as the app's database lists them: taken time, file name, "
            "type, size, dimensions, location (and location Google inferred), caption, number of faces, the app that "
            "saved it, upload time, shared, archived, trashed, and the media key and URL."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Google Photos database (com.google.android.apps.photos "
            "gphotos0.db, table remote_media). Type codes 1, 2 and 3 are shown as photo, video and animation and the "
            "time zone offset is read as milliseconds; neither reading is sourced. Rows come from the database rebuilt "
            "from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a "
            "row from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to "
            "is not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others. No rows were read for it from any of the three test "
            "dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "cloud",
    },
    "androidMemoryKeystoreKeys": {
        "name": "Memory - Android Keystore Keys",
        "description": (
            "Cryptographic keys apps and the system created in the Android Keystore: alias, owner (app UID and user, or "
            "a system namespace), two stored dates, algorithm, key size, purposes, whether using the key needs the lock "
            "screen or biometrics, and origin. The key material itself is not in this table and is not shown."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Keystore 2 database (/data/misc/keystore/persistent.sqlite, "
            "Android 12 and later: tables keyentry, keyparameter, keymetadata). Properties are KeyMint tags (Algorithm, "
            "Key Size, Purpose, User Secure ID / No Auth Required, Auth Timeout, Unlocked Device Required, Origin). Two "
            "dates are shown, both read as Unix ms: Keystore Date is the keymetadata entry with tag 0 of the key, and "
            "KeyMint Creation Tag is the key's own CREATION_DATETIME tag. On the test dump they agreed within a second "
            "for 110 of 112 keys; for the other 2 the KeyMint tag read as a date after 2080, so it is not always a Unix "
            "time. What tag 0 holds was not confirmed in AOSP source. App UID is the app's number within the user "
            "(match it to the package with the Installed Apps artifacts). Rows come from the database rebuilt from RAM, "
            "its loose SQLite pages or records that fit the table's layout: Source says which, and marks a row from an "
            "older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, "
            "its layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "key",
    },
    "androidMemoryPlayProtect": {
        "name": "Memory - Play Protect Scanned Apps",
        "description": (
            "Records of Google Play Protect's verdict cache: a key read as an APK's SHA-256 and a time read as the time "
            "of the check."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Play Store database (com.android.vending verify_apps.db, table "
            "package_verdict_cache), for each user whose database was found. The key is 64 hexadecimal characters and "
            "the time is field 2 of the record, read as Unix milliseconds; neither reading is documented. App is filled "
            "where Google Play services' app digests (App APK Digests) hold the same SHA-256, otherwise compare it with "
            "the APKs of installed or downloaded apps. Other Fields lists the record's remaining protobuf fields as "
            "stored; their meaning is not documented, so they are not named. No test dump held both tables, so App has "
            "never been filled. Rows come from the database rebuilt from RAM, its loose SQLite pages or records that "
            "fit the table's layout: Source says which, and marks a row from an older or uncommitted part of the "
            "write-ahead log. Where the file a page or record belongs to is not known, its layout and values alone "
            "decided. Copies is the number of places in the dump the row was found; Other Offsets lists up to 10 of the "
            "others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "shield",
    },
    "androidMemoryPlayStoreLibrary": {
        "name": "Memory - Play Store Library",
        "description": (
            "Apps and items in the Google account's Play Store library (table ownership): account, item, type, purchase "
            "time, subscription."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Play Store database (com.android.vending library.db, table "
            "ownership). Doc Type 1 is shown as app, and every such item on the test dump was a package name; other "
            "values are shown as numbers. No test row was a subscription. Times are read as Unix milliseconds, UTC. "
            "Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's "
            "layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead log. Where "
            "the file a page or record belongs to is not known, its layout and values alone decided. Copies is the "
            "number of places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "shopping-bag",
    },
    "androidMemoryPlayStoreInstallRequests": {
        "name": "Memory - Play Store Install Requests",
        "description": (
            "Install and update requests queued in the Google Play Store: app title and package, reason (single_install, "
            "auto_update, bulk_update, restore ...), Google account, state and two times."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Play Store database (com.android.vending install_queue.db, "
            "table install_requests). Title, Account and the two times are read by field number from the request's data "
            "(a protobuf message Google does not document), and Title can differ from the title in Play Store Apps. "
            "What the two times mark is not established: Request Time 1 is field 1 and Request Time 2 is field 2.20, "
            "both Unix ms. Reason is the Play Store's own label and State its own number, as stored. Rows come from the "
            "database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "download",
    },
    "androidMemoryBluetoothBonded": {
        "name": "Memory - Bluetooth Paired Devices (Samsung)",
        "description": (
            "Devices in the Samsung Bluetooth database's bonddevice table: address, name, device class, bond state, time "
            "stamps, services."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Bluetooth database "
            "(/data/user_de/<user>/com.android.bluetooth/databases/bonddevice.db, table bonddevice). Device Class "
            "decodes the major class of the Bluetooth class of device. Bond State is shown as stored; its meaning is "
            "not established. Time Stamp and Date are as stored by the Bluetooth app (milliseconds). For bt_config.conf "
            "see Bluetooth Devices. Rows come from the database rebuilt from RAM, its loose SQLite pages or records "
            "that fit the table's layout: Source says which, and marks a row from an older or uncommitted part of the "
            "write-ahead log. Where the file a page or record belongs to is not known, its layout and values alone "
            "decided. Copies is the number of places in the dump the row was found; Other Offsets lists up to 10 of the "
            "others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "bluetooth",
    },
    "androidMemoryBrowserMemorySearches": {
        "name": "Memory - Browser Memory Searches",
        "description": (
            "Web searches held in the memory of browser apps at the time of capture, for each user found (including "
            "Secure Folder and work profiles), with whether each is also in that browser's history read from RAM. A "
            "search in memory but not in that history may have been made in a private / incognito tab or deleted from "
            "history, but other causes are possible (for example its history row was not in RAM, or the page never "
            "finished loading), so a no alone does not show either. Includes text typed into the search box one letter "
            "at a time."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from each browser process's own memory (anonymous memory, "
            "through the process's page tables), including the browser's sandboxed processes; the browsers are the apps "
            "listed in browser_memory.BROWSERS (Chrome, Brave, Edge, Samsung Internet, Firefox, Opera, DuckDuckGo and "
            "others). Search terms are decoded from search URLs (Google, Bing, Brave Search, DuckDuckGo, Yahoo, Ecosia, "
            "Yandex, Baidu, Startpage, Qwant, and site searches on YouTube, Amazon, Wikipedia and other sites). Kind is "
            "read from the engine's URL parameters: 'search run' (Google oq=, the typed text; Brave Search "
            "summary=/conversation=, a results page that was loaded), 'link on a results page' (Google ved=/sa=: "
            "offered, not necessarily opened), 'search box entry or suggestion' (an entry of the search box list: typed "
            "text or a suggestion offered), 'suggestion request (typed text)', 'search page' (another engine's results "
            "URL), 'site search' (a search on a site). Longer Query Starting With This: the longest query of the same "
            "browser and user that begins with this one (the text was typed further, or a suggestion was offered). In "
            "History: yes/no against the history rows of the same browser and user read from RAM; empty when no history "
            "of that browser and user was in RAM, so 'no' is meaningful only when the history was read. Pages of a "
            "process that were swapped out (zram) are not read, and Kind says when a URL runs into a page that is not "
            "in RAM, since its search may then be cut short. Memory holds no time for a search: use the history, "
            "Activity Events and the process start times for when. Copies is the number of places in the dump it was "
            "found. No rows were read for it from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "search",
    },
    "androidMemoryLogd": {
        "name": "Memory - Logcat (logd) Entries",
        "description": (
            "Log entries in logd's record layouts found in the dump: time, priority, tag, message, PID, TID and UID."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. That dump's memory is damaged (a large share of the kernel "
            "addresses sampled have a wrong bit), so what these rows hold can be wrong there; the run log says when a "
            "dump is damaged. Android 7-10 entries are read through logd's own page tables; Android 11+ entries are "
            "read from logd's chunk format wherever it is found, and accepted when three or more chain by sequence "
            "number (entries that reach three only across an unproven page edge are left out: those on one page are "
            "counted in the run log, those on the edge are in Unproven Page Joins), so one can be an older copy or a "
            "chance match: one test dump gave rows dated years apart, some in the future. Buffer is the logd buffer on "
            "Android 7-10; on Android 11+ it is 'text' or 'events', from the shape of the entry. Run on Android 9 and "
            "13 only. Compressed chunks are not read. An entry whose message could not be read is kept only when its "
            "time is no more than an hour before the earliest or after the latest readable entry (on a dump whose "
            "readable entries span years this removes little) and its UID belongs to user 0 or to a user (UID / 100000) "
            "with a process in the dump (users 0 and 1 when the process list was not found). PID Check and Process Now "
            "compare the entry's PID with the kernel process list; PID Check says not checked when that list was not "
            "found. Status is ok when the message was read; otherwise it says why not (a binary event, of which only "
            "am_ events are decoded, in Activity Manager Events; a message swapped out of RAM, or whose page was not in "
            "the dump; a logd notice that entries were dropped). Copies is the number of places in the dump it was "
            "found."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "terminal",
    },
    "androidMemoryCallLog": {
        "name": "Memory - Call Log",
        "description": (
            "Call log rows read from the call log database rebuilt from RAM, carved from its SQLite pages or found by "
            "its table layout."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Carved rows are named with table definitions found in the same "
            "dump. Direction is the stored type named as in CallLog.Calls. Number Location is geocoded_location, a "
            "location for the number, not where the phone was. Times are read as Unix milliseconds, UTC. Rows come from "
            "the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "phone-call",
    },
    "androidMemorySms": {
        "name": "Memory - SMS",
        "description": (
            "SMS rows read from the telephony database rebuilt from RAM, carved from its SQLite pages or found by its "
            "table layout."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Same carving method as Call Log. Direction is the stored type "
            "mapped as in the Android Telephony provider (1 received, 2 sent, 3 draft, 4 outbox, 5 failed, 6 queued). "
            "Times are read as Unix milliseconds, UTC. Rows come from the database rebuilt from RAM, its loose SQLite "
            "pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "androidMemorySamsungMessageLog": {
        "name": "Memory - Samsung Message Log",
        "description": (
            "Rows of Samsung's message log (logs table with message content), read from the database rebuilt from RAM, "
            "carved from its SQLite pages or found by its table layout."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. The text held at most 50 characters on the test dumps. "
            "Direction is the stored type (1 received, 2 sent); it agreed with mmssms.db for all 47 rows that paired on "
            "the Android 13 test dump. Times are read as Unix milliseconds, UTC. Rows come from the database rebuilt "
            "from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a "
            "row from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to "
            "is not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "androidMemoryContacts": {
        "name": "Memory - Contacts",
        "description": (
            "Contact data rows (phone, email, name and other kinds) joined to contact names."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Kind is the mimetype from the mimetypes rows of the same "
            "database (each database numbers its mimetypes itself); a kind shown as a number had no matching mimetype "
            "row in memory, or the copies found disagree. Device Owner is yes for the phone owner's own profile card "
            "(\"Me\"), recognised by its contact id (Android gives profile contacts ids from 9223372034707292160 up) or "
            "by coming from profile.db or Samsung's profile_sa.db, which is treated as the same store (not confirmed "
            "from Samsung's code); the same rows are listed on their own in Device Owner Profile. Data2 Or Phone Label "
            "is data3, the custom label, for a phone row and data2 for other kinds (the given name on a name row). Rows "
            "come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: "
            "Source says which, and marks a row from an older or uncommitted part of the write-ahead log. Where the "
            "file a page or record belongs to is not known, its layout and values alone decided. Copies is the number "
            "of places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "users",
    },
    "androidMemoryWhatsAppMessages": {
        "name": "Memory - WhatsApp Messages",
        "description": (
            "WhatsApp message rows read from msgstore.db rebuilt from RAM, carved from its SQLite pages or found by its "
            "table layout, with the chat JID and group subject where the chat rows were also in memory."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Both the older messages table and the newer message table are "
            "read; only the newer one was run on real rows, and Media Caption comes from the older one. Times are read "
            "as Unix milliseconds, UTC. Chat JID and Subject are filled only when the linked chat and jid rows were in "
            "RAM, in the same database (or loose pages), and all agree. Edited is the latest edit time stored in table "
            "message_edit_info of the same database, by message row id; an edit record whose message was not in RAM has "
            "a row of its own with no text. No test dump held an edit record. Rows come from the database rebuilt from "
            "RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a row "
            "from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is "
            "not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    },
    "androidMemoryWhatsAppChats": {
        "name": "Memory - WhatsApp Chats",
        "description": (
            "WhatsApp chat rows with their JID and subject."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Joined to jid rows of the same database (or of loose pages), "
            "filled only when they all agree. Rows come from the database rebuilt from RAM, its loose SQLite pages or "
            "records that fit the table's layout: Source says which, and marks a row from an older or uncommitted part "
            "of the write-ahead log. Where the file a page or record belongs to is not known, its layout and values "
            "alone decided. Copies is the number of places in the dump the row was found; Other Offsets lists up to 10 "
            "of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    },
    "androidMemoryViberMessages": {
        "name": "Memory - Viber Messages",
        "description": (
            "Viber message rows with the sender resolved through the participants rows."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Sender is filled only when the participant rows were resident, "
            "in the same database (or loose pages), and all agree. Direction is send_type, 0 shown as received and 1 as "
            "sent; the mapping is not sourced. Times are read as Unix milliseconds, UTC. Rows come from the database "
            "rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and "
            "marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or record "
            "belongs to is not known, its layout and values alone decided. Copies is the number of places in the dump "
            "the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-circle",
    },
    "androidMemoryMediaStore": {
        "name": "Memory - MediaStore Files",
        "description": (
            "MediaStore files rows (path, MIME type, size, dates, location), read from the media database rebuilt from "
            "RAM, carved from its SQLite pages or found by its table layout."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. These are rows of a files table: the media provider's "
            "(external.db, internal.db), Samsung's cmh.db or media.db, or a page whose file is not known. They are "
            "index rows, not the media themselves. Added and Modified are read as Unix seconds, other times as "
            "milliseconds, UTC. Rows come from the database rebuilt from RAM, its loose SQLite pages or records that "
            "fit the table's layout: Source says which, and marks a row from an older or uncommitted part of the "
            "write-ahead log. Where the file a page or record belongs to is not known, its layout and values alone "
            "decided. Copies is the number of places in the dump the row was found; Other Offsets lists up to 10 of the "
            "others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "image",
    },
    "androidMemoryAccounts": {
        "name": "Memory - Accounts",
        "description": (
            "Accounts (name and type) from the Android account manager's databases, or from pages with the same table "
            "layout."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. A row whose Source names accounts_ce.db or accounts_de.db is "
            "the account manager's; a row from a page of an unknown file matched by layout only. Times are read as Unix "
            "milliseconds, UTC. The stored password or token column is not shown. Rows come from the database rebuilt "
            "from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a "
            "row from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to "
            "is not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "user",
    },
    "androidMemoryAccountAuthTokens": {
        "name": "Memory - Account Auth Tokens",
        "description": (
            "Sign-in tokens the Android account manager holds for each account, with the token type: the account, and "
            "for types of the form <package>:<40 hex characters>:<type>, the app package, the 40 characters and the rest "
            "(for Google accounts, the OAuth scopes). The tokens themselves are not shown."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. accounts_ce.db (table authtokens, joined to accounts by account "
            "id). A token type of the form <package>:<40 hex characters>:<type> is split; the 40 characters are read as "
            "the SHA-1 of the app's signing certificate, which was not checked against an APK. Other token types are "
            "shown whole. A token type starting EXP: held a number that reads as a Unix time in seconds on the test "
            "dump (Kind 'expiry time', shown in Expires) for the token type that follows EXP:; a listed EXP: row need "
            "not have its token listed. Rows carved from the accounts database's pages can be earlier states of the "
            "table. The token itself is not shown, only its length. Rows come from the database rebuilt from RAM, its "
            "loose SQLite pages or records that fit the table's layout: Source says which, and marks a row from an "
            "older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, "
            "its layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "key",
    },
    "androidMemoryTelegramFilePaths": {
        "name": "Memory - Telegram Saved Files",
        "description": (
            "Where Telegram saved media it downloaded or sent, with the chat it came from: path, file type, Telegram "
            "document id and data centre, chat, message id."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Telegram file_to_path.db (org.telegram.messenger "
            "files/file_to_path.db: tables paths and paths_by_dialog_id, joined by path). Chat is read from the dialog "
            "id as the Telegram Android client encodes it (DialogObject.getPeerDialogId): a user is positive; a group "
            "and a channel or supergroup are both negative, so they cannot be told apart from the id. Secret chats and "
            "folders also have positive ids and are not told apart from users here. Message Type is Telegram's number "
            "as stored. Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the "
            "table's layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead "
            "log. Where the file a page or record belongs to is not known, its layout and values alone decided. Copies "
            "is the number of places in the dump the row was found; Other Offsets lists up to 10 of the others. No rows "
            "were read for it from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "send",
    },
    "androidMemoryAppBadges": {
        "name": "Memory - App Icon Badges",
        "description": (
            "Badge counts Samsung's badge provider stored for app icons; a carved row can be an older copy."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung badge provider (com.sec.android.provider.badge "
            "badge.db, table apps). Badge is badgecount as stored, except that -1 is shown as 'dot (no number)', which "
            "is this parser's reading and not from Samsung's code. Activity is the stored class. Rows come from the "
            "database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "bell-ringing",
    },
    "androidMemorySamsungWeather": {
        "name": "Memory - Samsung Weather Locations",
        "description": (
            "Places the Samsung Weather app and widget showed weather for, with the time of the last update: place, "
            "state, country, coordinates when stored, time zone and the weather then."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Weather (com.sec.android.daemonapp WeatherClock, table "
            "TABLE_WEATHER_INFO). Location Key is COL_WEATHER_KEY as stored. Updated is COL_WEATHER_UPDATE_TIME and "
            "Observed is COL_WEATHER_TIME, read as Unix milliseconds, UTC. Temperature is shown as stored, and its unit "
            "is not read. A stored latitude or longitude of 0 or -1 is left blank. Rows come from the database rebuilt "
            "from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a "
            "row from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to "
            "is not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "cloud",
    },
    "androidMemoryFacebookFeed": {
        "name": "Memory - Facebook Feed Stories",
        "description": (
            "Stories in the Facebook app's news feed database: the feed each belongs to as stored, when it was fetched, "
            "the stored seen state, and the media rows of each story."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Facebook (com.facebook.katana ssus.<Facebook user "
            "id>.android_facebook_newsfeed_db, tables home_stories and home_stories_media joined by dedup key). "
            "Facebook User ID is the number in the database file name, taken to be the account's user id. Story text "
            "and author are not read; Cache File is the stored cache_tree_file_path. Seen is seen_state (1 yes, 0 no). "
            "Fetched is read as Unix milliseconds and Ranked as Unix seconds, UTC. Rows come from the database rebuilt "
            "from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a "
            "row from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to "
            "is not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "news",
    },
    "androidMemoryBoostMobileLines": {
        "name": "Memory - Boost Mobile Lines",
        "description": (
            "Phone lines of the Boost Mobile account signed in on the phone: phone number, status, plan, activation "
            "time, SIM ICCID, IMEI, eSIM, network, ZIP code and device."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Boost Mobile app (com.dish.wireless.boostone infinite-database, "
            "table subscriptions). Times are ISO 8601 text. Rows come from the database rebuilt from RAM, its loose "
            "SQLite pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others. No rows were read for it from any of the three test dumps, so it has "
            "not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "phone",
    },
    "androidMemoryBoostMobileOrders": {
        "name": "Memory - Boost Mobile Orders",
        "description": (
            "Orders of the Boost Mobile account signed in on the phone: time, total, the card's type and last 4 digits, "
            "autopay, billing name, email, phone and address, shipping name and address, and the items."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Boost Mobile app (com.dish.wireless.boostone infinite-database, "
            "table orders). Card Type is the app's code, as stored. Times are ISO 8601 text. Rows come from the "
            "database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others. No rows were read for it from any of "
            "the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "shopping-cart",
    },
    "androidMemorySamsungAppBattery": {
        "name": "Memory - Samsung App Battery Use",
        "description": (
            "Per app and measuring period (minutes to hours), from Samsung Device Care: time in the foreground and "
            "background, CPU, audio, camera and GPS time, network packets, and Samsung's power value."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Device Care (com.sec.android.sdhms sec_batterystats): "
            "one table per app, named by the app's UID; only tables read from the database's own structure are used (a "
            "page or record carved by layout could belong to any app). Condition and State are Samsung's numbers as "
            "stored. Times are durations (h:mm:ss); the ms columns are as stored. App Power is Samsung's app_power "
            "value as stored; its unit is not documented. Rows come from the database rebuilt from RAM, its loose "
            "SQLite pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Copies is the number of places in the dump the row was found; "
            "Other Offsets lists up to 10 of the others. App is named from the process names Samsung's thermal_log and "
            "device-care rows pair with a UID, else from the apps running at capture (their process command lines); an "
            "app that was not running may have no name (match the UID with Installed Apps or another extraction). User "
            "= UID / 100000 (Android's UID range per user, AOSP UserHandle.PER_USER_RANGE). No rows were read for it "
            "from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "battery",
    },
    "androidMemorySamsungAppDaily": {
        "name": "Memory - Samsung App Daily Usage",
        "description": (
            "Per app and day, from Samsung Device Care: screen time, foreground and background time, CPU, audio and GPS "
            "time, and Samsung's Wi-Fi data, mobile data and power values."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Device Care (com.sec.android.sdhms "
            "sec_batterystats_ext): one table per day, named by the day's start time; one row per app UID. Each value "
            "is the sum over Samsung's split by app state and screen state (fg_on_, fg_off_, fg_un_, bg_on_ ...). Wi-Fi "
            "Data, Mobile Data and Power are the sums of Samsung's columns ending _wifi_data, _mobile_data and "
            "_on_power, as stored; their units are not documented. A table is used only when read from the database's "
            "own structure. Two test dumps held day tables with pages missing from RAM, which could not be read. Day "
            "Start is the start of Samsung's measuring day, not midnight. Rows come from the database rebuilt from RAM, "
            "its loose SQLite pages or records that fit the table's layout: Source says which, and marks a row from an "
            "older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, "
            "its layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others. App is named from the process names Samsung's thermal_log and "
            "device-care rows pair with a UID, else from the apps running at capture (their process command lines); an "
            "app that was not running may have no name (match the UID with Installed Apps or another extraction). User "
            "= UID / 100000 (Android's UID range per user, AOSP UserHandle.PER_USER_RANGE). No rows were read for it "
            "from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "battery",
    },
    "androidMemorySamsungScreenPeriods": {
        "name": "Memory - Samsung Screen On-Off Periods",
        "description": (
            "Periods (and days) with the time the screen was on and off and the battery change Samsung stored, from "
            "Samsung Device Care."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Device Care (com.sec.android.sdhms sec_batterystats, "
            "table all: short periods; sec_batterystats_ext, table BATTERYSTATS: days). Battery Delta is Samsung's "
            "batterydelta / battery_delta value as stored; its unit is not documented. Times are read as Unix "
            "milliseconds, UTC. The test dumps gave 5 rows, all days, so short periods and Condition have not been run "
            "on real rows. Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the "
            "table's layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead "
            "log. Where the file a page or record belongs to is not known, its layout and values alone decided. Copies "
            "is the number of places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
    },
    "androidMemorySamsungProcessCPU": {
        "name": "Memory - Samsung Process CPU Log",
        "description": (
            "Processes in Samsung Device Care's CPU log, per logged period: process name, UID, user, PID and the stored "
            "CPU values."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Device Care thermal log (com.sec.android.sdhms "
            "thermal_log, table CPUSTAT). Start and End are read as Unix milliseconds, UTC. CPU is process_usage and "
            "All Processes CPU is cputime, as stored; their unit is not established. Rows come from the database "
            "rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and "
            "marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or record "
            "belongs to is not known, its layout and values alone decided. Copies is the number of places in the dump "
            "the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "cpu",
    },
    "androidMemorySamsungDeviceCareEvents": {
        "name": "Memory - Samsung Overheating and Battery Anomalies",
        "description": (
            "Overheating periods with the apps Samsung recorded for them (and their share), and battery anomalies "
            "Samsung detected with the app."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Device Care (thermal_log table OVERHEAT; "
            "sec_batterystats_ext table ANOMALY). Type is Samsung's number as stored. App for overheating lists the "
            "processes Samsung recorded, each with a number read as its share in percent. Times are read as Unix "
            "milliseconds, UTC. The test dumps gave 2 overheating rows and no anomaly row, so the anomaly columns and "
            "Action have not been run on real rows. Rows come from the database rebuilt from RAM, its loose SQLite "
            "pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "thermometer",
    },
    "androidMemoryWhatsAppLinkPreviews": {
        "name": "Memory - WhatsApp Link Previews",
        "description": (
            "Links sent or received in WhatsApp with the preview WhatsApp showed: URL, page title and description, with "
            "the message, chat, direction and time."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. WhatsApp msgstore.db (table message_text, joined to message by "
            "message row id, and to chat). Times are read as Unix milliseconds, UTC. Rows come from the database "
            "rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and "
            "marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or record "
            "belongs to is not known, its layout and values alone decided. Copies is the number of places in the dump "
            "the row was found; Other Offsets lists up to 10 of the others. No rows were read for it from any of the "
            "three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "link",
    },
    "androidMemoryWhatsAppChannelMessages": {
        "name": "Memory - WhatsApp Channel Messages",
        "description": (
            "Posts of WhatsApp channels (newsletters) stored on the phone: channel, time, text, views, comments and "
            "forwards."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. WhatsApp msgstore.db (table newsletter_message, joined to "
            "message and chat). Times are read as Unix milliseconds, UTC. Rows come from the database rebuilt from RAM, "
            "its loose SQLite pages or records that fit the table's layout: Source says which, and marks a row from an "
            "older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, "
            "its layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others. No rows were read for it from any of the three test dumps, so it has "
            "not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "broadcast",
    },
    "androidMemorySavedPasswordSites": {
        "name": "Memory - Google Password Manager Sites",
        "description": (
            "Websites and apps in Google Play services' password index (table password_index), with the user name. No "
            "password column is read."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Google Play services (com.google.android.gms "
            "chromesync.data_store, table password_index), for each user whose database was found. App sign-ins are "
            "stored as android://<certificate hash>@<package>/; several rows for one site are several saved entries. "
            "Account is the stored account value. Rows come from the database rebuilt from RAM, its loose SQLite pages "
            "or records that fit the table's layout: Source says which, and marks a row from an older or uncommitted "
            "part of the write-ahead log. Where the file a page or record belongs to is not known, its layout and "
            "values alone decided. Copies is the number of places in the dump the row was found; Other Offsets lists up "
            "to 10 of the others. No rows were read for it from any of the three test dumps, so it has not been run on "
            "real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "key",
    },
    "androidMemoryAppDigests": {
        "name": "Memory - App APK Digests",
        "description": (
            "Packages, version codes and APK SHA-256 values recorded by Google Play services; the same hashes are "
            "matched in Play Protect Scanned Apps."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Google Play services (com.google.android.gms gass.db, table "
            "app_info). One row per APK version recorded; a package can have several rows, told apart by Version Code, "
            "so a row does not show that the version is installed. Rows come from the database rebuilt from RAM, its "
            "loose SQLite pages or records that fit the table's layout: Source says which, and marks a row from an "
            "older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, "
            "its layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "hash",
    },
    "androidMemorySnapchatCache": {
        "name": "Memory - Snapchat Cached Media",
        "description": (
            "Media Snapchat stored in its own cache, by category (the cache folder name, for example story_snap, "
            "snap_first_frame, bitmoji_avatar, chat_wallpaper_media): when each entry was last updated and last read, "
            "its size, and its cache key."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Snapchat (com.snapchat.android databases/journal.db: table "
            "journal_entry, with the category from table journal, joined by journal id). Category is the last folder of "
            "the journal's path, or the part of the key after its first dot when the journal row was not found. Last "
            "Updated and Last Read are the entry's last_update_time and last_read_time, read as Unix milliseconds, UTC. "
            "The media itself is not in this database: look for the key in Carved Media or a file system extraction. "
            "Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's "
            "layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead log. Where "
            "the file a page or record belongs to is not known, its layout and values alone decided. Copies is the "
            "number of places in the dump the row was found; Other Offsets lists up to 10 of the others. No rows were "
            "read for it from any of the three test dumps, so it has not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "image",
    },
    "androidMemoryGoogleMessages": {
        "name": "Memory - Google Messages",
        "description": (
            "Messages in Google Messages: the stored received and sent timestamps, direction, SMS or MMS, the number, "
            "the conversation, the text and attachments, read and seen."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Google Messages (com.google.android.apps.messaging "
            "databases/bugle_db: table messages, with the text and attachments from table parts joined by message id, "
            "and the conversation name and number from table conversations). Direction: a message whose sender is the "
            "phone's own participant (sender_id equals self_id) was sent, one with another sender was received, and "
            "Direction is empty when either id is missing. Sent messages can have a Received Timestamp too. Times are "
            "read as Unix milliseconds, UTC. Kind comes from Stored As (content://sms or content://mms); Status and "
            "Protocol are shown as stored. Number is the message's send destination as stored. Number, Conversation and "
            "Subject were empty in all 53 rows of the test dumps, so they have not been run on real values. A text part "
            "whose message row was not recovered is listed on its own, with Stored As saying so. Rows come from the "
            "database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "androidMemoryGoogleMessagesConversations": {
        "name": "Memory - Google Messages Conversations",
        "description": (
            "Conversations in Google Messages: name, number, the last message snippet and its time, when the "
            "conversation was last read, number of participants, archived."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Google Messages (com.google.android.apps.messaging "
            "databases/bugle_db, table conversations). Snippet is snippet_text and Archived is archive_status, as "
            "stored. Times are read as Unix milliseconds, UTC. Rows come from the database rebuilt from RAM, its loose "
            "SQLite pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others. No rows were read for it from any of the three test dumps, so it has "
            "not been run on real rows."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "androidMemorySamsungAppUsageLog": {
        "name": "Memory - Samsung App Usage Log",
        "description": (
            "App events logged by Samsung's device-data service, with the phone's state at that moment: battery, screen, "
            "Wi-Fi, mobile data, airplane mode, ringer, and the three apps stored as used before."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Smart Insights device data (com.samsung.android.app.si "
            "files/databases/DeviceData.db, table CUPADataTable). Time is stored as month-day-year text with no time "
            "zone; it is rewritten as year-month-day and not converted (text in another form is shown unchanged). Event "
            "is shown as stored (1 or 2); their meaning is not documented. In the 260 rows seen, 213 of 238 consecutive "
            "events of the same app alternated between 1 and 2. The previous apps are named from the app table of the "
            "same database (AppInfoTable, by app id). Ringer is read with Android's ringer modes (0 silent, 1 vibrate, "
            "2 normal: AudioManager.RINGER_MODE_*), which is assumed for this Samsung column; Charging Type and "
            "Activity are shown as stored. Latitude and longitude are left blank when the stored value is 0, -1 or out "
            "of range (-312 occurs; its meaning is not documented). Rows come from the database rebuilt from RAM, its "
            "loose SQLite pages or records that fit the table's layout: Source says which, and marks a row from an "
            "older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, "
            "its layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava", "kml"],
        "artifact_icon": "activity",
    },
    "androidMemorySamsungGalleryStories": {
        "name": "Memory - Samsung Gallery Stories",
        "description": (
            "Stories (albums) in Samsung Gallery: title, the time span of the photos and videos, how many there are, the "
            "stored made-by-user flag, shared, and when it was made."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Gallery media database (com.samsung.cmh "
            "databases/cmh.db, table story). Made By User is is_manual as stored (1 yes, 0 no). Start and End are "
            "start_time and end_time. Times are read as Unix milliseconds, UTC. Latitude and longitude are left blank "
            "when 0 is stored. Type is shown as stored. Rows come from the database rebuilt from RAM, its loose SQLite "
            "pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "photo-video",
    },
    "androidMemoryGoogleContactIndex": {
        "name": "Memory - Google Contact Index",
        "description": (
            "Google Play services' search index of the contacts: name, phone numbers and email addresses with their "
            "labels, nickname, organisation, address, note, times contacted, starred."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Google Play services (com.google.android.gms "
            "databases/icing_contacts.db: table contacts, with each phone and email and its label from tables phones "
            "and emails, joined by contact id). It is a separate table kept by Google Play services, so a row here need "
            "not have a match in the contacts read from RAM. Rows come from the database rebuilt from RAM, its loose "
            "SQLite pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "androidMemorySamsungRoutines": {
        "name": "Memory - Samsung Modes and Routines",
        "description": (
            "Modes and routines set up in Samsung Modes and Routines: name, whether it was running, what starts it and "
            "what it does."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Modes and Routines (com.samsung.android.app.routines "
            "databases/routine.db: table routine, with its conditions and actions from tables condition_instance and "
            "action_instance, joined by routine id). Conditions and actions are Samsung's own tags (for example "
            "manual_execute, LifeStyle/DND); 'not' marks a negative condition or action. Only rows read from that "
            "database, its pages, or carved records that fit its table definition are listed; Source says which. Times "
            "are read as Unix milliseconds, UTC. Rows come from the database rebuilt from RAM, its loose SQLite pages "
            "or records that fit the table's layout: Source says which, and marks a row from an older or uncommitted "
            "part of the write-ahead log. Copies is the number of places in the dump the row was found; Other Offsets "
            "lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "toggle-right",
    },
    "androidMemoryAppSearchIndex": {
        "name": "Memory - Google On-Device Search Index",
        "description": (
            "Content apps handed to Google's on-device search index: for example messages, emails, contacts and music, "
            "with their title or subject, text, sender, recipient, conversation, phone numbers and email addresses, and "
            "the time in the index entry."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Google Play services search index (com.google.android.gms "
            "files/AppDataSearch/<index>/cur/ds.docs), read from its pages cached in RAM. Each document is a protobuf "
            "header (the item's URI and a time) followed by a zlib-compressed schema.org Thing (Message, EmailMessage, "
            "Person, MusicRecording ...) whose named properties fill the columns: Name (for an email, its subject), "
            "Text, Sender, Recipient (people's names and addresses), Conversation (isPartOf), Phone, Email and "
            "Keywords. Every other property is in Other Properties. App is the authority of the item's URI (for example "
            "com.google.android.apps.messaging; gmail-ofls was seen only on email documents). Indexed is the header's "
            "field 6, read as Unix milliseconds; that it is the indexing time is this parser's reading. Sender "
            "'participant N' is the stored participant_id. Documents are found by searching the cached file for a URI "
            "followed by a compressed body, so one that does not fit that shape, or whose pages are not in RAM, is not "
            "listed. Identical documents are listed once; Copies is the number of places in the dump they were found."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "search",
    },
    "androidMemoryCalendarEvents": {
        "name": "Memory - Calendar Events",
        "description": (
            "Events in the phone calendar: start and end, title, location (address and coordinates), description, and "
            "the calendar and account they belong to."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Android calendar (com.android.providers.calendar "
            "databases/calendar.db, table Events). Latitude and longitude are stored as integers: on the 2 rows seen "
            "with a location they fit millionths of a degree, and are shown divided by 1,000,000. A stored 0 or -1 is "
            "left blank. Calendar and Calendar Account come from the Calendars table of the same database, by calendar "
            "id, and are blank when that row was not in RAM. Rows come from the database rebuilt from RAM, its loose "
            "SQLite pages or records that fit the table's layout: Source says which, and marks a row from an older or "
            "uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, its "
            "layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "calendar",
    },
    "androidMemoryLauncherShortcuts": {
        "name": "Memory - Home Screen Apps and Shortcuts",
        "description": (
            "Apps and shortcuts placed by the launcher: name, app, its container (home screen, dock, a folder, or as "
            "stored), and the screen and position."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Launcher database (for example com.sec.android.app.launcher "
            "databases/launcher.db, table favorites). App is the package named in the item's intent. Placement decodes "
            "the container: -100 home screen, -101 dock (AOSP Launcher3 LauncherSettings CONTAINER_DESKTOP, "
            "CONTAINER_HOTSEAT), a positive number is the folder the item is in (the folder's own row id). All rows "
            "seen came from Samsung's launcher, for which these labels are not confirmed; its value -102 is shown as "
            "container -102. Screen and Cell X / Y are the page and grid position as stored. Rows come from the "
            "database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "grid",
    },
    "androidMemoryWhatsAppContacts": {
        "name": "Memory - WhatsApp Contacts",
        "description": (
            "Contacts and groups known to WhatsApp and WhatsApp Business: WhatsApp ID, phone number, name in the address "
            "book, WhatsApp name, about text and when it was set, and whether the number uses WhatsApp."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. WhatsApp contacts database (com.whatsapp or com.whatsapp.w4b "
            "databases/wa.db, table wa_contacts). A JID ending @g.us is a group, @broadcast a broadcast list or status. "
            "Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's "
            "layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead log. The "
            "path in Source says whether it was WhatsApp or WhatsApp Business. Where the file a page or record belongs "
            "to is not known, its layout and values alone decided. Copies is the number of places in the dump the row "
            "was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "androidMemoryEvernoteNotebooks": {
        "name": "Memory - Evernote Notebooks",
        "description": (
            "Evernote notebooks: name, stack, number of notes, deleted."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Evernote database (com.evernote "
            "databases/user<id>-...-Evernote.db, table notebooks). Rows come from the database rebuilt from RAM, its "
            "loose SQLite pages or records that fit the table's layout: Source says which, and marks a row from an "
            "older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, "
            "its layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "book",
    },
    "androidMemoryDeviceOwnerProfile": {
        "name": "Memory - Device Owner Profile",
        "description": (
            "The phone owner's own contact card (the profile, or \"Me\" card): name, phone numbers, email addresses, "
            "nickname, organisation, birthday and other details."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Contacts provider profile database "
            "(com.samsung.android.providers.contacts or com.android.providers.contacts databases/profile.db; Samsung "
            "phones may use profile_sa.db), tables raw_contacts and data. A row is the owner's when its raw contact id "
            "is in the range Android reserves for the profile (from 9223372034707292160 up, "
            "ContactsContract.Profile.MIN_ID) or when it comes from profile.db or profile_sa.db, so it is found even "
            "when the copy kept in RAM was a loose page with no file name. Kind is the mimetype from the profile "
            "database's own mimetypes rows; when those were not in RAM the rows of another contacts database in the "
            "dump are used, which can number them differently, and with neither the number is shown; Type decodes "
            "Android's standard type numbers for phone, email, address and event (for example 2 = mobile, 3 = "
            "birthday), other values are shown as stored; Custom Label is free text stored with the entry. Rows come "
            "from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source "
            "says which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a "
            "page or record belongs to is not known, its layout and values alone decided. Copies is the number of "
            "places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user",
    },
    "androidMemorySamsungCloudSync": {
        "name": "Memory - Samsung Cloud Sync Settings",
        "description": (
            "The kinds of data the phone is set to sync to Samsung Cloud (contacts, calendar, gallery, Samsung Notes, "
            "Samsung Pass, Internet ...) and whether automatic sync is on for each."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Samsung Cloud (com.samsung.android.scloud "
            "databases/sync_setting.db, table categories). Auto Sync and Syncable are as stored (1 yes, 0 no); Network "
            "is the stored network_option value, shown as stored; its meaning is not documented. The setting says the "
            "data type was set to sync, not that a sync happened. A data type can appear more than once with different "
            "settings when copies of the database's pages in RAM differ; which copy is newest is not recorded. Only "
            "rows read from that database, its pages, or carved records that fit its table definition are listed; "
            "Source says which. Rows come from the database rebuilt from RAM, its loose SQLite pages or records that "
            "fit the table's layout: Source says which, and marks a row from an older or uncommitted part of the "
            "write-ahead log. Copies is the number of places in the dump the row was found; Other Offsets lists up to "
            "10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "cloud",
    },
    "androidMemoryWifiNetworks": {
        "name": "Memory - Wi-Fi Networks",
        "description": (
            "Saved Wi-Fi networks (Samsung WifiConfigStore.db)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. One row per network and security type. The network key is split "
            "into SSID and security type. Rows come from the database rebuilt from RAM, its loose SQLite pages or "
            "records that fit the table's layout: Source says which, and marks a row from an older or uncommitted part "
            "of the write-ahead log. Where the file a page or record belongs to is not known, its layout and values "
            "alone decided. Copies is the number of places in the dump the row was found; Other Offsets lists up to 10 "
            "of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "wifi",
    },
    "androidMemoryWifiLocations": {
        "name": "Memory - Wi-Fi Locations",
        "description": (
            "Locations Samsung recorded for saved Wi-Fi networks (wifigeofence.db)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Time, Latitude and Longitude are the columns time_major, "
            "latitude_major and longitude_major; the Latest columns are time, latitude and longitude. Times are read as "
            "Unix milliseconds, UTC. A stored 0 or -1 (no location) is left blank. Rows come from the database rebuilt "
            "from RAM, its loose SQLite pages or records that fit the table's layout: Source says which, and marks a "
            "row from an older or uncommitted part of the write-ahead log. Where the file a page or record belongs to "
            "is not known, its layout and values alone decided. Copies is the number of places in the dump the row was "
            "found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "map-pin",
    },
    "androidMemoryWifiToggleHistory": {
        "name": "Memory - Wi-Fi On-Off History",
        "description": (
            "Per app, the times and counts of turning Wi-Fi on and off that Samsung stored (WifiHistory.db)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Time is time_stamp, read as Unix milliseconds, UTC; what sets "
            "it is not documented. The counts are enable_number and disable_number as stored. Rows come from the "
            "database rebuilt from RAM, its loose SQLite pages or records that fit the table's layout: Source says "
            "which, and marks a row from an older or uncommitted part of the write-ahead log. Where the file a page or "
            "record belongs to is not known, its layout and values alone decided. Copies is the number of places in the "
            "dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "toggle-left",
    },
    "androidMemoryAppUsageEvents": {
        "name": "Memory - App Usage Events (Digital Wellbeing)",
        "description": (
            "Usage events kept by Samsung Digital Wellbeing (dwbCommon.db), including device shutdown and startup."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Not the same source as Activity Events (Android Usage Stats), "
            "which reads Android's own usage statistics files. Event is named with Android's UsageEvents codes, which "
            "is assumed for this Samsung table; the stored number is in brackets. Package ID is pkgId as stored and is "
            "not looked up, so a row with no Class Name does not name its app. Times are read as Unix milliseconds, "
            "UTC. Rows come from the database rebuilt from RAM, its loose SQLite pages or records that fit the table's "
            "layout: Source says which, and marks a row from an older or uncommitted part of the write-ahead log. Where "
            "the file a page or record belongs to is not known, its layout and values alone decided. Copies is the "
            "number of places in the dump the row was found; Other Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "activity",
    },
    "androidMemoryDevicePowerHistory": {
        "name": "Memory - Device Power History",
        "description": (
            "Periods of screen-on and screen-off time, with Samsung's power value (sec_batterystats_history)."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Times in milliseconds as stored. All Power is Samsung's "
            "all_power value as stored; its unit is not documented. Rows come from the database rebuilt from RAM, its "
            "loose SQLite pages or records that fit the table's layout: Source says which, and marks a row from an "
            "older or uncommitted part of the write-ahead log. Where the file a page or record belongs to is not known, "
            "its layout and values alone decided. Copies is the number of places in the dump the row was found; Other "
            "Offsets lists up to 10 of the others."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "battery",
    },
    "androidMemoryRebuiltFiles": {
        "name": "Memory - Rebuilt Files",
        "description": (
            "Files whose pages were in the kernel page cache (open files, and closed files found through the inode "
            "cache), rebuilt from their pages in RAM and saved in the rebuilt_from_RAM/files folder beside this report, "
            "by original path."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Each file is put back together from the kernel's record of "
            "which of its pages were in memory (the page cache). Pages that were not in RAM are written as zeros: "
            "Complete is 1 only when every page was found. SHA-256 is of the file as saved. Saved As is relative to "
            "_HTML/Android Memory/rebuilt_from_RAM in the output folder. A file with no page in RAM is listed but not "
            "saved."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "files",
    },
    "androidMemoryRebuiltDatabases": {
        "name": "Memory - Rebuilt Databases",
        "description": (
            "A merged copy of the SQLite databases rebuilt from RAM, saved in the rebuilt_from_RAM/databases folder "
            "beside this report."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Each copy is the rebuilt database with its header set to "
            "rollback-journal mode, so a viewer does not look for a -wal file, and its page count set to the pages "
            "written. The committed changes in its -wal file are applied only when every page of that log up to its end "
            "was in RAM; otherwise WAL Applied says 'no: part of the WAL was not in RAM' and the newest changes are "
            "missing from the copy. A plain 'no' means no log pages were applied. Pages not in RAM are zeros. SQLite "
            "Check is SQLite's own quick_check of the copy: 'ok', or the first problem (usually a page that was not in "
            "RAM); 303 of the 705 copies from the test dumps were ok. The unmerged files are in Rebuilt Files."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "database",
    },
    "androidMemoryCarvedMedia": {
        "name": "Memory - Carved Media",
        "description": (
            "Photos, images and videos carved from the dump by their file structure, with camera make and model, date "
            "taken and GPS location from EXIF where present."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. That dump's memory is damaged (a large share of the kernel "
            "addresses sampled have a wrong bit), so what these rows hold can be wrong there; the run log says when a "
            "dump is damaged. Each file is found by its signature and followed through its own structure (JPEG markers, "
            "PNG chunk CRCs, GIF blocks, WebP and MP4 box sizes) to its end. RAM keeps files in 4 KB pages that are "
            "often not next to each other. A file that crosses a page edge is listed here only when its pages are shown "
            "to belong together, when the same bytes were also found that way, or, for a complete PNG, when every "
            "unproven edge lies inside a chunk whose CRC matches. It can still be cut short: Status says what was "
            "confirmed. On the test dumps 88% of the carved images with a known size were 192 pixels or smaller on the "
            "longer side, and 9 of 12,779 files had EXIF camera data. None had EXIF GPS data, so those columns have not "
            "been run on real values. Files are saved in the carved_media folder beside this report; identical copies "
            "are counted, not repeated. JPEG, PNG and GIF images that decode and are at least 96 pixels wide and high "
            "are shown in the report. A WebP file is accepted on its stored size alone: 2 of the 3,094 listed from two "
            "test dumps did not decode, and 377 of the 379 from the damaged one. Copies is the number of places in the "
            "dump it was found."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "image",
    },
    "androidMemorySamsungNotes": {
        "name": "Memory - Samsung Notes",
        "description": (
            "Samsung Notes rows (sdoc and text_search tables) with title, text, folder, trash state and times."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from the notes database (sdoc.db, table sdoc) rebuilt from "
            "RAM, carved from its SQLite pages or by its table layout (Table: sdoc, folder names from category_tree); "
            "and from records found by the note's file path (SDocData/<ms>.sdocx), decoded as a SQLite record whose "
            "filePath column starts at that path, with column names from the table definitions in the same dump. "
            "Several versions of one note can appear, one per saved state still in memory. In Trash is yes when the "
            "folder is a trash folder or a recycle-bin time is set. Folder is the folder's name for rows read from "
            "sdoc.db, and the stored category id for the others. Copies is the number of places in the dump it was "
            "found."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "standard",
        "artifact_icon": "notes",
    },
    "androidMemoryInstagramPendingMedia": {
        "name": "Memory - Instagram Pending Media",
        "description": (
            "Photos and videos in Instagram's list of pending uploads: the original file, the stored image file path, "
            "times, caption, upload and target status, and the account."),
        "author": "@charpy4n6, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Read from Instagram's files/<account id>_pending_media.json "
            "(under /data/data or /data/user/<n>), only when every page of the file was in RAM. The run log names a "
            "file that was not read. Instagram does not document this file: each column is the value of the key that "
            "names it (lastUserInteractionTime, time_created, mediaType, originalImageMediaPath, imageFilePath, "
            "caption, serverStatus, targetStatus, share_type), the status words and media type are as stored, and Draft "
            "is yes when is_draft, is_stories_draft or from_drafts is true. Original File is originalImageMediaPath, or "
            "originalVideoMediaPath when that is empty. Times are read as Unix milliseconds, UTC, and Account ID is the "
            "number in the file name. An entry shows the file was in Instagram's pending list, not that it was posted. "
            "The 3 entries seen, all on one test dump, had no caption or location, so those columns have not been run "
            "on real values."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": "all",
        "artifact_icon": "upload",
    },
    "androidMemoryUnprovenPageJoins": {
        "name": "Memory - Unproven Page Joins",
        "description": (
            "Leads to check by hand, not findings: records, log entries, pictures and videos that run across the edge of a "
            "memory page when nothing shows that the two pages belong together. They are left out of the artifacts they "
            "would be in."),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-13",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Android Memory",
        "notes": (
            "Decoded from a physical RAM dump given as a single .bin file, not from a file system. Offset is a byte "
            "position in the dump; for rows read from a settings or other whole file cached in RAM it is the file's "
            "first page in RAM, the same for every row of the file; rows of a database carry the offset of their own "
            "record. A missing record is not evidence that it never existed, and a record found can be an older copy. "
            "What is carved from loose memory and crosses a 4 KB page edge is kept only when the dump shows that the "
            "two pages belong together, or when the same item was also found in one piece (it then counts as a copy); "
            "most of the rest is listed in Unproven Page Joins when that artifact is selected. Run on Samsung dumps of "
            "Android 9 and Android 13 only. When the kernel's process list is not found, as on one of the three test "
            "dumps, app databases are searched for in loose pages only; on that dump just System Properties, Activity "
            "Manager Events, Logcat (logd), Carved Media and Unproven Page Joins had rows, and an artifact left empty "
            "by it reports an error instead of no rows. Memory is kept in 4 KB pages, and two pages side by side in a "
            "dump can belong to unrelated apps. An item that crosses a page edge is taken as one piece when both pages "
            "are consecutive pages of the same cached file, when a process has them one after the other in one memory "
            "area, when the same content was also found whole, or, for a PNG, when every unproven edge of a complete "
            "file lies inside a chunk whose CRC matches. The others that the artifacts would have shown are here; log "
            "entries on one page that only a chain across such an edge vouches for are left out and counted in the run "
            "log. Page Edge is the offset of the first edge that is not proven, and Unproven Edges how many the item "
            "crosses. Text Before Edge and Text After Edge are the item's bytes on each side of it, up to 1,000 each, "
            "with each run of bytes that is not text shown as one dot, and both are empty for pictures and videos: each "
            "side comes from one place in memory or from pages proven to belong together, and only the link between "
            "them is in doubt. Reason says when the kernel's page cache places the pages on either side of an unproven "
            "edge in different files, or in parts of one file that do not follow each other: what is after that edge "
            "then belongs to something else. Size is the item's length in bytes, and Copies is the number of places in "
            "the dump the same bytes were found. Would Be In names the artifact, or the kind of app record; records "
            "left out of the record search say Carved App Records even when that artifact was not selected or another "
            "one would also have shown them. Pictures and videos are saved in the unproven_page_joins folder beside "
            "this report and are not shown here. Times are in Details as text, so these rows are not in the timeline. "
            "Records of tables that no artifact reads are included only when Carved App Records is also selected. When "
            "the process list is not found, no two pages can be shown to follow each other, so what crosses a page edge "
            "is here unless it was also found in one piece or is a complete PNG held by its CRCs. One test dump's "
            "memory is damaged (a large share of the kernel addresses sampled have a wrong bit), so what these rows "
            "hold can be wrong there; the run log says when a dump is damaged."),
        "paths": ("ANDROID_RAM_DUMP/*.bin",),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "link",
    },
}


_STAGE = {
    'androidMemorySystemProperties': 'props',
    'androidMemoryAmEvents': 'events',
    'androidMemoryProcesses': 'kernel',
    'androidMemoryOpenFiles': 'kernel',
    'androidMemoryDeviceTimeline': 'kernel',
    'androidMemoryBootShutdown': ('props', 'sqlite'),
    'androidMemoryNetworkConnections': 'kernel',
    'androidMemoryKernelLog': 'kernel',
    'androidMemoryUnprovenPageJoins': ('props', 'events', 'logd', 'kernel', 'sqlite'),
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
    'androidMemorySimInfo': 'sqlite',
    'androidMemoryDownloadManager': 'sqlite',
    'androidMemoryLockSettings': 'sqlite',
    'androidMemoryGmailThreads': 'sqlite',
    'androidMemoryGmailAttachments': 'sqlite',
    'androidMemoryBrowserAutofill': 'sqlite',
    'androidMemoryBrowserAutofillProfiles': 'sqlite',
    'androidMemoryBrowserCookies': 'sqlite',
    'androidMemoryPushMessages': 'kernel',
    'androidMemoryCommandLines': 'kernel',
    'androidMemoryProcessMappedFiles': 'kernel',
    'androidMemoryRemovableStorage': 'kernel',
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
    'androidMemoryGoogleMessages': 'sqlite',
    'androidMemoryGoogleMessagesConversations': 'sqlite',
    'androidMemorySamsungAppUsageLog': 'sqlite',
    'androidMemorySamsungGalleryStories': 'sqlite',
    'androidMemoryGoogleContactIndex': 'sqlite',
    'androidMemorySamsungRoutines': 'sqlite',
    'androidMemorySnapchatCache': 'sqlite',
    'androidMemorySamsungAppBattery': ('kernel', 'sqlite'),
    'androidMemorySamsungAppDaily': ('kernel', 'sqlite'),
    'androidMemorySamsungScreenPeriods': 'sqlite',
    'androidMemorySamsungProcessCPU': 'sqlite',
    'androidMemorySamsungDeviceCareEvents': 'sqlite',
    'androidMemoryWhatsAppLinkPreviews': 'sqlite',
    'androidMemoryWhatsAppChannelMessages': 'sqlite',
    'androidMemorySavedPasswordSites': 'sqlite',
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
    'androidMemoryDevicePowerHistory': 'sqlite',
    'androidMemoryInstagramPendingMedia': 'kernel',
}


def _time_first(func):
    """The timeline dates a row by its first column, so the first time column goes ahead of the offset. Artifacts
    without a time of their own are not in the timeline."""
    @wraps(func)
    def reordered(context):
        headers, rows, src = func(context)
        at = next((i for i, h in enumerate(headers) if isinstance(h, tuple) and h[1] == 'datetime'), 0)
        if at:
            headers = (headers[at],) + tuple(headers[:at]) + tuple(headers[at + 1:])
            rows = [[r[at], *r[:at], *r[at + 1:]] for r in rows]
        return headers, rows, src
    return reordered


def _time(v):
    if not v:
        return ''
    try:
        t = datetime.fromisoformat(str(v).replace('Z', ''))
        return t.astimezone(timezone.utc) if t.tzinfo else t.replace(tzinfo=timezone.utc)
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


def _rows(context, table, cols, times=(), order=None, app_from_uid=False, optional=False):
    """Rows for one artifact. cols: output columns of the stage table; times: those holding UTC times.
    app_from_uid: fill an empty 'app' column from the 'uid' column with the apps of running processes.
    optional: rows added to another table's, so finding none is not checked for a read that failed."""
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    if not files:
        return [], ''
    if len(files) > 1:
        logfunc('Android Memory: %d RAM dumps found; reading %s' % (len(files), files[0]))
    path = files[0]
    func = context.get_artifact_func_name()
    stage = _STAGE[func]
    dump = android_memory.get(path, *(stage if isinstance(stage, tuple) else (stage,)))
    from scripts.android_memory import artifact_parsers
    out, stages = [], stage if isinstance(stage, tuple) else (stage,)
    names, ia, iu = None, None, None
    if app_from_uid:
        names, ia, iu = _uid_names(dump), cols.index('app') + 1, cols.index('uid') + 1
    for r in dump.rows(table, ['offset_hex'] + cols, order):
        if names is not None and not r[ia]:
            r[ia] = artifact_parsers.app_for_uid(names, r[iu])
        out.append([_time(v) if c in times else v for c, v in zip(['offset_hex'] + cols, r)])
    if not out and not optional:
        dump.check(*stages, table=table)
    return out, path


@artifact_processor
def androidMemorySystemProperties(context):
    rows, src = _rows(context, 'system_properties', ['name', 'value', 'copies'], order='name')
    return ('Offset', 'Property', 'Value', ('Copies', 'number')), rows, src


@artifact_processor
@_time_first
def androidMemoryAmEvents(context):
    cols = ['time_utc', 'event', 'f_user', 'f_pid', 'f_uid', 'f_process', 'f_package', 'f_component',
            'f_reason', 'writer_pid', 'writer_uid', 'values']
    rows, src = _rows(context, 'events', cols, times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'Event', 'User', 'PID', 'UID', 'Process', 'Package',
            'Component', 'Reason', 'Writer PID', 'Writer UID', 'All Values'), rows, src


@artifact_processor
@_time_first
def androidMemoryProcesses(context):
    cols = ['pid', 'ppid', 'uid', 'comm', 'full_name_from_am_proc_start', 'parent_comm', 'start_utc',
            'start_since_boot_s', 'open_fd_count', 'am_proc_start_seen']
    rows, src = _rows(context, 'processes', cols, times=('start_utc',), order='pid')
    return ('Offset', ('PID', 'number'), ('Parent PID', 'number'), ('UID', 'number'), 'Command',
            'Full Name (from am_proc_start)', 'Parent Command', ('Start Time', 'datetime'),
            ('Start Since Boot (s)', 'number'), ('Open Files', 'number'), 'am_proc_start Seen'), rows, src


@artifact_processor
def androidMemoryOpenFiles(context):
    cols = ['pid', 'comm', 'fd', 'path', 'fs_type', 'also_open_in_pids']
    rows, src = _rows(context, 'open_files', cols, order='pid, fd')
    for r in rows:                                           # sockets, pipes...: the walk ends at their own root
        if r[4] == '/' and r[5] in ('sockfs', 'pipefs', 'anon_inodefs', 'dmabuf', 'nsfs'):
            r[4] = ''
    return ('Offset', ('PID', 'number'), 'Command', ('FD', 'number'), 'Path', 'File System',
            'Also Open In PIDs'), rows, src


@artifact_processor
@_time_first
def androidMemoryDeviceTimeline(context):
    rows, src = _rows(context, 'device_timeline', ['time_utc', 'item', 'source'], times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'Item', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryBootShutdown(context):
    cols = ['time_utc', 'item', 'value', 'meaning', 'evidence', 'hits', 'other_offsets']
    rows, src = _rows(context, 'boot_shutdown', cols, times=('time_utc',))
    rows += _rows(context, 'boot_history', cols, times=('time_utc',), order='time_utc', optional=True)[0]
    return ('Offset', ('Time', 'datetime'), 'Item', 'Value', 'Meaning', 'Evidence', ('Hits', 'number'),
            'Other Offsets'), rows, src


@artifact_processor
@_time_first
def androidMemoryLogd(context):
    cols = ['time_utc', 'buffer', 'priority', 'tag', 'message', 'pid', 'tid', 'uid', 'process_now',
            'pid_check', 'status', 'format', 'copies']
    rows, src = _rows(context, 'logd', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Buffer', 'Priority', 'Tag', 'Message', ('PID', 'number'),
            ('TID', 'number'), ('UID', 'number'), 'Process Now', 'PID Check', 'Status', 'Format',
            ('Copies', 'number')), rows, src


@artifact_processor
@_time_first
def androidMemoryCallLog(context):
    cols = ['time_utc', 'number', 'name', 'direction', 'duration_s', 'own_number', 'location', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'call_log', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Number', 'Name', 'Direction', ('Duration (s)', 'number'),
            'Own Number', 'Number Location', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySms(context):
    cols = ['time_utc', 'sent_utc', 'address', 'direction', 'body', 'read', 'thread_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'sms', cols, times=('time_utc', 'sent_utc'), order='time_utc')
    return ('Offset', ('Time', 'datetime'), ('Sent Time', 'datetime'), 'Address', 'Direction', 'Body',
            'Read (as stored)', 'Thread ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungMessageLog(context):
    cols = ['time_utc', 'number', 'name', 'direction', 'text_first_50_chars', 'samsung_logtype', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_message_log', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Number', 'Name', 'Direction', 'Text (first characters)',
            'Log Type (as stored)', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryContacts(context):
    rows, src = _rows(context, 'contact_details', ['contact', 'kind', 'value', 'label', 'device_owner', 'copies', 'other_offsets', 'source'])
    return ('Offset', 'Contact', 'Kind', 'Value', 'Data2 Or Phone Label (as stored)', 'Device Owner', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryWhatsAppMessages(context):
    cols = ['time_utc', 'edited_utc', 'chat_jid', 'chat_subject', 'direction', 'text', 'media_caption', 'status', 'rowid', 'copies',
            'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_messages', cols, times=('time_utc', 'edited_utc'), order='time_utc')
    return ('Offset', ('Time', 'datetime'), ('Edited', 'datetime'), 'Chat JID', 'Chat Subject', 'Direction', 'Text',
            'Media Caption', 'Status (as stored)', 'Message Row ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryWhatsAppChats(context):
    cols = ['chat_jid', 'subject', 'created_utc', 'hidden', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_chats', cols, times=('created_utc',))
    return ('Offset', 'Chat JID', 'Subject', ('Created', 'datetime'), 'Hidden (as stored)',
            ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryViberMessages(context):
    cols = ['time_utc', 'conversation_id', 'direction', 'sender_number', 'sender_name', 'body',
            'description', 'deleted', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'viber_messages', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Conversation ID', 'Direction', 'Sender Number', 'Sender Name',
            'Body', 'Description', 'Deleted (as stored)', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryMediaStore(context):
    cols = ['added_utc', 'modified_utc', 'taken_utc', 'path', 'mime_type', 'size', 'latitude', 'longitude',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'media_files', cols, times=('added_utc', 'modified_utc', 'taken_utc'))
    return ('Offset', ('Added', 'datetime'), ('Modified', 'datetime'), ('Taken', 'datetime'), 'Path',
            'MIME Type', ('Size', 'number'), ('Latitude', 'latitude'), ('Longitude', 'longitude'),
            ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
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
@_time_first
def androidMemoryAccounts(context):
    cols = ['account', 'account_type', 'last_password_entry_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'android_accounts', cols, times=('last_password_entry_utc',), order=None)
    return ('Offset', 'Account', 'Account Type', ('Last Password Entry', 'datetime'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryWifiNetworks(context):
    cols = ['ssid', 'security', 'captive_portal', 'no_internet_expected', 'disable_reason', 'network_score', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'wifi_networks', cols, times=(), order=None)
    return ('Offset', 'SSID', 'Security', ('Captive Portal', 'number'), ('No Internet Expected', 'number'), ('Disable Reason', 'number'), ('Network Score', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryWifiLocations(context):
    cols = ['time_utc', 'ssid', 'bssid', 'latitude', 'longitude', 'latest_time_utc', 'latest_latitude', 'latest_longitude', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'wifi_locations', cols, times=('time_utc', 'latest_time_utc'), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'SSID', 'BSSID', ('Latitude', 'latitude'), ('Longitude', 'longitude'), ('Latest Time', 'datetime'), ('Latest Latitude', 'latitude'), ('Latest Longitude', 'longitude'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryWifiToggleHistory(context):
    cols = ['time_utc', 'package', 'times_enabled', 'times_disabled', 'first_control_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'wifi_toggle_history', cols, times=('time_utc', 'first_control_utc'), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Package', ('Times Enabled', 'number'), ('Times Disabled', 'number'), ('First Control', 'datetime'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryAppUsageEvents(context):
    cols = ['time_utc', 'event', 'package_id', 'class_name', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'app_usage_events', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Event', ('Package ID', 'number'), 'Class Name', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryDevicePowerHistory(context):
    cols = ['start_utc', 'end_utc', 'screen_on_ms', 'screen_off_ms', 'screen_on_count', 'all_power', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'device_power_history', cols, times=('start_utc', 'end_utc'), order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), ('Screen On (ms)', 'number'), ('Screen Off (ms)', 'number'), ('Screen On Count', 'number'), ('All Power (as stored)', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


def _rebuilt(context):
    """The dump and its page-cache map, after the kernel stage. (None, None, path) when there is none."""
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    if not files:
        return None, None, ''
    dump = android_memory.get(files[0], 'kernel')
    if not dump.page_cache:
        dump.check('kernel')
    return dump, dict(dump.page_cache), files[0]


def _rebuilt_folder(context):
    """Where rebuilt files go: beside the artifact's report, apart from the copied input in data."""
    import os
    return os.path.join(str(context.get_report_folder()), 'rebuilt_from_RAM')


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
    base = os.path.join(str(context.get_report_folder()), 'carved_media')
    rows = []
    for r in sorted(media_carve.carve(dump.m, base, dump.media()[0], progress=logfunc),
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
            'Status', 'Decodes', 'Camera Make', 'Camera Model', 'Date Taken (EXIF, no time zone)', ('Latitude', 'latitude'),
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
@_time_first
def androidMemoryInstagramPendingMedia(context):
    cols = ['last_interaction_utc', 'created_utc', 'media_type', 'original_path', 'pending_path', 'caption', 'latitude',
            'longitude', 'server_status', 'target_status', 'share_type', 'draft', 'account_id', 'path']
    rows, src = _rows(context, 'instagram_pending', cols, times=('last_interaction_utc', 'created_utc'),
                      order='last_interaction_utc')
    return ('Offset', ('Last User Interaction', 'datetime'), ('Created', 'datetime'), 'Media Type (as stored)', 'Original File',
            'Image File Path', 'Caption', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Server Status',
            'Target Status', 'Share Type', 'Draft', 'Account ID', 'File'), rows, src


@artifact_processor
@_time_first
def androidMemoryInstagramTimeInApp(context):
    cols = ['start_utc', 'end_utc', 'start_event', 'end_event', 'start_uptime_s', 'end_uptime_s', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'instagram_time_in_app', cols, times=('start_utc', 'end_utc'), order='start_utc')
    for r in rows:
        r.insert(3, int((r[2] - r[1]).total_seconds()) if r[1] and r[2] and not isinstance(r[1], str) else '')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), ('Duration (s)', 'number'), ('Start Event', 'number'),
            ('End Event', 'number'), ('Start Uptime (as stored)', 'number'), ('End Uptime (as stored)', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryZelloHistory(context):
    cols = ['time_utc', 'direction', 'type', 'contact_name', 'author', 'author_full_name', 'duration_ms', 'codec', 'text', 'read', 'message_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'zello_history', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Direction', ('Type', 'number'), 'Contact', 'Author', 'Author Full Name', ('Duration (ms)', 'number'), 'Codec', 'Text', ('Read', 'number'), 'Message ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryEvernoteNotes(context):
    cols = ['created_utc', 'updated_utc', 'title', 'notebook_guid', 'deleted', 'author', 'note_source', 'source_url', 'place_name', 'latitude', 'longitude', 'content_length', 'note_guid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_notes', cols, times=('created_utc', 'updated_utc'), order='created_utc')
    return ('Offset', ('Created', 'datetime'), ('Updated', 'datetime'), 'Title', 'Notebook GUID', 'Deleted', 'Author', 'Note Source', 'Source URL', 'Place', ('Latitude', 'latitude'), ('Longitude', 'longitude'), ('Content Length', 'number'), 'Note GUID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryEvernoteAttachments(context):
    cols = ['note_guid', 'filename', 'mime', 'length', 'width', 'height', 'camera_make', 'camera_model', 'timestamp_utc', 'latitude', 'longitude', 'source_url', 'attachment_guid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_attachments', cols, times=('timestamp_utc',), order='note_guid')
    return ('Offset', 'Note GUID', 'File Name', 'MIME Type', ('Size', 'number'), ('Width', 'number'), ('Height', 'number'), 'Camera Make', 'Camera Model', ('Timestamp', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Source URL', 'Attachment GUID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryEvernoteMessages(context):
    cols = ['sent_utc', 'received_utc', 'thread_id', 'sender_id', 'sender', 'body', 'message_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_messages', cols, times=('sent_utc', 'received_utc'), order='sent_utc')
    return ('Offset', ('Sent', 'datetime'), ('Received', 'datetime'), 'Thread ID', 'Sender ID', 'Sender', 'Body', 'Message ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryEvernoteIdentities(context):
    cols = ['user_id', 'name', 'contact_id', 'contact_type', 'blocked', 'blocked_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_identities', cols, times=('blocked_utc',), order='name')
    return ('Offset', 'User ID', 'Name', 'Contact', 'Contact Type', 'Blocked', ('Blocked Timestamp', 'datetime'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPhotoVaultMedia(context):
    cols = ['created', 'vault_kind', 'album_name', 'file_path', 'thumbnail_path', 'mime_type', 'image_width',
            'image_height', 'is_deleted', 'deleted_time', 'trashed_date', 'is_favourite', 'view_count', 'uid',
            'album_id', 'legacy_file_path', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'vault_media', cols, order='created')
    return ('Offset', 'Created', 'Vault', 'Album', 'Vault File', 'Thumbnail', 'MIME Type', ('Width', 'number'),
            ('Height', 'number'), ('Deleted', 'number'), 'Deleted Time', 'Trashed Date', ('Favourite', 'number'),
            ('View Count', 'number'), 'Item ID', 'Album ID', 'Legacy File Path', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryPhotoVaultAlbums(context):
    cols = ['created', 'vault_kind', 'name', 'bucket_id', 'kind', 'is_deleted', 'deleted_time', 'uid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'vault_albums', cols, order='created')
    return ('Offset', 'Created', 'Vault', 'Album', 'Bucket', ('Kind', 'number'), ('Deleted', 'number'), 'Deleted Time',
            'Album ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryPhotoVaultImports(context):
    import re as _re
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    if not files:
        return ('Offset',), [], ''
    dump = android_memory.get(files[0], 'sqlite')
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
    if not rows:
        dump.check('sqlite', table='app_settings')
    return ('Offset', 'App', ('Import Order', 'number'), 'Media Link', 'Original Path', 'MIME Type', ('Size', 'number'),
            ('Added To Catalog', 'datetime'), ('Taken', 'datetime'), 'Settings File'), rows, files[0]


@artifact_processor
def androidMemoryCarvedRecords(context):
    cols = ['database', 'table', 'columns', 'copies', 'also_in']
    rows, src = _rows(context, 'carved_records', cols, order='database, "table"')
    return ('Offset', 'Database', 'Table', 'Values', ('Copies', 'number'), 'Also In'), rows, src


@artifact_processor
@_time_first
def androidMemoryRecentAppScreenshots(context):
    from scripts.android_memory import page_cache
    from scripts.ilapfuncs import check_in_embedded_media
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    if not files:
        return ('Offset',), [], ''
    dump = android_memory.get(files[0], 'kernel')
    events = android_memory.get(files[0], 'events')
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
    if not rows:
        dump.check('kernel', table='task_snapshots')
    return ('Offset', ('Screenshot', 'media'), ('User', 'number'), ('Task ID', 'number'), 'App', 'Activity', 'App From',
            ('Last Time Moved', 'datetime'), 'Image File', 'Image Kind', ('Width', 'number'), ('Height', 'number'),
            ('Pages', 'number'), ('Pages In RAM', 'number'), 'Orientation', 'Windowing Mode', 'Real Snapshot',
            'Effective UID', 'Calling Package', ('SHA-256', 'hash'), 'Path'), rows, files[0]


@artifact_processor
@_time_first
def androidMemoryClipboard(context):
    cols = ['history_position', 'copied_utc', 'kind', 'content', 'image_path', 'image_in_ram', 'caller_uid',
            'protected', 'clip_id', 'label', 'in_history', 'other_fields', 'clip_file']
    rows, src = _rows(context, 'clipboard', cols, times=('copied_utc',))
    return ('Offset', ('History Position', 'number'), ('Copied', 'datetime'), 'Kind', 'Content', 'Image Path',
            'Image In RAM', ('Caller UID', 'number'), 'Protected', 'Clip ID', 'Label', 'In History', 'Other Fields',
            'Clip File'), rows, src


@artifact_processor
@_time_first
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
            ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryInstalledApps(context):
    cols = ['user', 'package', 'uid', 'kind', 'installed_for_user', 'enabled_state', 'stopped', 'never_launched',
            'hidden', 'suspended', 'install_reason', 'first_install_utc', 'last_update_utc', 'version', 'installer',
            'code_path', 'data_dir', 'debuggable', 'target_sdk', 'disabled_components', 'source']
    rows, src = _rows(context, 'installed_apps', cols, times=('first_install_utc', 'last_update_utc'), order='package')
    return ('Offset', ('User', 'number'), 'Package', ('UID', 'number'), 'Kind', 'Installed For User', 'Enabled State',
            'Stopped', 'Never Launched', 'Hidden', 'Suspended', 'Install Reason', ('First Install', 'datetime'),
            ('Last Update', 'datetime'), 'Version Code', 'Installer', 'Code Path', 'Data Folder', 'Debuggable',
            ('Target SDK', 'number'), ('Disabled Components', 'number'), 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryDeviceUsers(context):
    cols = ['user', 'name', 'created_utc', 'last_logged_in_utc', 'last_logged_in_build', 'flags', 'serial', 'source']
    rows, src = _rows(context, 'device_users', cols, times=('created_utc', 'last_logged_in_utc'), order='user')
    return ('Offset', ('User', 'number'), 'Name', ('Created', 'datetime'), ('Last Logged In', 'datetime'),
            'Last Logged In Build', 'Flags', 'User Serial Number', 'Source'), rows, src


@artifact_processor
@_time_first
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
@_time_first
def androidMemoryUsageEvents(context):
    cols = ['user', 'interval', 'time_utc', 'event', 'package', 'class', 'task_root_package', 'standby_bucket', 'standby_reason',
            'source']
    rows, src = _rows(context, 'usage_stats_events', cols, times=('time_utc',))
    return ('Offset', ('User', 'number'), 'Interval', ('Time', 'datetime'), 'Event', 'Package', 'Class',
            'Task Root Package', ('Standby Bucket', 'number'), ('Standby Reason', 'number'), 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryGraphicsStats(context):
    cols = ['day_utc', 'package', 'version', 'stats_start_utc', 'stats_end_utc', 'frames', 'janky_frames', 'source']
    rows, src = _rows(context, 'graphics_stats', cols, times=('stats_start_utc', 'stats_end_utc'))
    return ('Offset', 'Day', 'Package', 'Version Code', ('Stats Start', 'datetime'), ('Stats End', 'datetime'),
            ('Frames', 'number'), ('Janky Frames', 'number'), 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryBrowserHistory(context):
    cols = ['last_visit_utc', 'url', 'title', 'visit_count', 'typed_count', 'source_table', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_history', cols, times=('last_visit_utc',))
    fav, src2 = _rows(context, 'browser_favicon_pages', ['page_url', 'source_table', 'copies', 'other_offsets', 'source'])
    rows = [r[:1] + ['history'] + r[1:] for r in rows]
    rows += [[r[0], 'page with favicon', '', r[1], '', '', '', r[2], r[3], r[4], r[5]] for r in fav]
    return ('Offset', 'Kind', ('Last Visit', 'datetime'), 'URL', 'Title', ('Visit Count', 'number'),
            ('Typed Count', 'number'), 'Table', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src or src2


@artifact_processor
@_time_first
def androidMemoryBrowserVisits(context):
    cols = ['visit_utc', 'url', 'title', 'transition', 'visit_duration_s', 'from_visit', 'url_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_visits', cols, times=('visit_utc',))
    return ('Offset', ('Visit Time', 'datetime'), 'URL', 'Title', 'Transition', ('Visit Duration (s)', 'number'),
            ('From Visit', 'number'), ('URL ID', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBrowserSearches(context):
    cols = ['term', 'url_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_search_terms', cols)
    return ('Offset', 'Search Term', ('URL ID', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryBrowserDownloads(context):
    cols = ['start_utc', 'end_utc', 'target_path', 'url', 'tab_url', 'referrer', 'mime_type', 'received_bytes',
            'total_bytes', 'state', 'opened', 'last_access_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_downloads', cols, times=('start_utc', 'end_utc', 'last_access_utc'))
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Saved To', 'URL', 'Page URL', 'Referrer',
            'MIME Type', ('Received Bytes', 'number'), ('Total Bytes', 'number'), 'State', 'Opened',
            ('Last Access', 'datetime'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryBrowserCookies(context):
    cols = ['created_utc', 'host', 'name', 'value', 'path', 'last_access_utc', 'expires_utc', 'secure', 'http_only',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_cookies', cols, times=('created_utc', 'last_access_utc', 'expires_utc'))
    return ('Offset', ('Created', 'datetime'), 'Host', 'Name', 'Value', 'Path', ('Last Access', 'datetime'),
            ('Expires', 'datetime'), 'Secure', 'HTTP Only', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryPushMessages(context):
    cols = ['queued_utc', 'sent_utc', 'app', 'text', 'data', 'collapse_key', 'message_id', 'sender_id', 'ttl_s',
            'copies', 'store_file']
    rows, src = _rows(context, 'fcm_messages', cols, times=('queued_utc', 'sent_utc'))
    return ('Offset', ('Queued', 'datetime'), ('Sent', 'datetime'), 'App', 'Text', 'Data', 'Collapse Key',
            'Message ID', 'Sender ID', ('Time To Live (s)', 'number'), ('Copies', 'number'), 'Store File'), rows, src


@artifact_processor
def androidMemoryCommandLines(context):
    cols = ['pid', 'ppid', 'uid', 'comm', 'command_line', 'arguments_read']
    rows, src = _rows(context, 'process_command_lines', cols, order='pid')
    return ('Offset', ('PID', 'number'), ('PPID', 'number'), ('UID', 'number'), 'Comm', 'Command Line',
            'Arguments Read'), rows, src


@artifact_processor
def androidMemoryProcessMappedFiles(context):
    cols = ['pid', 'process', 'uid', 'path', 'mappings', 'size_kb', 'permissions', 'first_address']
    rows, src = _rows(context, 'process_mapped_files', cols)
    return ('Offset', ('PID', 'number'), 'Process', ('UID', 'number'), 'Path', ('Mappings', 'number'),
            ('Mapped Size (KB)', 'number'), 'Permissions', 'First Address'), rows, src


@artifact_processor
def androidMemoryRemovableStorage(context):
    cols = ['mount_point', 'device', 'fs_type', 'mount_namespaces', 'files_seen']
    rows, src = _rows(context, 'removable_storage', cols)
    return ('Offset', 'Mount Point', 'Device', 'File System', ('Mount Namespaces', 'number'),
            ('Files Seen', 'number')), rows, src


@artifact_processor
def androidMemoryCachedNames(context):
    cols = ['path', 'name', 'kind', 'size', 'in_page_cache', 'file_system']
    rows, src = _rows(context, 'cached_names', cols)
    return ('Offset', 'Path', 'Name', 'Kind', ('Size', 'number'), 'In Page Cache', 'File System'), rows, src


@artifact_processor
@_time_first
def androidMemoryNotificationHistory(context):
    cols = ['posted_utc', 'app', 'title', 'text', 'channel_name', 'channel_id', 'conversation_id', 'uid', 'user',
            'file_started_utc', 'source']
    rows, src = _rows(context, 'notification_history', cols, times=('posted_utc', 'file_started_utc'))
    return ('Offset', ('Posted', 'datetime'), 'App', 'Title', 'Text', 'Channel Name', 'Channel ID', 'Conversation ID',
            ('UID', 'number'), ('User', 'number'), ('File Started', 'datetime'), 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryNotificationChannels(context):
    cols = ['user', 'package', 'uid', 'channel_id', 'channel_name', 'description', 'channel_group', 'importance',
            'importance_set_by_app', 'blocked', 'user_changed', 'deleted', 'deleted_utc', 'sound', 'vibration',
            'lights', 'show_badge', 'source']
    rows, src = _rows(context, 'notification_channels', cols, times=('deleted_utc',), order='package')
    return ('Offset', ('User', 'number'), 'App', ('UID', 'number'), 'Channel ID', 'Channel Name', 'Description',
            'Channel Group', 'Importance', 'Importance Set By App', 'Blocked', 'User Changed', 'Deleted',
            ('Deleted Time', 'datetime'), 'Sound', 'Vibration', 'Lights', 'Show Badge', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryNotificationAccess(context):
    cols = ['user', 'setting', 'app', 'component', 'enabled', 'device_default', 'detail', 'time_utc', 'source']
    rows, src = _rows(context, 'notification_access', cols, times=('time_utc',))
    return ('Offset', 'User', 'Setting', 'App', 'Component', 'Enabled', 'Device Default', 'Detail',
            ('Time', 'datetime'), 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryAppOps(context):
    cols = ['last_access_utc', 'package', 'op', 'sensitive', 'mode', 'last_reject_utc', 'duration_s', 'uid_state',
            'access_via', 'proxy_package', 'attribution_tag', 'uid', 'user', 'source']
    rows, src = _rows(context, 'app_ops', cols, times=('last_access_utc', 'last_reject_utc'))
    return ('Offset', ('Last Access', 'datetime'), 'App', 'Op', 'Sensitive', 'Mode', ('Last Rejected', 'datetime'),
            ('Duration (s)', 'number'), 'Uid State', 'Access Via', 'Proxy Package', 'Attribution Tag',
            ('UID', 'number'), 'User', 'Source'), rows, src


@artifact_processor
@_time_first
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
@_time_first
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
@_time_first
def androidMemoryScheduledJobs(context):
    cols = ['package', 'source_package', 'service', 'tag', 'schedule', 'constraints', 'last_successful_run_utc',
            'last_failed_run_utc', 'priority', 'job_id', 'uid', 'user', 'extras', 'source']
    rows, src = _rows(context, 'scheduled_jobs', cols, times=('last_successful_run_utc', 'last_failed_run_utc'),
                      order='package')
    return ('Offset', 'App', 'Source Package', 'Service', 'Tag', 'Schedule', 'Constraints',
            ('Last Successful Run', 'datetime'), ('Last Failed Run', 'datetime'), 'Priority (as stored)', 'Job ID',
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
            'Carrier ID', 'Card ID', 'eSIM', 'Data Roaming', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryDownloadManager(context):
    cols = ['last_modified_utc', 'title', 'url', 'file_path', 'mime_type', 'total_bytes', 'current_bytes', 'status',
            'requested_by', 'uid', 'referer', 'description', 'deleted', 'media_uri', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'download_manager', cols, times=('last_modified_utc',))
    return ('Offset', ('Last Modified', 'datetime'), 'Title', 'URL', 'Saved To', 'MIME Type', ('Total Bytes', 'number'),
            ('Current Bytes', 'number'), 'Status', 'Notification Package', ('UID', 'number'), 'Referer', 'Description',
            'Deleted', 'Media URI', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryLockSettings(context):
    cols = ['user', 'name', 'value', 'meaning', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'lock_settings', cols)
    return ('Offset', ('User', 'number'), 'Name', 'Value', 'Meaning', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryGmailThreads(context):
    cols = ['time_utc', 'subject', 'senders', 'snippet', 'labels', 'messages', 'thread_id', 'message_ids', 'hidden',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'gmail_threads', cols, times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'Subject', 'Senders', 'Snippet', 'Labels', ('Messages', 'number'),
            'Thread ID', 'Message IDs', 'Hidden', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryGmailAttachments(context):
    cols = ['synced_utc', 'file_name', 'subject', 'message_id', 'url', 'message_row_id', 'synced', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'gmail_attachments', cols, times=('synced_utc',))
    return ('Offset', ('Message Synced', 'datetime'), 'File Name', 'Thread Subject', 'Message ID', 'URL',
            ('Message Row', 'number'), 'Synced', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryBrowserAutofill(context):
    cols = ['last_used_utc', 'created_utc', 'field', 'value', 'times_used', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_autofill', cols, times=('last_used_utc', 'created_utc'))
    return ('Offset', ('Last Used', 'datetime'), ('Created', 'datetime'), 'Field', 'Value', ('Times Used', 'number'),
            ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryBrowserAutofillProfiles(context):
    cols = ['modified_utc', 'last_used_utc', 'name', 'email', 'phone', 'company', 'street_address', 'city', 'state',
            'zip', 'country', 'times_used', 'guid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'browser_autofill_profiles', cols, times=('modified_utc', 'last_used_utc'))
    return ('Offset', ('Modified', 'datetime'), ('Last Used', 'datetime'), 'Name', 'E-mail', 'Phone', 'Company',
            'Street Address', 'City', 'State', 'Zip', 'Country', ('Times Used', 'number'), 'GUID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryMms(context):
    cols = ['time_utc', 'sent_utc', 'direction', 'from', 'to', 'subject', 'content_type', 'size', 'read', 'thread_id',
            'message_id', 'sim_imsi', 'created_by', 'content_location', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'mms', cols, times=('time_utc', 'sent_utc'))
    return ('Offset', ('Time', 'datetime'), ('Sent', 'datetime'), 'Direction', 'From', 'To', 'Subject', 'Content Type',
            ('Size', 'number'), 'Read', ('Thread', 'number'), 'Message ID', 'SIM IMSI', 'Created By', 'Content Location',
            ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungMessages(context):
    cols = ['time_utc', 'sent_utc', 'kind', 'direction', 'address', 'text', 'subject', 'read', 'in_recycle_bin',
            'moved_to_bin_utc', 'delivered_utc', 'conversation', 'conversation_id', 'status', 'spam', 'locked', 'favorite',
            'secret', 'sim_imsi', 'stored_as', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_messages', cols, times=('time_utc', 'sent_utc', 'moved_to_bin_utc', 'delivered_utc'))
    return ('Offset', ('Time', 'datetime'), ('Sent', 'datetime'), 'Kind', 'Direction', 'Address', 'Text', 'Subject',
            'Read', 'In Recycle Bin', ('Moved To Bin', 'datetime'), ('Delivered', 'datetime'), 'Conversation',
            ('Conversation ID', 'number'), 'Status (as stored)', 'Spam', 'Locked', 'Favorite', 'Secret', 'SIM IMSI', 'Stored As',
            ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryPrivacyDashboard(context):
    cols = ['time_utc', 'app', 'permission_group', 'op', 'background', 'proxy_app', 'attribution_tag', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'privacy_dashboard', cols, times=('time_utc',))
    return ('Offset', ('Time', 'datetime'), 'App', 'Permission Group', 'Op', 'Background', 'Through App',
            'Attribution Tag', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryPlayStoreApps(context):
    cols = ['first_download_utc', 'title', 'package', 'account', 'install_requested_utc', 'last_update_utc',
            'install_reason', 'requested_by', 'referrer', 'auto_update', 'installer_state', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'play_store_apps', cols,
                      times=('first_download_utc', 'install_requested_utc', 'last_update_utc'))
    return ('Offset', ('First Download', 'datetime'), 'Title', 'Package', 'Account', ('Install Requested', 'datetime'),
            ('Last Update', 'datetime'), 'Install Reason', 'Requested By', 'Referrer', 'Auto Update (as stored)',
            'Installer State (as stored)',
            ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryPlayStoreLibrary(context):
    cols = ['account', 'item', 'doc_type', 'purchase_utc', 'library_id', 'offer_type', 'subscription_valid_until_utc',
            'auto_renewing', 'preordered', 'shared_by_me', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'play_store_library', cols, times=('purchase_utc', 'subscription_valid_until_utc'))
    return ('Offset', 'Account', 'Item', 'Doc Type', ('Purchased', 'datetime'), 'Library ID', 'Offer Type',
            ('Subscription Valid Until', 'datetime'), 'Auto Renewing', 'Preordered', 'Shared By Me', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryPlayStoreInstallRequests(context):
    cols = ['time_1_utc', 'time_2_utc', 'title', 'package', 'reason', 'account', 'state', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'play_store_install_requests', cols, times=('time_1_utc', 'time_2_utc'), order='time_1_utc')
    return ('Offset', ('Request Time 1', 'datetime'), ('Request Time 2', 'datetime'), 'Title', 'Package', 'Reason (as stored)',
            'Account', 'State (as stored)', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryBluetoothBonded(context):
    cols = ['time_utc', 'date_utc', 'address', 'name', 'device_class', 'bond_state', 'link_type', 'services', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'bluetooth_bonded', cols, times=('time_utc', 'date_utc'))
    return ('Offset', ('Time Stamp', 'datetime'), ('Date', 'datetime'), 'Address', 'Name', 'Device Class', 'Bond State (as stored)',
            'Link Type', 'Services', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryBrowserMemorySearches(context):
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    headers = ('Offset', 'Browser', 'Package', ('User', 'number'), 'Search Engine / Site', 'Kind', 'Query',
               'Longer Query Starting With This', 'In History', 'URL', ('Copies', 'number'), 'Processes')
    if not files:
        return headers, [], ''
    dump = android_memory.get(files[0], 'kernel', 'sqlite')
    from scripts.android_memory import artifact_parsers, browser_memory
    cols = ['offset', 'offset_hex'] + browser_memory.COLUMNS
    rows = [dict(zip(cols, r)) for r in dump.rows('browser_memory_searches', cols)]
    # the database path only when the source names one (a record whose layout several databases share names none)
    history = [(u, artifact_parsers.known_db(s)) for u, s in dump.rows('browser_history', ['url', 'source'])]
    if not rows:
        dump.check('kernel', 'sqlite', table='browser_memory_searches')
    browser_memory.mark_history(rows, history)
    out = [[r['offset_hex'], r['browser'], r['package'], r['user'], r['engine'], r['kind'], r['query'],
            r['typed_on_the_way_to'], r['in_history'], r['url'], r['copies'], r['processes']] for r in rows]
    return headers, out, files[0]


@artifact_processor
@_time_first
def androidMemoryGooglePhotosLocal(context):
    cols = ['taken_utc', 'timezone_offset_h', 'filename', 'path', 'folder', 'kind', 'mime_type', 'size', 'width', 'height',
            'latitude', 'longitude', 'saved_by', 'in_camera_folder', 'screenshot', 'hidden', 'favorite', 'edited',
            'trashed_utc', 'purged_utc', 'added_utc', 'first_backup_utc', 'media_store_id', 'dedup_key', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_photos_local', cols,
                      times=('taken_utc', 'trashed_utc', 'purged_utc', 'added_utc', 'first_backup_utc'))
    return ('Offset', ('Taken', 'datetime'), 'Time Zone Offset (h)', 'File Name', 'Path', 'Folder', 'Type', 'MIME Type',
            ('Size', 'number'), 'Width', 'Height', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Saved By', 'In Camera Folder', 'Screenshot',
            'Hidden', 'Favorite', 'Edited', ('Trashed', 'datetime'), ('Purged', 'datetime'), ('Added', 'datetime'),
            ('First Backup', 'datetime'), 'Media Store ID', 'Dedup Key', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryGooglePhotosRemote(context):
    cols = ['taken_utc', 'timezone_offset_h', 'filename', 'kind', 'mime_type', 'size', 'width', 'height', 'latitude',
            'longitude', 'inferred_latitude', 'inferred_longitude', 'caption', 'faces', 'saved_by', 'uploaded_utc',
            'hidden', 'favorite', 'shared', 'archived', 'trashed_utc', 'media_key', 'url', 'dedup_key', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_photos_remote', cols, times=('taken_utc', 'uploaded_utc', 'trashed_utc'))
    return ('Offset', ('Taken', 'datetime'), 'Time Zone Offset (h)', 'File Name', 'Type', 'MIME Type', ('Size', 'number'),
            'Width', 'Height', ('Latitude', 'latitude'), ('Longitude', 'longitude'), ('Inferred Latitude', 'latitude'), ('Inferred Longitude', 'longitude'), 'Caption',
            ('Faces', 'number'), 'Saved By', ('Uploaded', 'datetime'), 'Hidden', 'Favorite', 'Shared', 'Archived',
            ('Trashed', 'datetime'), 'Media Key', 'URL', 'Dedup Key', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryKeystoreKeys(context):
    cols = ['created_utc', 'creation_tag_utc', 'alias', 'owner', 'uid_or_namespace', 'user', 'app_uid', 'algorithm', 'key_size', 'purposes',
            'needs_user_auth', 'origin', 'key_type', 'state', 'key_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'keystore_keys', cols, times=('created_utc', 'creation_tag_utc'))
    return ('Offset', ('Keystore Date (metadata tag 0)', 'datetime'), ('KeyMint Creation Tag', 'datetime'), 'Alias', 'Owner', 'UID or Namespace', ('User', 'number'), 'App UID',
            'Algorithm', ('Key Size', 'number'), 'Purposes', 'Needs User Authentication', 'Origin', 'Key Type', 'State',
            'Key ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryPlayProtect(context):
    cols = ['checked_utc', 'apk_sha256', 'app', 'other_fields', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'play_protect', cols, times=('checked_utc',))
    return ('Offset', ('Checked', 'datetime'), 'APK SHA-256', 'App (from App APK Digests)', 'Other Fields', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryAccountAuthTokens(context):
    cols = ['account', 'account_type', 'app', 'kind', 'expires_utc', 'app_certificate_sha1', 'token_type', 'token_length', 'account_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'account_authtokens', cols, times=('expires_utc',))
    return ('Offset', 'Account', 'Account Type', 'App', 'Kind', ('Expires', 'datetime'), 'App Certificate SHA-1',
            'Token Type', ('Token Length', 'number'), 'Account ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryTelegramFilePaths(context):
    cols = ['path', 'file_type', 'chat', 'dialog_id', 'message_id', 'message_type', 'document_id', 'data_center',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'telegram_file_paths', cols, times=())
    return ('Offset', 'Path', 'File Type', 'Chat', 'Dialog ID', 'Message ID', 'Message Type', 'Document ID',
            'Data Center', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryAppBadges(context):
    cols = ['package', 'badge', 'activity', 'hidden', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'app_badges', cols, times=())
    return ('Offset', 'App', 'Badge', 'Activity', 'Hidden', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungWeather(context):
    cols = ['updated_utc', 'observed_utc', 'place', 'state', 'country', 'latitude', 'longitude', 'time_zone',
            'location_key', 'weather', 'temperature', 'forecast', 'provider', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_weather_locations', cols, times=('updated_utc', 'observed_utc'))
    return ('Offset', ('Updated', 'datetime'), ('Observed', 'datetime'), 'Place', 'State', 'Country', ('Latitude', 'latitude'),
            ('Longitude', 'longitude'), 'Time Zone', 'Location Key', 'Weather', 'Temperature', 'Forecast', 'Provider', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryFacebookFeed(context):
    cols = ['fetched_utc', 'ranked_utc', 'feed', 'row_type', 'story_type', 'seen', 'media_count', 'media_urls',
            'facebook_user_id', 'story_id', 'cache_file', 'dedup_key', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'facebook_feed_stories', cols, times=('fetched_utc', 'ranked_utc'))
    return ('Offset', ('Fetched', 'datetime'), ('Ranked', 'datetime'), 'Feed', 'Row Type', 'Story Type', 'Seen',
            ('Media Count', 'number'), 'Media ID (as stored)', 'Facebook User ID', 'Story ID', 'Cache File', 'Dedup Key', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryBoostMobileLines(context):
    cols = ['activated_utc', 'phone_number', 'status', 'state', 'plan', 'plan_price', 'iccid', 'imei', 'esim', 'network',
            'zip_code', 'device', 'own_device', 'disconnect_date', 'order_id', 'line_number', 'subscription_id',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'boost_lines', cols, times=('activated_utc',))
    return ('Offset', ('Activated', 'datetime'), 'Phone Number', 'Status', 'State', 'Plan', 'Plan Price', 'ICCID', 'IMEI',
            'eSIM', 'Network', 'ZIP Code', 'Device', 'Own Device', 'Disconnect Date', 'Order ID', 'Line',
            'Subscription ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryBoostMobileOrders(context):
    cols = ['requested_utc', 'order_id', 'status', 'channel', 'total', 'card_type', 'card_last_4', 'autopay',
            'bill_to_first', 'bill_to_last', 'bill_to_email', 'bill_to_phone', 'bill_to_address', 'bill_to_city',
            'bill_to_state', 'bill_to_zip', 'ship_to_first', 'ship_to_last', 'ship_to_address', 'ship_to_city',
            'ship_to_state', 'ship_to_zip', 'items', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'boost_orders', cols, times=('requested_utc',))
    return ('Offset', ('Requested', 'datetime'), 'Order ID', 'Status', 'Channel', 'Total', 'Card Type', 'Card Last 4',
            'Autopay', 'Bill To First Name', 'Bill To Last Name', 'Bill To Email', 'Bill To Phone', 'Bill To Address',
            'Bill To City', 'Bill To State', 'Bill To ZIP', 'Ship To First Name', 'Ship To Last Name', 'Ship To Address',
            'Ship To City', 'Ship To State', 'Ship To ZIP', 'Items', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungAppBattery(context):
    cols = ['period_start_utc', 'period_end_utc', 'app', 'uid', 'user', 'foreground', 'background', 'cpu', 'audio',
            'camera', 'gps', 'wifi_packets', 'mobile_packets', 'killed', 'app_power', 'condition', 'state',
            'foreground_ms', 'background_ms', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_app_battery', cols, times=('period_start_utc', 'period_end_utc'),
                      order='period_start_utc', app_from_uid=True)
    return ('Offset', ('Period Start', 'datetime'), ('Period End', 'datetime'), 'App', 'UID', ('User', 'number'),
            'Foreground', 'Background', 'CPU', 'Audio', 'Camera', 'GPS', 'Wi-Fi Packets', 'Mobile Packets', 'Killed',
            'App Power (as stored)', 'Condition', 'State', ('Foreground (ms)', 'number'), ('Background (ms)', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungAppDaily(context):
    cols = ['day_start_utc', 'app', 'uid', 'user', 'screen_time', 'foreground', 'background', 'cpu', 'audio', 'gps',
            'wifi_data', 'mobile_data', 'power', 'screen_time_ms', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_app_daily', cols, times=('day_start_utc',), order='day_start_utc',
                      app_from_uid=True)
    return ('Offset', ('Day Start', 'datetime'), 'App', 'UID', ('User', 'number'), 'Screen Time', 'Foreground',
            'Background', 'CPU', 'Audio', 'GPS', ('Wi-Fi Data (as stored)', 'number'), ('Mobile Data (as stored)', 'number'), 'Power (as stored)',
            ('Screen Time (ms)', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungScreenPeriods(context):
    cols = ['period_start_utc', 'period_end_utc', 'kind', 'screen_on', 'screen_off', 'battery_delta', 'condition',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_screen_periods', cols, times=('period_start_utc', 'period_end_utc'),
                      order='period_start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Kind', 'Screen On', 'Screen Off', 'Battery Delta (as stored)',
            'Condition', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungProcessCPU(context):
    cols = ['start_utc', 'end_utc', 'process', 'uid', 'user', 'pid', 'cpu_ms', 'all_processes_cpu_ms', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_process_cpu', cols, times=('start_utc', 'end_utc'), order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Process', 'UID', ('User', 'number'), 'PID',
            ('CPU (as stored)', 'number'), ('All Processes CPU (as stored)', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungDeviceCareEvents(context):
    cols = ['start_utc', 'end_utc', 'event', 'type', 'uid', 'app', 'action', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_device_care_events', cols, times=('start_utc', 'end_utc'), order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Event', 'Type', 'UID', 'App', 'Action', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryWhatsAppLinkPreviews(context):
    cols = ['time_utc', 'chat', 'direction', 'url', 'page_title', 'description', 'message', 'message_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_link_previews', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Chat', 'Direction', 'URL', 'Page Title', 'Description', 'Message',
            'Message ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryWhatsAppChannelMessages(context):
    cols = ['time_utc', 'channel', 'text', 'views', 'comments', 'forwards', 'server_message_id', 'chat_row_id',
            'message_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_channel_messages', cols, times=('time_utc',), order='time_utc')
    return ('Offset', ('Time', 'datetime'), 'Channel', 'Text', 'Views', 'Comments', 'Forwards', 'Server Message ID',
            'Chat Row ID', 'Message ID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySavedPasswordSites(context):
    cols = ['site', 'app', 'username', 'signon_realm', 'google_account_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'saved_password_sites', cols)
    return ('Offset', 'Website', 'App', 'User Name', 'Sign-on Realm', 'Account (as stored)', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryAppDigests(context):
    cols = ['package', 'version_code', 'apk_sha256', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'app_digests', cols, order='package')
    return ('Offset', 'Package', 'Version Code', 'APK SHA-256', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySnapchatCache(context):
    cols = ['last_updated_utc', 'last_read_utc', 'category', 'key', 'size', 'files', 'status', 'cache_folder', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'snapchat_cache_entries', cols, times=('last_updated_utc', 'last_read_utc'), order='last_updated_utc')
    return ('Offset', ('Last Updated', 'datetime'), ('Last Read', 'datetime'), 'Category', 'Key', ('Size', 'number'), 'Files',
            'Status', 'Cache Folder', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryGoogleMessages(context):
    cols = ['time_utc', 'sent_utc', 'direction', 'kind', 'number', 'conversation', 'text', 'attachments', 'subject', 'read',
            'seen', 'status', 'protocol', 'stored_as', 'conversation_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_messages', cols, times=('time_utc', 'sent_utc'), order='time_utc')
    return ('Offset', ('Received Timestamp', 'datetime'), ('Sent Timestamp', 'datetime'), 'Direction', 'Kind', 'Number', 'Conversation', 'Text',
            'Attachments', 'Subject', 'Read', 'Seen', 'Status', 'Protocol', 'Stored As', ('Conversation ID', 'number'),
            ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryGoogleMessagesConversations(context):
    cols = ['last_message_utc', 'name', 'number', 'snippet', 'last_read_utc', 'participants', 'archived', 'thread_id',
            'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_message_conversations', cols, times=('last_message_utc', 'last_read_utc'),
                      order='last_message_utc')
    return ('Offset', ('Last Message', 'datetime'), 'Name', 'Number', 'Snippet', ('Last Read', 'datetime'),
            ('Participants', 'number'), 'Archived', ('Thread ID', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungAppUsageLog(context):
    cols = ['time', 'event', 'app', 'previous_app', 'second_previous_app', 'third_previous_app', 'battery_percent',
            'screen_on', 'wifi_on', 'data_connected', 'airplane_mode', 'ringer', 'charging_type', 'activity', 'latitude',
            'longitude', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_app_usage_log', cols, times=(), order='time')
    return ('Offset', 'Time (no time zone stored)', 'Event (as stored)', 'App', 'Previous App', 'Second Previous App',
            'Third Previous App', ('Battery %', 'number'), 'Screen On', 'Wi-Fi On', 'Mobile Data Connected', 'Airplane Mode',
            'Ringer', 'Charging Type', 'Activity', ('Latitude', 'latitude'), ('Longitude', 'longitude'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungGalleryStories(context):
    cols = ['start_utc', 'end_utc', 'title', 'photos_and_videos', 'made_by_user', 'shared', 'created_utc', 'modified_utc',
            'latitude', 'longitude', 'type', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_gallery_stories', cols, times=('start_utc', 'end_utc', 'created_utc', 'modified_utc'),
                      order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Title', ('Photos and Videos', 'number'), 'Made By User',
            'Shared', ('Created', 'datetime'), ('Modified', 'datetime'), ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Type', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryGoogleContactIndex(context):
    cols = ['name', 'phone_numbers', 'emails', 'nickname', 'organization', 'address', 'note', 'times_contacted', 'starred',
            'updated_utc', 'contact_id', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'google_contact_index', cols, times=('updated_utc',), order='name')
    return ('Offset', 'Name', 'Phone Numbers', 'Emails', 'Nickname', 'Organization', 'Address', 'Note',
            ('Times Contacted', 'number'), 'Starred', ('Updated', 'datetime'), ('Contact ID', 'number'), ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemorySamsungRoutines(context):
    cols = ['name', 'running', 'kind', 'conditions', 'actions', 'manual', 'favorite', 'switched_utc', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_routines', cols, times=('switched_utc',), order='name')
    return ('Offset', 'Name', 'Running', 'Kind', 'Conditions', 'Actions', 'Manual', 'Favorite', ('Switched', 'datetime'),
            ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryAppSearchIndex(context):
    cols = ['indexed_utc', 'app', 'type', 'name', 'text', 'sender', 'recipient', 'conversation', 'phone', 'email',
            'keywords', 'other_properties', 'uri', 'user', 'copies', 'index_file']
    rows, src = _rows(context, 'app_search_index', cols, times=('indexed_utc',), order='indexed_utc')
    return ('Offset', ('Indexed', 'datetime'), 'App', 'Type', 'Name', 'Text', 'Sender', 'Recipient', 'Conversation', 'Phone',
            'Email', 'Keywords', 'Other Properties', 'URI', ('User', 'number'), ('Copies', 'number'), 'Index File'), rows, src


@artifact_processor
@_time_first
def androidMemoryCalendarEvents(context):
    cols = ['start_utc', 'end_utc', 'title', 'location', 'latitude', 'longitude', 'description', 'calendar',
            'calendar_account', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'calendar_events', cols, times=('start_utc', 'end_utc'), order='start_utc')
    return ('Offset', ('Start', 'datetime'), ('End', 'datetime'), 'Title', 'Location', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Description',
            'Calendar', 'Calendar Account', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryLauncherShortcuts(context):
    cols = ['title', 'app', 'placement', 'screen', 'cell_x', 'cell_y', 'intent', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'launcher_shortcuts', cols, times=(), order='placement')
    return ('Offset', 'Name', 'App', 'Placement', 'Screen', 'Cell X', 'Cell Y', 'Intent', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
@_time_first
def androidMemoryWhatsAppContacts(context):
    cols = ['jid', 'number', 'display_name', 'wa_name', 'status', 'status_utc', 'is_whatsapp_user', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'whatsapp_contacts', cols, times=('status_utc',), order='display_name')
    return ('Offset', 'JID', 'Number', 'Name (Address Book)', 'WhatsApp Name', 'About', ('About Set', 'datetime'),
            'Uses WhatsApp', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryEvernoteNotebooks(context):
    cols = ['name', 'stack', 'note_count', 'deleted', 'notebook_guid', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'evernote_notebooks', cols, times=(), order='name')
    return ('Offset', 'Name', 'Stack', ('Notes', 'number'), 'Deleted', 'Notebook GUID', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryDeviceOwnerProfile(context):
    cols = ['name', 'kind', 'value', 'type', 'custom_label', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'device_owner_profile', cols, times=(), order=None)
    return ('Offset', 'Name', 'Kind', 'Value', 'Type', 'Custom Label', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemorySamsungCloudSync(context):
    cols = ['data', 'auto_sync', 'syncable', 'app', 'authority', 'network', 'copies', 'other_offsets', 'source']
    rows, src = _rows(context, 'samsung_cloud_sync', cols, times=(), order='data')
    return ('Offset', 'Data', 'Auto Sync', 'Syncable', 'App', 'Authority', 'Network', ('Copies', 'number'), 'Other Offsets', 'Source'), rows, src


@artifact_processor
def androidMemoryUnprovenPageJoins(context):
    import os
    from scripts.android_memory import media_carve
    files = [str(f) for f in context.get_files_found() if android_memory.looks_like_ram(str(f))]
    headers = ('Offset', 'Kind', 'Would Be In', 'Page Edge', 'Reason', ('Unproven Edges', 'number'), ('Size', 'number'),
               'Text Before Edge', 'Text After Edge', 'Details', ('Copies', 'number'), 'Saved As')
    if not files:
        return headers, [], ''
    stages = _STAGE['androidMemoryUnprovenPageJoins']
    dump = android_memory.get(files[0], *stages)
    base = os.path.join(str(context.get_report_folder()), 'unproven_page_joins')
    for r in media_carve.carve(dump.m, base, dump.media()[1], progress=logfunc):
        shape = '%s x %s, ' % (r['width'], r['height']) if r.get('width') else ''
        row = dump.order.add((r['offset'], r['offset'] + r['size']), r['type'], 'Carved Media',
                             '%s%s; decodes: %s' % (shape, r['status'], r.get('decodes') or 'not tried'), text=False,
                             saved_as='unproven_page_joins/' + r['file'])
        row['copies'] = r['copies']
    rows = [['0x%X' % r['offset'], r['kind'], r['artifact'], r['edge_hex'], r['reason'], r['edges'], r['size'], r['before'],
             r['after'], r['details'], r['copies'], r['saved_as']]
            for r in sorted(dump.order.joins.values(), key=lambda r: (r['artifact'], r['offset']))]
    if not rows:
        dump.check(*stages)
    return headers, rows, files[0]
