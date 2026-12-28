"""Exodus (exodusmovement.exodus): wallet addresses, balances and transactions from RKStorage.

Exodus is a React Native app built on Exodus's own wallet SDK, published as the hydra
monorepo (https://github.com/ExodusOSS/hydra, read at commit e550f650). Its storage
adapter keeps every value as JSON in the key-value table catalystLocalStorage of
databases/RKStorage, and each storage namespace adds "!<name>!" to the key, so
namespace('blockchain').namespace('v1').namespace('txs') writes "!blockchain!!v1!!txs!<key>"
(adapters/storage-mobile/src/storage.ts, L43-L50). The keys read here:

* "!addressCache!!caches!<wallet account>": derivation path -> {"address", "synced"}
  (features/address-provider/address-cache.js L24 and module/address-cache/index.js L47).
  For assets on the SDK's legacy list the path is the bare derivation path; other assets
  prefix it with their name, and a multisig address adds "/multisig/<index>"
  (module/address-cache/utils.js L9-L88).
* "!blockchain!!v1!!states!<wallet account>:<asset>": the asset's account state, written with
  @exodus/serialization ({"t": "object", "v": {...}}), in which a "numberunit" is
  {"v": "<amount> <unit>", "u": {unit: power of ten}} and a "utxocollection" holds the unspent
  outputs (libraries/models/src/account-state/serialization.ts L12-L26).
* "!blockchain!!v1!!txs!<wallet account>:<asset>": the asset's transaction log, a list of
  Tx.toJSON() objects (features/blockchain-metadata/src/module/blockchain-metadata.ts L41,
  L118-L119, L373-L377; libraries/models/src/tx/index.ts L213-L240).
* "!walletAccounts!walletAccounts": each wallet account's label and source
  (features/wallet-accounts/src/index.ts L56; libraries/models/src/wallet-account/index.ts).

On Android a value whose JSON is larger than the adapter's threshold is written to
files/async-storage/<namespaces>/<first 20 hex digits of SHA-256 of the key> and the table
holds the placeholder "~" (adapters/storage-mobile/src/index.android.ts L9-L33,
helpers/with-filesystem-fallback.ts L75, L161, L213). Such values are read from that file
when the extraction holds it.
"""

