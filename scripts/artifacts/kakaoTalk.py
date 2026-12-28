__artifacts_v2__ = {
    "kakaotalk_messages": {
        "name": "KakaoTalk - Messages",
        "description": "Chat messages from KakaoTalk's KakaoTalk.db, with the message text and "
                       "attachment decrypted where the app's field cipher applies, the "
                       "sender's nickname where the app's encrypted user database has a row "
                       "for the sender, and the photo, video or audio file the message names "
                       "where that file is in the extraction.",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-11-29",
        "requirements": "sqlcipher3",
        "category": "Messaging",
        "notes": "Rows come from the chat_logs table of KakaoTalk.db. The app encrypts the "
                 "message and attachment columns field by field (DataBaseResourceCrypto in "
                 "KakaoTalk 26.10.1, versionCode 29261010, decompiled): the key is derived "
                 "with the PKCS#12 KDF (SHA-1, 2 iterations, 256 bits) from a password fixed "
                 "in the app and a salt made of a prefix chosen by the row's 'enc' value in "
                 "its v column and the row's user_id (ChatLog.m0 passes the chat log's user "
                 "id); the cipher is AES-CBC with a fixed IV. All 32 enc prefixes in that "
                 "class are implemented; its one-argument factory uses enc 31, and enc -1 is a "
                 "pass-through the app does not encrypt. A text value that does not decrypt is "
                 "shown as stored and 'Decryption' names it; a BLOB is shown as its byte count "
                 "and named in 'Decryption' too. 'Created' is created_at in Unix seconds. "
                 "'Deleted' is Yes when deleted_at is above 0, the test the app's ChatLog uses "
                 "for a deleted row, and 'Deleted At (as stored)' is that value as stored; its "
                 "unit is not established. 'Direction' is Sent when the row's v column has "
                 "isMine set, which ChatLog writes as its ownerId being equal to the row's "
                 "user id, otherwise Received; a row whose v column has no isMine is shown as "
                 "Received, where the app itself compares the two ids. 'Sender' is the "
                 "nickname the user table of crypto_user_database holds for the sender id; "
                 "that database is SQLCipher 4, opened read-only with a passphrase derived as "
                 "CryptoUserDatabasePassPhraseProvider does: PBKDF2-HMAC-SHA256 (4096 "
                 "iterations) over a password fixed in the app and a salt built from "
                 "userDbPassPhraseSalt in "
                 "files/datastore/Feature_DataStore.pref.preferences_pb (paired with the "
                 "database in the same app directory, whichever of its path spellings each "
                 "file was found under), or the stored fallback userDbPassPhraseWhenFailed "
                 "when present (the fallback path is not exercised by any test, synthetic or "
                 "image). 'Sender' is blank when that database cannot be opened or holds no "
                 "row for the id; the account's own id can have no row there, which leaves "
                 "Sender blank on Sent rows. 'Conversation' is the account and the chat id, so "
                 "two accounts' copies of one chat stay apart; 'Account' is the Android user "
                 "of the app directory, 'rollback snapshot' for a copy under "
                 "data/misc_ce/<user>/rollback/, and, where the database sits in an account "
                 "folder under databases/, that folder's name. 'Chat ID' is chat_logs.chat_id. "
                 "'Room Type' (as stored, for example DirectChat or MultiChat) and "
                 "'Participants' come from the chat_rooms row with that id and are blank when "
                 "there is none; 'Participants' is the id list in chat_rooms.members, shown by "
                 "nickname where known, else by id (active_member_ids is not read). 'Message "
                 "Type' is the type column with its name from the app's message type enum; "
                 "where the stored type carries one of the flag bits the app folds into it "
                 "(16384, 32768, 268435456), each flag set is named; for 16384 or 268435456 "
                 "the type named is the one ChatMessageType.Companion.c leaves after removing "
                 "that bit, and a value with 32768, which that function does not remove, is "
                 "shown as the number. 'Attachment' is the attachment text after decryption. "
                 "'Media' is the file the app stores for the message under "
                 "Android/data/com.kakao.talk/contents or app_contents (app_contents is not "
                 "exercised): the app names it by the SHA-256 of 'relay://' plus the "
                 "attachment's rsc, k, tkh or tk value plus '.content' (k and tk exercised; "
                 "rsc and tkh are not), or '.thumbnail' for the relay thumbnail (not "
                 "exercised, and the app's other thumbnail names are not implemented), or of "
                 "the url, urlh or path value (this url route is not exercised), inside a "
                 "folder named for the chat id (ResourceFileStorage and ChatLog in the same "
                 "build), so the link is the recorded value, not a match on size or time. "
                 "'Media Status' says which file was found and its type as read from the "
                 "bytes, 'Named file not found' when no file has the expected name in that "
                 "chat's folder, or that multi-photo media is not resolved; it is blank when "
                 "the attachment names no file. KakaoTalk - Media lists every file in those "
                 "folders, including files no message names. A multi-photo message (type 27) "
                 "names one file per photo by another route that is not implemented, so its "
                 "media is not shown. 'Found In' is Live database, or Backup file for a row "
                 "only the dated KakaoTalk.db_<hash>_<date>.backup beside it holds. Stores not "
                 "read: crypto_database (a SQLCipher search copy of message text whose key the "
                 "app derives with an HMAC key it generates in the Android Keystore, which "
                 "this module does not read), cecall_history_database.db (call history with a "
                 "caller id and duration, and call recording tables; keyed the same way), the "
                 "emoticon SQLCipher stores, and call_log in KakaoTalk2.db, which the app "
                 "fills from the Mvoip rows of chat_logs (see KakaoTalk - Calls). The app also "
                 "has a separate secret chat cipher (LocoCipherHelper) that this module does "
                 "not implement; whether a row is ever stored in that cipher is not "
                 "established, and a value that does not decrypt is handled as above. No test "
                 "image is listed in sample_data: the module is exercised by a synthetic test "
                 "case built with these schemes.",
        "paths": (
            '*/com.kakao.talk/databases/KakaoTalk.db*',
            '*/com.kakao.talk/databases/*/KakaoTalk.db*',
            '*/com.kakao.talk/databases/crypto_user_database*',
            '*/com.kakao.talk/databases/*/crypto_user_database*',
            '*/com.kakao.talk/files/datastore/*Feature_DataStore.pref.preferences_pb',
            '*/Android/data/com.kakao.talk/contents/*',
            '*/com.kakao.talk/app_contents/*',
        ),
        "output_types": ["standard"],
        "artifact_icon": "message-circle",
        "sample_data": {},
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Conversation",
                "textColumn": "Message",
                "directionColumn": "Direction",
                "directionSentValue": "Sent",
                "timeColumn": "Created",
                "senderColumn": "Sender",
                "mediaColumn": "Media",
            }
        },
    },
    "kakaotalk_calls": {
        "name": "KakaoTalk - Calls",
        "description": "Call records KakaoTalk writes into its chats as Mvoip messages, with "
                       "the call event and duration from the decrypted attachment.",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-11-29",
        "requirements": "sqlcipher3",
        "category": "Calls & Contacts",
        "notes": "Rows are the chat_logs rows of KakaoTalk.db whose type, after removing a "
                 "flag bit as for KakaoTalk - Messages, is 51 (Mvoip in the app's message type "
                 "enum), decrypted as described there. 'Direction', 'Sender' and 'Sender ID' "
                 "are those of the chat log row, as in Messages; they are not established as "
                 "the call's direction or caller. 'Call Event' is the attachment's type value "
                 "as stored (the app's enum lists invite, cinvite, canceled, bye, noanswer, "
                 "deny, maintenance, busy, transferred, add, and a v_ form of each except "
                 "maintenance); what each event means is not set out here. 'Duration (s)' is "
                 "the attachment's duration, which the app formats as elapsed seconds "
                 "(MvoipChatLog, DateUtils.formatElapsedTime). 'Call ID' is the attachment's "
                 "callId. 'Time' is the row's created_at in Unix seconds, and 'Account' is as "
                 "in Messages. The call_log table in KakaoTalk2.db is not reported: the app "
                 "fills it from these same rows (CecallLogManager): when the table is empty it "
                 "loads the last 14 days, then adds calls as they arrive, with created_at "
                 "times 1000 as last_call_time. No test image is listed in sample_data: the "
                 "module is exercised by a synthetic test case.",
        "paths": (
            '*/com.kakao.talk/databases/KakaoTalk.db*',
            '*/com.kakao.talk/databases/*/KakaoTalk.db*',
            '*/com.kakao.talk/databases/crypto_user_database*',
            '*/com.kakao.talk/databases/*/crypto_user_database*',
            '*/com.kakao.talk/files/datastore/*Feature_DataStore.pref.preferences_pb',
        ),
        "output_types": ["standard"],
        "artifact_icon": "phone",
        "sample_data": {},
    },
    "kakaotalk_contacts": {
        "name": "KakaoTalk - Contacts",
        "description": "Users KakaoTalk keeps in its SQLCipher-encrypted user database, with "
                       "nickname, phone number, contact name and stored relation.",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-11-29",
        "requirements": "sqlcipher3",
        "category": "Calls & Contacts",
        "notes": "Rows come from the user table of crypto_user_database, opened as described "
                 "for KakaoTalk - Messages. 'Record Created' is created_at in Unix "
                 "milliseconds; the app's Friend model sets it from the device clock when the "
                 "object is created, or copies a value it was given, so it is not established "
                 "as the time a friendship began. 'Friend Added At (as stored)' is "
                 "friend_added_at as stored; its unit is not established. 'Relation' is the "
                 "relation column with its name from the app's enum for it (UserStatus.kt; for "
                 "example FriendNotInContact (1), FriendInContact (2), FriendMutual (3)), and "
                 "'User Type' the user_type column with its name from the user type enum. "
                 "'Blocked', 'Hidden' and 'Favorite' are the stored 1/0 flags, shown as Yes or "
                 "No. Not reported: user_contact (phone number and name columns), "
                 "user_profile, talk_channel, blocked_users and feed_hidden_users, and the "
                 "crypto_database and cecall_history_database.db stores, whose keys the app "
                 "derives with Android Keystore keys this module does not read. No test image "
                 "is listed in sample_data: the module is exercised by a synthetic test case.",
        "paths": (
            '*/com.kakao.talk/databases/crypto_user_database*',
            '*/com.kakao.talk/databases/*/crypto_user_database*',
            '*/com.kakao.talk/files/datastore/*Feature_DataStore.pref.preferences_pb',
        ),
        "output_types": ["standard"],
        "artifact_icon": "users",
        "sample_data": {},
    },
    "kakaotalk_media": {
        "name": "KakaoTalk - Media",
        "description": "Files found in KakaoTalk's message media folders, with the messages "
                       "that name each one, including files no message in the extraction "
                       "names.",
        "author": "@AlexisBrignoni, @BrunoFischerGermany, Claude",
        "creation_date": "2026-11-29",
        "last_update_date": "2026-11-29",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per file under Android/data/com.kakao.talk/contents or app_contents, "
                 "in the layout ResourceFileStorage writes: a folder named by the message type "
                 "in base64, then the chat id, then the first two characters of the file name. "
                 "'Chat ID (folder)' and 'Message Type (folder)' are read from those folder "
                 "names. 'Linked Log ID' lists the chat_logs ids whose attachment gives this "
                 "file's name, by the naming described for KakaoTalk - Messages, with content "
                 "or thumbnail; it is blank for a file no message in the extraction names. "
                 "'Type From Bytes' is the type read from the file's first bytes. 'Account' is "
                 "the Android user of the storage the file is in. 'Path' is the file's path in "
                 "the extraction; a file with the same name in both folders gets a row each. "
                 "No test image is listed in sample_data: the module is exercised by a "
                 "synthetic test case.",
        "paths": (
            '*/com.kakao.talk/databases/KakaoTalk.db*',
            '*/com.kakao.talk/databases/*/KakaoTalk.db*',
            '*/Android/data/com.kakao.talk/contents/*',
            '*/com.kakao.talk/app_contents/*',
        ),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "image",
        "sample_data": {},
    },
}

