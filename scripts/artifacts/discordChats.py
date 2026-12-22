__artifacts_v2__ = {
    "get_discordChats": {
        "name": "discordChats",
        "description": "Parses Discord chat messages from the kv-storage key-value store, including messages "
                       "another state in its write-ahead log holds and the current state does not",
        "author": "@abrignoni",
        "creation_date": "2023-09-18",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Each account's "
                 "kv-storage/@account.<id>/a database is read separately (one account on each of the 8 tested images holding one); Direction is Outgoing when the sender id equals the account id in that "
                 "folder name. Attachment renders the first attachment whose URL path (scheme, host and path, "
                 "ignoring the signature and size parameters) equals the URL of an image entry in the same "
                 "container's OkHttp response cache (cache/http-cache, <hash>.0 metadata beside the <hash>.1 "
                 "body), taking the largest cached copy; of the 22 messages with an attachment on "
                 "the tested images 7 rendered. Attachment Filename, "
                 "Attachment URL and Attachment Proxy URL list every attachment as stored, joined with semicolons. "
                 "The cache is the same store the Discord Cached Messages artifact reads, and on the tested images "
                 "it held every kv-storage message but 2 on "
                 "falken_a326u_a13 and 5 on each samsung_a166u_a16 image. On the tested images Edited Timestamp was blank, Pinned "
                 "was False and Mention Roles was an empty list on every message, Mentions was an empty list on "
                 "all but one image, on three images every message carried the same Avatar value, and on six the messages sat in one Channel ID. "
                 "Conversation, Server Name, Server ID, Channel Name and DM Recipients come from the channel and server records the app caches in the kv_cache0 table of the same database, matched on Channel ID. For a server channel, Conversation is the server name (or the server id when no server record is cached) and #channel name; for a channel with no guild_id it is the channel name, or 'DM:' and the recipients from the record's rawRecipients (username and user id). When rawRecipients is absent the ids in recipients are used. The DM label is given to any cached channel with no guild_id and no name; the channel type is not checked. In tested samples every such channel had type 1, which the Discord Developer Documentation lists as a direct message between users (https://docs.discord.com/developers/resources/channel). When the channel is not cached those columns are blank and Conversation shows the Channel ID (not exercised on the tested images; every channel was cached). In tested samples every row resolved: 25 of 47 "
                 "on pixel7a_a14 and 2 of 27 on falken_a326u_a13 in a server channel and the rest in a channel "
                 "with no guild_id, and all rows on userb2_a13 (25), hc_pixel8pro_a16 (7) samsungs20_a13 (1) and both "
                 "samsung_a166u_a16 images (25 each) in a channel with no guild_id. Channel Name was blank on every row in a channel with no "
                 "guild_id. "
                 "Record Origin. Live rows come from a normal read of messages0. Recovered rows do not: their key, columns a to f of messages0, is held by another state in the database's write-ahead log and absent from the current one. messages0 declares no primary key; the unique index messages0_by_key on a to f is what makes a row one message, so a row whose key the current state still holds is not reported, whatever its older versions held. Recovery Method and Recovery Location are filled in only on Recovered rows. Why a Recovered row is absent is not established here. States are read by scripts/sqlite_wal.py: each earlier committed state of the log's current generation (state n is the database after the first n committed transactions, and state 0 the database file without its log), the previous generation's left-over frames where its checks pass, and frames after the last commit. A Recovered row is reported once, as the newest committed state holding its key stored it, else the previous generation's newest left-over commit, else the frames after the last commit. Recovery Location names the committed states the key was read in, with their first and last numbers, and the previous log generation with the first and last numbers of its left-over commits; for a key read only after the last commit it names the log's frames after the last commit. Recovery Method is WAL committed states, or WAL uncommitted frames for a key read only after the last commit. The previous-generation and uncommitted-frame paths were not exercised on these images or by the unit test. "
                 "On the tested images no Recovered row was returned, so Record Origin held Live on "
                 "every row and Recovery Method and Recovery Location were empty on every row. "
                 "falken_a326u_a13, pixel7a_a14 and userb2_a13 had a log beside the database, and "
                 "every key held by the states that could be read was still current; on falken_a326u_a13 none of "
                 "the previous generation's 18 commits could be read. samsungs20_a13 had no log, and the reader found none on the samsung_a166u_a16 images; "
                 "hc_pixel8pro_a16 and hc_pixel8pro_a17 had an empty (0-byte) log, which the reader "
                 "treats as no log. The Recovered path is exercised "
                 "by a unit test, not by these images.",
        "paths": ('*/com.discord/files/kv-storage/*/a*',
                  '*/com.discord/cache/http-cache/[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f].[01]'),
        "output_types": "standard",
        "artifact_icon": "message",
        "sample_data": {
            "falken_a326u_a13": "Android 13 | com.discord | 27 rows",
            "hc_pixel8pro_a16": "Android 16 | com.discord vc 333012 | 7 rows",
            "hc_pixel8pro_a17": "Android 17 | com.discord | 7 rows",
            "pixel7a_a14": "Android 14 | com.discord vc 239015 | 47 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.discord | 25 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.discord | 25 rows",
            "samsungs20_a13": "Android 13 | com.discord vc 310011 | 1 row",
            "userb2_a13": "Android 13 | com.discord vc 255014 | 25 rows",
        },
        "data_views": {
            "conversation": {
                "conversationDiscriminatorColumn": "Channel ID",
                "conversationLabelColumn": "Conversation",
                "textColumn": "Content",
                "directionColumn": "Direction",
                "directionSentValue": "Outgoing",
                "timeColumn": "Timestamp",
                "senderColumn": "Username",
                "mediaColumn": "Attachment"
            }
        },
    }
}