__artifacts_v2__ = {
    "exodus_wallet_addresses": {
        "name": "Exodus - Wallet Addresses",
        "description": "Addresses the Exodus wallet derived for itself, from its address cache in "
                       "RKStorage: address, asset, derivation path and wallet account",
        "author": "@prcharan592",
        "creation_date": "2026-12-16",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from the \"!addressCache!!caches!<wallet account>\" keys of catalystLocalStorage "
                 "in every Android user's databases/RKStorage (key and value formats: Exodus's hydra "
                 "SDK, https://github.com/ExodusOSS/hydra at e550f650, "
                 "features/address-provider/module/address-cache/utils.js L9-L88). Asset is the asset "
                 "name the app put before the derivation path; it is blank for the assets on the SDK's "
                 "legacy list (bitcoin, ethereum, solana and others), whose cache key is the bare "
                 "derivation path. Coin Type is the second field of a BIP-44 style path (m/purpose'/coin "
                 "type'/...) and is not resolved to a network, because several of Exodus's EVM assets "
                 "share coin type 60. Multisig Index is the index the app adds after /multisig/. Synced "
                 "is the entry's synced flag: true for an entry the app received through its "
                 "address-cache sync channel, false for one it derived and had not received back "
                 "(module/address-cache/index.js L155-L160, L301-L305). Wallet Account is the account "
                 "name in the key (exodus_0 is source exodus, index 0: wallet-account/index.ts L222-L230); "
                 "its label and "
                 "source come from \"!walletAccounts!walletAccounts\". Android User is the user whose app "
                 "data folder holds the database. A copy found under two storage paths is read once; "
                 "where the copies differ, the rows they share are reported once.\n"
                 "The key formats were checked against Exodus's published SDK source and on two real "
                 "extractions that cannot be shared, each row compared with an independent read of the "
                 "database; the committed test data is synthetic. On those extractions Asset was blank "
                 "on most rows, Multisig Index was empty on every row, Synced was true on every row, "
                 "Wallet Account held exodus_0 on every row, "
                 "Wallet Account Label held Exodus (the default label the app gives the first account, "
                 "libraries/models/src/wallet-account/index.ts L74-L81) and Wallet Account Source held "
                 "exodus on every row, "
                 "and Android User held 0 on every row (only "
                 "data/data held the app's folder). A database with a pending rollback journal is read "
                 "through scripts/sqlite_journal.py. These artifacts read only the keys named in "
                 "their notes: no seed, private key or password is read. "
                 "A value the app's storage adapter kept in a files/async-storage file (the table then "
                 "holds \"~\", the adapter's default placeholder) is read from that file when the "
                 "extraction holds it (every copy; copies that differ are read as views of the database "
                 "and their shared rows reported once), and the log counts files absent, oversized and "
                 "unreadable apart; that path is "
                 "tested on synthetic data only, as the tested extractions held no such file. A key "
                 "that is not valid UTF-8 is not read, and the log counts it.",
        "paths": ('*/exodusmovement.exodus/databases/RKStorage*',
                  '*/exodusmovement.exodus/files/async-storage/*'),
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
            "df020_mavic_pro_android": "0 rows (no file matched)"
        },
    },
    "exodus_wallet_balances": {
        "name": "Exodus - Balances",
        "description": "Balances the Exodus wallet last stored for each asset in RKStorage: the amount "
                       "fields of the asset's account state, the total of its unspent outputs and its "
                       "token balances",
        "author": "@prcharan592",
        "creation_date": "2026-12-16",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from the \"!blockchain!!v1!!states!<wallet account>:<asset>\" keys of "
                 "catalystLocalStorage in every Android user's databases/RKStorage. Each value is an "
                 "account state written with Exodus's serializer (hydra at e550f650, "
                 "libraries/models/src/account-state/serialization.ts L12-L26). The fields differ by "
                 "asset and are reported by the name the app stored them under, not interpreted: one "
                 "row for each top-level amount (\"numberunit\": balance, spendableBalance, "
                 "rentExemptAmount and the like), one for each unspent output collection (utxos, "
                 "reservedUtxos), with Amount the sum of its outputs, and one for each token in "
                 "tokenBalances, with Field \"tokenBalances\" and the token in Token. Amounts of 0 are "
                 "reported too.\n"
                 "Amount is the stored value restated in the asset's display unit, the unit with the "
                 "highest power of ten (the last such unit where two share it: "
                 "libraries/currency/src/unit-type.ts L95-L101), computed exactly; Stored Value is "
                 "the value as the app wrote it. A value whose unit is not in its unit table is "
                 "reported in Stored Value only, and an unspent output collection whose address map, "
                 "address entry or output list is not in the SDK's form "
                 "(libraries/models/src/utxo-collection/index.ts L46) has Amount blank; an empty "
                 "collection is 0. These are the values the app last stored, not a "
                 "query of the blockchain.\n"
                 "Wallet Account, its label and source, and Android User are as in Exodus - Wallet "
                 "Addresses. A copy found under two storage paths is read once; where the copies "
                 "differ, the rows they share are reported once. The key formats were checked "
                 "against the SDK source and on two real extractions that cannot be shared, each row "
                 "compared with an independent read of the database; the committed test data is "
                 "synthetic. On those extractions Wallet Account held exodus_0 on every row, "
                 "Wallet Account Label held Exodus and Wallet Account Source held exodus on every row, "
                 "and Android User held 0 on every row. These artifacts read only the keys named in "
                 "their notes: no seed, private key or password is read.\n"
                 "A value the app's storage adapter kept in a files/async-storage file (the table then "
                 "holds \"~\", the adapter's default placeholder) is read from that file when the "
                 "extraction holds it (every copy; copies that differ are read as views of the database "
                 "and their shared rows reported once), and the log counts files absent, oversized and "
                 "unreadable apart; that path is "
                 "tested on synthetic data only, as the tested extractions held no such file. A key "
                 "that is not valid UTF-8 is not read, and the log counts it.",
        "paths": ('*/exodusmovement.exodus/databases/RKStorage*',
                  '*/exodusmovement.exodus/files/async-storage/*'),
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
            "df020_mavic_pro_android": "0 rows (no file matched)"
        },
    },
    "exodus_wallet_transactions": {
        "name": "Exodus - Transactions",
        "description": "The Exodus wallet's transaction log for each asset: date, sent or received, "
                       "amount, fee, from and to addresses, status and transaction id",
        "author": "@prcharan592",
        "creation_date": "2026-12-16",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from the \"!blockchain!!v1!!txs!<wallet account>:<asset>\" keys of "
                 "catalystLocalStorage in every Android user's databases/RKStorage; each value is a "
                 "list of Tx.toJSON() objects (Exodus's hydra SDK at e550f650, "
                 "libraries/models/src/tx/index.ts L213-L240). Date is the transaction's date field "
                 "(ISO 8601, UTC). Type is Sent when the app's own test for a sent transaction holds "
                 "(a negative amount, a to address or the selfSend flag, tx/index.ts L280-L282) and "
                 "Received otherwise. Amount and Fee are coinAmount and feeAmount as stored, in the "
                 "unit named beside them, the asset's display unit; a sent amount keeps its minus "
                 "sign. Asset is coinName and Fee Asset feeCoinName; Chain is the asset in the key.\n"
                 "From Addresses and To Addresses are built the way Exodus's own transaction export "
                 "builds them (features/export-transactions/module/utils.js L21-L47): From is the from "
                 "list, To is the to address and every address in data.sent, each once, joined with "
                 "\" | \". Own Addresses lists the wallet's addresses the app recorded for the "
                 "transaction (addresses). Status follows the app's getters (tx/index.ts L268-L278): "
                 "Failed when error is set, Dropped when dropped is set, Pending when confirmations is "
                 "0 or less, Confirmed otherwise. Error is the stored error text. Tokens lists the "
                 "tokens field. A list entry with neither a txId nor a coinAmount is not reported, "
                 "and the log counts it.\n"
                 "Wallet Account, its label and source, and Android User are as in Exodus - Wallet "
                 "Addresses. A copy found under two storage paths is read once; where the copies "
                 "differ, the rows they share are reported once. The key formats were checked "
                 "against the SDK source and on two real extractions that cannot be shared, each row "
                 "compared with an independent read of the database; the committed test data is "
                 "synthetic. On those extractions Chain and Asset were identical on every row, Self "
                 "Send was empty on every row, Error was empty on every row, Wallet Account held "
                 "exodus_0 on every row, "
                 "Wallet Account Label held Exodus and Wallet Account Source held exodus on every row, "
                 "and Android User held 0 on every row; on one of them Status held Confirmed and "
                 "Confirmations held 1 on every row.\n"
                 "A value the app's storage adapter kept in a files/async-storage file (the table then "
                 "holds \"~\", the adapter's default placeholder) is read from that file when the "
                 "extraction holds it (every copy; copies that differ are read as views of the database "
                 "and their shared rows reported once), and the log counts files absent, oversized and "
                 "unreadable apart; that path is "
                 "tested on synthetic data only, as the tested extractions held no such file. A key "
                 "that is not valid UTF-8 is not read, and the log counts it.\n"
                 "These artifacts read only the keys named above: no seed, private key or password is read.\n"
                 "Not read, and why: the other keys of RKStorage (exchange orders, NFTs, market history, "
                 "fiat rates, analytics, the !wallet!seedMetadata key, the address cache's mismatches and "
                 "the app's settings) fall outside the question these artifacts answer, which addresses, "
                 "balances and transactions the wallet held. The other stores in the app's folder lie "
                 "outside the storage the wallet SDK's Android adapter writes, RKStorage and "
                 "files/async-storage (adapters/storage-mobile/src/index.android.ts): "
                 "google_app_measurement_local.db and com.google.android.datatransport.events in "
                 "databases and the Firebase installation file in files, named for Google's analytics "
                 "and Firebase libraries; shared_prefs, whose files are named for Firebase, Google "
                 "services, WebView and React Native; files/datastore; files/icons, SVG images named by "
                 "asset; cache and no_backup, named for WebView, crash reports and Google services; and "
                 "app_webview, the in-app WebView's profile, whose History file ALEAPP's Chrome "
                 "artifacts read.",
        "paths": ('*/exodusmovement.exodus/databases/RKStorage*',
                  '*/exodusmovement.exodus/files/async-storage/*'),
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
            "df020_mavic_pro_android": "0 rows (no file matched)"
        },
    },
}

