"""Builds synthetic Telegram X (org.thunderdog.challegram) TDLib account folders.

Every value is invented: names, phone numbers, identifiers and message texts are placeholders,
not data from a device or from Telegram. Each folder holds a td.binlog encrypted as TDLib
encrypts it when the app sets no key (the raw key "cucumber"), carrying the sqlite_key and
my_id values the parser reads, and a db.sqlite encrypted as SQLCipher 4 with that sqlite_key.
The TDLib objects in db.sqlite are written field by field in the order tdlib/td's parse()
functions read them (format version 57), up to the fields the parser reports; the rest of each
real object is left out, so data built here proves the parser follows that order and says nothing
about the fields after it.

test_telegram_x.py builds its cases with build_account. Run as a script, this module writes the
zip used for the committed test case (make_test_data.py telegramX --case 1 --input <zip>):

    python admin/test/scripts/telegram_x_fixture.py <output zip>
"""
import hashlib
import hmac
import os
import sqlite3
import struct
import sys
import tempfile
import zipfile
import zlib

from Crypto.Cipher import AES

PACKAGE = 'org.thunderdog.challegram'
VERSION = 57
PAGE_SIZE, RESERVE = 4096, 80

#: 2026-01-01T00:00:00Z and later, in Unix seconds.
T0 = 1767225600
ME, ALICE, BOB = 1000001, 1000002, 1000003
GROUP = 2000001                    # basic group id; dialog id -2000001
CHANNEL = 3000001                  # channel id; dialog id -1003000001
SUPERGROUP = 3000002
SECRET = 4001                      # secret chat id; dialog id -1999999995999
CHANNEL_DIALOG = -1000000000000 - CHANNEL
SUPERGROUP_DIALOG = -1000000000000 - SUPERGROUP
SECRET_DIALOG = -2000000000000 + SECRET
UNKNOWN_USER = 1000099             # a user with messages but no stored record


def _server(number):
    return number << 20


# --- TL serialization (TlStorer) -------------------------------------------------------------

def tl_int(value):
    return struct.pack('<i', value)


def tl_uint(value):
    return struct.pack('<I', value)


def tl_long(value):
    return struct.pack('<q', value)


def tl_double(value):
    return struct.pack('<d', value)


def tl_bytes(value):
    if isinstance(value, str):
        value = value.encode('utf-8')
    if len(value) < 254:
        head = bytes([len(value)])
    else:
        head = b'\xfe' + len(value).to_bytes(3, 'little')
    out = head + value
    return out + b'\0' * (-len(out) % 4)


def tl_flags(names, chosen):
    return tl_uint(sum(1 << names.index(name) for name in chosen))


MESSAGE_F1 = ('is_channel_post', 'is_outgoing', 'is_failed_to_send', 'disable_notification', 'contains_mention',
              'from_background', 'disable_web_page_preview', 'clear_draft', 'legacy_have_previous',
              'legacy_have_next', 'has_sender_user_id', 'has_edit_date', 'has_random_id', 'legacy_is_forwarded',
              'legacy_is_reply', 'is_reply_to_random_id', 'is_via_bot', 'has_view_count', 'has_reply_markup',
              'has_ttl', 'has_author_signature', 'legacy_has_forward_author_signature', 'had_reply_markup',
              'contains_unread_mention', 'has_media_album_id', 'legacy_has_forward_from', 'in_game_share',
              'is_content_secret', 'has_send_date', 'has_flags2')
MESSAGE_F2 = ('has_notification_id', 'is_mention_notification_disabled', 'had_forward_info',
              'legacy_has_forward_sender_name', 'has_send_error_code', 'hide_via_bot', 'is_bot_start_message',
              'has_real_forward_from', 'has_legacy_layer', 'hide_edit_date', 'has_restriction_reasons',
              'is_from_scheduled', 'is_copy', 'legacy_has_forward_psa_type', 'has_forward_count', 'has_reply_info',
              'has_sender_dialog_id', 'legacy_has_reply_in_dialog_id', 'has_top_thread_message_id',
              'has_thread_draft_message', 'has_local_thread_message_ids', 'has_linked_top_thread_message_id',
              'is_pinned', 'has_interaction_info_update_date', 'has_send_emoji', 'legacy_is_imported',
              'has_ttl_period', 'has_max_reply_media_timestamp', 'are_media_timestamp_entities_found',
              'has_flags3')
