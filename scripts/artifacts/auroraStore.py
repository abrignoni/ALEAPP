__artifacts_v2__ = {
    "aurora_store_accounts": {
        "name": "Aurora Store - Accounts",
        "description": "Parses the account table of the Aurora Store Android app.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-01",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Installed Apps",
        "sample_data": {
            "emu_a15_oss2_v3": "Aurora Store 4.8.4 | 1 rows",
            "emu_a15_oss_v17": "Aurora Store 4.8.4 | 1 rows",
            "emu_a15_oss_v6": "Aurora Store 4.8.4 | 1 rows",
            "emu_a15_oss_v9": "Aurora Store 4.8.4 | 1 rows",
        },
        "notes": "One row per entry in the account table of databases/aurora_database. Aurora "
                 "Store is an open source client for Google Play. Each row is an account record, "
                 "with the Email and Display Name it carries, the Account Type, and Added which "
                 "is Unix milliseconds reported as UTC. Account Type is the app's own value and "
                 "is reported as stored; on the tested device it read ANONYMOUS. No source is "
                 "cited here for what the ANONYMOUS and GOOGLE values denote, so whether the "
                 "Email belongs to the person using the device or to an account the project "
                 "operates is not established from this field alone. The stored auth and AAS "
                 "tokens are credentials and are deliberately not reported. Added is the time "
                 "the account record carries, as stored. A column naming the database is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each database is a different Android user's, and Source File otherwise. Each of the four tested images held one database, so that column was checked on constructed files only.",
        "paths": ('*/com.aurora.store/databases/aurora_database*',),
        "output_types": "standard",
        "artifact_icon": "user",
    },
    "aurora_store_downloads": {
        "name": "Aurora Store - Downloads",
        "description": "Parses the download table of the Aurora Store Android app.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-01",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Installed Apps",
        "sample_data": {
            "emu_a15_oss2_v3": "Aurora Store 4.8.4 | 6 rows",
            "emu_a15_oss_v17": "Aurora Store 4.8.4 | 39 rows",
            "emu_a15_oss_v6": "Aurora Store 4.8.4 | 0 rows, checked: the download table is present and empty",
            "emu_a15_oss_v9": "Aurora Store 4.8.4 | 0 rows",
        },
        "notes": "One row per entry in the download table of databases/aurora_database. Each row "
                 "is an app Aurora Store was asked to download, with its Package, Display Name, "
                 "Version Code, Size in bytes, the Download Status as the app records it, how "
                 "many of the expected files arrived, the Target SDK, whether the app Requires "
                 "GMS, and Downloaded At, read here as Unix milliseconds and reported as UTC; on "
                 "the tested rows this gave dates from 5 to 12 September 2026. Installed is the "
                 "app's installed flag, reported as stored. On emu_a15_oss_v17 (39 rows) and "
                 "emu_a15_oss2_v3 (6 rows) Download Status read INSTALLED on 44 rows and FAILED "
                 "on 1, while Installed read No on all 45, so the Installed flag does not by "
                 "itself show whether an app is installed. The download table was present and "
                 "empty on emu_a15_oss_v6. The update table is reported by the Updates "
                 "artifact; the ignored_update table is named in that artifact's notes and is "
                 "not read. A column naming the database is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each database is a different Android user's, and Source File otherwise. Each tested image with this store held one database. The helper that adds the column was checked on constructed rows only; this artifact was not run on two databases.",
        "paths": ('*/com.aurora.store/databases/aurora_database*',),
        "output_types": "standard",
        "artifact_icon": "download",
    },
    "aurora_store_favourites": {
        "name": "Aurora Store - Favourites",
        "description": "Parses favourited apps from the Aurora Store Android app.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-01",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Installed Apps",
        "sample_data": {
            "emu_a15_oss2_v3": "Aurora Store 4.8.4 | 0 rows",
            "emu_a15_oss_v17": "Aurora Store 4.8.4 | 1 rows",
            "emu_a15_oss_v6": "Aurora Store 4.8.4 | 1 rows",
            "emu_a15_oss_v9": "Aurora Store 4.8.4 | 1 rows",
        },
        "notes": "One row per entry in the favourite table of databases/aurora_database. A "
                 "favourite is an entry in the app's favourite table; on the tested device the "
                 "one entry was created by marking an app from its page, and whether the app "
                 "writes entries here on its own was not established. Each row carries the "
                 "Package, the Display Name, Added as Unix milliseconds reported as UTC, and "
                 "Mode, reported as stored, which Aurora Store 4.8.4 declares as an enum of "
                 "MANUAL and IMPORT (Favourite.kt at tag 4.8.4, "
                 "ad3d349edce82e119ba239f3a07b3afe028abd19); the tested device recorded MANUAL "
                 "for an entry added from an app's page. On the tested device one app was "
                 "favourited and never downloaded, which is the "
                 "distinction this artifact exists to show against the Downloads artifact. A column naming the database is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each database is a different Android user's, and Source File otherwise. Each tested image with this store held one database. The helper that adds the column was checked on constructed rows only; this artifact was not run on two databases.",
        "paths": ('*/com.aurora.store/databases/aurora_database*',),
        "output_types": "standard",
        "artifact_icon": "star",
    },
    "aurora_store_updates": {
        "name": "Aurora Store - Updates and Reviews",
        "description": "Parses the update and review tables of the Aurora Store Android app.",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-01",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Installed Apps",
        "sample_data": {
            "emu_a15_oss2_v3": "Aurora Store 4.8.4 | 0 rows",
            "emu_a15_oss_v17": "Aurora Store 4.8.4 | 0 rows",
            "emu_a15_oss_v6": "Aurora Store 4.8.4 | 0 rows, checked: the update and review tables are present and empty",
            "emu_a15_oss_v9": "Aurora Store 4.8.4 | 0 rows",
        },
        "notes": "Rows from the update and review tables of databases/aurora_database, combined "
                 "because both key on a package and both were empty on the tested device. An "
                 "update row carries a Package, Display Name, Version Name and Code, Developer "
                 "and Size, with the changelog in Text. Aurora Store 4.8.4 declares the update "
                 "table's updatedOn as a String (Update.kt line 31 at tag 4.8.4, "
                 "ad3d349edce82e119ba239f3a07b3afe028abd19), and the table's own CREATE "
                 "statement declares the column TEXT. The form of that text is not "
                 "established, because no tested image held an update row, so it is shown "
                 "unconverted in Updated On (as stored) and the Timestamp of an update row "
                 "is left blank. Timestamp is filled for review rows only, from the review "
                 "table's timeStamp, an INTEGER column read here as Unix milliseconds and "
                 "reported as UTC, a unit no tested row exercised. A review row carries the Title and Comment "
                 "joined in Text, the Rating and the account Email; its Display Name column "
                 "holds the review's userName and Version its appVersion. Both are described "
                 "from the schema, since neither table held a row on the tested device, and "
                 "what the app writes to them was not exercised. Kind "
                 "names which table a row came from. Both tables were present and empty on "
                 "emu_a15_oss_v6, where no app was installed through Aurora Store and no review "
                 "was written, so this artifact is a checked absence there; the columns come "
                 "from the schema. The update table was also empty on emu_a15_oss_v17 and "
                 "emu_a15_oss2_v3, which hold download rows. The ignored_update table holds only a package and a version "
                 "code and is named here rather than given its own artifact. The exodus_tracker "
                 "table held 432 rows on the tested device and is not parsed; its name refers to "
                 "the Exodus Privacy tracker catalogue and nothing in it was read as device "
                 "activity. A column naming the database is added only when rows come from more than one: Android User, the user its path denotes (data/data is user 0), when each database is a different Android user's, and Source File otherwise. Each tested image with this store held one database. The helper that adds the column was checked on constructed rows only; this artifact was not run on two databases.",
        "paths": ('*/com.aurora.store/databases/aurora_database*',),
        "output_types": "standard",
        "artifact_icon": "refresh-cw",
    },
}

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, get_sqlite_db_records
from scripts.artifacts.storagePathViews import android_user, unique_files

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


