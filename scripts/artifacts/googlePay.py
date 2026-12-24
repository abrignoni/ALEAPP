# pylint: disable=W0613
"""Parses Google Pay payments, UPI parties, messages, cached transaction search results, linked accounts and
Autopay mandates.

Two kinds of SQLite database are read, both holding protobuf messages that are decoded without a schema:
the conversation cards (conversation/data.db: payments, UPI parties and messages) and the protocache
databases (table CacheData: search results in financialInferenceConfigs, registered instruments and
mandates in upiConfigs).
"""

__artifacts_v2__ = {
    "get_googlePay_transactions": {
        "name": "Google Pay Transactions",
        "description": "Parses Google Pay UPI payments from its conversation cards (data.db): date, sent or "
                       "received, amount, status, the counterparty's name and UPI ID, the UPI reference and the "
                       "device owner's UPI ID and account.",
        "author": "@prcharan592",
        "creation_date": "2026-09-28",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Owner is the payer of a card read as sent and the payee of a card read as received. The "
                 "contributor reads that side as the account the database belongs to. Bill and recharge cards are "
                 "read as sent. Transaction Date is the transaction's own time; when the card carries "
                 "none it is the card's creation time. Both are read as Unix milliseconds in UTC; that reading "
                 "comes from the contributor's data and has no app source. Counterparty Name at Bank is a second name the card stores "
                 "with the UPI ID, read by the contributor as the name the UPI ID is registered to; it can differ "
                 "from the name Google Pay showed. Status names state codes 10, 9, 6, 14 and 2 by what the app "
                 "showed beside them in the data the contributor worked from; any other code is reported as "
                 "Unknown with the code as stored. The field mapping comes from that data and has not been "
                 "checked against an independent sample. The test fixture is synthetic. "
                 "A data.db with a pending rollback journal is read through scripts/sqlite_journal.py. SQLite rolls the "
                 "journal back on a temporary copy, which is used only if SQLite restored pages to it and it passes "
                 "SQLite's integrity check. Its rows are the state before the unfinished write only when the journal "
                 "belongs to the file's last write, which the integrity check does not establish. Otherwise the file as "
                 "found is used if it passes, with the journal ignored; it can hold part of an unfinished write, and its "
                 "rows are not marked in the report. The database is not read if neither passes. The run log names "
                 "which. The shared reader was exercised on constructed test databases only (rollback, read as found, "
                 "refused); through this artifact, rollback and refused were exercised. No file matched on the four "
                 "images run (dragna_pixel9a_a16, russell_a14, hickman_a13, russell_pixel6a_a13), and the path "
                 "listings of 30 registered Android images hold no conversation/data.db for this package.",
        "paths": ('*/com.google.android.apps.nbu.paisa.user/files/.mfca/sessions/*/conversation/data.db*',),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "get_googlePay_upi_ids": {
        "name": "Google Pay UPI IDs",
        "description": "Parses the UPI IDs named in Google Pay's conversation cards (data.db): the card's "
                       "poster, the conversation's other end (a person or a merchant) and both ends of a "
                       "payment, with the name "
                       "most often shown, the name at the bank, the masked phone, how many cards name it and how "
                       "many distinct payments those cards hold.",
        "author": "@prcharan592",
        "creation_date": "2026-09-29",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Device Owner is Yes for a UPI ID the owner paid from or was paid into, or that posted a payment "
                 "card as the owner's side. Name at Bank is a second name the card stores with the UPI ID, read "
                 "by the contributor as the name it is registered to. First and Last Seen are the times of the "
                 "first and last card that names it, not of a payment, read as Unix milliseconds in UTC; that reading "
                 "comes from the contributor's data and has no app source. The field mapping has not been checked "
                 "against an independent sample. "
                 "A data.db with a pending rollback journal is read through scripts/sqlite_journal.py. SQLite rolls the "
                 "journal back on a temporary copy, which is used only if SQLite restored pages to it and it passes "
                 "SQLite's integrity check. Its rows are the state before the unfinished write only when the journal "
                 "belongs to the file's last write, which the integrity check does not establish. Otherwise the file as "
                 "found is used if it passes, with the journal ignored; it can hold part of an unfinished write, and its "
                 "rows are not marked in the report. The database is not read if neither passes. The run log names "
                 "which. The shared reader was exercised on constructed test databases only (rollback, read as found, "
                 "refused); through this artifact, rollback and refused were exercised. No file matched on the four "
                 "images run (dragna_pixel9a_a16, russell_a14, hickman_a13, russell_pixel6a_a13), and the path "
                 "listings of 30 registered Android images hold no conversation/data.db for this package.",
        "paths": ('*/com.google.android.apps.nbu.paisa.user/files/.mfca/sessions/*/conversation/data.db*',),
        "output_types": "standard",
        "artifact_icon": "users",
    },
    "get_googlePay_messages": {
        "name": "Google Pay Messages",
        "description": "Parses the text messages among Google Pay's conversation cards (data.db): the card's time, "
                       "who posted it, the conversation's other end and the text.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per conversation card whose body carries field 207, read as a text message because, "
                 "on the sample, its first subfield held the text the conversation showed. No app source names"
                 " the field. Cards for payments, bills, rewards and games are not messages and are left to "
                 "the other artifacts or left out. Message Time is the card_creation_timestamp column, read as"
                 " Unix milliseconds in UTC, a reading with no app source; whether it is the time the message "
                 "was sent or received is not established. Direction is derived, not stored. The device "
                 "owner's actor ID is taken from the payment cards of the same database: it is the poster of a"
                 " card whose poster's UPI ID is also the UPI ID on the owner's side of that payment. "
                 "Direction is Sent when the message's poster is that owner, Received when the poster is the "
                 "conversation's other end, and blank for any other poster, for a card with no poster and when"
                 " no payment card names the owner. LAVA's conversation view shows every row that is not Sent "
                 "as received, so a blank Direction looks received there: check the Direction column. On the "
                 "sample discover/data.db held 18 entity rows with several member names, read here as groups. "
                 "None of their IDs was found in the conversation or conversation_card tables, so no group "
                 "message was identified and how a group's cards are stored is not known; a group message may "
                 "have a blank Direction. Message Code is the second subfield as stored; on the sample it was "
                 "1 on every Received row and 2 on every Sent row, and no source names its values. Posted By "
                 "and Conversation With are the names the card stores for each and are blank when the card "
                 "stores none. Session is the folder under sessions that holds the database; the sample had "
                 "one, so Session held one value. Conversation Key is the database's path in the extraction "
                 "and the Conversation ID together (the Card ID when there is no Conversation ID), so that one"
                 " ID in two sessions is not shown as one conversation. Not parsed, in the app data this "
                 "module was written from: the reward, game and bill-reminder cards in the same table; the "
                 "contacts and entities, groups included, in discover/data.db and the cached people searches "
                 "in conversationConfigs; reward/data.db, subscription/data.db and the notification inbox, "
                 "which held promotional or app-supplied content on the sample; the protoDataStore .pb files, "
                 "which hold account and settings state; and the NPCI vault files in shared_prefs, whose "
                 "values were not decoded. Field mapping was done against one private sample, where it "
                 "produced rows; no sample data is recorded for it and no other sample has been run. The test "
                 "fixture is synthetic. A data.db with a pending rollback journal is read through "
                 "scripts/sqlite_journal.py as the Transactions artifact describes.",
        "paths": ('*/com.google.android.apps.nbu.paisa.user/files/.mfca/sessions/*/conversation/data.db*',),
        "output_types": "standard",
        "artifact_icon": "message-square",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "conversationLabelColumn": "Conversation With",
                "textColumn": "Text",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Message Time",
                "senderColumn": "Posted By",
            }
        },
    },
    "get_googlePay_cached_search_transactions": {
        "name": "Google Pay Cached Search Transactions",
        "description": "Parses the transaction entries in Google Pay's cached transaction search results "
                       "(financialInferenceConfigs protocache data.db): time, direction, amount, the name shown "
                       "and the transaction and card IDs.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "These rows come from a cache of search results, not from the conversation cards, and the "
                 "same payment can also be a row of Google Pay Transactions: do not add the two tables "
                 "together. In Conversation Cards says Yes when the entry's Transaction ID is the ID of a "
                 "payment card with an amount in the same session's conversation/data.db and No when that "
                 "database was read and no such card was found. It is blank when the entry has no Transaction "
                 "ID, that database was not found or its cards could not be read; only the last is written to "
                 "the run log. An entry is reported once per Card ID however many cached results hold it. One "
                 "with no Card ID is matched by its Transaction ID, or by its time, amount and name when it "
                 "has neither. Cached Results counts the cached results that hold the entry and Last Cached is"
                 " the latest write_ms among them, read as Unix milliseconds in UTC, a reading with no app "
                 "source. A cache row is one stored search result, so the table is not a transaction history, "
                 "and a payment missing from it does not show that it was not made. Transaction Time is the "
                 "entry's own seconds and nanoseconds, read as Unix time in UTC, a reading with no app source."
                 " Direction names field 6 as 1 Sent and 2 Received and is blank when the field is absent or "
                 "holds any other code. That naming has no app source: on the sample all 150 entries with 1 "
                 "that linked to a payment card linked to one the Transactions artifact reads as sent, and all"
                 " 30 with 2 to one it reads as received. It is the reverse of the numbering of the card's own"
                 " direction code. Currency was INR on every row of the sample. Amount Style Code is a code "
                 "stored with the amount, reported as stored; no source names the field or its values. "
                 "Transaction ID is read from the first field of the entry's base64 payment reference and is "
                 "blank when the entry has none or it does not decode to an all-digit ID. Card ID is the ID "
                 "stored in the search entry; whether it matches the Card ID of the other Google Pay tables is"
                 " not established. No UPI ID, UPI reference or bank account was seen in the entries of the "
                 "sample. The search text and filters in the cache key are not reported. Session is the folder"
                 " under sessions that holds the database; the sample had one, so Session held one value. "
                 "Field mapping was done against one private sample, where it produced rows; no sample data is"
                 " recorded for it and no other sample has been run. The test fixture is synthetic. A data.db "
                 "with a pending rollback journal is read through scripts/sqlite_journal.py as the "
                 "Transactions artifact describes.",
        "paths": (
            '*/com.google.android.apps.nbu.paisa.user/files/.mfca/sessions/*/financialInferenceConfigs/protocache/data.db*',
            '*/com.google.android.apps.nbu.paisa.user/files/.mfca/sessions/*/conversation/data.db*',
        ),
        "output_types": "standard",
        "artifact_icon": "search",
    },
    "get_googlePay_linked_accounts": {
        "name": "Google Pay Linked Accounts",
        "description": "Parses the payment instruments in Google Pay's cached list of registered instruments "
                       "(upiConfigs protocache data.db): type, bank, masked account, UPI ID, holder name, IFSC "
                       "and phone number.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per Instrument ID and UPI ID in the cache rows named "
                 "proto_cache.get_all_registered_instruments. An account the cache lists as several "
                 "instruments, each with its own UPI ID, has a row for each; only the first UPI ID of an entry"
                 " is read. Rows come from every cached copy of the list. List Cached is the write time "
                 "(write_ms, read as Unix milliseconds in UTC, a reading with no app source) of the latest "
                 "copy that holds the row, so a row with an older time than the others may not be in the "
                 "latest list. It does not show when an account was added or removed. Account is the masked "
                 "number as stored and Last Digits a shorter label stored beside it. Bank Code is a short code"
                 " stored with the instrument. Phone Number is the number stored with the account, or with the"
                 " balance when the account has none; whose number it is has no source. Type is the label the "
                 "app stores, such as a savings account or a credit card. Related Instrument ID is field 8 of "
                 "the entry's field 10004; on the sample it was the Instrument ID of another row and the "
                 "entry's Type was a UPI Lite balance, and what the link means has no source. Session is the "
                 "folder under sessions that holds the database. The sample had one session, and Session, List"
                 " Cached and Phone Number each held one value on it. The artifact has no timeline output "
                 "because its only time is the cache write. Field mapping was done against one private sample,"
                 " where it produced rows; no sample data is recorded for it and no other sample has been run."
                 " The test fixture is synthetic. A data.db with a pending rollback journal is read through "
                 "scripts/sqlite_journal.py as the Transactions artifact describes.",
        "paths": ('*/com.google.android.apps.nbu.paisa.user/files/.mfca/sessions/*/upiConfigs/protocache/data.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "credit-card",
    },
    "get_googlePay_autopay_mandates": {
        "name": "Google Pay Autopay Mandates",
        "description": "Parses the UPI Autopay mandates in Google Pay's cached mandate list and cached mandate "
                       "details (upiConfigs protocache data.db): merchant, payee UPI ID, limit, status line and, "
                       "where the details are cached, the dates, payment method and reference numbers.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-23",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per mandate in the cache rows named proto_cache.list_mandates. Rows come from every "
                 "cached copy of the list. List Cached is the write time (write_ms, read as Unix milliseconds "
                 "in UTC, a reading with no app source) of the latest copy that holds the mandate, so a row "
                 "with an older time than the others may not be in the latest list. Merchant, Payee UPI ID, "
                 "Frequency, Status and Last Activity are lines the list stores, reported as stored. Last "
                 "Activity, when present, is the app's own sentence and holds a date with no time zone stated."
                 " Limit and Currency are read from the amount inside the limit line and Limit Qualifier is "
                 "the words before it, or the whole line when no amount is found. Start Date, End Date, "
                 "Payment Method, Unique Autopay Number, Merchant Reference and Description are filled only "
                 "for a mandate whose details are also cached (proto_cache.get_mandate) and are blank "
                 "otherwise; on the sample 13 of 57 mandates had them. They are found by their English labels "
                 "(Start date, End date, Payment method, Unique Autopay number, Merchant reference ID, "
                 "Notes/description), so details cached in another language stay blank. Start Date and End "
                 "Date are read as Unix milliseconds in UTC, a reading with no app source; the app formats "
                 "them as dates. On the sample 8 of the 13 starts were at 00:00 UTC, 4 at 18:30 UTC and 1 at "
                 "another time, so the date the app showed can be a day off the UTC date. A row shows that the"
                 " app listed the mandate; a payment named in Status or Last Activity is the app's own text "
                 "and was not checked against a payment record. Session is the folder under sessions that "
                 "holds the database; the sample had one, so Session and List Cached each held one value, and "
                 "on it Currency was INR and Limit Qualifier was Up to on every row. The artifact has no "
                 "timeline output because the one time every row has is the cache write. Field mapping was "
                 "done against one private sample, where it produced rows; no sample data is recorded for it "
                 "and no other sample has been run. The test fixture is synthetic. A data.db with a pending "
                 "rollback journal is read through scripts/sqlite_journal.py as the Transactions artifact "
                 "describes.",
        "paths": ('*/com.google.android.apps.nbu.paisa.user/files/.mfca/sessions/*/upiConfigs/protocache/data.db*',),
        "output_types": ["html", "tsv", "lava"],
        "artifact_icon": "repeat",
    },
}

