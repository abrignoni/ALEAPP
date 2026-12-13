"""Read and Seen in the SMS and Google Messages artifacts.

Each flag must land under its own header, and a store without the column must still
return its rows with the flag blank.
"""

import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts.googleMessages import get_googleMessages  # pylint: disable=wrong-import-position
from scripts.artifacts.smsmms import get_sms_mms, get_sms_mms_combined  # pylint: disable=wrong-import-position


def run(root, paths, artifact):
    context = SimpleNamespace(get_files_found=lambda: list(map(str, paths)),
                              get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
    return artifact.__wrapped__(context)


def column(headers, rows, name):
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    index = names.index(name)
    return [row[index] for row in rows]


def make_bugle(path, message_columns, messages):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE conversations (_id INTEGER PRIMARY KEY, name TEXT)')
    con.execute('CREATE TABLE participants (_id INTEGER PRIMARY KEY, display_destination TEXT, sub_id INTEGER)')
    con.execute(f'CREATE TABLE messages ({", ".join(message_columns)})')
    con.execute('CREATE TABLE parts (_id INTEGER PRIMARY KEY, message_id INTEGER, conversation_id INTEGER, '
                'timestamp INTEGER, content_type TEXT, text TEXT, file_size_bytes INTEGER, local_cache_path TEXT)')
    con.execute("INSERT INTO conversations VALUES (1, 'Conversation')")
    con.execute("INSERT INTO participants VALUES (1, '(555) 010-0001', -2)")
    for i, values in enumerate(messages, start=1):
        con.execute(f'INSERT INTO messages VALUES ({",".join("?" * len(values))})', values)
        con.execute('INSERT INTO parts VALUES (?, ?, 1, ?, ?, ?, -1, NULL)',
                    (i, values[0], 1767312000000 + i, 'text/plain', f'Synthetic {i}'))
    con.commit()
    con.close()


def make_mmssms(path, sms_columns, sms_rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute(f'CREATE TABLE sms ({", ".join(sms_columns)})')
    con.executemany(f'INSERT INTO sms VALUES ({",".join("?" * len(sms_columns))})', sms_rows)
    con.execute('CREATE TABLE pdu (_id INTEGER PRIMARY KEY, thread_id, date, date_sent, read, msg_box)')
    con.execute('CREATE TABLE part (_id INTEGER PRIMARY KEY, mid, ct, _data, text)')
    con.execute('CREATE TABLE addr (_id INTEGER PRIMARY KEY, msg_id, address, type)')
    con.execute('PRAGMA user_version = 12')
    con.commit()
    con.close()


SMS_BASE = ('_id INTEGER PRIMARY KEY', 'thread_id', 'address', 'person', 'date', 'date_sent', 'read',
            'type', 'body', 'service_center', 'error_code')


class GoogleMessagesReadSeenTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        self.db = self.root / 'data/data/com.google.android.apps.messaging/databases/bugle_db'

    def tearDown(self):
        self._tmp.cleanup()

    def test_read_and_seen_land_under_their_own_headers(self):
        make_bugle(self.db, ('_id INTEGER PRIMARY KEY', 'sender_id', 'read', 'seen'),
                   [(1, 1, 1, 0), (2, 1, 0, 1)])
        headers, rows, _ = run(self.root, [self.db], get_googleMessages)
        self.assertEqual(column(headers, rows, 'Message'), ['Synthetic 1', 'Synthetic 2'])
        self.assertEqual(column(headers, rows, 'Read'), [1, 0])
        self.assertEqual(column(headers, rows, 'Seen'), [0, 1])

    def test_store_without_seen_keeps_its_rows(self):
        make_bugle(self.db, ('_id INTEGER PRIMARY KEY', 'sender_id', 'read'), [(1, 1, 1)])
        headers, rows, _ = run(self.root, [self.db], get_googleMessages)
        self.assertEqual(column(headers, rows, 'Read'), [1])
        self.assertEqual(column(headers, rows, 'Seen'), [None])

    def test_store_without_read_keeps_its_rows(self):
        make_bugle(self.db, ('_id INTEGER PRIMARY KEY', 'sender_id', 'seen'), [(1, 1, 1)])
        headers, rows, _ = run(self.root, [self.db], get_googleMessages)
        self.assertEqual(column(headers, rows, 'Read'), [None])
        self.assertEqual(column(headers, rows, 'Seen'), [1])


class SmsSeenTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        self.db = self.root / 'data/data/com.android.providers.telephony/databases/mmssms.db'

    def tearDown(self):
        self._tmp.cleanup()

    def test_seen_lands_after_read(self):
        make_mmssms(self.db, SMS_BASE + ('seen',),
                    [(1, 1, '+15550100001', None, 1767312000000, 0, 1, 1, 'a', None, 0, 0),
                     (2, 1, '+15550100001', None, 1767312001000, 0, 0, 1, 'b', None, 0, 1)])
        for artifact in (get_sms_mms, get_sms_mms_combined):
            headers, rows, _ = run(self.root, [self.db], artifact)
            self.assertEqual(column(headers, rows, 'Body'), ['a', 'b'])
            self.assertEqual(column(headers, rows, 'Read'), [1, 0])
            self.assertEqual(column(headers, rows, 'Seen'), [0, 1])

    def test_table_without_seen_keeps_its_rows(self):
        make_mmssms(self.db, SMS_BASE,
                    [(1, 1, '+15550100001', None, 1767312000000, 0, 1, 1, 'a', None, 0)])
        headers, rows, _ = run(self.root, [self.db], get_sms_mms)
        self.assertEqual(column(headers, rows, 'Body'), ['a'])
        self.assertEqual(column(headers, rows, 'Seen'), [None])


if __name__ == '__main__':
    unittest.main()
