"""Telegram X (org.thunderdog.challegram): accounts, chats, messages and users from TDLib's stores.

Telegram X is built on TDLib, not on Telegram's Android source, so it keeps no cache4.db. Each
account has a ``files/tdlib<N>/`` folder (``tdlib`` for the first) holding TDLib's
``td.binlog`` and ``db.sqlite`` with its -wal.

Both are encrypted, and both open without anything from outside the extraction. Telegram X sets
no database key: ``setTdlibParameters`` gets ``databaseEncryptionKey = null`` (Tdlib.java,
TGX-Android/Telegram-X), and the first public version called ``checkDatabaseEncryptionKey()``
with no key. TDLib replaces an empty key with the raw key "cucumber" (``TdDb::as_db_key``) and
encrypts the binlog with it (AES-256-CTR, key from PBKDF2-HMAC-SHA256 with 2 iterations over the
salt in the binlog's first event, checked against the stored HMAC of "cucumbers everywhere";
``tddb/td/db/binlog/Binlog.cpp``). A key that is not empty also makes TDLib encrypt db.sqlite
(``encrypt_sqlite = encrypt_binlog``, ``TdDb.cpp``) with a random 32-byte key it keeps in the
binlog's key-value store as ``sqlite_key``. db.sqlite is SQLCipher 4 with that raw key.

Messages, users, groups and channels are TDLib objects serialized with ``log_event_store``: a
format version, then the fields ``parse()`` reads in order. This parser reads each object only up
to the fields it reports, following ``MessagesManager::Message::parse``, the Text case of
``parse(MessageContent)``, ``MessageForwardInfo``, ``MessageOrigin``, ``MessageReplyInfo``,
``UserManager::User::parse``, ``ChatManager::Chat::parse`` and ``ChatManager::Channel::parse``
(tdlib/td). Fields it does not read that stand before what it reports (a thread draft, or the
reply counters' preview of channels) leave that message's text undecoded, and the row says so.
"""