import base64
import binascii
import datetime
import html
import os
import re
import sqlite3

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.sqlite_journal import UnsoundDatabaseError, read_sqlite_with_rollback

#: The state codes, each named by what the card shows beside it.
STATES = {
    10: 'Completed',  # the completed-payment mark
    9: 'Failed',      # the red cross, "Payment failed. Insufficient bank balance.", "Invalid UPI PIN"
    6: 'Failed',
    14: 'Declined',   # a request turned down or left to lapse
    2: 'Pending',     # "action required": a request not yet answered
}
#: Which way the money went, from the device owner's side (payment field 13).
DIRECTIONS = {1: 'Received', 2: 'Sent'}

_CARD = 2
_PAYMENT, _BILL_PAYMENT = 50, 54
#: In a payment: the transaction, the note, the transaction as last updated,
#: the UPI leg, and the direction.
_TXN, _NOTE, _LATEST, _UPI, _DIRECTION = 1, 2, 6, 7, 13
#: In a transaction.
_ID, _TIME_MS, _AMOUNT, _STATE, _OTHER_END, _PROBLEM = 1, 2, 3, 5, 9, 14
#: In the UPI leg: the reference number, then payer and payee, each an account
#: at field 10000 holding its UPI ID, masked account number, name, bank and app.
_REFERENCE, _PAYER, _PAYEE, _ACCOUNT = 1, 4, 5, 10000
_VPA, _ACCOUNT_NO, _HOLDER, _BANK, _APP = 1, 2, 4, 6, 8
#: The line the card shows: "To <name>", "From <name>", "Self transfer", "<merchant> requested money from you".
_HEADLINE = (75, 1, 1, 2)
#: Who posted the card (2.6) and the conversation's other end (2.81): a person's profile at .8 - name 1,
#: masked phone 3, UPI instrument 5.1 (UPI ID 1, name at the bank 3) - or a merchant at 2.81.10.
#: A request turns both round (_owner_from_poster).
_SENDER, _PEER = (_CARD, 6, 8), (_CARD, 81, 8)
_MERCHANT = (_CARD, 81, 10)
#: A profile outside the card body that some cards carry (an extension field).
_EXTRA_PROFILE = (364499449, 3, 8)


