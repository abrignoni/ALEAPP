__artifacts_v2__ = {
    "chromiumFileSystemSites": {
        "name": "Chromium File System API - Sites",
        "description": "Sites listed in the Origins database of a Chromium profile's File System folder, the "
                       "store Chromium keeps for its File System APIs (webkitRequestFileSystem and the "
                       "Origin Private File System).",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-10-29",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads the Origins database in every Default/File System folder found (on the tested images "
                 "these sit under <package>/app_*/). Format and meanings come from Chromium at commit "
                 "3a50e012e4c9b8a410a4e2b12bf577e69ee8f755 (tag 130.0.6723.58). The folder is read with the "
                 "vendored ccl_leveldb, and only the newest version of each key is used: LevelDB orders the "
                 "versions of a key by sequence number "
                 "(https://github.com/google/leveldb/blob/bb74ef739973a70ca9f0d90788a1da89b788c0ad/db/dbformat.cc#L47-L63). "
                 "The storage views one extraction can hold for an app data directory (data/data, data/user/0, "
                 "data_mirror) are read once; a second Android user's folder is read as its own. Known data "
                 "(Chrome 124.0.6367.219 on an Android 15 emulator, profile app_chrome/Default): a page that "
                 "wrote a file through webkitRequestFileSystem and a page that wrote one through the Origin "
                 "Private File System (navigator.storage.getDirectory) both stored them in this folder, under "
                 "one site folder. After clearing only browsing history for the last hour, the site's History "
                 "rows were gone and its Origins record, folder names, file names and file contents were "
                 "unchanged. Between the two snapshots the Origin Private File System file was stored again: "
                 "its data path and its folder's stored time changed and its content did not. After clearing "
                 "cookies and site data for the last hour, the site folder was removed and the newest version "
                 "of its Origins key was a deletion. Other Chrome versions and WebView apps were not tested "
                 "this way. The Origins database keys each site as ORIGIN:<identifier> and stores the name of "
                 "the numbered folder that holds its files "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_origin_database.cc#L32-L33, "
                 "https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_origin_database.cc#L253-L258). "
                 "Site Key is the identifier as stored; Site is the origin it encodes, scheme_host_port with "
                 "port 0 for the scheme's default port "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/common/database/database_identifier.cc#L101-L104, "
                 "https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/common/database/database_identifier.cc#L203-L204), "
                 "split at the first and last underscore as Chromium does "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/common/database/database_identifier.cc#L126-L137). "
                 "State is Deleted when the newest version of the key is a deletion; Chromium deletes the key "
                 "when the site's stored data is removed "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_origin_database.cc#L276-L277, "
                 "https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/obfuscated_file_util.cc#L1016-L1021), "
                 "and the deleted key still names the site; Folder and Saved Entries are blank on it and "
                 "Folder Present is No. Folder is the stored folder name, Folder Present says whether that "
                 "folder is in the extraction, and Saved Entries counts the folders and files its Paths "
                 "databases list, not counting the root folder (see Chromium File System API - Files). Only a "
                 "site's first-party default storage is kept in this folder "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/obfuscated_file_util.cc#L926-L930). "
                 "Storage a site holds while embedded in another site, or in a named bucket, is kept under "
                 "WebStorage/<bucket>/FileSystem and is reported in Chromium Website Storage Buckets. Android "
                 "User is the Android user whose app data directory holds the profile, read from its path "
                 "(data/data, data/user/0 and userdata/data are user 0, data/user/<n> and userdata/user/<n> "
                 "user n; data_mirror and user_de paths name the user the same way, and the column is blank "
                 "when the path is under no app data directory); the Origins folder of each profile with a "
                 "row, and the Paths folders under it, are listed in the report's source paths. A row records "
                 "that a site opened a sandboxed file system in that profile; it need not have saved a file, "
                 "and on the tested images 30 of the 31 rows had no saved entries. It does not establish when "
                 "or who used the browser, and the database stores no time. On the tested images: 31 rows on "
                 "15 of 20 images, all Live, 30 with their folder present and 1 whose folder was not in the "
                 "extraction (pixel3_a12); no tested image had a Deleted row, which was seen in the known data "
                 "after site data was cleared. Browser was Chrome on 26 rows, Samsung Internet on 2, Edge on "
                 "1, com.duckduckgo.mobile.android on 1 and com.xingin.xhs on 1; the last two profiles sit "
                 "under an app_webview folder rather than app_chrome. Browser held one value on every row of "
                 "12 of the 15 images with rows, and the other 3 held two browsers; each Browser and Android "
                 "User pair named one profile, and Android User held 0 on every row. State held Live on every "
                 "row, and Folder Present held Yes and Saved Entries held 0 on every row of every image but "
                 "pixel3_a12, where one row had No and one held 1. In known data Site held one value, the test "
                 "site, on every row.",
        "paths": ('*/Default/File System/*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "globe",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 1 row",
            "emu_a15_oss2_v3": "Android 15 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 1 row",
            "galaxys10_a10": "Android 10 | 3 rows",
            "hc_pixel8pro_a16": "Android 16 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | 2 rows",
            "hickman_a13": "Android 13 | 2 rows",
            "kevin_pocox7_a15": "Android 15 | 3 rows",
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 3 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 4 rows",
            "russell_pixel6a_a13": "Android 13 | 3 rows",
            "s20fe_a13": "Android 13 | 1 row",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 2 rows",
            "sharon_a14": "Android 14 | 2 rows",
            "userb2_a13": "Android 13 | 1 row",
        },
    },
    "chromiumFileSystemEntries": {
        "name": "Chromium File System API - Files",
        "description": "Folders and files websites saved through Chromium's File System APIs, rebuilt from "
                       "the Paths database of each site folder, with the saved file shown as media.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-10-29",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Reads the Paths database in each type folder of a Chromium profile's File System folder "
                 "(every Default/File System/<folder>/t, p or s found; on the tested images these sit under "
                 "<package>/app_*/) and of each bucket FileSystem folder "
                 "(<package>/app_*/Default/WebStorage/<bucket id>/FileSystem/t, p or s), the temporary, "
                 "persistent and syncable types "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_file_system_backend_delegate.cc#L52-L54). "
                 "Format and meanings come from Chromium at commit 3a50e012e4c9b8a410a4e2b12bf577e69ee8f755 "
                 "(tag 130.0.6723.58). The folder is read with the vendored ccl_leveldb, and only the newest "
                 "version of each key is used: LevelDB orders the versions of a key by sequence number "
                 "(https://github.com/google/leveldb/blob/bb74ef739973a70ca9f0d90788a1da89b788c0ad/db/dbformat.cc#L47-L63). "
                 "The storage views one extraction can hold for an app data directory (data/data, data/user/0, "
                 "data_mirror) are read once; a second Android user's folder is read as its own. Known data "
                 "(Chrome 124.0.6367.219 on an Android 15 emulator, profile app_chrome/Default): a page that "
                 "wrote a file through webkitRequestFileSystem and a page that wrote one through the Origin "
                 "Private File System (navigator.storage.getDirectory) both stored them in this folder, under "
                 "one site folder. After clearing only browsing history for the last hour, the site's History "
                 "rows were gone and its Origins record, folder names, file names and file contents were "
                 "unchanged. Between the two snapshots the Origin Private File System file was stored again: "
                 "its data path and its folder's stored time changed and its content did not. After clearing "
                 "cookies and site data for the last hour, the site folder was removed and the newest version "
                 "of its Origins key was a deletion. Other Chrome versions and WebView apps were not tested "
                 "this way. Each entry is stored under its numeric id as a record of parent id, data path, "
                 "name and time "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_directory_database.cc#L38-L49), "
                 "and its name under CHILD_OF:<parent id>:<name> "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_directory_database.cc#L70-L73). "
                 "Path is rebuilt from the parent ids, / being the root folder; an entry with an empty data "
                 "path is a folder "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_directory_database.h#L50). "
                 "File is the saved file at Data Path in the type folder, shown as media with its type sniffed "
                 "from its content, and Size its size in bytes; both are blank when that file is not in the "
                 "extraction. A row with State Deleted comes from a CHILD_OF key whose newest version is a "
                 "deletion: it gives the name and parent folder of a name that was removed from that folder, "
                 "because the entry was deleted, renamed or moved, and nothing else; Entry Type, File, Size "
                 "and Data Path are blank on it. Folder Last Changed is the stored time of a folder entry, "
                 "microseconds since 1601-01-01 UTC rounded down to the second "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_directory_database.cc#L38-L49): "
                 "Chromium sets it when the folder is made "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/obfuscated_file_util.cc#L450) "
                 "and again when an entry inside it is created, copied, moved or removed or the folder is "
                 "touched "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/obfuscated_file_util.cc#L103-L106, "
                 "https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/obfuscated_file_util.cc#L539-L541). "
                 "Chromium reports the stored time only for folders and takes a file's time from its data file "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/obfuscated_file_util.cc#L1144-L1156, "
                 "https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_directory_database.h#L54-L56), "
                 "so the column is blank on file rows; in the known data both files stored a time of 0. Site "
                 "is the live Origins key whose folder this is, blank when none names it; for a bucket "
                 "FileSystem folder Site is the origin of the bucket's storage key and Top-Level Site the "
                 "top-level site the key names, blank when it names none (see Chromium Website Storage "
                 "Buckets); Top-Level Site is blank on first-party rows. Storage Type names the type folder. "
                 "Bucket ID is the bucket's id, the folder under WebStorage that holds the bucket FileSystem "
                 "folder, and is blank on first-party rows. It separates bucket rows from first-party rows of "
                 "the same site when Top-Level Site cannot: a bucket whose storage key names no top-level "
                 "site, such as a site's named bucket, has a blank Top-Level Site too (from the sources cited "
                 "in Chromium Website Storage Buckets; no tested image had such a bucket with a FileSystem "
                 "folder). Android User is the Android user whose app data directory holds the store, read "
                 "from its path (data/data, data/user/0 and userdata/data are user 0, data/user/<n> and "
                 "userdata/user/<n> user n; data_mirror and user_de paths name the user the same way, and the "
                 "column is blank when the path is under no app data directory); the Paths folders that gave "
                 "rows are listed in the report's source paths. In the known data the two file rows showed the "
                 "exact text written, the folder times matched the test's clock to the second, and one Deleted "
                 "row named a file with .crswap appended that Chrome created and removed during the Origin "
                 "Private File System write "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/content/browser/file_system_access/file_system_access_file_handle_impl.cc#L616). "
                 "On the tested images: 2 rows, both on pixel3_a12: its root folder and one folder below it, "
                 "both Live and Temporary, so File, Size and Data Path are blank on both and Storage Type held "
                 "Temporary on every row. Top-Level Site was blank on both, as no bucket store on the tested "
                 "images held an entry. In the known data of each test Site held one value, the test site, on "
                 "every row, and Top-Level Site and Bucket ID held one value on every row of the bucket test, "
                 "Bucket ID being blank in the first-party test. On the one image with rows Bucket ID was "
                 "blank, Browser held one value and Android User held 0 on both rows.",
        "paths": ('*/Default/File System/*', '*/Default/WebStorage/*/FileSystem/*',
                  '*/Default/WebStorage/QuotaManager*'),
        "output_types": "standard",
        "artifact_icon": "file",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows",
            "cookbook_a11": "Android 11 | 0 rows",
            "emu_a15_oss2_v3": "Android 15 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 0 rows",
            "kevin_pocox7_a15": "Android 15 | 0 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 2 rows",
            "pixel7a_a14": "Android 14 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | 0 rows",
            "sharon_a13": "Android 13 | 0 rows",
            "sharon_a14": "Android 14 | 0 rows",
            "userb2_a13": "Android 13 | 0 rows",
        },
    },
    "chromiumFileSystemBuckets": {
        "name": "Chromium Website Storage Buckets",
        "description": "Storage buckets listed in the QuotaManager database of a Chromium profile: the site whose "
                       "storage each bucket holds, the top-level site it was embedded in when its storage key names "
                       "one, and when the bucket was last accessed and last modified. Buckets with a File System API "
                       "folder also show how many entries it lists.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-10-29",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "One row per bucket in the buckets table of a profile's WebStorage/QuotaManager database, and "
                 "per bucket File System API folder that table does not list. That folder is "
                 "<profile>/WebStorage/<bucket id>/FileSystem "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/quota/storage_directory_util.cc#L11-L25), "
                 "used for every bucket that is not a site's first-party default bucket "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/obfuscated_file_util.cc#L926-L942), "
                 "such as the storage of a site embedded in another site. Format and meanings come from "
                 "Chromium at commit 3a50e012e4c9b8a410a4e2b12bf577e69ee8f755 (tag 130.0.6723.58). Its Paths "
                 "databases have the same format as a first-party site's and their entries are listed in "
                 "Chromium File System API - Files. The buckets table "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/quota/quota_database.cc#L164-L176) "
                 "is read with the read-only opener. Storage Key is the bucket's serialized StorageKey as "
                 "stored "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/quota/quota_database.cc#L88-L97): "
                 "an origin, then for storage partitioned by a top-level site /^0 and that site "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/third_party/blink/common/storage_key/storage_key.cc#L629-L715). "
                 "Site is the origin and Top-Level Site the part after ^0, blank for other shapes; Bucket Name "
                 "is the bucket's name as stored. Bucket Last Accessed and Bucket Last Modified are the "
                 "bucket's last_accessed and last_modified, microseconds since 1601-01-01 UTC "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/sql/statement.cc#L43-L45). "
                 "They are the bucket's, not its File System storage's: Chromium sets them when any storage "
                 "client reports an access to or a change in the bucket "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/quota/quota_manager_impl.cc#L1985-L2046), "
                 "and File System storage reports an access when it is opened "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_file_system_backend_delegate.cc#L240-L244). "
                 "Saved Entries counts the folders and files the bucket's Paths databases list, not counting "
                 "the root folder. It is blank for a bucket with no FileSystem folder in the extraction, and 0 "
                 "when the folder lists no entry. Chromium makes the folder when a page opens the file system "
                 "(https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_file_system_backend_delegate.cc#L97-L104, "
                 "https://github.com/chromium/chromium/blob/3a50e012e4c9b8a410a4e2b12bf577e69ee8f755/storage/browser/file_system/sandbox_file_system_backend_delegate.cc#L223-L258). "
                 "When QuotaManager is missing or does not list the id, Site, Top-Level Site, Storage Key, "
                 "Bucket Name and both times are blank; no tested image had such a row. Browser is Chrome, "
                 "Brave, Edge or Opera for those browsers' packages, Samsung Internet for a profile under "
                 "app_sbrowser, and the package name for any other Chromium build; for an app WebView it is "
                 "the app that holds it. Android User is the Android user whose app data directory holds the "
                 "bucket, read from its path (data/data, data/user/0 and userdata/data are user 0, "
                 "data/user/<n> and userdata/user/<n> user n; data_mirror and user_de paths name the user the "
                 "same way, and the column is blank when the path is under no app data directory); each "
                 "QuotaManager that lists a bucket and each bucket FileSystem folder read is in the report's "
                 "source paths. The storage views one extraction can hold for an app data directory "
                 "(data/data, data/user/0, data_mirror) are read once; a second Android user's folder is read "
                 "as its own. The Paths databases are read with the vendored ccl_leveldb, newest version of "
                 "each key only "
                 "(https://github.com/google/leveldb/blob/bb74ef739973a70ca9f0d90788a1da89b788c0ad/db/dbformat.cc#L47-L63). "
                 "Known data (Chrome 124.0.6367.219 on an Android 15 emulator): a page on one site embedding a "
                 "page from a second site that wrote a file through webkitRequestFileSystem and one through "
                 "the Origin Private File System stored both in a bucket FileSystem folder and made no File "
                 "System folder; the bucket's storage key named the embedded site and the top-level site, and "
                 "its two times matched the embedded page's load to the second. The embedded page's address "
                 "was not in History. After clearing only browsing history for the last hour, the bucket row, "
                 "its times, folders, file names and file contents were unchanged. After clearing cookies and "
                 "site data for the last hour, the bucket folder and its QuotaManager row were gone, and no "
                 "file left in the WebStorage folder named the site. Other Chrome versions and WebView apps "
                 "were not tested this way. A row records that the profile's buckets table, or its folder, "
                 "holds a bucket for that site. By itself it does not show that data was stored or that a "
                 "person opened the site: 138 rows on the tested images name a top-level site, so they belong "
                 "to a site embedded in another. The table's other columns, such as use_count and quota, are "
                 "not reported. On the tested images: 516 rows on 20 of 27 images, 31 of them with a "
                 "FileSystem folder (on 6 images) and no saved entries in any. Top-Level Site was set on 138 "
                 "rows, and both times on 514. Bucket Name was _default on 444 rows and default on 72. Android "
                 "User held 0 on 500 rows, 10 on 14 and 150 on 2. The File System tests above are the known "
                 "data for this artifact; a bucket without a FileSystem folder was not tested with known data.",
        "paths": ('*/Default/WebStorage/*/FileSystem/*', '*/Default/WebStorage/QuotaManager*'),
        "output_types": "standard",
        "artifact_icon": "layers",
        "sample_data": {
            "anne_a15": "Android 15 | 40 rows",
            "cookbook_a11": "Android 11 | 30 rows",
            "emu_a15_oss2_v3": "Android 15 | 2 rows",
            "emu_a15_oss_v17": "Android 15 | 7 rows",
            "galaxys10_a10": "Android 10 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | 24 rows",
            "hc_pixel8pro_a17": "Android 17 | 27 rows",
            "hickman_a13": "Android 13 | 16 rows",
            "kevin_pocox7_a15": "Android 15 | 170 rows",
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "pixel7a_a14": "Android 14 | 15 rows",
            "russell_a14": "Android 14 | 50 rows",
            "russell_pixel6a_a13": "Android 13 | 29 rows",
            "s20fe_a13": "Android 13 | 6 rows",
            "samsunga53_a14": "Android 14 | 10 rows",
            "samsungs20_a13": "Android 13 | 9 rows",
            "sharon_a13": "Android 13 | 23 rows",
            "sharon_a14": "Android 14 | 36 rows",
            "userb2_a13": "Android 13 | 6 rows",
            "dragna_pixel9a_a16": "Android 16 | 12 rows",
            "emu_a15_oss2_v2": "Android 15 | 2 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 2 rows",
        },
    },
}