import base64
import hashlib
import json
import os
import re
import sqlite3
from datetime import datetime, timedelta, timezone

from Crypto.Cipher import AES

from scripts.ilapfuncs import (artifact_processor, check_in_media, get_sqlite_db_path,
                               logfunc, open_sqlite_db_readonly)
from scripts.artifacts.storagePathViews import (android_user, canonical_path, snapshot_key,
                                               unique_files)
from scripts.filetype import guess_mime

try:
    from sqlcipher3 import dbapi2 as sqlcipher
    _SQLCIPHER_AVAILABLE = True
    _DB_ERRORS = (sqlite3.Error, sqlcipher.Error)  # pylint: disable=no-member
except ImportError as _sqlcipher_import_error:
    # A missing sqlcipher3 must not stop the other artifacts from loading.
    sqlcipher = None
    _SQLCIPHER_AVAILABLE = False
    _DB_ERRORS = (sqlite3.Error,)
    logfunc(f"KakaoTalk: sqlcipher3 not available, user database not read: "
            f"{_sqlcipher_import_error}")

_PACKAGE = 'com.kakao.talk'

# DataBaseResourceCrypto (KakaoTalk 26.10.1): password, IV and salt prefixes per enc type.
_FIELD_PASSWORD = bytes([22, 8, 9, 111, 2, 23, 43, 8, 33, 33, 10, 16, 3, 3, 7, 6])
_FIELD_IV = bytes([15, 8, 1, 0, 25, 71, 37, 220, 21, 245, 23, 224, 225, 21, 12, 53])
_ENC_PREFIX = ('', '', '12', '24', '18', '30', '36', '12', '48', '7', '35', '40', '17', '23',
               '29', 'isabel', 'kale', 'sulli', 'van', 'merry', 'kyle', 'james', 'maddux',
               'tony', 'hayden', 'paul', 'elijah', 'dorothy', 'sally', 'bran', 'extr.ursra',
               'veil')

