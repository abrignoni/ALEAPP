__artifacts_v2__ = {
    "get_kleinanzeigenaccount": {
        "name": "kleinanzeigen.de App - Account Details",
        "description": "Extracts Account Details",
        "author": "@BrunoFischerGermany, @AlexisBrignoni, Codex",
        "creation_date": "2024-04-02",
        "last_update_date": "2026-10-04",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": ("Account Registered since (as stored) is the USERPROFILE_USER_SINCE_DATE_KEY "
                  "string exactly as the preferences file holds it. Account Registered since is "
                  "that string converted to UTC, and is filled only when the string parses as "
                  "ISO 8601 and carries its own zone offset or a Z. A string with no offset "
                  "records no zone, so it is not converted and that column is left blank; a "
                  "string that does not parse is also left blank there. No registered corpus "
                  "holds this app, so which form the app writes was not measured; the handling "
                  "was checked on constructed values only."),
        "paths": ('*/com.ebay.kleinanzeigen/shared_prefs/com.ebay.kleinanzeigen_preferences.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "shopping-bag",
    },
    "get_kleinanzeigenrecentsearchescache": {
        "name": "kleinanzeigen.de - Recent Searches Cache",
        "description": "Extracts Recent Searches Cache",
        "author": "@BrunoFischerGermany, @AlexisBrignoni, Codex",
        "creation_date": "2024-04-02",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "",
        "paths": ('*/com.ebay.kleinanzeigen/files/RECENT_SEARCHES_CACHE',),
        "output_types": "standard",
        "artifact_icon": "shopping-bag",
    },
    "get_kleinanzeigennonresettablerecentsearchescache": {
        "name": "kleinanzeigen.de - Non resettable Recent Searches Cache",
        "description": "Recent search terms from kleinanzeigen.de's NON_RESETTABLE_RECENT_SEARCHES_CACHE file, with category and time",
        "author": "@BrunoFischerGermany, @AlexisBrignoni, Codex",
        "creation_date": "2024-04-08",
        "last_update_date": "2026-12-07",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "",
        "paths": ('*/com.ebay.kleinanzeigen/files/NON_RESETTABLE_RECENT_SEARCHES_CACHE',),
        "output_types": "standard",
        "artifact_icon": "shopping-bag",
    },
    "get_kleinanzeigenmessagebox": {
        "name": "kleinanzeigen.de - Messagebox",
        "description": ("One row per conversation in each kleinanzeigen.de message store: the other "
                        "party, the ad it is about, the time and shortened text the store holds "
                        "for the conversation, and how many of its messages the database holds"),
        "author": "@BrunoFischerGermany, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2024-04-13",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": ("Reads both message stores the app has used: the conversations table of "
                  "messageBoxDatabase.db and the conversation_overview table of message-box.db. "
                  "message-box.db keeps its rows in its write-ahead log until a checkpoint, so "
                  "the -wal file is read with it. Every Android user's copy is read and Android "
                  "User names the user whose storage held it; Android User is blank when the "
                  "file's path names no Android user's storage.\n"
                  "For message-box.db: Account Role is the role column, the account's own side "
                  "of the conversation (Buyer or Seller), reported as stored. Counterparty and "
                  "Counterparty Identifier are the seller's name and user ID when Account Role "
                  "is Buyer and the buyer's when it is Seller, the side the app's chat screen "
                  "shows; with any other role they are left blank, and Buyer Name and Seller "
                  "Name carry both sides as stored on every row. Counterparty is the same as Seller "
                  "Name on every row whose Account Role is Buyer. When the account is the buyer "
                  "in every conversation, Account Role holds one value on every row and Buyer "
                  "Name can too. Last Message Time and Last Message Text are the conversation's "
                  "receivedDate and textShortTrimmed; textShortTrimmed can be shorter than the "
                  "message's own text. They are labelled as the last message from the column "
                  "names; the code that updates them was not read. receivedDate "
                  "is written in milliseconds since 1970 UTC, and the app writes 0 when it has "
                  "no date, which is reported blank. Number of Messages counts the "
                  "conversation_message rows the database holds for the conversation, which can "
                  "be fewer than the conversation has, so a conversation can show 0 there while "
                  "Last Message Text holds text. Ad Status and Unread Messages are adStatus and "
                  "unreadMessagesCount as stored, and Unread Messages can hold one value on "
                  "every row. Not reported from conversation_overview: the user ID hash and "
                  "initials columns, boundness, isUnread, userReputation, userReputationContext, "
                  "tags, adImage, adType, adPriceType, the two category ID columns, "
                  "flaggingEnabled, isRatingPossible, userActionRequired and actionPrefix. "
                  "conversation_detail (per-conversation attachment, link, payment and shipping "
                  "flags and the ad price in euro cents, by column name) and "
                  "unread_conversations are not reported. draft_message (conversationId and "
                  "message columns; a draft by its name) is not reported. The sample held no "
                  "row to check it against.\n"
                  "For messageBoxDatabase.db: Last Message Time is sortByDate read as "
                  "milliseconds since 1970 UTC, which is not sourced or measured. Counterparty "
                  "and Counterparty Identifier are counterParty.name and counterParty.identifier. "
                  "Ad Title and Ad Number are ad.displayTitle and ad.identifier. Number of "
                  "Messages is the length of the messages JSON array. Unread Messages is "
                  "unreadCount and Conversation ID is identifier. Account Role, "
                  "Buyer Name, Seller Name, Last Message Text and Ad Status are not read from "
                  "that store and are blank for it.\n"
                  "The meaning of the message-box.db columns was taken from the app's own "
                  "database and chat screen code. Field mapped from a private sample; no sample "
                  "data is recorded for it."),
        "paths": ('*com.ebay.kleinanzeigen/databases/messageBoxDatabase.db*',
                  '*/com.ebay.kleinanzeigen/databases/message-box.db*'),
        "output_types": "standard",
        "artifact_icon": "shopping-bag",
    },
    "get_kleinanzeigenmessages": {
        "name": "kleinanzeigen.de - Messages",
        "description": "Messages exchanged in kleinanzeigen.de conversations, with direction, the other party and the ad",
        "author": "@BrunoFischerGermany, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2024-04-13",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": ("Reads both message stores the app has used: the messages kept as JSON in the "
                  "conversations table of messageBoxDatabase.db, and the conversation_message "
                  "table of message-box.db joined to conversation_overview. message-box.db keeps "
                  "its rows in its write-ahead log until a checkpoint, so the -wal file is read "
                  "with it. Every Android user's copy is read and Android User names the user "
                  "whose storage held it; Android User is blank when the file's path names no "
                  "Android user's storage. Conversation ID groups the conversation view.\n"
                  "For message-box.db: Direction is Outgoing for a boundness of OUTBOUND, which "
                  "the app's chat screen draws as the account's own message, and Incoming for "
                  "INBOUND; any other value is reported as stored. Counterparty is the seller's "
                  "name when the conversation's role is Buyer and the buyer's when it is "
                  "Seller, and is blank with any other role or when the conversation has no "
                  "overview row. Timestamp is the message's receivedDate, written in "
                  "milliseconds since 1970 UTC; Timestamp (as stored) is that number. Whether it "
                  "is the time the message was sent or the time the server received it is not "
                  "established. The app writes 0 when it has no date, which is reported blank. "
                  "Message Text is textShort, the field the chat screen shows in a chat bubble. "
                  "Rows of other message types can have it empty. "
                  "Text (as stored) is the separate text column and can be empty on every row; "
                  "what the app writes there is not established. Message State is localStatus "
                  "lowercased and can hold one value on every row, and Message Type is type as "
                  "stored. Rows are written with INSERT OR REPLACE keyed on messageId, and the "
                  "app deletes messages one at a time and by conversation, so a message removed "
                  "from the store is not shown. Not reported from conversation_message: title, "
                  "subType, attachments, warning, active, the payment, offer, shipping, pickup "
                  "and delivery columns, submissionEnabled, alreadyGiven, the AI reply columns, "
                  "the seeker profile columns and the opt-out flags. What title holds is not "
                  "established.\n"
                  "For messageBoxDatabase.db: Direction is decoded from each message's 'sender' "
                  "value: 'ME' is read as a message sent from this account. No source or "
                  "measurement for that mapping is recorded here; any other sender value is "
                  "reported as stored, and a message with no sender value is left blank. "
                  "Timestamp (as stored) is the message's sortByDate string exactly as the "
                  "database holds it. Timestamp is that string converted to UTC, and is filled "
                  "only when the string parses as ISO 8601 and carries its own zone offset or a "
                  "Z. A string with no offset records no zone, so it is not converted and "
                  "Timestamp is left blank; a string that does not parse is also left blank "
                  "there. No public corpus holds this store, so which form the app writes was "
                  "not measured; the handling was checked on constructed values only. The "
                  "message's state value is lowercased before it is reported. Message Type, "
                  "Text (as stored) and Message ID are blank for this store.\n"
                  "In the conversation view only rows labelled Outgoing are attributed to the "
                  "device owner; a row whose direction value is blank or unrecognized is not "
                  "attributed to the owner.\n"
                  "The meaning of the message-box.db columns was taken from the app's own "
                  "database and chat screen code. Field mapped from a private sample; no sample "
                  "data is recorded for it."),
        "paths": ('*com.ebay.kleinanzeigen/databases/messageBoxDatabase.db*',
                  '*/com.ebay.kleinanzeigen/databases/message-box.db*'),
        "output_types": "standard",
        "artifact_icon": "message",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation ID",
                "conversationLabelColumn": "Counterparty",
                "textColumn": "Message Text",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Counterparty",
                "sentMessageStaticLabel": "Local User"
            }
        },
    }
}

