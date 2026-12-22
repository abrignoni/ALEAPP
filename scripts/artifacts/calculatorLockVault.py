__artifacts_v2__ = {
    "calculatorvault_hidden_files": {
        "name": "Calculator Lock - Hidden Files",
        "description": "Rows from the Hide table of note_contact.db, each pairing a file name "
                       "with a path string, matched where possible to a file of that name under "
                       "the app's storage folder",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-11-23",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "com.calculator.lock.hide.photo.video shows a working calculator, and in a known-data test of"
                 " version 1.94 on 2026-09-28 it opened its storage area when the stored passcode was entered "
                 "on it. note_contact.db is a plaintext SQLite database; no decryption is involved. Hide has "
                 "two columns, hide_name and hide_path. On the corpus below hide_name matched a file of the "
                 "same name under Pictures/.Calculator_Lock/Photos and hide_path held a path under "
                 "Download/Imgur. The bytes of the matched file were an unencrypted JPEG, so the content is "
                 "readable without the passcode; this was observed on one file in one corpus and is not "
                 "established for other versions or file types. The five storage subfolders (Photos, Videos, "
                 "Files, Intruder, Recycle_bin) are the literals built in class c5.a of base.apk from the same"
                 " extraction. Each Android user's note_contact.db is read, with the duplicate storage paths "
                 "of one database read once. Android User names the user whose app folder holds the database "
                 "when databases of more than one user are read, and is blank otherwise, as on the corpus "
                 "below. A Hide row is matched by name to a file under the .Calculator_Lock folder of the same"
                 " Android user's external storage, the user being read from storage paths such as "
                 "data/media/N and mnt/pass_through/N/emulated/N, or by name alone when the path of the "
                 "database or of the file names no user, as a path under sdcard/ does. When that folder holds "
                 "more than one file of the name, the one whose evidence path sorts first is matched. File "
                 "Located In Extraction reads No when no file matched, and File Modified Time, File Modified "
                 "(no zone, as stored), Hidden File, Storage Subfolder, Detected Format, File Size (bytes) and"
                 " Storage Path are then blank. When this was written, pixel7a_a14 was the only registered "
                 "image found to carry the app, and it holds data for one Android user. Reading a second "
                 "user's database and storage folder has not been exercised on a registered image. File "
                 "Modified Time is the UTC modification time the tool reads from the input for the file. It is"
                 " blank when the tool holds no record for the file. For a folder input it is the time of the "
                 "copy on the examiner's disk. On pixel7a_a14 the one matched storage file had a UTC time. "
                 "When the tool reads no UTC modification time, File Modified Time is blank. If the input "
                 "holds a date and time with no zone, File Modified (no zone, as stored) shows it as text, "
                 "with no zone conversion. That is the case for a FAT directory entry, an exFAT directory "
                 "entry (its stored UTC offset is not applied or shown here) and a zip entry from which no UTC"
                 " modification time is read, for example one with only its DOS date and time, or with an "
                 "extra field whose modification time is missing, 0 or unreadable. Which zone such a reading "
                 "is in is not established. A recorded time of 0 is treated as no time. Both columns are blank"
                 " when the input holds neither. A zip entry's DOS date and time is shown as decoded, with no "
                 "validity check, so an unset one reads 1980-00-00 00:00:00. File Modified (no zone, as "
                 "stored) had no value on any row of the registered images in sample_data on a run of "
                 "2026-11-23. The reading was exercised on constructed FAT32, exFAT and DOS-only zip inputs "
                 "under two examiner time zones. The UTC column was blank, the no-zone column showed the value"
                 " decoded separately from the input for each file, and it did not change with the zone. The "
                 "staged copy's own time is not reported. A move within one volume can preserve a file's "
                 "modification time, so File Modified Time does not establish when the file reached the "
                 "storage folder.",
        "paths": (
            '*/com.calculator.lock.hide.photo.video/databases/note_contact.db*',
            '*/.Calculator_Lock/*',
        ),
        "output_types": "standard",
        "artifact_icon": "eye-off",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.calculator.lock.hide.photo.video | 1 row",
        },
    },
    "calculatorvault_storage_media": {
        "name": "Calculator Lock - Storage Folder Media",
        "description": "Files present under the .Calculator_Lock folder on external storage, with "
                       "the format detected from each file's own bytes, including files the Hide "
                       "table does not name",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-11-23",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Every file found under a .Calculator_Lock folder gets one row, whether or not the Hide table"
                 " names it, so files present on storage without a database row are not dropped. One file can "
                 "sit under several storage paths of one user in an extraction (data/media/N, "
                 "mnt/pass_through/N/emulated/N, storage/emulated/N and others); those count once, reported "
                 "under the evidence path that sorts first. Detected Format comes from the leading bytes of "
                 "each file, not from its extension. Named In Hide Table and Recorded Path From Hide Table "
                 "come from the Hide table of the note_contact.db of the Android user whose storage holds the "
                 "file, or by name alone when the path of the file or of the database names no user, as a path"
                 " under sdcard/ does. The comparison is by file name, so two files of one name in different "
                 "subfolders are both reported as named. The Intruder subfolder is one of the five names built"
                 " in class c5.a of base.apk; the app contains a TakePictureActivity and a TAKE_PICTURE "
                 "preference, which was false in the tested corpus. Only a Photos file was present in that "
                 "corpus, so this artifact's handling of Intruder, Videos, Files and Recycle_bin content has "
                 "not been exercised on the app's own data. Android User names the user whose storage holds "
                 "the file when files or databases of more than one user are read, and is blank otherwise, as "
                 "on the corpus below. When this was written, pixel7a_a14 was the only registered image found "
                 "to carry the app, and it holds data for one Android user. Reading a second user's database "
                 "and storage folder has not been exercised on a registered image. File Modified Time is the "
                 "UTC modification time the tool reads from the input for the file. It is blank when the tool "
                 "holds no record for the file. For a folder input it is the time of the copy on the "
                 "examiner's disk. On pixel7a_a14 the one matched storage file had a UTC time. When the tool "
                 "reads no UTC modification time, File Modified Time is blank. If the input holds a date and "
                 "time with no zone, File Modified (no zone, as stored) shows it as text, with no zone "
                 "conversion. That is the case for a FAT directory entry, an exFAT directory entry (its stored"
                 " UTC offset is not applied or shown here) and a zip entry from which no UTC modification "
                 "time is read, for example one with only its DOS date and time, or with an extra field whose "
                 "modification time is missing, 0 or unreadable. Which zone such a reading is in is not "
                 "established. A recorded time of 0 is treated as no time. Both columns are blank when the "
                 "input holds neither. A zip entry's DOS date and time is shown as decoded, with no validity "
                 "check, so an unset one reads 1980-00-00 00:00:00. File Modified (no zone, as stored) had no "
                 "value on any row of the registered images in sample_data on a run of 2026-11-23. The reading"
                 " was exercised on constructed FAT32, exFAT and DOS-only zip inputs under two examiner time "
                 "zones. The UTC column was blank, the no-zone column showed the value decoded separately from"
                 " the input for each file, and it did not change with the zone. The staged copy's own time is"
                 " not reported. A move within one volume can preserve a file's modification time, so File "
                 "Modified Time does not establish when the file reached the storage folder.",
        "paths": (
            '*/.Calculator_Lock/*',
            '*/com.calculator.lock.hide.photo.video/databases/note_contact.db*',
        ),
        "output_types": "standard",
        "artifact_icon": "image",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.calculator.lock.hide.photo.video | 1 row",
        },
    },
    "calculatorvault_notes": {
        "name": "Calculator Lock - Notes",
        "description": "Rows from the Note table of note_contact.db, holding a title, a body and "
                       "a date string",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-09-28",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "note_date is stored as text, not as an epoch value. In base.apk from the same "
                 "extraction (version 1.94), apart from the CREATE TABLE statement in class a5.a, "
                 "the only methods whose bytecode names note_date are method x of class a5.a, "
                 "which reads the Note table, and method z of "
                 "com.calculator.lock.hide.photo.video.activity.AddNewNoteActivity. Decompiled "
                 "with jadx 1.5.6, method z formats the current date with a SimpleDateFormat of "
                 "dd-MM-yyyy and writes it to note_date both when it inserts a new Note row and "
                 "when it updates an existing one, so the value is the date of that method's "
                 "latest insert or update, not necessarily the date the note was created. The "
                 "APK's dex files hold 16 strings containing yyyy. dd-MM-yyyy and dd/MM/yyyy are "
                 "the only two with a numeric day and month and the year last, and both are day "
                 "first; the other 14 name the month or start with the year. MM-dd-yyyy and "
                 "MM/dd/yyyy occur in none of the APK's files, read as ASCII or UTF-16. On the "
                 "corpus below the one row stores 04-02-2024, and Joshua Hickman's creation "
                 "document for that image records a note created in the app on 2024-02-04 and "
                 "lists no later action on it, which agrees with the day-first reading. "
                 "Reference: Joshua Hickman, 'Android 14 Image', "
                 "https://thebinaryhick.blog/wp-content/uploads/2024/09/Android14-ImageCreation.pdf, "
                 "page 5. The Note Date column restates that date as 00:00:00 UTC so the row can "
                 "sort and reach the timeline. The record carries no time and no zone, so that "
                 "time component is supplied by this parser and is not from the data; Note Date "
                 "(as stored) holds the original string. Each Android user's note_contact.db is "
                 "read, with the duplicate storage paths of one database read once. Android User "
                 "names the user whose app folder holds the database when databases of more than "
                 "one user are read, and is blank otherwise, as on the corpus below. pixel7a_a14, "
                 "the only registered corpus found to carry the app, holds its data for one "
                 "Android user only, so reading a second user's database was checked on a "
                 "constructed extraction.",
        "paths": ('*/com.calculator.lock.hide.photo.video/databases/note_contact.db*',),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.calculator.lock.hide.photo.video | 1 row",
        },
    },
    "calculatorvault_contacts": {
        "name": "Calculator Lock - Contacts",
        "description": "Rows from the Contact table of note_contact.db, holding a name and a "
                       "number string",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-09-28",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "The table has three columns, contact_id, contact_name and contact_number, and "
                 "carries no timestamp. It held no rows in the corpus below, so this artifact has "
                 "not been exercised on rows the app wrote; an empty table is not evidence the "
                 "feature was unused. A corpus with rows in this table would close that gap. Each "
                 "Android user's note_contact.db is read, with the duplicate storage paths of one "
                 "database read once. Android User names the user whose app folder holds the "
                 "database when databases of more than one user are read, and is blank otherwise. "
                 "pixel7a_a14, the only registered corpus found to carry the app, holds its data "
                 "for one Android user only, so reading a second user's database was checked on a "
                 "constructed extraction, with rows added to a copy of the database.",
        "paths": ('*/com.calculator.lock.hide.photo.video/databases/note_contact.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "users",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.calculator.lock.hide.photo.video | 0 rows",
        },
    },
    "calculatorvault_files": {
        "name": "Calculator Lock - Files",
        "description": "Rows from the File table of note_contact.db, holding a title, two path "
                       "strings, a MIME type and a date string",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-09-28",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "file_date is stored as text. The pattern dd-MM-yyyy is referenced by "
                 "com.calculator.lock.hide.photo.video.activity.home_activities.FileActivity in "
                 "base.apk from the same extraction. file_extend holds a MIME type, not an "
                 "extension. In that APK (version 1.94), apart from the CREATE TABLE statement, "
                 "only methods s and b of class a5.a name file_extend: s reads the File table, and "
                 "b, decompiled with jadx 1.5.6, writes the MIME type Android's MimeTypeMap "
                 "returns for the extension of file_path, or no value when none is found. The "
                 "MIME Type column reports it as stored. The File Date column restates that date as "
                 "00:00:00 UTC; the record carries no time and no zone, so that time component is "
                 "supplied by this parser. The table held no rows in the corpus below, so this "
                 "artifact has not been exercised on rows the app wrote, and the meaning of "
                 "file_path against file_org_path is taken from the column names alone and is not "
                 "otherwise established. Each Android user's note_contact.db is read, with the "
                 "duplicate storage paths of one database read once. Android User names the user "
                 "whose app folder holds the database when databases of more than one user are "
                 "read, and is blank otherwise. pixel7a_a14, the only registered corpus found to "
                 "carry the app, holds its data for one Android user only, so reading a second "
                 "user's database was checked on a constructed extraction, with rows added to a "
                 "copy of the database.",
        "paths": ('*/com.calculator.lock.hide.photo.video/databases/note_contact.db*',),
        "output_types": "standard",
        "artifact_icon": "file",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.calculator.lock.hide.photo.video | 0 rows",
        },
    },
    "calculatorvault_deleted_data": {
        "name": "Calculator Lock - Deleted Data",
        "description": "Rows from the Delete_Data table of note_contact.db, pairing a name with a "
                       "date string",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-09-28",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "The table has two columns, delete_name and delete_date. The pattern dd/MM/yyyy "
                 "is referenced by "
                 "com.calculator.lock.hide.photo.video.activity.home_activities.RecycleBinActivity "
                 "in base.apk from the same extraction, and Recycle_bin is one of the five storage "
                 "subfolder names built in class c5.a. What the app writes here, and whether a row "
                 "corresponds to a file still present under Recycle_bin, was not established. The "
                 "table held no rows in the corpus below, so this artifact has not been exercised "
                 "on rows the app wrote. Each Android user's note_contact.db is read, with the "
                 "duplicate storage paths of one database read once. Android User names the user "
                 "whose app folder holds the database when databases of more than one user are "
                 "read, and is blank otherwise. pixel7a_a14, the only registered corpus found to "
                 "carry the app, holds its data for one Android user only, so reading a second "
                 "user's database was checked on a constructed extraction, with rows added to a "
                 "copy of the database.",
        "paths": ('*/com.calculator.lock.hide.photo.video/databases/note_contact.db*',),
        "output_types": "standard",
        "artifact_icon": "trash-2",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.calculator.lock.hide.photo.video | 0 rows",
        },
    },
    "calculatorvault_browser_history": {
        "name": "Calculator Lock - Browser History",
        "description": "Rows from the History table of note_contact.db, whose columns are named "
                       "for a name, a URL, an image and a date",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-09-28",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "base.apk from the same extraction (version 1.94) contains a BrowserActivity and "
                 "a RoboWebView under the package's webview namespace, but its dex files name the "
                 "History table and its columns only inside the CREATE TABLE and DROP TABLE "
                 "statements of class a5.a, which opens note_contact.db, so no code that writes "
                 "this table was found in that version, and the Browser History name rests on the "
                 "column names alone. With no writer found, the format of history_date is not "
                 "established. The History Date column is parsed with dd-MM-yyyy and dd/MM/yyyy, "
                 "the only two of the 16 strings containing yyyy in those dex files that have a "
                 "numeric day and month and the year last; both are day first. A value in any "
                 "other form is left unparsed and appears only in History Date (as stored). The "
                 "History table held no rows in the corpus below, so this artifact has not been "
                 "exercised on rows the app wrote. A separate HISTORY.DB, which class d5.e fills "
                 "with calculator_name and expression rows, is a different file, reported by "
                 "Calculator Lock - Calculator History; none was in the corpus below. Each "
                 "Android user's note_contact.db is read, with the duplicate storage paths of one "
                 "database read once. Android User names the user whose app folder holds the "
                 "database when databases of more than one user are read, and is blank otherwise. "
                 "pixel7a_a14, the only registered corpus found to carry the app, holds its data "
                 "for one Android user only, so reading a second user's database was checked on a "
                 "constructed extraction, with rows added to a copy of the database.",
        "paths": ('*/com.calculator.lock.hide.photo.video/databases/note_contact.db*',),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.calculator.lock.hide.photo.video | 0 rows",
        },
    },
    "calculatorvault_preferences": {
        "name": "Calculator Lock - Preferences",
        "description": "Preference names and values from the app's shared_prefs file, with listed app state, "
                       "language and ad consent entries left out, including the PASSWORD entry, which the tested "
                       "version stores in plain text",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "One row per entry of com.calculator.lock.hide.photo.video_preferences.xml, apart from "
                 "key.KEY_FIRST_LAUNCH_3, key.KEY_LANGUAGE, HOME_PRESS, COUNT_SKIP_SECURE_QUESTION and the "
                 "IABTCF_ names, which are left out by name. Their names suggest app state, a language setting "
                 "and ad consent settings; what the app does with the four named entries was not established "
                 "from its code. The log counts the entries left out of each file. An entry under any other "
                 "name is reported. Each Android user's copy of the file is read, with the duplicate storage "
                 "paths of one copy read once. Android User names the user whose app folder holds the copy "
                 "when copies from more than one user are read, and is blank otherwise, as on the corpus "
                 "below. pixel7a_a14, the only registered corpus found to carry the app, holds its data for "
                 "one Android user only, so reading a second user's copy was checked on a constructed "
                 "extraction. The Observed Use column is filled for PASSWORD and TAKE_PICTURE, naming every "
                 "class of base.apk from the same extraction (version 1.94) whose bytecode names that "
                 "preference and, from the jadx 1.5.6 decompilation, whether it reads or writes it; l4.b and "
                 "m4.i are obfuscated names from that build. Observed Use is blank for the other names, and a "
                 "blank is not a finding that no class reads them. The PASSWORD entry held a plain text value "
                 "in the corpus below, which is a finding about how the app stores that value on that version, "
                 "not about any other version. The IABTCF_ names follow the IAB Transparency and Consent "
                 "Framework key naming (Reference: IAB Tech Lab, 'Consent Management Platform API', TCF v2, "
                 "https://github.com/InteractiveAdvertisingBureau/GDPR-Transparency-and-Consent-Framework/blob/e8db2af0d3eb13723496282c382bb4421cd1f44e/TCFv2/IAB%20Tech%20Lab%20-%20CMP%20API%20v2.md).",
        "paths": ('*/com.calculator.lock.hide.photo.video/shared_prefs/'
                  'com.calculator.lock.hide.photo.video_preferences.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "key",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.calculator.lock.hide.photo.video | 3 rows",
        },
    },
    "calculatorvault_calculator_history": {
        "name": "Calculator Lock - Calculator History",
        "description": "Rows from the history table of HISTORY.DB, each a calculator entry and the "
                       "result the app computed for it",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-28",
        "last_update_date": "2026-09-28",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "HISTORY.DB is a separate database the app keeps beside note_contact.db. Known "
                 "data made on 2026-09-28 with this app, version 1.94, on an Android 15 emulator "
                 "showed the following. The file did not exist until the first entry was saved. "
                 "Three wrong passcodes, a sum, a subtraction and a multiplication, each "
                 "finished with =, saved one row each. The correct passcode, 11223344 (the reset "
                 "code the app's own intro screen names) and an entry ending in an operator, "
                 "which the calculator showed as 0.0, saved nothing. Rows were saved from the "
                 "calculator the app opens on (CalculatorActivity), from the calculator overlay "
                 "of the screens built on the obfuscated class l4.b, shown when the app was "
                 "reopened from Recents, and from a third calculator screen, "
                 "LockScreenCalculatorActivity. No code in 1.94 was found that starts that third "
                 "screen by name: the dex files hold no class constant for it, and the string "
                 "constants naming it are log tags. The manifest exports it, so another app or "
                 "adb can start it; the test started it with adb. The manifest also names it as "
                 "the parent screen of the vault (MainActivity), a route through Up navigation, "
                 "but the vault showed no Up button in the test. A row does not record which "
                 "screen saved it. Each row holds the entry and the "
                 "result the app computed, written as entry = result with the result as a "
                 "decimal (19.0) and the multiplication key saved as *. Entry and Result split "
                 "that text at the first ' = ', and Expression (as stored) keeps it whole. "
                 "calculator_name held STANDARD on every row, the constant the app writes, and "
                 "is not reported. Rows carry no time of their own. Row ID followed the order "
                 "the entries were saved, and in the test the file's own modification time "
                 "moved only when a row was saved, so there it marked the latest saved entry, "
                 "not every row. A row does not establish who typed the entry or whether it was "
                 "meant as a passcode; compare Entry with the PASSWORD value in Calculator Lock "
                 "- Preferences. In 1.94 no code reads these rows back or deletes them "
                 "(decompiled with jadx 1.5.6 and checked against the dex bytecode). Android "
                 "User names the user whose app folder holds the file when files from more than "
                 "one user are read, and is blank otherwise, as in the test; reading a second "
                 "user's file was checked on a constructed extraction. Of the 42 "
                 "registered Android corpora that could be searched when this was written, only "
                 "pixel7a_a14 carries "
                 "the app, and it holds no HISTORY.DB.",
        "paths": ('*/com.calculator.lock.hide.photo.video/databases/HISTORY.DB*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "hash",
        "sample_data": {
            "pixel7a_a14": "Android 14 | com.calculator.lock.hide.photo.video | 0 rows",
        },
    },
}

