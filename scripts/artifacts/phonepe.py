"""Parses PhonePe (com.phonepe.app): transactions, linked bank accounts and UPI IDs, chat, saved
locations, the SMS copies the app buffers and the stored user account records.

The databases are Room databases in WAL mode; on the tested device accounts_db kept its only
row in the -wal, so the paths take the sidecars and every database is opened read-only with the
log applied. databases/mdb and a second database whose file name is a UUID begin with the
ASCII header "SQLiteCrypt.com!" instead of the SQLite header and are not read.
"""

__artifacts_v2__ = {
    "get_phonepe_transactions": {
        "name": "PhonePe Transactions",
        "description": "Parses the transactions PhonePe keeps in phonepe_core (transaction_core): time, type, "
                       "state, amount, the counterparty's name, UPI ID and phone, the biller account, the "
                       "message, the owner's instruments with their amounts, UTRs, response and error codes "
                       "and the payment references.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per transaction_core row, read from its tstore_data and instruments JSON. The "
                 "counterparty is tstore_data 'from' for RECEIVED_PAYMENT and 'to' for SENT_PAYMENT; for "
                 "PHONE_RECHARGE (bill payments on the tested device) it is the biller (feedSource "
                 "providerName) and Biller Account is contactId; for APP it is the merchant id. Counterparty Type is "
                 "the stored type of that 'from' or 'to' entry and is blank for the other transaction types, "
                 "which store none (the 3 PHONE_RECHARGE rows and the APP row on the tested device). "
                 "Amount (paise, as stored) is "
                 "tstore_data amount, or the sum of the 'to' amounts for a sent payment; Amount (INR) is that "
                 "value divided by 100. The paise unit and the identifiers were "
                 "matched by the contributor against the app's own exported statement for one test device, "
                 "not taken from vendor documentation: each of the statement's 18 rows up to the extraction "
                 "matched a row here on its transaction id (the statement prints Transaction ID or Global "
                 "Payment ID), all 18 amounts equalled the stored value divided by 100, and all 13 UTRs the "
                 "statement printed were in UTR. One statement payment can be several rows here sharing a "
                 "Global Payment ID: a bill payment was a PHONE_RECHARGE row and a SENT_PAYMENT row of the "
                 "same amount (3 bills), a fee-bearing bill also had a PRICING_APPLICABLE row, an in-app "
                 "purchase was a SENT_PAYMENT and an APP row, and 2 P2P_ENRICHMENT rows matched no statement "
                 "row; count payments by Global Payment ID where a row stores one, not by row, and take a row "
                 "that stores none on its own Transaction ID and type (on the tested device 2 of the 25 rows "
                 "stored none, both P2P_ENRICHMENT). A cashback or refund credit has its "
                 "own Transaction ID while the statement shows the parent payment's id, which the row holds "
                 "in Global Payment ID and Original Transaction ID (context originalTransaction). Counterparty "
                 "names are as stored and can differ from the names in the statement. Owner Instruments lists each instrument "
                 "as type and amount as stored (paise), the masked account or card number or gift card "
                 "programme, and the UPI ID it went through; the instrument type is reported as stored and is not a statement of "
                 "payment method: on the tested device ACCOUNT was used for both a savings account and a "
                 "credit card linked for UPI, which is why an ACCOUNT instrument is followed by the bank id "
                 "and account type of the accounts row it names, and received payments the statement shows "
                 "as to an account were stored as EXTERNAL_VPA. Details holds the fee breakdown of PRICING_APPLICABLE rows, the cart of APP rows "
                 "and the group id of P2P_ENRICHMENT rows. Type, State, Counterparty Type, Transfer Mode, "
                 "Response Code and Error Code are reported as stored; State held COMPLETED on all 25 rows of the "
                 "tested device. Not parsed: "
                 "transaction_text_attribute, transaction_numeric_attribute and txn_search_token, which on "
                 "the tested device held values copied from tstore_data (state, type, references, created "
                 "and updated times) for search. Not parsed here and worth a later artifact: my_account and "
                 "my_account_last_transaction (biller accounts), payment_reminders, ledger_balance_sync "
                 "(split-bill ledgers), nonContact (people the account dealt with who are not in the "
                 "phonebook) and the txn_history_initial_batch_store preferences protobuf. Other PhonePe stores "
                 "not parsed: phone_book_contacts, phone_contacts and suggested_contacts (copies of the "
                 "phonebook), wallet (one row of wallet state), BullhornDatabase (the app's message sync "
                 "transport, base64 payloads of catalogue and sync instructions), search.db (a full-text index "
                 "of app content), chimeraDB, AthenaDatabase and MaximusDatabase (configuration, experiments "
                 "and recommendations), ads_db, consent, kn_generic.db (app analytics events, a candidate for "
                 "later review), aikit.db (empty), and mdb and a second database whose file name is a UUID, which "
                 "begin with the header \"SQLiteCrypt.com!\" and are not read. Chat payment "
                 "cards (PhonePe Chat Messages) can name payments this table does not hold: on the tested "
                 "device 15 of 22 cards, 13 with State COMPLETED and 2 ERRORED, had no transaction_core row. The test fixture is synthetic.",
        "paths": ('*/com.phonepe.app/databases/phonepe_core*',),
        "output_types": "standard",
        "artifact_icon": "credit-card",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.phonepe.app vc 26022705 | 25 rows",
        },
    },
    "get_phonepe_bank_accounts": {
        "name": "PhonePe Bank Accounts",
        "description": "Parses the bank and credit card accounts linked in PhonePe (phonepe_core accounts and "
                       "vpa_v2): holder name, masked account number, bank, IFSC, account type, the UPI IDs "
                       "created on each account with their creation times, and the stored flags.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per accounts row. UPI IDs are the vpa_v2 rows of the account as vpa@psp, each with "
                 "its created_at time; on the tested device the transactions' instruments named "
                 "the savings account's ID in that form (prefix@ibl for its vpa_v2 row with psp ibl). First and Last UPI ID "
                 "Created are the earliest and latest of those times, not when the account was linked, which "
                 "the table does not record. A vpa_v2 row with no vpa is not listed. When vpa_v2 has no usable rows for an account the UPI "
                 "IDs come from the account's vpas JSON, from entries that have both a prefix and a psp. Account Number is as stored (masked by the app). Primary, Active, "
                 "Linked and UPI Lite Activated are reported as stored. The test fixture is synthetic.",
        "paths": ('*/com.phonepe.app/databases/phonepe_core*',),
        "output_types": "standard",
        "artifact_icon": "building-bank",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.phonepe.app vc 26022705 | 2 rows",
        },
    },
    "get_phonepe_chat_messages": {
        "name": "PhonePe Chat Messages",
        "description": "Parses PhonePe chat messages (phonepe_core chatMessage, chatTopicMeta and topicMember): "
                       "time, direction, sender, the other member, text, and for a payment card its amount, "
                       "state, transaction id and the UPI ID it names.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Direction is Sent when the message's sourceMemberId is the topic's ownMemberId and Received "
                 "when it is another id; it is blank when the message has no sourceMemberId or the topic "
                 "has no ownMemberId, because the two cannot then be told apart. Conversation Key is the "
                 "database's report path and the Topic ID together, so that the same Topic ID in two app "
                 "data folders is not shown as one conversation; a message with no Topic ID is keyed on its own Message ID, or its row number when it has none. Conversation is the name of the topic's other members (topicMember phonePeName, "
                 "merchantName or storeName) and Other Member Phone their masked phone as stored; both are blank when the topic has no ownMemberId, because the owner cannot then be left out of the member list. A payment "
                 "card's amount is stored in paise like the transactions' and Amount (INR) is it divided by 100; "
                 "on the tested device it matched the PhonePe "
                 "Transactions amount on all 7 cards whose transaction id is in transaction_core. Payment State and State are reported as "
                 "stored. Card UPI ID is the card's metaData externalVpa. A card with no message text of its "
                 "own (all 22 on the tested device) gets a Message the module composes from the card's "
                 "amount and payment state, 'Payment card: Rs <amount> <payment state>', so the row reads in "
                 "the conversation view; that line is not text the app stored. On the tested device the 28 "
                 "messages were 22 PAYMENT_INFO_CARD and 6 TEXT_MESSAGE; other content types are reported "
                 "with their stored type and no text. Deleted is isDeleted as stored and held 0 on all 28 rows. Not "
                 "parsed: chatTopic and topicSyncPointer (sync state), chatTopicLastMessage (a copy of each "
                 "topic's newest message). The test fixture is synthetic.",
        "paths": ('*/com.phonepe.app/databases/phonepe_core*',),
        "output_types": "standard",
        "artifact_icon": "messages",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.phonepe.app vc 26022705 | 28 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation Key",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Created",
                "senderColumn": "Sender",
                "conversationLabelColumn": "Conversation",
            }
        },
    },
    "get_phonepe_locations": {
        "name": "PhonePe Locations",
        "description": "Parses the locations PhonePe keeps in phonepe_core (location): the stored namespace, "
                       "type and manual flag, the coordinates and the address fields.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "The table stores no time, so a row says the app held this location when the device was "
                 "imaged, not when it was recorded. Namespace, Type and Manual are reported as stored; on the "
                 "tested device the types were CURRENT_LOCATION and LAST_LOCATION. The address fields are "
                 "the app's own reverse geocoding as stored. On the tested device Title, City, District, State and "
                 "Country held one value on all 3 rows (all three places were in one city); they are kept "
                 "because they are the address the app stored with the coordinates. The test fixture is "
                 "synthetic.",
        "paths": ('*/com.phonepe.app/databases/phonepe_core*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.phonepe.app vc 26022705 | 3 rows",
        },
    },
    "get_phonepe_sms": {
        "name": "PhonePe SMS Buffer",
        "description": "Parses the copies of SMS messages PhonePe buffers in inference_data_provider "
                       "(sms_buffer): time received, sender address, body and the subscription id stored with "
                       "it.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "Each row holds an SMS sender address, body and receive time as the app stored them. Whether "
                 "a row outlives the message in the phone's own SMS store has not been tested; compare with "
                 "the device's message store. "
                 "Which messages the app copies is not documented: on the tested device the 313 rows came "
                 "from 119 sender addresses over about 29 days, so the buffer is a recent window, not the "
                 "phone's SMS history. Subscription ID is complete_meta sub_id as stored. The test fixture is "
                 "synthetic.",
        "paths": ('*/com.phonepe.app/databases/inference_data_provider*',),
        "output_types": "standard",
        "artifact_icon": "message-2",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.phonepe.app vc 26022705 | 313 rows",
        },
    },
    "get_phonepe_account": {
        "name": "PhonePe Account",
        "description": "Parses the PhonePe user account records stored on the device (accounts_db account and "
                       "phonepe_core users): user id, display name, name, phone number, email and the stored verification "
                       "flags.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-04",
        "last_update_date": "2026-12-04",
        "requirements": "none",
        "category": "Finance & Payments",
        "notes": "One row per account or users row; Table names which. On the tested device accounts_db held "
                 "its one row only in the -wal, and the two tables held the same name and phone under "
                 "different user id formats. Email held no value on both rows of the tested device. Email Verified and Phone Verified are "
                 "reported as stored. The "
                 "token columns of users are not read. The test fixture is synthetic.",
        "paths": (
            '*/com.phonepe.app/databases/accounts_db*',
            '*/com.phonepe.app/databases/phonepe_core*',
        ),
        "output_types": "standard",
        "artifact_icon": "user",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.phonepe.app vc 26022705 | 2 rows",
        },
    },
}