MESSAGE_F3 = ('noforwards', 'has_explicit_sender', 'has_reactions', 'has_available_reactions_generation',
              'update_stickersets_order', 'is_topic_message', 'has_history_generation', 'is_reply_to_story',
              'legacy_has_forward_origin', 'invert_media', 'has_input_reply_to', 'has_replied_message_info',
              'has_forward_info')


def message(message_id, date, sender=None, outgoing=False, text=None, content_type=0, edit_date=None,
            forward=None, pinned=False, views=None, reply_count=None, thread_draft=False, sender_dialog=None,
            entities=(), failed=False, signature=None):
    """One stored Message (MessagesManager::Message::store order), up to and including its content.

    forward: ('user', id) | ('chat', dialog_id) | ('signed chat', (dialog_id, signature)) | ('hidden', name). entities: (type, offset, length).
    """
    f1, f2, f3 = set(), set(), set()
    if outgoing:
        f1.add('is_outgoing')
    if failed:
        f1.add('is_failed_to_send')
    if signature is not None:
        f1.add('has_author_signature')
    if sender is not None:
        f1.add('has_sender_user_id')
    if edit_date:
        f1.add('has_edit_date')
    if views is not None:
        f1.add('has_view_count')
        f2.add('has_forward_count')
    if forward:
        f3.add('has_forward_info')
    if pinned:
        f2.add('is_pinned')
    if reply_count is not None:
        f2.add('has_reply_info')
    if thread_draft:
        f2.add('has_thread_draft_message')
    if sender_dialog is not None:
        f2.add('has_sender_dialog_id')
    f2.add('has_interaction_info_update_date')
    if f3:
        f2.add('has_flags3')
    f1.add('has_flags2')
    out = tl_int(VERSION) + tl_flags(MESSAGE_F1, f1) + tl_flags(MESSAGE_F2, f2)
    if f3:
        out += tl_flags(MESSAGE_F3, f3)
    out += tl_long(message_id)
    if sender is not None:
        out += tl_long(sender)
    out += tl_int(date)
    if edit_date:
        out += tl_int(edit_date)
    if forward:
        kind, value = forward
        if kind == 'user':
            origin = (0b1, tl_long(value))
        elif kind == 'chat':
            origin = (0b110, tl_long(value) + tl_long(_server(7)))
        elif kind == 'signed chat':
            dialog, signature = value
            origin = (0b1110, tl_long(dialog) + tl_long(_server(7)) + tl_bytes(signature.encode()))
        else:
            origin = (0b10000, tl_bytes(value))
        out += tl_uint(0) + tl_uint(origin[0]) + origin[1] + tl_int(date - 3600)
    if views is not None:
        out += tl_int(views) + tl_int(2)
    if reply_count is not None:
        out += tl_uint(0b1100) + tl_int(reply_count) + tl_int(5) + tl_long(CHANNEL) + tl_long(_server(9))
    if signature is not None:
        out += tl_bytes(signature.encode())
    if sender_dialog is not None:
        out += tl_long(sender_dialog)
    if thread_draft:
        return out + b'\x01\x02\x03\x04'  # the parser stops here; the draft is not written out
    out += tl_int(date)  # interaction_info_update_date
    out += tl_int(content_type)
    if content_type == 0:
        out += tl_uint(0) + tl_bytes(text)  # MessageText flags: no web page
        out += tl_int(len(entities)) + b''.join(tl_int(t) + tl_int(o) + tl_int(n) for t, o, n in entities)
    return out


USER_F1 = ('is_received', 'is_verified', 'is_deleted', 'is_bot', 'can_join_groups', 'can_read_all_group_messages',
           'is_inline_bot', 'need_location_bot', 'has_last_name', 'legacy_has_username', 'has_photo',
           'legacy_is_restricted', 'has_language_code', 'have_access_hash', 'is_support', 'is_min_access_hash',
           'is_scam', 'has_cache_version', 'has_is_contact', 'is_contact', 'is_mutual_contact')