import datetime
import os
import re
import sqlite3
import struct

from scripts.artifacts.chrome import browser_label
from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files
from scripts.vendor.ccl import ccl_leveldb
from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc, open_sqlite_db_readonly

_FS = 'File System'
_ORIGIN_PREFIX = 'ORIGIN:'
_CHILD_PREFIX = 'CHILD_OF:'
# SandboxFileSystemBackendDelegate type folders (see the notes).
_TYPES = {'t': 'Temporary', 'p': 'Persistent', 's': 'Syncable'}
_READ_ERRORS = (OSError, ValueError, KeyError, IndexError, EOFError, struct.error)
# QuotaClientType::kFileSystem storage of a bucket: <profile>/WebStorage/<bucket id>/FileSystem (see the notes).
_BUCKET_FS = re.compile(r'/Default/WebStorage/(\d+)/FileSystem/')


def _roots(context):
    """Distinct <profile>/File System folders among the files found, storage views collapsed."""
    roots = []
    for found in unique_files(context):
        found = str(found)
        normal = found.replace('\\', '/')
        marker = f'/Default/{_FS}/'
        at = normal.find(marker)
        if at < 0:
            continue
        root = found[:at + len(marker) - 1]
        if root not in roots:
            roots.append(root)
    return roots


def _webstorages(context):
    """{storage-view key: WebStorage folder} for each distinct QuotaManager database, storage views collapsed."""
    folders = {}
    for found in unique_files(context):
        found = str(found)
        if found.replace('\\', '/').endswith('/Default/WebStorage/QuotaManager'):
            folder = found[:-len('/QuotaManager')]
            folders.setdefault(canonical_path(context.get_relative_path(folder))[0], folder)
    return folders


