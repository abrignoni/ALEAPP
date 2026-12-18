__artifacts_v2__ = {
    "bugreport_system_log": {
        "name": "Bug Report - System Log",
        "description": "The logcat lines of the SYSTEM LOG and SYSTEM LOG AFTER DONE sections of an Android bug report text, "
                       "with time, uid, process id, thread id, level, tag and message as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per line in logcat form of the SYSTEM LOG section (logcat -v threadtime -v uid) and, where the report "
                 "prints it, the SYSTEM LOG AFTER DONE section (the same command run once more after the dump, limited with -T). "
                 "Source Section says which one printed the row. Time As Printed is month, day and clock time with milliseconds in "
                 "the device's local time, without a year. Time (UTC) takes the year from the report time (the latest year, the "
                 "one of the report time or the one before, that does not put the line more than a day after the report time) "
                 "and converts with the zone shown in Bug Report - Device Facts; it is empty where the report records no zone. "
                 "UID is the uid column as printed (a number or a name such as root or shell), PID and TID are the process and "
                 "thread ids, Level is the letter as printed, Tag is the tag with the platform's padding removed, and Message is "
                 "the rest of the line, shown up to 2,000 characters with control characters shown as spaces. Buffer is the "
                 "text of the last '--------- beginning of' marker above the line (crash, system, main and, on userb2_a13, "
                 "kernel). Log lines can hold text written by apps and by people using the phone; they are shown as printed.\n"
                 "The sections hold what the log buffers held when the dump ran, which spanned about 4 minutes (Transsion-brand), "
                 "1 hour (Huawei), 10.6 days (A-series), 7.5 hours (Motorola) and 37 minutes (S-series) in the five tested "
                 "reports, so a line that is not listed says nothing about earlier events. SYSTEM LOG AFTER DONE (two of the "
                 "five reports) can repeat lines of the first section. A non-blank line that is not in logcat form is not a row; "
                 "the log says how many there were (none in the tested reports apart from the markers). The table stops at "
                 "500,000 rows with a warning in the log (none of the tested reports reached it). A command stopped by the "
                 "platform's time limit prints a line the reader notices; the log then says the rows may be partial. Source "
                 "Section held one value, SYSTEM LOG, on all rows of the Transsion-brand, Huawei and Motorola reports, which "
                 "print no SYSTEM LOG AFTER DONE section.\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, Huawei and a "
                 "Transsion-brand phone on Android 10, Motorola on Android 15): 4,329 (Transsion-brand), 5,795 (Huawei), 342,885 "
                 "(A-series; 294,153 and 48,732 in the two sections), 20,077 (Motorola) and 405,850 (S-series; 273,200 and "
                 "132,650) rows, each equal to a count of lines starting with a "
                 "logcat timestamp in these sections of the raw text, with time, uid, process id, thread id, level, tag, "
                 "message and line equal to an independent split on every row. All five reports carry the uid column, print "
                 "every line with its own header, and record a UTC+0 zone without daylight saving, so the conversion to UTC "
                 "was the identity on every real row. Constructed text only: the layout without a uid column, a time printed "
                 "with a year, other zones and daylight saving, lines that are not in logcat form, a command stopped by a time "
                 "limit, and a year change inside the logs. Not examined: Android 11 and 12, other vendors, and logcat sections "
                 "other than these (RADIO LOG and LAST LOGCAT are not read here)."
                 "\nOn the corpus the run gave s20fe_a13 388,049 rows (135,260 from the dumpState text, 56,939 from an automatically generated dump, 195,850 from an automatically generated dump), samsungs20_a13 207,204 rows, sharon_a14 224,821 rows and userb2_a13 29,276 rows (17,983 from a partial text, 11,293 from a partial text). An independent count of the raw text gave the same numbers. Time (UTC) is empty on every userb2_a13 row (the partial texts record no usable time zone).\nSource File is shown when the rows come from more than one bug report, or from a text inside a zip (it then names the zip member); with one plain text, that text is the source file of the artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 35,924 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip (known data), rebooted with adb reboot | 36,294 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 388,049 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 207,204 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 224,821 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 29,276 rows",
        }
    },
    "bugreport_event_log": {
        "name": "Bug Report - Event Log",
        "description": "The lines of the EVENT LOG section of an Android bug report text, with time, uid, process id, thread id, "
                       "event name and the bracketed values as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per line in logcat form of the EVENT LOG section (logcat -b events -v threadtime -v uid). Tag is the event name and Message is the bracketed value list as printed, not decoded: the meaning of each position belongs to the event and is not applied here. Time As Printed, Time (UTC), UID, PID, TID, Level, Buffer and the other columns are read as in Bug Report - System Log, including the year rule for the time. Level held one value, I, on all rows of all five tested reports, and Buffer held one value, events, on the three reports whose section opens with that marker (it is empty on all rows of the Huawei and Transsion-brand reports, which print none). The section is one section, so there is no Source Section column. The Huawei report prints 12 lines in this section, all with the tag auditd. A line that is not in logcat form is not a row and is counted in the log. The buffer is limited, so an event that is not listed says nothing about earlier use; the table stops at 500,000 rows with a warning in the log.\nEvidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, Huawei and a Transsion-brand phone on Android 10, Motorola on Android 15): 15,122, 12, 2,863, 10,296 and 16,552 rows (A-series, Huawei, Transsion-brand, Motorola and S-series respectively), each equal to a count of timestamped lines in the raw section and to an independent split, field by field. The conversion to UTC was the identity on every row of these five (UTC+0 zone on all five). Constructed only: a continuation of a value list on a line of its own, zones with an offset other than the UTC-5 of the emulator known data below, daylight saving changes, and the layout without a uid column. Not examined: Android 11 and 12 and other vendors.\nOn the corpus the run gave s20fe_a13 15,635 rows (4,225 from the dumpState text, 1,224 from an automatically generated dump, 10,186 from an automatically generated dump), samsungs20_a13 6,988 rows, sharon_a14 12,938 rows and userb2_a13 3,460 rows (2,811 from a partial text, 649 from a partial text). An independent count of the raw text gave the same numbers. Time (UTC) is empty on every userb2_a13 row (the partial texts record no usable time zone). On the known data emu_a15_bugreport_known_20261116 (an Android 15 emulator in America/New_York) the conversion moved the printed local time 5 hours to UTC on all 722 rows. The section spans 52 seconds after the reboot, and the one step of the mint record with events in it, a Settings launch at 02:12:55 UTC host time, has its activity events in the same second. One auditd line is printed 12-31 19:00:00.020, which in that zone is 20 milliseconds after the Unix epoch; why the platform stamped it so is not established here. The year rule gives it 2025, so it shows as 2026-01-01 00:00:00.020 UTC, which is not a real date.\nSource File is shown when the rows come from more than one bug report, or from a text inside a zip (it then names the zip member); with one plain text, that text is the source file of the artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "list",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 722 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip (known data), rebooted with adb reboot | 730 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 15,635 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 6,988 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 12,938 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 3,460 rows",
        }
    },
    "bugreport_kernel_log": {
        "name": "Bug Report - Kernel Log",
        "description": "The lines of the KERNEL LOG and LAST KMSG sections of an Android bug report text, with the "
                       "seconds-since-boot stamp, level, cpu or task tag and message as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per non-blank line of the KERNEL LOG (dmesg) section and of the LAST KMSG section; Source Section says "
                 "which. The heading of LAST KMSG names the file the report took the text from (/proc/last_kmsg or "
                 "/sys/fs/pstore/console-ramoops-0 in the tested reports). Seconds Since Boot is the number in the first square "
                 "brackets, a count from the kernel's own clock, shown as printed: no clock time is computed from it, because the "
                 "report does not print the kernel clock's start. Level is the number in angle brackets that starts a KERNEL "
                 "LOG line, as printed (empty on LAST KMSG lines in the five tested reports, printed on the stamped LAST KMSG lines of s20fe_a13). CPU or Task is the second bracket "
                 "([T123], [C1], [ 2: kworker/u16:2: 86]) or a cpu word such as c0, as printed. Message is the rest of the "
                 "line, up to 2,000 characters. A line without a stamp (for example the first line of a ring buffer that was "
                 "cut) keeps its whole text in Message and leaves the first three columns empty. The platform's own notice "
                 "\"Skipping '...' on user build.\" that can follow the last kernel line is not a row. Kernel messages can "
                 "carry device names, network names and addresses; they are shown as printed. The log buffer is limited, "
                 "so a message that is not listed says nothing about earlier events. A section is empty or holds only an "
                 "error line when the platform could not read the log: the Huawei report's KERNEL LOG holds a single line "
                 "from the program that reads the kernel log, which reports a failed read, and nothing else. The table stops at 500,000 rows with a warning in the log.\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, Huawei and a "
                 "Transsion-brand phone on Android 10, Motorola on Android 15): 23,099 (A-series; 1,198 and 21,901 in "
                 "KERNEL LOG and LAST KMSG), 22,339 (S-series; 2,526 and 19,813), 1,279 (Motorola; 1,034 and 245), 10,887 "
                 "(Transsion-brand; 10,884 and 3) and 1 (Huawei) rows, each equal to a "
                 "count of the non-blank lines of the two sections in the raw text, with the section, stamp, level and line "
                 "equal to an independent regular expression on every row. Lines without a stamp: 43 (A-series), 1,776 (S-series) and the one "
                 "line of the Huawei report, none on the others; Seconds Since Boot, Level and CPU or Task are empty on that "
                 "Huawei row. Level is empty on every LAST KMSG row of these five reports. Not examined: Android 11 and 12, other vendors, and kernel "
                 "lines that carry a wall-clock stamp or another prefix than those above."
                 " Control characters in a value read from the report text are shown as spaces."
                 "\nOn the corpus the run gave s20fe_a13 48,176 rows (30,248 from the dumpState text, 8,794 from an automatically generated dump, 9,134 from an automatically generated dump), samsungs20_a13 18,345 rows and sharon_a14 18,701 rows; userb2_a13 gave none. An independent count of the raw text gave the same numbers. On s20fe_a13 (Android 13) the LAST KMSG lines with a stamp carry a level, and 1,825 of its 21,072 LAST KMSG rows have no stamp.\nSource File is shown when the rows come from more than one bug report, or from a text inside a zip (it then names the zip member); with one plain text, that text is the source file of the artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "cpu",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 2,734 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip (known data), rebooted with adb reboot | 2,736 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 48,176 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 18,345 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 18,701 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        }
    },
    "bugreport_anr_threads": {
        "name": "Bug Report - ANR Trace Threads",
        "description": "The threads of the first process in each ANR (app not responding) dump of an Android bug report, "
                       "which AOSP makes the app the ANR was raised for: the VM TRACES AT LAST ANR and HISTORICAL ANR "
                       "sections of the text and the anr files inside a bug report zip, with process, thread name, ids, "
                       "state and top frame as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "An ANR dump can start with a Subject: line (AOSP android-15.0.0_r1 "
                 "https://github.com/aosp-mirror/platform_frameworks_base/blob/4e43ad12e1b211f15152e9c5b16b0fe88e6b93f3/services/core/java/com/android/server/am/StackTracesDumpHelper.java#L164-L165)"
                 " and dumps the app the ANR was raised for first, then other processes such as the system server "
                 "(https://github.com/aosp-mirror/platform_frameworks_base/blob/4e43ad12e1b211f15152e9c5b16b0fe88e6b93f3/services/core/java/com/android/server/am/ProcessErrorStateRecord.java#L395)."
                 " This artifact reads the VM TRACES AT LAST ANR and HISTORICAL ANR sections of the text and each "
                 "anr_* file under FS/data/anr of a bug report zip (the zip made by adb bugreport or kept by the Shell"
                 " app), and keeps the threads whose process id equals that of the first thread read in each section "
                 "or file. A section that holds more than one dump keeps only the first dump's process, and a first "
                 "process with no thread lines is not recognised, so the next process is kept instead. It does not "
                 "read VM TRACES JUST NOW, a dump dumpstate makes while the report is written, or the trace_* files, "
                 "which dumpstate adds for dumps such as the Finalizer Watchdog's "
                 "(https://android.googlesource.com/platform/frameworks/native/+/f7274fca5e36082674740bc6c976f73c4578d009/cmds/dumpstate/dumpstate.cpp#1171,"
                 " #1181 and #1193). Source Section is the section name or the zip member; Source File is the text or "
                 "the zip. Dump Time As Printed is the time in the dump header: nanoseconds and a UTC offset on the "
                 "Android 13, 15 and 16 reports (read exactly), seconds without an offset on the Android 10 reports "
                 "(converted with the report zone). Process is the Cmd line of the dump and Subject is the 'Subject:' "
                 "line, which holds the reason text the platform recorded for the ANR (empty where there is none). "
                 "Thread, Priority, Thread ID, State, Daemon, System Thread ID, Nice, Cgroup, OS State, User Ticks, "
                 "System Ticks and Core are the values the runtime prints for the thread (prio=, tid=, the state word "
                 "after tid, sysTid=, nice=, cgrp=, state=, utm=, stm=, core=); native threads listed as '\"name\" "
                 "sysTid=N' have no priority, Thread ID or State. Top Frame is the first frame line of the thread as "
                 "printed, cut at 300 characters, and Frames counts its frame lines; the rest of the stack, held "
                 "locks, mutexes and the 'Waiting Channels' blocks are not read. A dump is a snapshot of the process "
                 "at the dump time: a row does not say that a thread caused the ANR. VM TRACES AT LAST ANR prints the "
                 "newest anr file again, so where the text and the zip are both read its threads appear twice; "
                 "HISTORICAL ANR, seen in the text of the Motorola report, held the same dump there.\nEvidence tiers. "
                 "The thread parsing is data-proven on five real bug reports (Samsung A-series and S-series on Android"
                 " 16, Huawei and a Transsion-brand phone on Android 10, Motorola on Android 15), where the thread "
                 "rows equalled a count of thread header lines in the raw text and in the zip members, before the "
                 "first-process selection was added; the output now holds fewer rows than that count. Keeping only the"
                 " first process of a dump is source-verified (the AOSP lines cited above) and was not checked on a "
                 "real ANR. Not examined: Android 11, 12 and 14, other vendors.\nOn the corpus no report printed an "
                 "ANR: s20fe_a13 and the two emulator reports print an ANR FILES section of one line and no VM TRACES "
                 "AT LAST ANR section, and none of the zips read holds an anr file.\nSource File is shown when the rows"
                 " carry more than one Source File value (more than one bug report, or one zip whose text and anr "
                 "files both gave rows) or come from a text inside a zip (it then names the zip member). With one "
                 "plain text, or only the anr files of one zip, that file is the source file of the artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "alert-triangle",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | no VM TRACES AT LAST ANR section in this report, 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip (known data), rebooted with adb reboot | no VM TRACES AT LAST ANR section in this report, 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | no VM TRACES AT LAST ANR section and no anr file in the zips, 0 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | no VM TRACES AT LAST ANR section in this report, 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | no VM TRACES AT LAST ANR section in this report, 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | no VM TRACES AT LAST ANR section in either text, 0 rows",
        }
    },
    "bugreport_tombstones": {
        "name": "Bug Report - Tombstones",
        "description": "The tombstone files inside an Android bug report zip, with the crash time, process, command line, "
                       "signal, abort message and build as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "One row per member named FS/data/tombstones/tombstone_<n> (text) or tombstone_<n>.pb (protobuf) in a bug report zip "
                 "(the zip made by adb bugreport or kept by the Shell app; a bug report text read alone has none). The fields are "
                 "read with the parsers of Android Tombstones in androidDropbox.py, which is not repeated here: that artifact reads "
                 "tombstone files from a file system extraction under tombstones folders, and this one reads the copies a bug "
                 "report zip carries, which that artifact cannot reach because the zip is one file. Columns and their meaning "
                 "are those of Android Tombstones (Timestamp is the report's own timestamp with its UTC offset, shown in UTC; "
                 "Signal, Abort Message, Process Uptime and Build Fingerprint are as stored; the protobuf form is read field "
                 "by field and gives no thread name). Format says which form the row came from, a crash present in both forms "
                 "appears twice, Size is the size of the member, and Zip Member names it. A member that is empty, damaged or "
                 "not a tombstone message still gets a row with blank fields and the log says why; a tombstone wrapped with "
                 "headers (the form dropbox entries use) is not unwrapped here. Text members are read up to 512 KiB and protobuf "
                 "members up to 8 MiB. The backtrace, memory and thread sections are not read. Tombstones are the files present "
                 "when the report was made, not a crash history.\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, Huawei and a "
                 "Transsion-brand phone on Android 10, Motorola on Android 15): 2, 64, 3, 64 and 10 rows (A-series, S-series, "
                 "Huawei, Motorola, Transsion-brand), each equal to the number of matching zip members. The Huawei and "
                 "Transsion-brand reports hold text members only (the Transsion-brand member tombstone_01 has 0 bytes, so its "
                 "row is blank, as is its Timestamp); the other three hold a protobuf twin for each text member. Of the "
                 "twin pairs (1 on the A-series report, 32 on the S-series, 32 on the Motorola), the compared fields (time, "
                 "process, pid, tid, uid, uptime, build, signal and abort message) were equal on 1, 32 and 31; the remaining "
                 "Motorola pair differs by one trailing character of the abort message. "
                 "Command Line and Process Uptime are empty on all rows of the Transsion-brand report and Command Line, Abort Message and Process Uptime on all rows of the Huawei report (the Android 10 text form does not print them), and Thread is empty on every protobuf row. Constructed only: "
                 "a wrapped protobuf, a damaged member and a time with a negative offset. Not examined: Android 11, 12 and 14 and "
                 "other vendors."
                 "\nOn the corpus the run gave s20fe_a13 32 rows; samsungs20_a13, sharon_a14 and userb2_a13 gave none. The 32 equals the tombstone members of dumpstate_app_native.zip (16 text and 16 protobuf).\nSource File is shown when the rows come from more than one bug report, or from a text inside a zip (it then names the zip member); with one plain text, that text is the source file of the artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "cpu",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip (known data), rebooted with adb reboot | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 32 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 0 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        }
    },
    "bugreport_dropbox_entries": {
        "name": "Bug Report - Dropbox Entries",
        "description": "The dropbox entries an Android bug report text lists or prints, with time, tag, content type, size "
                       "and, for printed entries, the process, package and first line as stored.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "Two sources. DUMP OF SERVICE dropbox lists the entries the dropbox kept (one line each: time, tag, content type "
                 "and size, or 'contents lost'); Preview is the indented line the platform prints under it, which the platform "
                 "cuts and which joins header lines with '/'. The DROPBOX SYSTEM SERVER CRASHES, DROPBOX SYSTEM APP CRASHES and "
                 "DROPBOX SYSTEM WATCHDOG CRASHES sections (dumpsys dropbox -p <tag>) print the whole entries of the tags "
                 "system_server_crash, system_app_crash and system_server_watchdog; for these Process, PID, UID, Packages (repeated "
                 "Package headers joined with '; '), Foreground and Subject are the header lines of the entry as stored and First Body "
                 "Line is the first line after the header block (cut at 400 characters; it holds exception text as written by the "
                 "app). An entry printed in both places appears twice; Source Section tells the copies apart. Content is the text "
                 "in the parentheses before the size (text, data, compressed text, contents lost) and Size is in bytes. Time As "
                 "Printed is the entry time in the device's local time, converted with the zone shown in Bug Report - Device "
                 "Facts. Tags are the callers' own and are shown as stored. The log gives the 'Drop box contents: N entries' line of "
                 "each report. The dropbox keeps a bounded number of entries and trims old ones, so the list is a recent window "
                 "and a tag with '(No entries found.)' says nothing about the device. These sections are the report's copy of the "
                 "dropbox; Android Dropbox - App Crashes, ANRs and Errors reads the entry files themselves in a file system "
                 "extraction. A printed entry without a header block keeps its first line in First Body Line (constructed only).\n"
                 "Evidence tiers. Data-proven on five real bug reports (Samsung A-series and S-series on Android 16, Huawei and a "
                 "Transsion-brand phone on Android 10, Motorola on Android 15): listing rows 12 (A-series), 183 (S-series), 73 "
                 "(Huawei), 194 (Motorola) and 299 (Transsion-brand), each equal to the number of entries the listing prints "
                 "and to the 'Drop box contents' line; printed entries 1 (A-series, "
                 "system_server_crash) and 8 (Huawei, system_app_crash), and none on the other three, whose print sections say "
                 "'(No entries found.)'. Process, PID, UID, Packages, Foreground, Subject and First Body Line are empty on "
                 "every row of the Transsion-brand, Motorola and S-series reports (no entry is printed there), PID, UID, Packages, "
                 "Foreground and Subject on every row of the A-series report, Subject on every row of the Huawei report, and "
                 "Preview on every row of the Motorola report. Not examined: entries of other tags are listed but "
                 "not printed by the report (only the three tags above are), Android 11 and 12 and other vendors."
                 " Control characters in a value read from the report text are shown as spaces."
                 "\nOn the corpus the run gave s20fe_a13 24 rows and sharon_a14 5 rows; samsungs20_a13 and userb2_a13 gave none. An independent count of the raw text gave the same numbers.\nSource File is shown when the rows come from more than one bug report, or from a text inside a zip (it then names the zip member); with one plain text, that text is the source file of the artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "archive",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 145 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip (known data), rebooted with adb reboot | 98 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 24 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 5 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        }
    },
    "bugreport_reset_reasons": {
        "name": "Bug Report - Reset Reasons",
        "description": "The reset history lines of the AP RESET INFO EXTEND, POWER OFF RESET REASON and POWER OFF RESET REASON "
                       "BACKUP sections of an Android bug report text, with time, event, flag and detail as printed.",
        "author": "@danjethh, Claude",
        "creation_date": "2026-10-26",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Android Bug Report",
        "notes": "These sections are printed by the Samsung builds tested (the A-series and S-series reports, Android 16) and by "
                 "none of the other three reports. Form 'event line' is a line 'time | EVENT | flag | detail' (the history file "
                 "eRR.p, and the same lines inside the power off files): Event is the word between the first pair of bars (ON, "
                 "SHUTDOWN, REBOOT, LPM, PLATFORM or empty), Flag the second field (RP, NP, PF_SR or empty) and Detail the rest, "
                 "all as printed and not decoded; the number in brackets that ends many details is shown as printed. Form 'record' is "
                 "a record of the power off files: a 'yy/mm/dd HH:MM:SS' header and its 'reason :' line (Event holds the word "
                 "reason, Detail its text), and Caller Frames holds up to three stack frames printed after the last ShutdownThread "
                 "frame of the Java trace that follows. Time As Printed carries a UTC offset on event lines, so Time (UTC) "
                 "is exact (offsets +0000, +0700 and +0100 occur in the tested reports); a record header has no offset and is "
                 "converted with the report zone, which Time Note says; a line whose time is before 2009 has no UTC value. Two "
                 "event lines of the A-series report print 2010-01-01 times, shown as printed. The first line of eRR.p (binary "
                 "bytes) and the shutdown step lines that start with a clock time are not rows. The history is a file the "
                 "device keeps: it spans the year 2026 (A-series) and the years 2024 to 2026 (S-series), and "
                 "the power off files hold 7 (A-series) and 2 (S-series) records and their BACKUP sections 7 and 7, so a reset that is not listed "
                 "says nothing about whether it happened.\n"
                 "Evidence tiers. Data-proven on two real bug reports (Samsung A-series and S-series on Android 16): 204 and 952 "
                 "rows, equal to the pipe-separated lines (190 and 943) and the record headers (14 and 9) counted in the raw "
                 "text. Constructed only: a negative offset, a record time in another zone, and the cuts. The other three reports do not print "
                 "these sections. SHUTDOWN CHECKPOINTS (a Motorola section) appears in one of the "
                 "five reports and is not read."
                 " Control characters in a value read from the report text are shown as spaces."
                 "\nOn the corpus the run gave s20fe_a13 10 rows and sharon_a14 213 rows; samsungs20_a13 and userb2_a13 gave none. An independent count of the raw text gave the same numbers.\nSource File is shown when the rows come from more than one bug report, or from a text inside a zip (it then names the zip member); with one plain text, that text is the source file of the artifact.",
        "paths": ('*/dumpstate.txt', '*/bugreport-*.txt', '*/bugreport-*.zip', '*/bugreports/bugreport-*.tmp',
                  '*/log/*dumpState*.zip', '*/log/dumpstate_*.zip'),
        "output_types": "standard",
        "artifact_icon": "power",
        "sample_data": {
            "emu_a15_bugreport_known_20261116": "Android 15 | emulator adb bugreport zip (known data) | 0 rows",
            "emu_a15_bugreport_adbreboot_known_20261116": "Android 15 | emulator adb bugreport zip (known data), rebooted with adb reboot | 0 rows",
            "s20fe_a13": "Android 13 | Samsung dumpState zip and two automatically generated dumpstate zips | 10 rows",
            "samsungs20_a13": "Android 13 | Samsung error dumpstate zip | 0 rows",
            "sharon_a14": "Android 14 | Samsung error dumpstate zip | 213 rows",
            "userb2_a13": "Android 13 | two partial Shell bug report texts (.tmp) | 0 rows",
        }
    },
}

