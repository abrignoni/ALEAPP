"""Trust Wallet (com.wallet.crypto.trustapp): the per-chain accounts in TrustSDK.db.

AssetAccount holds one row per asset and address: the address the wallet uses for
that asset and the balance the app last fetched for it, in the asset's smallest unit.
AssetInfo gives the asset's name, symbol and number of decimals, so the balance can
also be shown scaled the way the app shows it. The scaling is exact: a token balance
is a uint256 and has more digits than a float holds.

A token's name and symbol are reported as stored, and every non-ASCII character in
them is named in its own column, so a token whose name imitates a well-known one with
a letter from another script can be told apart from it.

AssetAccount does not say which wallet an address belongs to. Wallet ID is filled in
only when the tables that carry a wallet id hold exactly one between them.
"""

__artifacts_v2__ = {
    "trust_wallet_accounts": {
        "name": "Trust Wallet - Accounts",
        "description": "Addresses held for each asset in Trust Wallet's TrustSDK.db (AssetAccount), with "
                       "the asset's name, symbol and type from AssetInfo and the balance values "
                       "stored for each address",
        "author": "@prcharan592",
        "creation_date": "2026-12-16",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from the AssetAccount table of every Android user's databases/TrustSDK.db, "
                 "with AssetInfo for the asset's name, symbol, decimals and type, each read where "
                 "AssetInfo has that column. Android User is the "
                 "user whose app data folder holds the database (data/data is user 0, data/user/<n> "
                 "user n). A copy found under two storage paths is read once; where the copies "
                 "differ, the rows they share are reported once.\n"
                 "Balances are the values the app stored, not a query of the blockchain. Available "
                 "Balance (smallest unit) is availableBalance as stored. Available Balance is that "
                 "value divided by 10 to the power of AssetInfo.decimals; it is left unscaled when "
                 "the asset has no AssetInfo row or its decimals are not a whole number from 0 to 255 "
                 "(a fractional value such as 2.5 is not rounded), "
                 "and a value that is not an integer is shown as stored. Other Balances lists each "
                 "other balance column of the row (frozenBalance, stakedBalance and the like) whose "
                 "value is not empty or 0, by column name, scaled the same way, except "
                 "energyBalance, bandwidthBalance, energyLimitBalance and bandwidthLimitBalance, "
                 "which are shown as stored.\n"
                 "Updated is AssetAccount.updatedAt read as Unix epoch milliseconds. Last Balance "
                 "Increase is StablecoinBalanceChange.last_balance_increasing_date for the asset, "
                 "also epoch milliseconds, from that table's rows whose wallet_id is the Wallet ID "
                 "(the latest valid time where there is more than one; a value that is not one is "
                 "skipped), and is filled only where Wallet ID "
                 "is.\n"
                 "Wallet ID is filled only when AssetLocalStatus.walletID, "
                 "StablecoinBalanceChange.wallet_id and EarnPortfolio.wallet_id hold exactly one "
                 "distinct id between them; with none or more than one it is blank, because "
                 "AssetAccount does not link an address to a wallet.\n"
                 "Asset Type is AssetInfo.type as stored. Non-ASCII Characters in Name or Symbol names "
                 "each character above U+007F in the asset's name and symbol (code point and Unicode "
                 "name) and is blank when there are none.\n"
                 "The table and column meanings were mapped on real extractions that cannot be "
                 "shared, and the artifact was run on two of them, each row compared with an "
                 "independent query of the database; the committed test data is a synthetic "
                 "database built with the same table and column names. On those two extractions "
                 "Android User held 0 on every row (only data/data held the app's folder), Other "
                 "Balances was empty on every row, Last Balance Increase was empty on every row "
                 "of one of them and on all but one row of the other, and Wallet ID held a single "
                 "id on every row of each. updatedAt held 13-digit integers and AssetInfo.decimals "
                 "integers there. A database with a pending rollback journal is read through "
                 "scripts/sqlite_journal.py. The -wal, -shm and -journal sidecars are in the paths "
                 "so they travel with the database.\n"
                 "Not read here: the other tables of TrustSDK.db (AssetTicker, MarketInfo, "
                 "AssetStatus, AssetMessage and the rest), PriceAlertsDB.db, RKStorage, "
                 "shared_prefs and the files folder, which are outside the question this artifact "
                 "answers (which address the app held for which asset), and "
                 "WalletConnectAndroidCore.db and WalletConnectV2.db, which did not carry a plain "
                 "SQLite header on the tested extractions.",
        "paths": ('*/com.wallet.crypto.trustapp/databases/TrustSDK.db*',),
        "output_types": "standard",
        "artifact_icon": "dollar-sign",
    },
}