import json
import os
import re
import sqlite3
import sys

from scripts.ilapfuncs import artifact_processor, check_in_media, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files
from scripts.artifacts.discordServers import (ORIGIN_LIVE, ORIGIN_RECOVERED, discord_channel_context,
                                              discord_kv_lookup, discord_removed_messages)

_PACKAGE = 'com.discord'
_ENTRY = re.compile(r'^([0-9a-f]{32})\.([01])$')
_ACCOUNT = re.compile(r'@account\.(\d+)')
_IMAGE_MAGIC = (
    (b'\xff\xd8\xff', 'image/jpeg', 'jpg'),
    (b'\x89PNG\r\n\x1a\n', 'image/png', 'png'),
    (b'GIF87a', 'image/gif', 'gif'),
    (b'GIF89a', 'image/gif', 'gif'),
)
# table mapping all non-printable characters to None; the stored JSON carries a leading length byte
_NOPRINT = {i: None for i in range(sys.maxunicode + 1) if not chr(i).isprintable()}


def _container_key(context, file_found):
    """A key shared by every file of one app container, across its storage-view spellings."""
    parts = context.get_relative_path(file_found).replace('\\', '/').split('/')
    if _PACKAGE in parts:
        parts = parts[:parts.index(_PACKAGE) + 1]
    return canonical_path('/'.join(parts))[0]


def _image_type(head):
    for magic, mime, extension in _IMAGE_MAGIC:
        if head.startswith(magic):
            return mime, extension
    if head[:4] == b'RIFF' and head[8:12] == b'WEBP':
        return 'image/webp', 'webp'
    return '', ''


def _url_path(url):
    return str(url or '').split('?', 1)[0].split('#', 1)[0]


def _cached_images(context, container, files):
    """{URL path: (size, body path, mime, extension)} of the largest cached image per URL in one container."""
    images = {}
    for file_found in files:
        file_found = str(file_found)
        base = os.path.basename(file_found)
        match = _ENTRY.match(base)
        if not match or match.group(2) != '0' or _container_key(context, file_found) != container:
            continue
        body_path = file_found[:-1] + '1'
        try:
            with open(file_found, 'rb') as handle:
                lines = handle.read().decode('utf-8', 'replace').split('\n')
            size = os.path.getsize(body_path)
            with open(body_path, 'rb') as handle:
                head = handle.read(16)
        except OSError:
            continue
        if not lines or not lines[0].startswith(('http://', 'https://')):
            continue
        # skip gzip-encoded bodies: the header block follows the vary block, so search the lines
        if any(line.lower().startswith('content-encoding:') and 'gzip' in line.lower() for line in lines[3:60]):
            continue
        mime, extension = _image_type(head)
        if not mime:
            continue
        path = _url_path(lines[0])
        if path not in images or size > images[path][0]:
            images[path] = (size, body_path, mime, extension)
    return images


