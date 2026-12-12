__artifacts_v2__ = {
    "google_wallet_payment_methods": {
        "name": "Google Wallet - Payment Methods Cache",
        "description": "The payment methods cache of Google Wallet (keys_values payment_methods_cache_data), "
                       "decoded as stored",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-12",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per payment_methods_cache_data value of keys_values in <hash>_tapandpay.db (the "
                 "key is the same on every row, so it is not a column): its size and its protobuf decoded without a "
                 "schema (decode_protobuf), as JSON keyed by field number. A length-delimited field that is not a "
                 "valid message is shown as text when its bytes are printable UTF-8 and as hex otherwise; a text "
                 "whose bytes happen to parse as a message is shown as a nested message. A blob that does not "
                 "decode shows 'not decoded:' and the error type. A card network, the digits of a card or a token "
                 "state may be inside, as stored, but no field is named or interpreted. On pixel3_a12 the one row "
                 "holds one payment method: twice a display text of the card network and the last four digits of "
                 "a card, an image URL beside it, and nested ids; it answers which payment card Google Wallet "
                 "listed on the device, by network and last digits (whether these are the card's or a token's "
                 "digits is not established). The file name carries a hash, reported as File Name Hash; how the "
                 "hash is derived is not established. The other keys_values keys are not read: "
                 "place_notification_data and place_notification_source were empty blobs on pixel3_a12, and "
                 "client_configuration_response is app configuration. Wallet is installed without the store on "
                 "pixel3_a11, pixel7a_a14, userb2_a13 (checked absence: 0 rows). Every differing storage copy of the store is read "
                 "and the rows the copies share are reported once. Verifying the decoded fields needs more "
                 "extractions that hold the store, and none is available at the moment.",
        "paths": ('*/com.google.android.apps.walletnfcrel/databases/*_tapandpay.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "credit-card",
        "sample_data": {"pixel3_a11": "Android 11 | 0 rows", "pixel3_a12": "Android 12 | 1 row",
                        "pixel7a_a14": "Android 14 | 0 rows", "userb2_a13": "Android 13 | 0 rows"},
    },
    "google_wallet_synced_cards": {
        "name": "Google Wallet - Synced Payment Cards",
        "description": "Payment cards Google Wallet records as synced (synced_payment_cards): card id, last sync "
                       "and token digits",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per synced_payment_cards record of <hash>_tapandpay.db; the hash in the file name "
                 "(derivation not established) is reported as File Name Hash. Last Sync is last_sync_time read as Unix "
                 "time, the unit taken from its magnitude. Token Last Digits is last_sync_token_last_digits as "
                 "stored (by its name the digits of the token; their relation to the card number is not "
                 "established). Empty on pixel3_a12; Wallet is installed without the store on "
                 "pixel3_a11, pixel7a_a14, userb2_a13 (checked absence). Verifying it needs an extraction that holds rows "
                 "there, and none is available at the moment.",
        "paths": ('*/com.google.android.apps.walletnfcrel/databases/*_tapandpay.db*',),
        "output_types": "standard",
        "artifact_icon": "credit-card",
        "sample_data": {"pixel3_a11": "Android 11 | 0 rows", "pixel3_a12": "Android 12 | 0 rows",
                        "pixel7a_a14": "Android 14 | 0 rows", "userb2_a13": "Android 13 | 0 rows"},
    },
    "google_wallet_transactions": {
        "name": "Google Wallet - Transactions and Taps",
        "description": "Transactions, NFC taps and loyalty transactions of Google Wallet with the card or pass id",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per record of google_pay_transactions, transactions, nfc_taps and loyalty_transactions of "
                 "<hash>_tapandpay.db, Source Table naming it; a column a table lacks (an older version) is "
                 "empty. Time is timestamp_ms (Unix milliseconds, by its name) for google_pay_transactions; the "
                 "other three have no time column, only sort_key, kept as stored (its unit is not established). "
                 "Card or Pass ID is se_card_id, payment_card_id, or loyalty_id for loyalty_transactions. Display "
                 "Status is transaction_display_status as stored. The proto blob is decoded without a schema as in "
                 "Google Wallet - Payment Methods Cache; no field is named. Empty on pixel3_a12; Wallet is installed without the store on "
                 "pixel3_a11, pixel7a_a14, userb2_a13 (checked absence). Verifying it needs an extraction that holds rows "
                 "there, and none is available at the moment.",
        "paths": ('*/com.google.android.apps.walletnfcrel/databases/*_tapandpay.db*',),
        "output_types": "standard",
        "artifact_icon": "shopping-cart",
        "sample_data": {"pixel3_a11": "Android 11 | 0 rows", "pixel3_a12": "Android 12 | 0 rows",
                        "pixel7a_a14": "Android 14 | 0 rows", "userb2_a13": "Android 13 | 0 rows"},
    },
    "google_wallet_stored_value_transactions": {
        "name": "Google Wallet - Stored Value Transactions",
        "description": "Transactions of secure element cards (se_transactions: transit and prepaid) with amount, "
                       "currency and balance",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per se_transactions record of <hash>_tapandpay.db. Time is transaction_time_ms "
                 "(Unix milliseconds, by its name). Amount and Remaining Balance are as stored (the minor unit is "
                 "not established). Type is the stored code, not labelled. additional_data is decoded without a "
                 "schema as in Google Wallet - Payment Methods Cache. Empty on pixel3_a12; Wallet is installed without the store on "
                 "pixel3_a11, pixel7a_a14, userb2_a13 (checked absence). Verifying it needs an extraction that holds rows "
                 "there, and none is available at the moment.",
        "paths": ('*/com.google.android.apps.walletnfcrel/databases/*_tapandpay.db*',),
        "output_types": "standard",
        "artifact_icon": "navigation",
        "sample_data": {"pixel3_a11": "Android 11 | 0 rows", "pixel3_a12": "Android 12 | 0 rows",
                        "pixel7a_a14": "Android 14 | 0 rows", "userb2_a13": "Android 13 | 0 rows"},
    },
    "google_wallet_smart_taps": {
        "name": "Google Wallet - Smart Tap History",
        "description": "Smart Tap events of Google Wallet (smart_tap_history): when a pass was tapped and the "
                       "merchant named",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per smart_tap_history record of <hash>_tapandpay.db. Time is tap_time_millis "
                 "(Unix milliseconds, by its name). Tap, terminal and location ids are blobs, shown as hex. Empty on pixel3_a12; Wallet is installed without the store on "
                 "pixel3_a11, pixel7a_a14, userb2_a13 (checked absence). Verifying it needs an extraction that holds rows "
                 "there, and none is available at the moment.",
        "paths": ('*/com.google.android.apps.walletnfcrel/databases/*_tapandpay.db*',),
        "output_types": "standard",
        "artifact_icon": "smartphone",
        "sample_data": {"pixel3_a11": "Android 11 | 0 rows", "pixel3_a12": "Android 12 | 0 rows",
                        "pixel7a_a14": "Android 14 | 0 rows", "userb2_a13": "Android 13 | 0 rows"},
    },
    "google_wallet_passes": {
        "name": "Google Wallet - Passes (Valuables)",
        "description": "Passes kept by Google Wallet (valuables: loyalty, gift cards, offers, tickets) with their "
                       "decoded record",
        "author": "@G33KF, Claude",
        "creation_date": "2026-11-27",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per valuables record of <hash>_tapandpay.db. Last Transaction Sync is "
                 "last_transaction_sync_epoch_time_millis (Unix milliseconds, by its name). Category and Vertical "
                 "are category_id and vertical_id as stored, not labelled. The proto blob is decoded without a "
                 "schema as in Google Wallet - Payment Methods Cache. Empty on pixel3_a12; Wallet is installed without the store on "
                 "pixel3_a11, pixel7a_a14, userb2_a13 (checked absence). Verifying it needs an extraction that holds rows "
                 "there, and none is available at the moment.",
        "paths": ('*/com.google.android.apps.walletnfcrel/databases/*_tapandpay.db*',),
        "output_types": "standard",
        "artifact_icon": "award",
        "sample_data": {"pixel3_a11": "Android 11 | 0 rows", "pixel3_a12": "Android 12 | 0 rows",
                        "pixel7a_a14": "Android 14 | 0 rows", "userb2_a13": "Android 13 | 0 rows"},
    },
}

import fnmatch
import json
import sqlite3
import struct

from google.protobuf.message import DecodeError

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, decode_protobuf, logfunc,
                               open_sqlite_db_readonly)