def _varint(buf, at):
    """(value, next offset) of the varint at ``at``; raises ValueError when it runs off the end."""
    value, shift = 0, 0
    while True:
        if at >= len(buf) or shift > 63:
            raise ValueError("truncated varint")
        byte = buf[at]
        value |= (byte & 0x7F) << shift
        at += 1
        if not byte & 0x80:
            return value, at
        shift += 7


def message(buf):
    """{field number: [values]} of one protobuf message, or None when ``buf`` is not a whole one.

    Varints and fixed-width fields come back as ints, length-delimited fields as
    bytes. Whether those bytes are text or a nested message is decided by what
    the field is known to hold, never guessed from the bytes: a short string
    such as a biller's name also parses as a valid message.
    """
    if isinstance(buf, dict):
        return buf
    if not isinstance(buf, (bytes, bytearray, memoryview)):
        return None
    buf, at, out = bytes(buf), 0, {}
    try:
        while at < len(buf):
            key, at = _varint(buf, at)
            field, wire = key >> 3, key & 7
            if field == 0:
                return None
            if wire == 0:
                value, at = _varint(buf, at)
            elif wire in (1, 5):
                width = 8 if wire == 1 else 4
                value, at = int.from_bytes(buf[at:at + width], 'little'), at + width
            elif wire == 2:
                size, at = _varint(buf, at)
                value, at = buf[at:at + size], at + size
            else:
                return None
            if at > len(buf):
                return None
            out.setdefault(field, []).append(value)
    except ValueError:
        return None
    return out