import datetime
import json
import math
import os

from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (artifact_processor, does_table_exist_in_db, get_sqlite_db_records, logfunc,
                               null_absent_columns)


def _records(db_path, query):
    """The rows of ``query``; a column this copy of the database lacks is read as NULL."""
    return get_sqlite_db_records(db_path, null_absent_columns(db_path, query))


def _databases(context, name):
    """The kept storage view of every database file named ``name`` (sidecars left out)."""
    return [str(path) for path in unique_files(context) if os.path.basename(str(path)) == name]


def _utc(ms):
    """A UTC datetime from epoch milliseconds, or '' for nothing, zero or a negative value."""
    if isinstance(ms, bool) or not isinstance(ms, (int, float)) or ms <= 0:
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
    except (TypeError, ValueError):
        return {}


def _dict(value):
    return value if isinstance(value, dict) else {}


def _list(value):
    if isinstance(value, dict):
        return [value]
    return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []


def _value(value):
    return '' if value is None else value


def _join(values):
    return '; '.join(str(v) for v in values if v not in (None, ''))


def _party(tstore, txn_type):
    """(name, UPI ID, phone, type, biller account) of the transaction's other end."""
    if txn_type == 'RECEIVED_PAYMENT':
        parties = _list(tstore.get('from'))
    elif txn_type == 'SENT_PAYMENT':
        parties = _list(tstore.get('to'))
    else:
        parties = []
    if parties:
        return (
            _join(p.get('name') or p.get('displayName') for p in parties),
            _join(p.get('fullVpa') or p.get('vpa') for p in parties),
            _join(p.get('phone') for p in parties),
            _join(p.get('type') for p in parties), '',
        )
    feed = _dict(tstore.get('feedSource'))
    if feed:
        return _value(feed.get('providerName')), '', '', '', _value(tstore.get('contactId'))
    if tstore.get('merchantId'):
        return _value(tstore.get('merchantId')), '', '', '', ''
    return '', '', '', '', ''


