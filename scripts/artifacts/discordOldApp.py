__artifacts_v2__ = {
    "discordOldAppMessages": {
        "name": "Discord - Cached Messages (older app)",
        "description": "Messages the older Discord app (images from 2020 and 2021) cached in its files folder "
                       "(STORE_MESSAGES_CACHE_V*), with the cached picture where the app still holds it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "The file is a Java object written with the Kryo library. It names each class but not its fields, so the "
                 "field order has to come from the app. For com.discord.models.domain.ModelMessage (seen in V24) it "
                 "was "
                 "read from the app on pixel3_a11 (version code 1254), Kryo's own reader included. For "
                 "com.discord.models.message.Message (seen in V36) no app copy was available: the field names of "
                 "that class and the ones it holds come from class outlines "
                 "published for a later version "
                 "(https://github.com/bluemods/Bluecord/blob/94ea8fd6fc32732037098c4ef87b3cf3356a6d94/app/src/main/stubs/com/discord/models/message/Message.java "
                 "and the com/discord/api files beside it) and were checked against the file. Both test files were "
                 "read to their last byte, and the stored time "
                 "of every message is the time held in its ID, cut to whole seconds on pixel3_a12. When a file "
                 "holds something this reader does not know, such as a link preview in the newer layout, reading stops "
                 "there: the messages before it are reported and the log says where it stopped. "
                 "Timestamp is UTC. Edited "
                 "Timestamp was empty on every message of both files. Call Ended is the call's endedTimestamp. "
                 "Direction is Outgoing when the sender is the account ID in "
                 "com.discord_preferences.xml (LOG_CACHE_KEY_USER_ID), and blank when that ID is missing. Message Type "
                 "is as stored; the app at version code 1254 names 0 TYPE_DEFAULT, 3 TYPE_CALL and 7 "
                 "TYPE_USER_JOIN, the only "
                 "values in the two files. Attachment shows a picture from the app's "
                 "image cache when the name of a cached "
                 "file equals the SHA-1, in base64, of the attachment's proxy address with a width, a height and "
                 "format=webp "
                 "added. The size asked for is not stored, so widths 1 to 4096 at the picture's proportions are "
                 "tried. On the "
                 "tested images every attachment matched (6 on pixel3_a11 and 2 on pixel3_a12). The "
                 "app cached recent messages only, so a missing message is not evidence that it was never sent.",
        "paths": ('*/com.discord/files/STORE_MESSAGES_CACHE_V*',
                  '*/com.discord/shared_prefs/com.discord_preferences.xml',
                  '*/com.discord/cache/app_images_cache*/*.cnt'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "pixel3_a11": "Android 11 | com.discord | 17 rows",
            "pixel3_a12": "Android 12 | com.discord | 30 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Channel ID",
                "textColumn": "Content",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Username",
                "mediaColumn": "Attachment"
            }
        },
    },
}

import base64
import hashlib
import os
import re
from datetime import datetime, timezone

from scripts.artifacts.discordAccounts import folder_key, read_preferences
from scripts.artifacts.storagePathViews import android_user, unique_files
from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc

_STORE = re.compile(r'^STORE_MESSAGES_CACHE_V(\d+)$')
_MODEL = 'com.discord.models.domain.'

# How a field is stored. INT, LONG and BOOL are bare; the _N ones, TEXT and final classes have a marker that
# tells null. ANY names the class of the value first. A list or a map also needs the kind of its members.
INT, LONG, BOOL, INT_N, LONG_N, BOOL_N, TEXT, NULL = 'int', 'long', 'bool', 'int?', 'long?', 'bool?', 'text', 'null'
ANY = ('any',)


def _many(member):
    return ('any', member)


