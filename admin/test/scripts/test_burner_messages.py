"""Burner messages: both stores, both record layouts, two Android users and cached pictures."""
import hashlib
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import burner, burnerContacts, burnerMessages, burnerUser

URL = 'https://media.example/picture.jpg'
PACKAGE = 'com.adhoclabs.burner'


def context(root):
    files = [str(path) for path in sorted(Path(root).rglob('*')) if path.is_file()]
    return SimpleNamespace(get_files_found=lambda: files,
                           get_relative_path=lambda path: Path(path).relative_to(root).as_posix())


def run(function, root):
    with mock.patch.object(burner, 'check_in_media', lambda path, name: f'media {path}'):
        headers, rows, source = function.__wrapped__(context(root))
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row, strict=True)) for row in rows], source


def make(folder, name, statements):
    path = folder / 'databases' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    for sql, values in statements:
        db.execute(sql, values)
    db.commit()
    db.close()


def entity(table, *records):
    return [(f'CREATE TABLE {table} (value TEXT)', ())] + [
        (f'INSERT INTO {table} VALUES (?)', (json.dumps(record),)) for record in records]


def new_store(folder, burner_number, text):
    make(folder, f'{PACKAGE}.messages.db', [
        ('CREATE TABLE DbMessage (id, burnerId, contactId, dateCreated, direction, type, state, isRead, '
         'mediaUrl, text)', ()),
        ('CREATE TABLE DbVoicemail (id, audioUrl, duration, transcription)', ()),
        ('INSERT INTO DbMessage VALUES (?,?,?,?,?,?,?,?,?,?)',
         ('both', 'b', '+15550100', 1000, 'Inbound', 'Text', None, 0, URL, text)),
        ('INSERT INTO DbMessage VALUES (?,?,?,?,?,?,?,?,?,?)',
         ('voice', 'b', '+15550100', 2000, 'Inbound', 'Voice', 'Voicemail', 1, None, None)),
        ('INSERT INTO DbVoicemail VALUES (?,?,?,?)', ('voice', 'https://media.example/v.mp3', 7, 'call me')),
    ])
    make(folder, 'burnerDatabase.db',
         entity('BurnerEntity', {'id': 'b', 'phoneNumber': burner_number,
                                 'settings': {'name': 'n', 'autoReplyMessage': {'active': True, 'text': 'away'}}})
         + entity('ContactEntity', {'id': 'c', 'phoneNumber': '+15550100', 'name': 'Pat', 'blocked': True})
         + entity('MessageEntity',
                  {'id': 'both', 'burnerId': 'b', 'conversation': {'conversationId': '+15550100'},
                   'dateCreated': 1000, 'direction': 'Outbound', 'state': 'Delivered', 'text': text,
                   'groupMessageFrom': '+15550133'},
                  {'id': 'old', 'burnerId': 'b', 'contactPhoneNumber': '+15550199', 'dateCreated': 3000,
                   'direction': 2, 'message': 'older layout', 'read': False})
         + [('INSERT INTO MessageEntity VALUES (?)', ('not json',))])


class BurnerMessagesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_two_users_two_stores(self):
        first = self.root / 'data/data' / PACKAGE
        second = self.root / 'data/user/10' / PACKAGE
        new_store(first, '+15550111', 'one')
        new_store(self.root / 'data/user/0' / PACKAGE, '+15550111', 'one')
        new_store(second, '+15550122', 'two')
        cache = second / 'cache/image_manager_disk_cache'
        cache.mkdir(parents=True)
        (cache / (hashlib.sha256(URL.encode()).hexdigest() + '.0')).write_bytes(b'x')
        rows, source = run(burnerMessages.get_burnerMessages, self.root)
        self.assertEqual(len(rows), 6)
        by_number = {(row['Burner Number'], row['Message Text']): row for row in rows}
        self.assertEqual(by_number['+15550111', 'one']['Attachment'], '')
        self.assertIn('/user/10/', by_number['+15550122', 'two']['Attachment'])
        self.assertEqual(by_number['+15550122', 'two']['Direction'], 'Incoming')
        self.assertEqual(by_number['+15550122', 'two']['Contact Name'], 'Pat')
        self.assertEqual(by_number['+15550122', 'two']['State'], 'Delivered')
        self.assertEqual(by_number['+15550122', 'two']['Group Sender'], '+15550133')
        older = by_number['+15550111', 'older layout']
        self.assertEqual((older['Direction'], older['Contact'], older['Read Status']),
                         ('Outgoing', '+15550199', 'False'))
        voice = by_number['+15550111', '']
        self.assertEqual((voice['Voicemail Transcription'], voice['Voicemail Duration (seconds)']),
                         ('call me', 7))
        self.assertEqual(len(source.split('\n')), 5)
        contacts, _ = run(burnerContacts.get_burnerContacts, self.root)
        self.assertEqual([(row['Contact Name'], row['Blocked']) for row in contacts], [('Pat', 'True')] * 2)
        numbers, _ = run(burnerUser.get_burnerUser, self.root)
        self.assertEqual([row['Auto Reply Message'] for row in numbers], ['away', 'away'])

    def test_one_user_with_files_under_two_storage_views(self):
        new_store(self.root / 'data/data' / PACKAGE, '+15550111', 'one')
        other = self.root / 'data/user/0' / PACKAGE
        (other / 'databases').mkdir(parents=True)
        (self.root / 'data/data' / PACKAGE / 'databases/burnerDatabase.db').rename(other / 'databases/burnerDatabase.db')
        cache = other / 'cache/image_manager_disk_cache'
        cache.mkdir(parents=True)
        (cache / (hashlib.sha256(URL.encode()).hexdigest() + '.0')).write_bytes(b'x')
        rows, _ = run(burnerMessages.get_burnerMessages, self.root)
        self.assertEqual(sorted(row['Message Text'] for row in rows), ['', 'older layout', 'one'])
        self.assertEqual({row['Burner Number'] for row in rows}, {'+15550111'})
        self.assertTrue([row for row in rows if row['Message Text'] == 'one'][0]['Attachment'])

    def test_older_store_keeps_a_message_without_a_contact(self):
        make(self.root / 'data/data' / PACKAGE, 'burners.db', [
            ('CREATE TABLE messages (date_created, direction, contact_phone_number, message, message_type, '
             'state, send_status, asset_url, voice_url, duration, burner_id)', ()),
            ('CREATE TABLE contacts (name, phone_number)', ()),
            ('CREATE TABLE burners (burner_id, phone_number_id)', ()),
            ('INSERT INTO burners VALUES (?,?)', ('b', '+15550111')),
            ('INSERT INTO messages VALUES (?,?,?,?,?,?,?,?,?,?,?)',
             (1000, 2, '+15550100', 'text', 2, 0, 1, None, None, 0, 'b')),
            ('INSERT INTO messages VALUES (?,?,?,?,?,?,?,?,?,?,?)',
             (2000, 1, '+15550100', '', 1, 4, 0, None, None, 0, 'b')),
        ])
        rows, _ = run(burner.get_burner_communications, self.root)
        self.assertEqual([(row['Communication Direction'], row['State'], row['Burner Number']) for row in rows],
                         [('Outgoing', '0, Send Failed', '+15550111'),
                          ('Incoming', 'Missed Call', '+15550111')])

    def test_account_from_both_settings_files(self):
        saved = json.dumps({'dateCreated': 1000, 'phoneNumber': '+15550177', 'id': 'u', 'totalNumberBurners': 2})
        prefs = self.root / 'data/data' / PACKAGE / 'shared_prefs/GeneralPreferences.xml'
        prefs.parent.mkdir(parents=True)
        prefs.write_text('<map><string name="Authentication">t</string><string name="User">'
                         + saved.replace('"', '&quot;') + '</string></map>', encoding='utf-8')

        def field(number, data):
            return bytes([number << 3 | 2, len(data)]) + data
        text = saved.encode()
        store = self.root / 'data/user/10' / PACKAGE / 'files/datastore/data_store.preferences_pb'
        store.parent.mkdir(parents=True)
        value = field(5, text)
        store.write_bytes(field(1, field(1, b'User') + field(2, value)))
        whole = store.read_bytes()
        for user, damaged_bytes in enumerate((whole[:-5], whole[:9], b'\x15\x00', b'\x0a\x20\x0a\x04User\x12')):
            damaged = self.root / f'data/user/{user}1' / PACKAGE / 'files/datastore/data_store.preferences_pb'
            damaged.parent.mkdir(parents=True)
            damaged.write_bytes(damaged_bytes)
        rows, source = run(burnerUser.get_burnerAccount, self.root)
        self.assertEqual([row['Account Phone Number'] for row in rows], ['+15550177'] * 2)
        self.assertEqual(len(source.split('\n')), 2)


if __name__ == '__main__':
    unittest.main()