def _media(images, url, name):
    hit = images.get(_url_path(url))
    if not hit:
        return ''
    _size, body_path, mime, extension = hit
    return check_in_media(body_path, name, force_type=mime, force_extension=extension) or ''


def _text(value):
    return '' if value is None else str(value)


@artifact_processor
def get_discordChats(context):
    files = unique_files(context)
    databases = [str(f) for f in files if os.path.basename(str(f)) == 'a' and '/kv-storage/' in str(f).replace('\\', '/')
                 and not os.path.isdir(f)]
    data_list = []
    sources = []
    for source_path in databases:
        account_match = _ACCOUNT.search(source_path)
        account_id = account_match.group(1) if account_match else ''
        user = android_user(context.get_relative_path(source_path))
        images = _cached_images(context, _container_key(context, source_path), files)
        lookup = discord_kv_lookup([source_path])
        db = open_sqlite_db_readonly(source_path)
        if db is None:
            continue
        try:
            rows = db.execute('SELECT data FROM messages0').fetchall()
        except sqlite3.Error as error:
            logfunc(f'Discord kv-storage {context.get_relative_path(source_path)}: {error}')
            rows = []
        sources.append(source_path)
        blobs = [(blob, ORIGIN_LIVE, '', '') for (blob,) in rows]
        blobs.extend((blob, ORIGIN_RECOVERED, method, location)
                     for blob, method, location in discord_removed_messages(source_path))
        for blob, origin, method, location in blobs:
            try:
                data = json.loads(bytes(blob).decode('utf-8', 'replace').translate(_NOPRINT))
            except (ValueError, TypeError):
                continue
            message = data.get('message') if isinstance(data, dict) else None
            if not isinstance(message, dict):
                continue
            author = message.get('author') or {}
            sender_id = _text(author.get('id'))
            attachments = [a for a in message.get('attachments') or [] if isinstance(a, dict)]
            media = ''
            for attachment in attachments:
                for url in (attachment.get('proxy_url'), attachment.get('url')):
                    media = _media(images, url, f"{_text(data.get('id'))}_{_text(attachment.get('filename'))}")
                    if media:
                        break
                if media:
                    break
            if account_id and sender_id:
                direction = 'Outgoing' if sender_id == account_id else 'Incoming'
            else:
                direction = ''
            channel_id = _text(data.get('channelId'))
            conversation, server_name, server_id, channel_name, recipients = \
                discord_channel_context(channel_id, *lookup)
            data_list.append((
                _text(message.get('timestamp')),
                _text(message.get('edited_timestamp')),
                direction,
                _text(author.get('username')),
                conversation,
                _text(message.get('content')),
                media,
                origin,
                channel_id,
                server_name,
                server_id,
                channel_name,
                recipients,
                _text(data.get('id')),
                '; '.join(_text(a.get('filename')) for a in attachments),
                '; '.join(_text(a.get('url')) for a in attachments),
                '; '.join(_text(a.get('proxy_url')) for a in attachments),
                _text(message.get('mentions')),
                _text(message.get('mention_roles')),
                _text(message.get('pinned')),
                _text(author.get('avatar')),
                sender_id,
                account_id,
                user,
                method,
                location,
            ))
        db.close()

    data_headers = (
        ('Timestamp', 'datetime'),
        ('Edited Timestamp', 'datetime'),
        'Direction',
        'Username',
        'Conversation',
        'Content',
        ('Attachment', 'media'),
        'Record Origin',
        'Channel ID',
        'Server Name',
        'Server ID',
        'Channel Name',
        'DM Recipients',
        'ID',
        'Attachment Filename',
        'Attachment URL',
        'Attachment Proxy URL',
        'Mentions',
        'Mention Roles',
        'Pinned',
        'Avatar',
        'Sender ID',
        'Account ID',
        'Android User',
        'Recovery Method',
        'Recovery Location',
    )
    return data_headers, data_list, '\n'.join(context.get_relative_path(p) for p in sources)