# The fields of each class in the order Kryo writes them, which is by name. A final class is never named in the
# file, so those are keyed by their simple name here. NULL is a field only ever seen empty.
_CLASSES = {
    _MODEL + 'ModelMessage': (
        ('activity', ANY), ('application', ANY), ('attachments', _many(ANY)), ('author', ANY), ('call', ANY),
        ('channelId', LONG), ('content', TEXT), ('editedTimestamp', TEXT), ('embeds', _many(ANY)), ('flags', LONG_N),
        ('id', LONG), ('initialAttemptTimestamp', LONG_N), ('lastManualAttemptTimestamp', LONG_N),
        ('localAttachments', _many(NULL)), ('mentionEveryone', BOOL), ('mentionRoles', _many(LONG_N)),
        ('mentions', _many(ANY)), ('messageReference', ANY), ('nonce', TEXT), ('numRetries', INT_N),
        ('pinned', BOOL_N), ('reactions', ('any', TEXT, ANY)), ('stickers', _many(NULL)), ('timestamp', TEXT),
        ('tts', BOOL), ('type', INT), ('webhookId', LONG_N)),
    _MODEL + 'ModelMessage$Activity': (('partyId', TEXT), ('type', INT)),
    _MODEL + 'ModelMessage$Call': (('endedTimestamp', TEXT), ('participants', _many(LONG_N))),
    _MODEL + 'ModelMessage$MessageReference': (('channelId', LONG_N), ('guildId', LONG_N), ('messageId', LONG_N)),
    _MODEL + 'ModelMessageAttachment': (
        ('filename', TEXT), ('height', INT), ('id', TEXT), ('proxyUrl', TEXT), ('size', LONG_N), ('url', TEXT),
        ('width', INT)),
    _MODEL + 'ModelMessageEmbed': (
        ('attachment', BOOL), ('author', ANY), ('color', INT_N), ('description', TEXT), ('fields', _many(ANY)),
        ('footer', ANY), ('image', ANY), ('provider', ANY), ('referenceId', LONG_N), ('thumbnail', ANY),
        ('timestamp', TEXT), ('title', TEXT), ('type', TEXT), ('url', TEXT), ('video', ANY)),
    _MODEL + 'ModelMessageEmbed$Field': (('inline', BOOL), ('name', TEXT), ('value', TEXT)),
    _MODEL + 'ModelMessageEmbed$Item': (
        ('height', INT), ('iconUrl', TEXT), ('name', TEXT), ('proxyIconUrl', TEXT), ('proxyUrl', TEXT), ('text', TEXT),
        ('url', TEXT), ('width', INT)),
    _MODEL + 'ModelMessageReaction': (('count', INT), ('emoji', ANY), ('me', BOOL)),
    _MODEL + 'ModelMessageReaction$Emoji': (('id', TEXT), ('isAnimated', BOOL), ('name', TEXT)),
    _MODEL + 'ModelUser': (
        ('avatar', TEXT), ('bot', BOOL), ('discriminator', INT), ('discriminatorWithPadding', ANY), ('flags', INT_N),
        ('id', LONG), ('mention', ANY), ('premiumTier', ANY), ('publicFlags', INT_N), ('system', BOOL),
        ('username', TEXT)),
    'java.util.concurrent.atomic.AtomicReference': (),
    'com.discord.models.message.Message': (
        ('activity', NULL), ('allowedMentions', NULL), ('application', NULL), ('applicationId', LONG_N),
        ('attachments', _many(('final', 'MessageAttachment'))), ('author', ('final', 'User')),
        ('cachedReactionsMap', ('any', TEXT, ANY)), ('call', ('final', 'MessageCall')), ('channelId', LONG),
        ('components', _many(NULL)), ('content', TEXT), ('editedTimestamp', ('final', 'UtcDateTime')),
        ('embeds', _many(NULL)), ('flags', LONG_N), ('guildId', LONG_N), ('hit', BOOL_N), ('id', LONG),
        ('initialAttemptTimestamp', LONG_N), ('interaction', NULL), ('lastManualAttemptTimestamp', LONG_N),
        ('localAttachments', _many(NULL)), ('mentionEveryone', BOOL_N), ('mentionRoles', _many(LONG_N)),
        ('mentions', _many(('final', 'User'))), ('messageReference', NULL), ('nonce', TEXT), ('numRetries', INT_N),
        ('pinned', BOOL_N), ('reactions', _many(NULL)), ('referencedMessage', NULL), ('stickerItems', _many(NULL)),
        ('stickers', _many(NULL)), ('thread', NULL), ('timestamp', ('final', 'UtcDateTime')), ('tts', BOOL_N),
        ('type', INT_N), ('webhookId', LONG_N)),
    'com.discord.nullserializable.NullSerializable$b': (('value', TEXT), ('value (parent class)', TEXT)),
    'MessageAttachment': (
        ('filename', TEXT), ('height', INT_N), ('id', LONG), ('proxyUrl', TEXT), ('size', LONG), ('url', TEXT),
        ('width', INT_N)),
    'MessageCall': (('endedTimestamp', ('final', 'UtcDateTime')), ('participants', _many(LONG_N))),
    'User': (
        ('analyticsToken', TEXT), ('approximateGuildCount', INT_N), ('avatar', ANY), ('banner', ANY),
        ('bannerColor', ANY), ('bio', ANY), ('bot', BOOL_N), ('discriminator', TEXT), ('email', TEXT),
        ('flags', INT_N), ('id', LONG), ('locale', TEXT), ('member', NULL), ('mfaEnabled', BOOL_N),
        ('nsfwAllowed', NULL), ('phone', NULL), ('premiumType', NULL), ('publicFlags', INT_N), ('system', BOOL_N),
        ('token', TEXT), ('username', TEXT), ('verified', BOOL_N)),
    'UtcDateTime': (('dateTimeMillis', LONG),),
}
_MAPS = ('java.util.HashMap', 'java.util.LinkedHashMap', 'c0.t.x')  # the last is an obfuscated map class of V36
# Kryo's numbers for the classes it knows without a name
_KNOWN = {2: INT, 5: BOOL, 9: LONG}