import decimal
import functools
import hashlib
import json
import os
import re
import sqlite3
from datetime import datetime, timezone

from scripts.artifacts.storagePathViews import canonical_path, union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.sqlite_journal import read_sqlite_with_rollback

ADDRESS_CACHE = '!addressCache!!caches!'
STATES = '!blockchain!!v1!!states!'
TXS = '!blockchain!!v1!!txs!'
WALLET_ACCOUNTS = '!walletAccounts!walletAccounts'

#: The JSON the Android storage adapter writes in the table for a value kept in a file.
_PLACEHOLDER = '"~"'
#: Larger than any file the adapter writes (its threshold is 1.9 MiB), so a stray huge file is not loaded.
_MAX_FILE_BYTES = 256 * 1024 * 1024

ABSENT, OVERSIZED, UNREADABLE = 'absent', 'oversized', 'unreadable'
_FAILURES = {
    ABSENT: 'are in files the extraction does not hold',
    OVERSIZED: f'are in files larger than {_MAX_FILE_BYTES // (1024 * 1024)} MiB',
    UNREADABLE: 'are in files that could not be read',
}

#: The largest power of ten an amount or a unit shift may have and still be restated.
_MAX_DIGITS = 1000

_NAMESPACED = re.compile(r'^((?:![^!]+!)+)(.*)$', re.DOTALL)
_PATH = re.compile(r"^(?:(?P<asset>[^/]+)/)?(?P<path>m/[^/]+(?:/[^/]+)*?)(?:/multisig/(?P<multisig>\d+))?$")
_COIN = re.compile(r"^m/[^/]+/(\d+)'?(?:/|$)")