def _bucket_stores(context):
    """[(WebStorage folder, bucket id, FileSystem folder)] among the files found, storage views collapsed.

    The WebStorage folder is the one holding the profile's QuotaManager, which can be under another storage
    view than the bucket's files when an extraction's copies differ.
    """
    stores, seen = [], set()
    quota = _webstorages(context)
    for found in unique_files(context):
        found = str(found)
        match = _BUCKET_FS.search(found.replace('\\', '/'))
        if not match:
            continue
        file_system = found[:match.end() - 1]
        if file_system in seen:
            continue
        seen.add(file_system)
        webstorage = found[:match.start() + len('/Default/WebStorage')]
        key = canonical_path(context.get_relative_path(webstorage))[0]
        stores.append((quota.setdefault(key, webstorage), match.group(1), file_system))
    return stores


def _buckets(webstorage, context, label):
    """{bucket id: (storage key, name, last accessed, last modified)} from <WebStorage>/QuotaManager."""
    path = os.path.join(webstorage, 'QuotaManager')
    if not os.path.isfile(path):
        return {}
    db = open_sqlite_db_readonly(path)
    if db is None:
        return {}
    try:
        rows = db.execute('SELECT id, storage_key, name, last_accessed, last_modified FROM buckets').fetchall()
    except sqlite3.Error as ex:
        logfunc(f'{label}: could not read buckets in {context.get_relative_path(path)}: {ex}')
        return {}
    finally:
        db.close()
    return {str(row[0]): tuple(row[1:]) for row in rows}


