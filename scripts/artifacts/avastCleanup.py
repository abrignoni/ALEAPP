__artifacts_v2__ = {
    "avast_cleanup_app_storage": {
        "name": "Avast Cleanup App Storage and Data Usage",
        "description": "Per-app size and data usage values stored by Avast Cleanup",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-11",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss2_v3": "Avast Cleanup 26.16.1 | 23 rows",
        },
        "notes": (("One row per matching pair of AppDataUsageItem and AppGrowingSizeItem rows in "
                   "com.avast.android.cleaner/databases/AppDb.db, joined on packageName. Neither table "
                   "declares packageName unique. A package held more than once in either table would give "
                   "more than one row, and a package held in only one table would give none. On the tested "
                   "image each table held 23 rows over 23 distinct packages with no package repeated in "
                   "either, and the two package sets were identical, so the join returned 23 rows and "
                   "dropped nothing.\n"
                   "The two tables are not joined on their date columns. Each row carries its own date "
                   "value. What the app marks with it was not sourced. On the tested image the two values "
                   "differed on every one of the 23 packages, by between 3,413,949 and 3,414,360 "
                   "milliseconds (about 57 minutes), and a join on date would have matched nothing. Within "
                   "each table the date fell in the same second on all 23 rows, so the dates do not tell "
                   "one package's row apart from another's.\n"
                   "Data Usage (as stored) and App Size (as stored) are reported as stored; their units "
                   "were not sourced or measured here. App Name is looked up from the CachedApp table in "
                   "the separate databases/cleaner store. Names are matched within the same storage class "
                   "and Android user, as read from the path. On the tested image the app's stores were "
                   "found under Android user 0 only, so this separation was not exercised. A path outside "
                   "the recognised storage layouts carries no user and is not separated. On the tested "
                   "image CachedApp held 6 packages, 5 of them among the 23, so App Name is blank on the "
                   "other 18.\n"
                   "Data Usage Date is AppDataUsageItem.date and App Size Date is AppGrowingSizeItem.date. "
                   "Both are read as Unix milliseconds and reported as UTC. A value of 0 or below is "
                   "reported as blank. A row shows that Avast Cleanup stored these values for the package "
                   "with these date values. What event the dates mark was not sourced. A row is not "
                   "evidence of activity by a person.\n"
                   "Avast Cleanup and CCleaner ship databases with identical file names, so every path "
                   "pattern here is anchored on the com.avast.android.cleaner directory and the code "
                   "checks for that segment again before reading. The two apps' schemas differ, which is "
                   "why this is a separate module rather than a widening of the CCleaner one: the photo "
                   "table here has dateTaken, cvScore, classifiedAsBad and similarityAnalysisDone, while "
                   "the CCleaner module reads date, score, isBad and wasAnalyzedForDuplicates from its "
                   "table of the same name (the full CCleaner schema was not compared here), and the "
                   "duplicate-photo tables have different names and different designs.\n"
                   "On the tested image three of the four stores read here held all their tables only in "
                   "the write-ahead log, so every path pattern here ends in * to take the -wal sidecar "
                   "along with the database. Measured on this image by reading each store with and without "
                   "its log: without it the cleaner, PhotoAnalyzerDb.db and VideoOptimizerDb.db files "
                   "report no tables at all, and AppDb.db reports its tables but one AppDataUsageItem row "
                   "short, 22 against 23. A column naming the database is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each database is a different Android user's, and Source File otherwise. Each tested image with this store held one database. The helper that adds the column was checked on constructed rows only; this artifact was not run on two databases.")),
        "paths": ('*/com.avast.android.cleaner/databases/AppDb.db*',
                  '*/com.avast.android.cleaner/databases/cleaner*'),
        "output_types": "standard",
        "artifact_icon": "hard-drive",
    },
    "avast_cleanup_photo_analysis": {
        "name": "Avast Cleanup Photo Analysis",
        "description": ("Image paths with sizes, dimensions and score values stored in the MediaDbItem table of "
                        "Avast Cleanup's PhotoAnalyzerDb.db"),
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-11",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss2_v3": "Avast Cleanup 26.16.1 | 15 rows",
        },
        "notes": (("One row per row of MediaDbItem in "
                   "com.avast.android.cleaner/databases/PhotoAnalyzerDb.db. On the tested image all 15 "
                   "paths were under the shared-storage Pictures folder. What the app uses the table for "
                   "was not sourced. Path is the app's recorded absolute path on the device and Media "
                   "Store Id is the mediaStoreId column as stored; it was not compared with the device's "
                   "media store here. On the tested image all 15 rows carried a distinct path and a "
                   "distinct media id.\n"
                   "Photo Taken is the dateTaken column, read as Unix milliseconds and reported as UTC. "
                   "The unit was not sourced from the app. The 6 positive values on the tested image "
                   "decode to dates in September 2026. The column held -1 on 9 of the 15 rows and those "
                   "are reported as blank. What -1 means to the app was not sourced. Any stored value of 0 "
                   "or below is also reported as blank, in this and every other column the module converts "
                   "to a date. Time (as stored) in the duplicate sets artifact is not converted.\n"
                   "Dark Score, Blurry Score, Colour Score and CV Score are the dark, blurry, color and "
                   "cvScore columns, reported as stored with no scale sourced. What cvScore measures was "
                   "not sourced, so the header repeats the column's name; on the tested image it held 15 "
                   "distinct values from 0.0 to 0.458 on the 15 rows. Classified As Bad is the app's "
                   "classifiedAsBad flag and was set on 1 of the 15 rows. Faces Count is the app's own "
                   "facesCount and read 0 on every row, so the column is populated and its non-zero "
                   "behaviour was not exercised here. Orientation, Is HDR and Invalid read 0 on every row "
                   "too, for the same reason. The database also holds a ClassifierThresholdItem table "
                   "(badDark, badBlurry, badScore) with 1 row on the tested image. It is not reported here "
                   "and its relation to the scores and to Classified As Bad was not sourced. MediaDbItem's "
                   "classificationAnalysisTime column and its five analysis-done flags are not reported "
                   "either. On the tested image 1 of the 15 rows had cvAnalysisDone 0 and held 0.0 in all "
                   "four score columns and 0 in facesCount. Whether those are computed values or unset "
                   "ones was not sourced.\n"
                   "The image file itself is not rendered here: the path is what the store records, and "
                   "the file itself is not read by this artifact. Whether another artifact reports it was "
                   "not checked here.\n"
                   "A row shows the app stored this path and these values. It is not evidence a person "
                   "viewed the image, and a path the analyzer never recorded is not evidence the image was "
                   "never on the device. A column naming the database is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each database is a different Android user's, and Source File otherwise. Each tested image with this store held one database. The helper that adds the column was checked on constructed rows only; this artifact was not run on two databases.")),
        "paths": ('*/com.avast.android.cleaner/databases/PhotoAnalyzerDb.db*',),
        "output_types": "standard",
        "artifact_icon": "image",
    },
    "avast_cleanup_duplicate_photos": {
        "name": "Avast Cleanup Duplicate Photo Sets",
        "description": "Images Avast Cleanup grouped together as duplicates of one another",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-11",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss2_v3": "Avast Cleanup 26.16.1 | 0 rows",
        },
        "notes": "One row per image per set, from the DuplicatesSetMember table in "
                 "com.avast.android.cleaner/databases/PhotoAnalyzerDb.db. Set is the app's setId "
                 "and every image sharing one is a member of that set.\nThe link to the photo "
                 "analysis artifact is one the store declares: the table's own primary key is the "
                 "path and it carries a foreign key on that path to "
                 "MediaDbItem, so a member row names the analyzed image rather than being matched "
                 "to it on size or time. That is read from the table's own CREATE statement in the "
                 "tested image.\nThe table held no rows on the tested image, so this artifact is "
                 "present and unexercised there. Its columns come from the schema, not from "
                 "observed values.\n"
                 "Grouping is the app's own judgement and the basis for it was not sourced, so a "
                 "row records that Avast Cleanup considered the images duplicates, not that they "
                 "are byte-identical. Time (as stored) is the table's time column, an integer, "
                 "reported as the number stored. No tested row exercised it, so its unit and "
                 "what the time marks are not established and no date is derived from it.\n"
                 "This table is not the one CCleaner uses. CCleaner keeps "
                 "a DuplicatesSet table "
                 "whose members are a JSON map, so the two apps are read by separate code. A column naming the database is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each database is a different Android user's, and Source File otherwise. Each tested image with this store held one database. The helper that adds the column was checked on constructed rows only; this artifact was not run on two databases.",
        "paths": ('*/com.avast.android.cleaner/databases/PhotoAnalyzerDb.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "copy",
    },
    "avast_cleanup_video_analysis": {
        "name": "Avast Cleanup Video Analysis",
        "description": ("Video paths with size, duration, dimensions and codec values stored in the "
                        "VideoOptimizerMediaItem table of Avast Cleanup's VideoOptimizerDb.db"),
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-11",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss2_v3": "Avast Cleanup 26.16.1 | 4 rows",
        },
        "notes": (("One row per row of VideoOptimizerMediaItem in "
                   "com.avast.android.cleaner/databases/VideoOptimizerDb.db. Path is the app's recorded "
                   "absolute path; the table's own primary key is that path, and the tested image held 4 "
                   "rows over 4 distinct paths.\n"
                   "Last Modified and Analyzed are read as Unix milliseconds and reported as UTC. The unit "
                   "was not sourced from the app. Last Modified is the lastModifiedTime column and "
                   "Analyzed is the analyzedAt column; neither was compared with the files' own times or "
                   "with the time of the scan here.\n"
                   "Duration, dimensions, rotation, frame rate, codecs and bitrates are reported as "
                   "stored, except that a NULL codec is reported as blank. The three files under Movies "
                   "were compared against the files themselves with ffprobe: the recorded duration (6,000, "
                   "15,000 and 30,000 ms), dimensions (640 by 360 on all three), frame rate (15, 25 and "
                   "25) and size matched exactly, and the one clip carrying no audio track is the one "
                   "whose Audio Codec is blank.\n"
                   "On the tested image Video Bitrate (kbps) matched the whole file's rate, not the video "
                   "stream's. On all four rows of this image it equals the file size in bits divided by "
                   "the duration in milliseconds, rounded down to a whole number: 43, 82, 839 and 332.\n"
                   "Is HDR, Has DRM and Invalid read 0 on every row, and Video Codec read video/avc on "
                   "every row, so none of those four is exercised on more than one value here. Rotation "
                   "read 0 on every row as well, so it is not exercised on more than one value here "
                   "either.\n"
                   "One of the four rows on the tested image has a path in the device camera folder and "
                   "the other three are under Movies. The table has no column naming the app that wrote "
                   "the file.\n"
                   "A row shows the app stored these values for the path. It is not evidence a person "
                   "played the file. A column naming the database is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each database is a different Android user's, and Source File otherwise. Each tested image with this store held one database. The helper that adds the column was checked on constructed rows only; this artifact was not run on two databases.")),
        "paths": ('*/com.avast.android.cleaner/databases/VideoOptimizerDb.db*',),
        "output_types": "standard",
        "artifact_icon": "film",
    },
    "avast_cleanup_cleaning_history": {
        "name": "Avast Cleanup Cleaning History",
        "description": "Cleaning operations Avast Cleanup recorded, with the bytes each reported removing",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-11",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Cloud & Files",
        "sample_data": {
            "emu_a15_oss2_v3": "Avast Cleanup 26.16.1 | 1 rows",
        },
        "notes": "One row per row of the CleanedItem table in "
                 "com.avast.android.cleaner/databases/cleaner.\nOn the one clean measured, Cleaned "
                 "was 20.5 seconds after the tap that started it. That was measured on the tested "
                 "device by starting a Quick Clean and reading the table afterwards. One "
                 "observation, so when in a clean the row is written, and the gap on a larger "
                 "clean, were not established.\n"
                 "Cleaned is Unix milliseconds reported as UTC. Cleaning Type, Category Id and "
                 "Group Item are reported as stored; no lookup table for the numeric category was "
                 "found in the store, so the integer would be printed rather than named. The "
                 "tested image held 1 row, of type QUICK_CLEAN, with Category Id and Group Item "
                 "both empty, so a row is not necessarily categorised.\nBytes Cleaned is the app's "
                 "own cleanedValueInBytes. A row records that the app reported removing that many "
                 "bytes; it does not identify which files were removed, and no table of the store "
                 "on the tested image listed them.\nThe store's IgnoredItem, TransferredItem and "
                 "cloudqueue tables held no rows on "
                 "the tested image and are a checked absence, as are AppNotificationItem in AppDb.db "
                 "and every table of BatteryAnalysisDb.db and purchase_database.\n"
                 "The app's directory-scanner.db is not parsed. Its AloneDir, AppLeftOver, JunkDir, "
                 "UsefulCacheDir and ExcludedDir tables are the vendor's own definitions of what "
                 "counts as junk rather than anything found on the device: on the tested image "
                 "AppLeftOver carried rows naming com.avast.cleanup.test.app1 and Test1, and JunkDir "
                 "entries carried regular expressions such as junk/[.{8}]. The app's own config.xml "
                 "preferences are not parsed either: every value in it is an opaque base64 blob "
                 "rather than readable text, and no key for them was looked for. A column naming the database is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each database is a different Android user's, and Source File otherwise. Each tested image with this store held one database. The helper that adds the column was checked on constructed rows only; this artifact was not run on two databases.",
        "paths": ('*/com.avast.android.cleaner/databases/cleaner*',),
        "output_types": "standard",
        "artifact_icon": "trash-2",
    },
}