def _sub(msg, *path):
    """The message at ``path`` (the first at each level), parsed; {} when any step is missing."""
    msg = message(msg) or {}
    for field in path:
        values = msg.get(field)
        msg = (message(values[0]) or {}) if values else {}
    return msg


def _value(msg, *path):
    values = _sub(msg, *path[:-1]).get(path[-1])
    return values[0] if values else None


def _int(msg, *path):
    value = _value(msg, *path)
    return value if isinstance(value, int) else None


def _text(msg, *path):
    value = _value(msg, *path)
    if not isinstance(value, bytes):
        return ''
    try:
        return value.decode('utf-8').strip()
    except UnicodeDecodeError:
        return ''


def _money(amount):
    """(amount, currency) of a google.type.Money: units plus nanos, to the paisa."""
    if not amount:
        return '', ''
    units, nanos = _int(amount, 2) or 0, _int(amount, 3) or 0
    if units >= 1 << 63:
        units -= 1 << 64      # int64 on the wire
    if nanos >= 1 << 63:
        nanos -= 1 << 64      # int32, sign-extended to ten bytes
    return round(units + nanos / 1e9, 2), _text(amount, 1)


def _utc(ms):
    try:
        if ms is None:
            return ''
        return datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _committed_rows(path, query):
    """The rows of ``query``, read through scripts/sqlite_journal.py.

    A database with a hot journal, left by a write the app was part-way through
    when the phone was imaged, is read through scripts/sqlite_journal.py, which
    rolls the unfinished write back on a temporary copy when that copy passes the
    integrity check, else reads the file as found with the journal ignored. A
    database neither state makes sound gives no rows, and the run log says so.
    """
    try:
        rows, _journal = read_sqlite_with_rollback(
            path, lambda db: db.execute(query).fetchall(), f'Google Pay: {path}')
    except UnsoundDatabaseError as exc:
        logfunc(f'Google Pay: {path} not read: {exc}')
        return []
    return rows if rows is not None else []


def _tables(path):
    return {name for (name,) in _committed_rows(path, "SELECT name FROM sqlite_master WHERE type='table'")}


def _payment(card):
    """(transaction, UPI leg, direction code, note) of a payment or bill card, or None for any other card."""
    body = _sub(card, _CARD)
    if _PAYMENT in body:
        payment = _sub(body, _PAYMENT)
        txn = _sub(payment, _LATEST, _TXN) or _sub(payment, _TXN)
        return txn, _sub(payment, _UPI, 2), _int(payment, _DIRECTION), _text(payment, _NOTE, 1)
    if _BILL_PAYMENT in body:
        # A bill or a recharge: always paid out.
        return _sub(body, _BILL_PAYMENT, 1, 2, 1), _sub(body, _BILL_PAYMENT, 2, 1, 2), 2, ''
    return None


def _leg_owner(blob):
    """Returns the device owner's UPI ID identified from a payment card."""
    found = _payment(blob)
    if found is None:
        return ''
    _txn, leg, direction_code, _note = found
    side = {'Sent': _PAYER, 'Received': _PAYEE}.get(DIRECTIONS.get(direction_code, ''))
    return _text(leg, side, _ACCOUNT, _VPA) if side else ''


def _leg_owners(cards):
    """Every owner's UPI ID the UPI legs of these (card_id, blob, ...) rows name, lower-cased."""
    return {v.lower() for v in (_leg_owner(row[1]) for row in cards) if v}


def _other_ends(blob, txn, leg, direction):
    """Every UPI ID the card gives the payment's other end - its profile, its side of the UPI leg - and the
    conversation's other end (a person at 2.81.8, a merchant at 2.81.10), lower-cased."""
    vpas = {_text(i, 1) for path in ((txn, _OTHER_END, 8, 5, 1), (blob, *_PEER, 5, 1)) for i in _every(*path)}
    vpas |= set(map(_as_text, _every(blob, *_MERCHANT, 5, 1)))
    side = {'Sent': _PAYEE, 'Received': _PAYER}.get(direction)
    if side:
        vpas.add(_text(leg, side, _ACCOUNT, _VPA))
    return {v.lower() for v in vpas if v}