import io
import re
import zipfile

from scripts import dumpstate_reader
from scripts import dumpstate_logscrash as logscrash
from scripts.artifacts.androidDropbox import _offset_ts, _text, _tombstone_proto_fields, _tombstone_text_fields
from scripts.ilapfuncs import artifact_processor, logfunc

TOMBSTONE_MEMBER = re.compile(r'^FS/data/tombstones/tombstone_\d+(?:\.pb)?$')
ANR_MEMBER = re.compile(r'^FS/data/anr/anr_[^/]*$')
TEXT_TOMBSTONE_CAP = 512 * 1024
PROTO_TOMBSTONE_CAP = 8 * 1024 * 1024


def _reports(context):
    """The bug report texts among the staged files, as (Source File label, Report) pairs."""
    return dumpstate_reader.load_reports(context.get_files_found(), context.get_relative_path, logfunc)


def _log_zone(label, report):
    if not report.clock.known:
        dumpstate_reader.say_once(logfunc, f'Bug report {label}: the report records no usable time zone, Time (UTC) is empty')


def _log_service_cuts(label, report, names):
    """Say so when the platform cut a dump of one of the services ``names`` (the rows from it may be partial)."""
    for section in report.sections:
        if section.kind == 'service' and section.name in names and section.timeout_ms:
            dumpstate_reader.say_once(logfunc, f'Bug report {label}: the {section.name} service dump was cut by a '
                                               f'{section.timeout_ms} ms timeout, the rows from it may be partial')