import os

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, get_sqlite_db_records
from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files

def _name_store(data_headers, data_list):
    """Drop the trailing Source File column unless rows come from more than one store.

    With several stores the column becomes Android User when each store is a different
    Android user's, and stays Source File when the users do not tell the stores apart.
    """
    stores = {row[-1] for row in data_list}
    if len(stores) < 2:
        return data_headers[:-1], [row[:-1] for row in data_list]
    users = {store: android_user(store) for store in stores}
    if all(users.values()) and len(set(users.values())) == len(stores):
        return (data_headers[:-1] + ('Android User',),
                [row[:-1] + (users[row[-1]],) for row in data_list])
    return data_headers, data_list


PACKAGE = '/com.avast.android.cleaner/'
APP_DB = 'databases/AppDb.db'
CLEANER_DB = 'databases/cleaner'
PHOTO_DB = 'databases/PhotoAnalyzerDb.db'
VIDEO_DB = 'databases/VideoOptimizerDb.db'


def _files(context, suffix):
    """Storage-view collapsed files under this app's own directory whose path ends in suffix.

    CCleaner ships databases with these exact file names, so the package segment is checked
    here as well as in the artifact's paths: a widened pattern must not make this module read
    the other app's store. Directories are excluded because a pattern ending in * can match
    one and open() would raise on it.
    """
    out = []
    for found in unique_files(context):
        path = str(found).replace('\\', '/')
        if PACKAGE in path and path.endswith(suffix) and not os.path.isdir(found):
            out.append(found)
    return out


