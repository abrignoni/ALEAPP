"""Builds a synthetic Exodus (exodusmovement.exodus) RKStorage.

Every value is invented: the addresses and transaction ids are patterned placeholders, not
addresses, keys or transactions taken from a device or a blockchain. The keys and JSON shapes
follow Exodus's published SDK (https://github.com/ExodusOSS/hydra at e550f650): storage
namespaces add "!<name>!" to a key, account states are written with @exodus/serialization and
transaction logs as Tx.toJSON() lists. No value holds a seed, key or password.

test_exodus_wallet.py builds its cases with build_database. Run as a script, this module
writes the zip used for the committed test cases
(make_test_data.py exodusWallet --case 1 --input <zip>):

    python admin/test/scripts/exodus_wallet_fixture.py <output zip>
"""
import hashlib
import json
import os
import sqlite3
import sys
import tempfile
import zipfile

PACKAGE = 'exodusmovement.exodus'
DATABASE = f'data/data/{PACKAGE}/databases/RKStorage'

ACCOUNT = 'exodus_0'
SOL = 'SYNTHETICSOLANAADDRESS' + 'x' * 22
EVM = '0x' + '1' * 40
EVM_OTHER = '0x' + '2' * 40
TOKEN_CONTRACT = '0x' + '3' * 40
BTC = 'bc1qsyntheticbitcoinaddress' + 'q' * 15
BTC_CHANGE = 'bc1qsyntheticbitcoinchange' + 'c' * 16
BTC_OTHER = 'bc1qsyntheticbitcoinpayee' + 'p' * 17
BTC_OTHER_2 = 'bc1qsyntheticbitcoinpayee' + 'r' * 17
ALGO = 'SYNTHETICALGORANDADDRESS' + 'A' * 34
BASE = 'SYNTHETICBASEADDRESS'
MULTISIG = 'bc1qsyntheticmultisig' + 'm' * 21

ETH_UNITS = {'wei': 0, 'Kwei': 3, 'Mwei': 6, 'Gwei': 9, 'ETH': 18}
SOL_UNITS = {'Lamports': 0, 'SOL': 9}
BTC_UNITS = {'satoshis': 0, 'bits': 2, 'BTC': 8}
USDC_UNITS = {'base': 0, 'USDC': 6}


def txid(n):
    return f'{n:064x}'


def numberunit(value, units):
    return {'t': 'numberunit', 'v': {'v': value, 'u': units}}


ADDRESS_CACHE = {
    "m/44'/501'/0'/0/0": {'synced': True, 'address': SOL},
    "m/44'/60'/0'/0/0": {'synced': True, 'address': EVM},
    "m/84'/0'/0'/0/0": {'synced': False, 'address': BTC},
    "basemainnet/m/44'/60'/0'/0/0": {'synced': True, 'address': BASE},
    "bitcoin/m/48'/0'/0'/2'/0/0/multisig/2": {'synced': True, 'address': MULTISIG},
    "m/44'/283'/0'/0/0": {'address': ALGO},
    "m/44'/2'/0'/0/0": {'synced': True},  # no address: skipped
}

STATES = {
    'solana': {'t': 'object', 'v': {
        '_version': 1, 'cursor': 'opaque',
        'balance': numberunit('1250000000 Lamports', SOL_UNITS),
        'rentExemptAmount': numberunit('0 Lamports', SOL_UNITS),
        'tokenBalances': {'t': 'object', 'v': {
            'usdcoin_solana': numberunit('2500000 base', USDC_UNITS),
            'emptytoken_solana': numberunit('0 base', USDC_UNITS),
        }},
    }},
    'ethereum': {'t': 'object', 'v': {
        '_version': 1, 'nonce': 3,
        'balance': numberunit('1 wei', ETH_UNITS),
        'tokenBalances': {'t': 'object', 'v': {}},
    }},
    'bitcoin': {'t': 'object', 'v': {
        '_version': 1,
        'utxos': {'t': 'utxocollection', 'v': {
            'v': {
                BTC: {'address': BTC, 'path': 'm/0/0', 'utxos': [
                    {'txId': txid(1), 'vout': 0, 'value': '0.0005 BTC', 'confirmations': 6},
                    {'txId': txid(2), 'vout': 1, 'value': '0.00000001 BTC', 'confirmations': 1},
                ]},
                BTC_CHANGE: {'address': BTC_CHANGE, 'path': 'm/1/0', 'utxos': [
                    {'txId': txid(3), 'vout': 0, 'value': '1.25 BTC', 'confirmations': 2},
                ]},
            },
            'u': BTC_UNITS,
        }},
        'reservedUtxos': {'t': 'utxocollection', 'v': {'v': {}, 'u': BTC_UNITS}},
    }},
    'odd': {'t': 'object', 'v': {'balance': numberunit('12 parsecs', SOL_UNITS)}},
}


def make_tx(n, date, coin, amount, **fields):
    units = {'bitcoin': BTC_UNITS, 'ethereum': ETH_UNITS, 'usdcoin_ethereum': USDC_UNITS}
    tx = {'version': 1, 'currencies': {coin: units[coin]}, 'txId': txid(n), 'date': date,
          'confirmations': 1, 'coinAmount': amount, 'coinName': coin}
    tx.update(fields)
    return tx