def _log_unparsed(label, report, names):
    """Say how many non-blank lines of the logcat sections ``names`` were not in logcat form (they are not rows)."""
    for name in names:
        count = logscrash.tables(report).unparsed.get(name)
        if count:
            dumpstate_reader.say_once(logfunc, f'Bug report {label}: {count} non-blank lines of {name} are not in logcat '
                                               f'form and are not rows')


def _open_zip(path, label):
    """The opened zip of a bug report, or None (and one log line) when it cannot be opened."""
    try:
        return zipfile.ZipFile(path)
    except dumpstate_reader.READ_ERRORS as error:
        dumpstate_reader.say_once(logfunc, f'Bug report {label}: could not open the zip: {error}')
        return None


def _zip_sources(reports):
    """``[(zip path, Source File label)]`` for the reports whose text sits inside a zip (each zip once)."""
    found = {}
    for label, report in reports:
        if report.source.member:
            found.setdefault(report.source.path, label.partition('!/')[0])
    return list(found.items())


def _member_lines(archive, name):
    """The lines of one zip member as text, split on newlines only."""
    stream = io.BufferedReader(archive.open(name), buffer_size=1 << 20)
    try:
        for raw in dumpstate_reader.iter_lines(stream):
            if raw.endswith(b'\n'):
                raw = raw[:-1]
                if raw.endswith(b'\r'):
                    raw = raw[:-1]
            yield raw.decode('utf-8', 'replace')
    finally:
        stream.close()


