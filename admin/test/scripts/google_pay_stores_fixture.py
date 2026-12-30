"""Builds synthetic Google Pay (com.google.android.apps.nbu.paisa.user) app data for the artifacts that
read its messages and its protocache stores: Google Pay Messages, Cached Search Transactions, Linked
Accounts and Autopay Mandates.

Every value is invented. The protobuf is written here from the wire format by an encoder that shares no
code with scripts/artifacts/googlePay.py, so a case cut from this data checks the parser's decoding
against an independent encoding, not against itself. The table, column, cache and field numbers are the
ones the parser reads. What an installed app writes was observed on one device and is described in the
artifacts' notes; this data says nothing about it.

Cases built on purpose: a payment card that names the owner, a message card with no poster, one from a
third poster, a message in a merchant's conversation, a second session whose cards reuse a conversation ID
and name no owner, a card that is neither a message nor a payment, a search entry held by two cached results, one with no payment
reference, one with neither a card ID nor a reference, a cache row of another cache, an instrument
cached twice, an entry with no account of its own, a mandate with no cached details and a mandate whose
cached details carry labels the parser does not look for.

    python admin/test/scripts/google_pay_stores_fixture.py <output.zip | output folder>

A folder must be empty or not exist yet. The zip is the input for make_test_data.py:

    python admin/test/scripts/make_test_data.py googlePay --case 2 --input <output.zip>
"""
import base64
import pathlib
import sqlite3
import sys
import tempfile
import zipfile

SESSION, SECOND_SESSION = 'Ssynthetic1', 'Ssynthetic2'
SESSIONS = 'Dump/data/data/com.google.android.apps.nbu.paisa.user/files/.mfca/sessions'
ROOT = f'{SESSIONS}/{SESSION}'
MEMBER_TIME = (2026, 12, 23, 0, 0, 0)
OWNER, FRIEND, SHOP, THIRD = 'actorOwner', 'actorFriend', 'actorShop', 'actorThird'
OWNER_VPA = 'owner@okexample'


# ---- protobuf wire format ---------------------------------------------------------------------------

def varint(number):
    out = bytearray()
    while True:
        byte = number & 0x7F
        number >>= 7
        out.append(byte | (0x80 if number else 0))
        if not number:
            return bytes(out)


def field(number, value):
    """One field: an int as a varint, text or bytes as length-delimited."""
    if isinstance(value, int):
        return varint(number << 3) + varint(value)
    if isinstance(value, str):
        value = value.encode('utf-8')
    return varint(number << 3 | 2) + varint(len(value)) + value


def msg(*fields):
    """A message from (number, value) pairs, in the order given; a field may repeat."""
    return b''.join(field(number, value) for number, value in fields)


def nest(value, *path):
    """``value`` at field path[-1] of a message at path[-2] and so on up to a message holding path[0]."""
    for number in reversed(path):
        value = msg((number, value))
    return value


# ---- conversation/data.db ---------------------------------------------------------------------------

def person(actor, name, vpa=None):
    profile = [(1, name)]
    if vpa is not None:
        profile.append((5, nest(vpa, 1, 1)))
    return msg((7, actor), (8, msg(*profile)))


def chat_card(conversation, poster, other, text, code):
    body = [(4, msg((1, conversation)))]
    if poster is not None:
        body.append((6, poster))
    body += [(81, other), (207, msg((1, text), (2, code)))]
    return msg((2, msg(*body)))


def payment_card(txn_id, time_ms, units):
    txn = msg((1, txn_id), (2, time_ms), (3, msg((1, 'INR'), (2, units))), (5, msg((1, 10))))
    # Paid by the owner, who also posted the card: the payer's UPI ID (7.2.4.10000.1) is the poster's.
    leg = msg((2, nest(OWNER_VPA, 4, 10000, 1)))
    return msg((2, msg((6, person(OWNER, 'Owner Example', OWNER_VPA)), (50, msg((1, txn), (7, leg), (13, 2))))))