# What the vendored blackboxprotobuf and the protobuf decoders it calls raise on a blob they cannot read
# (as smartselect.py).
_PB_ERRORS = (DecodeError, ValueError, TypeError, IndexError, KeyError, AttributeError, struct.error)


def _utc(value, scale=1000):
    """Unix time divided by scale as UTC; scale None takes the unit from the magnitude. '' when empty or zero."""
    try:
        if not value:
            return ''
        return convert_unix_ts_to_utc(int(value) / scale if scale else int(value))
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _blank(value):
    return '' if value is None else value


def _hex(value):
    return value.hex() if isinstance(value, (bytes, bytearray)) else str(value)


def _text_or_hex(value):
    """Bytes that are printable UTF-8 as that text, other bytes as hex."""
    if not isinstance(value, (bytes, bytearray)):
        return str(value)
    try:
        text = bytes(value).decode('utf-8')
    except UnicodeDecodeError:
        return value.hex()
    return text if text.isprintable() else value.hex()


def decoded(blob):
    """The protobuf blob as JSON keyed by field number; the error text when it does not decode."""
    if not blob:
        return ''
    try:
        message, _ = decode_protobuf(bytes(blob))
    except _PB_ERRORS as ex:
        return f'not decoded: {type(ex).__name__}'
    return json.dumps(message, default=_text_or_hex, ensure_ascii=False, sort_keys=True)