def _owner_from_poster(blob, txn, leg, direction, leg_owners):
    """The card poster's UPI ID (2.6.8) when the poster is the device owner, else ''."""
    poster = _text(blob, *_SENDER, 5, 1, 1)
    if not poster or poster.lower() in _other_ends(blob, txn, leg, direction):
        return ''
    if direction == 'Sent':
        return '' if 'requested' in _text(blob, _CARD, *_HEADLINE).lower() else poster
    return poster if direction == 'Received' and poster.lower() in leg_owners else ''


def _row(card_id, blob, created_ms, leg_owners=frozenset()):
    found = _payment(blob)
    if found is None:
        return None
    txn, leg, direction_code, note = found
    amount, currency = _money(_sub(txn, _AMOUNT))
    if amount == '':
        return None
    direction = DIRECTIONS.get(direction_code, '')
    payer, payee = _sub(leg, _PAYER, _ACCOUNT), _sub(leg, _PAYEE, _ACCOUNT)
    owner, other = {'Sent': (payer, payee), 'Received': (payee, payer)}.get(direction, ({}, {}))

    # The other end as Google Pay shows it: a person with their UPI ID, or a merchant.
    person = _sub(txn, _OTHER_END, 8)
    instrument = _sub(person, 5, 1)
    name = _text(person, 1) or _text(txn, _OTHER_END, 10, 1) or _text(other, _HOLDER)
    merchant_vpa = _text(blob, *_MERCHANT, 5, 1) if name and _text(blob, *_MERCHANT, 1) == name else ''
    owner_vpa = _text(owner, _VPA) or _owner_from_poster(blob, txn, leg, direction, leg_owners)
    state = _int(txn, _STATE, 1)
    problem = re.sub(r'<[^>]+>', '', _text(txn, _PROBLEM, 3, 7)).strip() or _text(txn, _PROBLEM, 3, 5)
    txn_id = _int(txn, _ID)
    reference = _text(leg, _REFERENCE)
    row = (
        _utc(_int(txn, _TIME_MS) or created_ms), direction, amount, currency,
        STATES.get(state, f'Unknown ({state})' if state is not None else ''),
        name, _text(instrument, 1) or _text(other, _VPA) or merchant_vpa,
        _text(instrument, 3) or _text(other, _HOLDER),
        _text(instrument, 5) or _text(other, _APP), _text(other, _ACCOUNT_NO), _text(other, _BANK),
        _text(blob, _CARD, *_HEADLINE), note, problem, reference,
        owner_vpa, _text(owner, _ACCOUNT_NO), _text(owner, _BANK),
        state if state is not None else '', str(txn_id) if txn_id is not None else '', card_id,
    )
    # Which of two cards for one payment to keep: the one with the reference
    # number, then the one in the payment's own conversation rather than its
    # ":original_peer" copy.
    rank = (bool(reference), not str(card_id).endswith(':original_peer'))
    return row, txn_id, rank


@artifact_processor
def get_googlePay_transactions(context):
    files_found = unique_files(context)
    by_payment = {}
    sources = []
    for file_found in files_found:
        file_found = str(file_found)
        if os.path.basename(file_found) != 'data.db':
            continue  # -journal, -wal, -shm
        if 'conversation_card' not in _tables(file_found):
            continue
        sources.append(file_found)
        rows = _committed_rows(file_found, '''
            SELECT card_id, paisa_conversation_card, card_creation_timestamp
            FROM conversation_card
            ORDER BY card_creation_timestamp
        ''')
        owners = _leg_owners(rows)
        for card_id, blob, created_ms in rows:
            got = _row(card_id, blob, created_ms, owners)
            if got is None:
                continue
            row, txn_id, rank = got
            key = (file_found, txn_id if txn_id is not None else card_id)
            if key not in by_payment or rank > by_payment[key][1]:
                by_payment[key] = (row, rank)

    data_headers = (
        ('Transaction Date', 'datetime'), 'Direction', 'Amount', 'Currency', 'Status',
        'Counterparty', 'Counterparty UPI ID', 'Counterparty Name at Bank', 'Counterparty UPI App',
        'Counterparty Account', 'Counterparty Bank', 'Description', 'Note', 'Failure Reason', 'UPI Reference',
        'Owner UPI ID', 'Owner Account', 'Owner Bank', 'Status Code', 'Transaction ID', 'Card ID',
    )
    return data_headers, [row for row, _rank in by_payment.values()], '\n'.join(sources)


def _masked_phone(profile):
    """"+91 ******1234" from a profile's masked phone (field 3: country code, masked number)."""
    number = _text(profile, 3, 2)
    code = _text(profile, 3, 1)
    return f'+{code} {number}' if number and code else number


def _every(msg, *path):
    """Every value at ``path``, through repeated fields: a person can hold several UPI instruments."""
    level = [msg]
    for field in path:
        level = [v for m in level for v in (message(m) or {}).get(field, [])]
    return level


def _as_text(value):
    try:
        return value.decode('utf-8').strip() if isinstance(value, bytes) else ''
    except UnicodeDecodeError:
        return ''