TXS = {
    'bitcoin': [
        make_tx(10, '2026-01-02T03:04:05.000Z', 'bitcoin', '-0.1 BTC', feeAmount='0.0001 BTC', feeCoinName='bitcoin',
            data={'sent': [{'address': BTC_OTHER, 'amount': '0.06 BTC'},
                           {'address': BTC_OTHER_2, 'amount': '0.04 BTC'}], 'feePerKB': 1000},
            addresses=[{'address': BTC, 'meta': {'path': 'm/0/0'}}]),
        make_tx(11, '2026-01-03T00:00:00.000Z', 'bitcoin', '1.25 BTC', **{'from': [BTC_OTHER, BTC_OTHER, BTC_OTHER_2]},
            addresses=[{'address': BTC_CHANGE, 'meta': {'path': 'm/1/0'}}], confirmations=0),
    ],
    'ethereum': [
        make_tx(20, '2026-01-04T12:00:00.000Z', 'ethereum', '-0.5 ETH', to=EVM_OTHER, **{'from': [EVM]},
            feeAmount='0.000021 ETH', feeCoinName='ethereum'),
        make_tx(21, '2026-01-05T12:00:00.000Z', 'ethereum', '0 ETH', to=TOKEN_CONTRACT, **{'from': [EVM]},
            tokens=['usdcoin_ethereum'], feeAmount='0.00005 ETH', feeCoinName='ethereum'),
        make_tx(22, '2026-01-06T12:00:00.000Z', 'ethereum', '0.2 ETH', selfSend=True, **{'from': [EVM]}),
        make_tx(23, '2026-01-07T12:00:00.000Z', 'ethereum', '-0.3 ETH', to=EVM_OTHER, error='Reverted',
            confirmations=1),
        make_tx(24, '2026-01-08T12:00:00.000Z', 'ethereum', '-0.4 ETH', to=EVM_OTHER, dropped=True,
            confirmations=0),
        'not a transaction',
    ],
}

#: A transaction log kept in files/async-storage, as the adapter does for a large value.
OVERFLOW_TXS = [
    make_tx(30, '2026-02-01T00:00:00.000Z', 'usdcoin_ethereum', '-25 USDC', to=EVM_OTHER, **{'from': [EVM]},
        feeAmount='0.00005 ETH', feeCoinName='ethereum'),
]
OVERFLOW_TXS[0]['currencies']['ethereum'] = ETH_UNITS

WALLET_ACCOUNTS = {ACCOUNT: {'source': 'exodus', 'index': 0, 'label': 'Synthetic Portfolio', 'color': '#7b39ff'}}


def overflow_path(key):
    """files/async-storage/<namespaces>/<sha256(key)[:20]>, as Exodus's Android storage adapter names it."""
    head, _, leaf = key.rpartition('!')
    namespaces = [part for part in head.split('!') if part]
    return '/'.join(['files', 'async-storage'] + namespaces + [hashlib.sha256(leaf.encode()).hexdigest()[:20]])


OVERFLOW_KEY = f'!blockchain!!v1!!txs!{ACCOUNT}:usdcoin_ethereum'


def entries(address_cache=None, states=None, txs=None, wallet_accounts=None, account=ACCOUNT):
    """[(key, value JSON)] for one wallet account."""
    rows = [
        (f'!addressCache!!caches!{account}', json.dumps(ADDRESS_CACHE if address_cache is None else address_cache)),
        ('!addressCache!!mismatches!data', json.dumps({})),
        ('!walletAccounts!walletAccounts', json.dumps(WALLET_ACCOUNTS if wallet_accounts is None else wallet_accounts)),
        ('!analytics!anonymousId', json.dumps('synthetic-analytics-id')),
        ('!blockchain!!v1!!states!' + account + ':broken', '{not json'),
    ]
    for asset, state in (STATES if states is None else states).items():
        rows.append((f'!blockchain!!v1!!states!{account}:{asset}', json.dumps(state)))
    for asset, log in (TXS if txs is None else txs).items():
        rows.append((f'!blockchain!!v1!!txs!{account}:{asset}', json.dumps(log)))
    return rows


def build_database(path, rows=None, overflow=True):
    """Writes an RKStorage at path; with overflow, also the files/async-storage file beside its app folder."""
    rows = entries() if rows is None else rows
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE android_metadata (locale TEXT)')
    con.execute("INSERT INTO android_metadata VALUES ('en_US')")
    con.execute('CREATE TABLE catalystLocalStorage (key TEXT PRIMARY KEY, value TEXT NOT NULL)')
    con.executemany('INSERT INTO catalystLocalStorage VALUES (?, ?)', rows)
    if overflow:
        con.execute('INSERT INTO catalystLocalStorage VALUES (?, ?)', (OVERFLOW_KEY, json.dumps('~')))
    con.commit()
    con.close()
    if overflow:
        app_folder = os.path.dirname(os.path.dirname(path))
        target = os.path.join(app_folder, *overflow_path(OVERFLOW_KEY).split('/'))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, 'w', encoding='utf-8') as handle:
            json.dump(OVERFLOW_TXS, handle)
        return target
    return None


def main(output):
    with tempfile.TemporaryDirectory() as folder:
        database = os.path.join(folder, *DATABASE.split('/'))
        os.makedirs(os.path.dirname(database))
        overflow = build_database(database)
        with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.write(database, DATABASE)
            archive.write(overflow, os.path.relpath(overflow, folder).replace(os.sep, '/'))


if __name__ == '__main__':
    main(sys.argv[1])
