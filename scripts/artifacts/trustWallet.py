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
        "last_update_date": "2026-12-17",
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
                 "value is not empty or zero (0, 0.0, 000 and the like), by column name, scaled the same way, except "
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
                 "Trust Wallet's Android code is not published, so these meanings come from the table "
                 "and column names and from the values on real extractions, not from the app's code: "
                 "that updatedAt is when the row was updated, that last_balance_increasing_date is when "
                 "the balance last went up, that AssetInfo.type is the asset's type, and that the wallet id "
                 "columns name the wallet. The extractions cannot be shared; the artifact was run on two of them, each row compared with an "
                 "independent query of the database; the committed test data is a synthetic "
                 "database built with the same table and column names. On those two extractions "
                 "Android User held 0 on every row (only data/data held the app's folder), Other "
                 "Balances was empty on every row, Last Balance Increase was empty on every row "
                 "of one of them and on all but one row of the other, and Wallet ID held a single "
                 "id on every row of each. updatedAt held 13-digit integers and AssetInfo.decimals "
                 "integers there.\n"
                 "A database with a pending rollback journal is read from a temporary copy where SQLite rolls "
                 "the journal back (scripts/sqlite_journal.py), so its rows show the database with the journal's "
                 "pages restored. That is the state before the unfinished write when the journal belongs to the "
                 "database's last write, which the integrity check does not establish. The rolled-back copy is "
                 "used only if it passes SQLite's integrity check. Otherwise, and when the journal names a "
                 "super-journal (never played back), the file as found is used if it passes, with the journal "
                 "ignored; a file read this way can hold part of an unfinished write. Rows read either way are not "
                 "marked in the report: the run log says which state was read, and a journal that was rolled back "
                 "is listed among the source files. A database for which neither passes is not read, and the run "
                 "log says so. This path was tested only on databases built for the tests.\n"
                 "No key, seed, recovery phrase or password is read: the "
                 "columns selected hold addresses, balances, asset metadata and wallet ids only. The -wal, -shm and -journal sidecars are in the paths "
                 "so they travel with the database.\n"
                 "isAddedManually (as stored) and isEnabled (as stored) are the AssetLocalStatus columns "
                 "of those names for the asset and the Wallet ID, blank where Wallet ID is or the asset has "
                 "no row. Their meaning is not established: the app's code is not published. On the tested "
                 "extractions isAddedManually held 0 and isEnabled held 1 on every row where they were "
                 "filled, and both were blank on the rest.\n"
                 "TrustSDK.db holds no transaction history: none of its tables has a transaction hash or a "
                 "per-transfer sender, recipient or amount. Its other tables, by their names and columns, "
                 "and why they are not read: AssetTicker, MarketInfo and MarketInfoLink hold prices and "
                 "market data per asset; AssetStatus, AssetMessage, AssetLocalMessage, AssetSecurityInfo, "
                 "AssetSecurityInfoItem and FeePriority hold per-asset availability flags, app messages, "
                 "security-scan results and fee levels the app fetches; HomepageCache and "
                 "EarnPortfolio.portfolio_json hold cached JSON for the home and earn screens (only "
                 "EarnPortfolio.wallet_id is read); StablecoinBalanceChange.last_available_balance repeats a "
                 "balance AssetAccount already gives; PriceAlert, StablecoinPopupStatus, SwapSelectedPair, "
                 "PerpetualFavoriteSymbol, PerpetualOrderedSymbol and PerpetualUserLeverage are app settings; "
                 "LaunchpoolCampaign, LaunchpoolReward, LaunchpoolRewardItem, LaunchpoolRewardProof, "
                 "TokenLockerPosition, PerpetualAssetIcon, PerpetualBracketRisk and PerpetualExchangeSymbol "
                 "hold campaign, reward, locked-token and perpetual-futures data; android_metadata holds the "
                 "locale. Of these, PriceAlert, the Launchpool, Perpetual, FeePriority, HomepageCache, "
                 "SwapSelectedPair, StablecoinPopupStatus, TokenLockerPosition, AssetSecurityInfo, "
                 "AssetSecurityInfoItem, AssetLocalMessage and MarketInfoLink tables were empty on the "
                 "tested extractions.\n"
                 "The app's other stores are not read either: PriceAlertsDB.db (assets with price alerts), "
                 "RKStorage (key-value state of the app's React Native screens), shared_prefs and the files "
                 "folder (settings and caches), which are outside the question this artifact answers (which "
                 "address the app held for which asset), and WalletConnectAndroidCore.db and "
                 "WalletConnectV2.db, which did not carry a plain SQLite header on the tested extractions "
                 "and so could not be read as SQLite.",
        "paths": ('*/com.wallet.crypto.trustapp/databases/TrustSDK.db*',),
        "output_types": "standard",
        "artifact_icon": "dollar-sign",
        "sample_data": {
            "galaxys10_a10": "Android 10 | 0 rows (no file matched)",
            "cookbook_a11": "Android 11 | 0 rows (no file matched)",
            "pixel3_a11": "Android 11 | 0 rows (no file matched)",
            "pixel3_a12": "Android 12 | 0 rows (no file matched)",
            "hickman_a13": "Android 13 | 0 rows (no file matched)",
            "russell_pixel6a_a13": "Android 13 | 0 rows (no file matched)",
            "sharon_a13": "Android 13 | 0 rows (no file matched)",
            "userb2_a13": "Android 13 | 0 rows (no file matched)",
            "russell_a14": "Android 14 | 0 rows (no file matched)",
            "sharon_a14": "Android 14 | 0 rows (no file matched)",
            "samsunga53_a14": "Android 14 | 0 rows (no file matched)",
            "pixel7a_a14": "Android 14 | 0 rows (no file matched)",
            "anne_a15": "Android 15 | 0 rows (no file matched)",
            "kevin_pocox7_a15": "Android 15 | 0 rows (no file matched)",
            "df020_mavic_pro_android": "0 rows (no file matched)",
        },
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