def _amount(tstore, txn_type):
    if tstore.get('amount') not in (None, ''):
        return tstore.get('amount')
    if txn_type == 'SENT_PAYMENT':
        amounts = [p.get('amount') for p in _list(tstore.get('to'))]
        if amounts and all(isinstance(a, (int, float)) for a in amounts):
            return sum(amounts)
    return ''


def _rupees(paise):
    """paise / 100, or '' when the stored value is not a number."""
    try:
        return round(float(paise) / 100, 2)
    except (TypeError, ValueError):
        return ''


def _instrument(item, accounts=None):
    """'TYPE amount identifier (bank account type)' of one instrument; the bank and type come from the
    accounts row whose account_id the instrument names."""
    ident = item.get('accountNumber') or item.get('maskCardNumber') or item.get('programName') or ''
    vpa = item.get('vpa')
    if vpa:
        ident = f'{ident} via {vpa}' if ident else vpa
    text = ' '.join(str(v) for v in (item.get('type'), item.get('amount'), ident) if v not in (None, ''))
    linked = (accounts or {}).get(item.get('accountId')) if item.get('accountId') not in (None, '') else None
    if linked:
        text += f' ({" ".join(str(v) for v in linked if v)})'
    return text


def _details(tstore, txn_type):
    if tstore.get('amountDetails'):
        return _join(f"{_value(d.get('title'))} {_value(d.get('value'))}".strip()
                     for d in _list(tstore.get('amountDetails')))
    cart = _list(_dict(tstore.get('appFeedContext')).get('cartItems'))
    if cart:
        parts = []
        for item in cart:
            when = _dict(item.get('dateOfTravel')).get('timestampInMillis')
            parts.append(' '.join(str(v) for v in (
                item.get('category'), _dict(item.get('from')).get('stationName'), '->',
                _dict(item.get('to')).get('stationName'), _utc(when), item.get('itemId')) if v not in (None, '')))
        return _join(parts)
    if txn_type == 'P2P_ENRICHMENT':
        return _value(tstore.get('groupId'))
    return ''


