"""Builds a synthetic Trust Wallet (com.wallet.crypto.trustapp) TrustSDK.db.

Every value is invented: the addresses are patterned placeholders, not keys or addresses
taken from a device or a blockchain. The tables and columns are the ones
scripts/artifacts/trustWallet.py reads, with no column types or keys, so data built here
proves the parser handles these names and says nothing about the full schema an installed
app writes. No table holds a key, seed or password.

test_trust_wallet.py builds its cases with build_database. Run as a script, this module writes
the zip used for the committed test case (make_test_data.py trustWallet --case 1 --input <zip>):

    python admin/test/scripts/trust_wallet_fixture.py <output zip>
"""
import os
import sqlite3
import sys
import tempfile
import zipfile

PACKAGE = 'com.wallet.crypto.trustapp'
DATABASE = f'data/data/{PACKAGE}/databases/TrustSDK.db'

#: 2026-01-01T00:00:00Z and later, in epoch milliseconds.
T0 = 1767225600000

EVM = '0x1111111111111111111111111111111111111111'
TRON = 'T' + 'SYNTHETIC' * 3 + 'ADDRESS6'
BITCOIN = 'bc1qsyntheticaddressxxxxxxxxxxxxxxxxxxxxxx'
TOKEN = 'c60_t0x2222222222222222222222222222222222222222'
LOOKALIKE = 'USDС'  # the last letter is CYRILLIC CAPITAL LETTER ES

ASSET_INFO = (
    ('c60', 'Ethereum', 'ETH', 18, 'coin'),
    (TOKEN, LOOKALIKE, LOOKALIKE, 6, 'ERC20'),
    ('c195', 'Tron', 'TRX', 6, 'coin'),
    ('c0', 'Bitcoin', 'BTC', 8, 'coin'),
)

#: (assetID, accountAddress, availableBalance, updatedAt, frozenBalance, stakedBalance,
#:  energyBalance, bandwidthBalance)
ASSET_ACCOUNT = (
    ('c60', EVM, '2500000000000000000', T0 + 1000, None, '0', None, None),
    (TOKEN, EVM, '115792089237316195423570985008687907853269984665640564039457584007913129639935',
     T0 + 2000, None, None, None, None),
    ('c195', TRON, '12000000', T0 + 3000, '5000000', None, '420', '600'),
    ('c0', BITCOIN, '0', T0 + 4000, None, None, None, None),
    ('c501', 'SYNTHETICSOLANAADDRESS', '1000', 0, None, None, None, None),
)

ACCOUNT_COLUMNS = ('assetID', 'accountAddress', 'availableBalance', 'updatedAt', 'frozenBalance',
                   'stakedBalance', 'energyBalance', 'bandwidthBalance')

WALLET = 'synthetic-wallet-0001'


def _table(con, name, columns, rows):
    con.execute(f'CREATE TABLE "{name}" ({", ".join(columns)})')
    marks = ', '.join('?' * len(columns))
    con.executemany(f'INSERT INTO "{name}" ({", ".join(columns)}) VALUES ({marks})', rows)


def build_database(path, accounts=ASSET_ACCOUNT, wallets=(WALLET,), extra_accounts=()):
    """Write a TrustSDK.db at path. extra_accounts are appended to AssetAccount."""
    con = sqlite3.connect(path)
    con.execute('PRAGMA journal_mode=DELETE')
    _table(con, 'AssetInfo', ('assetID', 'name', 'symbol', 'decimals', 'type'), ASSET_INFO)
    _table(con, 'AssetAccount', ACCOUNT_COLUMNS, list(accounts) + list(extra_accounts))
    _table(con, 'AssetLocalStatus', ('assetID', 'isAddedManually', 'isEnabled', 'updatedAt', 'walletID'),
           [('c60', 0, 1, T0, wallet) for wallet in wallets] + [(TOKEN, 1, 0, T0, wallet) for wallet in wallets[:1]])
    _table(con, 'StablecoinBalanceChange', ('asset_id', 'wallet_id', 'last_balance_increasing_date'),
           [(TOKEN, wallets[0] if wallets else None, T0 + 500), (TOKEN, wallets[0] if wallets else None, T0 + 900)])
    _table(con, 'EarnPortfolio', ('wallet_id',), [])
    con.commit()
    con.close()


def write_zip(target):
    with tempfile.TemporaryDirectory() as folder:
        database = os.path.join(folder, 'TrustSDK.db')
        build_database(database)
        with zipfile.ZipFile(target, 'x', zipfile.ZIP_DEFLATED) as archive:
            archive.write(database, DATABASE)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    write_zip(sys.argv[1])