class UnknownData(ValueError):
    """The file holds something the field lists above do not describe, or it ends early."""


class KryoReader:
    """Reads the values of a Kryo 4 stream written with references on and fields sorted by name."""

    def __init__(self, data):
        self.data = data
        self.position = 0
        self.objects = []
        self.names = []

    def byte(self):
        if self.position >= len(self.data):
            raise UnknownData('the file ends inside a value')
        self.position += 1
        return self.data[self.position - 1]

    def unsigned(self, size=5):
        value = 0
        for index in range(size):
            part = self.byte()
            if index == 8:                      # the ninth byte of a long carries eight bits
                return value | part << 56
            value |= (part & 0x7f) << (7 * index)
            if part < 0x80:
                return value
        raise UnknownData('a number is too long')

    def signed(self, size):
        value = self.unsigned(size)
        return (value >> 1) ^ -(value & 1)

    def text(self):
        first = self.byte()
        if not first & 0x80:                    # ASCII, the last character marked by its high bit
            characters = [first]
            while not characters[-1] & 0x80:
                characters.append(self.byte())
            characters[-1] &= 0x7f
            return bytes(characters).decode('ascii')
        length = first & 0x3f
        shift = 6
        more = first & 0x40
        while more:
            part = self.byte()
            length |= (part & 0x7f) << shift
            shift += 7
            more = part & 0x80
        if not length:
            return None
        units = bytearray()
        for _ in range(length - 1):             # UTF-16 units, each in one to three bytes
            unit = self.byte()
            if unit >> 4 in (12, 13):
                unit = (unit & 0x1f) << 6 | self.byte() & 0x3f
            elif unit >> 4 == 14:
                unit = (unit & 0x0f) << 12 | (self.byte() & 0x3f) << 6
                unit |= self.byte() & 0x3f
            elif unit >= 0x80:
                raise UnknownData('a character is not valid')
            units += unit.to_bytes(2, 'little')
        return units.decode('utf-16-le', 'replace')

    def class_name(self):
        """The class of the next value: a name, one of _KNOWN, or None for null."""
        number = self.unsigned()
        if number == 0:
            return None
        if number != 1:
            if number not in _KNOWN:
                raise UnknownData(f'class number {number} is not known')
            return _KNOWN[number]
        index = self.unsigned()
        if index == len(self.names):
            self.names.append(self.text())
        elif index > len(self.names):
            raise UnknownData('a class name is missing')
        return self.names[index]

    def start_object(self):
        """(True, None) before a new object, or (False, the object) for null and for one already read."""
        marker = self.unsigned()
        if marker == 1:
            self.objects.append(None)
            return True, len(self.objects) - 1
        if marker == 0:
            return False, None
        if marker - 2 >= len(self.objects):
            raise UnknownData('an object is referred to before it is read')
        return False, self.objects[marker - 2]

    def _object(self, read):
        new, value = self.start_object()
        if not new:
            return value
        self.objects[value] = result = read()
        return result

    def value(self, kind):
        if isinstance(kind, tuple):
            if kind[0] == 'final':
                return self._object(lambda: self.fields(kind[1]))
            name = self.class_name()
            if name is None:
                return None
            if name in _KNOWN.values():
                return self.value(name)
            return self._object(lambda: self._body(name, kind[1:]))
        if kind.endswith('?'):
            marker = self.byte()
            if marker > 1:
                raise UnknownData('a marker is neither 0 nor 1')
            return self.value(kind[:-1]) if marker else None
        if kind == TEXT:
            return self._object(self.text)
        if kind == NULL:
            if self.byte():
                raise UnknownData('a value is present that this reader cannot decode')
            return None
        return self.signed(5) if kind == INT else self.signed(9) if kind == LONG else bool(self.byte())

    def _body(self, name, members):
        if name == 'java.util.ArrayList' and len(members) == 1:
            return [self.value(members[0]) for _ in range(self.unsigned())]
        if name in _MAPS and len(members) == 2:
            return {self.value(members[0]): self.value(members[1]) for _ in range(self.unsigned())}
        return self.fields(name)

    def fields(self, name):
        if name not in _CLASSES:
            raise UnknownData(f'class {name} is not known')
        record = {}
        for field, kind in _CLASSES[name]:
            try:
                record[field] = self.value(kind)
            except UnknownData as error:
                raise UnknownData(f'{name.rsplit(".", 1)[-1]}.{field}: {error}') from None
        return record


