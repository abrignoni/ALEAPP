"""Builds synthetic Tonkeeper (com.ton_keeper) account, backup and dapps databases.

Every value is invented: the public keys are patterned placeholders (all 0x00, all 0x11,
all 0xab), not keys from a device. The table layouts are the ones Tonkeeper's published
Android code creates (github.com/tonkeeper/android, commit 67154ca2): account.wallet,
backup.backup, dapps in both its earlier layout (connect.client_id, network) and its
version 4 layout (connect.id, mode, provider, wallet_id, key_pair), and events.db (spam rows
holding TonAPI AccountEvent JSON, and an events row holding a Parcel). The version 4 key_pair
and the events body hold sentinels, which no output may contain.

The expected addresses in KNOWN_ADDRESSES were computed with @ton/ton's WalletContractV5R1
and @ton/core's Address.toString, an implementation independent of the parser.

test_tonkeeper.py builds its cases with these functions. Run as a script, this module writes
the zip used for the committed test case (make_test_data.py tonkeeper --case 1 --input <zip>):

    python admin/test/scripts/tonkeeper_fixture.py <output zip>
"""
import json
import os
import sqlite3
import struct
import sys
import tempfile
import zipfile

PACKAGE = 'com.ton_keeper'
USER_0 = f'data/data/{PACKAGE}/databases'

#: 2026-01-01T00:00:00Z.
T0_SECONDS = 1767225600
T0_MS = T0_SECONDS * 1000

KEY_ZERO = bytes(32)
KEY_ONES = b'\x11' * 32
KEY_AB = b'\xab' * 32

#: (public key, network global id) -> (raw address, non-bounceable friendly address), from @ton/ton.
KNOWN_ADDRESSES = {
    (KEY_ZERO, -239): ('0:e0e92fabe2b74d53e3eebe0486bf54887f212d3f79b884593347b834b776b20a',
                       'UQDg6S-r4rdNU-PuvgSGv1SIfyEtP3m4hFkzR7g0t3ayCnIt'),
    (KEY_ZERO, -3): ('0:14ef085f656fc7d65c935eb74d947eb71eb1f021b189d39119ce9de29279444f',
                     '0QAU7whfZW_H1lyTXrdNlH63HrHwIbGJ05EZzp3iknlET-kr'),
    (KEY_ONES, -239): ('0:5889937f42c25258cb60d6098f23b968fb167f66f12a2e7678296a9e9512e9aa',
                       'UQBYiZN_QsJSWMtg1gmPI7lo-xZ_ZvEqLnZ4KWqelRLpquju'),
    (KEY_ONES, -3): ('0:4fcb0f0fa9355375fa5bd244f842950fc5f8276619b3b53bdd80200887d56c62',
                     '0QBPyw8PqTVTdfpb0kT4QpUPxfgnZhmztTvdgCAIh9VsYvq6'),
    (KEY_AB, -239): ('0:416e495f1d7430b229571ca886a8b6c4fbe596e6314527827609bd6072230693',
                     'UQBBbklfHXQwsilXHKiGqLbE--WW5jFFJ4J2Cb1gciMGk8zF'),
}

KEY_PAIR_SENTINEL = b'SYNTHETIC-KEY-PAIR-MUST-NOT-BE-REPORTED'


