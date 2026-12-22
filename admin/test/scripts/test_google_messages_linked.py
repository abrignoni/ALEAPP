"""Message status, linked-device IDs, scheduled sends and paired devices in Google Messages."""

import datetime
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts.googleMessages import (  # pylint: disable=wrong-import-position
    get_googleMessages, googleMessagesPairedDevices, googleMessagesScheduled)

BASE = 1767312000000
SCHEDULED = ('_id INTEGER PRIMARY KEY, message_id INTEGER, conversation_id INTEGER, scheduled_time INTEGER, '
             'status INTEGER, creation_time INTEGER')
DESKTOP = ('_id INTEGER PRIMARY KEY, desktop_id TEXT, last_connection_time INT, last_wakeup_time INT, client_info BLOB, '
           'operating_system TEXT, operating_system_version TEXT, browser_type INT, encryption_key BLOB, hmac_key BLOB, '
           'is_active INT, is_persistent INT, desktop_type INT')


def utc(milliseconds):
    return datetime.datetime.fromtimestamp(milliseconds / 1000, datetime.timezone.utc)


def rows_by_header(result):
    headers, rows, _ = result
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    for row in rows:
        assert len(row) == len(names)
    return [dict(zip(names, row)) for row in rows]


class GoogleMessagesLinkedTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def make(self, script='', user='data/data', message_columns='message_status INTEGER, web_id TEXT', messages=()):
        path = self.root / user / 'com.google.android.apps.messaging/databases/bugle_db'
        path.parent.mkdir(parents=True)
        con = sqlite3.connect(path)
        con.executescript(f'''
            CREATE TABLE conversations (_id INTEGER PRIMARY KEY, name TEXT);
            CREATE TABLE participants (_id INTEGER PRIMARY KEY, display_destination TEXT, sub_id INTEGER);
            CREATE TABLE messages (_id INTEGER PRIMARY KEY, sender_id INTEGER, {message_columns});
            CREATE TABLE parts (_id INTEGER PRIMARY KEY, message_id INTEGER, conversation_id INTEGER,
                timestamp INTEGER, content_type TEXT, text TEXT);
            INSERT INTO conversations VALUES (1, 'Conversation');
            INSERT INTO participants VALUES (1, NULL, 1);
            {script}''')
        for message in messages:
            con.execute(f'INSERT INTO messages VALUES ({",".join("?" * len(message))})', message)
            con.execute('INSERT INTO parts (message_id, conversation_id, timestamp, content_type, text) '
                        "VALUES (?, 1, ?, 'text/plain', ?)", (message[0], BASE + message[0], f'Synthetic {message[0]}'))
        con.commit()
        con.close()
        return path

    def run_artifact(self, artifact, *paths):
        context = SimpleNamespace(get_files_found=lambda: list(map(str, paths)),
                                  get_relative_path=lambda p: str(pathlib.Path(p).relative_to(self.root)))
        return artifact.__wrapped__(context)

    def test_status_and_linked_id_land_under_their_headers(self):
        path = self.make(messages=[(1, 1, 1, ''), (2, 1, 16, ''), (3, 1, 245, 'linked-3'), (4, 1, None, None)])
        rows = rows_by_header(self.run_artifact(get_googleMessages, path))
        self.assertEqual([r['Message Status'] for r in rows],
                         ['Outgoing Complete (1)', 'Outgoing Scheduled (16)', '245', ''])
        self.assertEqual([r['Web ID'] for r in rows], ['', '', 'linked-3', None])
        self.assertEqual([r['Conversation ID'] for r in rows], [1] * 4)
        self.assertEqual([r['Direction'] for r in rows], ['Outgoing'] * 4)

    def test_store_without_the_message_columns_keeps_its_rows(self):
        path = self.make(message_columns='read INTEGER', messages=[(1, 1, 1)])
        rows = rows_by_header(self.run_artifact(get_googleMessages, path))
        self.assertEqual([(r['Message'], r['Message Status'], r['Web ID']) for r in rows],
                         [('Synthetic 1', '', None)])

    def test_scheduled_message_with_several_parts_is_one_row(self):
        path = self.make(f'''
            CREATE TABLE scheduled_send ({SCHEDULED});
            INSERT INTO scheduled_send VALUES (1, 2, 1, {BASE + 60000}, 0, {BASE});
            INSERT INTO scheduled_send VALUES (2, 9, 8, {BASE + 90000}, 7, 0);
            INSERT INTO parts (message_id, content_type, text) VALUES (2, 'image/jpeg', NULL);''',
                         messages=[(1, 1, 1, ''), (2, 1, 16, '')])
        rows = rows_by_header(self.run_artifact(googleMessagesScheduled, path))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], {
            'Scheduled Time': utc(BASE + 60000), 'Created': utc(BASE), 'Status': 'Scheduled (0)',
            'Conversation Name': 'Conversation', 'Message': 'Synthetic 2', 'Message Type': 'image/jpeg, text/plain',
            'Message ID': 2, 'Conversation ID': 1, 'Android User': '0'})
        self.assertEqual((rows[1]['Created'], rows[1]['Status'], rows[1]['Message']), ('', '7', None))

    def test_paired_devices_leave_out_keys_and_blank_zero_times(self):
        insert = ("INSERT INTO desktop VALUES (1, 'device-1', {time}, -1, 'client \u00e9', 'Windows', '11', 2, "
                  "x'AABB', x'CCDD', 1, 1, 0);")
        first = self.make(f'CREATE TABLE desktop ({DESKTOP});' + insert.format(time=BASE))
        second = self.make(f'CREATE TABLE desktop ({DESKTOP});' + insert.format(time=0), user='data/user/10')
        result = self.run_artifact(googleMessagesPairedDevices, first, second)
        rows = rows_by_header(result)
        self.assertEqual(rows[0], {
            'Last Connection': utc(BASE), 'Record Created': '', 'Browser': 'Chrome (2)',
            'Operating System': 'Windows', 'OS Version': '11', 'Device Type': 'Web (0)', 'Pairing Type': '',
            'Google Account': None, 'Active': 1, 'Persistent': 1, 'Client Info': 'client \u00e9',
            'Device ID': 'device-1', 'Android User': '0'})
        self.assertEqual((rows[1]['Last Connection'], rows[1]['Android User']), ('', '10'))
        self.assertNotIn('AABB', str(result).upper())

    def test_store_without_the_tables_gives_no_rows_and_names_the_file(self):
        path = self.make(messages=[(1, 1, 1, '')])
        for artifact in (googleMessagesScheduled, googleMessagesPairedDevices):
            _, rows, source = self.run_artifact(artifact, path)
            self.assertEqual((rows, source), ([], str(path)))


if __name__ == '__main__':
    unittest.main()