import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (
    artifact_processor,
    check_in_media,
    convert_unix_ts_to_utc,
    get_sqlite_db_records,
    logfunc,
)

# Storage subfolder names built in class c5.a of base.apk. Used to label a file by the
# folder it sits in rather than to assert what the app does with each folder.
STORAGE_FOLDERS = ('Photos', 'Videos', 'Files', 'Intruder', 'Recycle_bin')

# dd-MM-yyyy and dd/MM/yyyy: of the 16 strings containing yyyy in the dex files of base.apk
# (version 1.94), the only two with a numeric day and month and the year last. Both are day
# first, so a value parses the same way whichever one wrote it.
DATE_FORMATS = ('%d-%m-%Y', '%d/%m/%Y')

PREFERENCE_HEADERS = (
    'Preference',
    'Value',
    'Stored Type',
    'Observed Use',
    'Android User',
)

# Names left out of Preferences: by name they look like launch, language, home key and prompt state.
# IABTCF_ names (ad consent) are left out by prefix. Any other name is reported.
APP_STATE_PREFERENCES = ('key.KEY_FIRST_LAUNCH_3', 'key.KEY_LANGUAGE', 'HOME_PRESS', 'COUNT_SKIP_SECURE_QUESTION')

# For each name, every class of base.apk (version 1.94) whose bytecode names it, found by
# scanning the dex bytecode for the string, with reads and writes told apart in the jadx
# 1.5.6 decompilation; l4.b and m4.i are obfuscated app classes. Names not listed here are
# reported without a use, rather than guessed at.
PREFERENCE_USE = {
    'PASSWORD': 'Read and written by CalculatorActivity, LockScreenCalculatorActivity, '
                'ChangePassword and the obfuscated app class l4.b, and read by the obfuscated '
                'app class m4.i (from app code)',
    'TAKE_PICTURE': 'Written by SettingActivity and read by SettingActivity, CalculatorActivity, '
                    'LockScreenCalculatorActivity and the obfuscated app class l4.b; the app '
                    'also contains a TakePictureActivity and an Intruder storage subfolder '
                    '(from app code)',
}