import decimal
import sqlite3
import unicodedata
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.sqlite_journal import read_sqlite_with_rollback

_UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

#: AssetAccount's balance columns other than availableBalance, in the asset's smallest unit.
_OTHER_BALANCES = (
    'frozenBalance', 'lockedBalance', 'rewardsBalance', 'stakedBalance', 'pendingBalance',
    'blockedBalance', 'claimableBalance', 'transferableBalance', 'inscribedBalance', 'dustBalance',
    'investedBalance', 'earnedBalance', 'reservedBalance',
)

#: TRON energy and bandwidth: counts of a network resource, never scaled by the asset's decimals.
_RESOURCES = ('energyBalance', 'bandwidthBalance', 'energyLimitBalance', 'bandwidthLimitBalance')

#: (table, column) pairs that carry a wallet id.
_WALLET_ID_COLUMNS = (
    ('AssetLocalStatus', 'walletID'),
    ('StablecoinBalanceChange', 'wallet_id'),
    ('EarnPortfolio', 'wallet_id'),
)


def ms_to_utc(value):
    """A UTC datetime from epoch milliseconds; '' for empty, 0, negative or out-of-range values."""
    try:
        milliseconds = int(value)
    except (TypeError, ValueError, OverflowError):  # OverflowError: an infinite REAL
        return ''
    if milliseconds <= 0:
        return ''
    try:
        return _UNIX_EPOCH + timedelta(milliseconds=milliseconds)
    except OverflowError:
        return ''


def scaled(raw, decimals):
    """A smallest-unit integer divided by 10**decimals, exactly: 2500000000000000000 at 18 is "2.5".

    A value that is not an integer is returned as stored, and an integer is returned
    unscaled when decimals is not an integer from 0 to 255.
    """
    text = '' if raw is None else str(raw).strip()
    if not text:
        return ''
    try:
        units = int(text)
    except ValueError:
        return text
    places = _places(decimals)
    if places is None:
        return str(units)
    with decimal.localcontext() as ctx:
        ctx.prec = len(str(abs(units))) + places + 2
        shown = format(decimal.Decimal(units).scaleb(-places), 'f')
    if '.' in shown:
        shown = shown.rstrip('0').rstrip('.')
    return shown


def _places(decimals):
    """decimals as an int from 0 to 255, or None: a fractional, non-finite or other value is not one.

    An integer stored as text or as a whole REAL is accepted; 2.5 is not cut down to 2.
    """
    if isinstance(decimals, bool):
        return None
    if isinstance(decimals, float):
        if not decimals.is_integer():
            return None
    elif not isinstance(decimals, int):
        if not isinstance(decimals, str) or not decimals.strip().lstrip('+-').isdigit():
            return None
    try:
        places = int(decimals)
    except (TypeError, ValueError, OverflowError):
        return None
    return places if 0 <= places <= 255 else None


def non_ascii(*texts):
    """Every character above U+007F in the texts, once each, as 'U+XXXX NAME'."""
    seen = []
    for text in texts:
        for char in str(text or ''):
            if ord(char) > 127 and char not in seen:
                seen.append(char)
    return '; '.join(f"U+{ord(char):04X} {unicodedata.name(char, 'UNNAMED')}" for char in seen)


def _is_unset(value):
    return value is None or str(value).strip() in ('', '0')


def _columns(db, table):
    return {row[1] for row in db.execute(f"PRAGMA table_info('{table}')")}


def _wallet_ids(db):
    ids = set()
    for table, column in _WALLET_ID_COLUMNS:
        if column in _columns(db, table):
            ids.update(row[0] for row in db.execute(f'SELECT DISTINCT "{column}" FROM "{table}"')
                       if not _is_unset(row[0]))
    return ids