# ---------------------------------------------------------------------------------------------
# Logcat
# ---------------------------------------------------------------------------------------------
def _log_rows(context, table, sections, with_section):
    headers = [('Time (UTC)', 'datetime'), 'Time As Printed', 'UID', 'PID', 'TID', 'Level', 'Tag', 'Message', 'Buffer']
    if with_section:
        headers.append('Source Section')
    headers += ['Source Line', 'Source File']
    rows = []
    reports = _reports(context)
    for label, report in reports:
        _log_zone(label, report)
        _log_unparsed(label, report, sections)
        for item in getattr(logscrash.tables(report), table):
            if item[0] in sections:
                row = [logscrash.logcat_utc(report, item[1]), item[1], item[2], item[3], item[4], item[5], item[6], item[7],
                       item[8]]
                if with_section:
                    row.append(item[0])
                rows.append(tuple(row + [item[9], label]))
    return dumpstate_reader.name_reports(headers, rows, reports, context.get_files_found())


@artifact_processor
def bugreport_system_log(context):
    return _log_rows(context, 'system_log', ('SYSTEM LOG', 'SYSTEM LOG AFTER DONE'), True)


@artifact_processor
def bugreport_event_log(context):
    return _log_rows(context, 'event_log', ('EVENT LOG',), False)