# The Android user whose app folder holds a file: data/data is user 0, and data/user/N and
# data_mirror/data_ce/<volume>/N are user N. Anchored on the package's own folder.
APP_FOLDER_USER = (
    re.compile(r'(?:^|/)data/data/com\.calculator\.lock\.hide\.photo\.video/'),
    re.compile(r'(?:^|/)data/user/(\d+)/com\.calculator\.lock\.hide\.photo\.video/'),
    re.compile(r'(?:^|/)data_mirror/data_ce/[^/]+/(\d+)/com\.calculator\.lock\.hide\.photo\.video/'),
)

# The app's storage folder on external storage, matched as a path segment.
STORAGE_FOLDER = re.compile(r'(?:^|/)(\.Calculator_Lock/)')

# The Android user whose external storage holds a file. The registered extractions spell
# one user's storage as data/media/N, media/N (a userdata partition image),
# storage/emulated/N and several mnt/.../emulated/N views; sdcard/ names no user.
STORAGE_USER = re.compile(r'(?:^|/)(?:media|emulated)/(\d+)/')

# Leading-byte signatures, checked because a file name in this storage folder is not
# evidence of the file's type.
SIGNATURES = (
    (b'\xff\xd8\xff', 'JPEG', 'image/jpeg', 'jpg'),
    (b'\x89PNG\r\n\x1a\n', 'PNG', 'image/png', 'png'),
    (b'GIF87a', 'GIF', 'image/gif', 'gif'),
    (b'GIF89a', 'GIF', 'image/gif', 'gif'),
    (b'BM', 'BMP', 'image/bmp', 'bmp'),
    (b'%PDF', 'PDF', 'application/pdf', 'pdf'),
    (b'OggS', 'OGG', 'audio/ogg', 'ogg'),
    (b'fLaC', 'FLAC', 'audio/flac', 'flac'),
    (b'\x1aE\xdf\xa3', 'Matroska or WebM', 'video/webm', 'webm'),
    (b'\x00\x00\x01\xba', 'MPEG program stream', 'video/mpeg', 'mpg'),
    (b'\x00\x00\x01\xb3', 'MPEG video', 'video/mpeg', 'mpg'),
    (b'ID3', 'MP3', 'audio/mpeg', 'mp3'),
    (b'\xff\xfb', 'MP3', 'audio/mpeg', 'mp3'),
    (b'PK\x03\x04', 'ZIP container', 'application/zip', 'zip'),
    (b'\xd0\xcf\x11\xe0', 'OLE compound file', 'application/x-ole-storage', ''),
)