def _columns(db, table, wanted):
    """The wanted columns for a SELECT, NULL for one the table lacks."""
    have = {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}
    return ', '.join(name if name in have else 'NULL' for name in wanted)


def _plain(table, wanted):
    def query(db):
        return f'SELECT {_columns(db, table, wanted)} FROM {table}'
    return query


_MOVES = (  # table, columns read; a column the table lacks (or 'NULL') is NULL
    ('google_pay_transactions', ('timestamp_ms', 'transaction_id', 'se_card_id', 'NULL', 'user_visible_id',
                                 'transaction_display_status', 'proto')),
    ('transactions', ('NULL', 'transaction_id', 'payment_card_id', 'sort_key', 'NULL', 'NULL', 'proto')),
    ('nfc_taps', ('NULL', 'tap_id', 'payment_card_id', 'sort_key', 'NULL', 'NULL', 'proto')),
    ('loyalty_transactions', ('NULL', 'transaction_id', 'loyalty_id', 'sort_key', 'NULL', 'NULL', 'proto')))


def _union(db):
    have = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
    parts = [f"SELECT '{table}', {_columns(db, table, wanted)} FROM {table}"
             for table, wanted in _MOVES if table in have]
    if not parts:
        raise sqlite3.OperationalError('no transaction table')
    return ' UNION ALL '.join(parts)


def _table(context, headers, lead, query, convert):
    """Rows of every <hash>_tapandpay.db, Android User and File Name Hash after the lead timestamp column.

    Every storage copy that reads differently is read, and the rows the copies share are reported once."""
    file_rows, sources = [], []
    for file_found in unique_files(context, keep_differing_views=True):
        file_found = str(file_found)
        name = file_found.replace('\\', '/').rsplit('/', 1)[-1]
        if not fnmatch.fnmatch(name, '*_tapandpay.db'):
            continue
        relative = context.get_relative_path(file_found)
        sources.append(file_found)
        db = open_sqlite_db_readonly(file_found)
        if db is None:
            continue
        try:
            rows = db.execute(query(db) if callable(query) else query).fetchall()
        except sqlite3.Error as ex:
            logfunc(f'Google Wallet: {relative} not read: {type(ex).__name__}')
            continue
        finally:
            db.close()
        owner = (android_user(relative), name[:-len('_tapandpay.db')])
        converted = [tuple(convert(row)) for row in rows]
        file_rows.append((file_found, [row[:lead] + owner + row[lead:] for row in converted]))
    return (tuple(headers[:lead]) + ('Android User', 'File Name Hash') + tuple(headers[lead:]),
            union_view_rows(context, file_rows), '\n'.join(sources))