__artifacts_v2__ = {
    "telegram_x_accounts": {
        "name": "Telegram X - Accounts",
        "description": "Telegram X accounts found on the device: each TDLib account folder, the account's "
                       "user and whether its database was read.",
        "author": "@prcharan592",
        "creation_date": "2026-12-18",
        "last_update_date": "2026-12-18",
        "requirements": "pycryptodome",
        "category": "Messaging",
        "notes": ('Each account folder\'s td.binlog is decrypted with TDLib\'s built-in key ("cucumber"), which TDLib '
                  'uses because Telegram X sets no key; db.sqlite is then decrypted with the sqlite_key the binlog '
                  'holds, and its -wal is replayed. A decrypted copy is written under the report folder '
                  "(telegram_x_decrypted) and read from there; the evidence is not changed. The binlog's events are "
                  'replayed as TDLib replays them: a rewritten event replaces the earlier one with its id and an '
                  'erased one is dropped. An event with an invalid size ends the replay, and the log then says how much '
                  'of the binlog was read. TDLib objects are read in the order their parse() functions read them, for '
                  'the stored format version. No password, login key or authorization key is reported. User ID is the'
                  " my_id option TDLib keeps in the binlog; Name and Phone come from that user's stored record in "
                  'db.sqlite, and are blank when it has none. Account Folder is the tdlib folder name, or the '
                  "account's path in the input when two accounts there share the folder name and Android user. "
                  'Database says whether db.sqlite was read, or why not; '
                  'a database in which any page fails authentication is not read. '
                  'Chats counts the distinct chat identifiers in the dialogs and messages tables, and Messages the rows of the '
                  'messages table; each is blank when a table it needs is missing or cannot be read, and the log '
                  'says which. Checked on two private extractions (TDLib format version 57): every database '
                  'decrypted with every page authenticated, every message was read through its content, and each '
                  'decoded text matched the offsets of its formatting entities. None of the public images listed in '
                  'admin/image_manifest.json was checked here for Telegram X; the test fixture is synthetic. On the '
                  'checked extractions Android User held one value, 0, on every row, and Database was read for every '
                  'account folder holding a db.sqlite; one folder held only td.binlog and shows not read.'),
        "paths": ('*/org.thunderdog.challegram/files/tdlib*/td.binlog',
                  '*/org.thunderdog.challegram/files/tdlib*/db.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "user",
    },
    "telegram_x_chats": {
        "name": "Telegram X - Chats",
        "description": "Chats TDLib keeps for each Telegram X account, with their names and the "
                       "number and dates of the messages stored for them.",
        "author": "@prcharan592",
        "creation_date": "2026-12-18",
        "last_update_date": "2026-12-18",
        "requirements": "pycryptodome",
        "category": "Messaging",
        "notes": ('Each account folder\'s td.binlog is decrypted with TDLib\'s built-in key ("cucumber"), which TDLib '
                  'uses because Telegram X sets no key; db.sqlite is then decrypted with the sqlite_key the binlog '
                  'holds, and its -wal is replayed. A decrypted copy is written under the report folder '
                  "(telegram_x_decrypted) and read from there; the evidence is not changed. The binlog's events are "
                  'replayed as TDLib replays them: a rewritten event replaces the earlier one with its id and an '
                  'erased one is dropped. An event with an invalid size ends the replay, and the log then says how much '
                  'of the binlog was read. TDLib objects are read in the order their parse() functions read them, for '
                  'the stored format version. No password, login key or authorization key is reported. A chat is '
                  "listed when TDLib's dialogs table or messages table holds it. Chat Type follows the chat "
                  "identifier's range (DialogId::get_type): Private chat, Group (a basic group), Channel or "
                  'Supergroup (a channel record whose is_megagroup flag is set), or Secret chat; it is Invalid chat '
                  'ID for 0, for the two zero offsets of the channel and secret chat ranges, and for an identifier '
                  'outside every range. Chat Name is the '
                  "user's first and last name, the group's or channel's title, or the other user's name for a secret "
                  'chat, from the records in the common table; it is blank when TDLib keeps no record. Messages '
                  'counts the rows of the messages table for the chat, and First Message and Last Message are the '
                  'earliest and latest date among those rows whose record could be read: a chat can have more history'
                  ' on the server than the device holds. Messages is blank when the messages table is missing or '
                  'cannot be read. Last Message is blank on many rows, as is First'
                  ' Message: a chat with no stored message has neither. Checked on two private extractions (TDLib '
                  'format version 57): every database decrypted with every page authenticated, every message was read'
                  ' through its content, and each decoded text matched the offsets of its formatting entities. None '
                  'of the public images listed in admin/image_manifest.json was checked here for Telegram X; the test'
                  ' fixture is synthetic. On the checked extractions Android User held one value, 0, on every row, '
                  'and on the extraction with one account Account Folder held one value on every row.'),
        "paths": ('*/org.thunderdog.challegram/files/tdlib*/td.binlog',
                  '*/org.thunderdog.challegram/files/tdlib*/db.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "message-square",
    },
    "telegram_x_messages": {
        "name": "Telegram X - Messages",
        "description": "Messages TDLib stores for each Telegram X account: date, chat, sender, "
                       "direction, content type and the text of text messages.",
        "author": "@prcharan592",
        "creation_date": "2026-12-18",
        "last_update_date": "2026-12-24",
        "requirements": "pycryptodome",
        "category": "Messaging",
        "notes": ("Original Message Sent is the date in the forward information, which TDLib describes as when the "
                 "message was originally sent "
                 "(https://github.com/tdlib/td/blob/efc8bd090f5e26358dab9019714202c79ce5723e/td/generate/scheme/td_api.tl#L3794-L3800). "
                 "It is not when it was forwarded. "
                 'Each account folder\'s td.binlog is decrypted with TDLib\'s built-in key ("cucumber"), which TDLib '
                  'uses because Telegram X sets no key; db.sqlite is then decrypted with the sqlite_key the binlog '
                  'holds, and its -wal is replayed. A decrypted copy is written under the report folder '
                  "(telegram_x_decrypted) and read from there; the evidence is not changed. The binlog's events are "
                  'replayed as TDLib replays them: a rewritten event replaces the earlier one with its id and an '
                  'erased one is dropped. An event with an invalid size ends the replay, and the log then says how much '
                  'of the binlog was read. TDLib objects are read in the order their parse() functions read them, for '
                  'the stored format version. No password, login key or authorization key is reported. Date and '
                  "Edited are the message's date and edit_date (Unix seconds, shown in UTC). Message ID is the server"
                  ' message number, the stored TDLib identifier shifted right by 20 bits; it is blank for a message '
                  'that has no server number yet or whose identifier is not a valid server one (MessageId::is_server). Sender ID is the sender_user_id column, which holds '
                  'the sending user or, for a message sent as a channel or group, that chat; where that column is '
                  'missing, empty or not a number, it is the sender the message record stores (the user, or the chat a message '
                  'was sent as). A row with no chat identifier is not listed, and the log counts such rows. Direction is Outgoing '
                  "when TDLib's is_outgoing flag is set, otherwise Incoming. Send Failed is Yes when TDLib's "
                  'is_failed_to_send flag is set, which MessagesManager::fail_send_message sets when sending the '
                  "message failed. Content Type is TDLib's "
                  "MessageContentType name; Text is read for Text messages only, so a photo's or video's caption is "
                  'not shown. Forwarded From names the original sender, chat, hidden sender name or signature that '
                  "the forward information holds, with a chat's author signature added as (signed: ...) when it "
                  'holds both. Author Signature is the author_signature the message itself stores (a signed channel '
                  'post). Decoding Note names the field that stopped this parser before the '
                  'content, when one did, or says that the record is damaged, that its text holds bytes that are not '
                  'valid UTF-8 (shown as U+FFFD), or that an empty message_id column left '
                  "the record's identifier unchecked. A row whose data column is empty or cannot be decoded is listed "
                  'with its column values only (chat, message and sender identifiers), and Decoding Note says why; a '
                  'record that names another message identifier than its row is not listed, and the log counts such '
                  'rows. Scheduled messages, stories, the files '
                  'and notification_groups tables, and the media files in the account folders (profile_photos, '
                  "stickers, documents and the like) are not read, so a message's media is not linked. Thread joins "
                  'the account folder, Android user and chat identifier for the conversation view; when two accounts '
                  "in the input share a folder name and Android user, it uses the account's path in the input instead "
                  'of the two. Checked on two private '
                  'extractions (TDLib format version 57): every database decrypted with every page authenticated, '
                  'every message was read through its content, and each decoded text matched the offsets of its '
                  'formatting entities. None of the public images listed in admin/image_manifest.json was checked '
                  'here for Telegram X; the test fixture is synthetic. On the checked extractions Android User held '
                  'one value, 0, on every row, Decoding Note was empty on every row, and Send Failed was No on every row '
                  '(no stored message had is_failed_to_send set). On the extraction with one '
                  'account Account Folder held one value on every row.'),
        "paths": ('*/org.thunderdog.challegram/files/tdlib*/td.binlog',
                  '*/org.thunderdog.challegram/files/tdlib*/db.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "message-circle",
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Thread",
                "conversationLabelColumn": "Chat Name",
                "textColumn": "Text",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Date",
                "senderColumn": "Sender Name",
            }
        },
    },
    "telegram_x_users": {
        "name": "Telegram X - Users",
        "description": "Telegram users TDLib keeps for each Telegram X account: name, phone number "
                       "and contact, bot and deleted flags.",
        "author": "@prcharan592",
        "creation_date": "2026-12-18",
        "last_update_date": "2026-12-18",
        "requirements": "pycryptodome",
        "category": "Messaging",
        "notes": ('Each account folder\'s td.binlog is decrypted with TDLib\'s built-in key ("cucumber"), which TDLib '
                  'uses because Telegram X sets no key; db.sqlite is then decrypted with the sqlite_key the binlog '
                  'holds, and its -wal is replayed. A decrypted copy is written under the report folder '
                  "(telegram_x_decrypted) and read from there; the evidence is not changed. The binlog's events are "
                  'replayed as TDLib replays them: a rewritten event replaces the earlier one with its id and an '
                  'erased one is dropped. An event with an invalid size ends the replay, and the log then says how much '
                  'of the binlog was read. TDLib objects are read in the order their parse() functions read them, for '
                  'the stored format version. No password, login key or authorization key is reported. One row per '
                  'us<id> record in the common table: the users TDLib has received, not only contacts. Contact and '
                  "Mutual Contact are TDLib's is_contact and is_mutual_contact flags, blank when the record predates "
                  "those flags. Account Owner is Yes for the user whose id is the binlog's my_id option, and blank "
                  "on every row of an account folder whose binlog holds no my_id. A user's usernames and profile "
                  'photo are stored after the fields read here and are '
                  'not shown. Checked on two private extractions (TDLib format version 57): every database decrypted '
                  'with every page authenticated, every message was read through its content, and each decoded text '
                  'matched the offsets of its formatting entities. None of the public images listed in '
                  'admin/image_manifest.json was checked here for Telegram X; the test fixture is synthetic. On the '
                  'checked extractions Android User held one value, 0, on every row. On the extraction with one '
                  'account Account Folder held one value on every row, and Contact and Mutual Contact held one value,'
                  ' No, on every row.'),
        "paths": ('*/org.thunderdog.challegram/files/tdlib*/td.binlog',
                  '*/org.thunderdog.challegram/files/tdlib*/db.sqlite*'),
        "output_types": "standard",
        "artifact_icon": "users",
    },
}

import collections
import hashlib
import hmac
import os
import re
import sqlite3
import struct
import zlib

from Crypto.Cipher import AES

from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, get_sqlite_db_records, logfunc
from scripts.sqlcipher_decrypt import decrypt_sqlcipher_db

PACKAGE = 'org.thunderdog.challegram'

_BINLOG_KEY = b'cucumber'
_BINLOG_KEY_HASH_SALT = b'cucumbers everywhere'
_ENCRYPTION_EVENT, _EMPTY_EVENT = -3, -2
_REWRITE = 1
_BINLOG_PMC, _CONFIG_PMC = 0x4327, 0x1f18
_EVENT_HEADER, _EVENT_TAIL = 28, 4

_SQLCIPHER_SETTINGS = ((4096, 'sha512'), (1024, 'sha1'))  # SQLCipher 4, then 3 (cipher_compatibility)

SUPPORT_64BIT_IDS = 33
ADD_ACCESS_HASH_TO_SECRET_CHAT = 5
MAKE_PARTICIPANT_FLAGS_64BIT = 46
ADD_USER_FLAGS2 = 48
ADD_MESSAGE_TEXT_FLAGS = 49

ZERO_CHANNEL_ID = -1000000000000
ZERO_SECRET_CHAT_ID = -2000000000000
MAX_CHAT_ID = 999999999999
MAX_USER_ID = (1 << 40) - 1
MAX_MONOFORUM_CHANNEL_ID = 3000000000000
INVALID_CHAT = 'Invalid chat ID'
MAX_CHANNEL_ID = 1000000000000 - (1 << 31)
SERVER_ID_SHIFT = 20

CONTENT_TYPES = (
    'Text', 'Animation', 'Audio', 'Document', 'Photo', 'Sticker', 'Video', 'VoiceNote', 'Contact', 'Location',
    'Venue', 'ChatCreate', 'ChatChangeTitle', 'ChatChangePhoto', 'ChatDeletePhoto', 'ChatDeleteHistory',
    'ChatAddUsers', 'ChatJoinedByLink', 'ChatDeleteUser', 'ChatMigrateTo', 'ChannelCreate', 'ChannelMigrateFrom',
    'PinMessage', 'Game', 'GameScore', 'ScreenshotTaken', 'ChatSetTtl', 'Unsupported', 'Call', 'Invoice',
    'PaymentSuccessful', 'VideoNote', 'ContactRegistered', 'ExpiredPhoto', 'ExpiredVideo', 'LiveLocation',
    'CustomServiceAction', 'WebsiteConnected', 'PassportDataSent', 'PassportDataReceived', 'Poll', 'Dice',
    'ProximityAlertTriggered', 'GroupCall', 'InviteToGroupCall', 'ChatSetTheme', 'WebViewDataSent',
    'WebViewDataReceived', 'GiftPremium', 'TopicCreate', 'TopicEdit', 'SuggestProfilePhoto', 'WriteAccessAllowed',
    'RequestedDialog', 'WebViewWriteAccessAllowed', 'SetBackground', 'Story', 'WriteAccessAllowedByRequest',
    'GiftCode', 'Giveaway', 'GiveawayLaunch', 'GiveawayResults', 'GiveawayWinners', 'ExpiredVideoNote',
    'ExpiredVoiceNote', 'BoostApply', 'DialogShared', 'PaidMedia', 'PaymentRefunded', 'GiftStars', 'PrizeStars',
    'StarGift', 'StarGiftUnique', 'PaidMessagesRefunded', 'PaidMessagesPrice', 'ConferenceCall', 'ToDoList',
    'TodoCompletions', 'TodoAppendTasks', 'GiftTon', 'SuggestedPostSuccess', 'SuggestedPostRefund',
    'SuggestedPostApproval', 'SuggestBirthday', 'StarGiftPurchaseOffer', 'StarGiftPurchaseOfferDeclined',
    'NewCreatorPending', 'ChangeCreator', 'NoForwardsToggle', 'NoForwardsRequest', 'ManagedBotCreated',
    'PollAppendAnswer', 'PollDeleteAnswer')

_MESSAGE_FLAGS = (
    ('is_channel_post', 'is_outgoing', 'is_failed_to_send', 'disable_notification', 'contains_mention',
     'from_background', 'disable_web_page_preview', 'clear_draft', 'legacy_have_previous', 'legacy_have_next',
     'has_sender_user_id', 'has_edit_date', 'has_random_id', 'legacy_is_forwarded', 'legacy_is_reply',
     'is_reply_to_random_id', 'is_via_bot', 'has_view_count', 'has_reply_markup', 'has_ttl',
     'has_author_signature', 'legacy_has_forward_author_signature', 'had_reply_markup',
     'contains_unread_mention', 'has_media_album_id', 'legacy_has_forward_from', 'in_game_share',
     'is_content_secret', 'has_send_date', 'has_flags2'),
    ('has_notification_id', 'is_mention_notification_disabled', 'had_forward_info',
     'legacy_has_forward_sender_name', 'has_send_error_code', 'hide_via_bot', 'is_bot_start_message',
     'has_real_forward_from', 'has_legacy_layer', 'hide_edit_date', 'has_restriction_reasons', 'is_from_scheduled',
     'is_copy', 'legacy_has_forward_psa_type', 'has_forward_count', 'has_reply_info', 'has_sender_dialog_id',
     'legacy_has_reply_in_dialog_id', 'has_top_thread_message_id', 'has_thread_draft_message',
     'has_local_thread_message_ids', 'has_linked_top_thread_message_id', 'is_pinned',
     'has_interaction_info_update_date', 'has_send_emoji', 'legacy_is_imported', 'has_ttl_period',
     'has_max_reply_media_timestamp', 'are_media_timestamp_entities_found', 'has_flags3'),
    ('noforwards', 'has_explicit_sender', 'has_reactions', 'has_available_reactions_generation',
     'update_stickersets_order', 'is_topic_message', 'has_history_generation', 'is_reply_to_story',
     'legacy_has_forward_origin', 'invert_media', 'has_input_reply_to', 'has_replied_message_info',
     'has_forward_info', 'has_saved_messages_topic_id', 'has_initial_top_thread_message_id',
     'has_sender_boost_count', 'has_via_business_bot_user_id', 'is_from_offline', 'has_effect_id',
     'has_fact_check', 'has_initial_sender_dialog_id', 'allow_paid', 'video_processing_pending',
     'has_reactions_are_possible', 'reactions_are_possible', 'has_new_video_start_timestamp',
     'has_paid_message_star_count', 'has_suggested_post', 'is_paid_suggested_post_stars', 'has_flags4'))
_USER_FLAGS = (
    'is_received', 'is_verified', 'is_deleted', 'is_bot', 'can_join_groups', 'can_read_all_group_messages',
    'is_inline_bot', 'need_location_bot', 'has_last_name', 'legacy_has_username', 'has_photo',
    'legacy_is_restricted', 'has_language_code', 'have_access_hash', 'is_support', 'is_min_access_hash', 'is_scam',
    'has_cache_version', 'has_is_contact', 'is_contact', 'is_mutual_contact')
_CHANNEL_FLAGS = (
    'left', 'kicked', 'anyone_can_invite', 'sign_messages', 'is_creator', 'can_edit', 'can_moderate',
    'is_megagroup', 'is_verified', 'has_photo', 'legacy_has_username', 'legacy_is_restricted', 'use_new_rights',
    'has_participant_count', 'have_default_permissions', 'is_scam', 'has_cache_version', 'has_linked_channel',
    'has_location', 'is_slow_mode_enabled', 'has_restriction_reasons', 'legacy_has_active_group_call', 'is_fake',
    'is_gigagroup', 'noforwards', 'can_be_deleted', 'join_to_send', 'join_request', 'has_usernames', 'has_flags2')
_STATUS_HAS_RANK = 1 << 14
_STATUS_HAS_UNTIL_DATE = 1 << 31

_ENTITY_TYPES = 24  # MessageEntity::Type::Size
_ENTITY_WITH_STRING = (9, 10)  # PreCode, TextUrl
_ENTITY_MENTION_NAME, _ENTITY_MEDIA_TIMESTAMP, _ENTITY_CUSTOM_EMOJI, _ENTITY_FORMATTED_DATE = 11, 18, 20, 22

# A secret chat id lies on either side of ZERO_SECRET_CHAT_ID, so its key may carry a sign.
_COMMON_KEY = re.compile(r'(us|gr|ch)(\d+)|(sc)(-?\d+)')

_stores = {}
_stores_run = {'report': None}  # the report folder _stores belongs to


class _NotRead(Exception):
    """A field this parser does not read stands before what it reports."""


class _Reader:
    """TDLib's TlParser over one log_event_store object: the format version, then the fields."""

    def __init__(self, data):
        self.data = bytes(data)
        self.pos = 0
        self.last_string_invalid = False  # whether the last string read held bytes that are not UTF-8
        self.version = self.int32()

    def take(self, size):
        if size < 0 or self.pos + size > len(self.data):
            raise ValueError('the record ends early')
        chunk = self.data[self.pos:self.pos + size]
        self.pos += size
        return chunk

    def int32(self):
        return struct.unpack('<i', self.take(4))[0]

    def uint32(self):
        return struct.unpack('<I', self.take(4))[0]

    def int64(self):
        return struct.unpack('<q', self.take(8))[0]

    def double(self):
        return struct.unpack('<d', self.take(8))[0]

    def id64(self):
        """UserId, ChatId and ChannelId: 32-bit before Version::Support64BitIds."""
        return self.int64() if self.version >= SUPPORT_64BIT_IDS else self.int32()

    def string(self):
        size = self.take(1)[0]
        head = 1
        if size == 254:
            size = int.from_bytes(self.take(3), 'little')
            head = 4
        elif size == 255:
            raise ValueError('unexpected string length')
        value = self.take(size)
        self.take(-(head + size) % 4)
        try:
            self.last_string_invalid = False
            return value.decode('utf-8')
        except UnicodeDecodeError:
            self.last_string_invalid = True
            return value.decode('utf-8', 'replace')

    def flags(self, names):
        bits = self.uint32()
        return {name for i, name in enumerate(names) if bits >> i & 1}

    def vector(self, item):
        count = self.int32()
        if not 0 <= count <= len(self.data):
            raise ValueError('unexpected vector length')
        return [item() for _ in range(count)]


def _tl_bytes(data, pos):
    size, head = data[pos], 1
    if size == 255:
        raise ValueError('bad bytes field')
    if size == 254:
        size, head = int.from_bytes(data[pos + 1:pos + 4], 'little'), 4
    end = pos + head + size
    if end > len(data):
        raise ValueError('bad bytes field')
    return data[pos + head:end], end + (-(head + size) % 4)


def _binlog_events(data, stop=None):
    """(offset, raw event, CRC32 matches) for each whole event; stops at the first invalid size.

    When stop is a list, the offset where reading stopped is appended to it."""
    pos = 0
    while pos + _EVENT_HEADER + _EVENT_TAIL <= len(data):
        size = int.from_bytes(data[pos:pos + 4], 'little')
        if size < _EVENT_HEADER + _EVENT_TAIL or size % 4 or pos + size > len(data):
            break
        event = data[pos:pos + size]
        yield pos, event, zlib.crc32(event[:-_EVENT_TAIL]) == int.from_bytes(event[-_EVENT_TAIL:], 'little')
        pos += size
    if stop is not None:
        stop.append(pos)


def _read_binlog(path):
    """(binlog_pmc, config_pmc, note): the two key-value stores TDLib keeps in td.binlog. Both are None when the
    binlog cannot be replayed at all, and note says why."""
    with open(path, 'rb') as binlog_file:
        data = binlog_file.read()
    live = {}
    stream = data
    damaged = undecoded = 0
    stop = []
    for offset, event, crc_ok in _binlog_events(data):
        event_type = struct.unpack('<i', event[12:16])[0]
        if event_type != _ENCRYPTION_EVENT:
            continue
        if not crc_ok:
            return None, None, 'its encryption event fails its checksum'
        body = event[_EVENT_HEADER:-_EVENT_TAIL]
        salt, pos = _tl_bytes(body, 4)
        iv, pos = _tl_bytes(body, pos)
        key_hash, _ = _tl_bytes(body, pos)
        key = hashlib.pbkdf2_hmac('sha256', _BINLOG_KEY, salt, 2, 32)
        if hmac.new(key, _BINLOG_KEY_HASH_SALT, hashlib.sha256).digest() != key_hash or len(iv) != 16:
            return None, None, 'it is not encrypted with the key TDLib uses when the app sets none'
        stream = AES.new(key, AES.MODE_CTR, nonce=b'', initial_value=iv).decrypt(data[offset + len(event):])
        break
    for _, event, crc_ok in _binlog_events(stream, stop):
        if not crc_ok:
            damaged += 1
            continue
        _size, event_id, event_type, flags = struct.unpack('<iqii', event[:20])
        if flags & _REWRITE and event_type == _EMPTY_EVENT:
            live.pop(event_id, None)
        else:
            live[event_id] = (event_type, event[_EVENT_HEADER:-_EVENT_TAIL])
    stores = {_BINLOG_PMC: {}, _CONFIG_PMC: {}}
    for event_id in sorted(live):
        event_type, body = live[event_id]
        if event_type in stores:
            try:
                key, pos = _tl_bytes(body, 0)
                value, _ = _tl_bytes(body, pos)
            except (ValueError, IndexError):
                undecoded += 1
                continue
            stores[event_type][key] = value
    notes = [f'{damaged} binlog event(s) failed their checksum and were skipped'] if damaged else []
    if undecoded:
        notes.append(f'{undecoded} binlog key-value event(s) could not be decoded and were skipped')
    if stop and stop[0] < len(stream):
        notes.append(f'replay stopped after {stop[0]} of {len(stream)} bytes at an event with an invalid size; '
                     'the events after it were not read, so a later change to the values read may be missing')
    note = '; '.join(notes)
    return stores[_BINLOG_PMC], stores[_CONFIG_PMC], note


def _decrypt(context, database_path, raw_key):
    """(path of a decrypted copy of db.sqlite under the report folder, ''), or (None, reason)."""
    digest = hashlib.sha1(database_path.encode('utf-8', 'replace')).hexdigest()[:16]
    # the decrypted copy is the module's own output and stays with the case, never beside the evidence
    output = os.path.join(context.get_report_folder(), 'telegram_x_decrypted', f'{digest}_db.sqlite')
    for suffix in ('-wal', '-shm', '-journal'):
        if os.path.exists(output + suffix):
            os.remove(output + suffix)
    for page_size, digest_name in _SQLCIPHER_SETTINGS:
        try:
            pages, verified = decrypt_sqlcipher_db(database_path, raw_key.hex(), output, page_size=page_size,
                                                   hmac_algorithm=digest_name, kdf_algorithm=digest_name,
                                                   raw_key=True)
        except BaseException:
            _remove_copy(output)  # a copy that was being written when decryption stopped is not verified
            raise
        if pages and verified:
            if verified != pages:
                # a page that fails authentication is still written to the copy, and its records cannot be trusted:
                # the copy is removed so that nobody opens it as verified evidence
                _remove_copy(output)
                return None, f'{pages - verified} of {pages} pages failed authentication'
            return output, ''
    _remove_copy(output)  # what the last attempt wrote did not authenticate
    return None, 'the sqlite_key in td.binlog does not authenticate it'


def _remove_copy(output):
    """Remove a decrypted copy that did not authenticate; it is the module's own output, never evidence."""
    if os.path.exists(output):
        os.remove(output)


def _account_folders(context):
    """{folder: {'binlog': path, 'database': path}} for each tdlib folder of Telegram X."""
    folders = {}
    for path in unique_files(context):
        path = str(path)
        name = os.path.basename(path)
        folder = os.path.dirname(path)
        parts = path.replace('\\', '/').split('/')
        if len(parts) < 4 or parts[-4:-1] != [PACKAGE, 'files', parts[-2]] or not re.fullmatch(r'tdlib\d*', parts[-2]):
            continue
        if name == 'td.binlog':
            folders.setdefault(folder, {})['binlog'] = path
        elif name == 'db.sqlite':
            folders.setdefault(folder, {})['database'] = path
    return folders


def _store(context, folder, files):
    """Everything read from one account folder, once per report run: a new report folder starts afresh."""
    report = context.get_report_folder()
    if report != _stores_run['report']:
        _stores.clear()
        _stores_run['report'] = report
    key = (files.get('binlog'), files.get('database'))
    if key in _stores:
        return _stores[key]
    relative = context.get_relative_path(folder)
    store = {'folder': os.path.basename(folder), 'relative': relative,
             'user': android_user(relative), 'sources': [], 'my_id': None, 'state': '', 'database': None,
             'users': {}, 'chats': {}, 'secret_users': {}}
    _stores[key] = store
    if 'binlog' not in files:
        store['sources'].append(files['database'])
        store['state'] = 'not read: no td.binlog'
        logfunc(f'Telegram X: {relative} has no td.binlog; its database cannot be decrypted')
        return store
    store['sources'].append(files['binlog'])
    try:
        binlog_pmc, config_pmc, note = _read_binlog(files['binlog'])
    except (OSError, ValueError, IndexError, struct.error) as error:
        store['state'] = 'not read: td.binlog could not be read'
        logfunc(f'Telegram X: {relative}/td.binlog could not be read ({type(error).__name__})')
        return store
    if note:
        logfunc(f'Telegram X: {relative}/td.binlog: {note}')
    if binlog_pmc is None:
        # its contents could not be established, so neither the owner nor the database key is known
        if 'database' in files:
            store['sources'].append(files['database'])
        store['state'] = f'not read: td.binlog could not be replayed ({note})'
        return store
    my_id = re.fullmatch(rb'I(-?[0-9]{1,20})', config_pmc.get(b'my_id', b''))
    if my_id and 1 <= int(my_id.group(1)) <= MAX_USER_ID:  # anything else leaves the owner unknown
        store['my_id'] = int(my_id.group(1))
    if 'database' not in files:
        store['state'] = 'not read: no db.sqlite'
        logfunc(f'Telegram X: {relative} has no db.sqlite; only td.binlog was read')
        return store
    store['sources'].append(files['database'])
    raw_key = binlog_pmc.get(b'sqlite_key')
    if not raw_key or len(raw_key) != 32:
        store['state'] = 'not read: td.binlog holds no sqlite_key'
        logfunc(f'Telegram X: {relative}/td.binlog holds no sqlite_key; db.sqlite not read')
        return store
    try:
        output, note = _decrypt(context, files['database'], raw_key)
    except (OSError, ValueError) as error:
        output, note = None, f'decryption failed ({type(error).__name__})'
    if output is None:
        store['state'] = f'not read: {note}'
        logfunc(f'Telegram X: {relative}/db.sqlite not read: {note}')
        return store
    if os.path.exists(files['database'] + '-wal'):
        store['sources'].append(files['database'] + '-wal')
    store['database'] = output
    if _rows(store, 'SELECT count(*) FROM sqlite_master', 'decrypted database') is None:
        store['database'] = None
        store['state'] = 'not read: the decrypted database does not open'
        return store
    store['state'] = 'read'
    _read_common(store)
    return store


def _is_server_id(message_id):
    """MessageId::is_server: no type bits, positive and not above MessageId::max()."""
    return (message_id % (1 << SERVER_ID_SHIFT) == 0
            and 0 < message_id <= ((1 << 31) - 1) << SERVER_ID_SHIFT)


def _tables(store):
    """The account database's table names, or None (logged) when the schema cannot be read."""
    rows = _rows(store, "SELECT name FROM sqlite_master WHERE type = 'table'", 'database schema')
    return None if rows is None else {name for (name,) in rows}


def _stream(store, sql, what, failed):
    """The rows of a query on the decrypted copy, as get_sqlite_db_records reads them (opened read-only through
    open_sqlite_db_readonly). When the query or a read fails, the failure is logged and True is appended to
    failed; the caller discards what it built from the rows."""
    try:
        records = get_sqlite_db_records(store['database'], sql)
        if isinstance(records, list):  # get_sqlite_db_records returns [] when the query fails, and logs why
            raise sqlite3.OperationalError('the query failed')
        yield from records
    except sqlite3.Error as error:
        logfunc(f"Telegram X: {store['relative']}: the {what} could not be read ({type(error).__name__})")
        failed.append(True)


def _rows(store, sql, what):
    """All rows of a query on the decrypted copy, or None (logged) when it fails."""
    failed = []
    rows = list(_stream(store, sql, what, failed))
    return None if failed else rows


def _read_common(store):
    """Users, groups, channels and secret chats from the common key-value table."""
    tables = _tables(store)
    if tables is None:
        return
    if 'common' not in tables:
        logfunc(f"Telegram X: {store['relative']}: db.sqlite has no common table; user and chat names are blank")
        return
    failed = 0
    stopped = []
    users, chats, secret_users = {}, {}, {}
    for key, value in _stream(store, 'SELECT k, v FROM common', 'common table', stopped):
        key = key.decode('utf-8', 'replace') if isinstance(key, bytes) else str(key)
        match = _COMMON_KEY.fullmatch(key)
        if not match or not isinstance(value, bytes):
            continue
        kind, number = match.group(1) or match.group(3), int(match.group(2) or match.group(4))
        try:
            if kind == 'us':
                users[number] = _user(value)
            elif kind == 'gr':
                chats[-number] = _basic_group(value)
            elif kind == 'ch':
                chats[ZERO_CHANNEL_ID - number] = _channel(value)
            else:
                secret_users[ZERO_SECRET_CHAT_ID + number] = _secret_chat_user(value)
        except (ValueError, struct.error):
            failed += 1
    if stopped:
        logfunc(f"Telegram X: {store['relative']}: user and chat names are blank")
        return
    store['users'].update(users)
    store['chats'].update(chats)
    store['secret_users'].update(secret_users)
    if failed:
        logfunc(f"Telegram X: {store['relative']}: {failed} user or chat record(s) could not be read")


def _user(data):
    reader = _Reader(data)
    flags = reader.flags(_USER_FLAGS)
    if reader.version >= ADD_USER_FLAGS2:
        reader.uint32()
    user = {'first_name': reader.string(),
            'last_name': reader.string() if 'has_last_name' in flags else ''}
    if 'legacy_has_username' in flags:
        reader.string()
    user['phone'] = reader.string()
    user['deleted'] = 'is_deleted' in flags
    user['bot'] = 'is_bot' in flags
    known = 'has_is_contact' in flags
    user['contact'] = ('is_contact' in flags) if known else None
    user['mutual_contact'] = ('is_mutual_contact' in flags) if known else None
    return user


def _basic_group(data):
    reader = _Reader(data)
    reader.uint32()
    return {'title': reader.string(), 'type': 'Group'}


def _channel(data):
    reader = _Reader(data)
    flags = reader.flags(_CHANNEL_FLAGS)
    if 'has_flags2' in flags:
        reader.uint32()
    if 'use_new_rights' in flags:
        status = reader.int64() if reader.version >= MAKE_PARTICIPANT_FLAGS_64BIT else reader.uint32()
        if status & _STATUS_HAS_UNTIL_DATE:
            reader.int32()
        if status & _STATUS_HAS_RANK:
            reader.string()
    reader.int64()  # access_hash
    return {'title': reader.string(), 'type': 'Supergroup' if 'is_megagroup' in flags else 'Channel'}


def _secret_chat_user(data):
    reader = _Reader(data)
    reader.uint32()
    if reader.version >= ADD_ACCESS_HASH_TO_SECRET_CHAT:
        reader.int64()
    return reader.id64()


def _chat_kind(dialog_id):
    """DialogId::get_type, as a label. Zero and the two zero offsets are no chat's identifier (ChatId, ChannelId
    and SecretChatId 0 are not valid), and an identifier outside every range has no type."""
    if dialog_id in (0, ZERO_CHANNEL_ID, ZERO_SECRET_CHAT_ID):
        return INVALID_CHAT
    if dialog_id > 0:
        return 'Private chat' if dialog_id <= MAX_USER_ID else INVALID_CHAT
    if -MAX_CHAT_ID <= dialog_id:
        return 'Group'
    if ZERO_CHANNEL_ID - MAX_CHANNEL_ID <= dialog_id:
        return 'Channel'
    if ZERO_SECRET_CHAT_ID - (1 << 31) <= dialog_id:
        return 'Secret chat'
    if ZERO_CHANNEL_ID - MAX_MONOFORUM_CHANNEL_ID <= dialog_id:
        return 'Channel'
    return INVALID_CHAT


def _user_name(user):
    return ' '.join(part for part in (user['first_name'], user['last_name']) if part)


def _chat(store, dialog_id):
    """(type, name) of a chat."""
    kind = _chat_kind(dialog_id)
    if kind == INVALID_CHAT:
        return kind, ''
    if kind == 'Private chat':
        user = store['users'].get(dialog_id)
        return kind, _user_name(user) if user else ''
    if kind == 'Secret chat':
        user = store['users'].get(store['secret_users'].get(dialog_id))
        return kind, _user_name(user) if user else ''
    chat = store['chats'].get(dialog_id)
    if chat is None:
        return kind, ''
    return chat['type'], chat['title']


def _sender_name(store, sender_id):
    if not isinstance(sender_id, int):
        return ''
    if sender_id > 0:
        user = store['users'].get(sender_id)
        return _user_name(user) if user else ''
    chat = store['chats'].get(sender_id)
    return chat['title'] if chat else ''


def _origin(reader):
    flags = reader.flags(('has_sender_user_id', 'has_sender_dialog_id', 'has_message_id', 'has_author_signature',
                          'has_sender_name'))
    origin = {}
    if 'has_sender_user_id' in flags:
        origin['user_id'] = reader.id64()
    if 'has_sender_dialog_id' in flags:
        origin['dialog_id'] = reader.int64()
    if 'has_message_id' in flags:
        reader.int64()
    if 'has_author_signature' in flags:
        origin['signature'] = reader.string()
    if 'has_sender_name' in flags:
        origin['sender_name'] = reader.string()
    return origin


def _forward_info(reader):
    flags = reader.flags(('is_imported', 'has_last_message_info', 'has_psa_type'))
    origin, date = _origin(reader), reader.int32()
    if 'has_last_message_info' in flags:
        last = reader.flags(('has_sender_dialog_id', 'has_sender_name', 'has_date', 'is_outgoing'))
        reader.int64()
        reader.int64()
        if 'has_sender_dialog_id' in last:
            reader.int64()
        if 'has_sender_name' in last:
            reader.string()
        if 'has_date' in last:
            reader.int32()
    if 'has_psa_type' in flags:
        reader.string()
    return origin, date


def _legacy_forward_info(reader, flags):
    if 'legacy_has_forward_origin' in flags:
        origin, date = _origin(reader), reader.int32()
    else:
        origin = {'user_id': reader.id64()}
        date = reader.int32()
        origin['dialog_id'] = reader.int64()
        reader.int64()
        if 'legacy_has_forward_author_signature' in flags:
            origin['signature'] = reader.string()
        if 'legacy_has_forward_sender_name' in flags:
            origin['sender_name'] = reader.string()
    if 'legacy_has_forward_from' in flags:
        reader.int64()
        reader.int64()
    if 'legacy_has_forward_psa_type' in flags:
        reader.string()
    return origin, date


def _reply_info(reader):
    flags = reader.flags(('is_comment', 'has_recent_replier_dialog_ids', 'has_channel_id', 'has_max_message_id',
                          'has_last_read_inbox_message_id', 'has_last_read_outbox_message_id',
                          'has_replier_min_channels'))
    reader.int32()
    reader.int32()
    if 'has_recent_replier_dialog_ids' in flags:
        reader.vector(reader.int64)
    if 'has_channel_id' in flags:
        reader.id64()
    for name in ('has_max_message_id', 'has_last_read_inbox_message_id', 'has_last_read_outbox_message_id'):
        if name in flags:
            reader.int64()
    if 'has_replier_min_channels' in flags:
        raise _NotRead('the reply counters list channel previews')


def _time_left(reader):
    if reader.double() >= -0.1:
        reader.double()


def _entities_fit(reader, text):
    """Read FormattedText.entities; False when one lies outside the text or has an unknown type."""
    size = len(text.encode('utf-16-le')) // 2
    fit = True
    count = reader.int32()
    if count < 0:
        raise ValueError('negative entity count')
    for _ in range(count):
        kind, offset, length = reader.int32(), reader.int32(), reader.int32()
        if kind in _ENTITY_WITH_STRING:
            reader.string()
        elif kind == _ENTITY_MENTION_NAME:
            reader.id64()
        elif kind == _ENTITY_MEDIA_TIMESTAMP:
            reader.int32()
        elif kind == _ENTITY_CUSTOM_EMOJI:
            reader.int64()
        elif kind == _ENTITY_FORMATTED_DATE:
            reader.int32()
            reader.int32()
        if not (0 <= kind < _ENTITY_TYPES and 0 <= offset and 0 <= length and offset + length <= size):
            fit = False
    return fit


def _before_content(reader, flags, message):
    """The fields Message::parse reads between the date and the content."""
    if 'has_edit_date' in flags:
        message['edit_date'] = reader.int32()
    if 'has_send_date' in flags:
        reader.int32()
    if 'has_random_id' in flags:
        reader.int64()
    if 'has_forward_info' in flags:
        message['forward'] = _forward_info(reader)
    elif 'legacy_is_forwarded' in flags:
        message['forward'] = _legacy_forward_info(reader, flags)
    for name, read in (('has_real_forward_from', lambda: (reader.int64(), reader.int64())),
                       ('legacy_is_reply', reader.int64), ('is_reply_to_random_id', reader.int64),
                       ('is_via_bot', reader.id64), ('has_view_count', reader.int32),
                       ('has_forward_count', reader.int32)):
        if name in flags:
            read()
    if 'has_reply_info' in flags:
        _reply_info(reader)
    if 'has_ttl' in flags:
        reader.int32()
        _time_left(reader)
    if 'has_send_error_code' in flags:
        if reader.int32() == 429:
            reader.string()
            _time_left(reader)
        else:
            reader.string()
    if 'has_author_signature' in flags:
        message['signature'] = reader.string()
    for name, read in (('has_media_album_id', reader.int64), ('has_notification_id', reader.int32),
                       ('has_legacy_layer', reader.int32)):
        if name in flags:
            read()
    if 'has_restriction_reasons' in flags:
        reader.vector(lambda: (reader.string(), reader.string(), reader.string()))
    if 'has_sender_dialog_id' in flags:
        message['sender_dialog'] = reader.int64()
    for name in ('legacy_has_reply_in_dialog_id', 'has_top_thread_message_id'):
        if name in flags:
            reader.int64()
    if 'has_thread_draft_message' in flags:
        raise _NotRead('a thread draft is stored before the content')
    if 'has_local_thread_message_ids' in flags:
        reader.vector(reader.int64)
    if 'has_linked_top_thread_message_id' in flags:
        reader.int64()
    if 'has_interaction_info_update_date' in flags:
        reader.int32()
    if 'has_send_emoji' in flags:
        reader.string()


def _message(data):
    """Decode a stored Message up to its content; see MessagesManager::Message::parse."""
    reader = _Reader(data)
    flags = reader.flags(_MESSAGE_FLAGS[0])
    if 'has_flags2' in flags:
        flags |= reader.flags(_MESSAGE_FLAGS[1])
    if 'has_flags3' in flags:
        flags |= reader.flags(_MESSAGE_FLAGS[2])
    if 'has_flags4' in flags:
        reader.uint32()
    message = {'id': reader.int64(), 'outgoing': 'is_outgoing' in flags, 'pinned': 'is_pinned' in flags,
               'failed': 'is_failed_to_send' in flags,
               'edit_date': None, 'forward': None, 'content': '', 'text': '', 'note': '', 'sender_dialog': None,
               'signature': ''}
    message['sender'] = reader.id64() if 'has_sender_user_id' in flags else None
    message['date'] = reader.int32()
    try:
        _before_content(reader, flags, message)
        content_type = reader.int32()
        message['content'] = (CONTENT_TYPES[content_type] if 0 <= content_type < len(CONTENT_TYPES)
                              else f'unknown type {content_type}')
        if content_type == 0:
            if reader.version >= ADD_MESSAGE_TEXT_FLAGS:
                reader.uint32()  # MessageText flags; the web page fields after the text are not read
            message['text'] = reader.string()
            notes = []
            if reader.last_string_invalid:
                notes.append('the text holds bytes that are not valid UTF-8; each is shown as U+FFFD')
            if not _entities_fit(reader, message['text']):
                notes.append('formatting entities lie outside the text; the text may be misread')
            message['note'] = '; '.join(notes)
    except _NotRead as reason:
        message['note'] = f'content not read: {reason}'
    except (ValueError, struct.error) as reason:
        damage = (f'the record is damaged after the text ({reason})' if message['text']
                  else f'content not read: {reason}')
        message['note'] = f"{message['note']}; {damage}" if message['note'] else damage
    return message


def _forwarded_from(store, origin):
    if not origin:
        return ''
    name = ''
    if origin.get('user_id'):
        name = _sender_name(store, origin['user_id']) or str(origin['user_id'])
    elif origin.get('dialog_id'):
        name = _sender_name(store, origin['dialog_id']) or str(origin['dialog_id'])
    if name and origin.get('signature'):
        return f"{name} (signed: {origin['signature']})"
    return name or origin.get('sender_name') or origin.get('signature') or ''


def _stores_of(context):
    stores = [_store(context, folder, files) for folder, files in sorted(_account_folders(context).items())]
    # the thread key is the account folder and Android user, or the account's relative location when two
    # stores share that pair (two extraction roots in one input)
    pairs = collections.Counter((store['folder'], store['user']) for store in stores)
    for store in stores:
        ambiguous = pairs[(store['folder'], store['user'])] > 1
        store['thread'] = store['relative'] if ambiguous else f"{store['folder']} {store['user']}"
        store['label'] = store['relative'] if ambiguous else store['folder']
    return stores


def _sources(stores):
    return '\n'.join(path for store in stores for path in store['sources'])


def _utc(seconds):
    return convert_unix_ts_to_utc(seconds) if seconds and seconds > 0 else ''


@artifact_processor
def telegram_x_accounts(context):
    stores = _stores_of(context)
    data_list = []
    for store in stores:
        user = store['users'].get(store['my_id']) or {}
        chats = messages = ''
        tables = _tables(store) if store['database'] is not None else None
        if tables is not None:
            ids = set()
            for table in ('dialogs', 'messages'):
                if table not in tables and table == 'dialogs':
                    logfunc(f"Telegram X: {store['relative']}: db.sqlite has no dialogs table; Chats is blank")
                rows = _rows(store, f'SELECT DISTINCT dialog_id FROM {table}', f'{table} table') \
                    if table in tables else None
                if rows is None:
                    ids = None
                    break
                ids.update(row[0] for row in rows if isinstance(row[0], int))
            chats = '' if ids is None else len(ids)
            if 'messages' not in tables:
                logfunc(f"Telegram X: {store['relative']}: db.sqlite has no messages table")
            else:
                rows = _rows(store, 'SELECT count(*) FROM messages', 'messages table')
                messages = '' if rows is None else rows[0][0]
        data_list.append((store['label'], store['user'], store['my_id'] if store['my_id'] is not None else '',
                          _user_name(user) if user else '', user.get('phone', ''), store['state'], chats, messages,
                          store['relative']))
    data_headers = ('Account Folder', 'Android User', 'User ID', 'Name', 'Phone', 'Database', 'Chats', 'Messages',
                    'Location')
    return data_headers, data_list, _sources(stores)


@artifact_processor
def telegram_x_chats(context):
    stores = _stores_of(context)
    data_list = []
    for store in stores:
        if store['database'] is None:
            continue
        tables = _tables(store)
        if tables is None:
            continue
        counts = None
        if 'messages' in tables:
            counts = _first_last_dates(store)
        else:
            logfunc(f"Telegram X: {store['relative']}: db.sqlite has no messages table")
        if counts is None and 'messages' in tables:
            # the records could not be read: keep the chats and counts the table gives, with unknown dates
            rows = _rows(store, 'SELECT dialog_id, count(*) FROM messages GROUP BY dialog_id', 'messages table')
            if rows is not None:
                counts = {dialog_id: (count, None, None) for dialog_id, count in rows if isinstance(dialog_id, int)}
        ids = set(counts or ())
        if 'dialogs' in tables:
            rows = _rows(store, 'SELECT dialog_id FROM dialogs', 'dialogs table') or ()
            ids.update(row[0] for row in rows if isinstance(row[0], int))
        else:
            logfunc(f"Telegram X: {store['relative']}: db.sqlite has no dialogs table; only chats found in "
                    'the messages table are listed')
        for dialog_id in sorted(ids):
            kind, name = _chat(store, dialog_id)
            # without a readable messages table the count is unknown, not zero
            count, first, last = counts.get(dialog_id, (0, None, None)) if counts is not None else ('', None, None)
            data_list.append((_utc(last), _utc(first), store['label'], store['user'], dialog_id, kind, name, count))
    data_headers = (('Last Message', 'datetime'), ('First Message', 'datetime'), 'Account Folder', 'Android User',
                    'Chat ID', 'Chat Type', 'Chat Name', 'Messages')
    return data_headers, data_list, _sources(stores)


def _first_last_dates(store):
    """{dialog_id: (rows, earliest date, latest date)} over the message records whose date could be read;
    None when the messages table cannot be read."""
    failed = []
    found = {}
    undated = 0
    for dialog_id, message_id, data in _stream(store, 'SELECT dialog_id, message_id, data FROM messages',
                                               'messages table', failed):
        if not isinstance(dialog_id, int):
            continue
        count, first, last = found.get(dialog_id, (0, None, None))
        date = None
        try:
            message = _message(data) if isinstance(data, bytes) else None
            if message and message_id in (None, message['id']) and message['date'] > 0:
                date = message['date']
        except (ValueError, struct.error):
            pass
        if date is not None:
            first = date if first is None else min(first, date)
            last = date if last is None else max(last, date)
        else:
            undated += 1
        found[dialog_id] = (count + 1, first, last)
    if failed:
        return None
    if undated:
        logfunc(f"Telegram X: {store['relative']}: {undated} message record(s) have no readable date; they are "
                'counted in Messages but First Message and Last Message leave them out')
    return found


@artifact_processor
def telegram_x_messages(context):
    stores = _stores_of(context)
    data_list = []
    unread = no_chat = partial = 0
    for store in stores:
        if store['database'] is None:
            continue
        tables = _tables(store)
        if tables is None:
            continue
        if 'messages' not in tables:
            logfunc(f"Telegram X: {store['relative']}: db.sqlite has no messages table")
            continue
        names = {}
        start, store_unread, store_no_chat, store_partial = len(data_list), unread, no_chat, partial
        failed = []
        schema = _rows(store, 'PRAGMA table_info(messages)', 'messages table schema')
        if schema is None:
            continue
        columns = {row[1] for row in schema}
        sender_column = 'sender_user_id' if 'sender_user_id' in columns else 'NULL'
        rows = _stream(store, f'SELECT dialog_id, message_id, {sender_column}, data FROM messages '
                              'ORDER BY dialog_id, message_id', 'messages table', failed)
        for dialog_id, message_id, sender_id, data in rows:
            if not isinstance(dialog_id, int):
                no_chat += 1
                continue
            if dialog_id not in names:
                names[dialog_id] = _chat(store, dialog_id)
            kind, chat_name = names[dialog_id]
            try:
                message = _message(data) if isinstance(data, bytes) else None
                problem = '' if message else 'the data column holds no message record'
            except (ValueError, struct.error) as reason:
                message, problem = None, f'the message record could not be decoded ({reason})'
            if message is None:
                # list what the columns hold; nothing from the record is known
                partial += 1
                column_sender = sender_id if isinstance(sender_id, int) and not isinstance(sender_id, bool) \
                    and sender_id else ''
                column_id = message_id >> SERVER_ID_SHIFT \
                    if isinstance(message_id, int) and _is_server_id(message_id) else ''
                data_list.append(('', '', '', '', _sender_name(store, column_sender) if column_sender else '',
                                  chat_name, '', store['label'], store['user'], dialog_id, kind, column_id,
                                  column_sender, '', '', '', '', '', f'{problem}; only the column values are listed',
                                  f"{store['thread']} {dialog_id}"))
                continue
            if message_id not in (None, message['id']):
                unread += 1
                continue
            note = message['note']
            if message_id is None:
                unchecked = "the message_id column is empty, so the record's identifier could not be checked"
                note = f'{note}; {unchecked}' if note else unchecked
            if not isinstance(sender_id, int) or isinstance(sender_id, bool) or not sender_id:
                sender_id = message['sender'] or message['sender_dialog'] or ''
            # the record's own identifier: an integer, equal to the column value
            server_id = message['id'] >> SERVER_ID_SHIFT if _is_server_id(message['id']) else ''
            origin, forward_date = message['forward'] or (None, None)
            data_list.append((
                _utc(message['date']), _utc(message['edit_date']), _utc(forward_date),
                'Outgoing' if message['outgoing'] else 'Incoming', _sender_name(store, sender_id), chat_name,
                message['text'], store['label'], store['user'], dialog_id, kind, server_id,
                sender_id, message['content'], _forwarded_from(store, origin), message['signature'],
                'Yes' if message['pinned'] else 'No', 'Yes' if message['failed'] else 'No', note,
                f"{store['thread']} {dialog_id}"))
        if failed:
            # the messages table could not be read to the end: list none of this account's messages
            del data_list[start:]
            unread, no_chat, partial = store_unread, store_no_chat, store_partial
    if partial:
        logfunc(f'Telegram X: {partial} message record(s) are empty or could not be decoded; they are listed with '
                'their column values only')
    if unread:
        logfunc(f'Telegram X: {unread} message record(s) name another message identifier than their row and '
                'are not listed')
    if no_chat:
        logfunc(f'Telegram X: {no_chat} message record(s) have no chat identifier and are not listed')
    data_headers = (('Date', 'datetime'), ('Edited', 'datetime'), ('Original Message Sent', 'datetime'), 'Direction',
                    'Sender Name', 'Chat Name', 'Text', 'Account Folder', 'Android User', 'Chat ID', 'Chat Type',
                    'Message ID', 'Sender ID', 'Content Type', 'Forwarded From', 'Author Signature', 'Pinned',
                    'Send Failed', 'Decoding Note', 'Thread')
    return data_headers, data_list, _sources(stores)


@artifact_processor
def telegram_x_users(context):
    stores = _stores_of(context)
    data_list = []

    def flag(value):
        return '' if value is None else ('Yes' if value else 'No')

    for store in stores:
        for user_id in sorted(store['users']):
            user = store['users'][user_id]
            data_list.append((store['label'], store['user'], user_id, user['first_name'], user['last_name'],
                              user['phone'], flag(user['contact']), flag(user['mutual_contact']),
                              flag(user['bot']), flag(user['deleted']),
                              '' if store['my_id'] is None else ('Yes' if user_id == store['my_id'] else 'No')))
    data_headers = ('Account Folder', 'Android User', 'User ID', 'First Name', 'Last Name', 'Phone', 'Contact',
                    'Mutual Contact', 'Bot', 'Deleted', 'Account Owner')
    return data_headers, data_list, _sources(stores)