def _sniff(head):
    """Return (label, mime, extension) read from a file's leading bytes."""
    for magic, label, mime, extension in SIGNATURES:
        if head.startswith(magic):
            return label, mime, extension
    if head[4:8] == b'ftyp':
        brand = head[8:12]
        if brand.startswith(b'qt'):
            return 'QuickTime', 'video/quicktime', 'mov'
        if brand[:3] in (b'hei', b'mif', b'msf'):
            return 'HEIF', 'image/heic', 'heic'
        if brand[:3] == b'3gp':
            return '3GP', 'video/3gpp', '3gp'
        return 'MP4', 'video/mp4', 'mp4'
    if head[:4] == b'RIFF':
        if head[8:12] == b'WEBP':
            return 'WebP', 'image/webp', 'webp'
        if head[8:12] == b'AVI ':
            return 'AVI', 'video/x-msvideo', 'avi'
        if head[8:12] == b'WAVE':
            return 'WAV', 'audio/wav', 'wav'
        return 'RIFF container', '', ''
    return '', '', ''


def _read_head(path, length=32):
    try:
        with open(path, 'rb') as handle:
            return handle.read(length)
    except OSError as error:
        logfunc(f'Calculator Lock: could not read {path}: {error}')
        return b''


def _app_date(value):
    """Restate a day-first text date as midnight UTC, or return '' when it does not parse.

    The stored value carries no time and no zone. The time component below is supplied
    here so the row sorts and reaches the timeline; it is not from the record.
    """
    if not value:
        return ''
    text = str(value).strip()
    for date_format in DATE_FORMATS:
        try:
            parsed = datetime.strptime(text, date_format)
        except ValueError:
            continue
        return parsed.replace(tzinfo=timezone.utc)
    return ''