def _parties(blob):
    """(UPI ID, name shown, name at the bank, masked phone, kind) of each party a card names.

    The card's poster, the conversation's other end (a person or a merchant), a profile in the extension
    field, the payment's other end and both ends of its UPI leg - each UPI instrument of each. Only a UPI
    ID the card holds as a whole field is read, never one inside a line of text.
    """
    out = []
    people = [p for path in (_SENDER, _PEER, _EXTRA_PROFILE) for p in _every(blob, *path)]
    found = _payment(blob)
    if found is not None:
        people += _every(found[0], _OTHER_END, 8)
    for profile in people:
        name, phone = _text(profile, 1), _masked_phone(profile)
        for instrument in _every(profile, 5, 1):
            vpa = _text(instrument, 1)
            if vpa:
                out.append((vpa, name, _text(instrument, 3), phone, 'Person'))
    for shop in _every(blob, *_MERCHANT):
        for vpa in map(_as_text, _every(shop, 5, 1)):
            if vpa:
                out.append((vpa, _text(shop, 1), '', '', 'Merchant'))
    if found is not None:
        for side in (_PAYER, _PAYEE):
            account = _sub(found[1], side, _ACCOUNT)
            if _text(account, _VPA):
                out.append((_text(account, _VPA), '', _text(account, _HOLDER), '', ''))
    return out


def _owners(blob, leg_owners=frozenset()):
    """Returns UPI IDs identified as belonging to the device owner."""
    found = _payment(blob)
    if found is None:
        return set()
    txn, leg, direction_code, _note = found
    owned = {_leg_owner(blob), _owner_from_poster(blob, txn, leg, DIRECTIONS.get(direction_code, ''), leg_owners)}
    return {v.lower() for v in owned if v}


@artifact_processor
def get_googlePay_upi_ids(context):
    """One row per UPI ID the conversation cards name, including those no payment names."""
    files_found = unique_files(context)
    data_list = []
    sources = []
    for file_found in files_found:
        file_found = str(file_found)
        if os.path.basename(file_found) != 'data.db':
            continue  # -journal, -wal, -shm
        if 'conversation_card' not in _tables(file_found):
            continue
        seen, owners = {}, set()
        cards = _committed_rows(file_found, '''
                SELECT card_id, paisa_conversation_card, card_creation_timestamp
                FROM conversation_card ORDER BY card_creation_timestamp''')
        leg_owners = _leg_owners(cards)
        for card_id, blob, created_ms in cards:
            found = _payment(blob)
            txn_id = _int(found[0], _ID) if found is not None else None
            owners |= _owners(blob, leg_owners)
            for vpa, name, bank_name, phone, kind in _parties(blob):
                entry = seen.setdefault(vpa.lower(), {
                    'vpa': vpa, 'names': {}, 'bank_names': {}, 'phones': {}, 'kinds': set(), 'cards': set(),
                    'payments': set(),
                    'first': created_ms if isinstance(created_ms, int) and created_ms > 0 else None,
                    'last': created_ms if isinstance(created_ms, int) and created_ms > 0 else None})
                for key, value in (('names', name), ('bank_names', bank_name), ('phones', phone)):
                    if value:
                        entry[key][value] = entry[key].get(value, 0) + 1
                if kind:
                    entry['kinds'].add(kind)
                entry['cards'].add(card_id)
                if txn_id is not None:
                    entry['payments'].add(txn_id)
                if isinstance(created_ms, int) and created_ms > 0:
                    if entry['first'] is None:
                        entry['first'] = created_ms
                    else:
                        entry['first'] = min(entry['first'], created_ms)
                    if entry['last'] is None:
                        entry['last'] = created_ms
                    else:
                        entry['last'] = max(entry['last'], created_ms)

        def most(counts):
            return max(counts.items(), key=lambda kv: (kv[1], kv[0]))[0] if counts else ''
        rows = [(
            _utc(e['last']), _utc(e['first']), e['vpa'], most(e['names']), most(e['bank_names']),
            most(e['phones']), 'Merchant' if 'Merchant' in e['kinds'] else 'Person' if e['kinds'] else '',
            'Yes' if key in owners else '', len(e['cards']), len(e['payments']),
        ) for key, e in seen.items()]
        if rows:
            sources.append(file_found)
        data_list.extend(sorted(rows, key=lambda r: str(r[0]), reverse=True))

    data_headers = (
        ('Last Seen', 'datetime'), ('First Seen', 'datetime'), 'UPI ID', 'Name', 'Name at Bank', 'Masked Phone',
        'Kind', 'Device Owner', 'Cards', 'Payments',
    )
    return data_headers, data_list, '\n'.join(sources)


# --- Messages, cached search results, linked accounts and Autopay mandates ---

#: In a card body: the conversation (its ID at .1), the poster and the other end (each an actor ID at .7),
#: and a text message (the text, then a code).
_CONVERSATION, _POSTER, _OTHER, _CHAT = 4, 6, 81, 207
#: The cache rows read from the protocache databases (table CacheData).
_SEARCH_CACHE = 'financial_inference_engine.unified_search'
_INSTRUMENTS_CACHE = 'proto_cache.get_all_registered_instruments'
_MANDATE_LIST_CACHE = 'proto_cache.list_mandates'
_MANDATE_CACHE = 'proto_cache.get_mandate'
#: Field 6 of a cached search entry. It runs the other way from a payment card's direction code: on the
#: sample every entry with 1 linked to a card read as sent and every entry with 2 to one read as received.
_SEARCH_DIRECTIONS = {1: 'Sent', 2: 'Received'}
#: The labels of the mandate details read, as the app wrote them in English.
_MANDATE_LABELS = ('Start date', 'End date', 'Payment method', 'Unique Autopay number', 'Merchant reference ID',
                   'Notes/description')


def _session(path, depth):
    """The folder under ``sessions`` holding the database ``depth`` folders below it, or ''."""
    parts = re.split(r'[\\/]', str(path))
    if len(parts) > depth + 2 and parts[-depth - 3] == 'sessions':
        return parts[-depth - 2]
    return ''