import datetime
import json
import sqlite3

import xmltodict

from scripts.artifacts.storagePathViews import union_view_rows, user_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly, is_sqlite_sidecar


def _ms_to_utc(value):
    if value:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    return ''


def _iso_to_utc(value):
    if not value:
        return ''
    try:
        dt = datetime.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
        if dt.tzinfo is None:
            # The string records no zone, so no instant can be stated for it. The
            # caller reports the stored string in its own text column.
            return ''
        return dt.astimezone(datetime.timezone.utc)
    except (ValueError, TypeError):
        # The column is typed as a date; a value that will not parse is reported as
        # blank rather than passed through into a date column.
        return ''


def _recent_searches(files_found, marker):
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if marker not in file_found:
            continue
        source_path = file_found
        with open(file_found, encoding='utf-8') as fd:
            json_data = json.load(fd)
        for entry in json_data:
            data_list.append((_ms_to_utc(entry.get('termSearchTimestamp')),
                              entry.get('searchTerm', ''),
                              entry.get('category', {}).get('localizedName', '')))
    return data_list, source_path


@artifact_processor
def get_kleinanzeigenrecentsearchescache(context):
    files_found = context.get_files_found()
    data_list, source_path = _recent_searches(files_found, 'RECENT_SEARCHES_CACHE')
    data_headers = (('Search Timestamp', 'datetime'), 'Search Term', 'Category')
    return data_headers, data_list, source_path


