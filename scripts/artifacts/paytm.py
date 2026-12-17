"""Parses Paytm (net.one97.paytm): the payments passbook and the passbook rows its write-ahead log still
holds, payment chats, queued signal events, and the bill accounts and order details its web caches hold.

Every database here is a Room database in WAL mode, and on the tested device several kept their
recent rows only in the -wal, so the paths take the sidecars and the databases are opened
read-only with the log applied.
"""

__artifacts_v2__ = {
    "get_paytm_passbook": {
        "name": "Paytm Passbook",
        "description": "Parses the payments Paytm lists in its passbook (passbook.db): date, the label the app "
                       "stored (Paid, Sent, Received), amount in rupees, status and type with their stored codes, "
                       "counterparty name and identifier, UPI reference number, order id, tag, remarks, error code and the owner's instrument.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-07",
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
                 "it. Self Transfer and Hidden held 0 on all 11 rows. A "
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
    "get_paytm_passbook_recovered": {
        "name": "Paytm Passbook - Recovered",
        "description": "Passbook payments read from earlier committed states that Paytm's passbook.db-wal still holds, "
                       "and that are not in the current UthListingEntity table: the Paytm Passbook columns, with the "
                       "log state each row was read from.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Record origin. Every row here was read from the write-ahead log, not from the current table, and its "
                 "Source Transaction ID, the table's primary key, is not in the current UthListingEntity table (Paytm "
                 "Passbook). Why a row is no longer "
                 "in the table is not established: removal by the app, a server re-sync and deletion all produce the "
                 "same result. "
                 "How it is read. The frames of the current log generation are taken by the WAL frame reader of "
                 "scripts/android_memory/sqlite_pages.py, which keeps the frames whose salts match the log header and "
                 "whose checksums chain from it, up to the last commit. For each committed state, every page takes its "
                 "newest image at or before that state's commit frame, and the table is walked from its root page with "
                 "the same module's table reader. A page the log does not hold is never taken from the database file, "
                 "whose content is of a later time, so rows on such a page are not read. Table Pages In That State "
                 "gives the table's leaf pages read and those its interior pages name but the log does not hold. "
                 "Recovered From names the commit frame of the newest state that still held the row, and Whole Record "
                 "says whether the sizes in the record's header add up to its length with every overflow page present. "
                 "Instruments come from UthInstrumentEntity in the same state, then userInstrumentInfo, as in Paytm "
                 "Passbook, and every label and derived column (Status, Type, UPI Ref No., Order ID) is derived as "
                 "there. Txn Type 5, 14, 57 and 58 appeared only on rows here and are reported as Unknown with the "
                 "code. The WAL file is read whole into memory. "
                 "Not read: rows on pages the log does not hold, earlier log generations, freelist pages and free "
                 "space in the database file. A row whose Source Transaction ID is still in the current table while its "
                 "content changed is not reported. A row absent here is not evidence that it did not exist. "
                 "On the tested device (Android 16, net.one97.paytm 10.72.0) the log held 11 committed states in 100 "
                 "frames and this artifact gave 75 rows dated April 2023 to May 2024, all from one state: Recovered "
                 "From held 'WAL state ending at frame 82 of 100' and Table Pages In That State '17 read, 22 not in "
                 "the log' on all 75 rows, and Whole Record held Yes on all 75 rows. Order ID and Tag had no value on "
                 "any of the 75 rows (none was an OMS row), and Self Transfer and Hidden held 0 on all 75 rows. The "
                 "contributor matched the rows against the app's exported statement, which starts in January 2024: "
                 "each of the 24 statement payments from its start to the last row here matched one row, 22 by UPI "
                 "Ref No. and 2 PG rows with no UPI Ref No. by an id in Search Text, each with the same amount and a "
                 "time within 2 minutes. The other 51 rows are older than the statement and were not checked. "
                 "The test fixture is synthetic. The counts in these notes come from one private sample, the "
                 "contributor's own test device; no sample data is recorded for it.",
        "paths": ('*/net.one97.paytm/databases/passbook.db*',),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "get_paytm_cached_bills": {
        "name": "Paytm Cached Bills and Recharges",
        "description": "Parses the list of bill and recharge accounts that Paytm keeps in its WebView Cache Storage "
                       "(the frequentOrders entry): operator, number as displayed, the subtitle text, amounts, bill and "
                       "due dates, states as stored and the order id of the last payment where one is stored.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Source. The Cache Storage entry whose key is http://rcinternalcache.paytm.com/frequentOrders/v<n>, "
                 "under app_webview/<profile>/Service Worker/CacheStorage, read with the vendored chromiumcacheprobe "
                 "(Chromium Simple Cache entry format). Its body is JSON with a data list; there is one row per list "
                 "item. It is a cache of the list the app last received, not a history: an account absent here is not "
                 "evidence that it was never added, and the meaning of the stored states is not established. "
                 "Columns. Updated is updated_at, ISO text ending in Z. Txn Date and Created are text with no time "
                 "zone and are reported as stored; on the tested device Txn Date was Updated plus 5 hours 30 minutes "
                 "on the 3 rows that held both. Entry Type, Bill State and Event State are reported as stored. Amount "
                 "is the item's amount as stored and Bill Amount, Bill Date, Due Date and Minimum Due come from its "
                 "first bills entry. List Created is the body's created field (epoch milliseconds) and User ID its "
                 "userId; List Created and User ID held one value on all 8 rows, as one list was cached. Updated is "
                 "filled on 3 of 8 rows: the 3 rows stored as recent had it and the 5 stored as smsCard had none. "
                 "On the tested device (Android 16, net.one97.paytm 10.72.0) the list held 8 accounts. The Order IDs "
                 "of the 3 recent rows were each a payment on the contributor's exported Paytm statement, at the "
                 "row's Txn Date. The contributor compared the rows with the app's My Bills & Recharges screen about "
                 "eight months after the extraction: each of the 8 numbers was on it, 7 by their last four digits "
                 "and the eighth shown as the user's own number with the same amount due, and the screen listed more "
                 "accounts than the cache held. "
                 "Not parsed: the other Cache Storage entries and the WebView HTTP cache (cache/WebView), which held "
                 "the app's web code, images and server-supplied texts and offers on the tested device. "
                 "The test fixture is synthetic. The counts in these notes come from one private sample, the "
                 "contributor's own test device; no sample data is recorded for it.",
        "paths": ('*/net.one97.paytm/app_webview/*/Service Worker/CacheStorage/*_0',),
        "output_types": "standard",
        "artifact_icon": "credit-card",
    },
    "get_paytm_cached_orders": {
        "name": "Paytm Cached Order Details",
        "description": "Parses the order detail pages that Paytm's Cronet HTTP cache holds (cart.paytm.com myOrders "
                       "detail): order time, id, status, total, items, payment mode and bank transaction id, and the "
                       "location the app sent with the request.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-17",
        "last_update_date": "2026-12-17",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Source. Entries of cache/cronet-cache whose key is https://cart.paytm.com/v<n>/myOrders/<order "
                 "id>/detail, read with the vendored chromiumcacheprobe (Chromium Simple Cache entry format). The body "
                 "is the order as JSON; there is one row per item. A detail page is in the cache only when the app "
                 "fetched it and the cache kept it, so an order absent here is not evidence that it did not exist. "
                 "Columns. Order Created is the order's created_at, ISO text ending in Z. Payment Mode and Bank "
                 "Transaction ID come from pay_modes and Payment Method from payments, several joined with '; '. "
                 "Cached Response Time is the response time in the entry's HTTP metadata. Request Latitude, Request "
                 "Longitude and Location Time are the lat, long and locTime parameters of the cached request's URL, "
                 "as the app sent them, with locTime read as epoch seconds. Which location source they come from is "
                 "not established. "
                 "On the tested device (Android 16, net.one97.paytm 10.72.0) the cache held one order detail, a "
                 "credit card bill payment of one item. Its Bank Transaction ID was the UPI reference of a payment "
                 "on the contributor's exported Paytm statement with the same amount and time, and that payment was "
                 "not among the Paytm Passbook rows; its Location Time was about 3 minutes before the Cached Response "
                 "Time. The other Cronet entries held the app's localisation texts and were not parsed. "
                 "The test fixture is synthetic. The counts in these notes come from one private sample, the "
                 "contributor's own test device; no sample data is recorded for it.",
        "paths": ('*/net.one97.paytm/cache/cronet-cache/*_0',),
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
import struct
import urllib.parse

from scripts.android_memory.schema_match import parse_create
from scripts.android_memory.sqlite_pages import table_rows, wal_frames
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               null_absent_columns)
from scripts.vendor import chromiumcacheprobe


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


#: The UthListingEntity columns a passbook row is built from, in the order _passbook_row reads them.
_LISTING_COLUMNS = (
    'txnDate', 'docUpdatedDate', 'txnActionLabel', 'amount', 'secondPartyInfo', 'countryCode', 'mobileNumber',
    'txnTag', 'narration', 'remarks', 'errorCode', 'streamSource', 'statusKey', 'txnIndicator', 'txnType',
    'txnCategory', 'isSelfTransfer', 'isHiddenTxn', 'txnId', 'sourceTxnId', 'userInstrumentInfo',
    'searchableStrings',
)

def _add_instrument(instruments, txn, name, ident, acct):
    """Keep one UthInstrumentEntity row under its sourceTxnId.

    A row with no sourceTxnId belongs to no listing row, and a row with no value in any of the three
    columns names no instrument, so neither stands in for the listing row's own userInstrumentInfo.
    """
    if _key(txn) and any(v not in (None, '') for v in (name, ident, acct)):
        instruments.setdefault(_key(txn), []).append((name, ident, acct))


def _passbook_row(rec, instruments):
    """Paytm Passbook's values, without Source File, for one UthListingEntity row given as {column: value}, its owner
    instruments taken from ``instruments`` ({sourceTxnId: rows})."""
    (txn_date, updated, label, amount, second, country, mobile, tag, narration, remarks, error,
     stream, status, indicator, txn_type, category, self_transfer, hidden, txn_id, source_txn,
     user_instruments, search_text) = (rec.get(c) for c in _LISTING_COLUMNS)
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
            for txn, name, ident, acct in _records(db_path, """
                    SELECT sourceTxnId, instrumentName, identifier, accountType
                    FROM UthInstrumentEntity ORDER BY id"""):
                _add_instrument(instruments, txn, name, ident, acct)
        query = f"SELECT {', '.join(_LISTING_COLUMNS)} FROM UthListingEntity ORDER BY txnDate"
        for row in _records(db_path, query):
            data_list.append(_passbook_row(dict(zip(_LISTING_COLUMNS, row)), instruments) + (source,))

    data_headers = (
        ('Transaction Date', 'datetime'), ('Updated', 'datetime'), 'Label', ('Amount (INR)', 'number'), 'Status',
        'Type',
        'Counterparty', 'Counterparty Identifier', 'Counterparty Mobile', 'UPI Ref No.', 'Order ID', 'Tag', 'Narration', 'Remarks',
        'Error Code', 'Owner Instrument', 'Owner Instrument Identifier', 'Owner Account Type', 'Stream Source',
        'Status Key (as stored)', 'Txn Indicator (as stored)', 'Txn Type (as stored)',
        'Txn Category (as stored)', 'Self Transfer (as stored)', 'Hidden (as stored)', 'Search Text (as stored)',
        'Transaction ID',
        'Source Transaction ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


class _LogState:
    """The pages of one committed state of a database as its write-ahead log alone holds them: for each
    page, its newest image in a frame at or before the state's commit frame. A page the log does not
    hold is missing, never taken from the database file, whose content is of a later time."""

    def __init__(self, page_size, images):
        self.page_size = page_size
        self.images = images

    def get(self, number):
        image = self.images.get(number)
        return image if image is not None and any(image[:64]) else None

    def overflow(self, number):
        return self.images.get(number)

    def dump_offset(self, _number, _within):
        return None


def _log_states(db_path):
    """[(commit frame number, frame count, _LogState)] for every committed state of the current
    generation of ``db_path``-wal, in order: the frames wal_frames keeps, whose salts match the log header
    and whose checksums chain from it, up to the last commit."""
    wal_path = db_path + '-wal'
    if not os.path.isfile(wal_path):
        return []
    with open(wal_path, 'rb') as f:
        wal = f.read()
    page_size = int.from_bytes(wal[8:12], 'big')  # the log header's page size; wal_frames checks the magic
    if page_size < 512 or page_size & (page_size - 1):
        return []
    frames = wal_frames(wal, page_size)[0]
    states, images = [], {}
    for number, (page, data, _offset, commit) in enumerate(frames, 1):
        images[page] = data
        if commit:
            states.append((number, len(frames), _LogState(page_size, dict(images))))
    return states


def _table_layout(db_path, table):
    """(root page, [(column, rowid alias)]) of ``table`` in the database as SQLite reads it, or None."""
    rows = list(_records(db_path, f"SELECT rootpage, sql FROM sqlite_master WHERE type = 'table' AND name = '{table}'"))
    if not rows or not rows[0][1]:
        return None
    parsed = parse_create(rows[0][1])
    return (rows[0][0], [(name, alias) for name, _decl, alias in parsed[1]]) if parsed else None


def _state_rows(state, root, columns):
    """({column: value} rows of the table rooted at ``root`` in ``state``, leaf pages read, leaf pages
    named by the table's interior pages). A rowid alias stored as NULL takes the row's rowid."""
    rows, stats = table_rows(state, root)
    out = []
    for rowid, values, complete, _offset in rows:
        rec = {name: (rowid if alias and value is None else value)
               for (name, alias), value in zip(columns, values)}
        out.append((rec, complete))
    return out, stats


@artifact_processor
def get_paytm_passbook_recovered(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'passbook.db'):
        sources.append(db_path)
        listing = _table_layout(db_path, 'UthListingEntity')
        if not listing:
            logfunc(f'Paytm passbook - recovered: no UthListingEntity in {db_path}')
            continue
        instrument_layout = _table_layout(db_path, 'UthInstrumentEntity')
        source = context.get_relative_path(db_path)
        live = {_key(r[0]) for r in _records(db_path, 'SELECT sourceTxnId FROM UthListingEntity')}
        states = _log_states(db_path)
        found = {}
        for commit, frame_count, state in states:
            listed, stats = _state_rows(state, *listing)
            instruments = {}
            if instrument_layout:
                for rec, _complete in _state_rows(state, *instrument_layout)[0]:
                    _add_instrument(instruments, rec.get('sourceTxnId'), rec.get('instrumentName'),
                                    rec.get('identifier'), rec.get('accountType'))
            pages = f"{stats['pages_read']} read, {stats['pages_missing']} not in the log"
            for rec, complete in listed:
                txn = _key(rec.get('sourceTxnId'))  # the table's primary key
                if not txn or txn in live:
                    continue
                # the newest state that still held the row is the one reported
                found[txn] = (_passbook_row(rec, instruments),
                              f'WAL state ending at frame {commit} of {frame_count}', pages,
                              'Yes' if complete else 'No')
        logfunc(f'Paytm passbook - recovered: {len(states)} committed WAL states read, '
                f'{len(found)} rows not in the current table, in {source}')
        for row, state_name, pages, complete in sorted(found.values(), key=lambda r: str(r[0][0])):
            data_list.append((row[0], state_name, pages, complete) + row[1:] + (source,))

    data_headers = (
        ('Transaction Date', 'datetime'), 'Recovered From', 'Table Pages In That State', 'Whole Record',
        ('Updated', 'datetime'), 'Label', ('Amount (INR)', 'number'), 'Status',
        'Type',
        'Counterparty', 'Counterparty Identifier', 'Counterparty Mobile', 'UPI Ref No.', 'Order ID', 'Tag', 'Narration', 'Remarks',
        'Error Code', 'Owner Instrument', 'Owner Instrument Identifier', 'Owner Account Type', 'Stream Source',
        'Status Key (as stored)', 'Txn Indicator (as stored)', 'Txn Type (as stored)',
        'Txn Category (as stored)', 'Self Transfer (as stored)', 'Hidden (as stored)', 'Search Text (as stored)',
        'Transaction ID',
        'Source Transaction ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


#: The key of the app's list of bill and recharge accounts in its WebView Cache Storage.
_FREQUENT_ORDERS = re.compile(r'https?://rcinternalcache\.paytm\.com/frequentOrders/v[0-9]+')
#: The key of an order's detail page in the app's Cronet HTTP cache.
_ORDER_DETAIL = re.compile(r'https://cart\.paytm\.com/v[0-9]+/myOrders/[0-9]+/detail(?:\?|$)')


def _cache_entries(context, folder, key_pattern):
    """(path, cache key, metadata, decoded body) of every Simple Cache entry file (``*_0``) under a
    ``folder`` path segment whose key's last URL fully matches ``key_pattern``. An entry that cannot
    be read is logged, not dropped silently."""
    found = []
    for path in unique_files(context):
        path = str(path)
        parts = re.split(r'[\\/]', path)
        if folder not in parts or not parts[-1].endswith('_0'):
            continue
        try:
            key = chromiumcacheprobe.raw_cache_key(path)
        except OSError:
            continue
        urls = re.findall(r'https?://[^\s\x00]+', key)
        if not urls or not key_pattern.match(urls[-1]):
            continue
        try:
            body, metadata = chromiumcacheprobe.entry_body(path)
        except (OSError, ValueError, struct.error) as error:
            logfunc(f'Paytm: cache entry {context.get_relative_path(path)} not read: {error}')
            continue
        if body is None:
            logfunc(f'Paytm: cache entry {context.get_relative_path(path)} has no body')
            continue
        found.append((path, urls[-1], metadata, body))
    return found


def _body_json(body):
    """The JSON value of a cache body, or {} when it is not UTF-8 JSON."""
    try:
        return _json(body.decode('utf-8'))
    except UnicodeDecodeError:
        return {}


def _iso_utc(text):
    """A UTC datetime from ISO 8601 text that ends in Z, else ''. Text with no zone is not read."""
    if not isinstance(text, str) or not text.endswith('Z'):
        return ''
    try:
        return datetime.datetime.fromisoformat(text[:-1]).replace(tzinfo=datetime.timezone.utc)
    except ValueError:
        return ''


def _get(item, *keys):
    """The value at ``keys`` in nested dicts, or None where one is missing or not a dict."""
    for key in keys:
        item = item.get(key) if isinstance(item, dict) else None
    return item


def _dicts(value):
    return [item for item in value if isinstance(item, dict)] if isinstance(value, list) else []


@artifact_processor
def get_paytm_cached_bills(context):
    data_list = []
    sources = []
    for path, _url, _metadata, body in _cache_entries(context, 'CacheStorage', _FREQUENT_ORDERS):
        sources.append(path)
        stored = _body_json(body)
        entries = _dicts(_get(stored, 'data'))
        if not entries:
            logfunc(f'Paytm cached bills: no account list in {context.get_relative_path(path)}')
        source = context.get_relative_path(path)
        for entry in entries:
            bill = (_dicts(entry.get('bills')) or [{}])[0]
            data_list.append((
                _iso_utc(entry.get('updated_at')), _text(entry.get('txnDate')), _text(entry.get('created_at')),
                _text(entry.get('type')), _text(_get(entry, 'product', 'brand')),
                _text(entry.get('recharge_number_for_display')), _text(entry.get('created_desc')),
                _value(_number(entry.get('amount'))), _text(entry.get('billState')),
                _text(entry.get('allEventState')), _text(bill.get('bill_date')), _text(bill.get('due_date')),
                _value(_number(bill.get('amount'))), _value(_number(bill.get('min_due_amount'))),
                _text(entry.get('orderId')), _utc(_get(stored, 'created')), _text(_get(stored, 'userId')), source,
            ))
    data_headers = (
        ('Updated', 'datetime'), 'Txn Date (as stored)', 'Created (as stored)', 'Entry Type (as stored)',
        'Operator (as stored)', 'Number (as displayed)', 'Subtitle (as stored)', ('Amount (INR)', 'number'),
        'Bill State (as stored)', 'Event State (as stored)', 'Bill Date', 'Due Date', ('Bill Amount (INR)', 'number'),
        ('Minimum Due (INR)', 'number'), 'Order ID', ('List Created', 'datetime'), 'User ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


def _query(url):
    """{name: first value} of a URL's query string."""
    return {name: values[0] for name, values in urllib.parse.parse_qs(urllib.parse.urlsplit(url).query).items()}


def _seconds(value):
    """A UTC datetime from epoch seconds stored as digits, else ''."""
    return _utc(int(value) * 1000) if isinstance(value, str) and value.isascii() and value.isdigit() and len(value) <= 12 else ''


@artifact_processor
def get_paytm_cached_orders(context):
    data_list = []
    sources = []
    for path, url, metadata, body in _cache_entries(context, 'cronet-cache', _ORDER_DETAIL):
        sources.append(path)
        order = _body_json(body)
        if not isinstance(order, dict) or 'items' not in order:
            logfunc(f'Paytm cached orders: no order in {context.get_relative_path(path)}')
            continue
        source = context.get_relative_path(path)
        query = _query(url)
        modes = _dicts(order.get('pay_modes'))
        payments = _dicts(order.get('payments'))
        for item in _dicts(order.get('items')) or [{}]:
            data_list.append((
                _iso_utc(order.get('created_at')), _text(order.get('id')), _text(order.get('status')),
                _text(order.get('payment_status')), _value(_number(order.get('grandtotal'))),
                _text(item.get('name')), _value(_number(item.get('quantity'))), _value(_number(item.get('price'))),
                _text(item.get('status_text')), _texts([(m.get('payment_mode'),) for m in modes], 0),
                _texts([(m.get('bank_transaction_id'),) for m in modes], 0),
                _texts([(p.get('payment_method'),) for p in payments], 0),
                metadata.get('response_time', ''), _value(_number(query.get('lat'))),
                _value(_number(query.get('long'))), _seconds(query.get('locTime')), source,
            ))
    data_headers = (
        ('Order Created', 'datetime'), 'Order ID', 'Order Status', 'Payment Status', ('Grand Total (INR)', 'number'),
        'Item', ('Quantity', 'number'), ('Item Price (INR)', 'number'), 'Item Status', 'Payment Mode',
        'Bank Transaction ID', 'Payment Method', ('Cached Response Time', 'datetime'),
        ('Request Latitude (as sent)', 'latitude'), ('Request Longitude (as sent)', 'longitude'),
        ('Location Time (as sent)', 'datetime'), 'Source File',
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