def conversation_cards():
    friend, owner = person(FRIEND, 'Asha Example'), person(OWNER, 'Owner Example')
    shop = msg((7, SHOP), (10, msg((1, 'Shop Example'))))
    return [
        ('chat-1', chat_card('/v1/conv-a', friend, friend, 'Hello from the fixture', 1), 1767261600000),
        ('chat-2', chat_card('/v1/conv-a', owner, friend, 'A reply | with a bar', 2), 1767261660000),
        ('chat-3', chat_card('/v1/conv-a', None, friend, 'No poster on this card', 2), 1767261720000),
        ('chat-4', chat_card('/v1/conv-shop', owner, shop, 'To a merchant', 2), 1767261780000),
        ('chat-5', chat_card('/v1/conv-a', person(THIRD, 'Third Example'), friend, 'From a third poster', 2),
         1767261840000),
        ('pay-1', payment_card(9001, 1767265200000, 120), 1767265200000),
        ('reward-1', msg((2, msg((205, msg((5, msg((1, 'A reward card')))))))), 1767268800000),
    ]


def second_session_cards():
    """The same conversation ID in another account's session, with no payment card to name its owner."""
    friend = person(FRIEND, 'Asha Example')
    return [('chat-1', chat_card('/v1/conv-a', friend, friend, 'In the second session', 1), 1767261900000)]


def conversation_db(path, cards):
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE conversation_card (card_id TEXT PRIMARY KEY, paisa_conversation_card BLOB, '
               'last_updated_timestamp INTEGER, card_creation_timestamp INTEGER)')
    db.executemany('INSERT INTO conversation_card VALUES (?, ?, ?, ?)',
                   [(card_id, blob, created, created) for card_id, blob, created in cards])
    db.commit()
    db.close()


# ---- protocache/data.db -----------------------------------------------------------------------------

def cache_db(path, rows):
    """rows: (cache_name, key_base64, value_data, write_ms)."""
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE CacheData (cache_name TEXT, key_base64 TEXT, value_data BLOB, write_ms INTEGER, '
               'access_ms INTEGER, is_valid INTEGER)')
    db.executemany('INSERT INTO CacheData VALUES (?, ?, ?, ?, ?, 1)',
                   [(name, key, value, write, write) for name, key, value, write in rows])
    db.commit()
    db.close()


def reference(txn_id):
    return base64.urlsafe_b64encode(msg((1, str(txn_id)), (2, 2))).decode().rstrip('=')


def search_entry(name, units, seconds, style, direction=None, txn_id=None, card_id=None):
    fields = [(1, name), (5, msg((2, msg((1, 'INR'), (2, units), (3, 0))), (9, msg((1, style)))))]
    if direction is not None:
        fields.append((6, direction))
    if txn_id is not None:
        fields.append((7, nest(reference(txn_id), 3, 1, 8, 1, 1)))
    where = [(1, msg((1, seconds), (2, 500000000)))]
    if card_id is not None:
        where.append((5, card_id))
    fields.append((13, msg(*where)))
    return msg((1, msg((7, nest(1, 2, 2)), (22, msg(*fields)))))


def search_rows():
    carded = search_entry('Shop Example', 120, 1767265200, 9, direction=1, txn_id=9001, card_id='CARD1')
    uncarded = search_entry('Asha Example', 75, 1767268800, 16, direction=2, txn_id=9002, card_id='CARD2')
    no_reference = search_entry('Autopay Example', 300, 1767272400, 25, card_id='CARD3')
    bare = search_entry('Bare Example', 5, 1767276000, 9, direction=1)
    header_only = msg((1, msg((7, nest(1, 2, 2)), (17, nest('a month header', 1, 2)))))
    return [
        ('financial_inference_engine.unified_search', 'QQ', header_only + carded + uncarded, 1767300000000),
        ('financial_inference_engine.unified_search', 'Qg', carded + no_reference + bare, 1767303600000),
        ('financial_inference_engine.unified_suggest', 'Qw',
         search_entry('Not A Result', 1, 1767265200, 9, direction=1, card_id='CARD9'), 1767303600000),
    ]


def instrument(instrument_id, vpa):
    account = msg((1, msg((1, 91), (2, 9000000001))), (2, 'XXXXXX1234'), (3, vpa), (10, 'EXMP0000001'),
                  (11, msg((1, 'Example Bank'))))
    return msg((1, msg((1, instrument_id), (3, '1234'), (4, 'EXAMPLE'), (7, 1), (13, 'Savings account'),
                       (10000, account), (6, 'HOLDER EXAMPLE'))))


def balance(instrument_id, related):
    return msg((1, msg((1, instrument_id), (3, '1234'), (4, 'EXAMPLE'), (13, 'UPI Lite'),
                       (10004, msg((6, msg((1, 91), (2, 9000000001))), (8, related))))))