def parcel_label(name, emoji='', color=-16777216):
    """A marshalled Wallet.Label as Parcel writes it: two strings and an int."""
    def string16(text):
        units = text.encode('utf-16-le')
        body = struct.pack('<i', len(units) // 2) + units + b'\x00\x00'
        return body + b'\x00' * (-len(body) % 4)
    return string16(name) + string16(emoji) + struct.pack('<i', color)


#: (id, public_key, type, version, label): type and version as WalletType.id and WalletVersion.id.
WALLETS = (
    ('wallet-default', KEY_ZERO, 0, '5', parcel_label('Main')),
    ('wallet-testnet', KEY_ONES, 2, '5', parcel_label('Test')),
    ('wallet-v4', KEY_AB, 0, '0', parcel_label('Old')),
    ('wallet-multichain', KEY_AB, 9, '5', parcel_label('Multi')),
    ('wallet-unknown', b'\x01' * 31, 42, '77', b'\x01'),
)

#: (date ms, wallet_id, source)
BACKUPS = (
    (T0_MS + 1000, 'wallet-default', 'LOCAL'),
    (T0_MS + 5000, 'wallet-default', 'LOCAL'),
    (T0_MS + 2000, 'wallet-testnet', 'LOCAL'),
)

DAPP_URL = 'https://dapp.example.invalid'


def _table(con, sql, name, rows):
    con.execute(sql)
    if rows:
        marks = ', '.join('?' * len(rows[0]))
        con.executemany(f'INSERT INTO {name} VALUES ({marks})', rows)


def build_account(path, wallets=WALLETS):
    con = sqlite3.connect(path)
    _table(con, 'CREATE TABLE wallet (id TEXT PRIMARY KEY,public_key BLOB,type INTEGER,version TEXT,label BLOB,'
                'ledger_device_id TEXT,ledger_account_index INTEGER,keystone_xfp TEXT,keystone_path TEXT,'
                'initialized INTEGER DEFAULT 0)',
           'wallet', [row + (None, None, None, None, 1) for row in wallets])
    con.commit()
    con.close()


def build_backup(path, backups=BACKUPS):
    con = sqlite3.connect(path)
    _table(con, 'CREATE TABLE backup (_id INTEGER PRIMARY KEY AUTOINCREMENT,date INTEGER, wallet_id TEXT,'
                'source TEXT NOT NULL)', 'backup',
           [(index + 1,) + row for index, row in enumerate(backups)])
    con.commit()
    con.close()


def build_dapps_v3(path):
    """The earlier layout: connect(client_id, account_id, network, type, app_url, timestamp)."""
    con = sqlite3.connect(path)
    _table(con, 'CREATE TABLE app (url TEXT PRIMARY KEY,name TEXT,icon_url TEXT)', 'app',
           [(DAPP_URL, 'Example dApp', None)])
    _table(con, 'CREATE TABLE connect (client_id TEXT PRIMARY KEY,account_id TEXT,network INTEGER,type INTEGER,'
                'app_url TEXT,timestamp INTEGER)', 'connect',
           [('aa' * 32, KNOWN_ADDRESSES[(KEY_ZERO, -239)][0], -239, 1, DAPP_URL, T0_SECONDS + 60),
            ('bb' * 32, KNOWN_ADDRESSES[(KEY_ONES, -3)][0], -3, 2, 'https://other.example.invalid',
             T0_SECONDS + 120)])
    _table(con, 'CREATE TABLE notifications (id INTEGER PRIMARY KEY AUTOINCREMENT,app_url TEXT,account_id TEXT,'
                'body TEXT)', 'notifications', [])
    con.commit()
    con.close()


def build_dapps_v4(path):
    """Database version 4: connect(id, provider, wallet_id, app_url, timestamp, account_id, mode, type, topic,
    source, key_pair)."""
    con = sqlite3.connect(path)
    _table(con, 'CREATE TABLE `app` (`url` TEXT NOT NULL, `name` TEXT, `icon_url` TEXT, PRIMARY KEY(`url`))',
           'app', [(DAPP_URL, 'Example dApp', None)])
    _table(con, "CREATE TABLE `connect` (`id` TEXT NOT NULL, `provider` TEXT NOT NULL DEFAULT 'ton_connect', "
                '`wallet_id` TEXT, `app_url` TEXT, `timestamp` INTEGER, `account_id` TEXT, `mode` INTEGER DEFAULT 1, '
                '`type` INTEGER, `topic` TEXT, `source` TEXT, `key_pair` BLOB, PRIMARY KEY(`id`))', 'connect',
           [('cc' * 32, 'ton_connect', 'wallet-default', DAPP_URL, T0_SECONDS + 180,
             KNOWN_ADDRESSES[(KEY_ZERO, -239)][0], -239, 1, None, 'SYNTHETIC-SOURCE', KEY_PAIR_SENTINEL),
            ('dd' * 32, 'wallet_connect', 'wallet-testnet', 'https://wc.example.invalid', T0_SECONDS + 240,
             None, 1, 2, 'synthetic-topic', 'SYNTHETIC-SOURCE', None)])
    con.commit()
    con.close()


def _account(address):
    return {'address': address, 'is_scam': False, 'is_wallet': True}


def _event(event_id, timestamp, is_scam, actions):
    return {'event_id': event_id, 'account': _account(KNOWN_ADDRESSES[(KEY_ZERO, -239)][0]), 'timestamp': timestamp,
            'actions': actions, 'is_scam': is_scam, 'lt': 1, 'in_progress': False, 'extra': 0, 'progress': 1.0}


SENDER = '0:' + '22' * 32
TON_SPAM = _event('ee' * 32, T0_SECONDS + 300, True, [{
    'type': 'TonTransfer', 'status': 'ok', 'base_transactions': [],
    'simple_preview': {'name': 'Ton Transfer', 'description': 'Received 0.000000001 TON', 'accounts': [],
                       'value': '0.000000001 TON'},
    'TonTransfer': {'sender': _account(SENDER), 'recipient': _account(KNOWN_ADDRESSES[(KEY_ZERO, -239)][0]),
                    'amount': 1, 'comment': 'synthetic comment'}}])
JETTON_MARKED = _event('ff' * 32, T0_SECONDS + 360, False, [{
    'type': 'JettonTransfer', 'status': 'failed', 'base_transactions': [],
    'simple_preview': {'name': 'Jetton Transfer', 'description': 'Sent 2.5 SYN', 'accounts': [], 'value': '2.5 SYN'},
    'JettonTransfer': {'senders_wallet': '0:' + '33' * 32, 'recipients_wallet': '0:' + '44' * 32,
                       'amount': '2500000000', 'jetton': {'address': '0:' + '55' * 32, 'name': 'Synthetic',
                                                          'symbol': 'SYN', 'decimals': 9, 'image': '',
                                                          'verification': 'none', 'score': 0},
                       'sender': _account(KNOWN_ADDRESSES[(KEY_ZERO, -239)][0]), 'recipient': _account(SENDER)}}])
NO_ACTIONS = _event('aa' * 31 + 'ab', T0_SECONDS + 420, True, [])
EVENTS_SENTINEL = b'SYNTHETIC-PARCEL-MUST-NOT-BE-REPORTED'


def build_events(path):
    """events.db as Tonkeeper's DatabaseSource creates it: spam (JSON bodies) and events (Parcel bodies)."""
    con = sqlite3.connect(path)
    raw = KNOWN_ADDRESSES[(KEY_ZERO, -239)][0]
    _table(con, "CREATE TABLE spam (event_id TEXT NOT NULL UNIQUE, account_id TEXT NOT NULL, testnet INTEGER NOT NULL, "
                "body BLOB,date INTEGER NOT NULL DEFAULT (strftime('%s', 'now')))", 'spam',
           [(event['event_id'], raw, 0, json.dumps(event), event['timestamp'])
            for event in (TON_SPAM, JETTON_MARKED, NO_ACTIONS)]
           + [('99' * 32, raw, 1, 'not json', T0_SECONDS)])
    _table(con, "CREATE TABLE events (event_id TEXT NOT NULL UNIQUE, account_key TEXT NOT NULL, body BLOB,"
                "date INTEGER NOT NULL DEFAULT (strftime('%s', 'now')))", 'events',
           [('88' * 32, 'synthetic-key', EVENTS_SENTINEL, T0_SECONDS)])
    con.commit()
    con.close()


def write_zip(target):
    with tempfile.TemporaryDirectory() as folder:
        for name, builder in (('account', build_account), ('backup', build_backup), ('dapps', build_dapps_v3),
                              ('events.db', build_events)):
            builder(os.path.join(folder, name))
        with zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED) as archive:
            for name in ('account', 'backup', 'dapps', 'events.db'):
                archive.write(os.path.join(folder, name), f'{USER_0}/{name}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    write_zip(sys.argv[1])