# CryptoUserDatabasePassPhraseProvider (KakaoTalk 26.10.1).
_USER_DB_PASSWORD = bytes([4, 15, 81, 123, 77, 5, 23, 99, 2, 111, 10, 31, 54, 29, 109, 97])

# Message type enum (cca in KakaoTalk 26.10.1), the values a chat log can carry.
_MESSAGE_TYPES = {
    -22: 'ChannelAiNoticeFeed', -21: 'OpenChatMarketWelcomeFeed',
    -20: 'OpenChatMarketWelcomeMessage', -19: 'PartnerECommerceNoticeFeed',
    -18: 'PartnerStoreNoticeFeed', -16: 'OpenLinkV1SeparatorFeed',
    -15: 'ChatLogStoreNoticeFeed', -14: 'ECommerceNoticeFeed', -13: 'OpenLinkIllegalBlind',
    -11: 'DeletedAll', -10: 'AlimtalkSpamFeed', -7: 'SecretChatInSecureFeed',
    -6: 'SecretChatWelcomeFeed', -5: 'LostChatLogsFeed', -4: 'SpamFeed', -3: 'LastRead',
    -2: 'KakaoLink', -1: 'TimeLine', 0: 'Feed', 1: 'Text', 2: 'Photo', 3: 'Video',
    4: 'Contact', 5: 'Audio', 6: 'AnimatedEmoticon', 7: 'DigitalItemGift', 9: 'Link',
    10: 'OldLocation', 11: 'Avatar', 12: 'Sticker', 13: 'Schedule', 14: 'Vote',
    15: 'CJ20121212', 16: 'Location', 17: 'Profile', 18: 'File', 20: 'AnimatedSticker',
    21: 'Nudge', 22: 'Spritecon', 23: 'SharpSearch', 24: 'Post', 25: 'AnimatedStickerEx',
    26: 'Reply', 27: 'MultiPhoto', 28: 'LargeVideo', 29: 'LargeFile', 51: 'Mvoip',
    52: 'VoxRoom', 71: 'Leverage', 72: 'Alimtalk', 73: 'PlusLeverage', 81: 'Plus',
    82: 'PlusEvent', 83: 'PlusViral', 96: 'ScheduleForOpenLink', 97: 'VoteForOpenLink',
    98: 'PostForOpenLink', 100: 'Universal', 101: 'UniversalVerified',
}
_CALL_TYPE = 51
_MULTI_PHOTO_TYPE = 27
# Flag bits ChatMessageType folds into a stored type (cca constants, same build).
_TYPE_FLAGS = ((16384, 'DELETED_ALL_CHAT_TYPE'), (32768, 'OPENLINK_ILLEGAL_BLIND'),
               (268435456, 'SECRET_CHAT_TYPE'))

