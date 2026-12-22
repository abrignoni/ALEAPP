"""Clipboard Data reads Samsung's serialized clips, and Contacts names the account of every record.

The clips are Java serialization streams built here. Every value is invented.
"""
import sqlite3
import struct
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import clipBoard, contacts  # pylint: disable=wrong-import-position

PHONE, EMAIL = 'vnd.android.cursor.item/phone_v2', 'vnd.android.cursor.item/email_v2'


def utf(text):
    return struct.pack('>H', len(text.encode())) + text.encode()


def clip(kind, uid, time, **texts):
    """A serialized object with an int, a long and String fields."""
    fields = b'I' + utf('mCallerUid') + b'J' + utf('mTimestamp')
    values = struct.pack('>iq', uid, time)
    for name, text in texts.items():
        fields += b'L' + utf(name) + b't' + utf('Ljava/lang/String;')
        values += b't' + utf(text)
    name = 'com.samsung.android.content.clipboard.data.Sem' + kind + 'ClipData'
    return (b'\xac\xed\x00\x05sr' + utf(name) + struct.pack('>qBH', 1, 2, 2 + len(texts)) + fields + b'xp' + values)


class Base(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.files = []

    def tearDown(self):
        self.temp.cleanup()

    def add(self, relative, data=b''):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.files.append(path)
        return path

    def run_artifact(self, function):
        context = SimpleNamespace(get_files_found=lambda: [str(path) for path in self.files],
                                  get_relative_path=lambda path: str(Path(path).relative_to(self.root)))
        headers, rows, _source = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]


class ClipboardTest(Base):
    def rows(self):
        with mock.patch.object(clipBoard, 'check_in_media', side_effect=lambda path, name: 'media:' + name):
            return self.run_artifact(clipBoard.clipboard)

    def test_one_row_per_clip(self):
        self.add('data/system/packages.list', b'com.example.notes 10200 0 /data\nandroid 1000 0\ncom.example.sys 1000 0\n')
        self.add('data/semclipboard/1/clip', clip('Text', 10200, 1767225600000, mValue='copied words'))
        folder = 'data/semclipboard/150/2/'
        self.add(folder + 'clip', clip('Image', 15001000, 1767225601000, mImagePath='/data/semclipboard/150/2/a.jpg'))
        self.add(folder + 'a.jpg')
        self.add(folder + 'a.jpg_thum.jpg')
        self.add('data/semclipboard/clips.info')
        text, picture = self.rows()
        self.assertEqual(text, {
            'Clip Time': datetime(2026, 1, 1, tzinfo=timezone.utc), 'Kind': 'Text', 'Text': 'copied words',
            'Picture': '', 'Picture File Name': '', 'Caller App': 'com.example.notes', 'Caller UID': 10200,
            'HTML (as stored)': '', 'Android User': '0', 'Clipboard Folder': 'semclipboard'})
        self.assertEqual((picture['Kind'], picture['Picture'], picture['Caller App'], picture['Android User']),
                         ('Image', 'media:a.jpg', '', '150'))

    def test_a_picture_without_a_readable_clip_keeps_a_row(self):
        self.add('data/clipboard/3/clip', clip('Text', 1, 1, mValue='x')[:40])
        self.add('data/clipboard/3/b.png')
        rows = self.rows()
        self.assertEqual([(row['Picture'], row['Clip Time']) for row in rows], [('media:b.png', '')])

    def test_two_captures_of_a_keyboard_clip(self):
        store = '/com.samsung.android.honeyboard/clipboard/remote_send/5/'
        picture = clip('Image', 10200, 1767225600000, mImagePath='/x/a.jpg')
        for view, clips in (('data/data', picture), ('data/user/0', picture), ('data_mirror/data_ce/null/0', clip('Text', 1, 1, mValue='later'))):
            self.add(view + store + 'clip', clips)
            self.add(view + store + 'a.jpg', b'same')
        self.assertEqual([(row['Kind'], row['Text'], row['Picture']) for row in self.rows()],
                         [('Image', '', 'media:a.jpg'), ('Text', 'later', '')])

    def test_each_capture_shows_its_own_picture(self):
        store = '/com.samsung.android.honeyboard/clipboard/remote_send/5/'
        for number, view in enumerate(('data/data', 'data/user/0')):
            self.add(view + store + 'clip', clip('Image', 10200, 1767225600000 + number, mImagePath='/x/a.jpg'))
            self.add(view + store + 'a.jpg', bytes([number]))
        with mock.patch.object(clipBoard, 'check_in_media', side_effect=lambda path, name: Path(path).read_bytes()):
            rows = self.run_artifact(clipBoard.clipboard)
        self.assertEqual([row['Picture'] for row in rows], [b'\x00', b'\x01'])

    def test_an_image_of_the_data_partition_itself(self):
        for folder in ('semclipboard/1/', 'p1_lba0/semclipboard/2/', 'dump/userdata/semclipboard/3/'):
            self.add(folder + 'clip', clip('Text', 10200, 1767225600000, mValue=folder))
        self.assertEqual([row['Clipboard Folder'] for row in self.rows()], ['semclipboard'] * 3)

    def test_a_clipboard_folder_of_another_app_is_left_out(self):
        self.add('data/data/com.example/files/clipboard/4/clip', clip('Text', 1, 1, mValue='x'))
        self.assertEqual(self.rows(), [])