def _error_detail(exc):
    """The error's type and, for an OSError, its strerror only: str() would carry the file's path."""
    if isinstance(exc, OSError):
        return f'{type(exc).__name__}: {exc.strerror or "no detail"}'
    return f'{type(exc).__name__}: {exc}'


def _text(value):
    """(str, True when invalid UTF-8 was replaced) for a TEXT or BLOB value fetched as bytes."""
    if isinstance(value, bytes):
        try:
            return value.decode('utf-8'), False
        except UnicodeDecodeError:
            return value.decode('utf-8', errors='replace'), True
    return ('' if value is None else str(value)), False


def _read_values(db, prefix):
    """({key: value text}, values with invalid UTF-8, keys with invalid UTF-8) for one artifact.

    Only the wallet account list and the keys under prefix are fetched: SQLite compares the
    key's bytes, so no other value leaves the database. A key that is not valid UTF-8 is left
    out and counted, because two damaged keys can decode to the same text. () when the
    database has no catalystLocalStorage table with key and value columns.
    """
    tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    if 'catalystLocalStorage' not in tables:
        return ()
    columns = {row[1] for row in db.execute("PRAGMA table_info('catalystLocalStorage')")}
    if not {'key', 'value'} <= columns:
        return ()
    db.text_factory = bytes
    wanted = prefix.encode('utf-8')
    values = {}
    replaced = damaged = 0
    rows = db.execute('SELECT key, value FROM catalystLocalStorage '
                      'WHERE CAST(key AS BLOB) = ? OR substr(CAST(key AS BLOB), 1, ?) = ?',
                      (WALLET_ACCOUNTS.encode('utf-8'), len(wanted), wanted))
    for raw_key, raw_value in rows:
        key, bad_key = _text(raw_key)
        if bad_key:
            damaged += 1
            continue
        value, bad = _text(raw_value)
        replaced += bad
        values[key] = value
    return values, replaced, damaged