def _key_sites(storage_key):
    """(site, top-level site) a serialized StorageKey names; the top-level site only for a ^0 key."""
    origin, separator, rest = str(storage_key or '').partition('/^')
    if not separator:
        return origin.rstrip('/'), ''
    if rest.startswith('0'):
        return origin, rest[1:].split('^', 1)[0]
    return origin, ''


def _bucket_paths(file_system):
    """[(type letter, Paths folder)] under a bucket's FileSystem folder."""
    return [(letter, os.path.join(file_system, letter, 'Paths')) for letter in sorted(_TYPES)
            if os.path.isdir(os.path.join(file_system, letter, 'Paths'))]


def _newest(folder, label, context):
    """{key: (state, value)} for the newest version of every key in a LevelDB folder."""
    newest = {}
    try:
        database = ccl_leveldb.RawLevelDb(folder)
        try:
            for record in database.iterate_records_raw():
                key = bytes(record.user_key).decode('utf-8', 'replace')
                held = newest.get(key)
                if held is None or record.seq > held[0]:
                    newest[key] = (record.seq, record.state, bytes(record.value or b''))
        finally:
            database.close()
    except _READ_ERRORS as ex:
        logfunc(f'{label}: could not read {context.get_relative_path(folder)}: {ex}')
        return None
    return {key: (state, value) for key, (_seq, state, value) in newest.items()}


