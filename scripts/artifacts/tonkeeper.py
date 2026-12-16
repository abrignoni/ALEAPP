"""Tonkeeper (com.ton_keeper): its TON wallets and the dApps they connected to.

The wallet table stores a wallet's public key, not its address. A TON wallet's address is
the hash of its contract's initial state, so it is derived here from the key the way the
app derives it, for the v5R1 wallets that the app creates by default: the account id is
the representation hash of a StateInit holding the v5R1 code cell and a data cell with the
key and the wallet id. Both address forms are reported, the raw "0:<hex>" form and the
user-friendly non-bounceable form ("UQ..." on mainnet, "0Q..." on testnet).

Sources, Tonkeeper's published Android code at commit 67154ca2ec75f62a46cc3926573d9d0f1de5a951
(https://github.com/tonkeeper/android/blob/67154ca2ec75f62a46cc3926573d9d0f1de5a951/):

* account.wallet: type and version are stored as WalletType.id and WalletVersion.id
  (apps/wallet/data/account/src/main/java/com/tonapps/wallet/data/account/source/DatabaseSource.kt#L232-L233,
  lib/blockchain/src/main/java/com/tonapps/blockchain/model/legacy/WalletType.kt#L4,
  lib/blockchain/src/main/java/com/tonapps/blockchain/ton/contract/WalletVersion.kt#L3-L12);
  label is a marshalled Parcel of Wallet.Label whose first field, accountName, is a
  Parcel string (DatabaseSource.kt#L234, lib/blockchain/src/main/java/com/tonapps/blockchain/model/legacy/Wallet.kt#L16-L20).
* The address: WalletEntity derives it from the key and version, on testnet for a Testnet
  wallet and mainnet otherwise, unless an override is set
  (lib/blockchain/src/main/java/com/tonapps/blockchain/model/legacy/WalletEntity.kt#L75-L89), which the
  multichain account resolver does
  (apps/wallet/data/multichain/wallet/src/main/kotlin/com/tonapps/wallet/data/multichain/account/McTonWalletResolver.kt#L61).
  The v5R1 code cell, wallet id and data cell are WalletV5R1Contract's
  (lib/blockchain/src/main/java/com/tonapps/blockchain/ton/contract/WalletV5R1Contract.kt#L56-L62, #L91-L99, #L184-L185).
* dapps.connect: timestamp is epoch seconds (apps/wallet/data/dapps/src/main/java/com/tonapps/wallet/data/dapps/entities/AppConnectEntity.kt#L23,
  apps/wallet/data/dapps/src/main/java/com/tonapps/wallet/data/dapps/source/db/ConnectEntity.kt#L59);
  type 1 is Internal and 2 External (AppConnectEntity.kt#L27-L29), Internal when the dApp used the
  injected browser bridge (apps/wallet/instance/app/src/main/java/com/tonapps/tonkeeper/manager/tonconnect/TonConnectManager.kt#L402-L406);
  disconnecting deletes the rows (TonConnectManager.kt#L230-L235); network/mode is the TON
  network global id (lib/blockchain/src/main/java/com/tonapps/blockchain/ton/TonNetwork.kt#L6-L7).
  Database version 4 renamed client_id to id and network to mode and added provider,
  wallet_id and key_pair (apps/wallet/data/dapps/src/main/java/com/tonapps/wallet/data/dapps/source/DappsDatabase.kt#L132-L205).
  key_pair is a session key pair and source a WalletConnect connection object: neither is read.
* backup.backup: date is epoch milliseconds (apps/wallet/data/backup/src/main/java/com/tonapps/wallet/data/backup/source/LocalDataSource.kt#L61-L74).
"""