def overflow_name(key):
    """The relative path files/async-storage/... the Android adapter uses for a key's value."""
    match = _NAMESPACED.match(key)
    if not match:
        return None
    namespaces = [part for part in match.group(1).split('!') if part]
    digest = hashlib.sha256(match.group(2).encode('utf-8')).hexdigest()[:20]
    return '/'.join(['files', 'async-storage'] + namespaces + [digest])


def _overflow_index(context):
    """{canonical storage key of an async-storage file: [paths]} over every file the seeker found."""
    index = {}
    for found in context.get_files_found():
        found = str(found)
        relative = str(context.get_relative_path(found)).replace('\\', '/')
        if '/files/async-storage/' in relative:
            index.setdefault(canonical_path(relative)[0], []).append(found)
    return index


def _app_folder(relative):
    """The evidence relative path of the app folder above databases/RKStorage."""
    relative = str(relative).replace('\\', '/')
    return relative.rsplit('/databases/', 1)[0]


def _overflow_values(context, index, path, key):
    """([(value text, file path, invalid UTF-8 replaced)], failure) for a key kept in a file.

    Every copy of the file in the extraction is read, the one beside this database first,
    and each distinct content is returned once, so two storage views whose databases are
    identical but whose files differ both count. failure is None when a copy was read, else
    ABSENT (no such file in the extraction), OVERSIZED (every copy is larger than
    _MAX_FILE_BYTES) or UNREADABLE (a copy that could not be read, and none that could).
    """
    name = overflow_name(key)
    if name is None:
        return [], ABSENT
    wanted = f'{_app_folder(context.get_relative_path(path))}/{name}'
    candidates = index.get(canonical_path(wanted)[0], [])
    same_view = [found for found in candidates
                 if str(context.get_relative_path(found)).replace('\\', '/') == wanted]
    failure = ABSENT
    read = []
    for found in same_view + [found for found in candidates if found not in same_view]:
        try:
            if os.path.getsize(found) > _MAX_FILE_BYTES:
                failure = OVERSIZED if failure == ABSENT else failure
                continue
            with open(found, 'rb') as handle:
                text, replaced = _text(handle.read())
        except OSError:
            failure = UNREADABLE
            continue
        if all(text != other for other, _, _ in read):
            read.append((text, found, replaced))
    return read, (None if read else failure)


def _stores(context, label, prefix):
    """[(path, Android user, {key: value}, extra source paths)] for every RKStorage read.

    Values of the keys under prefix, and the wallet account list, that are kept in
    files/async-storage are swapped in where the extraction holds the file.
    Each examined database is a source; the files read for it are its extra sources.
    """
    stores = []
    index = None
    for path, user in user_files(context, 'RKStorage', keep_differing_views=True):
        relative = context.get_relative_path(path)
        name = f'{label}: {relative}'
        try:
            read, _journal = read_sqlite_with_rollback(path, functools.partial(_read_values, prefix=prefix), name)
        except (sqlite3.DatabaseError, OSError) as exc:
            logfunc(f'{name} not read: {_error_detail(exc)}')
            continue
        if read is None:
            logfunc(f'{name} could not be opened as a SQLite database; not read')
            continue
        if not read:
            logfunc(f'{name} has no catalystLocalStorage table with key and value; no rows')
            stores.append((path, user, {}, []))
            continue
        values, replaced, damaged = read
        if damaged:
            logfunc(f'{name}: {damaged} key(s) held invalid UTF-8; not read')
        extra = []
        variants = []
        failures = {ABSENT: 0, OVERSIZED: 0, UNREADABLE: 0}
        for key, value in list(values.items()):
            if value != _PLACEHOLDER:
                continue
            if index is None:
                index = _overflow_index(context)
            copies, failure = _overflow_values(context, index, path, key)
            if failure is not None:
                failures[failure] += 1
                continue
            values[key] = copies[0][0]
            for _text_value, found, bad in copies:
                extra.append(found)
                replaced += bad
            variants.extend((key, text, found) for text, found, _bad in copies[1:])
        if replaced:
            logfunc(f'{name}: {replaced} value(s) held invalid UTF-8, read with U+FFFD in its place')
        for failure, count in failures.items():
            if count:
                logfunc(f'{name}: {count} value(s) kept in files/async-storage {_FAILURES[failure]}; not read')
        stores.append((path, user, values, extra))
        # A differing copy of an overflow file is read as another view of this database, so
        # union_view_rows reports the rows it shares with the first copy once.
        for key, text, found in variants:
            stores.append((path, user, {**values, key: text}, [found]))
    return stores