class ContactsTest(Base):
    def database(self, relative, accounts=True):
        path = self.add(relative)
        path.unlink()
        con = sqlite3.connect(path)
        account = 'account_id' if accounts else 'account_type, account_name'
        con.execute('CREATE TABLE contacts (_id INTEGER, name_raw_contact_id, contact_last_updated_timestamp)'
                    if accounts else 'CREATE TABLE contacts (_id INTEGER)')
        con.execute(f'CREATE TABLE raw_contacts (_id INTEGER, contact_id, display_name, {account})')
        con.execute('CREATE TABLE data (_id INTEGER, raw_contact_id, mimetype_id, data1)')
        con.execute('CREATE TABLE mimetypes (_id INTEGER, mimetype)')
        con.executemany('INSERT INTO mimetypes VALUES (?, ?)', [(1, PHONE), (2, EMAIL), (3, 'other')])
        if accounts:
            con.execute('CREATE TABLE accounts (_id INTEGER, account_type, account_name)')
            con.execute("INSERT INTO accounts VALUES (1, 'com.example.chat', 'me')")
            con.execute('INSERT INTO contacts VALUES (1, 1, 1767225600000)')
            con.executemany('INSERT INTO raw_contacts VALUES (?, 1, ?, ?)', [(1, 'Name', None), (2, 'Handle', 1)])
            con.execute("INSERT INTO raw_contacts VALUES (3, NULL, 'Unjoined', 1)")
        else:
            con.execute('INSERT INTO contacts VALUES (1)')
            con.execute("INSERT INTO raw_contacts VALUES (1, 1, 'Name', 'sim', 'SIM')")
        con.executemany('INSERT INTO data VALUES (?, ?, ?, ?)', [(1, 1, 1, '555'), (2, 1, 2, 'a@b.c'), (3, 2, 3, 'x'), (4, 2, 1, None)])
        con.commit()
        con.close()

    def test_every_record_has_its_account_and_a_record_without_a_number_is_kept(self):
        self.database('data/user/10/com.android.providers.contacts/databases/contacts2.db')
        rows = self.run_artifact(contacts.contacts)
        self.assertEqual([(row['Display Name'], row['Phone Number'], row['Email Address'],
                           row['Account Type (as stored)'], row['Account Name (as stored)']) for row in rows], [
            ('Name', '555', '', '', ''), ('Name', '', 'a@b.c', '', ''), ('Name', '', '', 'com.example.chat', 'me'), ('Unjoined', '', '', 'com.example.chat', 'me')])
        self.assertEqual({row['Contact Last Updated'] for row in rows}, {datetime(2026, 1, 1, tzinfo=timezone.utc), ''})
        self.assertEqual({row['Android User'] for row in rows}, {'10'})

    def test_two_captures_give_the_rows_they_share_once(self):
        relative = '/com.android.providers.contacts/databases/contacts2.db'
        self.database('data/data' + relative)
        self.database('data/user/0' + relative)
        con = sqlite3.connect(self.files[-1])
        con.execute("UPDATE data SET data1 = '777' WHERE _id = 1")
        con.commit()
        con.close()
        rows = self.run_artifact(contacts.contacts)
        self.assertEqual(sorted(row['Phone Number'] for row in rows if row['Phone Number']), ['555', '777'])
        self.assertEqual(len(rows), 5)

    def test_a_database_with_the_account_on_the_record(self):
        self.database('data/data/com.android.providers.contacts/databases/contacts.db', accounts=False)
        rows = self.run_artifact(contacts.contacts)
        self.assertEqual([(row['Display Name'], row['Account Type (as stored)'], row['Contact Last Updated'])
                          for row in rows], [('Name', 'sim', '')] * 2)


if __name__ == '__main__':
    unittest.main()