def _ms(value):
    """Unix milliseconds to UTC. Blank for absent values and for the app's -1 sentinel."""
    if value in (None, '', 0):
        return ''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return convert_unix_ts_to_utc(value / 1000)
    except (OverflowError, OSError, ValueError):
        return ''


def _tenant(context, path):
    """The storage class and Android user of the container a file sits in, else ''.

    A name read from one container is only ever attached to rows from the same one, so a
    second Android user's copy of the cache cannot name the first user's packages.
    """
    key, _ = canonical_path(context.get_relative_path(path))
    parts = str(key).split('\x00')
    return parts[1] if len(parts) == 3 else ''


def _app_titles(context):
    """(container, packageName) to title from the cleaner store's CachedApp name cache."""
    titles = {}
    for db_path in _files(context, CLEANER_DB):
        tenant = _tenant(context, db_path)
        for row in get_sqlite_db_records(db_path, 'SELECT packageName, title FROM CachedApp'):
            if row[0]:
                titles[(tenant, row[0])] = row[1] or ''
    return titles


@artifact_processor
def avast_cleanup_app_storage(context):
    titles = _app_titles(context)
    query = '''SELECT u.packageName, u.dataUsage, u.date, g.appSize, g.date
               FROM AppDataUsageItem u
               JOIN AppGrowingSizeItem g ON g.packageName = u.packageName
               ORDER BY g.appSize DESC'''
    data_list = []
    sources = []
    for db_path in _files(context, APP_DB):
        tenant = _tenant(context, db_path)
        records = get_sqlite_db_records(db_path, query)
        for r in records:
            data_list.append((_ms(r[2]), _ms(r[4]), r[0] or '',
                              titles.get((tenant, r[0]), ''),
                              r[1], r[3], context.get_relative_path(db_path)))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = (
        ('Data Usage Date', 'datetime'), ('App Size Date', 'datetime'), 'Package', 'App Name',
        'Data Usage (as stored)', 'App Size (as stored)', 'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def avast_cleanup_photo_analysis(context):
    query = '''SELECT dateTaken, path, mediaStoreId, scannedSizeInBytes, width, height,
                      orientation, facesCount, dark, blurry, color, cvScore,
                      classifiedAsBad, isHdr, invalid
               FROM MediaDbItem ORDER BY dateTaken DESC, path'''
    data_list = []
    sources = []
    for db_path in _files(context, PHOTO_DB):
        records = get_sqlite_db_records(db_path, query)
        for r in records:
            data_list.append((_ms(r[0]), r[1] or '', r[2], r[3], r[4], r[5], r[6], r[7],
                              r[8], r[9], r[10], r[11], r[12], r[13], r[14],
                              context.get_relative_path(db_path)))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = (
        ('Photo Taken', 'datetime'), 'Path', 'Media Store Id', 'Scanned Size (bytes)',
        'Width', 'Height', 'Orientation', 'Faces Count', 'Dark Score', 'Blurry Score',
        'Colour Score', 'CV Score', 'Classified As Bad', 'Is HDR', 'Invalid', 'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def avast_cleanup_duplicate_photos(context):
    query = 'SELECT time, setId, path FROM DuplicatesSetMember ORDER BY setId, path'
    data_list = []
    sources = []
    for db_path in _files(context, PHOTO_DB):
        records = get_sqlite_db_records(db_path, query)
        for when, set_id, path in records:
            data_list.append((when, set_id, path or '',
                              context.get_relative_path(db_path)))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = ('Time (as stored)', 'Set', 'Path', 'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def avast_cleanup_video_analysis(context):
    query = '''SELECT analyzedAt, lastModifiedTime, path, sizeBytes, durationMs, width,
                      height, rotation, frameRate, videoCodecMime, videoBitrateKbps,
                      audioCodecMime, audioBitrateKbps, isHdr, hasDrm, invalid
               FROM VideoOptimizerMediaItem ORDER BY analyzedAt DESC, path'''
    data_list = []
    sources = []
    for db_path in _files(context, VIDEO_DB):
        records = get_sqlite_db_records(db_path, query)
        for r in records:
            data_list.append((_ms(r[0]), _ms(r[1]), r[2] or '', r[3], r[4], r[5], r[6],
                              r[7], r[8], r[9] or '', r[10], r[11] or '', r[12], r[13],
                              r[14], r[15], context.get_relative_path(db_path)))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = (
        ('Analyzed', 'datetime'), ('Last Modified', 'datetime'), 'Path', 'Size (bytes)',
        'Duration (ms)', 'Width', 'Height', 'Rotation', 'Frame Rate', 'Video Codec',
        'Video Bitrate (kbps)', 'Audio Codec', 'Audio Bitrate (kbps)', 'Is HDR',
        'Has DRM', 'Invalid', 'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def avast_cleanup_cleaning_history(context):
    query = '''SELECT timestamp, cleaningType, categoryId, groupItemId, cleanedValueInBytes
               FROM CleanedItem ORDER BY timestamp DESC'''
    data_list = []
    sources = []
    for db_path in _files(context, CLEANER_DB):
        records = get_sqlite_db_records(db_path, query)
        for r in records:
            data_list.append((_ms(r[0]), r[1] or '', '' if r[2] is None else r[2],
                              r[3] or '', r[4], context.get_relative_path(db_path)))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = (
        ('Cleaned', 'datetime'), 'Cleaning Type', 'Category Id', 'Group Item',
        'Bytes Cleaned', 'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)
