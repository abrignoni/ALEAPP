"""A time WhatsApp stores as 0 or -1 is no time, and is reported blank, not as a 1969 or 1970 date.

Table 3 of https://arxiv.org/abs/1507.07739 gives received_timestamp as -1 on messages that
are not incoming in the older messages table. These tests build synthetic databases (no real
evidence bytes).
"""
import os
import sqlite3
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
sys.path.insert(0, REPO_ROOT)

from scripts.context import Context  # noqa: E402  pylint: disable=wrong-import-position
from scripts.artifacts import WhatsApp, packageInfo, whatsAppExtended  # noqa: E402  pylint: disable=wrong-import-position

SENT_MS = 1767225600000
SENT = '2026-01-01 00:00:00'
CONTAINER = 'Dump/data/data/com.whatsapp/databases'

LEGACY = '''
CREATE TABLE messages (_id INTEGER PRIMARY KEY, key_remote_jid TEXT, key_from_me INTEGER,
    data TEXT, timestamp INTEGER, received_timestamp INTEGER, remote_resource TEXT, media_url TEXT);
'''
MODERN = '''
CREATE TABLE jid (_id INTEGER PRIMARY KEY, raw_string TEXT, user TEXT, server TEXT);
CREATE TABLE chat (_id INTEGER PRIMARY KEY, jid_row_id INTEGER, subject TEXT, created_timestamp INTEGER);
CREATE TABLE message (_id INTEGER PRIMARY KEY, chat_row_id INTEGER, sender_jid_row_id INTEGER,
    from_me INTEGER, message_type INTEGER, text_data TEXT, timestamp INTEGER, received_timestamp INTEGER);
CREATE TABLE message_media (message_row_id INTEGER, file_path TEXT, file_size INTEGER);
CREATE TABLE message_location (message_row_id INTEGER, latitude REAL, longitude REAL,
    live_location_share_duration INTEGER, live_location_final_latitude REAL,
    live_location_final_longitude REAL, live_location_final_timestamp INTEGER);
CREATE TABLE call_log (_id INTEGER PRIMARY KEY, jid_row_id INTEGER, group_jid_row_id INTEGER,
    from_me INTEGER, timestamp INTEGER, video_call INTEGER, duration INTEGER);
INSERT INTO jid VALUES (1, '1@s.whatsapp.net', '1', 's.whatsapp.net'), (2, '2@g.us', '2', 'g.us');
'''


class WhatsAppUnsetTimesTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data_folder = os.path.join(self.tmp.name, 'report', 'data')
        folder = os.path.join(self.data_folder, CONTAINER)
        os.makedirs(folder)
        self.path = os.path.join(folder, 'msgstore.db')
        Context.set_data_folder(self.data_folder)
        self.addCleanup(Context.clear)

    def _rows(self, artifact, script, statements):
        db = sqlite3.connect(self.path)
        db.executescript(script)
        for sql, rows in statements:
            db.executemany(sql, rows)
        db.commit()
        db.close()
        Context.set_files_found([self.path])
        headers, rows, _source = artifact.__wrapped__(Context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [{name: str(value or '')[:19] for name, value in zip(names, row)} for row in rows]

    def test_legacy_received_time(self):
        rows = self._rows(WhatsApp.get_whatsapp_messages, LEGACY, [(
            'INSERT INTO messages VALUES (?,?,?,?,?,?,NULL,NULL)',
            [(1, '1@s.whatsapp.net', 1, 'out', SENT_MS, -1),
             (2, '1@s.whatsapp.net', 1, 'zero', SENT_MS + 1, 0),
             (3, '1@s.whatsapp.net', 0, 'in', SENT_MS + 2, SENT_MS + 2),
             (4, '1@s.whatsapp.net', 0, 'none', SENT_MS + 3, None)])])
        self.assertEqual([row['Received Timestamp'] for row in rows], ['', '', SENT, ''])
        self.assertEqual([row['Message Timestamp'] for row in rows], [SENT] * 4)

    def test_modern_message_and_live_location_times(self):
        for chat, artifact in ((1, WhatsApp.get_whatsapp_one_to_one_messages),
                               (2, WhatsApp.get_whatsapp_group_messages)):
            with self.subTest(chat=chat):
                if os.path.exists(self.path):
                    os.remove(self.path)
                rows = self._rows(artifact, MODERN, [
                    ("INSERT INTO chat VALUES (?,?,'Club',?)", [(chat, chat, SENT_MS)]),
                    ('INSERT INTO message VALUES (?,?,1,1,0,?,?,?)',
                     [(1, chat, 'a', SENT_MS, -1), (2, chat, 'b', SENT_MS, 0),
                      (3, chat, 'c', SENT_MS, SENT_MS), (4, chat, 'd', -1, None)]),
                    ('INSERT INTO message_location VALUES (?,1,1,NULL,NULL,NULL,?)',
                     [(1, -1), (2, 0), (3, SENT_MS)])])
                rows = {row['Message']: row for row in rows}
                self.assertEqual(len(rows), 4)
                for name, sent, received, final in (('a', SENT, '', ''), ('b', SENT, '', ''),
                                                    ('c', SENT, SENT, SENT), ('d', '', '', '')):
                    self.assertEqual((rows[name]['Message Timestamp'], rows[name]['Received Timestamp'],
                                      rows[name]['Final Location Timestamp']), (sent, received, final))

    def test_group_created_time(self):
        rows = self._rows(WhatsApp.get_whatsapp_group_details, MODERN, [(
            'INSERT INTO chat VALUES (?,2,?,?)',
            [(1, 'minus', -1), (2, 'zero', 0), (3, 'set', SENT_MS), (4, 'null', None)])])
        self.assertEqual({row['Group Name']: row['Chat Created Timestamp'] for row in rows},
                         {'minus': '', 'zero': '', 'set': SENT, 'null': ''})

    def test_call_times(self):
        rows = self._rows(WhatsApp.get_whatsapp_call_logs, MODERN, [(
            'INSERT INTO call_log VALUES (?,1,NULL,1,?,0,60)', [(1, -1), (2, SENT_MS)])])
        self.assertEqual([(row['Call Start Timestamp'], row['Start Plus Duration (calculated)']) for row in rows],
                         [('', ''), (SENT, '2026-01-01 00:01:00')])

    def test_extended_times(self):
        convert = whatsAppExtended._ts  # pylint: disable=protected-access
        self.assertEqual([convert(value) for value in (None, 0, -1)], ['', '', ''])
        self.assertEqual(str(convert(SENT_MS))[:19], SENT)

    def test_package_time_of_zero(self):
        convert = packageInfo.ReadUnixTimeMs
        self.assertEqual([convert(value) for value in ('0', '00', 0, None, '')], [''] * 5)
        self.assertEqual(str(convert(format(SENT_MS, 'x')))[:19], SENT)


if __name__ == '__main__':
    unittest.main()
