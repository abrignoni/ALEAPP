"""Parses Paytm (net.one97.paytm): the payments passbook, payment chats and queued signal events.

Every database here is a Room database in WAL mode, and on the tested device several kept their
recent rows only in the -wal, so the paths take the sidecars and the databases are opened
read-only with the log applied.
"""

__artifacts_v2__ = {
    "get_paytm_passbook": {
        "name": "Paytm Passbook",
        "description": "Parses the payments Paytm lists in its passbook (passbook.db): date, the label the app "
                       "stored (Paid, Sent, Received), amount in rupees, status and type with their stored codes, "
                       "counterparty name and identifier, UPI reference number, order id, tag, remarks, error code and the owner's instrument; "
                       "and rows that only other states of its write-ahead log hold, marked by Record Origin.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-18",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per UthListingEntity row; the instrument columns come from UthInstrumentEntity "
                 "(userInstrumentInfo when that table has none), several instruments joined with '; '. An "
                 "instrument row is matched to a listing row on sourceTxnId only when both store one, and an "
                 "instrument row or userInstrumentInfo entry with no name, identifier or account type is not "
                 "used. Amount "
                 "is in rupees with paise as decimals (a stored 250.5 is 250 rupees 50 paise). Label, Tag and Narration are text the app "
                 "stored for display. Status and Type are labels derived from Status Key and Txn Type, which "
                 "are kept as stored beside them. The amount unit and both label sets were matched by the "
                 "contributor against the app's own exported UPI statement for one test device, not taken "
                 "from vendor documentation: Status Key 2 was on all 10 rows that appear in the statement "
                 "(Completed); Status Key 1 appeared once, on a row with an Error Code that is absent from the "
                 "statement (Not completed); Txn Type 4 matched merchant and bill payments, 1 money sent to a "
                 "person, 3 a refund received, 9 a cashback received and 65 money received from another UPI "
                 "app, from one sample each except 4. Any other code is reported as Unknown with the code; a "
                 "code stored as its digits in text is read as the number. "
                 "Txn Category was 1 and Txn Indicator 2 on the 8 payments out (6 labelled Paid, 1 Sent, 1 with "
                 "no label), and Txn Category 2 and Txn Indicator 1 on the 3 labelled Received; both are "
                 "reported as stored. "
                 "UPI Ref No. is the last 12-digit value in searchableStrings that is neither the order id nor "
                 "the counterparty's mobile number, with or without its country code; Order ID, on OMS rows only, is the part of "
                 "txnId before the first ':', which on the tested device was also the last searchableStrings "
                 "value. The contributor matched both against the app's exported statement for one test "
                 "device: 10 of 10 UPI Ref Nos and 2 of 2 Order IDs; the eleventh row, the not completed one, "
                 "is not in the statement and its UPI Ref No. is unverified. The derivation rests on the "
                 "layout of a search string, so Search Text (searchableStrings as stored) is kept beside "
                 "it. Self Transfer and Hidden held 0 on all 11 rows. "
                 "Record Origin: Live rows are a normal read of the table with the log applied. Recovered and "
                 "Earlier version rows are read by scripts/sqlite_wal.py (rows_not_in_current) from the other "
                 "states of passbook.db and passbook.db-wal: each committed state of the log's current generation, "
                 "opened by SQLite with the log cut at that commit, so each is read with its own schema and table "
                 "root; the previous generation's left-over frames where that reader's checks pass; and frames "
                 "after the last commit where SQLite's quick_check passes. A Recovered row is a sourceTxnId, the "
                 "table's primary key, that the current table does not hold, reported once with the values of the "
                 "newest state holding it; an Earlier version row is a sourceTxnId the current table holds whose "
                 "stored values differed in another state, one row per distinct version. Why a row is no longer in "
                 "the table is not established: removal by the app, a server re-sync and deletion give the same "
                 "result. Recovery Method and Recovery Location are filled in only on those rows, Recovery Location "
                 "naming the states the row was read in; their Source File is passbook.db-wal, or passbook.db when "
                 "the row was read only in state 0, the database file without its log, and their instrument "
                 "columns also use UthInstrumentEntity rows that other states hold. A state in which the query "
                 "fails, because the table was not created yet or the state does not read as a database, gives no "
                 "rows, and the reader's summary line in the run log still counts it as read. That happens to the "
                 "states before a checkpoint once the database file no longer holds the pages they need. On the "
                 "tested device the log held 11 committed transactions in 107 frames; states 0 (the database file "
                 "alone, which held the same 11 rows as the current state), 9, 10 and 11 were read and held no row "
                 "the current table lacks, and states 1 to 8 read as malformed, so no Recovered or Earlier version "
                 "row was given there: Record Origin held Live on all 11 rows and Recovery Method and Recovery "
                 "Location were empty on all 11 rows. Those paths are exercised by the synthetic test fixture only. A "
                 "payment made after the extraction is naturally absent, and the passbook is not shown to be "
                 "complete. On the tested device the passbook "
                 "held 11 payments from September 2025 to March 2026 while chat channel previews (Paytm Chat "
                 "Channels) held 42 payment previews dating back to February 2021, so it is not the account's full history. Not parsed: FeedbackUthDetails and the two search "
                 "suggestion caches (empty on the tested device; caches of the app's search, not payments). "
                 "Other Paytm stores not parsed by this module: contacts (a copy of the phonebook, 1,290 rows "
                 "on the tested device), PaytmMessageDatabase (push notification ids and expiry times, no "
                 "message text), search_db (1 recent search), ups_database (consent flags), "
                 "storefront_db_try3, cache_database and appManagerDB (server-supplied page and app "
                 "catalogues), RealtimeSmsUploadDb, bank_app_manager_database and discoveryDb (empty even "
                 "with the -wal), paytm_error_analytics and paytmbank_error_analytics (app error telemetry), "
                 "VAULT.xml, bank_secure_prefs.xml and two GUID-named preference files (encrypted values), "
                 "and shared_jsons (per-module configuration). "
                 "The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, net.one97.paytm 10.72.0), where this artifact gave 11 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/net.one97.paytm/databases/passbook.db*',),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "get_paytm_chat_channels": {
        "name": "Paytm Chat Channels",
        "description": "Parses Paytm's payment chat channels (chatDb.db): one row per channel with the other "
                       "party's name, type, UPI ID and phone, the time and text of the last message the app "
                       "kept for the channel, its amount, who sent it, and the unread count.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "A channel's other party is the TBL_USERS member of the channel (DBChannelUserEntryCrossRef) "
                 "whose isMe is 0; Contact Name is that member's "
                 "user_contact_name as stored. A user or membership row with no userPrimaryKey, a membership "
                 "row with no channelUrl and a channel with no channelUrl are matched to nothing, so the "
                 "other-party columns are then blank. The Last Message columns are the channel's "
                 "messagePreview fields, so they record only the newest message; on the tested device the "
                 "full messages table (Paytm Chat Messages) held 1 message while the 62 channels carried "
                 "previews back to 2021. Last Message From is Owner when the preview's sender id is a "
                 "member with isMe 1, the name of the channel member with that id when there is one, and "
                 "otherwise the sender id as stored. Channel Type, Chat Type, Last Message Type and Txn Status are reported "
                 "as stored. Many channels are Paytm's own merchant channels whose previews are promotional "
                 "notices (Last Message Type GENERIC_NOTIF); they are kept because each names a merchant "
                 "channel the account held. Not parsed: TBL_MEMBERSHIP_STATE, TBL_MESSAGE_HISTORY, "
                 "TBL_ROLE, ChatMentionUserEntity and SendbirdNotification, all empty on the tested device. "
                 "The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, net.one97.paytm 10.72.0), where this artifact gave 62 rows; no sample data is "
                 "recorded for it.",
        "paths": ('*/net.one97.paytm/databases/chatDb.db*',),
        "output_types": "standard",
        "artifact_icon": "messages",
    },
    "get_paytm_chat_messages": {
        "name": "Paytm Chat Messages",
        "description": "Parses the messages Paytm keeps in its payment chats (chatDb.db): time, direction, "
                       "sender, the channel's other party, the message text, and for a payment message its "
                       "amount, note, mode, status, UPI reference (RRN) and transaction id.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Direction is Sent when the message's sender id is a TBL_USERS member with isMe 1 and "
                 "Received when it is another id; it is blank when the message has no sender id or the "
                 "database names no member with isMe 1, because the two cannot then be told apart. Conversation "
                 "Key is the database's report path and the Channel URL together, so that the same "
                 "Channel URL in two app data folders is not shown as one conversation; a message with no Channel URL is keyed on its own Message ID, or its row number when it has none, and so is not grouped with other such messages, and it is given no channel members. The payment fields come from the message's data JSON and are reported as "
                 "stored; Payment Time is its messageTimestamp. On the tested device the table held a single "
                 "TRANSFER message, so file and image messages (fileUrl, fileName) are code-present but "
                 "unexercised and no media is linked; Note, File Name and File URL held no value on that 1 row. "
                 "The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, net.one97.paytm 10.72.0), where this artifact gave 1 row; no sample data is "
                 "recorded for it.",
        "paths": ('*/net.one97.paytm/databases/chatDb.db*',),
        "output_types": "standard",
        "artifact_icon": "message",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Created",
                "senderColumn": "Sender",
                "conversationLabelColumn": "Channel",
            }
        },
    },
    "get_paytm_signal_events": {
        "name": "Paytm Signal Events",
        "description": "Parses the events Paytm stores in SignalEventDb (bank_signal, pai_signal and "
                       "pai_push_signal): device time, event type, the coordinates, "
                       "carrier and connection the event recorded, and its payload.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "The rows cover short, recent stretches, not a history: on the tested device every event's "
                 "uploadTime was 0 and pai_signal held 2 rows in the main file and 1 once the -wal was "
                 "applied, so rows are removed from the table. "
                 "Latitude and Longitude are the payload's coordinates when the payload holds them (the "
                 "location_event events), otherwise the event's own latitude and longitude fields; 0.0 for "
                 "both of the event's own fields is reported blank, as on the tested device's "
                 "location_state_event, while a payload pair is reported as stored. A pair is used only when both values are numbers, or plain decimal text, that are finite with latitude within 90 and longitude within 180 degrees; when the payload's pair is anything else (a JSON true or false, NaN, an infinity, other text, a value out of range) the event's own latitude and longitude fields are used instead, under the same test, and the payload's values stay visible in Payload. A coordinate is the "
                 "value the event stored; it is not the place of a payment. IP Address is the event's ip field as stored; whether it is the device's address is "
                 "not established. Device Time is the row's deviceDateTime column, or the event's own "
                 "deviceDateTime when the column holds no usable time. Store names the database the row came "
                 "from. The test fixture is synthetic. "
                 "The counts in these notes come from one private sample, the contributor's own test device "
                 "(Android 16, net.one97.paytm 10.72.0), where this artifact gave 10 rows; no sample data is "
                 "recorded for it.",
        "paths": (
            '*/net.one97.paytm/databases/bank_signal*',
            '*/net.one97.paytm/databases/pai_signal*',
            '*/net.one97.paytm/databases/pai_push_signal*',
        ),
        "output_types": "all",
        "artifact_icon": "map-pin",
    },
}