def user(first, last, phone, contact=False, mutual=False, bot=False, deleted=False):
    flags = {'is_received', 'have_access_hash', 'has_is_contact'}
    if last:
        flags.add('has_last_name')
    if contact:
        flags.add('is_contact')
    if mutual:
        flags.add('is_mutual_contact')
    if bot:
        flags.add('is_bot')
    if deleted:
        flags.add('is_deleted')
    out = tl_int(VERSION) + tl_flags(USER_F1, flags) + tl_uint(0) + tl_bytes(first)
    if last:
        out += tl_bytes(last)
    return out + tl_bytes(phone) + tl_long(0x1234)


def basic_group(title):
    return tl_int(VERSION) + tl_uint(0) + tl_bytes(title)


def channel(title, megagroup):
    flags = (1 << 12) | (1 << 29) | ((1 << 7) if megagroup else 0)  # use_new_rights, has_flags2, is_megagroup
    status = (2 << 28) | (1 << 14)  # Member, with a rank
    return (tl_int(VERSION) + tl_uint(flags) + tl_uint(0) + tl_long(status) + tl_bytes('rank')
            + tl_long(0x5678) + tl_bytes(title))


def secret_chat(user_id):
    return tl_int(VERSION) + tl_uint(0) + tl_long(0x9abc) + tl_long(user_id)


# --- the account's database ------------------------------------------------------------------

def _messages():
    """(dialog_id, message_id, sender_user_id column, data)."""
    return [
        (ALICE, _server(1), ALICE, message(_server(1), T0 + 60, sender=ALICE, text='Hello from Alice',
                                            entities=((5, 0, 5),))),
        (ALICE, _server(2), ME, message(_server(2), T0 + 120, sender=ME, outgoing=True,
                                         text='Reply with emoji \U0001f600', edit_date=T0 + 180, pinned=True)),
        (ALICE, _server(3), ALICE, message(_server(3), T0 + 240, sender=ALICE, content_type=4)),  # Photo
        (-GROUP, _server(1), BOB, message(_server(1), T0 + 300, sender=BOB, text='x' * 300,
                                           forward=('user', ALICE))),
        (-GROUP, _server(2), UNKNOWN_USER, message(_server(2), T0 + 360, sender=UNKNOWN_USER,
                                                    text='From someone unknown', forward=('hidden', 'Hidden Name'))),
        (CHANNEL_DIALOG, _server(10), CHANNEL_DIALOG,
         message(_server(10), T0 + 420, text='Channel post', views=42, reply_count=3,
                 sender_dialog=CHANNEL_DIALOG, forward=('chat', SUPERGROUP_DIALOG))),
        (SUPERGROUP_DIALOG, _server(5), BOB, message(_server(5), T0 + 480, sender=BOB, thread_draft=True)),
        (SECRET_DIALOG, (T0 + 540) << 20 | 1, ALICE, message((T0 + 540) << 20 | 1, T0 + 540, sender=ALICE,
                                                               text='Secret hello')),
    ]