def _json(text):
    try:
        return json.loads(text)
    except (TypeError, ValueError, RecursionError):
        return None


def _account_labels(values):
    """{wallet account name: (label, source)} from "!walletAccounts!walletAccounts"."""
    accounts = _json(values.get(WALLET_ACCOUNTS, ''))
    if not isinstance(accounts, dict):
        return {}
    labels = {}
    for name, account in accounts.items():
        if isinstance(account, dict):
            labels[name] = (str(account.get('label') or ''), str(account.get('source') or ''))
    return labels


def _split_key(key, prefix):
    account, _, asset = key[len(prefix):].partition(':')
    return account, asset


def plain(number):
    """A Decimal written out in full, without trailing zeros or an exponent."""
    shown = format(number, 'f')
    if '.' in shown:
        shown = shown.rstrip('0').rstrip('.')
    return '0' if shown in ('', '-0') else shown


def default_unit(units):
    """The display unit of a {unit: power} table: the last unit with the highest power, or None."""
    if not isinstance(units, dict) or not units:
        return None
    best = None
    for unit, power in units.items():
        if isinstance(power, bool) or not isinstance(power, int):
            return None
        if best is None or power >= units[best]:
            best = unit
    return best


def in_default_unit(stored, units):
    """(amount, unit) for an "<amount> <unit>" string restated exactly in the display unit, or None."""
    amount, _, unit = str(stored).strip().partition(' ')
    top = default_unit(units)
    if top is None or unit not in units:
        return None
    try:
        number = decimal.Decimal(amount)
    except decimal.InvalidOperation:
        return None
    shift = units[unit] - units[top]
    # A stored amount or unit table far outside any currency's range would make a string of
    # millions of digits; such a value is left as stored.
    if not number.is_finite() or abs(shift) > _MAX_DIGITS or abs(number.adjusted()) > _MAX_DIGITS:
        return None
    with decimal.localcontext() as ctx:
        ctx.prec = len(number.as_tuple().digits) + abs(shift) + 2
        return plain(number.scaleb(shift)), top


def numberunit(node):
    """(amount, unit, stored) for a serialized numberunit node, or None for any other node."""
    if not isinstance(node, dict) or node.get('t') != 'numberunit' or not isinstance(node.get('v'), dict):
        return None
    stored = str(node['v'].get('v', ''))
    shown = in_default_unit(stored, node['v'].get('u'))
    return (shown[0], shown[1], stored) if shown else ('', '', stored)


def utxo_total(node):
    """(sum, unit, stored summary) for a serialized utxocollection node, or None for any other node.

    The collection maps each address to {"address", "path", "utxos": [...]}, and each
    output's value is "<amount> <unit>" in the collection's unit table
    (libraries/models/src/utxo-collection/index.ts L46, L367-L380). The sum is left blank
    when the address map, an address entry, its output list or an output's value is not in
    that form; an empty map or output list sums to 0.
    """
    if not isinstance(node, dict) or node.get('t') != 'utxocollection' or not isinstance(node.get('v'), dict):
        return None
    units = node['v'].get('u')
    top = default_unit(units)
    total = decimal.Decimal(0)
    count = 0
    by_address = node['v'].get('v')
    readable = top is not None and isinstance(by_address, dict)
    for entry in (by_address.values() if isinstance(by_address, dict) else ()):
        outputs = entry.get('utxos') if isinstance(entry, dict) else None
        if not isinstance(outputs, list):
            readable = False
            continue
        for output in outputs:
            count += 1
            shown = in_default_unit(output.get('value', '') if isinstance(output, dict) else '', units)
            if shown is None:
                readable = False
                continue
            with decimal.localcontext() as ctx:
                ctx.prec = 3 * _MAX_DIGITS
                total += decimal.Decimal(shown[0])
    summary = f'{count} unspent output{"" if count == 1 else "s"}'
    if not readable:
        return '', '', summary
    return plain(total), top, summary