def read_messages(data):
    """(messages, problem): every message read, and why reading stopped, or '' when the whole file was read."""
    reader = KryoReader(data)
    messages = []
    try:
        if reader.class_name() != 'java.util.HashMap' or not reader.start_object()[0]:
            raise UnknownData('the file does not start with a map')
        for _ in range(reader.unsigned()):
            reader.value(ANY)                   # the channel ID, which every message also holds
            if reader.class_name() != 'java.util.ArrayList' or not reader.start_object()[0]:
                raise UnknownData('a channel does not hold a list')
            for _ in range(reader.unsigned()):
                message = reader.value(ANY)
                if not isinstance(message, dict):
                    raise UnknownData('a message is not an object')
                messages.append(message)
        if reader.position != len(data):
            raise UnknownData('data is left over')
    except UnknownData as error:
        return messages, f'{error} (byte {reader.position} of {len(data)})'
    return messages, ''


def _time(value):
    """UTC time from either layout: ISO 8601 text, or an object with Unix milliseconds."""
    try:
        if isinstance(value, dict):
            return datetime.fromtimestamp(value['dateTimeMillis'] / 1000, timezone.utc)
        return datetime.fromisoformat(value).astimezone(timezone.utc) if value else ''
    except (ValueError, OverflowError, OSError):
        return value if isinstance(value, str) else ''