def build_plain_database(path, rows=None, dialogs=(ALICE, -GROUP, CHANNEL_DIALOG, SUPERGROUP_DIALOG,
                                                     SECRET_DIALOG, BOB), sender_column=True, broken_common=False,
                         messages_table='normal', extra_common=(), dialogs_table=True, common_table=True):
    """A plain SQLite file with 80 bytes reserved at the end of each page, as SQLCipher 4 leaves.

    broken_common renames common.v, so `SELECT k, v FROM common` fails as on a damaged table.
    messages_table 'no data' renames messages.data the same way; 'missing' drops the table.
    """
    connection = sqlite3.connect(path)
    connection.execute(f'PRAGMA page_size={PAGE_SIZE}')
    connection.execute('PRAGMA journal_mode=DELETE')
    connection.execute('VACUUM')
    connection.close()
    with open(path, 'r+b') as database:
        header = bytearray(database.read(PAGE_SIZE))
        header[20] = RESERVE
        header[105:107] = (PAGE_SIZE - RESERVE).to_bytes(2, 'big')  # empty root page: cell area start
        database.seek(0)
        database.write(header)
    connection = sqlite3.connect(path)
    connection.executescript('''
        CREATE TABLE messages (dialog_id INT8, message_id INT8, unique_message_id INT4, sender_user_id INT8,
            random_id INT8, data BLOB, ttl_expires_at INT4, index_mask INT4, search_id INT8, text STRING,
            notification_id INT4, top_thread_message_id INT8, PRIMARY KEY (dialog_id, message_id));
        CREATE TABLE dialogs (dialog_id INT8 PRIMARY KEY, dialog_order INT8, data BLOB, folder_id INT4);
        CREATE TABLE common (k BLOB PRIMARY KEY, v BLOB);
    ''')
    if not sender_column:
        connection.execute('ALTER TABLE messages DROP COLUMN sender_user_id')
    for dialog_id, message_id, sender, data in (_messages() if rows is None else rows):
        if not sender_column:
            connection.execute('INSERT INTO messages (dialog_id, message_id, data) VALUES (?, ?, ?)',
                               (dialog_id, message_id, data))
            continue
        connection.execute('INSERT INTO messages (dialog_id, message_id, sender_user_id, data) VALUES (?, ?, ?, ?)',
                           (dialog_id, message_id, sender, data))
    connection.executemany('INSERT INTO dialogs (dialog_id, dialog_order, data, folder_id) VALUES (?, 0, ?, 0)',
                           [(dialog_id, b'') for dialog_id in dialogs])
    common = [
        (f'us{ME}', user('Owner', 'Account', '15550000001')),
        (f'us{ALICE}', user('Alice', 'Example', '15550000002', contact=True, mutual=True)),
        (f'us{BOB}', user('Bob', '', '', contact=True)),
        ('us1000005', user('', '', '', deleted=True)),
        ('us1000004', user('Helper', 'Bot', '', bot=True)),
        (f'gr{GROUP}', basic_group('Example Group')),
        (f'ch{CHANNEL}', channel('Example Channel', megagroup=False)),
        (f'ch{SUPERGROUP}', channel('Example Supergroup', megagroup=True)),
        (f'sc{SECRET}', secret_chat(ALICE)),
        ('wp1', b'not a record the parser reads'),
        *extra_common,
    ]
    connection.executemany('INSERT INTO common VALUES (?, ?)', [(k.encode(), v) for k, v in common])
    if broken_common:
        connection.execute('ALTER TABLE common RENAME COLUMN v TO value')
    if messages_table == 'no data':
        connection.execute('ALTER TABLE messages RENAME COLUMN data TO payload')
    elif messages_table == 'missing':
        connection.execute('DROP TABLE messages')
    if not dialogs_table:
        connection.execute('DROP TABLE dialogs')
    if not common_table:
        connection.execute('DROP TABLE common')
    connection.commit()
    connection.close()


def _page_iv(number, salt):
    return hashlib.sha256(salt + number.to_bytes(4, 'little')).digest()[:16]