def _site(identifier):
    """The origin a DatabaseIdentifier string names: scheme_host_port, port 0 the default."""
    if identifier == 'file__0':
        return 'file:///'
    first, last = identifier.find('_'), identifier.rfind('_')
    if first <= 0 or last == first or last == len(identifier) - 1:
        return ''
    scheme, host, port = identifier[:first], identifier[first + 1:last], identifier[last + 1:]
    return f'{scheme}://{host}' if port == '0' else f'{scheme}://{host}:{port}'


def _file_info(value):
    """(parent id, data path, name, time) from a Paths record's pickled FileInfo."""
    size, = struct.unpack_from('<I', value, 0)
    if size + 4 > len(value):
        raise ValueError('pickle shorter than its header')
    offset = 4
    parent, = struct.unpack_from('<q', value, offset)
    offset += 8
    strings = []
    for _ in range(2):
        length, = struct.unpack_from('<i', value, offset)
        offset += 4
        if length < 0 or offset + length > len(value):
            raise ValueError('string runs past the pickle')
        strings.append(value[offset:offset + length].decode('utf-8', 'replace'))
        offset += (length + 3) // 4 * 4
    internal, = struct.unpack_from('<q', value, offset)
    return parent, strings[0], strings[1], internal


def _chromium_time(internal):
    if not internal or internal <= 0:
        return ''
    try:
        return datetime.datetime(1601, 1, 1, tzinfo=datetime.timezone.utc) + datetime.timedelta(microseconds=internal)
    except OverflowError:
        return ''


