"""Builds a synthetic Paytm (net.one97.paytm) passbook.db whose write-ahead log holds rows the current
table no longer does, for the Record Origin rows of Paytm Passbook.

Every value is invented. The database is written by SQLite itself in WAL mode with its automatic
checkpoint off, so the database file holds only the empty schema state and every later committed
state stays in the -wal. The table schemas are the app's, as the parser reads them.

The log holds these committed states after the schema: three rows added, the third with an
instrument row; two of them deleted with their instrument rows; the first changed; a fourth row
added; a fifth added with amount 100, changed to 200, then deleted. Paytm Passbook is expected to give
the two current rows as Live, the three deleted rows as Recovered (the third with its deleted
instrument row, the fifth with amount 200), and the first row's earlier values and the fifth's amount
100 as Earlier version, each with only the states that held it.

With missing-column the table has no isHiddenTxn column, as another app version's might not; the same
rows are expected, with Hidden blank.

    python admin/test/scripts/paytm_passbook_wal_fixture.py <output.zip> [missing-column]

The zip is the input for make_test_data.py, case 3 without and case 4 with missing-column:

    python admin/test/scripts/make_test_data.py paytm --case 3 --input <output.zip>
"""
import json
import pathlib
import sqlite3
import sys
import tempfile
import zipfile

ROOT = 'Dump/data/data/net.one97.paytm'
MEMBER_TIME = (2026, 12, 18, 0, 0, 0)

LISTING = (
    "CREATE TABLE `UthListingEntity` (`txnId` TEXT NOT NULL, `sourceTxnId` TEXT NOT NULL, `amount` REAL, "
    "`txnIndicator` INTEGER, `identifier` TEXT, `countryCode` TEXT, `mobileNumber` TEXT, `secondPartyInfo` TEXT, "
    "`statusKey` INTEGER, `narration` TEXT, `streamSource` TEXT, `txnCategory` INTEGER, `maskAmount` INTEGER, "
    "`docUpdatedDate` INTEGER, `txnDate` INTEGER NOT NULL DEFAULT 0, `ctasMap` TEXT, `txnActionLabel` TEXT, "
    "`userInstrumentInfo` TEXT, `searchableStrings` TEXT, `txnTag` TEXT, `isHiddenTxn` INTEGER, `remarks` TEXT, "
    "`errorCode` TEXT, `repeatPaymentUrl` TEXT, `txnType` INTEGER, `isSelfTransfer` INTEGER, "
    "`txnMode` INTEGER NOT NULL DEFAULT 0, `dedupeCategory` INTEGER NOT NULL DEFAULT 0, `localTxnValidity` INTEGER, "
    "`transactionInstrument` TEXT, `firstPartyInfo` TEXT, `message` TEXT, "
    "`verticalId` TEXT NOT NULL DEFAULT 'TPAP_PASSBOOK', `metaData` TEXT, `instrumentResId` INTEGER, "
    "`metaData_info_1` TEXT, `metaData_info_2` TEXT, `boolFlag_1` INTEGER, `boolFlag_2` INTEGER, "
    "`shortIntValue_1` INTEGER, `shortIntValue_2` INTEGER, `longIntValue_1` INTEGER, `longIntValue_2` INTEGER, "
    "`modelData_1` TEXT, `modelData_2` TEXT, PRIMARY KEY(`sourceTxnId`))"
)
INSTRUMENT = (
    "CREATE TABLE `UthInstrumentEntity` (`sourceTxnId` TEXT NOT NULL, `instrumentType` INTEGER, "
    "`subInstrumentType` INTEGER, `identifier` TEXT, `accountType` TEXT, `logoUrl` TEXT, `instrumentName` TEXT, "
    "`id` INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, FOREIGN KEY(`sourceTxnId`) REFERENCES "
    "`UthListingEntity`(`sourceTxnId`) ON UPDATE CASCADE ON DELETE CASCADE )"
)


def listing(source, txn_id, date, amount, label, txn_type, stream, search, party, instruments=None, **extra):
    row = {
        'txnId': txn_id, 'sourceTxnId': source, 'amount': amount, 'txnIndicator': 2, 'statusKey': 2,
        'streamSource': stream, 'txnCategory': 1, 'docUpdatedDate': date + 1500, 'txnDate': date,
        'txnActionLabel': label, 'secondPartyInfo': json.dumps(party), 'searchableStrings': search,
        'userInstrumentInfo': json.dumps(instruments or []), 'txnType': txn_type, 'isSelfTransfer': 0,
        'isHiddenTxn': 0,
    }
    row.update(extra)
    return row