# ---------------------------------------------------------------------------------------------
# Kernel log
# ---------------------------------------------------------------------------------------------
@artifact_processor
def bugreport_kernel_log(context):
    headers = ('Seconds Since Boot (as printed)', 'Level (as printed)', 'CPU or Task (as printed)', 'Message',
               'Source Section', 'Source Line', 'Source File')
    rows = []
    reports = _reports(context)
    for label, report in reports:
        for item in logscrash.tables(report).kernel_lines:
            rows.append((item[1], item[2], item[3], item[4], item[0], item[5], label))
    return dumpstate_reader.name_reports(headers, rows, reports, context.get_files_found())


# ---------------------------------------------------------------------------------------------
# Thread dumps
# ---------------------------------------------------------------------------------------------
def _thread_row(report, item, source_file):
    moment = logscrash.stamp_utc(report, item[3])[0] if item[3] else None
    return (moment, item[3], item[1], item[2], item[4], item[5], item[6], item[7], item[8], item[9], item[10], item[11],
            item[12], item[13], item[14], item[15], item[16], item[17], item[18], item[0], item[19], source_file)


def _first_process(rows):
    """The threads of the first process dumped in each section or anr file: the app the ANR was raised for."""
    first = {}
    kept = []
    for row in rows:
        key = (row[-1], row[19])
        if first.setdefault(key, row[2]) == row[2]:
            kept.append(row)
    return kept