def limit(units, nanos):
    return (f'<font colorStyle="onSurfaceColor">Up to</font> '
            f'<money_view units="{units}" nanos="{nanos}" currency="INR" style="plain"/>')


def mandate(mandate_id, merchant, vpa, units, nanos, status, last):
    line = msg((1, merchant), (2, vpa), (3, vpa), (4, limit(units, nanos)), (6, status), (8, 'As presented'))
    return msg((1, line), (100, msg((1, msg((1, mandate_id))), (2, msg((101, last))))))


def detail(mandate_id, pairs):
    rows = b''.join(field(2, msg((1, f'<font textColor="onSurfaceColor">{label}</font>'),
                                 (2, f'<font textColor="onSurfaceVariantColor">{value}</font>')))
                    for label, value in pairs)
    return msg((1, msg((1, mandate_id))), (6, nest(rows, 6, 1, 2, 3, 1, 1)))


def upi_rows():
    listed = nest(msg(
        (3, mandate('MAND1', 'Merchant A', 'merchanta@okexample', 299, 0,
                    'Autopay cancelled \u2022 1 payment completed', 'Executed on 1 Jan 2026, 9:30\u202fpm')),
        (3, mandate('MAND2', 'Merchant B', 'merchantb@okexample', 49, 500000000,
                    'Autopay on \u2022 2 payments completed', 'Executed on 2 Jan 2026, 8:00\u202fam')),
        (3, mandate('MAND3', 'Merchant C', 'merchantc@okexample', 1000, 0,
                    'Autopay request expired', ''))), 1, 1)
    known = detail('MAND1', [
        ('Autopay limit', limit(299, 0)),
        ('Start date', '<tstr type="timestamp" value="1767205800000" format="date"></tstr>'),
        ('End date', '<tstr type="timestamp" value="1798741799000" format="date"></tstr>'),
        ('Notes/description', 'Synthetic subscription &amp; more'),
        ('Payment method', '<semantics label="Example Bank ending with 1 2 3 4">Example Bank \u2022\u2022\u2022\u2022 1234'
                           '</semantics>'),
        ('Unique Autopay number', '<semantics label="s y n t h">synthautopaynumber0001@okexample</semantics>'),
        ('Merchant reference ID', 'synthref0001'),
    ])
    other_labels = detail('MAND2', [
        ('Date de d\u00e9but', '<tstr type="timestamp" value="1767205800000" format="date"></tstr>'),
    ])
    return [
        ('proto_cache.get_all_registered_instruments', 'QQ', instrument(111, 'holder@okexample'), 1767200000000),
        ('proto_cache.get_all_registered_instruments', '',
         instrument(111, 'holder@okexample') + instrument(112, 'holder-1@okexample') + balance(113, 111),
         1767300000000),
        ('proto_cache.list_mandates', 'QQ', nest(1, 1, 3, 1), 1767300000000),
        ('proto_cache.list_mandates', 'Qg', listed, 1767300001000),
        ('proto_cache.get_mandate', 'Qw', known, 1767300002000),
        ('proto_cache.get_mandate', 'RA', other_labels, 1767300003000),
    ]


# ---- writing ----------------------------------------------------------------------------------------

def tree():
    """{path under the sessions folder: bytes} of the four databases."""
    files = {}
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder)
        conversation_db(folder / 'conversation.db', conversation_cards())
        conversation_db(folder / 'second.db', second_session_cards())
        cache_db(folder / 'search.db', search_rows())
        cache_db(folder / 'upi.db', upi_rows())
        files[f'{SECOND_SESSION}/conversation/data.db'] = (folder / 'second.db').read_bytes()
        files[f'{SESSION}/conversation/data.db'] = (folder / 'conversation.db').read_bytes()
        files[f'{SESSION}/financialInferenceConfigs/protocache/data.db'] = (folder / 'search.db').read_bytes()
        files[f'{SESSION}/upiConfigs/protocache/data.db'] = (folder / 'upi.db').read_bytes()
    return files


def write(target):
    target = pathlib.Path(target)
    files = tree()
    if target.suffix == '.zip':
        with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
            for name in sorted(files):
                archive.writestr(zipfile.ZipInfo(f'{SESSIONS}/{name}', MEMBER_TIME), files[name])
        return
    if target.exists() and any(target.iterdir()):
        raise SystemExit(f'{target} is not empty')
    for name, data in files.items():
        path = target / SESSIONS / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    write(sys.argv[1])