def _origins(root, context, label):
    """[(site key, state, folder)] from <root>/Origins, newest version of each ORIGIN key."""
    folder = os.path.join(root, 'Origins')
    if not os.path.isdir(folder):
        return []
    records = _newest(folder, label, context)
    if records is None:
        return []
    out = []
    for key, (state, value) in sorted(records.items()):
        if not key.startswith(_ORIGIN_PREFIX):
            continue
        deleted = state == ccl_leveldb.KeyState.Deleted
        out.append((key[len(_ORIGIN_PREFIX):], 'Deleted' if deleted else 'Live',
                    '' if deleted else value.decode('utf-8', 'replace')))
    return out


def _path_stores(root):
    """[(site folder, type letter, Paths folder)] under a File System folder."""
    stores = []
    for site_folder in sorted(os.listdir(root)):
        for letter in sorted(_TYPES):
            paths = os.path.join(root, site_folder, letter, 'Paths')
            if os.path.isdir(paths):
                stores.append((site_folder, letter, paths))
    return stores


def _full_path(entry_id, entries):
    names, seen = [], set()
    while entry_id and entry_id in entries and entry_id not in seen:
        seen.add(entry_id)
        parent, _data, name, _time = entries[entry_id]
        names.append(name)
        entry_id = parent
    if entry_id and entry_id not in entries:
        names.append('<unresolved>')
    return '/' + '/'.join(reversed(names))