@artifact_processor
def get_kleinanzeigennonresettablerecentsearchescache(context):
    files_found = context.get_files_found()
    data_list, source_path = _recent_searches(files_found, 'NON_RESETTABLE_RECENT_SEARCHES_CACHE')
    data_headers = (('Search Timestamp', 'datetime'), 'Search Term', 'Category')
    return data_headers, data_list, source_path


@artifact_processor
def get_kleinanzeigenaccount(context):
    files_found = context.get_files_found()
    keys = ['USERPROFILE_NAME_KEY', 'USERPROFILE_INITIALS', 'LAST_EMAIL_USED', 'AUTH_USER_EMAIL', 'AUTH_USER_ID',
            'USERPROFILE_PHONE_NUMBER_KEY', 'USERPROFILE_ACCOUNT_TYPE_KEY', 'USERPROFILE_USER_SINCE_DATE_KEY',
            'USERPROFILE_LOCATION_LONGITUDE_KEY', 'USERPROFILE_LOCATION_LATITUDE_KEY']
    data_list = []
    source_path = ''
    for file_found in files_found:
        file_found = str(file_found)
        if is_sqlite_sidecar(file_found):
            continue
        if 'com.ebay.kleinanzeigen_preferences.xml' not in file_found:
            continue
        source_path = file_found
        with open(file_found, encoding='utf-8') as fd:
            xml_dict = xmltodict.parse(fd.read())
        string_dict = xml_dict.get('map', {}).get('string', [])
        values = {item.get('@name'): item.get('#text', '') for item in string_dict}
        row = [values.get(k, '') for k in keys]
        since_stored = row[7]  # USERPROFILE_USER_SINCE_DATE_KEY (ISO 8601)
        row[7] = _iso_to_utc(since_stored)
        row.insert(8, since_stored)
        data_list.append(tuple(row))

    data_headers = ('Account Profile Name', 'Account Profile Initials', 'Account Last Used Email Address',
                    'Account Authenticated Email Address', 'Account User Id', ('Account Phone Number', 'phonenumber'),
                    'Account Type', ('Account Registered since', 'datetime'),
                    'Account Registered since (as stored)', 'Saved Location Longitude', 'Saved Location Latitude')
    return data_headers, data_list, source_path


