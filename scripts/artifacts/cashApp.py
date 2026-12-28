__artifacts_v2__ = {
    "get_cashApp": {
        "name": "Cash App",
        "description": "Parses the payments Cash App keeps in cash_money.db: five of the times stored for each "
                       "payment (display date, created, captured, paid out, refunded), sender and recipient, amount, "
                       "currency, state and note.",
        "author": "@gforce4n6, @AlexisBrignoni, Claude",
        "creation_date": "2021-10-06",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Copies of one file under different storage paths of the same Android user are combined, and "
                 "a row they share is reported once. One row per row of the payment table. Names and cashtags "
                 "come from the customer table and are blank when the payment's sender or recipient has no row "
                 "there or the row holds none. Display Date is the display_date column; what event it marks is "
                 "not established. Times are converted as Unix time in UTC, with the scale taken from the size "
                 "of the value: every stored time on the listed images has 13 digits and was read as "
                 "milliseconds. The unit is not sourced from the app's code. A stored 0 is shown blank. Role, "
                 "Orientation and Transaction Status are the stored values. Whose role it describes is not "
                 "sourced; on cookbook_a11 the sender ID equals the profile ID and the role names the sender. "
                 "Amount (as stored) is the amount column. Transaction Amount divides it by 100 for USD, GBP, "
                 "CAD, AUD and EUR and is blank for any other currency. That follows the convention Square "
                 "documents for its API "
                 "(https://developer.squareup.com/docs/build-basics/working-with-monetary-amounts, read "
                 "2026-12-21); that this database follows it is not established here. Payment Instrument is "
                 "the instrument display name in the payment's render_data. Database Folder is the name of the "
                 "folder that holds the file, and is blank when that folder is databases. Both layouts occur "
                 "on the listed images. Refunded was empty on the one payment of each listed image.",
        "paths": ('*/com.squareup.cash/databases/cash_money.db*',
                  '*/com.squareup.cash/databases/*/cash_money.db*'),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "cookbook_a11": "Android 11 | com.squareup.cash vc 4250003 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.squareup.cash vc 5560005 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.squareup.cash vc 5610004 | 1 row",
        },
    },
    "cashapp_account": {
        "name": "Cash App - Account",
        "description": "Parses the account profile Cash App keeps in cash_money.db: name, cashtag, the stored "
                       "aliases with their type, address, country and the customer since time.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Copies of one file under different storage paths of the same Android user are combined, and "
                 "a row they share is reported once. One row per row of the profile table. Aliases lists every "
                 "row of the profileAlias table in the same database as type: value, with (verified) added "
                 "when the verified column is 1. Address joins every non-empty length-delimited field of the "
                 "stored address, read as UTF-8, in field number order. Integer fields are left out. What each "
                 "part is was not established. It is populated on cookbook_a11 only. Customer Since is "
                 "converted as Unix time in UTC; the stored value has 13 digits on the listed images and was "
                 "read as milliseconds. Verified Account and Has Passcode are the stored flags shown as Yes or "
                 "No. Database Folder is the name of the folder that holds the file, and is blank when that "
                 "folder is databases.",
        "paths": ('*/com.squareup.cash/databases/cash_money.db*',
                  '*/com.squareup.cash/databases/*/cash_money.db*'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "user",
        "sample_data": {
            "cookbook_a11": "Android 11 | com.squareup.cash vc 4250003 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | com.squareup.cash vc 5560005 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.squareup.cash vc 5610004 | 1 row",
        },
    },
    "cashapp_instruments": {
        "name": "Cash App - Cards, Banks and Balances",
        "description": "Parses the instrument table (cards, bank names and balances, with the stored suffix) and the "
                       "issuedCard table of Cash App's cash_money.db.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-21",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Copies of one file under different storage paths of the same Android user are combined, and "
                 "a row they share is reported once. One row per row of the instrument table and of the "
                 "issuedCard table; Stored In names the table. Type is cash_instrument_type or instrument_type "
                 "as stored. Last Digits is suffix for the instrument table and last_four for the issuedCard "
                 "table. Balance (as stored) is the balance_amount column and Balance divides it by 100 for "
                 "USD, GBP, CAD, AUD and EUR, under the Square API convention "
                 "(https://developer.squareup.com/docs/build-basics/working-with-monetary-amounts, read "
                 "2026-12-21), which is not established for this database. A balance in any other currency is "
                 "shown only as stored. The instrument table has no time column on the listed images, so these "
                 "balances carry no time. Enabled, Activated and Virtual are the flags of the issuedCard table "
                 "and are blank for the other rows. Database Folder is the name of the folder that holds the "
                 "file, and is blank when that folder is databases. hc_pixel8pro_a16 and hc_pixel8pro_a17 have "
                 "an empty instrument table and no issuedCard table. Wallet Address and Cardholder Name were "
                 "empty on all 4 rows of cookbook_a11.",
        "paths": ('*/com.squareup.cash/databases/cash_money.db*',
                  '*/com.squareup.cash/databases/*/cash_money.db*'),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "credit-card",
        "sample_data": {
            "cookbook_a11": "Android 11 | com.squareup.cash vc 4250003 | 4 rows",
            "hc_pixel8pro_a16": "Android 16 | com.squareup.cash vc 5560005 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | com.squareup.cash vc 5610004 | 0 rows",
        },
    },
}