def encrypt_sqlcipher(plain_path, encrypted_path, key, salt=b'S' * 16):
    """SQLCipher 4 with a raw key: AES-256-CBC per page, IV and HMAC-SHA512 in the reserved area."""
    with open(plain_path, 'rb') as plain:
        data = plain.read()
    hmac_key = hashlib.pbkdf2_hmac('sha512', key, bytes(b ^ 0x3a for b in salt), 2, 32)
    out = bytearray()
    for index in range(len(data) // PAGE_SIZE):
        number = index + 1
        page = data[index * PAGE_SIZE:number * PAGE_SIZE]
        start = 16 if number == 1 else 0
        end = PAGE_SIZE - RESERVE
        iv = _page_iv(number, salt)
        cipher = AES.new(key, AES.MODE_CBC, iv).encrypt(page[start:end])
        mac = hmac.new(hmac_key, cipher + iv + number.to_bytes(4, 'little'), hashlib.sha512).digest()
        out += (salt if number == 1 else b'') + cipher + iv + mac
    with open(encrypted_path, 'wb') as encrypted:
        encrypted.write(bytes(out))


# --- td.binlog --------------------------------------------------------------------------------

def _event(event_id, event_type, data, flags=0):
    body = struct.pack('<iqiiq', 28 + len(data) + 4, event_id, event_type, flags, 0) + data
    return body + zlib.crc32(body).to_bytes(4, 'little')


def _key_value(key, value):
    return tl_bytes(key) + tl_bytes(value)


def build_binlog(path, sqlite_key, my_id=ME, key=b'cucumber', salt=b'B' * 32, iv=b'I' * 16, damaged=False,
                 tail=b'', extra_events=()):
    """tail: bytes written after the last event, inside the encrypted stream.
    extra_events: (event type, body) pairs added after the others."""
    derived = hashlib.pbkdf2_hmac('sha256', key, salt, 2, 32)
    key_hash = hmac.new(derived, b'cucumbers everywhere', hashlib.sha256).digest()
    head = _event(1, -3, tl_uint(0) + tl_bytes(salt) + tl_bytes(iv) + tl_bytes(key_hash))
    events = [
        _event(2, 0x4327, _key_value(b'sqlite_key', b'R' * 32)),   # replaced by event 2's rewrite
        _event(3, 0x1f18, _key_value(b'my_id', b'I999')),               # erased below
        _event(4, 0x1f18, _key_value(b'unrelated', b'S value')),
        _event(2, 0x4327, _key_value(b'sqlite_key', sqlite_key), flags=1),
        _event(3, -2, b'', flags=1),
    ]
    if my_id is not None:
        events.append(_event(5, 0x1f18, _key_value(b'my_id', f'I{my_id}'.encode())))
    events += [_event(10 + index, event_type, body) for index, (event_type, body) in enumerate(extra_events)]
    stream = b''.join(events) + tail
    if damaged:
        stream = stream[:-1] + bytes([stream[-1] ^ 0xff])
    encrypted = AES.new(derived, AES.MODE_CTR, nonce=b'', initial_value=iv).encrypt(stream)
    with open(path, 'wb') as binlog:
        binlog.write(head + encrypted)


def build_account(folder, sqlite_key=b'K' * 32, my_id=ME, rows=None, binlog_key=b'cucumber', binlog_sqlite_key=None,
                  sender_column=True, dialogs=None, broken_common=False, messages_table='normal', extra_common=(),
                  dialogs_table=True, common_table=True):
    """Write td.binlog and an encrypted db.sqlite into folder; return their paths.

    binlog_sqlite_key, when given, is the sqlite_key written to td.binlog instead of the database's own.
    """
    os.makedirs(folder, exist_ok=True)
    binlog = os.path.join(folder, 'td.binlog')
    database = os.path.join(folder, 'db.sqlite')
    build_binlog(binlog, binlog_sqlite_key or sqlite_key, my_id=my_id, key=binlog_key)
    with tempfile.TemporaryDirectory() as scratch:
        plain = os.path.join(scratch, 'plain.db')
        extra = {} if dialogs is None else {'dialogs': dialogs}
        build_plain_database(plain, rows=rows, sender_column=sender_column, broken_common=broken_common,
                             messages_table=messages_table, extra_common=extra_common,
                             dialogs_table=dialogs_table, common_table=common_table, **extra)
        encrypt_sqlcipher(plain, database, sqlite_key)
    return binlog, database


def write_zip(target):
    with tempfile.TemporaryDirectory() as scratch:
        with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
            for root, folder_name, key, my_id, rows, wrong in (
                    ('data/data', 'tdlib', b'K' * 32, ME, None, None),
                    ('data/data', 'tdlib1', b'L' * 32, None, _messages()[3:6], None),
                    ('data/user/10', 'tdlib', b'M' * 32, ME, _messages()[:3], None),
                    ('data/user/10', 'tdlib1', b'N' * 32, ME, None, b'W' * 32)):
                relative = f'{root}/{PACKAGE}/files/{folder_name}'
                for path in build_account(os.path.join(scratch, relative), sqlite_key=key, my_id=my_id, rows=rows,
                                          binlog_sqlite_key=wrong):
                    archive.write(path, f'{relative}/{os.path.basename(path)}')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    write_zip(sys.argv[1])