def _entries(paths_folder, context, label):
    """(live entries {id: info}, deleted [(parent id, name)]) from a Paths store."""
    records = _newest(paths_folder, label, context)
    if records is None:
        return {}, []
    live, deleted = {}, []
    for key, (state, value) in records.items():
        if key.isdigit() and state == ccl_leveldb.KeyState.Live:
            try:
                live[int(key)] = _file_info(value)
            except _READ_ERRORS as ex:
                logfunc(f'{label}: entry {key} in {context.get_relative_path(paths_folder)} did not decode: {ex}')
        elif key.startswith(_CHILD_PREFIX) and state == ccl_leveldb.KeyState.Deleted:
            parent, _sep, name = key[len(_CHILD_PREFIX):].partition(':')
            if parent.isdigit():
                deleted.append((int(parent), name))
    return live, deleted


@artifact_processor
def chromiumFileSystemSites(context):
    label = 'Chromium File System API - Sites'
    data_list = []
    sources = []
    for root in _roots(context):
        user = android_user(context.get_relative_path(root))
        origins = _origins(root, context, label)
        if origins:
            sources.append(os.path.join(root, 'Origins'))
        live_counts = {}
        for site_folder, _letter, paths in _path_stores(root):
            live, _deleted = _entries(paths, context, label)
            if origins:
                sources.append(paths)
            live_counts[site_folder] = live_counts.get(site_folder, 0) + sum(1 for entry_id in live if entry_id)
        for key, state, folder in origins:
            present = os.path.isdir(os.path.join(root, folder)) if folder else False
            data_list.append((state, _site(key), key, folder, 'Yes' if present else 'No',
                              live_counts.get(folder, 0) if folder else '',
                              browser_label(root + '/x'), user))
    data_headers = ('State', 'Site', 'Site Key (as stored)', 'Folder', 'Folder Present', 'Saved Entries',
                    'Browser', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


def _entry_rows(live, deleted, type_folder, letter, site, top_site, bucket_id, browser, user):
    """Rows of one Paths store: its live entries, then the names its deleted CHILD_OF keys give."""
    rows = []
    for entry_id in sorted(live):
        _parent, data_path, name, internal = live[entry_id]
        is_folder = data_path == ''
        media, size = '', ''
        if not is_folder:
            stored = os.path.join(type_folder, *data_path.split('/'))
            if os.path.isfile(stored):
                size = os.path.getsize(stored)
                media = check_in_media(stored, name) or ''
        rows.append((_chromium_time(internal) if is_folder else '', site, top_site,
                     _full_path(entry_id, live) if entry_id else '/',
                     'Folder' if is_folder else 'File', 'Live', media, size, data_path,
                     _TYPES[letter], bucket_id, browser, user))
    for parent, name in deleted:
        parent_path = _full_path(parent, live) if parent else ''
        rows.append(('', site, top_site, f'{parent_path}/{name}' if parent_path != '/' else f'/{name}',
                     '', 'Deleted', '', '', '', _TYPES[letter], bucket_id, browser, user))
    return rows


@artifact_processor
def chromiumFileSystemEntries(context):
    label = 'Chromium File System API - Files'
    data_list = []
    sources = []
    for root in _roots(context):
        user = android_user(context.get_relative_path(root))
        sites = {folder: key for key, state, folder in _origins(root, context, label) if state == 'Live'}
        browser = browser_label(root + '/x')
        for site_folder, letter, paths in _path_stores(root):
            live, deleted = _entries(paths, context, label)
            if not live and not deleted:
                continue
            sources.append(paths)
            key = sites.get(site_folder, '')
            data_list.extend(_entry_rows(live, deleted, os.path.join(root, site_folder, letter), letter,
                                         _site(key) if key else '', '', '', browser, user))
    quota = {}
    for webstorage, bucket_id, file_system in _bucket_stores(context):
        if webstorage not in quota:
            quota[webstorage] = _buckets(webstorage, context, label)
        storage_key = quota[webstorage].get(bucket_id, ('',))[0]
        site, top_site = _key_sites(storage_key) if storage_key else ('', '')
        browser = browser_label(webstorage + '/x')
        user = android_user(context.get_relative_path(file_system))
        for letter, paths in _bucket_paths(file_system):
            live, deleted = _entries(paths, context, label)
            if not live and not deleted:
                continue
            sources.append(paths)
            data_list.extend(_entry_rows(live, deleted, os.path.join(file_system, letter), letter, site, top_site,
                                         bucket_id, browser, user))
    data_headers = (('Folder Last Changed', 'datetime'), 'Site', 'Top-Level Site', 'Path', 'Entry Type', 'State',
                    ('File', 'media'), 'Size', 'Data Path (as stored)', 'Storage Type', 'Bucket ID', 'Browser',
                    'Android User')
    return data_headers, data_list, '\n'.join(sources)


def _saved_entries(file_systems, context, label):
    """How many folders and files a bucket's Paths databases list, without the root folder. An entry that more
    than one storage view's copy lists counts once."""
    return len({(letter, entry_id) for file_system in file_systems for letter, paths in _bucket_paths(file_system)
                for entry_id in _entries(paths, context, label)[0] if entry_id})


@artifact_processor
def chromiumFileSystemBuckets(context):
    label = 'Chromium Website Storage Buckets'
    data_list = []
    sources = []
    folders = {}
    for webstorage, bucket_id, file_system in _bucket_stores(context):
        folders.setdefault(webstorage, {}).setdefault(bucket_id, []).append(file_system)
    for webstorage in dict.fromkeys([*_webstorages(context).values(), *folders]):
        listed = _buckets(webstorage, context, label)
        if listed:
            sources.append(os.path.join(webstorage, 'QuotaManager'))
        browser = browser_label(webstorage + '/x')
        user = android_user(context.get_relative_path(webstorage))
        held = folders.get(webstorage, {})
        for bucket_id in sorted({*listed, *held}, key=int):
            storage_key, name, accessed, modified = listed.get(bucket_id, ('', '', 0, 0))
            site, top_site = _key_sites(storage_key) if storage_key else ('', '')
            saved = ''
            if bucket_id in held:
                sources.extend(held[bucket_id])
                saved = _saved_entries(held[bucket_id], context, label)
            data_list.append((_chromium_time(modified), _chromium_time(accessed), site, top_site, storage_key, name,
                              bucket_id, saved, browser, user))
    data_headers = (('Bucket Last Modified', 'datetime'), ('Bucket Last Accessed', 'datetime'), 'Site',
                    'Top-Level Site', 'Storage Key (as stored)', 'Bucket Name (as stored)', 'Bucket ID',
                    'Saved Entries', 'Browser', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