def _read_store(db):
    """(AssetAccount rows as dicts, asset id -> AssetInfo values, wallet id, asset id -> latest increase time).

    () when the database has no AssetAccount table with assetID and accountAddress.
    """
    account_columns = _columns(db, 'AssetAccount')
    if not {'assetID', 'accountAddress'} <= account_columns:
        return ()
    info = {}
    info_columns = _columns(db, 'AssetInfo')
    if 'assetID' in info_columns:
        # Each optional column is read where it exists, so one missing column costs only itself.
        fields = ', '.join(f'"{column}"' if column in info_columns else 'NULL'
                           for column in ('name', 'symbol', 'decimals', 'type'))
        # A row with no assetID is left out: no account could be matched to it.
        info = {row[0]: row[1:] for row in db.execute(
            f'SELECT assetID, {fields} FROM AssetInfo WHERE assetID IS NOT NULL')}
    wallets = _wallet_ids(db)
    wallet_id = next(iter(wallets)) if len(wallets) == 1 else ''
    increases = {}
    increase_columns = {'asset_id', 'wallet_id', 'last_balance_increasing_date'}
    if wallet_id and increase_columns <= _columns(db, 'StablecoinBalanceChange'):
        # Only the rows of that wallet: a row with no wallet id, or another, is not attributed to it.
        # Each value is converted before the latest is kept, so a value that is not a valid time
        # (text, say) cannot win over a valid one the way it could in SQLite's MAX.
        for asset, stamp in db.execute(
                'SELECT asset_id, last_balance_increasing_date FROM StablecoinBalanceChange '
                'WHERE wallet_id = ? AND asset_id IS NOT NULL', (wallet_id,)):
            moment = ms_to_utc(stamp)
            if moment and (asset not in increases or moment > increases[asset]):
                increases[asset] = moment
    wanted = ('assetID', 'accountAddress', 'availableBalance', 'updatedAt') + _OTHER_BALANCES + _RESOURCES
    present = [column for column in wanted if column in account_columns]
    quoted = ', '.join(f'"{column}"' for column in present)
    accounts = [dict(zip(present, row)) for row in db.execute(
        f'SELECT {quoted} FROM AssetAccount ORDER BY assetID, accountAddress')]
    return accounts, info, wallet_id, increases


def _error_detail(exc):
    """The error's type and, for an OSError, its strerror only: str() would carry the file's path."""
    if isinstance(exc, OSError):
        return f'{type(exc).__name__}: {exc.strerror or "no detail"}'
    return f'{type(exc).__name__}: {exc}'


def _rows(read, user):
    accounts, info, wallet_id, increases = read
    rows = []
    for account in accounts:
        asset = account['assetID']
        name, symbol, decimals, kind = info.get(asset, (None, None, None, None))
        others = []
        for column in _OTHER_BALANCES + _RESOURCES:
            value = account.get(column)
            if _is_unset(value):
                continue
            shown = scaled(value, decimals) if column in _OTHER_BALANCES else str(value)
            others.append(f'{column}: {shown}')
        available = account.get('availableBalance')
        rows.append((
            ms_to_utc(account.get('updatedAt')),
            increases.get(asset, '') if wallet_id else '',
            user,
            account['accountAddress'] or '',
            name or '',
            symbol or '',
            kind or '',
            scaled(available, decimals),
            '' if available is None else str(available),
            '; '.join(others),
            asset or '',
            wallet_id,
            non_ascii(name, symbol),
        ))
    return rows


@artifact_processor
def trust_wallet_accounts(context):
    file_rows = []
    sources = []
    for path, user in user_files(context, 'TrustSDK.db', keep_differing_views=True):
        relative = context.get_relative_path(path)
        label = f'Trust Wallet: {relative}'
        try:
            read, _journal = read_sqlite_with_rollback(path, _read_store, label)
        except (sqlite3.DatabaseError, OSError) as exc:
            logfunc(f'{label} not read: {_error_detail(exc)}')
            continue
        if read is None:
            logfunc(f'{label} could not be opened as a SQLite database; not read')
            continue
        sources.append(path)
        if not read:
            logfunc(f'{label} has no AssetAccount table with assetID and accountAddress; no rows')
            continue
        file_rows.append((path, _rows(read, user)))

    data_list = union_view_rows(context, file_rows)
    data_headers = (
        ('Updated', 'datetime'), ('Last Balance Increase', 'datetime'), 'Android User', 'Address',
        'Asset Name', 'Symbol', 'Asset Type', 'Available Balance', 'Available Balance (smallest unit)',
        'Other Balances', 'Asset ID', 'Wallet ID', 'Non-ASCII Characters in Name or Symbol',
    )
    return data_headers, data_list, '\n'.join(sources)