# Friend type (x4w1) and user type (h5w1) enums, KakaoTalk 26.10.1.
_RELATIONS = {3: 'FriendMutual', 2: 'FriendInContact', 1: 'FriendNotInContact',
              0: 'OnlyInContact', -1: 'OnlyInOther', -2: 'Recommanded', -3: 'Blocked',
              -4: 'Unknown', 9: 'Deactivated', -10: 'Me', -1888: 'NotComplete',
              -1889: 'Hint', 1000: 'OpenProfile'}
_USER_TYPES = {0: 'NORMAL', 1: 'PLUS_FRIEND', 2: 'NOT_ADDIBLE_PLUS_FRIEND', 5: 'EXPERT'}

# Attachment keys the app reads a relay token from, in its order (ChatLog, chatlog.b.g),
# and the keys it reads a content url from (ChatLog.w).
_TOKEN_KEYS = ('rsc', 'k', 'tkh', 'tk')
_URL_KEYS = ('urlh', 'url', 'path')

_BACKUP_NAME = re.compile(r'^KakaoTalk\.db_[0-9a-f]+_[0-9-]+\.backup$')
_MEDIA_USER = re.compile(r'(?:^|/)(?:media|storage/emulated)/(\d+)/Android/data/'
                         + re.escape(_PACKAGE) + '/')


# ---------------------------------------------------------------------------
# Key derivation and field decryption