@artifact_processor
def bugreport_anr_threads(context):
    headers = (('Dump Time (UTC)', 'datetime'), 'Dump Time As Printed', 'Process ID', 'Process', 'Subject', 'Thread',
               'Daemon', 'Priority', 'Thread ID', 'State', 'System Thread ID', 'Nice', 'Cgroup', 'OS State',
               'User Ticks', 'System Ticks', 'Core', 'Top Frame', 'Frames', 'Source Section', 'Source Line', 'Source File')
    rows = []
    reports = _reports(context)
    for label, report in reports:
        _log_zone(label, report)
        rows.extend(_thread_row(report, item, label) for item in logscrash.tables(report).anr_threads)
    for path, label in _zip_sources(reports):
        report = [one for _label, one in reports if one.source.path == path][0]
        archive = _open_zip(path, label)
        if archive is None:
            continue
        with archive:
            for name in sorted(info.filename for info in archive.infolist() if ANR_MEMBER.match(info.filename)):
                try:
                    found, full = logscrash.read_trace_text(name, _member_lines(archive, name), dumpstate_reader.MAX_ROWS)
                except dumpstate_reader.READ_ERRORS as error:
                    dumpstate_reader.say_once(logfunc, f'Bug report {label}: {name} could not be read: {error}')
                    continue
                if full:
                    dumpstate_reader.say_once(logfunc, f'Bug report {label}: {name} holds more than '
                                                       f'{dumpstate_reader.MAX_ROWS} threads, the rest were not kept')
                rows.extend(_thread_row(report, item, label) for item in found)
    return dumpstate_reader.name_reports(headers, _first_process(rows), reports, context.get_files_found())


