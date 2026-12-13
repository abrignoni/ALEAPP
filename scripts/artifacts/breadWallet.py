__artifacts_v2__ = {
    "breadwallet_transaction_metadata": {
        "name": "BRD (BreadWallet) - Transaction Metadata Records",
        "description": "Transaction metadata records held in the BRD key-value store, giving the "
                       "part of each key after the txn2- prefix (in the app's published source a "
                       "SHA-256 digest of the transaction hash, not the hash itself) and the "
                       "thetime value, read as Unix milliseconds, of the lowest and highest version "
                       "of each record",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from the kvStoreTable of databases/platform.db, taking the rows whose key begins "
                 "with 'txn2-'.\nWhat these rows are is taken from the app's published source: it names the "
                 "constant TX_META_DATA_KEY_PREFIX "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app/src/main/java/com/platform/interfaces/MetaDataManager.kt#L72), "
                 "builds these keys in getTxMetaDataKey (#L433-L454) and selects them with a query on key "
                 "like 'txn2-%' "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app/src/main/java/com/platform/kvstore/ReplicatedKVStore.java#L459). "
                 "The APK in the extraction was not compared.\nThe part of the key after the prefix is "
                 "reported as stored under Key Suffix (after txn2-). It is 64 hexadecimal characters on "
                 "the tested corpus. In the app's published source the key is the prefix plus the hex "
                 "SHA-256 of the transaction hash (in the current form, of the hash bytes reversed after "
                 "any 0x prefix is removed; in the legacy form, of the hash string) "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app/src/main/java/com/platform/interfaces/MetaDataManager.kt#L433-L454). "
                 "On that source this value is not the transaction hash and cannot be searched as one. A "
                 "known transaction hash could be compared by computing the same digest; this was not "
                 "exercised on the tested corpus. Which app version wrote the tested store was not "
                 "compared with that commit, and the commit is dated after the rows in the tested store, "
                 "so the key form and prefixes in use when the store was written may differ.\nIn the same "
                 "source the current key form puts ERC-20 token transfers under a separate prefix, tkxf- "
                 "(TK_META_DATA_KEY_PREFIX); the legacy form uses txn2- for both. This artifact does not "
                 "select tkxf- rows; the BRD - Key-Value Store artifact reads the table unfiltered and "
                 "would list them. None were present on the tested corpus.\nThe stored value is NOT "
                 "decoded. On the tested corpus all 38 values in kvStoreTable began with the same four "
                 "bytes (zero), followed by high-entropy bytes. In the app's published source the store "
                 "encrypts each value with ChaCha20-Poly1305 under a key created from the value its user "
                 "manager returns from getAuthKey, and stores a 12-byte nonce followed by the ciphertext "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app/src/main/java/com/platform/kvstore/ReplicatedKVStore.java#L67, "
                 "#L103-L143 and #L180-L186). This artifact does not look for that key and does not "
                 "decrypt. So the fields a TxMetaData record holds in the app's published source are not "
                 "recovered. They include device id, comment, exchange currency and rate, block height, "
                 "fee rate, transaction size, creation time, and an optional gift record with key data and "
                 "a recipient name "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app-core/src/main/java/com/breadwallet/platform/entities/TxMetaData.kt#L56-L67 "
                 "and #L121-L127). What this artifact establishes is that a transaction metadata record "
                 "exists under that key, with the thetime values of its versions. The transaction itself "
                 "is not identified by the key alone.\nIn the app's published source the store inserts a "
                 "new version row each time a value is set, each time it records the remote version after "
                 "a sync (the value is copied forward) and when a key is deleted (the new row has deleted "
                 "set to 1). If the insert is refused, the same source falls back to updating the rows of "
                 "that key (#L304-L308 in ReplicatedKVStore.java). Version Count therefore counts rows, "
                 "not edits. Lowest Version Time (thetime) and Highest Version Time (thetime) are the "
                 "thetime values, read as Unix milliseconds, of the lowest and highest version of the key. "
                 "Latest Version is the highest version number present. Deleted is Yes when the deleted "
                 "column of that version is non-zero, otherwise No. No row on the tested corpus had the "
                 "deleted flag set, so the Yes value is unexercised. Value Size (bytes) is the length of "
                 "the stored value of the highest version.\nIn the app's published source every writer of "
                 "thetime (the set, remote version and delete paths) takes System.currentTimeMillis() at "
                 "the moment the row is inserted. A remote record's time is passed in during sync but the "
                 "insert does not use it. On that source thetime is the device clock time when the row was "
                 "written, and it follows the device clock setting. Reference: "
                 "https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app/src/main/java/com/platform/kvstore/ReplicatedKVStore.java#L265-L279 "
                 ", #L832-L857 and #L915-L938 in the same file. On galaxys10_a10 all 38 thetime values "
                 "read as milliseconds fall on a single UTC date.\nThe whole of platform.db lived in its "
                 "write-ahead log on the tested corpus: read without the WAL the database has no tables at "
                 "all. The sidecars are in the paths above and must travel with the database.",
        "paths": ('*/com.breadwallet/databases/platform.db*',),
        "output_types": "standard",
        "artifact_icon": "hash",
        "sample_data": {
            "galaxys10_a10": "Android 10 | BRD | 3 rows",
        },
    },
    "breadwallet_kv_store": {
        "name": "BRD (BreadWallet) - Key-Value Store",
        "description": "Records in the BRD key-value store, with the key, the version, the "
                       "thetime value and the size of the stored value",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from the kvStoreTable of databases/platform.db, without filtering, so the "
                 "transaction metadata rows the BRD - Transaction Metadata Records artifact reports "
                 "separately also appear here, as do any tkxf- token transfer metadata rows, which that "
                 "artifact does not select.\nThe values are not decoded; only the size is reported. The BRD "
                 "- Transaction Metadata Records notes give the published source's encryption of these "
                 "values. The keys are stored as readable text and are what this artifact is for: they are "
                 "reported as stored, with the thetime value of each row read as Unix milliseconds in the "
                 "Time (thetime) column. What thetime holds, and when a new version row is written, are "
                 "described with their sources in the BRD - Transaction Metadata Records notes. Remote "
                 "Version is the stored remote_version value. Deleted is Yes when the stored deleted "
                 "column is non-zero. Value Size (bytes) is the length of the stored value.\nKeys observed "
                 "on the tested corpus were wallet-info, asset-index, three keys beginning plat-vuex-, and "
                 "the txn2- transaction metadata keys. What the wallet-info, asset-index and plat-vuex- "
                 "keys hold beyond their names is not established here. In the app's published source "
                 "asset-index is the key a token-list-metadata key is migrated to "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app/src/main/java/com/platform/interfaces/MetaDataManager.kt#L346-L352).\nOn "
                 "the tested corpus 7 of the 8 keys have more than one version row.\nThe whole of "
                 "platform.db lived in its write-ahead log on the tested corpus, so the sidecars must "
                 "travel with the database.",
        "paths": ('*/com.breadwallet/databases/platform.db*',),
        "output_types": "standard",
        "artifact_icon": "database",
        "sample_data": {
            "galaxys10_a10": "Android 10 | BRD | 38 rows",
        },
    },
    "breadwallet_app_state": {
        "name": "BRD (BreadWallet) - App State",
        "description": "The preferences held in the BRD shared preferences file, including userId, phraseWritten "
                       "and walletRewardId, as stored",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from shared_prefs/MyPrefsFile.xml.\nEvery value is reported as stored, under the "
                 "preference name the app stored it against. The only reading added is the Value As "
                 "Timestamp column for secureTime. userId is a UUID as stored. In the app's published "
                 "source this preference is returned by a method named getDeviceId, which creates it with "
                 "a random UUID on the device when it is not already set "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app-core/src/main/java/com/breadwallet/tools/manager/BRSharedPrefs.kt#L264-L273). "
                 "Which app version wrote the tested file was not compared with that commit. "
                 "walletRewardId is four groups of four lowercase letters and digits separated by spaces; "
                 "phraseWritten and rewardsAnimationShown are booleans; appForegroundedCount is an "
                 "integer. secureTime is read as Unix epoch milliseconds in the Value As Timestamp column. "
                 "In the app's published source it is set from the Date header of an HTTP response "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app-core/src/main/java/com/platform/APIClient.kt#L367-L372), "
                 "so it is a server-reported time, not a device clock time.\nphraseWritten is reported as "
                 "the stored boolean. Its name refers to the recovery phrase, but what user action sets it "
                 "is not established by anything in the extraction, so no behaviour is asserted from "
                 "it.\nThe fcmToken preference is included and is reported as stored. In the app's "
                 "published source it is written by putFCMRegistrationToken from the Firebase messaging "
                 "service (BRSharedPrefs.kt#L310-L311). On the tested corpus the only preference named for "
                 "the recovery phrase is phraseWritten, a boolean. No preference is named for a private "
                 "key or wallet seed, and no value has the shape of a word phrase; this describes one file "
                 "on one image. Two values named bundleHash_* are 64 hexadecimal characters; they are "
                 "reported as stored and were not examined further. The artifact lists every top-level "
                 "preference in the file without filtering. The members of a string-set preference are not "
                 "read; the tested file held no string-set preference.\nThe app's published source also "
                 "creates an androidx.security EncryptedSharedPreferences file named crypto_shared_prefs "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app/src/main/java/com/breadwallet/app/BreadApp.kt#L126 "
                 "and #L530-L535). It is not read by this artifact and its contents are not recovered.",
        "paths": ('*/com.breadwallet/shared_prefs/MyPrefsFile.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
        "sample_data": {
            "galaxys10_a10": "Android 10 | BRD | 11 rows",
        },
    },
    "breadwallet_exchange_rates": {
        "name": "BRD (BreadWallet) - Cached Exchange Rates",
        "description": "Exchange rates stored in the BRD app's currency table, giving the iso, code, rate and "
                       "name stored on each row",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-07",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from currencyTable_v2 in databases/breadwallet.db.\nThe table stores a code, a name, "
                 "a rate and an iso. The published source comments iso as 'iso for the currency of "
                 "exchange (BTC, BCH, ETH)' "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app-core/src/main/java/com/breadwallet/tools/sqlite/BRSQLiteHelper.java#L81) "
                 "and code as 'this currency code (USD, RUB)' "
                 "(https://github.com/breadwallet/breadwallet-android/blob/dfbbfbfc92dae054e47f245e1ce2ac8a39e65e57/app-core/src/main/java/com/breadwallet/legacy/presenter/entities/CurrencyEntity.kt#L30). "
                 "Reading the rate as the value of one unit of iso expressed in code is not stated in that "
                 "source and was not compared with a market price source. On the tested corpus the code "
                 "column holds three currency codes across 443 rows and the iso column 149 values. The "
                 "rate column is declared integer and holds integers on 13 rows and reals on 430. The "
                 "columns are reported under the stored column names (iso, code, rate, name) and no "
                 "reading is applied to the headers.\nThis table carries no timestamp of its own, so when "
                 "these rates were fetched is not recorded here. They are rates the app stored, which is "
                 "not evidence of a transaction at that rate.",
        "paths": ('*/com.breadwallet/databases/breadwallet.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "trending-up",
        "sample_data": {
            "galaxys10_a10": "Android 10 | BRD | 443 rows",
        },
    },
}

import xml.etree.ElementTree as ET

from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, does_table_exist_in_db,
                               get_file_path, get_sqlite_db_records, logfunc)

# Named TX_META_DATA_KEY_PREFIX in the application's own code; see the artifact notes.
TX_META_DATA_KEY_PREFIX = 'txn2-'


def _ms(value):
    if not value:
        return ''
    try:
        return convert_unix_ts_to_utc(int(value) / 1000)
    except (TypeError, ValueError):
        return ''


@artifact_processor
def breadwallet_transaction_metadata(context):
    source_path = get_file_path(context.get_files_found(), 'platform.db')
    data_list = []

    if source_path and does_table_exist_in_db(source_path, 'kvStoreTable'):
        records = {}
        query = ('SELECT key, version, thetime, deleted, length(value) '
                 "FROM kvStoreTable WHERE key LIKE 'txn2-%'")
        for record in get_sqlite_db_records(source_path, query):
            key = record[0]
            entry = records.setdefault(key, [])
            entry.append((record[1], record[2], record[3], record[4]))

        for key, versions in records.items():
            versions.sort(key=lambda item: item[0])
            first, last = versions[0], versions[-1]
            data_list.append((
                _ms(first[1]),
                _ms(last[1]),
                key[len(TX_META_DATA_KEY_PREFIX):],
                len(versions),
                last[0],
                'Yes' if last[2] else 'No',
                last[3],
                key,
            ))

    data_headers = (
        ('Lowest Version Time (thetime)', 'datetime'),
        ('Highest Version Time (thetime)', 'datetime'),
        'Key Suffix (after txn2-)',
        'Version Count',
        'Latest Version',
        'Deleted',
        'Value Size (bytes)',
        'Key (as stored)',
    )
    return data_headers, data_list, source_path


@artifact_processor
def breadwallet_kv_store(context):
    source_path = get_file_path(context.get_files_found(), 'platform.db')
    data_list = []

    if source_path and does_table_exist_in_db(source_path, 'kvStoreTable'):
        query = ('SELECT thetime, key, version, remote_version, deleted, length(value) '
                 'FROM kvStoreTable ORDER BY thetime')
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((
                _ms(record[0]),
                record[1],
                record[2],
                record[3],
                'Yes' if record[4] else 'No',
                record[5],
            ))

    data_headers = (
        ('Time (thetime)', 'datetime'),
        'Key',
        'Version',
        'Remote Version',
        'Deleted',
        'Value Size (bytes)',
    )
    return data_headers, data_list, source_path


@artifact_processor
def breadwallet_app_state(context):
    source_path = get_file_path(context.get_files_found(), 'MyPrefsFile.xml')
    data_list = []

    if source_path:
        try:
            root = ET.parse(source_path).getroot()
        except (ET.ParseError, OSError) as error:
            logfunc(f'BRD: could not read {source_path}: {error}')
            root = None
        if root is not None:
            for child in root:
                name = child.get('name') or ''
                value = child.get('value')
                if value is None:
                    value = child.text or ''
                readable = _ms(value) if name == 'secureTime' else ''
                data_list.append((name, value, child.tag, readable))

    data_headers = (
        'Preference Name',
        'Value',
        'Stored Type',
        ('Value As Timestamp', 'datetime'),
    )
    return data_headers, data_list, source_path


@artifact_processor
def breadwallet_exchange_rates(context):
    source_path = get_file_path(context.get_files_found(), 'breadwallet.db')
    data_list = []

    if source_path and does_table_exist_in_db(source_path, 'currencyTable_v2'):
        query = 'SELECT iso, code, rate, name FROM currencyTable_v2 ORDER BY iso, code'
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((
                record[0],
                record[1],
                record[2],
                record[3],
            ))

    data_headers = (
        'iso',
        'code',
        'rate',
        'name',
    )
    return data_headers, data_list, source_path