__artifacts_v2__ = {
    "tonkeeper_wallets": {
        "name": "Tonkeeper - Wallets",
        "description": "Wallets in Tonkeeper's account database (wallet table): name, public key, wallet "
                       "version and type, and the v5R1 wallet address derived from the public key, with the "
                       "latest backup record date",
        "author": "@prcharan592",
        "creation_date": "2026-12-16",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from the wallet table of every Android user's databases/account, with "
                 "databases/backup of the same Android user. Android User is the user whose app data folder "
                 "holds the database (data/data is user 0, data/user/<n> user n). A copy found under two "
                 "storage paths is read once; where the copies differ, the rows they share are reported once.\n"
                 "The table stores the public key, not the address. Address and Raw Address are derived from "
                 "the public key the way Tonkeeper's Android code derives them, for a wallet whose version is "
                 "v5R1 (stored 5): on testnet for wallet type Testnet (stored 2), on mainnet for the app's "
                 "other types. They are blank for every other version (v4R2, v3R2 and the rest), for a "
                 "Multichain wallet (stored 9), whose address the app takes from elsewhere, for a type that is "
                 "missing or not one the app defines, and for a key that is not 32 bytes. The "
                 "derivation was checked against two independent TON libraries (pytoniq-core and @ton/ton) and "
                 "against the code cell the app ships, and on the two real extractions tested every account a "
                 "dApp connection recorded was the address derived here for a wallet of the same Android "
                 "user. Address is the non-bounceable user-friendly form.\n"
                 "Wallet Version and Wallet Type are the app's names for the stored numbers, with the number "
                 "in brackets (WalletVersion and WalletType in Tonkeeper's code); an unknown number is shown "
                 "as stored. Wallet Name is the accountName at the head of the label blob; the emoji and "
                 "colour stored after it are not read.\n"
                 "Backup Recorded is the latest backup.date for the wallet, epoch milliseconds. Tonkeeper "
                 "writes that record in several cases, including when a wallet is imported from its "
                 "recovery phrase, when a new wallet's backup step or recovery phrase check is completed, and "
                 "when a wallet is moved to a new version, so it does not by itself show that the recovery "
                 "phrase was written down. "
                 "Backup Source is backup.source as stored.\n"
                 "A database with a pending rollback journal is read through scripts/sqlite_journal.py. "
                 "Not read: the ledger and keystone columns, collectibles, events.db, RKStorage and the "
                 "app's other stores.",
        "paths": ('*/com.ton_keeper/databases/account*', '*/com.ton_keeper/databases/backup*'),
        "output_types": "standard",
        "artifact_icon": "dollar-sign",
    },
    "tonkeeper_dapp_connections": {
        "name": "Tonkeeper - dApp Connections",
        "description": "dApp connections in Tonkeeper's dapps database (connect and app tables): when, the "
                       "dApp's name and URL, the wallet address it was connected to, network and connection type",
        "author": "@prcharan592",
        "creation_date": "2026-12-16",
        "last_update_date": "2026-12-16",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Read from the connect table of every Android user's databases/dapps, with the app table "
                 "for the dApp's name (Android User and storage paths as in Tonkeeper - Wallets). Both table "
                 "layouts are read: the earlier one (client_id, network) and the one Tonkeeper's dapps "
                 "database version 4 uses (id, mode, provider). Rows of every provider are reported.\n"
                 "Connected is connect.timestamp, epoch seconds. Raw Address is connect.account_id as stored, "
                 "and Wallet Address its non-bounceable user-friendly form, given only when Network is "
                 "mainnet or testnet, since that form encodes the network. Network is the TON network "
                 "global id (-239 mainnet, -3 testnet). Connection Type is connect.type: 1 Internal and 2 "
                 "External in Tonkeeper's code (AppConnectEntity.Type), which stores Internal when the dApp "
                 "connected through the JavaScript bridge the app injects into its own browser and External "
                 "otherwise. Provider "
                 "is blank for the earlier layout, which held TON Connect connections only. Client ID is "
                 "connect.client_id (connect.id in the version 4 layout).\n"
                 "A row is a connection the app held when the extraction was made: disconnecting a dApp deletes "
                 "its rows, so earlier connections can be missing. Not read: connect.key_pair (a session key pair), "
                 "connect.source and connect.topic, and the notifications table.",
        "paths": ('*/com.ton_keeper/databases/dapps*',),
        "output_types": "standard",
        "artifact_icon": "link",
    },
}

import base64
import binascii
import hashlib
import re
import sqlite3
import struct
from datetime import datetime, timedelta, timezone

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.sqlite_journal import read_sqlite_with_rollback