import json
import sqlite3
import struct

from google.protobuf.message import DecodeError

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, decode_protobuf,
                               does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               null_absent_columns)

_DECODE_ERRORS = (DecodeError, ValueError, TypeError, KeyError, IndexError, struct.error)
_TWO_DECIMAL_CURRENCIES = ('USD', 'GBP', 'CAD', 'AUD', 'EUR')


def _databases(context):
    """(path, database folder, Android user) of each cash_money.db.

    A copy of the same file under another storage path is read too when it differs, so
    every caller passes its rows through union_view_rows. A database opened on its own
    has no folder.
    """
    for path, user in user_files(context, 'cash_money.db', keep_differing_views=True):
        parts = context.get_relative_path(path).replace('\\', '/').split('/')
        folder = parts[-2] if len(parts) > 1 else ''
        yield path, '' if folder == 'databases' else folder, user


def _records(context, path, table, query):
    """The rows of a query, or those read before a damaged page stops it."""
    rows = []
    try:
        if does_table_exist_in_db(path, table):
            for row in get_sqlite_db_records(path, null_absent_columns(path, query)):
                rows.append(row)
    except sqlite3.DatabaseError as error:
        logfunc(f'Cash App: {table} of {context.get_relative_path(path)} could be read only in part: {error}')
    return rows


def _time(value):
    return convert_unix_ts_to_utc(value) if value else ''


def _amount(minor_units, currency):
    if isinstance(minor_units, int) and currency in _TWO_DECIMAL_CURRENCIES:
        return f'{minor_units / 100:,.2f}'
    return ''


def _flag(value):
    return {0: 'No', 1: 'Yes'}.get(value, '' if value is None else value)


def _render_data(text):
    """(note, instrument display name) of a payment's render_data JSON."""
    try:
        data = json.loads(text or '{}')
        return data.get('note') or '', (data.get('instrument') or {}).get('display_name') or ''
    except (ValueError, AttributeError) as error:
        logfunc(f'Cash App: could not read a payment\'s render_data: {error}')
        return '', ''


def _address(blob):
    """The text values of the stored address, in field order."""
    if not blob:
        return ''
    try:
        # A field guessed to be a message is read again as bytes: the address holds only text and numbers.
        _values, types = decode_protobuf(blob)
        types = {number: {'type': 'bytes', 'name': ''} if kind.get('type') == 'message' else kind
                 for number, kind in types.items()}
        values, _types = decode_protobuf(blob, types)
    except _DECODE_ERRORS as error:
        logfunc(f'Cash App: could not decode a profile address: {error}')
        return ''
    parts = [value.decode('utf-8', 'replace') for _number, value in
             sorted(values.items(), key=lambda item: int(str(item[0]).split('-', maxsplit=1)[0]))
             if isinstance(value, bytes) and value]
    return ', '.join(parts)