def _iso_date(value):
    if not isinstance(value, str) or not value:
        return ''
    try:
        moment = datetime.fromisoformat(value.replace('Z', '+00:00'))
        if moment.tzinfo is None:
            return ''
        return moment.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        return ''


def _amount(value):
    """(number, unit) of an "<amount> <unit>" string as stored."""
    if value is None:
        return '', ''
    number, _, unit = str(value).strip().partition(' ')
    return number, unit


def _unique(values):
    seen = []
    for value in values:
        if isinstance(value, str) and value and value not in seen:
            seen.append(value)
    return ' | '.join(seen)


def _is_negative(stored):
    try:
        return decimal.Decimal(_amount(stored)[0]) < 0
    except decimal.InvalidOperation:
        return False


def _filled(value):
    return isinstance(value, str) and bool(value.strip())


def tx_type(tx):
    """'Sent' when Exodus's Tx.sent holds (negative amount, a to address or selfSend), else 'Received'."""
    return 'Sent' if (_is_negative(tx.get('coinAmount')) or tx.get('to') or tx.get('selfSend')) else 'Received'


def tx_status(tx):
    if tx.get('error'):
        return 'Failed'
    if tx.get('dropped'):
        return 'Dropped'
    confirmations = tx.get('confirmations')
    if not isinstance(confirmations, (int, float)) or isinstance(confirmations, bool) or confirmations <= 0:
        return 'Pending'
    return 'Confirmed'


def _to_addresses(tx):
    data = tx.get('data') if isinstance(tx.get('data'), dict) else {}
    sent = data.get('sent') if isinstance(data.get('sent'), list) else []
    return _unique([tx.get('to')] + [entry.get('address') for entry in sent if isinstance(entry, dict)])


def _from_addresses(tx):
    senders = tx.get('from')
    return _unique(senders if isinstance(senders, list) else [senders])


def _own_addresses(tx):
    addresses = tx.get('addresses')
    return _unique([entry.get('address') if isinstance(entry, dict) else entry
                    for entry in (addresses if isinstance(addresses, list) else [])])


def _account_columns(labels, account, user):
    label, source = labels.get(account, ('', ''))
    return (account, label, source, user)


def address_rows(values, user):
    labels = _account_labels(values)
    rows = []
    unreadable = 0
    for key in sorted(values):
        if not key.startswith(ADDRESS_CACHE):
            continue
        cache = _json(values[key])
        if not isinstance(cache, dict):
            unreadable += 1
            continue
        account = key[len(ADDRESS_CACHE):]
        for cache_path, entry in cache.items():
            address = entry.get('address') if isinstance(entry, dict) else None
            if not isinstance(address, str) or not address:
                continue
            match = _PATH.match(cache_path)
            asset, derivation, multisig = (match.group('asset', 'path', 'multisig') if match
                                           else (None, cache_path, None))
            coin = _COIN.match(derivation or '')
            synced = entry.get('synced')
            rows.append((
                address, asset or '', derivation or '', coin.group(1) if coin else '', multisig or '',
                '' if synced is None else str(bool(synced)).lower(),
            ) + _account_columns(labels, account, user))
    return rows, unreadable