DB_SUFFIX = 'databases/aurora_database'


def _db_files(context):
    return [str(f).replace('\\', '/') for f in unique_files(context)
            if str(f).replace('\\', '/').endswith(DB_SUFFIX)]


def _ms(value):
    if not value:
        return ''
    try:
        return convert_unix_ts_to_utc(int(value) // 1000)
    except (TypeError, ValueError):
        return ''


def _yesno(value):
    if value in (1, '1'):
        return 'Yes'
    if value in (0, '0'):
        return 'No'
    return ''


@artifact_processor
def aurora_store_accounts(context):
    query = '''SELECT addedAt, email, displayName, type, isDefault, authViaMicroG, id
               FROM account ORDER BY addedAt DESC'''
    data_list = []
    sources = []
    for db_path in _db_files(context):
        records = get_sqlite_db_records(db_path, query)
        for r in records:
            data_list.append((_ms(r[0]), r[1] or '', r[2] or '', r[3] or '',
                              _yesno(r[4]), _yesno(r[5]), r[6] or '',
                              context.get_relative_path(db_path)))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = (('Added', 'datetime'), 'Email', 'Display Name',
                    'Account Type (as stored)', 'Default', 'Via microG', 'Account ID',
                    'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def aurora_store_downloads(context):
    query = '''SELECT downloadedAt, displayName, packageName, versionCode, size,
                      downloadStatus, isInstalled, totalFiles, downloadedFiles,
                      targetSdk, requiresGMS, id
               FROM download ORDER BY downloadedAt DESC'''
    data_list = []
    sources = []
    for db_path in _db_files(context):
        records = get_sqlite_db_records(db_path, query)
        for r in records:
            data_list.append((_ms(r[0]), r[1] or '', r[2] or '', r[3], r[4],
                              r[5] or '', _yesno(r[6]), r[7], r[8], r[9],
                              _yesno(r[10]), r[11],
                              context.get_relative_path(db_path)))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = (('Downloaded At', 'datetime'), 'Display Name', 'Package',
                    'Version Code', 'Size (bytes)', 'Download Status (as stored)',
                    'Installed', 'Total Files', 'Downloaded Files', 'Target SDK',
                    'Requires GMS', 'Download ID', 'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def aurora_store_favourites(context):
    query = '''SELECT added, displayName, packageName, mode
               FROM favourite ORDER BY added DESC'''
    data_list = []
    sources = []
    for db_path in _db_files(context):
        records = get_sqlite_db_records(db_path, query)
        for r in records:
            data_list.append((_ms(r[0]), r[1] or '', r[2] or '', r[3] or '',
                              context.get_relative_path(db_path)))
        if records and db_path not in sources:
            sources.append(db_path)

    data_headers = (('Added', 'datetime'), 'Display Name', 'Package',
                    'Mode (as stored)', 'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def aurora_store_updates(context):
    update_query = '''SELECT updatedOn, displayName, packageName, versionName, versionCode,
                             developerName, size, changelog
                      FROM "update"'''
    review_query = '''SELECT timeStamp, packageName, title, comment, rating, accountEmail,
                             userName, appVersion
                      FROM review'''
    data_list = []
    sources = []
    for db_path in _db_files(context):
        seen = False
        for r in get_sqlite_db_records(db_path, update_query):
            seen = True
            data_list.append(('', r[0] if r[0] is not None else '', 'Update',
                              r[1] or '', r[2] or '', r[3] or '',
                              r[4], r[5] or '', r[6], '', '', r[7] or '',
                              context.get_relative_path(db_path)))
        for r in get_sqlite_db_records(db_path, review_query):
            seen = True
            data_list.append((_ms(r[0]), '', 'Review', r[6] or '', r[1] or '', r[7] or '',
                              '', '', '', r[4], r[5] or '', f'{r[2] or ""} {r[3] or ""}'.strip(),
                              context.get_relative_path(db_path)))
        if seen and db_path not in sources:
            sources.append(db_path)

    data_headers = (('Timestamp', 'datetime'), 'Updated On (as stored)', 'Kind',
                    'Display Name', 'Package',
                    'Version', 'Version Code', 'Developer', 'Size (bytes)', 'Rating',
                    'Account Email', 'Text', 'Source File')
    data_headers, data_list = _name_store(data_headers, data_list)
    return data_headers, data_list, '\n'.join(sources)
