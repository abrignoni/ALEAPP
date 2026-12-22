__artifacts_v2__ = {
    "discordNotifications": {
        "name": "Discord - Notifications Received",
        "description": "Push notifications the Discord app recorded receiving, with the time, type, title and channel, "
                       "incoming call notices included.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "Recorded In names the store. Push monitor is push_notification_monitor.xml, a list per account ID of "
                 "what arrived, read from pushNotifications: Received is receivedTimestamp (Unix milliseconds), and "
                 "Type, Title, Text, Silent, Channel ID and Message ID are as stored, with a stored null or the "
                 "text null "
                 "shown blank. Silent was False on every record of the tested images. App event log is the "
                 "'Kotlin NotificationClient received Notification.' records of telemetry_ring.db, which hold only a "
                 "time, a type and the two IDs, and no account ID. How many records the app keeps was not "
                 "established. One "
                 "notification can be in both, which gives two rows. Message text was not in the push monitor on the "
                 "tested images: Text held the placeholder <Message> on MESSAGE_CREATE records and a sentence naming "
                 "the caller on CALL_RING records. The app event log also held RELATIONSHIP_ADD, whose meaning was not "
                 "established beyond its name, and CHANNEL_ACK, which is left out: on the tested images "
                 "none of those records named a channel or a message. A row shows the app received the notification, "
                 "not that it was shown or read. Conversation comes from the channel and server records cached in the "
                 "same folder's kv-storage databases, and is the channel ID when none is cached. It is blank when "
                 "the record "
                 "names no channel, as on every row of pixel7a_a14.",
        "paths": ('*/com.discord/shared_prefs/push_notification_monitor.xml',
                  '*/com.discord/databases/telemetry_ring.db*',
                  '*/com.discord/files/kv-storage/@account.*/a*'),
        "output_types": "standard",
        "artifact_icon": "bell",
        "sample_data": {
            "falken_a326u_a13": "Android 13 | com.discord | 2 rows",
            "hc_pixel8pro_a16": "Android 16 | com.discord vc 333012 | 4 rows",
            "hc_pixel8pro_a17": "Android 17 | com.discord | 4 rows",
            "pixel7a_a14": "Android 14 | com.discord vc 239015 | 14 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.discord | 62 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.discord | 62 rows",
            "userb2_a13": "Android 13 | com.discord vc 255014 | 9 rows",
        },
    },
    "discordAppState": {
        "name": "Discord - App Opened, Foreground and Background",
        "description": "Times the Discord app was opened, came to the foreground or went to the background, from the "
                       "app's own event log.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per app_lifecycle record of the telemetry_ring_slots table in telemetry_ring.db. Timestamp is "
                 "the record's timestamp (Unix milliseconds). Event is Foreground or Background from the record's "
                 "state, or the record's message ('App opened'). Opened From is openFrom as stored; it held "
                 "launcher on "
                 "every opened record of the tested images. The table has 10,000 slots, and none "
                 "of the tested images had filled it. The log can start later than the app's first use, so a time with "
                 "no row is not evidence that the app was not used. Its other records (among them "
                 "network_capabilities_changed, http_request, websocket_message_received, ui_lifecycle and "
                 "internal log messages) are not reported here.",
        "paths": ('*/com.discord/databases/telemetry_ring.db*',),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | com.discord | 3 rows",
            "falken_a326u_a13": "Android 13 | com.discord | 23 rows",
            "hc_pixel8pro_a16": "Android 16 | com.discord vc 333012 | 11 rows",
            "hc_pixel8pro_a17": "Android 17 | com.discord | 11 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.discord | 137 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.discord | 137 rows",
        },
    },
    "discordReadStates": {
        "name": "Discord - Last Message Read",
        "description": "For each Discord channel or direct message, the last message marked as read, the newest message "
                       "known and the number of unread mentions, from the app's kv-storage database.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-22",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Messaging",
        "notes": "One row per read_states record of type 0 in kv_cache0 that holds a last read message ID. The field "
                 "meanings come from the unofficial Discord Userdoccers documentation "
                 "(https://github.com/discord-userdoccers/discord-userdoccers/blob/93e0b434587703f57042653e46ba6461bff6f2ff/pages/topics/read-state.mdx#L107-L133): "
                 "type 0 is a channel, last_message_id is the last acknowledged message, and last_viewed is a "
                 "number of "
                 "days since 1 January 2015 UTC. That the app's _ackMessageId, _lastMessageId, _mentionCount and "
                 "lastViewed are the documented last read message, "
                 "the channel's newest message, mention_count and last_viewed was read from their names. On the "
                 "tested images "
                 "the two message IDs were equal and the mention count was 0 on every row. The two message times "
                 "are not read "
                 "times: they are the time held in each ID, which for a message is when it was sent (Discord's ID "
                 "format holds the milliseconds since 1 January 2015, "
                 "https://github.com/discord/discord-api-docs/blob/aaef8ae4c3398fcdabeec0d1dd5a3e69be587ad8/developers/reference.mdx). "
                 "Last Viewed has a date and no time. Read as whole days since 1 January 2015, the stored number "
                 "gives the "
                 "day after the last record in the app's own log on one row of falken_a326u_a13 and on "
                 "samsung_a166u_a16_known_20261116, so one day is taken off. No source was found for that day, so the "
                 "stored number is shown too. The same documentation says sending a message also marks it as "
                 "read. The state belongs to the account, so a message can have been read on another device. "
                 "Records of other types are not reported.",
        "paths": ('*/com.discord/files/kv-storage/@account.*/a*',),
        "output_types": "standard",
        "artifact_icon": "eye",
        "sample_data": {
            "falken_a326u_a13": "Android 13 | com.discord | 2 rows",
            "hc_pixel8pro_a16": "Android 16 | com.discord vc 333012 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | com.discord | 1 row",
            "pixel7a_a14": "Android 14 | com.discord vc 239015 | 2 rows",
            "samsung_a166u_a16_known_20261116": "Android 16 | com.discord | 1 row",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.discord | 1 row",
            "samsungs20_a13": "Android 13 | com.discord vc 310011 | 1 row",
            "userb2_a13": "Android 13 | com.discord vc 255014 | 1 row",
        },
    },
}

