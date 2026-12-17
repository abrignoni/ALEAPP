"""Builds synthetic Paytm (net.one97.paytm) app data for Paytm Passbook - Recovered, Paytm Cached Bills and
Recharges and Paytm Cached Order Details.

Every value is invented. The files are written here by encoders that share no code with
scripts/artifacts/paytm.py: the passbook is written by SQLite itself in WAL mode, with its automatic
checkpoint off, so earlier committed states stay in the -wal; the cache entries are laid out from
Chromium's Simple Cache entry format (net/disk_cache/simple/simple_entry_format.h) and the HTTP
response metadata from net/http/http_response_info.cc. The table schemas are the app's, as the
parser reads them; the JSON field names are the ones the parser reads. What an installed app writes
was observed on one device and is described in the artifacts' notes; this data says nothing about it.

The passbook's log holds four committed states after the schema: three rows added, two of them with an
instrument row; two of them deleted; the third changed; a fourth row added. Two rows are expected in
Paytm Passbook - Recovered, and the changed row is not. Cases the device data did not exercise are
built on purpose: an order body sent gzip-encoded, an order with two items, a list entry whose bills
are not a list, entries under other keys, and a file named like an entry that is not one.

    python admin/test/scripts/paytm_stores_fixture.py <output.zip>

The zip is the input for make_test_data.py:

    python admin/test/scripts/make_test_data.py paytm --case 2 --input <output.zip>
"""
import gzip
import hashlib
import json
import pathlib
import sqlite3
import struct
import sys
import tempfile
import zipfile

ROOT = 'Dump/data/data/net.one97.paytm'
MEMBER_TIME = (2026, 12, 17, 0, 0, 0)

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
    db.execute(f"INSERT INTO UthListingEntity ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})",
               tuple(row.values()))


def passbook(folder):
    """(passbook.db bytes, passbook.db-wal bytes), copied while the connection is open so no
    checkpoint has run."""
    path = folder / 'passbook.db'
    db = sqlite3.connect(path, isolation_level=None)
    db.execute('PRAGMA journal_mode=WAL')
    db.execute('PRAGMA wal_autocheckpoint=0')
    db.execute('BEGIN')
    db.execute(LISTING)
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
    files = (path.read_bytes(), (folder / 'passbook.db-wal').read_bytes())
    db.close()
    return files


# ---- Chromium Simple Cache ---------------------------------------------------------------------------------

INITIAL_MAGIC = 0xFCFB6D1BA7725C30  # kSimpleInitialMagicNumber
FINAL_MAGIC = 0xF4FA6F45970D41D8    # kSimpleFinalMagicNumber
FLAG_HAS_KEY_SHA256 = 2             # SimpleFileEOF::FLAG_HAS_KEY_SHA256
WINDOWS_TO_UNIX_MICROSECONDS = 11644473600 * 1000000


def pickle_string(data):
    return struct.pack('<i', len(data)) + data + b'\0' * (-len(data) % 4)


def response_info(unix_seconds, headers):
    """A base::Pickle of HttpResponseInfo, persistence version 3, request and response times."""
    time = unix_seconds * 1000000 + WINDOWS_TO_UNIX_MICROSECONDS
    body = struct.pack('<Iqq', 3, time - 300000, time) + pickle_string(b'\0'.join(headers) + b'\0\0')
    return struct.pack('<I', len(body)) + body


def entry(key, body, metadata=b''):
    """A Simple Cache entry file (_0): header, key, stream 1, its EOF, stream 0, the key's SHA-256, EOF."""
    raw = key.encode('utf-8')
    return (struct.pack('<QIIII', INITIAL_MAGIC, 5, len(raw), 0, 0) + raw + body
            + struct.pack('<QIIII', FINAL_MAGIC, 0, 0, len(body), 0) + metadata + hashlib.sha256(raw).digest()
            + struct.pack('<QIIII', FINAL_MAGIC, FLAG_HAS_KEY_SHA256, 0, len(metadata), 0))


def as_bytes(value):
    return json.dumps(value, ensure_ascii=False).encode('utf-8')