def _storage_folder(path):
    """Name the .Calculator_Lock subfolder a file sits in, or '' when it is not one."""
    parent = os.path.basename(os.path.dirname(str(path)))
    return parent if parent in STORAGE_FOLDERS else ''


def _usable(value):
    """Whether a recorded time is a nonzero, finite number."""
    return isinstance(value, (int, float)) and value != 0 and value == value and abs(value) != float('inf')


def _file_times(seeker, path):
    """(UTC seconds, reading with no zone) the input records for a staged file.

    The staged copy's own time is not used: for a FAT, exFAT or DOS-only zip reading it is
    that reading placed in the examiner's time zone.
    """
    infos = getattr(seeker, 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare)
                 if name in infos), None)
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if _usable(modified):
        return modified, ''
    # a reading with no zone comes before the older field, which is never read as its UTC time
    reading = getattr(times, 'modified_no_zone', None)
    if reading:
        return None, reading
    modified = getattr(info, 'modification_date', None)
    if _usable(modified):
        return modified, ''
    return None, ''


def _user_order(user):
    """Sort key putting a path that names no user first, then users in numeric order."""
    return (0, 0) if not user.isdigit() else (1, int(user))


def _storage_user(relative_path):
    """The Android user whose external storage holds a file, or '' when the path shows none."""
    relative = str(relative_path).replace('\\', '/')
    folder = STORAGE_FOLDER.search(relative)
    users = STORAGE_USER.findall(relative[:folder.start(1)] if folder else relative)
    return users[-1] if users else ''