_OLD_STORE = 'messageBoxDatabase.db'
_NEW_STORE = 'message-box.db'


def _store_files(context):
    """[(path, Android user, store name)] for every copy of both message stores."""
    pairs = []
    for name in (_OLD_STORE, _NEW_STORE):
        for path, user in user_files(context, name, keep_differing_views=True):
            pairs.append((path, user, name))
    return pairs


def _counterparty(role, buyer, seller):
    """The other side of the conversation, from the account's own role in it.

    The app's chat screen shows the buyer's details when the account is the seller and
    the seller's otherwise. A role other than Buyer or Seller names no side, so nothing
    is derived and the buyer and seller columns carry the values.
    """
    if role == 'Buyer':
        return seller
    if role == 'Seller':
        return buyer
    return ''


def _direction(boundness):
    if boundness == 'OUTBOUND':
        return 'Outgoing'
    if boundness == 'INBOUND':
        return 'Incoming'
    return boundness if boundness else ''


def _read(context, path, query):
    db = open_sqlite_db_readonly(path)
    if db is None:
        logfunc(f"kleinanzeigen.de: could not open {context.get_relative_path(path)}")
        return None
    try:
        return db.execute(query).fetchall()
    except sqlite3.Error as ex:
        logfunc(f"kleinanzeigen.de: could not read {context.get_relative_path(path)}: {ex}")
        return None
    finally:
        db.close()


def _sorted_newest_first(rows):
    oldest = datetime.datetime.min.replace(tzinfo=datetime.timezone.utc)
    rows.sort(key=lambda row: (bool(row[0]), row[0] or oldest), reverse=True)
    return rows


_OLD_OVERVIEW_QUERY = '''
    SELECT json_extract(counterParty, '$.name'), json_extract(ad, '$.displayTitle'),
    json_extract(ad, '$.identifier'), json_array_length(messages), sortByDate,
    json_extract(counterParty, '$.identifier'), unreadCount, identifier
    FROM conversations ORDER BY sortByDate DESC
'''

_NEW_OVERVIEW_QUERY = '''
    SELECT o.receivedDate, o.role, o.buyerName, o.sellerName, o.buyerUserId, o.sellerUserId,
    o.adTitle, o.adId, (SELECT count(*) FROM conversation_message m
                        WHERE m.conversationId = o.conversationId),
    o.textShortTrimmed, o.adStatus, o.unreadMessagesCount, o.conversationId
    FROM conversation_overview o ORDER BY o.receivedDate DESC
'''