def balance_rows(values, user):
    labels = _account_labels(values)
    rows = []
    unreadable = 0
    for key in sorted(values):
        if not key.startswith(STATES):
            continue
        state = _json(values[key])
        body = state.get('v') if isinstance(state, dict) and state.get('t') == 'object' else None
        if not isinstance(body, dict):
            unreadable += 1
            continue
        account, chain = _split_key(key, STATES)
        tail = _account_columns(labels, account, user)
        for field, node in body.items():
            value = numberunit(node) or utxo_total(node)
            if value is not None:
                rows.append((chain, field, '') + value + tail)
        tokens = body.get('tokenBalances')
        token_values = tokens.get('v') if isinstance(tokens, dict) and tokens.get('t') == 'object' else None
        for token, node in (token_values.items() if isinstance(token_values, dict) else ()):
            value = numberunit(node)
            if value is not None:
                rows.append((chain, 'tokenBalances', token) + value + tail)
    return rows, unreadable


def transaction_rows(values, user):
    labels = _account_labels(values)
    rows = []
    unreadable = 0
    for key in sorted(values):
        if not key.startswith(TXS):
            continue
        txs = _json(values[key])
        if not isinstance(txs, list):
            unreadable += 1
            continue
        account, chain = _split_key(key, TXS)
        tail = _account_columns(labels, account, user)
        for tx in txs:
            if not isinstance(tx, dict) or not (_filled(tx.get('txId')) or _filled(tx.get('coinAmount'))):
                unreadable += 1
                continue
            amount, unit = _amount(tx.get('coinAmount'))
            fee, fee_unit = _amount(tx.get('feeAmount'))
            tokens = tx.get('tokens')
            confirmations = tx.get('confirmations')
            rows.append((
                _iso_date(tx.get('date')), chain, str(tx.get('coinName') or ''), tx_type(tx), amount, unit,
                fee, fee_unit, str(tx.get('feeCoinName') or ''), _from_addresses(tx), _to_addresses(tx),
                _own_addresses(tx), tx_status(tx),
                '' if confirmations is None else str(confirmations),
                str(tx.get('error') or ''), 'true' if tx.get('selfSend') else '',
                ', '.join(str(token) for token in tokens) if isinstance(tokens, list) else '',
                str(tx.get('txId') or ''),
            ) + tail)
    return rows, unreadable


def _run(context, label, prefix, make_rows):
    file_rows = []
    sources = []
    for path, user, values, extra in _stores(context, label, prefix):
        first_read = path not in sources
        sources.extend(found for found in [path] + extra if found not in sources)
        rows, unreadable = make_rows(values, user)
        if unreadable and first_read:
            logfunc(f'{label}: {context.get_relative_path(path)}: {unreadable} value(s) or entries '
                    'were not in the expected form; skipped')
        file_rows.append((path, rows))
    return union_view_rows(context, file_rows), '\n'.join(sources)


_ACCOUNT_HEADERS = ('Wallet Account', 'Wallet Account Label', 'Wallet Account Source', 'Android User')


@artifact_processor
def exodus_wallet_addresses(context):
    data_list, source = _run(context, 'Exodus - Wallet Addresses', ADDRESS_CACHE, address_rows)
    data_headers = ('Address', 'Asset', 'Derivation Path', 'Coin Type', 'Multisig Index',
                    'Synced') + _ACCOUNT_HEADERS
    return data_headers, data_list, source


@artifact_processor
def exodus_wallet_balances(context):
    data_list, source = _run(context, 'Exodus - Balances', STATES, balance_rows)
    data_headers = ('Chain', 'Field', 'Token', 'Amount', 'Unit', 'Stored Value') + _ACCOUNT_HEADERS
    return data_headers, data_list, source


@artifact_processor
def exodus_wallet_transactions(context):
    data_list, source = _run(context, 'Exodus - Transactions', TXS, transaction_rows)
    data_headers = (
        ('Date', 'datetime'), 'Chain', 'Asset', 'Type', 'Amount', 'Unit', 'Fee', 'Fee Unit', 'Fee Asset',
        'From Addresses', 'To Addresses', 'Own Addresses', 'Status', 'Confirmations', 'Error', 'Self Send',
        'Tokens', 'Transaction ID',
    ) + _ACCOUNT_HEADERS
    return data_headers, data_list, source