def _storage_files(context):
    """Paths of the files under a .Calculator_Lock folder, one per file, in user order.

    One file can sit under several spellings of one user's external storage. Those share
    a key made of the Android user and the path from the folder that holds
    .Calculator_Lock, so each file is listed once, under the spelling whose evidence path
    sorts first (data/media before mnt and storage).
    """
    by_key = {}
    for file_found in context.get_files_found():
        path = str(file_found)
        relative = str(context.get_relative_path(path)).replace('\\', '/')
        folder = STORAGE_FOLDER.search(relative)
        if not folder or not os.path.isfile(path):
            continue
        parent = relative[:folder.start(1)].rstrip('/').rsplit('/', 1)[-1]
        key = (_storage_user(relative), f'{parent}/{relative[folder.start(1):]}')
        if key not in by_key or relative < by_key[key][0]:
            by_key[key] = (relative, path)
    ordered = sorted(by_key.items(), key=lambda item: (
        _user_order(item[0][0]), os.path.basename(item[1][0]), item[1][0]))
    return [path for _, (_, path) in ordered]


def _match_key(index, user, name):
    """The key of index matching (user, name), matching on the name alone when either
    side's path names no Android user, or None when nothing matches."""
    if user:
        for key in ((user, name), ('', name)):
            if key in index:
                return key
        return None
    for key in sorted(index, key=lambda key: _user_order(key[0])):
        if key[1] == name:
            return key
    return None


def _databases(context):
    """Paths of every note_contact.db, each read once, in Android user order."""
    found = [str(file_found) for file_found in unique_files(context)
             if os.path.basename(str(file_found)) == 'note_contact.db'
             and os.path.isfile(str(file_found))]
    return sorted(found, key=lambda path: (
        _user_order(_android_user(context.get_relative_path(path))), path))


def _app_users(context, paths):
    """The Android user whose app folder holds each path."""
    return [_android_user(context.get_relative_path(path)) for path in paths]


def _blank_single_user(data_list, users):
    """Blank the trailing Android User column when every file read belongs to one user,
    where it would repeat one value on every row. Deciding by the files rather than the
    rows keeps the column when only a second user's copy held rows."""
    if len(set(users)) < 2:
        return [row[:-1] + ('',) for row in data_list]
    return data_list


def _table_exists(db_path, table):
    # get_sqlite_db_records hands back a cursor, so the rows have to be pulled out of it.
    rows = list(get_sqlite_db_records(
        db_path,
        f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'",
    ))
    return len(rows) > 0