_UNIX_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

#: TON network global ids (TonNetwork in Tonkeeper's code).
MAINNET = -239
TESTNET = -3
NETWORKS = {MAINNET: 'mainnet', TESTNET: 'testnet'}

#: WalletVersion.id -> title, and WalletType.id -> name, as Tonkeeper's code defines them.
VERSIONS = {6: 'walletTg', 5: 'v5R1', 4: 'v5Beta', 0: 'v4R2', 3: 'v4R1', 1: 'v3R2', 2: 'v3R1', -1: 'unknown'}
TYPES = {0: 'Default', 1: 'Watch', 2: 'Testnet', 3: 'Signer', 4: 'Lockup', 5: 'Ledger', 6: 'SignerQR',
         7: 'Keystone', 9: 'Multichain'}
V5R1_VERSION = 5
TESTNET_TYPE = 2
MULTICHAIN_TYPE = 9

#: AppConnectEntity.Type.
CONNECTION_TYPES = {1: 'Internal', 2: 'External'}

#: The v5R1 wallet contract's code cell (WalletV5R1Contract.CODE): representation hash and depth.
V5R1_CODE_HASH = bytes.fromhex('20834b7b72b112147e1b2fb457b84e74d1a30f04f737d4f62a668e9552d2b72f')
V5R1_CODE_DEPTH = 6


#: An optional sign and ASCII digits: str.isdigit() also accepts characters such as '²' that int() refuses.
_INTEGER = re.compile(r'[+-]?[0-9]+')


def _int(value):
    """value as an int, or None. Integer text is accepted; a fractional or other value is not."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(value) if value.is_integer() else None
    if isinstance(value, str) and _INTEGER.fullmatch(value.strip()):
        return int(value)
    return None


def _utc(value, unit):
    """A UTC datetime from epoch 'seconds' or 'milliseconds'; '' for empty, 0, negative or out of range."""
    count = _int(value)
    if count is None or count <= 0:
        return ''
    try:
        return _UNIX_EPOCH + timedelta(**{unit: count})
    except OverflowError:
        return ''


def _named(value, names):
    """'name (n)' for a known number, else the value as stored."""
    number = _int(value)
    if number is not None and number in names:
        return f'{names[number]} ({number})'
    return '' if value is None else str(value)


def _cell_hash(bits, refs=()):
    """(depth, representation hash) of an ordinary cell: bits a '0'/'1' string, refs (depth, hash) pairs."""
    padded = bits
    if len(padded) % 8:
        padded += '1' + '0' * (-(len(padded) + 1) % 8)
    data = int(padded, 2).to_bytes(len(padded) // 8, 'big') if padded else b''
    descriptor = bytes([len(refs), len(bits) // 8 + (len(bits) + 7) // 8])
    body = descriptor + data + b''.join(depth.to_bytes(2, 'big') for depth, _ in refs) \
        + b''.join(digest for _, digest in refs)
    return (1 + max(depth for depth, _ in refs) if refs else 0), hashlib.sha256(body).digest()


def v5r1_account_id(public_key, network=MAINNET, workchain=0):
    """The 32-byte account id of the v5R1 wallet of a 32-byte public key, or None for any other value."""
    if not isinstance(public_key, (bytes, bytearray, memoryview)) or len(bytes(public_key)) != 32:
        return None
    # The client context cell read as a 32-bit int: flag 1, workchain, wallet version 0, subwallet 0;
    # the wallet id is that XOR the network global id.
    context = (1 << 31) | ((workchain & 0xFF) << 23)
    wallet_id = (network ^ context) & 0xFFFFFFFF
    key_bits = ''.join(f'{byte:08b}' for byte in bytes(public_key))
    # Data cell: signature allowed, seqno 0, wallet id, public key, empty extensions.
    data = _cell_hash('1' + '0' * 32 + f'{wallet_id:032b}' + key_bits + '0')
    # StateInit: no split_depth, no special, code and data present, no library.
    _, account = _cell_hash('00110', [(V5R1_CODE_DEPTH, V5R1_CODE_HASH), data])
    return account


def friendly_address(account, workchain=0, testnet=False, bounceable=False):
    """The base64url user-friendly form: tag, workchain, account id, CRC16-XMODEM."""
    tag = (0x11 if bounceable else 0x51) | (0x80 if testnet else 0)
    body = bytes([tag]) + struct.pack('b', workchain) + account
    return base64.urlsafe_b64encode(body + binascii.crc_hqx(body, 0).to_bytes(2, 'big')).decode()


def parse_raw_address(text):
    """(workchain, account id) from "<workchain>:<64 hex>", or None."""
    chain, separator, hexpart = str(text or '').partition(':')
    if not separator or len(hexpart) != 64:
        return None
    try:
        workchain = int(chain)
        account = bytes.fromhex(hexpart)
    except ValueError:
        return None
    if not -128 <= workchain <= 127:
        return None
    return workchain, account


def label_name(blob):
    """The accountName at the head of a marshalled Wallet.Label: a Parcel string (int32 length, UTF-16LE)."""
    if isinstance(blob, str):
        return blob.strip()
    if not isinstance(blob, (bytes, bytearray, memoryview)):
        return ''
    raw = bytes(blob)
    if len(raw) < 4:
        return ''
    (length,) = struct.unpack_from('<i', raw)
    if length < 0 or length > 1024 or 4 + 2 * length > len(raw):
        return ''
    try:
        return raw[4:4 + 2 * length].decode('utf-16-le')
    except UnicodeDecodeError:
        return ''


def _columns(db, table):
    return {row[1] for row in db.execute(f"PRAGMA table_info('{table}')")}


#: What a reader returns for a database without the table it reads, told apart from an empty table ([]).
_NO_TABLE = ('no table',)


def _error_detail(exc):
    """The error's type and, for an OSError, its strerror only: str() would carry the file's path."""
    if isinstance(exc, OSError):
        return f'{type(exc).__name__}: {exc.strerror or "no detail"}'
    return f'{type(exc).__name__}: {exc}'


def _read(context, path, reader, label):
    """reader's result for one database, or None after logging why it was not read."""
    label = f'{label}: {context.get_relative_path(path)}'
    try:
        result, _journal = read_sqlite_with_rollback(path, reader, label)
    except (sqlite3.DatabaseError, OSError) as exc:
        logfunc(f'{label} not read: {_error_detail(exc)}')
        return None
    if result is None:
        logfunc(f'{label} could not be opened as a SQLite database; not read')
    return result