@artifact_processor
def get_phonepe_transactions(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'phonepe_core'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'transaction_core'):
            logfunc(f'PhonePe: no transaction_core in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        accounts = {}
        if does_table_exist_in_db(db_path, 'accounts'):
            accounts = {account_id: (bank, kind) for account_id, bank, kind in _records(
                db_path, 'SELECT account_id, bank_id, account_type FROM accounts')
                        if account_id not in (None, '')}
        for row in _records(db_path, '''
                SELECT timestamp_created, timestamp_updated, type, state, tstore_data, instruments,
                       transaction_id, payment_reference
                FROM transaction_core ORDER BY timestamp_created'''):
            created, updated, txn_type, state, tstore_text, instruments_text, txn_id, reference = row
            tstore = _dict(_json(tstore_text))
            context_info = _dict(tstore.get('context'))
            name, vpa, phone, party_type, biller = _party(tstore, txn_type)
            instruments = _list(_json(instruments_text))
            response = tstore.get('responseCode') or _dict(tstore.get('paymentResponse')).get('responseCode')
            data_list.append((
                _utc(created), _utc(updated), _value(txn_type), _value(state),
                _rupees(_amount(tstore, txn_type)), _amount(tstore, txn_type),
                name, vpa, phone, party_type, biller, _value(context_info.get('message')),
                _value(context_info.get('transferMode')), _join(_instrument(i, accounts) for i in instruments),
                _join(i.get('utr') for i in instruments), _value(response),
                _value(tstore.get('processed.errorCode')), _details(tstore, txn_type), _value(txn_id),
                _value(reference), _value(tstore.get('globalPaymentId')),
                _value(_dict(context_info.get('originalTransaction')).get('transactionId')), source,
            ))

    data_headers = (
        ('Created', 'datetime'), ('Updated', 'datetime'), 'Type (as stored)', 'State (as stored)',
        ('Amount (INR)', 'number'), 'Amount (paise, as stored)', 'Counterparty', 'Counterparty UPI ID',
        'Counterparty Phone',
        'Counterparty Type (as stored)', 'Biller Account', 'Message', 'Transfer Mode (as stored)',
        'Owner Instruments', 'UTR', 'Response Code (as stored)', 'Error Code (as stored)', 'Details',
        'Transaction ID', 'Payment Reference', 'Global Payment ID', 'Original Transaction ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_phonepe_bank_accounts(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'phonepe_core'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'accounts'):
            logfunc(f'PhonePe: no accounts table in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        vpas = {}
        if does_table_exist_in_db(db_path, 'vpa_v2'):
            for account_id, vpa, psp, created in _records(
                    db_path, 'SELECT account_id, vpa, psp, created_at FROM vpa_v2 ORDER BY created_at'):
                if not vpa or account_id in (None, ''):
                    continue  # a row with no VPA names no UPI ID; one with no account id joins no account
                vpas.setdefault(account_id, []).append((f'{vpa}@{psp}' if psp else vpa, created))
        for row in _records(db_path, '''
                SELECT account_id, account_holder_name, account_no, bank_id, account_ifsc, account_type,
                       is_primary, is_active, is_linked, upi_lite_activated, vpas
                FROM accounts ORDER BY _id'''):
            (account_id, holder, number, bank, ifsc, kind, primary, active, linked, lite, vpas_text) = row
            ids = vpas.get(account_id) if account_id not in (None, '') else None
            if not ids:
                ids = [(f"{entry.get('vpaPrefix')}@{psp.get('psp')}", psp.get('createdAt'))
                       for entry in _list(_json(vpas_text)) for psp in _list(entry.get('psps'))
                       if entry.get('vpaPrefix') and psp.get('psp')]
            times = [t for _vpa, t in ids if isinstance(t, (int, float)) and t > 0]
            data_list.append((
                _utc(min(times)) if times else '', _utc(max(times)) if times else '', _value(holder),
                _value(number), _value(bank), _value(ifsc), _value(kind),
                _join(f"{vpa} ({_utc(t).strftime('%Y-%m-%d %H:%M:%S')} UTC)" if _utc(t) else vpa for vpa, t in ids),
                _value(primary), _value(active), _value(linked), _value(lite), _value(account_id), source,
            ))

    data_headers = (
        ('First UPI ID Created', 'datetime'), ('Last UPI ID Created', 'datetime'), 'Account Holder',
        'Account Number (as stored)', 'Bank', 'IFSC', 'Account Type', 'UPI IDs', 'Primary (as stored)',
        'Active (as stored)', 'Linked (as stored)', 'UPI Lite Activated (as stored)', 'Account ID',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_phonepe_chat_messages(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'phonepe_core'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'chatMessage'):
            logfunc(f'PhonePe: no chatMessage in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        own = {}
        if does_table_exist_in_db(db_path, 'chatTopicMeta'):
            own = dict(_records(db_path, 'SELECT topicId, ownMemberId FROM chatTopicMeta'))
        members = {}
        if does_table_exist_in_db(db_path, 'topicMember'):
            for member_id, topic, name, merchant, store, phone in _records(db_path, '''
                    SELECT memberId, memberTopicId, phonePeName, merchantName, storeName, maskedPhoneNumber
                    FROM topicMember'''):
                members.setdefault(topic, {})[member_id] = (name or merchant or store or '', _value(phone))
        for number, row in enumerate(_records(db_path, '''
                SELECT createdTime, topicId, sourceMemberId, contentType, content, isDeleted, clientMessageId
                FROM chatMessage ORDER BY createdTime'''), 1):
            created, topic, sender_id, content_type, content_text, deleted, message_id = row
            body = _dict(_dict(_json(content_text)).get('content'))
            topic_members = members.get(topic, {})
            own_id = own.get(topic)
            # Without the topic's own member id the owner cannot be left out of the member list.
            others = [m for k, m in topic_members.items() if k != own_id] if own_id else []
            # A message with no topic id is keyed on itself, not grouped with every other such message.
            if topic not in (None, ''):
                thread = topic
            elif message_id not in (None, ''):
                thread = f'no topic id, message {message_id}'
            else:
                thread = f'no topic id, row {number}'
            if sender_id and own_id and sender_id == own_id:
                direction, sender = 'Sent', 'Owner'
            else:
                # Without the topic's own member id a sender cannot be told from the owner.
                direction = 'Received' if sender_id and own_id else ''
                sender = topic_members.get(sender_id, (sender_id or '', ''))[0] or _value(sender_id)
            kind = content_type or body.get('contentType')
            if body.get('message') not in (None, ''):
                text = body.get('message')
            elif kind == 'PAYMENT_INFO_CARD':
                text = f"Payment card: Rs {_rupees(body.get('amount'))} {_value(body.get('paymentState'))}".strip()
            else:
                text = ''
            data_list.append((
                _utc(created), _utc(body.get('updatedAt')), direction, sender, _join(o[0] for o in others),
                text, _rupees(body.get('amount')), _value(body.get('amount')), _value(body.get('paymentState')), _value(body.get('state')),
                _value(body.get('transactionId')), _value(_dict(body.get('metaData')).get('externalVpa')),
                _value(body.get('instrumentUsed')), _join(o[1] for o in others), _value(kind),
                _value(deleted), _value(message_id), _value(topic), f'{source} | {thread}', source,
            ))

    data_headers = (
        ('Created', 'datetime'), ('Payment Updated', 'datetime'), 'Direction', 'Sender', 'Conversation',
        'Message', ('Amount (INR)', 'number'), 'Amount (paise, as stored)', 'Payment State (as stored)', 'State (as stored)', 'Transaction ID',
        'Card UPI ID', 'Instrument Used', 'Other Member Phone', 'Content Type', 'Deleted (as stored)',
        'Message ID', 'Topic ID', 'Conversation Key', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


def _coordinate(value):
    """A finite float from a stored coordinate, or None for nothing or a value that is not such a number."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _pair(latitude, longitude):
    """(latitude, longitude) as floats when both are valid coordinates, else (None, None)."""
    lat, lon = _coordinate(latitude), _coordinate(longitude)
    if lat is None or lon is None or not -90 <= lat <= 90 or not -180 <= lon <= 180:
        return None, None
    return lat, lon


@artifact_processor
def get_phonepe_locations(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'phonepe_core'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'location'):
            logfunc(f'PhonePe: no location table in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for namespace, kind, manual, data in _records(
                db_path, 'SELECT namespace, type, manual, data FROM location ORDER BY _id'):
            place = _dict(_json(data))
            lat, lon = _pair(place.get('latitude'), place.get('longitude'))
            data_list.append((
                _value(namespace), _value(kind), _value(manual), _value(lat),
                _value(lon), _value(place.get('title')),
                _value(place.get('subLocality')), _value(place.get('locality')), _value(place.get('city')),
                _value(place.get('district')), _value(place.get('state')), _value(place.get('pincode')),
                _value(place.get('country')), source,
            ))

    data_headers = (
        'Namespace (as stored)', 'Type (as stored)', 'Manual (as stored)', ('Latitude', 'latitude'),
        ('Longitude', 'longitude'), 'Title', 'Sub-locality', 'Locality', 'City', 'District', 'State', 'Pincode',
        'Country', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_phonepe_sms(context):
    data_list = []
    sources = []
    for db_path in _databases(context, 'inference_data_provider'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'sms_buffer'):
            logfunc(f'PhonePe: no sms_buffer in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for received, address, body, meta, sms_id in _records(
                db_path, 'SELECT time_received, address, body, complete_meta, id FROM sms_buffer '
                         'ORDER BY time_received'):
            data_list.append((
                _utc(received), _value(address), _value(body), _value(_dict(_json(meta)).get('sub_id')),
                _value(sms_id), source,
            ))

    data_headers = (
        ('Received', 'datetime'), 'Sender Address', 'Body', 'Subscription ID (as stored)', 'ID', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_phonepe_account(context):
    data_list = []
    sources = []
    queries = (
        ('accounts_db', 'account', '''
            SELECT user_id, user_display_name, user_name, user_phone_number, phone_num_e164, user_email,
                   email_verified, phone_number_verified, region_code
            FROM account'''),
        ('phonepe_core', 'users', '''
            SELECT user_id, NULL, user_name, user_phone_number, phone_num_e164, user_email, email_verified,
                   phone_number_verified, region_code
            FROM users ORDER BY _id'''),
    )
    for name, table, query in queries:
        for db_path in _databases(context, name):
            sources.append(db_path)
            if not does_table_exist_in_db(db_path, table):
                continue
            source = context.get_relative_path(db_path)
            for row in _records(db_path, query):
                data_list.append(tuple(_value(v) for v in row) + (f'{name} {table}', source))

    data_headers = (
        'User ID', 'Display Name', 'Name', 'Phone Number', 'Phone (E.164)', 'Email',
        'Email Verified (as stored)', 'Phone Verified (as stored)', 'Region', 'Table', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)