import datetime
import json
import math
import os
import re
import sqlite3

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               null_absent_columns)
from scripts.sqlite_wal import KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED, rows_not_in_current


def _records(db_path, query):
    """The rows of ``query``; a column this copy of the database lacks is read as NULL."""
    return get_sqlite_db_records(db_path, null_absent_columns(db_path, query))


def _databases(context, name):
    """The kept storage view of every database file named ``name`` (sidecars left out)."""
    return [str(path) for path in unique_files(context) if os.path.basename(str(path)) == name]


def _utc(ms):
    """A UTC datetime from epoch milliseconds, held as a number or as its digits in text; '' for
    nothing, zero, a negative value or anything else."""
    if isinstance(ms, str) and ms.isascii() and ms.isdigit() and len(ms) <= 18:
        ms = int(ms)
    if isinstance(ms, bool) or not isinstance(ms, (int, float)) or not ms > 0:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(ms) / 1000, datetime.timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _json(text):
    """The JSON value stored in ``text``, or {} when it is empty or not JSON."""
    if not text:
        return {}
    try:
        return json.loads(text)
    except (TypeError, ValueError, RecursionError):  # RecursionError: nesting deeper than the decoder reads
        return {}


def _value(value):
    return '' if value is None else value


def _key(value):
    """A stored id as text, for matching one table's rows to another's; '' when the row stores none.

    A NULL or empty id names nothing, so it is never matched to another NULL or empty id, and 7 and
    '7' are the same id whichever way each table stored it.
    """
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return ''
    if isinstance(value, float):
        if not math.isfinite(value):
            return ''
        if value.is_integer():
            value = int(value)
    return str(value)