def _read_wallets(db):
    """None when there is no wallet table with id and public_key, else its rows (an empty list for none)."""
    columns = _columns(db, 'wallet')
    if not {'id', 'public_key'} <= columns:
        return _NO_TABLE
    fields = ', '.join(f'"{column}"' if column in columns else 'NULL'
                       for column in ('id', 'public_key', 'type', 'version', 'label'))
    return db.execute(f'SELECT {fields} FROM wallet ORDER BY id').fetchall()


def _read_backups(db):
    if not {'wallet_id', 'date'} <= _columns(db, 'backup'):
        return ()
    source = 'source' if 'source' in _columns(db, 'backup') else 'NULL'
    return db.execute(f'SELECT wallet_id, date, {source} FROM backup').fetchall()


def _read_connections(db):
    columns = _columns(db, 'connect')
    client = 'client_id' if 'client_id' in columns else 'id' if 'id' in columns else None
    network = 'network' if 'network' in columns else 'mode' if 'mode' in columns else None
    if client is None or 'account_id' not in columns:
        return _NO_TABLE
    # Only these columns: key_pair (a session key pair), source and topic are never selected.
    fields = ', '.join(f'c."{column}"' if column and column in columns else 'NULL'
                       for column in ('timestamp', 'app_url', 'account_id', network, 'type', 'provider', client))
    name = 'NULL'
    join = ''
    if 'app_url' in columns and {'url', 'name'} <= _columns(db, 'app'):
        name = 'a.name'
        join = ' LEFT JOIN app a ON a.url = c.app_url'
    order = ', '.join(f'c."{column}"' for column in ('timestamp', client) if column in columns)
    return db.execute(f'SELECT {fields}, {name} FROM connect c{join} ORDER BY {order}').fetchall()