def _seconds(stamp):
    """A UTC datetime from a (seconds, nanoseconds) message, or ''."""
    seconds = _int(stamp, 1)
    if seconds is None:
        return ''
    try:
        return (datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc)
                + datetime.timedelta(microseconds=(_int(stamp, 2) or 0) // 1000))
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _plain(markup):
    """The text of a line of the app's display markup, tags removed."""
    return html.unescape(re.sub(r'<[^>]+>', '', markup or '')).strip()


def _cache_rows(path, cache_name):
    """(value_data, write_ms) of the rows of one cache, oldest first; [] when the file has no CacheData."""
    if os.path.basename(path) != 'data.db' or 'CacheData' not in _tables(path):
        return []
    return _committed_rows(
        path, f"SELECT value_data, write_ms FROM CacheData WHERE cache_name = '{cache_name}' ORDER BY write_ms")


def _payment_ids(path):
    """The transaction IDs of the payment cards in a conversation database, as text; None when its cards
    could not be read, so that a payment is not reported as missing from cards nobody read."""
    try:
        cards, _journal = read_sqlite_with_rollback(path, lambda db: db.execute(
            'SELECT card_id, paisa_conversation_card, card_creation_timestamp FROM conversation_card').fetchall(),
            f'Google Pay: {path}')
    except sqlite3.Error as exc:
        logfunc(f'Google Pay: conversation cards in {path} not read, In Conversation Cards left blank: {exc}')
        return None
    if cards is None:
        logfunc(f'Google Pay: {path} could not be opened, In Conversation Cards left blank')
        return None
    rows = (_row(*card) for card in cards)
    return {str(row[1]) for row in rows if row is not None and row[1] is not None}


def _owner_ids(cards):
    """The device owner's actor ID(s): the poster of a payment card whose poster's UPI ID is also the UPI ID
    on the owner's side of that payment."""
    ids = set()
    for _card_id, blob, _created_ms in cards:
        poster_vpa = _text(blob, *_SENDER, 5, 1, 1).lower()
        if poster_vpa and poster_vpa == _leg_owner(blob).lower():
            ids.add(_text(blob, _CARD, _POSTER, 7))
    return ids - {''}


def _reference_id(reference):
    """The transaction ID in a base64 payment reference (its first field, all digits), or ''."""
    if not reference:
        return ''
    try:
        raw = base64.urlsafe_b64decode(reference + '=' * (-len(reference) % 4))
    except (binascii.Error, ValueError):
        return ''
    value = _text(raw, 1)
    return value if value.isdigit() else ''


@artifact_processor
def get_googlePay_messages(context):
    """One row per conversation card that holds a text message."""
    data_list = []
    sources = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.basename(file_found) != 'data.db' or 'conversation_card' not in _tables(file_found):
            continue
        sources.append(file_found)
        session = _session(file_found, 1)
        source = context.get_relative_path(file_found).replace('\\', '/')  # one key on every host
        cards = _committed_rows(file_found, """
                SELECT card_id, paisa_conversation_card, card_creation_timestamp
                FROM conversation_card ORDER BY card_creation_timestamp""")
        owner_ids = _owner_ids(cards)
        for card_id, blob, created_ms in cards:
            body = _sub(blob, _CARD)
            if _CHAT not in body:
                continue
            poster_id, other_id = _text(body, _POSTER, 7), _text(body, _OTHER, 7)
            direction = ''
            if poster_id in owner_ids:
                direction = 'Sent'
            elif owner_ids and poster_id and poster_id == other_id:
                direction = 'Received'
            code = _int(body, _CHAT, 2)
            conversation_id = _text(body, _CONVERSATION, 1)
            data_list.append((
                _utc(created_ms), direction, _text(body, _POSTER, 8, 1),
                _text(body, _OTHER, 8, 1) or _text(body, _OTHER, 10, 1), _text(body, _CHAT, 1),
                code if code is not None else '', conversation_id, card_id, session,
                f'{source} | {conversation_id or f"no conversation ID, card {card_id}"}',
            ))

    data_headers = (
        ('Message Time', 'datetime'), 'Direction', 'Posted By', 'Conversation With', 'Text', 'Message Code',
        'Conversation ID', 'Card ID', 'Session', 'Conversation Key',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_googlePay_cached_search_transactions(context):
    """One row per transaction entry in the cached search results, whichever results hold it."""
    files = [str(f) for f in unique_files(context) if os.path.basename(str(f)) == 'data.db']
    # Each session's conversation database, by the session folder's own path.
    conversations = {os.path.dirname(os.path.dirname(f)): f for f in files
                     if os.path.basename(os.path.dirname(f)) == 'conversation'}
    data_list = []
    sources = []
    for file_found in files:
        folder = os.path.dirname(file_found)
        if os.path.basename(folder) != 'protocache' or \
                os.path.basename(os.path.dirname(folder)) != 'financialInferenceConfigs':
            continue
        cached = _cache_rows(file_found, _SEARCH_CACHE)
        if not cached:
            continue
        sources.append(file_found)
        session = _session(file_found, 2)
        conversation = conversations.get(os.path.dirname(os.path.dirname(folder)))
        payment_ids = _payment_ids(conversation) if conversation else None
        if conversation:
            sources.append(conversation)
        entries = {}
        for value, write_ms in cached:
            counted = set()  # one cached result can hold an entry more than once
            for entry in _every(value, 1, 22):
                where = _sub(entry, 13)
                amount, currency = _money(_sub(entry, 5, 2))
                card_id = _text(where, 5)
                txn_id = _reference_id(_text(entry, 7, 3, 1, 8, 1, 1))
                key = card_id or txn_id or (_int(where, 1, 1), _int(where, 1, 2), amount, _text(entry, 1))
                held = entries.setdefault(key, {'count': 0, 'last': None})
                held['count'] += key not in counted
                counted.add(key)
                if isinstance(write_ms, int) and (held['last'] is None or write_ms >= held['last']):
                    held['last'] = write_ms
                style = _int(entry, 5, 9, 1)
                in_cards = ''
                if txn_id and payment_ids is not None:
                    in_cards = 'Yes' if txn_id in payment_ids else 'No'
                held['row'] = (
                    _seconds(_sub(where, 1)), _SEARCH_DIRECTIONS.get(_int(entry, 6), ''), amount, currency,
                    _text(entry, 1), style if style is not None else '', in_cards, txn_id, card_id)
        rows = [e['row'] + (_utc(e['last']), e['count'], session) for e in entries.values()]
        data_list.extend(sorted(rows, key=lambda r: str(r[0])))

    data_headers = (
        ('Transaction Time', 'datetime'), 'Direction', 'Amount', 'Currency', 'Name Shown', 'Amount Style Code',
        'In Conversation Cards', 'Transaction ID', 'Card ID', ('Last Cached', 'datetime'), 'Cached Results',
        'Session',
    )
    return data_headers, data_list, '\n'.join(sources)


def _phone(number):
    """"+91 9876543210" from a (country code, number) message, or ''."""
    code, national = _int(number, 1), _int(number, 2)
    if national is None:
        return ''
    return f'+{code} {national}' if code is not None else str(national)


@artifact_processor
def get_googlePay_linked_accounts(context):
    """One row per registered instrument and UPI ID in the cached list."""
    data_list = []
    sources = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        cached = _cache_rows(file_found, _INSTRUMENTS_CACHE)
        if not cached:
            continue
        sources.append(file_found)
        session = _session(file_found, 2)
        seen = {}
        for value, write_ms in cached:
            for instrument in _every(value, 1):
                account, balance = _sub(instrument, 10000), _sub(instrument, 10004)
                instrument_id, related = _int(instrument, 1), _int(balance, 8)
                vpa = _text(account, 3)
                seen[(instrument_id, vpa.lower())] = (
                    _utc(write_ms), _text(instrument, 13), _text(account, 11, 1), _text(instrument, 4),
                    _text(account, 2), _text(instrument, 3), vpa, _text(instrument, 6), _text(account, 10),
                    _phone(_sub(account, 1)) or _phone(_sub(balance, 6)),
                    str(instrument_id) if instrument_id is not None else '',
                    str(related) if related is not None else '', session)
        data_list.extend(seen.values())

    data_headers = (
        ('List Cached', 'datetime'), 'Type', 'Bank', 'Bank Code', 'Account', 'Last Digits', 'UPI ID', 'Holder Name',
        'IFSC', 'Phone Number', 'Instrument ID', 'Related Instrument ID', 'Session',
    )
    return data_headers, data_list, '\n'.join(sources)


def _labelled(msg, found=None, depth=0):
    """{label: value markup} of every (label, value) pair of display markup at any depth of ``msg``."""
    found = {} if found is None else found
    msg = message(msg)
    if not msg or depth > 16:
        return found
    if set(msg) == {1, 2}:
        label = _as_text(msg[1][0])
        if label.startswith('<font'):
            found.setdefault(_plain(label), _as_text(msg[2][0]))
            return found
    for values in msg.values():
        for value in values:
            if isinstance(value, bytes) and len(value) > 2:
                _labelled(value, found, depth + 1)
    return found


def _markup_time(markup):
    """The UTC time of the first <tstr type="timestamp" value="<ms>"> in a line of markup, or ''."""
    hit = re.search(r'<tstr type="timestamp" value="(\d+)"', markup or '')
    return _utc(int(hit.group(1))) if hit else ''


@artifact_processor
def get_googlePay_autopay_mandates(context):
    """One row per mandate in the cached list, with its cached details where there are any."""
    data_list = []
    sources = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        listed = _cache_rows(file_found, _MANDATE_LIST_CACHE)
        if not listed:
            continue
        sources.append(file_found)
        session = _session(file_found, 2)
        details = {}
        for value, _write_ms in _cache_rows(file_found, _MANDATE_CACHE):
            mandate_id = _text(value, 1, 1)
            if mandate_id:
                details[mandate_id] = _labelled(_sub(value, 6))
        seen = {}
        position = 0
        for value, write_ms in listed:
            for mandate in _every(value, 1, 1, 3):
                position += 1
                line = _sub(mandate, 1)
                mandate_id = _text(mandate, 100, 1, 1)
                limit = _text(line, 4)
                money = re.search(r'units="(-?\d+)" nanos="(-?\d+)" currency="([^"]*)"', limit)
                amount = round(int(money.group(1)) + int(money.group(2)) / 1e9, 2) if money else ''
                detail = details.get(mandate_id, {})
                start, end, method, autopay_number, reference, description = (
                    detail.get(label, '') for label in _MANDATE_LABELS)
                seen[mandate_id or position] = (
                    _utc(write_ms), _markup_time(start), _markup_time(end),
                    _text(line, 1), _text(line, 2), amount, money.group(3) if money else '',
                    _plain(limit.split('<money_view')[0]) if money else _plain(limit), _text(line, 8),
                    _text(line, 6), _text(mandate, 100, 2, 101), _plain(method),
                    _plain(autopay_number), _plain(reference),
                    _plain(description), mandate_id, session)
        data_list.extend(seen.values())

    data_headers = (
        ('List Cached', 'datetime'), ('Start Date', 'datetime'), ('End Date', 'datetime'), 'Merchant',
        'Payee UPI ID', 'Limit', 'Currency', 'Limit Qualifier', 'Frequency', 'Status', 'Last Activity',
        'Payment Method', 'Unique Autopay Number', 'Merchant Reference', 'Description', 'Mandate ID', 'Session',
    )
    return data_headers, data_list, '\n'.join(sources)
