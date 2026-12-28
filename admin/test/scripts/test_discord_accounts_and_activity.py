"""Discord: accounts, notifications, app state, last message read, and the message cache of the older app.

Every value is invented.
"""
import json
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import discordAccounts, discordActivity, discordApiCache  # pylint: disable=wrong-import-position
from scripts.artifacts import discordOldApp as old  # pylint: disable=wrong-import-position

ID = 400000000000000000
SENT = datetime(2018, 1, 8, 18, 57, 11, 640000, tzinfo=timezone.utc)
OLD, NEW = 'com.discord.models.domain.ModelMessage', 'com.discord.models.message.Message'


def number(value):
    """A Kryo unsigned number of up to nine bytes."""
    out = bytearray()
    while value > 0x7f and len(out) < 8:
        out.append(value & 0x7f | 0x80)
        value >>= 7
    return bytes(out + bytes([value]))


def signed(value):
    return number((value << 1 ^ value >> 63) & (1 << 64) - 1)


def string(value):
    if value.isascii() and 1 < len(value) < 64:
        return value[:-1].encode() + bytes([ord(value[-1]) | 0x80])
    units = value.encode('utf-16-le')
    units = [int.from_bytes(units[i:i + 2], 'little') for i in range(0, len(units), 2)]
    length = len(units) + 1
    head = bytes([0x80 | length]) if length < 64 else bytes([0xc0 | length & 0x3f]) + number(length >> 6)
    return head + b''.join(chr(unit).encode('utf-8', 'surrogatepass') for unit in units)


class Writer:
    """Writes the values the reader's field lists describe, the way Kryo does."""

    def __init__(self):
        self.names = []

    def named(self, name):
        if name in self.names:
            return b'\x01' + number(self.names.index(name))
        self.names.append(name)
        return b'\x01' + number(len(self.names) - 1) + string(name)

    def value(self, kind, value):
        if value is None:
            return b'\x00'
        if isinstance(kind, tuple):
            if kind[0] == 'final':
                return b'\x01' + self.fields(kind[1], value)
            if isinstance(value, list):
                return self.named('java.util.ArrayList') + b'\x01' + number(len(value)) \
                    + b''.join(self.value(kind[1], item) for item in value)
            name, record = value
            return self.named(name) + b'\x01' + self.fields(name, record)
        if kind == old.TEXT:
            return b'\x01' + string(value)
        body = bytes([value]) if kind.startswith('bool') else signed(value)
        return b'\x01' + body if kind.endswith('?') else body

    def fields(self, name, record):
        bare = {old.INT: 0, old.LONG: 0, old.BOOL: False}
        return b''.join(self.value(kind, record.get(field, bare.get(kind) if isinstance(kind, str) else None))
                        for field, kind in old._CLASSES[name])  # pylint: disable=protected-access

    def store(self, name, messages, channel=7):
        out = self.named('java.util.HashMap') + b'\x01' + number(1) + number(9) + signed(channel)
        out += self.named('java.util.ArrayList') + b'\x01' + number(len(messages))
        return out + b''.join(self.named(name) + b'\x01' + self.fields(name, message) for message in messages)


def old_message(text, sender, **more):
    return {'id': ID, 'channelId': 7, 'content': text, 'timestamp': '2018-01-08T18:57:11.640000+00:00',
            'author': ('com.discord.models.domain.ModelUser', {'id': sender, 'username': f'user{sender}'}), **more}


class DiscordTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def file(self, relative, data=None, view='data/data/'):
        path = self.root / f'{view}com.discord' / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if data is not None:
            path.write_bytes(data if isinstance(data, bytes) else data.encode())
        return path

    def settings(self, name, view='data/data/', **values):
        text = ''.join(f'<string name="{key}">{escape(value if isinstance(value, str) else json.dumps(value))}</string>'
                       for key, value in values.items())
        return self.file(f'shared_prefs/{name}.xml', f'<map>{text}</map>', view)

    def database(self, relative, statements, view='data/data/'):
        path = self.file(relative, view=view)
        db = sqlite3.connect(path)
        for statement, values in statements:
            db.execute(statement, values)
        db.commit()
        db.close()
        return path

    def ring(self, *events, view='data/data/'):
        return self.database('databases/telemetry_ring.db', [
            ('CREATE TABLE telemetry_ring_slots(slot_id INTEGER PRIMARY KEY, seq, payload_json)', ()),
            ('INSERT INTO telemetry_ring_slots(seq) VALUES (0)', ()),
            *(('INSERT INTO telemetry_ring_slots(seq, payload_json) VALUES (?, ?)', (seq, json.dumps(event)))
              for seq, event in enumerate(events, 1))], view)

    def storage(self, *records, view='data/data/'):
        return self.database('files/kv-storage/@account.11/a', [
            ('CREATE TABLE kv_cache0(a, b, c, data)', ()),
            *(('INSERT INTO kv_cache0 VALUES (?, NULL, NULL, ?)', (b'\x06' + kind.encode(), b'\x00' + json.dumps(record).encode()))
              for kind, record in records)], view)

    def rows(self, function, *paths):
        context = SimpleNamespace(get_files_found=lambda: [str(path) for path in paths],
                                  get_relative_path=lambda path: str(Path(path).relative_to(self.root)))
        headers, rows, _source = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        self.assertTrue(all(len(row) == len(names) for row in rows))
        return [dict(zip(names, row)) for row in rows]

    def test_accounts_of_both_app_generations(self):
        snapshot = {'data': {'users': [{'id': '11', 'username': 'one', 'globalName': 'One', 'email': 'one@example.com',
                                        'phone': None}, {'id': '99', 'username': 'someone else'}]}}
        current = self.settings('CacheStore', user_id_cache='"11"', email_cache='"login@example.com"',
                                first_run_date_key='1700000000000', **{'UserStore-snapshot': snapshot})
        other = self.settings('com.discord_preferences', 'data/user/10/', LOG_CACHE_KEY_USER_ID='12',
                              LOG_CACHE_KEY_USER_NAME='two', LOG_CACHE_KEY_USER_EMAIL='two@example.com',
                              STORE_AUTHED_TOKEN='secret')
        with mock.patch.object(discordAccounts, 'logfunc') as log:
            rows = self.rows(discordAccounts.discordAccounts, current, other)
        self.assertEqual([(row['User ID'], row['Username'], row['Email'], row['Stored Login'], row['Android User'])
                          for row in rows], [('11', 'one', 'one@example.com', 'login@example.com', '0'),
                                             ('12', 'two', 'two@example.com', '', '10')])
        self.assertNotIn('secret', str(rows) + str(log.call_args_list))

    def test_signed_out_and_damaged_settings_give_no_account(self):
        signed_out = self.settings('CacheStore', MultiAccountStore={'_state': {'users': []}})
        number_setting = self.file('shared_prefs/DiscordNotificationClient.xml',
                                   '<map><long name="CACHE_KEY_CURRENT_USER_ID" value="0" /></map>')
        damaged = self.file('shared_prefs/CacheStore.xml', '<map><string', 'data/user/10/')
        good = self.settings('CacheStore', 'data/user/11/', user_id_cache='13')
        rows = self.rows(discordAccounts.discordAccounts, signed_out, number_setting, damaged, good)
        self.assertEqual([(row['User ID'], row['Android User']) for row in rows], [('13', '11')])

    def test_notifications_from_both_stores_name_the_conversation(self):
        storage = self.storage(('guild_channels', {'id': '7', 'name': 'general', 'guild_id': '5'}),
                               ('guilds', {'id': '5', 'name': 'Server'}))
        monitor = self.settings('push_notification_monitor', **{'11': {'pushNotifications': [
            {'receivedTimestamp': 1700000002000, 'silent': False, 'type': 'MESSAGE_CREATE', 'title': 'one',
             'content': '<Message>', 'channelId': '7', 'messageId': 'null'}]}})
        key = 'Kotlin NotificationClient received Notification.'
        ring = self.ring({'key': key, 'timestamp': 1700000001000, 'data': {'type': 'MESSAGE_CREATE', 'channelId': '7', 'messageId': '8'}},
                         {'key': key, 'timestamp': 1700000001500, 'data': {'type': 'CHANNEL_ACK', 'channelId': 'null', 'messageId': 'null'}},
                         {'key': 'http_request', 'timestamp': 1, 'data': {}})
        rows = self.rows(discordActivity.discordNotifications, storage, monitor, ring)
        self.assertEqual([(row['Recorded In'], row['Conversation'], row['Message ID'], row['Account ID']) for row in rows],
                         [('App event log', 'Server #general', '8', ''), ('Push monitor', 'Server #general', '', '11')])

    def test_app_state_reads_every_user_and_copies_once(self):
        event = {'key': 'app_lifecycle', 'timestamp': 1700000001000, 'data': {'state': 'foreground', 'message': None}}
        opened = {'key': 'app_lifecycle', 'timestamp': 1700000000000, 'data': {'message': 'App opened', 'openFrom': 'launcher'}}
        paths = [self.ring(event), self.ring(event, opened, view='data/user/0/'), self.ring(event, view='data/user/10/')]
        rows = self.rows(discordActivity.discordAppState, *paths)
        self.assertEqual([(row['Event'], row['Opened From'], row['Android User']) for row in rows],
                         [('App opened', 'launcher', '0'), ('Foreground', '', '0'), ('Foreground', '', '10')])

    def test_read_states_keep_channels_with_a_last_read_message(self):
        state = {'channelId': '7', 'type': 0, '_ackMessageId': str(ID), '_lastMessageId': str(ID), '_mentionCount': 2, 'lastViewed': 1}
        storage = self.storage(('read_states', state), ('read_states', {**state, 'type': 2}),
                               ('read_states', {**state, '_ackMessageId': None}))
        rows = self.rows(discordActivity.discordReadStates, storage)
        self.assertEqual([(row['Last Read Message Sent'], row['Last Viewed (UTC date)'], row['Unread Mentions'], row['Account ID'])
                          for row in rows], [(SENT, '2015-01-01', 2, '11')])

    def test_an_account_named_only_in_the_settings_gives_a_direction(self):
        settings = self.settings('CacheStore', user_id_cache='11')
        name = 'cache/http-cache/' + 'a' * 32
        url = 'https://discord.com/api/v9/channels/7/messages?limit=25'
        entry = self.file(f'{name}.0', f'{url}\nGET\n0\nHTTP/1.1 200\n0\n').resolve()
        body = self.file(f'{name}.1', json.dumps([
            {'id': str(ID + place), 'channel_id': '7', 'author': {'id': sender, 'username': sender},
             'content': 'x', 'timestamp': '2018-01-08T18:57:11+00:00'} for place, sender in enumerate(('11', '12'))])).resolve()
        self.root = self.root.resolve()
        rows = self.rows(discordApiCache.discordCacheMessages, settings.resolve(), entry, body)
        self.assertEqual([(row['Direction'], row['Android User']) for row in rows], [('Outgoing', '0'), ('Incoming', '0')])

    def test_the_first_layout_of_the_old_app(self):
        attachment = ('com.discord.models.domain.ModelMessageAttachment',
                      {'filename': 'p.png', 'proxyUrl': 'https://media.example/p.png', 'url': 'https://cdn.example/p.png',
                       'width': 400, 'height': 200, 'id': '1'})
        embed = ('com.discord.models.domain.ModelMessageEmbed', {'title': 'link', 'url': 'https://example.com'})
        store = self.file('files/STORE_MESSAGES_CACHE_V24', Writer().store(OLD, [
            old_message('h\u00e9llo \U0001f600', 11, attachments=[attachment], embeds=[embed]), old_message('x' * 200, 12)]))
        settings = self.settings('com.discord_preferences', LOG_CACHE_KEY_USER_ID='11')
        # base64url of the SHA-1 of https://media.example/p.png?width=200&height=100&format=webp
        picture = self.file('cache/app_images_cache_small/v2/1/' + self.picture_name + '.cnt', b'RIFF\0\0\0\0WEBP')
        with mock.patch.object(old, 'check_in_media', side_effect=lambda path, *_a, **_k: Path(path).name):
            rows = self.rows(old.discordOldAppMessages, store, settings, picture)
        self.assertEqual([(row['Timestamp'], row['Direction'], row['Content'], row['Attachment']) for row in rows], [
            (SENT, 'Outgoing', 'h\u00e9llo \U0001f600', self.picture_name + '.cnt'), (SENT, 'Incoming', 'x' * 200, '')])

    picture_name = 'LuDG9vRbue42WDFS9oRupb_iVrA'

    def test_the_second_layout_of_the_old_app_and_repeated_messages(self):
        when = {'dateTimeMillis': 1515437831640}
        message = {'id': ID, 'channelId': 7, 'content': 'hi', 'timestamp': when, 'author': {'id': 12, 'username': 'two'}, 'type': 3,
                   'call': {'endedTimestamp': when, 'participants': [11, 12]}}
        data = Writer().store(NEW, [message])
        paths = [self.file(f'files/STORE_MESSAGES_CACHE_V{version}', data) for version in (35, 36)]
        paths.append(self.file('files/STORE_MESSAGES_CACHE_V36', data, 'data/user/10/'))
        rows = self.rows(old.discordOldAppMessages, *paths)
        self.assertEqual([(row['Call Ended'], row['Call Participants'], row['Direction'], row['Android User']) for row in rows],
                         [(SENT, '11; 12', '', '0'), (SENT, '11; 12', '', '10')])

    def test_what_cannot_be_read_stops_that_file_and_is_logged(self):
        good = Writer().store(OLD, [old_message('first', 11), old_message('second', 11)])
        for name, data, count in (('cut', good[:-9], 1), ('left over', good + b'\0', 2), ('empty', b'', 0),
                                  ('text', b'SQLite format 3\0', 0)):
            with self.subTest(name):
                messages, problem = old.read_messages(data)
                self.assertEqual(len(messages), count)
                self.assertIn(f'of {len(data)})', problem)
        self.assertEqual(old.read_messages(good)[1], '')


if __name__ == '__main__':
    unittest.main()