def insert(db, row):
    known = {column[1] for column in db.execute('PRAGMA table_info(UthListingEntity)')}
    row = {name: value for name, value in row.items() if name in known}
    db.execute(f"INSERT INTO UthListingEntity ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})",
               tuple(row.values()))


def passbook(folder, missing_column):
    """(passbook.db bytes, passbook.db-wal bytes), copied while the connection is open so no
    checkpoint has run."""
    path = folder / 'passbook.db'
    db = sqlite3.connect(path, isolation_level=None)
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('PRAGMA wal_autocheckpoint=0')
    db.execute('BEGIN')
    db.execute(LISTING.replace('`isHiddenTxn` INTEGER, ', '') if missing_column else LISTING)
    db.execute(INSTRUMENT)
    db.execute('COMMIT')
    db.execute('BEGIN')
    insert(db, listing('SYNTHR001', 'SYNTHR001:tDate:1700000000000:source:UPI', 1700000000000, 75.25, 'Paid', 4,
                       'UPI', '75.25,example kiosk,examplekiosk@okexample,200000000001',
                       {'name': 'Example Kiosk', 'identifier': 'examplekiosk@okexample'}))
    insert(db, listing('SYNTHR002', 'ORDSYNTH0002:tDate:1700100000000:source:OMS', 1700100000000, 499, 'Paid', 4,
                       'OMS', '499,example store,200000000002,ORDSYNTH0002',
                       {'name': 'Example Store', 'identifier': 'examplestore@okexample'},
                       [{'instrumentName': 'Example Bank', 'identifier': '0000_EXMP0000002', 'accountType': 'savings'}],
                       remarks='Synthetic remark'))
    insert(db, listing('SYNTHR003', 'SYNTHR003:tDate:1700200000000:source:UPI', 1700200000000, 60, 'Received', 5,
                       'UPI', '60,example friend,200000000003', {'name': 'Example Friend', 'identifier': 'friend@okexample'},
                       txnIndicator=1, txnCategory=2))
    db.execute("INSERT INTO UthInstrumentEntity (sourceTxnId, identifier, accountType, instrumentName) "
               "VALUES ('SYNTHR003', '0000_EXMP0000003', 'current', 'Example Other Bank')")
    db.execute('COMMIT')
    db.execute('BEGIN')
    db.execute("DELETE FROM UthInstrumentEntity WHERE sourceTxnId IN ('SYNTHR002', 'SYNTHR003')")
    db.execute("DELETE FROM UthListingEntity WHERE sourceTxnId IN ('SYNTHR002', 'SYNTHR003')")
    db.execute('COMMIT')
    db.execute("UPDATE UthListingEntity SET amount = 80.5, txnActionLabel = 'Paid (changed)' WHERE sourceTxnId = 'SYNTHR001'")
    insert(db, listing('SYNTHR004', 'SYNTHR004:tDate:1700300000000:source:UPI', 1700300000000, 12, 'Sent', 1,
                       'UPI', '12,example person,200000000004', {'name': 'Example Person', 'identifier': 'person@okexample'}))
    insert(db, listing('SYNTHR005', 'SYNTHR005:tDate:1700400000000:source:UPI', 1700400000000, 100, 'Paid', 4,
                       'UPI', '100,example shop,200000000005', {'name': 'Example Shop', 'identifier': 'shop@okexample'}))
    db.execute("UPDATE UthListingEntity SET amount = 200 WHERE sourceTxnId = 'SYNTHR005'")
    db.execute("DELETE FROM UthListingEntity WHERE sourceTxnId = 'SYNTHR005'")
    files = (path.read_bytes(), (folder / 'passbook.db-wal').read_bytes())
    db.close()
    return files


def write(target, missing_column):
    with tempfile.TemporaryDirectory() as folder:
        database, wal = passbook(pathlib.Path(folder), missing_column)
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, data in (('passbook.db', database), ('passbook.db-wal', wal)):
            archive.writestr(zipfile.ZipInfo(f'{ROOT}/databases/{name}', MEMBER_TIME), data)


if __name__ == '__main__':
    if not sys.argv[1:] or not sys.argv[1].endswith('.zip') or sys.argv[2:] not in ([], ['missing-column']):
        sys.exit(__doc__)
    write(sys.argv[1], bool(sys.argv[2:]))