def _query(db_path, table, query):
    """Run a query only when its table is present, so other schemas stay quiet."""
    if not db_path or not _table_exists(db_path, table):
        return []
    return get_sqlite_db_records(db_path, query)


@artifact_processor
def calculatorvault_hidden_files(context):
    databases = _databases(context)
    on_storage = {}
    for path in _storage_files(context):
        key = (_storage_user(context.get_relative_path(path)), os.path.basename(path))
        on_storage.setdefault(key, path)
    seeker = context.get_seeker()
    data_list = []

    query = 'SELECT hide_name, hide_path FROM Hide ORDER BY hide_name'
    for db_path in databases:
        user = _android_user(context.get_relative_path(db_path))
        for hide_name, hide_path in _query(db_path, 'Hide', query):
            key = _match_key(on_storage, user, hide_name or '')
            located = on_storage[key] if key else ''
            modified = ''
            no_zone = ''
            media = ''
            detected = ''
            size = ''
            storage_path = ''
            if located:
                seconds, no_zone = _file_times(seeker, located)
                modified = convert_unix_ts_to_utc(seconds) or ''
                label, mime, extension = _sniff(_read_head(located))
                detected = label
                size = os.path.getsize(located)
                storage_path = context.get_relative_path(located)
                media = check_in_media(located, hide_name,
                                       force_type=mime or None,
                                       force_extension=extension or None) or ''

            data_list.append((
                modified,
                no_zone,
                media,
                hide_name or '',
                hide_path or '',
                os.path.basename(hide_path or ''),
                _storage_folder(located) if located else '',
                detected,
                size,
                storage_path,
                'Yes' if located else 'No',
                user,
            ))

    data_headers = (
        ('File Modified Time', 'datetime'),
        'File Modified (no zone, as stored)',
        ('Hidden File', 'media'),
        'Hidden File Name',
        'Recorded Path',
        'Recorded File Name',
        'Storage Subfolder',
        'Detected Format',
        'File Size (bytes)',
        'Storage Path',
        'File Located In Extraction',
        'Android User',
    )
    return (data_headers, _blank_single_user(data_list, _app_users(context, databases)),
            '\n'.join(databases))


@artifact_processor
def calculatorvault_storage_media(context):
    seeker = context.get_seeker()
    data_list = []
    folders = []

    recorded = {}
    databases = _databases(context)
    storage = _storage_files(context)
    query = 'SELECT hide_name, hide_path FROM Hide'
    for db_path in databases:
        user = _android_user(context.get_relative_path(db_path))
        for hide_name, hide_path in _query(db_path, 'Hide', query):
            recorded[(user, hide_name or '')] = hide_path or ''

    for path in storage:
        name = os.path.basename(path)
        user = _storage_user(context.get_relative_path(path))
        folder = os.path.dirname(path)
        if folder not in folders:
            folders.append(folder)
        seconds, no_zone = _file_times(seeker, path)
        modified = convert_unix_ts_to_utc(seconds) or ''
        label, mime, extension = _sniff(_read_head(path))
        media = check_in_media(path, name,
                               force_type=mime or None,
                               force_extension=extension or None) or ''
        key = _match_key(recorded, user, name)
        data_list.append((
            modified,
            no_zone,
            media,
            name,
            _storage_folder(path),
            label,
            os.path.getsize(path),
            recorded[key] if key else '',
            'Yes' if key else 'No',
            context.get_relative_path(path),
            user,
        ))

    data_headers = (
        ('File Modified Time', 'datetime'),
        'File Modified (no zone, as stored)',
        ('File', 'media'),
        'File Name',
        'Storage Subfolder',
        'Detected Format',
        'File Size (bytes)',
        'Recorded Path From Hide Table',
        'Named In Hide Table',
        'Storage Path',
        'Android User',
    )
    users = _app_users(context, databases) + [
        _storage_user(context.get_relative_path(path)) for path in storage]
    return data_headers, _blank_single_user(data_list, users), '\n'.join(folders)


@artifact_processor
def calculatorvault_notes(context):
    databases = _databases(context)
    data_list = []

    query = '''
    SELECT note_date, note_title, note_data, note_id
    FROM Note
    ORDER BY note_id
    '''
    for db_path in databases:
        user = _android_user(context.get_relative_path(db_path))
        for note_date, title, body, note_id in _query(db_path, 'Note', query):
            data_list.append((_app_date(note_date), note_date or '', title or '', body or '',
                              note_id, user))

    data_headers = (
        ('Note Date', 'datetime'),
        'Note Date (as stored)',
        'Title',
        'Note',
        'Note ID',
        'Android User',
    )
    return (data_headers, _blank_single_user(data_list, _app_users(context, databases)),
            '\n'.join(databases))


@artifact_processor
def calculatorvault_contacts(context):
    databases = _databases(context)
    data_list = []

    query = '''
    SELECT contact_name, contact_number, contact_id
    FROM Contact
    ORDER BY contact_id
    '''
    for db_path in databases:
        user = _android_user(context.get_relative_path(db_path))
        for name, number, contact_id in _query(db_path, 'Contact', query):
            data_list.append((name or '', number or '', contact_id, user))

    data_headers = (
        'Contact Name',
        'Contact Number',
        'Contact ID',
        'Android User',
    )
    return (data_headers, _blank_single_user(data_list, _app_users(context, databases)),
            '\n'.join(databases))