#: A plain decimal number. float() would also take '1_0', padded text and non-ASCII digits.
_DECIMAL = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?')


def _number(value):
    """A finite float from a stored number or its plain decimal text, else None.

    A boolean, NaN, an infinity, an integer too large for a float and any other text or type is not
    a number here.
    """
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return None
    if isinstance(value, str) and (len(value) > 40 or not _DECIMAL.fullmatch(value)):
        return None
    try:
        number = float(value)
    except (OverflowError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _digits(value):
    """The ASCII digits of a stored value, '' for nothing."""
    return re.sub(r'[^0-9]', '', str(value)) if isinstance(value, (str, int)) and not isinstance(value, bool) else ''


def _text(value):
    """A stored value as text: '' for nothing, JSON for a nested JSON value, str() for the rest."""
    if value is None:
        return ''
    if isinstance(value, (dict, list)):
        return json.dumps(value)
    return str(value)


def _texts(rows, index):
    """Item ``index`` of each row as text, joined; a stored number is not left for str.join to refuse."""
    return '; '.join(_text(row[index]) for row in rows)


#: statusKey and txnType labels, matched by the contributor against the app's exported statement (see notes).
STATUS_LABELS = {2: 'Completed', 1: 'Not completed'}
TYPE_LABELS = {
    4: 'Merchant or bill payment',
    1: 'Money sent to a person',
    3: 'Refund received',
    9: 'Cashback received',
    65: 'Money received from another UPI app',
}


def _references(search_text, txn_id, stream, country, mobile):
    """(UPI ref, order id) read from searchableStrings, by the layout the contributor matched (see notes)."""
    order = str(txn_id).split(':', 1)[0] if stream == 'OMS' and txn_id else ''
    # The counterparty's number is left out however it is stored: the mobile alone, or with its
    # country code, with or without a '+'.
    not_refs = {order, _digits(mobile), _digits(country) + _digits(mobile)}
    tokens = [t.strip() for t in str(search_text or '').split(',')]
    refs = [t for t in tokens if len(t) == 12 and t.isascii() and t.isdigit() and t not in not_refs]
    return (refs[-1] if refs else ''), order


def _phone(country, mobile):
    """'+<country code> <mobile>', or the mobile as stored when no country code is stored with it."""
    if mobile in (None, ''):
        return ''
    code = _digits(country)
    if not code or str(mobile).startswith('+'):
        return mobile
    return f'+{code} {mobile}'


def _label(labels, code):
    """The label of a stored code, whether the column holds it as a number or as its digits."""
    if code is None or code == '':
        return ''
    key = code
    if isinstance(code, str) and code.isascii() and code.isdigit() and len(code) <= 18:
        key = int(code)
    return labels.get(key, f'Unknown ({code})') if isinstance(key, (str, int, float)) else f'Unknown ({code})'


_LISTING_QUERY = '''
    SELECT txnDate, docUpdatedDate, txnActionLabel, amount, secondPartyInfo, countryCode,
           mobileNumber, txnTag, narration, remarks, errorCode, streamSource, statusKey,
           txnIndicator, txnType, txnCategory, isSelfTransfer, isHiddenTxn, txnId, sourceTxnId,
           userInstrumentInfo, searchableStrings
    FROM UthListingEntity ORDER BY txnDate'''
_INSTRUMENT_QUERY = '''
    SELECT sourceTxnId, instrumentName, identifier, accountType FROM UthInstrumentEntity ORDER BY id'''
_SOURCE_TXN = 19  # sourceTxnId, UthListingEntity's primary key, in _LISTING_QUERY
_WAL_KINDS = (KIND_COMMITTED, KIND_EARLIER, KIND_UNCOMMITTED)


def _add_instruments(instruments, rows):
    """Keep each (sourceTxnId, name, identifier, account type) row under its sourceTxnId."""
    for txn, name, ident, acct in rows:
        # A row with no sourceTxnId belongs to no listing row, and a row with no value in any
        # of the three columns names no instrument, so neither stands in for the listing
        # row's own userInstrumentInfo.
        if _key(txn) and any(v not in (None, '') for v in (name, ident, acct)):
            instruments.setdefault(_key(txn), []).append((name, ident, acct))


def _passbook_row(row, instruments):
    """Paytm Passbook's values up to Source Transaction ID for one row of _LISTING_QUERY."""
    (txn_date, updated, label, amount, second, country, mobile, tag, narration, remarks, error,
     stream, status, indicator, txn_type, category, self_transfer, hidden, txn_id, source_txn,
     user_instruments, search_text) = row
    party = _json(second)
    if not isinstance(party, dict):
        party = {}
    used = instruments.get(_key(source_txn)) if _key(source_txn) else None
    if not used:
        stored = _json(user_instruments)
        used = [(i.get('instrumentName'), i.get('identifier'), i.get('accountType'))
                for i in (stored if isinstance(stored, list) else []) if isinstance(i, dict)]
        used = [u for u in used if any(v not in (None, '') for v in u)]
    phone = _phone(country, mobile)
    upi_ref, order_id = _references(search_text, txn_id, stream, country, mobile)
    return (
        _utc(txn_date), _utc(updated), _value(label), _value(amount), _label(STATUS_LABELS, status),
        _label(TYPE_LABELS, txn_type),
        _value(party.get('name')), _value(party.get('identifier')), phone,
        upi_ref, order_id, _value(tag), _value(narration), _value(remarks), _value(error),
        _texts(used, 0), _texts(used, 1), _texts(used, 2), _value(stream),
        _value(status), _value(indicator), _value(txn_type), _value(category),
        _value(self_transfer), _value(hidden), _value(search_text), _value(txn_id), _value(source_txn),
    )


def _recovery_location(name, committed, earlier):
    """(method, location) of a row read in the committed states and previous-generation commits
    ``committed`` and ``earlier`` span, as smartselect.py words them."""
    parts = []
    if committed:
        first, last = committed
        if last == 0:
            parts.append(f'{name} without its log, state 0')
        elif first == 0:
            parts.append(f'{name} and {name}-wal, committed states 0 to {last}')
        else:
            states = f'state {first}' if first == last else f'states {first} to {last}'
            parts.append(f'{name}-wal, committed {states}')
    if earlier:
        first, last = earlier
        commits = f'commit {first}' if first == last else f'commits {first} to {last}'
        parts.append(f'{name}-wal, previous log generation, left-over {commits}')
    if not parts:
        return 'WAL uncommitted frames', f'{name}-wal, frames after the last commit'
    return 'WAL committed states', '; '.join(parts)


def _passbook_log_rows(db_path, live_rows, instruments):
    """[(row values, origin, method, location, read from the database file alone)] of the passbook
    rows another state of passbook.db and its -wal holds and the current one does not, read by
    scripts/sqlite_wal.py. A sourceTxnId the current table does not hold is Recovered, once, as the
    newest state holding it stored it; one it holds is an Earlier version, once per distinct version."""
    try:
        _columns, found, wal = rows_not_in_current(db_path, _LISTING_QUERY, key_columns=(_SOURCE_TXN,),
                                                   include=_WAL_KINDS)
        old_instruments = []
        if found and does_table_exist_in_db(db_path, 'UthInstrumentEntity'):
            old_instruments = rows_not_in_current(db_path, _INSTRUMENT_QUERY, include=_WAL_KINDS)[1]
    except (sqlite3.Error, OSError) as error:
        logfunc(f'Paytm passbook: write-ahead log not read for {db_path}: {error}')
        return []
    if wal.log:
        logfunc(f'Paytm passbook: {wal.summary()}, {len(found)} rows not in the current state')
    instruments = {txn: list(used) for txn, used in instruments.items()}
    _add_instruments(instruments, (item.values for item in old_instruments))
    live_ids = {_key(row[_SOURCE_TXN]) for row in live_rows}
    entries = {}
    for item in found:
        txn = _key(item.values[_SOURCE_TXN])
        slot, origin = ((txn, item.values), 'Earlier version') if txn in live_ids else ((txn,), 'Recovered')
        rank = ((2, item.last_state) if item.first_state is not None else
                (1, item.earlier_generation[1]) if item.earlier_generation else (0, 0))
        entry = entries.setdefault(slot, {'row': item.values, 'origin': origin, 'rank': rank,
                                          'committed': None, 'earlier': None})
        if rank > entry['rank']:
            entry['row'], entry['rank'] = item.values, rank
        for part, span in (('committed', (item.first_state, item.last_state)
                            if item.first_state is not None else None),
                           ('earlier', item.earlier_generation)):
            if span:
                old = entry[part]
                entry[part] = span if old is None else (min(old[0], span[0]), max(old[1], span[1]))
    name = os.path.basename(db_path)
    return [(_passbook_row(e['row'], instruments), e['origin'],
             *_recovery_location(name, e['committed'], e['earlier']),
             bool(e['committed']) and e['committed'][1] == 0 and not e['earlier'])
            for e in entries.values()]


@artifact_processor
def get_paytm_passbook(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'passbook.db'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'UthListingEntity'):
            logfunc(f'Paytm passbook: no UthListingEntity in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        instruments = {}
        if does_table_exist_in_db(db_path, 'UthInstrumentEntity'):
            _add_instruments(instruments, _records(db_path, _INSTRUMENT_QUERY))
        live_rows = list(_records(db_path, _LISTING_QUERY))
        data_list.extend(_passbook_row(row, instruments) + ('Live', '', '', source) for row in live_rows)
        log_rows = _passbook_log_rows(db_path, live_rows, instruments)
        wal_source = context.get_relative_path(db_path + '-wal')
        if log_rows:
            sources.append(db_path + '-wal')
        for row, origin, method, location, db_only in log_rows:
            data_list.append(row + (origin, method, location, source if db_only else wal_source))
    data_list.sort(key=lambda row: str(row[0]))

    data_headers = (
        ('Transaction Date', 'datetime'), ('Updated', 'datetime'), 'Label', ('Amount (INR)', 'number'), 'Status',
        'Type',
        'Counterparty', 'Counterparty Identifier', 'Counterparty Mobile', 'UPI Ref No.', 'Order ID', 'Tag', 'Narration', 'Remarks',
        'Error Code', 'Owner Instrument', 'Owner Instrument Identifier', 'Owner Account Type', 'Stream Source',
        'Status Key (as stored)', 'Txn Indicator (as stored)', 'Txn Type (as stored)',
        'Txn Category (as stored)', 'Self Transfer (as stored)', 'Hidden (as stored)', 'Search Text (as stored)',
        'Transaction ID',
        'Source Transaction ID', 'Record Origin', 'Recovery Method', 'Recovery Location', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


def _chat_users(db_path):
    """({userPrimaryKey: user dict}, {owner sendbird ids}, {channelUrl: [userPrimaryKey]}) of one chatDb.db.

    Ids are held as text (_key). A user or membership row with no userPrimaryKey, and a membership
    row with no channelUrl, is left out: an empty id would match every other empty id.
    """
    users, owners = {}, set()
    for key, sendbird_id, is_me, kind, sendbird_name, user_meta_name, name, vpa, phone, country, contact in \
            _records(db_path, '''
                SELECT userPrimaryKey, sendbirdUserId, isMe, type, sendbirdUserName, userMeta_name, name, vpa,
                       phoneNumber, countryCode, user_contact_name
                FROM TBL_USERS'''):
        # isMe is 1 for the device owner's row; the same flag held as text is read the same way.
        me = is_me in (1, '1') or (isinstance(is_me, str) and is_me.strip().lower() == 'true')
        if me and _key(sendbird_id):
            owners.add(_key(sendbird_id))
        if not _key(key):
            continue
        users[_key(key)] = {
            'id': _key(sendbird_id), 'me': me, 'type': _value(kind),
            'name': sendbird_name or user_meta_name or name or '', 'vpa': _value(vpa),
            'phone': _phone(country, phone), 'contact': _value(contact),
        }
    members = {}
    if does_table_exist_in_db(db_path, 'DBChannelUserEntryCrossRef'):
        for channel, key in _records(
                db_path, 'SELECT channelUrl, userPrimaryKey FROM DBChannelUserEntryCrossRef'):
            if _key(channel) and _key(key):
                members.setdefault(_key(channel), []).append(_key(key))
    return users, owners, members


def _others(users, members, channel):
    """The members of ``channel`` other than the device owner; none for a row with no channel URL."""
    if not _key(channel):
        return []
    return [users[k] for k in members.get(_key(channel), []) if k in users and not users[k]['me']]


def _join(others, field):
    return '; '.join(_text(o[field]) for o in others if o[field])


@artifact_processor
def get_paytm_chat_channels(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'chatDb.db'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'TBL_CHANNELS'):
            logfunc(f'Paytm chat: no TBL_CHANNELS in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        users, owners, members = (_chat_users(db_path) if does_table_exist_in_db(db_path, 'TBL_USERS')
                                  else ({}, set(), {}))
        for row in _records(db_path, '''
                SELECT messagePreview_msgPreviewTimeStamp, createdAt, myLastRead, channelUrl, customType,
                       channelMeta_chatType, messagePreview_senderId, messagePreview_previewText,
                       messagePreview_amount, messagePreview_customType, messagePreview_txnStatus,
                       unreadMessageCount
                FROM TBL_CHANNELS ORDER BY messagePreview_msgPreviewTimeStamp DESC'''):
            (last_ms, created, last_read, url, channel_type, chat_type, sender, preview, amount, preview_type,
             txn_status, unread) = row
            others = _others(users, members, url)
            if _key(sender) and _key(sender) in owners:
                sent_by = 'Owner'
            elif _key(sender):
                sent_by = next((o['name'] for o in others if o['id'] == _key(sender) and o['name']), sender)
            else:
                sent_by = _value(sender)
            data_list.append((
                _utc(last_ms), _utc(created), _utc(last_read), _join(others, 'name'), _join(others, 'type'),
                _join(others, 'vpa'), _join(others, 'phone'), _join(others, 'contact'), sent_by,
                _value(preview), _value(amount), _value(preview_type), _value(txn_status), _value(unread),
                _value(channel_type), _value(chat_type), _value(url), source,
            ))

    data_headers = (
        ('Last Message Time', 'datetime'), ('Created', 'datetime'), ('Last Read', 'datetime'), 'Other Party',
        'Other Party Type', 'Other Party UPI ID', 'Other Party Phone', 'Contact Name', 'Last Message From',
        'Last Message', 'Last Message Amount', 'Last Message Type (as stored)', 'Txn Status (as stored)',
        ('Unread Count', 'number'), 'Channel Type (as stored)', 'Chat Type (as stored)',
        'Channel URL', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_paytm_chat_messages(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'chatDb.db'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'ChatMessageEntity'):
            logfunc(f'Paytm chat: no ChatMessageEntity in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        users, owners, members = (_chat_users(db_path) if does_table_exist_in_db(db_path, 'TBL_USERS')
                                  else ({}, set(), {}))
        for number, row in enumerate(_records(db_path, '''
                SELECT createdAt, senderId, senderName, channelUrl, messageContent, customType, data, fileName,
                       fileUrl, messageId
                FROM ChatMessageEntity ORDER BY createdAt'''), 1):
            created, sender, sender_name, url, text, custom_type, data, file_name, file_url, message_id = row
            payload = _json(data)
            if not isinstance(payload, dict):
                payload = {}
            others = _others(users, members, url)
            # A message with no channel URL is keyed on itself, not grouped with every other such message.
            if url:
                thread = url
            elif message_id not in (None, ''):
                thread = f'no channel URL, message {message_id}'
            else:
                thread = f'no channel URL, row {number}'
            # Direction needs both ids: without the owner's id a sender cannot be told from the owner.
            direction = ('Sent' if _key(sender) in owners else 'Received') if _key(sender) and owners else ''
            data_list.append((
                _utc(created), _utc(payload.get('messageTimestamp')), direction, sender_name or _value(sender),
                _join(others, 'name') or _value(url), _value(text), _value(payload.get('amount')),
                _value(payload.get('note')), _value(payload.get('paymentmode')), _value(payload.get('msgStatus')),
                _value(payload.get('rrn')), _value(payload.get('txnId')), _value(custom_type), _value(file_name),
                _value(file_url), _value(message_id), _value(url), f'{source} | {thread}', source,
            ))

    data_headers = (
        ('Created', 'datetime'), ('Payment Time', 'datetime'), 'Direction', 'Sender', 'Channel', 'Message',
        'Amount', 'Note', 'Payment Mode', 'Payment Status', 'RRN', 'Transaction ID',
        'Message Type (as stored)', 'File Name', 'File URL', 'Message ID', 'Channel URL', 'Conversation Key',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


def _pair(latitude, longitude):
    """(latitude, longitude) as floats when both are numbers (_number) within range, else (None, None)."""
    lat, lon = _number(latitude), _number(longitude)
    if lat is None or lon is None or not -90 <= lat <= 90 or not -180 <= lon <= 180:
        return None, None
    return lat, lon


@artifact_processor
def get_paytm_signal_events(context):
    data_list = []
    sources = []
    for name in ('bank_signal', 'pai_signal', 'pai_push_signal'):
        for db_path in _databases(context, name):
            sources.append(db_path)
            if not does_table_exist_in_db(db_path, 'SignalEventDb'):
                logfunc(f'Paytm signals: no SignalEventDb in {db_path}')
                continue
            source = context.get_relative_path(db_path)
            for device_ms, event_text in _records(
                    db_path, 'SELECT deviceDateTime, signalEvent FROM SignalEventDb ORDER BY deviceDateTime'):
                event = _json(event_text)
                if not isinstance(event, dict):
                    event = {}
                payload_text = event.get('payload') or ''
                payload = _json(payload_text) if isinstance(payload_text, str) else payload_text
                if not isinstance(payload, dict):
                    payload = {}
                lat, lon = _pair(payload.get('latitude'), payload.get('longitude'))
                if lat is None:
                    lat, lon = _pair(event.get('latitude'), event.get('longitude'))
                    # Only the event's own pair is treated as a placeholder at 0, 0 (see notes).
                    if lat == 0 and lon == 0:
                        lat = lon = None
                data_list.append((
                    _utc(device_ms) or _utc(event.get('deviceDateTime')), _value(event.get('eventType')),
                    _value(lat), _value(lon), _value(payload.get('speed')),
                    _utc(event.get('lastAppOpenDate')), _value(event.get('ip')), _value(event.get('carrier')),
                    _value(event.get('connectionType')), _value(event.get('customerId')),
                    payload_text if isinstance(payload_text, str) else json.dumps(payload_text), name, source,
                ))

    data_headers = (
        ('Device Time', 'datetime'), 'Event Type', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Speed', ('Last App Open', 'datetime'), 'IP Address (as stored)', 'Carrier', 'Connection Type',
        'Customer ID', 'Payload', 'Store', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)