def bills_list():
    return {'data': [
        {'type': 'recent', 'eventType': 'RECENT', 'txnDate': '2026-01-10 18:00:00', 'created_at': '2025-12-01 09:00:00',
         'updated_at': '2026-01-10T12:30:00.000Z', 'orderId': 90000000001, 'amount': 1500,
         'billState': 'WILL_EXPIRE', 'allEventState': 'RECHARGE_SUCCESS',
         'recharge_number_for_display': 'XXXX XXXX XXXX 0001', 'created_desc': 'Synthetic due text',
         'product': {'brand': 'cc_Example Bank', 'category_id': 1},
         'bills': [{'amount': 1500, 'bill_date': '2026-01-01', 'due_date': '2026-01-20', 'min_due_amount': '75.0'}]},
        {'type': 'smsCard', 'eventType': 'SMS_CARD', 'created_at': '2026-01-02 10:00:00', 'amount': 299.5,
         'billState': 'NO_DUE', 'allEventState': 'SMS_CARD', 'recharge_number_for_display': '9000000001',
         'created_desc': 'Synthetic added text', 'product': {'brand': 'Example Telecom'}, 'bills': []},
        {'type': 'smsCard', 'created_at': '2026-01-03 11:00:00', 'amount': '42', 'bills': 'not a list',
         'product': 'not an object', 'recharge_number_for_display': '9000000002'},
        'not an object',
    ], 'version': 1, 'method': 'get', 'created': 1768000000000, 'userId': 'USYNTH01'}


def order():
    return {
        'id': 90000000001, 'status': 'Successful', 'payment_status': 'SUCCESS', 'grandtotal': 1500,
        'created_at': '2026-01-10T12:29:50.000Z',
        'items': [{'name': 'Synthetic bill payment', 'quantity': 1, 'price': 1000, 'status_text': 'Synthetic done'},
                  {'name': 'Synthetic second item', 'quantity': 2, 'price': 250, 'status_text': 'Synthetic done'}],
        'pay_modes': [{'amount': 1500, 'payment_mode': 'Example Mode', 'bank_transaction_id': '300000000001'}],
        'payments': [{'payment_method': 'UPI', 'bank_transaction_id': '300000000001'}],
    }


def tree():
    pass_db, pass_wal = None, None
    with tempfile.TemporaryDirectory() as folder:
        pass_db, pass_wal = passbook(pathlib.Path(folder))
    storage = 'app_webview/Default/Service Worker/CacheStorage/' + '0' * 40 + '/00000000-0000-4000-8000-000000000001'
    order_key = ('1/0/https://cart.paytm.com/v2/myOrders/90000000001/detail?playStore=true&locTime=1768047900'
                 '&lat=12.3456789&long=76.5432109&version=10.0.0')
    gzip_headers = [b'HTTP/1.1 200', b'content-type: application/json', b'content-encoding: gzip']
    return {
        'databases/passbook.db': pass_db,
        'databases/passbook.db-wal': pass_wal,
        f'{storage}/a000000000000001_0': entry('http://rcinternalcache.paytm.com/frequentOrders/v5', as_bytes(bills_list())),
        f'{storage}/a000000000000002_0': entry('http://rcinternalcache.paytm.com/otherList/v1', as_bytes({'data': [{}]})),
        f'{storage}/a000000000000003_0': b'not a cache entry',
        'cache/cronet-cache/disk_cache/b000000000000001_0': entry(
            order_key, gzip.compress(as_bytes(order()), mtime=0), response_info(1768048000, gzip_headers)),
        'cache/cronet-cache/disk_cache/b000000000000002_0': entry(
            '1/0/https://digitalapiproxy.paytm.com/localisation/v1/getMessages?lang=en',
            as_bytes({'hasnext': False}), response_info(1768048000, [b'HTTP/1.1 200'])),
    }


def write(target):
    files = tree()
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(files):
            archive.writestr(zipfile.ZipInfo(f'{ROOT}/{name}', MEMBER_TIME), files[name])


if __name__ == '__main__':
    if len(sys.argv) != 2 or not sys.argv[1].endswith('.zip'):
        sys.exit(__doc__)
    write(sys.argv[1])