def _cache(row):
    value, = row
    return (len(value or b''), decoded(value))


@artifact_processor
def google_wallet_payment_methods(context):
    return _table(context, ('Size (bytes)', 'Decoded (as stored)'), 0,
                  "SELECT value FROM keys_values WHERE key = 'payment_methods_cache_data'", _cache)


def _card(row):
    synced, card, digits, again, row_id = row
    return (_utc(synced, None), _blank(card), _blank(digits), _blank(again), _blank(row_id))


@artifact_processor
def google_wallet_synced_cards(context):
    return _table(context, (('Last Sync', 'datetime'), 'Payment Card ID', 'Token Last Digits (as stored)',
                            'Sync At Next Chance (as stored)', 'Row ID'), 1,
                  _plain('synced_payment_cards', ('last_sync_time', 'payment_card_id', 'last_sync_token_last_digits',
                                                  'sync_card_at_next_chance', '_id')), _card)


def _transaction(row):
    table, stamp, ident, card, sort_key, visible, status, proto = row
    return (_utc(stamp), table, _blank(ident), _blank(card), _blank(sort_key), _blank(visible), _blank(status),
            decoded(proto))


@artifact_processor
def google_wallet_transactions(context):
    return _table(context, (('Time', 'datetime'), 'Source Table', 'Transaction or Tap ID', 'Card or Pass ID',
                            'Sort Key (as stored)', 'User Visible ID', 'Display Status (as stored)',
                            'Decoded (as stored)'), 1, _union, _transaction)


def _stored_value(row):
    stamp, card, ident, amount, currency, kind, balance, pending, extra, row_id = row
    return (_utc(stamp), _blank(card), _blank(ident), _blank(amount), _blank(currency), _blank(kind), _blank(balance),
            _blank(pending), decoded(extra), _blank(row_id))


@artifact_processor
def google_wallet_stored_value_transactions(context):
    return _table(context, (('Time', 'datetime'), 'Card ID', 'Transaction ID', 'Amount (as stored)', 'Currency',
                            'Type (as stored)', 'Remaining Balance (as stored)', 'Upload Pending (as stored)',
                            'Additional Data Decoded (as stored)', 'Row ID'), 1,
                  _plain('se_transactions', ('transaction_time_ms', 'card_id', 'transaction_id', 'amount', 'currency',
                                             'type', 'remaining_balance', 'upload_pending', 'additional_data', '_id')),
                  _stored_value)


def _smart_tap(row):
    stamp, merchant, merchant_id, valuable, service, tap, terminal, place, counter, row_id = row
    return (_utc(stamp), _blank(merchant), _blank(merchant_id), _blank(valuable), _blank(service), _hex(tap or b''),
            _hex(terminal or b''), _hex(place or b''), _blank(counter), _blank(row_id))


@artifact_processor
def google_wallet_smart_taps(context):
    return _table(context, (('Time', 'datetime'), 'Merchant Name', 'Merchant ID', 'Pass ID', 'Service ID',
                            'Tap ID (hex)', 'Terminal ID (hex)', 'Location ID (hex)', 'Transaction Counter',
                            'Row ID'), 1,
                  _plain('smart_tap_history', ('tap_time_millis', 'merchant_name', 'merchant_id', 'valuable_id',
                                               'service_id', 'tap_id', 'terminal_id', 'location_id',
                                               'transaction_counter', '_id')), _smart_tap)


def _pass(row):
    synced, valuable, class_id, category, vertical, counter, external, proto, row_id = row
    return (_utc(synced), _blank(valuable), _blank(class_id), _blank(category), _blank(vertical), _blank(counter),
            _blank(external), decoded(proto), _blank(row_id))


@artifact_processor
def google_wallet_passes(context):
    return _table(context, (('Last Transaction Sync', 'datetime'), 'Pass ID', 'Class ID', 'Category (as stored)',
                            'Vertical (as stored)', 'Transaction Counter', 'External Object ID',
                            'Decoded (as stored)', 'Row ID'), 1,
                  _plain('valuables', ('last_transaction_sync_epoch_time_millis', 'valuable_id', 'class_id',
                                       'category_id', 'vertical_id', 'transaction_counter', 'external_object_id',
                                       'proto', '_id')), _pass)