import json
import re
import sqlite3
from datetime import datetime, timedelta, timezone

from scripts.artifacts.discordAccounts import folder_key, read_preferences
from scripts.artifacts.discordServers import discord_channel_context, discord_kv_lookup, discord_kv_records
from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files, user_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

_ACCOUNT = re.compile(r'/@account\.(\d+)/')
_NOTIFICATION = 'Kotlin NotificationClient received Notification.'
_DISCORD_EPOCH = datetime(2015, 1, 1, tzinfo=timezone.utc)
_STATES = {'foreground': 'Foreground', 'background': 'Background'}


def _text(value):
    return '' if value is None or value == 'null' else str(value)


def _millis(value):
    try:
        return datetime.fromtimestamp(int(value) / 1000, timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _sent(message_id):
    """When a message was sent, from its ID."""
    try:
        return _DISCORD_EPOCH + timedelta(milliseconds=int(message_id) >> 22)
    except (TypeError, ValueError, OverflowError):
        return ''


def _kv_databases(context):
    return [str(path) for path in unique_files(context, keep_differing_views=True)
            if _ACCOUNT.search(str(path).replace('\\', '/')) and str(path).endswith('a')]


def _events(context, path):
    """Every record of one copy of the app event log that parses, in the order it was written."""
    db = open_sqlite_db_readonly(path)
    if db is None:
        return []
    try:
        rows = db.execute('SELECT payload_json FROM telemetry_ring_slots WHERE payload_json IS NOT NULL '
                          'ORDER BY seq').fetchall()
    except sqlite3.Error as error:
        logfunc(f'Discord: query failed on {context.get_relative_path(path)}: {error}')
        rows = []
    finally:
        db.close()
    events = []
    for (payload,) in rows:
        try:
            event = json.loads(payload)
        except (TypeError, ValueError):
            continue
        if isinstance(event, dict) and isinstance(event.get('data'), dict):
            events.append(event)
    return events


def _pushes(text):
    """The notification records of one account's push monitor entry."""
    try:
        records = json.loads(text)
    except ValueError:
        return []
    records = records.get('pushNotifications') if isinstance(records, dict) else None
    return [record for record in records if isinstance(record, dict)] if isinstance(records, list) else []


@artifact_processor
def discordNotifications(context):
    data_headers = (('Received', 'datetime'), 'Type (as stored)', 'Title', 'Text', 'Conversation', 'Silent',
                    'Channel ID', 'Message ID', 'Account ID', 'Recorded In', 'Android User')
    databases = {}
    for path in _kv_databases(context):
        databases.setdefault(folder_key(context, path), []).append(path)
    lookups = {folder: discord_kv_lookup(paths) for folder, paths in databases.items()}

    def conversation(path, channel):
        return discord_channel_context(channel, *lookups.get(folder_key(context, path), ({}, {})))[0]

    file_rows = []
    for path, user in user_files(context, 'push_notification_monitor.xml', keep_differing_views=True):
        rows = []
        for account, text in read_preferences(path, context.get_relative_path(path)).items():
            for push in _pushes(text):
                channel = _text(push.get('channelId'))
                rows.append((_millis(push.get('receivedTimestamp')), _text(push.get('type')), _text(push.get('title')),
                             _text(push.get('content')), conversation(path, channel), _text(push.get('silent')),
                             channel, _text(push.get('messageId')), account, 'Push monitor', user))
        file_rows.append((path, rows))
    for path, user in user_files(context, 'telemetry_ring.db', keep_differing_views=True):
        rows = []
        for event in _events(context, path):
            data = event['data']
            if event.get('key') == _NOTIFICATION and data.get('type') != 'CHANNEL_ACK':
                channel = _text(data.get('channelId'))
                rows.append((_millis(event.get('timestamp')), _text(data.get('type')), '', '',
                             conversation(path, channel), '', channel, _text(data.get('messageId')), '',
                             'App event log', user))
        file_rows.append((path, rows))
    data_list = union_view_rows(context, file_rows)
    data_list.sort(key=lambda row: str(row[0]))
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def discordAppState(context):
    data_headers = (('Timestamp', 'datetime'), 'Event', 'Opened From', 'Android User')
    file_rows = []
    for path, user in user_files(context, 'telemetry_ring.db', keep_differing_views=True):
        rows = []
        for event in _events(context, path):
            if event.get('key') == 'app_lifecycle':
                data = event['data']
                state = _text(data.get('state')) or _text(data.get('message'))
                rows.append((_millis(event.get('timestamp')), _STATES.get(state, state), _text(data.get('openFrom')),
                             user))
        file_rows.append((path, rows))
    data_list = union_view_rows(context, file_rows)
    data_list.sort(key=lambda row: str(row[0]))
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)