def _is_zero_balance(value):
    """True for an empty balance and for zero in any stored form: 0, 0.0, '000', '0.00'."""
    if value is None or isinstance(value, bool):
        return value is None
    if isinstance(value, (int, float)):
        return value == 0
    text = str(value).strip()
    if not text:
        return True
    try:
        return decimal.Decimal(text) == 0
    except decimal.InvalidOperation:
        return False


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
    statuses = {}
    if wallet_id and {'assetID', 'walletID', 'isAddedManually', 'isEnabled'} <= _columns(db, 'AssetLocalStatus'):
        statuses = {row[0]: row[1:] for row in db.execute(
            'SELECT assetID, isAddedManually, isEnabled FROM AssetLocalStatus WHERE walletID = ?', (wallet_id,))}
    return accounts, info, wallet_id, increases, statuses


def _error_detail(exc):
    """The error's type and, for an OSError, its strerror only: str() would carry the file's path."""
    if isinstance(exc, OSError):
        return f'{type(exc).__name__}: {exc.strerror or "no detail"}'
    return f'{type(exc).__name__}: {exc}'


def _rows(read, user):
    accounts, info, wallet_id, increases, statuses = read
    rows = []
    for account in accounts:
        asset = account['assetID']
        name, symbol, decimals, kind = info.get(asset, (None, None, None, None))
        others = []
        for column in _OTHER_BALANCES + _RESOURCES:
            value = account.get(column)
            if _is_zero_balance(value):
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
            '' if kind is None else str(kind),
            scaled(available, decimals),
            '' if available is None else str(available),
            '; '.join(others),
            asset or '',
            wallet_id,
            non_ascii(name, symbol),
            *('' if value is None else str(value) for value in statuses.get(asset, (None, None))),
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
            read, journal = read_sqlite_with_rollback(path, _read_store, label)
        except (sqlite3.DatabaseError, OSError) as exc:
            logfunc(f'{label} not read: {_error_detail(exc)}')
            continue
        if read is None:
            logfunc(f'{label} could not be opened as a SQLite database; not read')
            continue
        sources.append(path)
        if journal:
            sources.append(journal)
        if not read:
            logfunc(f'{label} has no AssetAccount table with assetID and accountAddress; no rows')
            continue
        file_rows.append((path, _rows(read, user)))

    data_list = union_view_rows(context, file_rows)
    data_headers = (
        ('Updated', 'datetime'), ('Last Balance Increase', 'datetime'), 'Android User', 'Address',
        'Asset Name', 'Symbol', 'Asset Type', 'Available Balance', 'Available Balance (smallest unit)',
        'Other Balances', 'Asset ID', 'Wallet ID', 'Non-ASCII Characters in Name or Symbol',
        'isAddedManually (as stored)', 'isEnabled (as stored)',
    )
    return data_headers, data_list, '\n'.join(sources)