@artifact_processor
def calculatorvault_files(context):
    databases = _databases(context)
    data_list = []

    query = '''
    SELECT file_date, file_title, file_path, file_org_path, file_extend, file_id
    FROM File
    ORDER BY file_id
    '''
    for db_path in databases:
        user = _android_user(context.get_relative_path(db_path))
        for file_date, title, path, org_path, extend, file_id in _query(db_path, 'File', query):
            data_list.append((
                _app_date(file_date), file_date or '', title or '', path or '',
                org_path or '', extend or '', file_id, user,
            ))

    data_headers = (
        ('File Date', 'datetime'),
        'File Date (as stored)',
        'Title',
        'Recorded Path',
        'Recorded Original Path',
        'MIME Type',
        'File ID',
        'Android User',
    )
    return (data_headers, _blank_single_user(data_list, _app_users(context, databases)),
            '\n'.join(databases))


@artifact_processor
def calculatorvault_deleted_data(context):
    databases = _databases(context)
    data_list = []

    query = 'SELECT delete_date, delete_name FROM Delete_Data ORDER BY delete_name'
    for db_path in databases:
        user = _android_user(context.get_relative_path(db_path))
        for delete_date, delete_name in _query(db_path, 'Delete_Data', query):
            data_list.append((_app_date(delete_date), delete_date or '', delete_name or '',
                              user))

    data_headers = (
        ('Delete Date', 'datetime'),
        'Delete Date (as stored)',
        'Name',
        'Android User',
    )
    return (data_headers, _blank_single_user(data_list, _app_users(context, databases)),
            '\n'.join(databases))


@artifact_processor
def calculatorvault_browser_history(context):
    databases = _databases(context)
    data_list = []

    query = '''
    SELECT history_date, history_name, history_url, history_image, history_id
    FROM History
    ORDER BY history_id
    '''
    for db_path in databases:
        user = _android_user(context.get_relative_path(db_path))
        for history_date, name, url, image, history_id in _query(db_path, 'History', query):
            data_list.append((
                _app_date(history_date), history_date or '', name or '', url or '',
                image or '', history_id, user,
            ))

    data_headers = (
        ('History Date', 'datetime'),
        'History Date (as stored)',
        'Name',
        'URL',
        'Image',
        'History ID',
        'Android User',
    )
    return (data_headers, _blank_single_user(data_list, _app_users(context, databases)),
            '\n'.join(databases))


@artifact_processor
def calculatorvault_preferences(context):
    data_list = []
    source_paths = []
    for file_found in unique_files(context):
        prefs_path = str(file_found)
        if (os.path.basename(prefs_path) != 'com.calculator.lock.hide.photo.video_preferences.xml'
                or not os.path.isfile(prefs_path)):
            continue
        source_paths.append(prefs_path)
        user = _android_user(context.get_relative_path(prefs_path))
        try:
            root = ET.parse(prefs_path).getroot()
        except (OSError, ET.ParseError) as error:
            logfunc(f'Calculator Lock: could not parse {prefs_path}: {error}')
            continue

        skipped = 0
        for entry in root:
            name = entry.get('name', '')
            if name in APP_STATE_PREFERENCES or name.startswith('IABTCF_'):
                skipped += 1
                continue
            if entry.tag == 'set':
                value = ', '.join((child.text or '') for child in entry)
            elif entry.tag == 'string':
                value = entry.text or ''
            else:
                value = entry.get('value', '')
            data_list.append((name, value, entry.tag, PREFERENCE_USE.get(name, ''), user))
        if skipped:
            logfunc(f'Calculator Lock: {skipped} preference(s) on the left-out list not reported '
                    f'from {context.get_relative_path(prefs_path)}')

    data_list = _blank_single_user(
        data_list, [_android_user(context.get_relative_path(path)) for path in source_paths])
    data_list.sort(key=lambda row: (_user_order(row[-1]), row[0]))
    return PREFERENCE_HEADERS, data_list, '\n'.join(source_paths)


def _android_user(relative_path):
    """The Android user whose app folder holds a file, or '' when the path shows none."""
    path = str(relative_path).replace('\\', '/')
    for pattern in APP_FOLDER_USER:
        match = pattern.search(path)
        if match:
            return match.group(1) if pattern.groups else '0'
    return ''


@artifact_processor
def calculatorvault_calculator_history(context):
    data_list = []
    source_paths = []
    for file_found in unique_files(context):
        path = str(file_found)
        if os.path.basename(path) != 'HISTORY.DB' or not os.path.isfile(path):
            continue
        source_paths.append(path)
        user = _android_user(context.get_relative_path(path))
        query = 'SELECT rowid, expression FROM history ORDER BY rowid'
        for row_id, expression in _query(path, 'history', query):
            text = expression or ''
            entry, separator, result = text.partition(' = ')
            if not separator:
                entry, result = text, ''
            data_list.append((row_id, entry, result, text, user))

    data_list = _blank_single_user(
        data_list, [_android_user(context.get_relative_path(path)) for path in source_paths])

    data_headers = (
        'Row ID',
        'Entry',
        'Result',
        'Expression (as stored)',
        'Android User',
    )
    return data_headers, data_list, '\n'.join(source_paths)