@artifact_processor
def get_cashApp(context):
    file_rows = []
    for path, folder, user in _databases(context):
        data_list = []
        file_rows.append((path, data_list))
        for row in _records(context, path, 'payment', '''
                SELECT payment.display_date, payment.created_at, payment.captured_at, payment.paid_out_at,
                       payment.refunded_at, payment.role, payment.orientation,
                       sender.customer_display_name, payment.sender_id, sender.cashtag,
                       recipient.customer_display_name, payment.recipient_id, recipient.cashtag,
                       payment.amount, payment.amount_currency, payment.state, payment.render_data, payment.token
                FROM payment
                LEFT JOIN customer sender ON sender.customer_id = payment.sender_id
                LEFT JOIN customer recipient ON recipient.customer_id = payment.recipient_id
                ORDER BY payment.display_date DESC'''):
            amount, currency, state, render_data, token = row[13:18]
            note, instrument = _render_data(render_data)
            data_list.append((*(_time(value) for value in row[:5]), *row[5:13], _amount(amount, currency),
                              currency, amount, state, note, instrument, token, folder, user))

    data_headers = (
        ('Display Date', 'datetime'), ('Created', 'datetime'), ('Captured', 'datetime'),
        ('Paid Out', 'datetime'), ('Refunded', 'datetime'), 'Role', 'Orientation',
        'Sender Display Name', 'Sender ID', 'Sender Cashtag',
        'Recipient Display Name', 'Recipient ID', 'Recipient Cashtag',
        'Transaction Amount', 'Currency', 'Amount (as stored)', 'Transaction Status', 'Note',
        'Payment Instrument', 'Payment Token', 'Database Folder', 'Android User')
    return data_headers, union_view_rows(context, file_rows), '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def cashapp_account(context):
    file_rows = []
    for path, folder, user in _databases(context):
        data_list = []
        file_rows.append((path, data_list))
        aliases = '; '.join(
            f'{kind}: {text}' + (' (verified)' if verified == 1 else '')
            for kind, text, verified in _records(
                context, path, 'profileAlias', 'SELECT type, canonical_text, verified FROM profileAlias'))
        for row in _records(context, path, 'profile', '''
                SELECT customer_since, full_name, cashtag, address, country_code, default_currency,
                       is_verified_account, has_passcode, profile_id
                FROM profile'''):
            since, name, cashtag, address, country, currency, verified, passcode, profile_id = row
            data_list.append((_time(since), name, cashtag, aliases, _address(address), country, currency,
                              _flag(verified), _flag(passcode), profile_id, folder, user))

    data_headers = (
        ('Customer Since', 'datetime'), 'Name', 'Cashtag', 'Aliases', 'Address', 'Country',
        'Default Currency', 'Verified Account', 'Has Passcode', 'Profile ID', 'Database Folder', 'Android User')
    return data_headers, union_view_rows(context, file_rows), '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def cashapp_instruments(context):
    file_rows = []
    for path, folder, user in _databases(context):
        data_list = []
        file_rows.append((path, data_list))
        for row in _records(context, path, 'instrument', '''
                SELECT cash_instrument_type, card_brand, suffix, bank_name, display_name,
                       balance_amount, balance_currency, wallet_address
                FROM instrument'''):
            kind, brand, suffix, bank, name, balance, currency, wallet = row
            data_list.append((kind, brand, suffix, bank, name, _amount(balance, currency), currency, balance,
                              wallet, '', '', '', '', 'instrument', folder, user))
        for row in _records(context, path, 'issuedCard', '''
                SELECT instrument_type, last_four, cardholder_name, enabled, activated, is_virtual
                FROM issuedCard'''):
            kind, last_four, holder, enabled, activated, virtual = row
            data_list.append((kind, '', last_four, '', '', '', '', None, '', holder, _flag(enabled),
                              _flag(activated), _flag(virtual), 'issuedCard', folder, user))

    data_headers = (
        'Type', 'Card Brand', 'Last Digits', 'Bank', 'Display Name', 'Balance', 'Currency',
        'Balance (as stored)', 'Wallet Address', 'Cardholder Name', 'Enabled', 'Activated', 'Virtual',
        'Stored In', 'Database Folder', 'Android User')
    return data_headers, union_view_rows(context, file_rows), '\n'.join(path for path, _rows in file_rows)