# ---------------------------------------------------------------------------------------------
# Tombstones inside the zip
# ---------------------------------------------------------------------------------------------
BLANK_TOMBSTONE = dict.fromkeys(('process', 'cmdline', 'thread', 'pid', 'tid', 'uid', 'signal', 'abort', 'uptime', 'build',
                                 'when'), '')


@artifact_processor
def bugreport_tombstones(context):
    headers = (('Timestamp (UTC)', 'datetime'), 'Process', 'Command Line', 'Thread', 'PID', 'TID', 'UID', 'Signal',
               'Abort Message', 'Process Uptime', 'Build Fingerprint', 'Format', 'Size (bytes)', 'Zip Member',
               'Source File')
    rows = []
    reports = _reports(context)
    for path, label in _zip_sources(reports):
        archive = _open_zip(path, label)
        if archive is None:
            continue
        with archive:
            for info in sorted(archive.infolist(), key=lambda item: item.filename):
                name = info.filename
                if not TOMBSTONE_MEMBER.match(name):
                    continue
                is_proto = name.endswith('.pb')
                fields = None
                try:
                    with archive.open(name) as handle:
                        data = handle.read((PROTO_TOMBSTONE_CAP if is_proto else TEXT_TOMBSTONE_CAP) + 1)
                    data = data[:PROTO_TOMBSTONE_CAP if is_proto else TEXT_TOMBSTONE_CAP]
                    if data:
                        fields = _tombstone_proto_fields(data) if is_proto else _tombstone_text_fields(_text(data))
                except dumpstate_reader.READ_ERRORS as error:
                    dumpstate_reader.say_once(logfunc, f'Bug report {label}: {name} could not be read: {error}')
                if fields is None:
                    dumpstate_reader.say_once(logfunc, f'Bug report {label}: {name} ({info.file_size} bytes) holds no '
                                                       f'tombstone fields, its row is blank')
                    fields = BLANK_TOMBSTONE
                rows.append((_offset_ts(fields['when']) or None, fields['process'], fields['cmdline'], fields['thread'],
                             str(fields['pid']), str(fields['tid']), str(fields['uid']), fields['signal'], fields['abort'],
                             fields['uptime'], fields['build'], 'protobuf' if is_proto else 'text', info.file_size, name,
                             label))
    return dumpstate_reader.name_reports(headers, rows, reports, context.get_files_found())


