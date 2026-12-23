"""Skype and Teams pushes read through a real LevelDB log: messages, calls, shared locations,
group changes and payloads cut short. All values here are made up."""
import json
from pathlib import Path
import shutil
import struct
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from scripts.artifacts import FCMQueuedMessagesSkype as skype
from admin.test.scripts.test_history_doclist_all_sources import Context as BaseContext


class Context(BaseContext):
    def get_relative_path(self, path):
        if not isinstance(path, str):
            raise TypeError('The framework source-path API requires a string')
        return super().get_relative_path(path)


def varint(value):
    data = bytearray()
    while value > 127:
        data.append((value & 127) | 128)
        value >>= 7
    data.append(value)
    return bytes(data)


def field(number, value):
    return varint(number << 3 | 2) + varint(len(value)) + value


def checksum(data):
    crc = 0xffffffff
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0x82f63b78 if crc & 1 else 0)
    crc ^= 0xffffffff
    return (((crc >> 15) | (crc << 17)) + 0xa282ead8) & 0xffffffff


def create_fcm_fixture(root):
    root = Path(root)
    files = []
    for user in [0, 10]:
        path = root/f'data/user/{user}/com.google.android.gms/app_fcm_queued_messages.ldb/fcm_queued_messages.ldb/000001.log'
        path.parent.mkdir(parents=True, exist_ok=True)
        kv = {'eventType': '308', 'payload': 'not JSON: <raw> "é", =: \\n', 'empty': ''}
        records = [('com.skype.raider', kv), ('com.skype.raider', kv),
                   ('com.skype.raider', {'eventType': '115'}),
                   ('com.microsoft.teams', {'eventType': '801', 'user': f'user{user}'}),
                   ('com.microsoft.teams', {'eventType': '803', 'raw': '{broken'}),
                   ('com.microsoft.teams', {'eventType': '200', 'conversationId': '19:chat',
                    'recipientId': 'receiver', 'rawPayload': json.dumps({'from': 'sender',
                    'content': 'existing message', 'originalarrivaltime': '1700000000000'})}),
                   ('com.skype.raider', {'eventType': '107', 'convoId': 'chat',
                    'callId': 'call', 'callerId': 'sender'}),
                   ('com.skype.raider', {'eventType': '110', 'callId': 'call', 'reason': 'Declined'}),
                   ('com.skype.raider', {'eventType': '404', 'title': 'notice', 'msg': 'text'}),
                   ('com.skype.raider', {'eventType': '405'}),
                   ('unrelated.package', {'eventType': '308'})]
        batch = struct.pack('<QI', 1, len(records))
        for index, (package, values) in enumerate(records):
            # Mirror the iterator's observed eight-byte key suffix convention.
            key_index = 0 if index == 1 else index
            key = f'fixture:1700000000000000%{key_index}'.encode() + b'\0'*8
            payload = field(5, package.encode())
            for name, value in values.items():
                payload += field(7, field(1, name.encode()) + field(2, value.encode()))
            value = field(2, payload)
            batch += b'\x01' + varint(len(key)) + key + varint(len(value)) + value
        path.write_bytes(struct.pack('<IHB', checksum(b'\x01'+batch), len(batch), 1)+batch)
        files.append(path)
    alias = root/'data/data/com.google.android.gms/app_fcm_queued_messages.ldb/fcm_queued_messages.ldb/000001.log'
    alias.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(files[0], alias)
    files.append(alias)
    return files


LOCATION = ('<location isUserLocation="1" latitude="10500000" longitude="-20250000" timeStamp="1700000000000" '
            'address="1 Main St"><a href="https://maps.example/">1 Main St</a></location>')
CARD = ('[{"content":{"body":[{"selectAction":{"url":"https://maps.example/?rtp=adr.~pos.10.5_-20.25_1%20Main"}},'
        '{"text":"My current location","type":"TextBlock"},{"text":"1 Main St","type":"TextBlock"}]}}]')


def push(raw):
    return SimpleNamespace(key='key', user='0', timestamp=None, package='com.microsoft.teams', key_values={
        'eventType': '200', 'conversationId': '19:chat', 'rawPayload': raw})