def _cached_picture(pictures, attachment):
    """The cached file whose name is the SHA-1 of the attachment's address with the size asked for, or None."""
    address, width, height = attachment['proxyUrl'], attachment['width'], attachment['height']
    if not pictures or not address or not width or not height:
        return None
    for asked in range(1, 4097):
        near = round(asked * height / width)
        for tall in (near - 1, near, near + 1):
            digest = hashlib.sha1(f'{address}?width={asked}&height={tall}&format=webp'.encode()).digest()
            path = pictures.get(base64.urlsafe_b64encode(digest).decode().rstrip('='))
            if path:
                return path
    return None


def _picture_type(path):
    with open(path, 'rb') as handle:
        head = handle.read(12)
    if head[:4] == b'RIFF' and head[8:] == b'WEBP':
        return 'image/webp', 'webp'
    return ('image/png', 'png') if head.startswith(b'\x89PNG') else ('image/jpeg', 'jpg')


def _media(pictures, message):
    for attachment in message['attachments'] or []:
        path = _cached_picture(pictures, attachment)
        if path:
            kind, extension = _picture_type(path)
            return check_in_media(path, attachment['filename'] or '', force_type=kind, force_extension=extension) or ''
    return ''


def _joined(values):
    return '; '.join('' if value is None else str(value) for value in values)


@artifact_processor
def discordOldAppMessages(context):
    data_headers = (
        ('Timestamp', 'datetime'), ('Edited Timestamp', 'datetime'), ('Call Ended', 'datetime'), 'Direction', 'Username',
        'Content', ('Attachment', 'media'), 'Attachment Filenames', 'Attachment URLs', 'Message Type (as stored)',
        'Call Participants', 'Mentions', 'Channel ID', 'Message ID', 'Sender ID', 'Account ID', 'Android User')
    stores, accounts, pictures = [], {}, {}
    for path in unique_files(context, keep_differing_views=True):
        path = str(path)
        name = os.path.basename(path)
        relative = context.get_relative_path(path)
        folder = folder_key(context, path)
        version = _STORE.match(name)
        if version:
            stores.append((folder, -int(version.group(1)), path, relative))
        elif name.endswith('.cnt'):
            pictures.setdefault(folder, {}).setdefault(name[:-4], path)
        elif name == 'com.discord_preferences.xml' and not accounts.get(folder):
            accounts[folder] = read_preferences(path, relative).get('LOG_CACHE_KEY_USER_ID', '')

    data_list = []
    seen = set()
    for folder, _version, path, relative in sorted(stores):
        with open(path, 'rb') as handle:
            messages, problem = read_messages(handle.read())
        if problem:
            logfunc(f'Discord: stopped reading {relative} after {len(messages)} messages: {problem}')
        account = accounts.get(folder, '')
        for message in messages:
            sender = message['author'] or {}
            call = message['call'] or {}
            files = message['attachments'] or []
            row = (_time(message['timestamp']), _time(message['editedTimestamp']), _time(call.get('endedTimestamp')),
                   ('Outgoing' if str(sender['id']) == account else 'Incoming') if account and sender else '',
                   sender.get('username') or '', message['content'] or '',
                   _joined(item['filename'] for item in files), _joined(item['url'] for item in files),
                   message['type'], _joined(call.get('participants') or []),
                   _joined(user['username'] for user in message['mentions'] or []), str(message['channelId']),
                   str(message['id']), str(sender.get('id') or ''), account, android_user(relative))
            # copies of the file, and an older version left beside a newer one, repeat messages
            if (folder, row) not in seen:
                seen.add((folder, row))
                data_list.append((*row[:6], _media(pictures.get(folder), message), *row[6:]))
    return data_headers, data_list, '\n'.join(path for _folder, _version, path, _relative in sorted(stores))