def _latest_backups(context):
    """((Android user, wallet id) -> (date, source) of the latest backup record that user's databases hold,
    the backup databases read)."""
    latest = {}
    read = []
    for path, user in user_files(context, 'backup', keep_differing_views=True):
        rows = _read(context, path, _read_backups, 'Tonkeeper backup')
        if rows is None:
            continue
        read.append(path)
        for wallet_id, date, source in rows:
            key = (user, wallet_id)
            stamp = _int(date)
            if wallet_id and (key not in latest or (stamp or 0) > (_int(latest[key][0]) or 0)):
                latest[key] = (date, source)
    return latest, read


@artifact_processor
def tonkeeper_wallets(context):
    backups, backup_sources = _latest_backups(context)
    file_rows = []
    sources = []
    for path, user in user_files(context, 'account', keep_differing_views=True):
        wallets = _read(context, path, _read_wallets, 'Tonkeeper account')
        if wallets is None:
            continue
        sources.append(path)
        if wallets is _NO_TABLE:
            logfunc(f'Tonkeeper account: {context.get_relative_path(path)} has no wallet table with id and '
                    'public_key; no rows')
            continue
        rows = []
        for wallet_id, public_key, kind, version, label in wallets:
            kind_number = _int(kind)
            account = None
            testnet = kind_number == TESTNET_TYPE
            # Only a stored type the app defines says which network the address is on.
            if _int(version) == V5R1_VERSION and kind_number in TYPES and kind_number != MULTICHAIN_TYPE:
                account = v5r1_account_id(public_key, TESTNET if testnet else MAINNET)
            stamp, source = backups.get((user, wallet_id), (None, None))
            key = bytes(public_key).hex() if isinstance(public_key, (bytes, bytearray, memoryview)) else \
                ('' if public_key is None else str(public_key))
            rows.append((
                _utc(stamp, 'milliseconds'), user, label_name(label),
                friendly_address(account, testnet=testnet) if account else '',
                f'0:{account.hex()}' if account else '',
                key, _named(version, VERSIONS), _named(kind, TYPES), wallet_id or '',
                '' if source is None else str(source),
            ))
        file_rows.append((path, rows))

    data_headers = (
        ('Backup Recorded', 'datetime'), 'Android User', 'Wallet Name', 'Address', 'Raw Address', 'Public Key',
        'Wallet Version', 'Wallet Type', 'Wallet ID', 'Backup Source',
    )
    return data_headers, union_view_rows(context, file_rows), '\n'.join(sources + backup_sources)


@artifact_processor
def tonkeeper_dapp_connections(context):
    file_rows = []
    sources = []
    for path, user in user_files(context, 'dapps', keep_differing_views=True):
        connections = _read(context, path, _read_connections, 'Tonkeeper dapps')
        if connections is None:
            continue
        sources.append(path)
        if connections is _NO_TABLE:
            logfunc(f'Tonkeeper dapps: {context.get_relative_path(path)} has no connect table with a client '
                    'id and account_id; no rows')
            continue
        rows = []
        for stamp, app_url, account_id, network, kind, provider, client_id, name in connections:
            parsed = parse_raw_address(account_id)
            network_id = _int(network)
            # The friendly form encodes the network, so it is given only for a network the app defines.
            friendly = friendly_address(parsed[1], parsed[0], testnet=network_id == TESTNET) \
                if parsed and network_id in NETWORKS else ''
            rows.append((
                _utc(stamp, 'seconds'), user, name or '', app_url or '', friendly, account_id or '',
                _named(network, NETWORKS), _named(kind, CONNECTION_TYPES), provider or '', client_id or '',
            ))
        file_rows.append((path, rows))

    data_headers = (
        ('Connected', 'datetime'), 'Android User', 'dApp Name', 'dApp URL', 'Wallet Address', 'Raw Address',
        'Network', 'Connection Type', 'Provider', 'Client ID',
    )
    return data_headers, union_view_rows(context, file_rows), '\n'.join(sources)