class TestFcmSkypeAndTeams(unittest.TestCase):
    def message(self, raw):
        with patch.object(skype, 'fcm_records', return_value=([push(raw)], 'store')):
            headers, rows, _source = skype.get_fcm_skype.__wrapped__(None)
        return dict(zip([h[0] if isinstance(h, tuple) else h for h in headers], rows[0]))

    def test_every_user_once_through_the_store(self):
        with tempfile.TemporaryDirectory() as directory:
            files = create_fcm_fixture(directory)
            headers, rows, sources = skype.get_fcm_skype.__wrapped__(Context(directory, files))
            self.assertEqual([row[-1] for row in rows].count('10'), 3)
            self.assertEqual(len(rows), 6)
            self.assertEqual(len(sources.splitlines()), 2)
            notice = next(row for row in rows if row[headers.index('Content')] == 'Call notice')
            self.assertEqual((notice[headers.index('Conversation ID')], notice[headers.index('Sender')]),
                             ('chat', 'sender'))
            self.assertEqual(len(skype.get_fcm_skype_notifications.__wrapped__(Context(directory, files))[1]), 2)

    def test_a_shared_location_in_skype(self):
        row = self.message(json.dumps({'content': LOCATION, 'originalarrivaltime': '2023-11-14T22:13:20.7110000Z'}))
        self.assertEqual((row['Content'], row['Latitude'], row['Longitude']),
                         ('Shared location: 1 Main St', 10.5, -20.25))
        self.assertEqual(row['Original Timestamp'].isoformat(), '2023-11-14T22:13:20.711000+00:00')

    def test_a_shared_location_in_teams_is_in_the_card(self):
        row = self.message(json.dumps({'content': '<div><span></span></div>', 'properties': {'cards': CARD}}))
        self.assertEqual((row['Content'], row['Latitude'], row['Longitude']),
                         ('Shared location: My current location, 1 Main St', 10.5, -20.25))

    def test_card_text_with_other_spacing_and_escapes(self):
        card = json.dumps(json.loads(CARD.replace('1 Main St', '1 Caf\u00e9 "St"'.replace('"', '\\"'))))
        raw = json.dumps({'content': '', 'properties': {'cards': card + ' '}, 'to': 'someone'})
        for text in (raw, raw[:raw.index(' "}')]):
            self.assertEqual(self.message(text)['Content'], 'Shared location: My current location, 1 Caf\u00e9 "St"')

    def test_a_time_in_another_form_is_kept_as_stored(self):
        row = self.message(json.dumps({'content': 'text', 'originalarrivaltime': '1700000000000'}))
        self.assertEqual((row['Original Timestamp'], row['Metadata']), ('', 'Original Timestamp (as stored): 1700000000000'))

    def test_a_payload_cut_short_keeps_what_comes_before_the_cut(self):
        raw = json.dumps({'content': '<div></div>', 'imdisplayname': 'Name', 'from': 'x/contacts/8:id',
                          'properties': {'cards': CARD + ' '}, 'to': 'someone'})
        cut = self.message(raw[:raw.index(' "}')])
        self.assertEqual((cut['Sender'], cut['Latitude']), ('Name\n8:id', 10.5))
        self.assertIn('1 Main St', cut['Content'])
        self.assertIn('cut short', cut['Metadata'])
        after = self.message(raw[:-3])
        self.assertEqual(after['Latitude'], 10.5)

    def test_every_cut_is_named(self):
        raw = json.dumps({'content': 'text', 'id': 12345})
        for end in (', ', '"id', '"id": '):
            with self.subTest(end=end):
                row = self.message(raw[:raw.index(end) + len(end)])
                self.assertEqual(row['Content'], 'text')
                self.assertIn('cut short', row['Metadata'])
        self.assertIn('cut short', self.message(raw[:-3])['Metadata'])
        self.assertNotIn('cut short', self.message(raw)['Metadata'])

    def test_group_changes_and_html_read_as_text(self):
        row = self.message(json.dumps({'content': '<topicupdate><eventtime>1700000000000</eventtime>'
                                                  '<initiator>8:id</initiator><value>New</value></topicupdate>'}))
        self.assertEqual(row['Content'], 'Group topic: New\nInitiator: 8:id\nEvent Time: 2023-11-14 22:13:20.000 UTC')
        self.assertEqual(self.message(json.dumps({'content': '<div>a &amp; b</div>'}))['Content'], 'a & b')
        self.assertEqual(self.message(json.dumps({'content': 'plain'}))['Content'], 'plain')


if __name__ == '__main__':
    unittest.main()