@artifact_processor
def discordReadStates(context):
    data_headers = (('Last Read Message Sent', 'datetime'), ('Newest Message Sent', 'datetime'),
                    ('Last Viewed (UTC date)', 'date'), 'Last Viewed (as stored)', 'Conversation',
                    'Unread Mentions', 'Channel ID',
                    'Last Read Message ID', 'Newest Message ID', 'Account ID', 'Android User')
    file_rows = []
    for path in _kv_databases(context):
        lookup = discord_kv_lookup([path])
        account = _ACCOUNT.search(path.replace('\\', '/')).group(1)
        user = android_user(context.get_relative_path(path))
        rows = []
        for _kind, state in discord_kv_records(path, ('read_states',), 'channelId'):
            read = _text(state.get('_ackMessageId'))
            if state.get('type') != 0 or not read:
                continue
            channel, newest, viewed = _text(state['channelId']), _text(state.get('_lastMessageId')), state.get('lastViewed')
            rows.append((_sent(read), _sent(newest),
                         (_DISCORD_EPOCH + timedelta(days=viewed - 1)).strftime('%Y-%m-%d')
                         if isinstance(viewed, int) and 0 < viewed < 100000 else '', viewed,
                         discord_channel_context(channel, *lookup)[0], state.get('_mentionCount'), channel, read, newest,
                         account, user))
        file_rows.append((path, rows))
    data_list = union_view_rows(context, file_rows)
    return data_headers, data_list, '\n'.join(path for path, _rows in file_rows)