@artifact_processor
def get_kleinanzeigenmessagebox(context):
    data_headers = (('Last Message Time', 'datetime'), 'Counterparty', 'Ad Title', 'Ad Number',
                    'Number of Messages', 'Counterparty Identifier', 'Account Role', 'Buyer Name',
                    'Seller Name', 'Last Message Text', 'Ad Status', 'Unread Messages',
                    'Conversation ID', 'Android User')
    file_rows = []
    source_paths = set()
    for path, user, name in _store_files(context):
        data_list = []
        file_rows.append((path, data_list))
        query = _OLD_OVERVIEW_QUERY if name == _OLD_STORE else _NEW_OVERVIEW_QUERY
        rows = _read(context, path, query)
        source_paths.add(path)
        if rows is None:
            continue
        for r in rows:
            if name == _OLD_STORE:
                data_list.append((_ms_to_utc(r[4]), r[0], r[1], r[2], r[3], r[5], '', '', '', '',
                                  '', r[6], r[7], user))
                continue
            (received, role, buyer, seller, buyer_id, seller_id, ad_title, ad_id, count,
             last_text, ad_status, unread, conversation_id) = r
            data_list.append((_ms_to_utc(received), _counterparty(role, buyer, seller), ad_title,
                              ad_id, count, _counterparty(role, buyer_id, seller_id),
                              role if role is not None else '', buyer, seller, last_text,
                              ad_status, unread, conversation_id, user))
    data_list = _sorted_newest_first(union_view_rows(context, file_rows))
    return data_headers, data_list, '\n'.join(sorted(source_paths))


_OLD_MESSAGES_QUERY = '''
    SELECT json_extract(counterParty, '$.name'), json_extract(ad, '$.displayTitle'),
    json_extract(ad, '$.identifier'), messages, identifier
    FROM conversations ORDER BY sortByDate DESC
'''

_NEW_MESSAGES_QUERY = '''
    SELECT m.receivedDate, m.boundness, o.role, o.buyerName, o.sellerName, m.textShort,
    o.adTitle, o.adId, m.localStatus, m.type, m.text, m.conversationId, m.messageId
    FROM conversation_message m
    LEFT JOIN conversation_overview o ON o.conversationId = m.conversationId
    ORDER BY m.receivedDate DESC
'''


def _old_message_rows(rows, user):
    data_list = []
    for r in rows:
        try:
            messages = json.loads(r[3]) if r[3] else []
        except (ValueError, TypeError):
            messages = []
        for message in messages:
            # Only the 'ME' sender is identified; any other value is reported as
            # stored and a missing sender key leaves the column blank.
            sender = message.get('sender')
            direction = 'Outgoing' if sender == 'ME' else (sender if sender else '')
            stored_date = message.get('sortByDate')
            data_list.append((
                _iso_to_utc(stored_date),
                stored_date if stored_date is not None else '',
                direction, r[0], message.get('text', ''), r[1], r[2],
                str(message.get('state', '')).lower(), '', '', r[4], '', user,
            ))
    return data_list


@artifact_processor
def get_kleinanzeigenmessages(context):
    data_headers = (('Timestamp', 'datetime'), 'Timestamp (as stored)', 'Direction', 'Counterparty',
                    'Message Text', 'Ad Title', 'Ad Number', 'Message State', 'Message Type',
                    'Text (as stored)', 'Conversation ID', 'Message ID', 'Android User')
    file_rows = []
    source_paths = set()
    for path, user, name in _store_files(context):
        data_list = []
        file_rows.append((path, data_list))
        query = _OLD_MESSAGES_QUERY if name == _OLD_STORE else _NEW_MESSAGES_QUERY
        rows = _read(context, path, query)
        source_paths.add(path)
        if rows is None:
            continue
        if name == _OLD_STORE:
            data_list.extend(_old_message_rows(rows, user))
            continue
        for (received, boundness, role, buyer, seller, text_short, ad_title, ad_id, status,
             kind, text, conversation_id, message_id) in rows:
            data_list.append((_ms_to_utc(received), received if received is not None else '',
                              _direction(boundness), _counterparty(role, buyer, seller) or '',
                              text_short, ad_title or '', ad_id or '', str(status or '').lower(),
                              kind, text, conversation_id, message_id, user))
    data_list = _sorted_newest_first(union_view_rows(context, file_rows))
    return data_headers, data_list, '\n'.join(sorted(source_paths))