# ---------------------------------------------------------------------------------------------
# Dropbox
# ---------------------------------------------------------------------------------------------
@artifact_processor
def bugreport_dropbox_entries(context):
    headers = (('Time (UTC)', 'datetime'), 'Time As Printed', 'Tag', 'Content', 'Size (bytes)', 'Process', 'PID', 'UID',
               'Packages', 'Foreground', 'Subject', 'First Body Line', 'Preview', 'Source Section', 'Source Line',
               'Source File')
    rows = []
    reports = _reports(context)
    for label, report in reports:
        _log_zone(label, report)
        _log_service_cuts(label, report, ('dropbox',))
        store = logscrash.tables(report)
        listed = [(contents, maximum) for _section, contents, maximum in store.dropbox_totals if contents]
        if listed:
            dumpstate_reader.say_once(logfunc, f'Bug report {label}: the dropbox prints "{listed[0][0]}"'
                                               f'{"; " + listed[0][1] if listed[0][1] else ""}')
        for item in store.dropbox_entries:
            rows.append((logscrash.stamp_utc(report, item[1])[0], item[1], item[2], item[3], item[4], item[5], item[6],
                         item[7], item[8], item[9], item[10], item[11], item[12], item[0], item[13], label))
    return dumpstate_reader.name_reports(headers, rows, reports, context.get_files_found())


# ---------------------------------------------------------------------------------------------
# Reset reasons
# ---------------------------------------------------------------------------------------------
NOTE_NO_OFFSET = 'printed without an offset, converted with the report time zone'


@artifact_processor
def bugreport_reset_reasons(context):
    headers = (('Time (UTC)', 'datetime'), 'Time As Printed', 'Time Note', 'Form', 'Event', 'Flag', 'Detail',
               'Caller Frames', 'Source Section', 'Source Line', 'Source File')
    rows = []
    reports = _reports(context)
    for label, report in reports:
        for item in logscrash.tables(report).reset_events:
            wall = logscrash.record_time_text(item[1]) if item[2] == 'record' else item[1]
            moment, note = logscrash.stamp_utc(report, wall)
            has_offset = item[2] != 'record' and wall[-5:-4] in ('+', '-') and wall[-4:].isdigit()
            if not has_offset and not note:
                note = NOTE_NO_OFFSET
            elif not has_offset and note:
                note = NOTE_NO_OFFSET + '; ' + note
            rows.append((moment, item[1], note, item[2], item[3], item[4], item[5], item[6], item[0], item[7], label))
    return dumpstate_reader.name_reports(headers, rows, reports, context.get_files_found())