def _pkcs12_kdf(password, salt, iterations, length, ident=1):
    """RFC 7292 appendix B.2 with SHA-1, as BouncyCastle's PKCS12ParametersGenerator.

    The password is given as BouncyCastle converts a char array: UTF-16BE with a
    two-byte terminator.
    """
    u, v = 20, 64
    diversifier = bytes([ident]) * v

    def fill(data):
        if not data:
            return b''
        size = v * ((len(data) + v - 1) // v)
        return (data * (size // len(data) + 1))[:size]

    block = bytearray(fill(salt) + fill(password))
    out = b''
    while len(out) < length:
        digest = hashlib.sha1(diversifier + bytes(block)).digest()
        for _ in range(iterations - 1):
            digest = hashlib.sha1(digest).digest()
        out += digest
        adder = int.from_bytes((digest * (v // u + 1))[:v], 'big')
        for start in range(0, len(block), v):
            chunk = int.from_bytes(block[start:start + v], 'big')
            chunk = (chunk + adder + 1) % (1 << (v * 8))
            block[start:start + v] = chunk.to_bytes(v, 'big')
    return out[:length]


_FIELD_PASSWORD_BYTES = b''.join(c.to_bytes(2, 'big') for c in _FIELD_PASSWORD) + b'\x00\x00'
_field_keys = {}


def field_key(user_id, enc):
    """The AES key DataBaseResourceCrypto derives for a user id and enc type."""
    cache_key = (user_id, enc)
    if cache_key not in _field_keys:
        prefix = _ENC_PREFIX[enc] if 0 <= enc < len(_ENC_PREFIX) else ''
        salt = b'\x00' * 16
        if user_id > 0:
            salt = (prefix + str(user_id)).encode('utf-8')[:16].ljust(16, b'\x00')
        _field_keys[cache_key] = _pkcs12_kdf(_FIELD_PASSWORD_BYTES, salt, 2, 32)
    return _field_keys[cache_key]


def decrypt_field(value, user_id, enc):
    """(text, decrypted) for one encrypted column value.

    Values the app passes through unencrypted (blank, '{}', '[]') and values that do
    not decrypt to valid padding and UTF-8 come back as stored, with decrypted False.
    """
    if not isinstance(value, str) or not value.strip() or value in ('{}', '[]'):
        return value, False
    try:
        data = base64.b64decode(value, validate=True)
    except ValueError:
        return value, False
    if not data or len(data) % 16:
        return value, False
    plain = AES.new(field_key(user_id, enc), AES.MODE_CBC, _FIELD_IV).decrypt(data)
    pad = plain[-1]
    if not 1 <= pad <= 16 or plain[-pad:] != bytes([pad]) * pad:
        return value, False
    try:
        return plain[:-pad].decode('utf-8'), True
    except UnicodeDecodeError:
        return value, False


def user_db_passphrase(salt_seed):
    """The crypto_user_database passphrase for the stored userDbPassPhraseSalt."""
    salt = ('se' + str(salt_seed) + 'ed').encode('utf-8')[:16].ljust(16, b'\x00')
    return hashlib.pbkdf2_hmac('sha256', _USER_DB_PASSWORD, salt, 4096, 32)


def media_names(attachment):
    """(content names, thumbnail names): the SHA-256 file names the app gives a message's
    files, from the recorded relay token or url in its attachment."""
    content, thumbnail = [], []
    if not isinstance(attachment, dict):
        return content, thumbnail
    for key in _TOKEN_KEYS:
        token = attachment.get(key)
        if isinstance(token, str) and token.strip():
            content.append(hashlib.sha256(f'relay://{token}.content'.encode()).hexdigest())
            thumbnail.append(hashlib.sha256(f'relay://{token}.thumbnail'.encode()).hexdigest())
            break
    for key in _URL_KEYS:
        url = attachment.get(key)
        if isinstance(url, str) and url.strip():
            content.append(hashlib.sha256(url.encode('utf-8')).hexdigest())
            break
    return content, thumbnail


# ---------------------------------------------------------------------------
# DataStore preferences (androidx.datastore PreferencesProto)

_preference_map_class = None


def _preference_map():
    global _preference_map_class  # pylint: disable=global-statement
    if _preference_map_class is None:
        from google.protobuf import descriptor_pb2, descriptor_pool, message_factory  # pylint: disable=import-outside-toplevel
        proto = descriptor_pb2.FileDescriptorProto(  # pylint: disable=no-member
            name='aleapp_kakaotalk_preferences.proto', package='aleapp_kakaotalk',
            syntax='proto2')
        string_set = proto.message_type.add(name='StringSet')
        string_set.field.add(name='strings', number=1, type=9, label=3)
        value = proto.message_type.add(name='Value')
        value.oneof_decl.add(name='value')
        for name, number, kind in (('boolean', 1, 8), ('float', 2, 2), ('integer', 3, 5),
                                   ('long', 4, 3), ('string', 5, 9), ('double', 7, 1),
                                   ('bytes', 8, 12)):
            value.field.add(name=name, number=number, type=kind, label=1, oneof_index=0)
        value.field.add(name='string_set', number=6, type=11,
                        type_name='.aleapp_kakaotalk.StringSet', label=1, oneof_index=0)
        preference_map = proto.message_type.add(name='PreferenceMap')
        entry = preference_map.nested_type.add(name='PreferencesEntry')
        entry.options.map_entry = True
        entry.field.add(name='key', number=1, type=9, label=1)
        entry.field.add(name='value', number=2, type=11,
                        type_name='.aleapp_kakaotalk.Value', label=1)
        preference_map.field.add(name='preferences', number=1, type=11,
                                 type_name='.aleapp_kakaotalk.PreferenceMap.PreferencesEntry',
                                 label=3)
        pool = descriptor_pool.DescriptorPool()
        pool.Add(proto)
        _preference_map_class = message_factory.GetMessageClass(
            pool.FindMessageTypeByName('aleapp_kakaotalk.PreferenceMap'))
    return _preference_map_class


def read_passphrase(datastore_path):
    """The user database passphrase from Feature_DataStore, or None."""
    from google.protobuf.message import DecodeError  # pylint: disable=import-outside-toplevel
    try:
        with open(datastore_path, 'rb') as handle:
            data = handle.read()
        prefs = _preference_map()()
        prefs.ParseFromString(data)
    except (OSError, DecodeError) as ex:
        logfunc(f'KakaoTalk: could not read {datastore_path}: {ex}')
        return None
    preferences = prefs.preferences
    fallback = preferences.get('userDbPassPhraseWhenFailed')
    if fallback is not None and fallback.WhichOneof('value') == 'string' and fallback.string:
        try:
            return base64.b64decode(fallback.string)
        except ValueError:
            logfunc('KakaoTalk: userDbPassPhraseWhenFailed is not base64')
    salt = preferences.get('userDbPassPhraseSalt')
    if salt is not None and salt.WhichOneof('value') == 'long' and salt.long:
        return user_db_passphrase(salt.long)
    return None


# ---------------------------------------------------------------------------
# Containers


def _container_of(path):
    """The app data directory a path is under, ending at the package segment."""
    parts = path.replace('\\', '/').split('/')
    for index in range(len(parts) - 1, -1, -1):
        if parts[index] == _PACKAGE and index + 1 < len(parts) and parts[index + 1] in (
                'databases', 'files'):
            return '/'.join(parts[:index + 1])
    return None


def _account_dir(path):
    """databases/ or databases/<account folder>/ of a database path."""
    return os.path.dirname(path.replace('\\', '/'))


def _collect(context, with_media=False):
    """Per account directory: live and backup KakaoTalk.db, crypto_user_database and the
    container's DataStore file; with_media also indexes the content files by
    (Android user, chat id, file name)."""
    accounts = {}
    datastores = {}
    media = {}
    for path in unique_files(context):
        path = str(path)
        norm = path.replace('\\', '/')
        name = norm.rsplit('/', 1)[-1]
        relative = '/' + context.get_relative_path(path).replace('\\', '/').lstrip('/')
        if ('/Android/data/' + _PACKAGE + '/contents/' in relative
                or '/' + _PACKAGE + '/app_contents/' in relative):
            parts = relative.split('/')
            if with_media and len(parts) >= 5 and os.path.isfile(path):
                match = _MEDIA_USER.search(relative)
                user = match.group(1) if match else (
                    android_user(relative) or '0')
                media.setdefault((user, parts[-3], name), []).append((path, parts[-4]))
            continue
        container = _container_of(norm)
        relative_container = _container_of(relative)
        if container is None or relative_container is None:
            continue
        user = android_user(relative) or '0'
        # Every spelling of one app directory (data/data, data/user/0) shares this key;
        # a rollback snapshot or another user's directory does not.
        container_key = canonical_path(relative_container.lstrip('/'))[0]
        if name.endswith('Feature_DataStore.pref.preferences_pb'):
            datastores.setdefault(container_key, path)
            continue
        if name.endswith(('-wal', '-shm', '-journal')):
            continue
        folder = _account_dir(norm)
        account = f'Android user {user}'
        live_key = snapshot_key(relative_container.lstrip('/') + '/')
        if live_key is not None:
            account += ', rollback snapshot'
        if not folder.endswith('/databases'):
            account += ', account folder ' + folder.rsplit('/', 1)[-1]
        entry = accounts.setdefault((container_key, folder.rsplit('/databases', 1)[-1]), {
            'container': container_key, 'live_container': (live_key or '').rstrip('/'),
            'user': user, 'account': account,
            'live': None, 'backups': [], 'users_db': None})
        if name == 'KakaoTalk.db':
            entry['live'] = path
        elif _BACKUP_NAME.match(name):
            entry['backups'].append(path)
        elif name == 'crypto_user_database':
            entry['users_db'] = path
    for entry in accounts.values():
        # unique_files drops a snapshot's DataStore file when it is identical to the
        # live one, so a snapshot falls back to the live directory's copy.
        entry['datastore'] = (datastores.get(entry['container'])
                              or datastores.get(entry['live_container']))
        entry['backups'].sort()
    return dict(sorted(accounts.items())), media


def _open_users_db(entry):
    """A read-only connection to crypto_user_database, or None."""
    if not _SQLCIPHER_AVAILABLE or not entry.get('users_db') or not entry.get('datastore'):
        return None
    passphrase = read_passphrase(entry['datastore'])
    if passphrase is None:
        logfunc('KakaoTalk: no user database passphrase in Feature_DataStore')
        return None
    try:
        con = sqlcipher.connect(  # pylint: disable=no-member
            f"file:{get_sqlite_db_path(entry['users_db'])}?mode=ro", uri=True)
        cur = con.cursor()
        cur.execute(f"PRAGMA hexkey = '{passphrase.hex()}'")
        cur.execute("SELECT count(*) FROM sqlite_master")
        cur.fetchall()
        return con
    except _DB_ERRORS as ex:
        logfunc(f'KakaoTalk: could not open crypto_user_database: {ex}')
        return None


def _nicknames(entry):
    con = _open_users_db(entry)
    if con is None:
        return {}
    try:
        return {row[0]: row[1] for row in con.execute('SELECT id, nickname FROM user')}
    except _DB_ERRORS as ex:
        logfunc(f'KakaoTalk: could not read crypto_user_database user table: {ex}')
        return {}
    finally:
        con.close()


def _table_rows(db_path, query):
    db = open_sqlite_db_readonly(db_path)
    if db is None:
        return []
    try:
        return db.execute(query).fetchall()
    except sqlite3.Error as ex:
        logfunc(f'KakaoTalk: could not read {db_path}: {ex}')
        return []
    finally:
        db.close()


_CHAT_LOG_QUERY = ('SELECT id, type, chat_id, user_id, message, attachment, created_at, '
                   'deleted_at, v FROM chat_logs')
_ROOM_QUERY = 'SELECT id, type, members FROM chat_rooms'


def _chat_logs(entry):
    """(rows, rooms, sources): chat_logs rows from the live database and the rows only a
    backup holds, each tagged with where it was found."""
    rows, seen, sources = [], set(), []
    for label, path in [('Live database', entry['live'])] + [
            ('Backup file', backup) for backup in entry['backups']]:
        if not path:
            continue
        sources.append(path)
        for row in _table_rows(path, _CHAT_LOG_QUERY):
            key = (row[2], row[0])
            if key in seen:
                continue
            seen.add(key)
            rows.append(row + (label,))
    rooms = {}
    for path in [entry['live']] + entry['backups']:
        if not path:
            continue
        for room_id, room_type, members in _table_rows(path, _ROOM_QUERY):
            rooms.setdefault(room_id, (room_type, members))
    rows.sort(key=lambda row: (row[6] or 0, row[0] or 0))
    return rows, rooms, sources


def _enc_of(v_column):
    try:
        v = json.loads(v_column) if v_column else {}
    except ValueError:
        return 0, False
    if not isinstance(v, dict):
        return 0, False
    enc = v.get('enc', 0)
    if enc is True or enc == 'true':
        enc = 1
    try:
        enc = int(enc)
    except (TypeError, ValueError):
        enc = 0
    return enc, bool(v.get('isMine'))


def base_type(value):
    """The message type with a flag bit removed, as ChatMessageType.Companion.c does."""
    if not isinstance(value, int) or value <= 0:
        return value
    if value & 16384:
        return value & ~16384
    if value & 268435456:
        return value & ~268435456
    return value


def _type_label(value):
    if value is None:
        return ''
    if not isinstance(value, int):
        return str(value)
    flags = [flag for bit, flag in _TYPE_FLAGS if value > 0 and value & bit]
    if not flags:
        name = _MESSAGE_TYPES.get(value)
        return f'{name} ({value})' if name else f'{value} (no name mapped)'
    base = base_type(value)
    if base != value:
        name = _MESSAGE_TYPES.get(base)
        label = f'{name} ({base})' if name else f'{base} (no name mapped)'
    else:
        # OPENLINK_ILLEGAL_BLIND is not removed by ChatMessageType.Companion.c.
        label = f'{value} (no name mapped)'
    return f"{label}, stored {value} with {' and '.join(flags)}"


def _participants(members, nicknames):
    try:
        ids = json.loads(members) if members else []
    except ValueError:
        return members or ''
    if not isinstance(ids, list):
        return members
    return ', '.join(str(nicknames.get(i) or i) for i in ids)


_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _ts(seconds):
    """A Unix time in seconds as UTC; blank for 0 or NULL."""
    if not isinstance(seconds, (int, float)) or isinstance(seconds, bool) or not seconds:
        return ''
    try:
        return _EPOCH + timedelta(seconds=seconds)
    except (OverflowError, ValueError):
        logfunc(f'KakaoTalk: time value out of range: {seconds}')
        return ''


def _decode_row(row):
    log_id, msg_type, chat_id, user_id, message, attachment, created, deleted, v, found = row
    enc, is_mine = _enc_of(v)
    uid = user_id or 0
    if enc == -1:
        # DataBaseResourceCrypto.c: enc -1 is stored without encryption.
        text, text_ok = message, True
        att_text, att_ok = attachment, True
    else:
        text, text_ok = decrypt_field(message, uid, enc)
        att_text, att_ok = decrypt_field(attachment, uid, enc)
    try:
        att_json = json.loads(att_text) if isinstance(att_text, str) and att_text else None
    except ValueError:
        att_json = None
    status = []
    if (isinstance(message, str) and message.strip()
            and message not in ('{}', '[]') and not text_ok):
        status.append('message')
    if (isinstance(attachment, str) and attachment.strip()
            and attachment not in ('{}', '[]') and not att_ok):
        status.append('attachment')
    if isinstance(message, bytes):
        text = f'<{len(message)}-byte BLOB as stored>'
        status.append('message (BLOB)')
    if isinstance(attachment, bytes):
        att_text = f'<{len(attachment)}-byte BLOB as stored>'
        status.append('attachment (BLOB)')
    decryption = 'Not decrypted: ' + ', '.join(status) if status else ''
    return {'log_id': log_id, 'type': msg_type, 'chat_id': chat_id, 'user_id': user_id,
            'text': text if text is not None else '', 'attachment': att_text or '',
            'attachment_json': att_json, 'created': created, 'deleted': deleted,
            'direction': 'Sent' if is_mine else 'Received', 'decryption': decryption,
            'found': found}


def _media_for(decoded, user, media_index):
    if base_type(decoded['type']) == _MULTI_PHOTO_TYPE:
        return '', 'Multi-photo media not resolved'
    content, thumbnail = media_names(decoded['attachment_json'])
    if not content and not thumbnail:
        return '', ''
    chat = str(decoded['chat_id'])
    for kind, names in (('Content file', content), ('Thumbnail', thumbnail)):
        for name in names:
            path = next((p for p, _ in media_index.get((user, chat, name), [])), None)
            if path:
                mime = guess_mime(path) or 'type not recognised'
                return check_in_media(path, name), f'{kind} ({mime})'
    return '', 'Named file not found'


@artifact_processor
def kakaotalk_messages(context):
    accounts, media_index = _collect(context, with_media=True)
    data_list, sources = [], []
    for entry in accounts.values():
        if not entry['live'] and not entry['backups']:
            continue
        nicknames = _nicknames(entry)
        rows, rooms, db_sources = _chat_logs(entry)
        sources.extend(db_sources)
        for row in rows:
            decoded = _decode_row(row)
            room_type, members = rooms.get(decoded['chat_id'], ('', ''))
            media_ref, media_status = _media_for(decoded, entry['user'], media_index)
            data_list.append((
                _ts(decoded['created']), 'Yes' if (decoded['deleted'] or 0) > 0 else 'No',
                decoded['deleted'] or '', f"{entry['account']}: chat {decoded['chat_id']}",
                entry['account'], decoded['chat_id'], room_type or '', _participants(members, nicknames), decoded['direction'],
                nicknames.get(decoded['user_id'], ''), decoded['user_id'],
                decoded['text'], _type_label(decoded['type']), decoded['attachment'],
                media_ref, media_status, decoded['decryption'], decoded['log_id'],
                decoded['found']))
    headers = (('Created', 'datetime'), 'Deleted', ('Deleted At (as stored)', 'number'),
               'Conversation', 'Account', 'Chat ID', 'Room Type',
               'Participants', 'Direction', 'Sender', 'Sender ID', 'Message', 'Message Type',
               'Attachment', ('Media', 'media'), 'Media Status', 'Decryption', 'Log ID',
               'Found In')
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def kakaotalk_calls(context):
    accounts, _ = _collect(context)
    data_list, sources = [], []
    for entry in accounts.values():
        if not entry['live'] and not entry['backups']:
            continue
        nicknames = _nicknames(entry)
        rows, rooms, db_sources = _chat_logs(entry)
        sources.extend(db_sources)
        for row in rows:
            if base_type(row[1]) != _CALL_TYPE:
                continue
            decoded = _decode_row(row)
            att = decoded['attachment_json'] if isinstance(decoded['attachment_json'],
                                                           dict) else {}
            room_type, members = rooms.get(decoded['chat_id'], ('', ''))
            data_list.append((
                _ts(decoded['created']), entry['account'], decoded['chat_id'], room_type or '',
                _participants(members, nicknames), decoded['direction'],
                nicknames.get(decoded['user_id'], ''), decoded['user_id'],
                att.get('type', ''), att.get('duration', ''), att.get('callId', ''),
                decoded['decryption'], decoded['log_id'], decoded['found']))
    headers = (('Time', 'datetime'), 'Account', 'Chat ID', 'Room Type', 'Participants', 'Direction',
               'Sender', 'Sender ID', 'Call Event', ('Duration (s)', 'number'), 'Call ID',
               'Decryption', 'Log ID', 'Found In')
    return headers, data_list, '\n'.join(sources)


_USER_QUERY = ('SELECT created_at, friend_added_at, id, nickname, friend_nickname, '
               'contact_name, phone_number, status_message, relation, user_type, blocked, '
               'hidden, favorite, profile_image_url FROM user')


@artifact_processor
def kakaotalk_contacts(context):
    accounts, _ = _collect(context)
    data_list, sources = [], []
    for entry in accounts.values():
        if not entry.get('users_db'):
            continue
        sources.append(entry['users_db'])
        con = _open_users_db(entry)
        if con is None:
            continue
        try:
            rows = con.execute(_USER_QUERY).fetchall()
        except _DB_ERRORS as ex:
            logfunc(f'KakaoTalk: could not read crypto_user_database user table: {ex}')
            rows = []
        finally:
            con.close()
        for (created, added, user_id, nickname, friend_nickname, contact_name, phone,
             status, relation, user_type, blocked, hidden, favorite, image) in rows:
            relation_name = _RELATIONS.get(relation)
            type_name = _USER_TYPES.get(user_type)
            data_list.append((
                _ts(created / 1000) if isinstance(created, (int, float)) else '',
                added if added is not None else '', user_id, nickname or '',
                friend_nickname or '', contact_name or '', phone or '', status or '',
                f'{relation_name} ({relation})' if relation_name else relation,
                f'{type_name} ({user_type})' if type_name else user_type,
                'Yes' if blocked else 'No', 'Yes' if hidden else 'No',
                'Yes' if favorite else 'No', image or ''))
    headers = (('Record Created', 'datetime'), ('Friend Added At (as stored)', 'number'),
               'User ID', 'Nickname', 'Friend Nickname', 'Contact Name', 'Phone Number',
               'Status Message', 'Relation', 'User Type', 'Blocked', 'Hidden', 'Favorite',
               'Profile Image URL')
    return headers, data_list, '\n'.join(sources)


@artifact_processor
def kakaotalk_media(context):
    accounts, media_index = _collect(context, with_media=True)
    linked = {}
    for entry in accounts.values():
        if not entry['live'] and not entry['backups']:
            continue
        rows, _, _ = _chat_logs(entry)
        for row in rows:
            decoded = _decode_row(row)
            content, thumbnail = media_names(decoded['attachment_json'])
            for kind, names in (('content', content), ('thumbnail', thumbnail)):
                for name in names:
                    linked.setdefault((entry['user'], str(decoded['chat_id']), name), []).append(
                        f"{decoded['log_id']} ({kind})")
    data_list = []
    for (user, chat, name), copies in sorted(media_index.items()):
        for path, type_folder in copies:
            data_list.append(_media_row(context, user, chat, name, path, type_folder,
                                        linked))
    headers = (('Media', 'media'), 'Account', 'Chat ID (folder)', 'Message Type (folder)',
               'Linked Log ID', 'Type From Bytes', ('Size (bytes)', 'number'), 'Path')
    return headers, data_list, '\n'.join(sorted({os.path.dirname(os.path.dirname(p))
                                                 for copies in media_index.values()
                                                 for p, _ in copies}))


def _media_row(context, user, chat, name, path, type_folder, linked):
    try:
        folder_type = base64.b64decode(type_folder, validate=True).decode('ascii')
    except (ValueError, UnicodeDecodeError):
        folder_type = ''
    type_label = _type_label(int(folder_type)) if folder_type.lstrip('-').isdigit() else ''
    try:
        size = os.path.getsize(path)
    except OSError:
        size = ''
    return (check_in_media(path, name), f'Android user {user}', chat, type_label,
            ', '.join(linked.get((user, chat, name), [])), guess_mime(path) or '', size,
            context.get_relative_path(path))
