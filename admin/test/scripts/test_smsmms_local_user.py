"""Which SMS and MMS rows LAVA's conversation view shows as the local user's own.

LAVA compares one direction column with one sent value, so every box that holds the
local user's messages has to carry that value: a failed or draft text otherwise shows
under the other person's number.
"""

import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import smsmms  # pylint: disable=wrong-import-position

NUMBER = '+15550100001'
OWN = '+15550100099'
SMS_EXPECTED = {'1': 'No', '2': 'Yes', '3': 'Yes', '4': 'Yes', '5': 'Yes', '6': 'Yes', '0': '', '42': ''}
SMS_WORDS = {'1': 'Received', '2': 'Sent', '3': 'Draft', '4': 'Outbox', '5': 'Failed', '6': 'Queued',
             '0': 0, '42': 42}
MMS_EXPECTED = {'1': 'No', '2': 'Yes', '3': 'Yes', '4': 'Yes', '5': 'Yes', '0': '', '42': ''}
MMS_WORDS = {'1': 'Received', '2': 'Sent', '3': 'Draft', '4': 'Outbox', '5': 'Failed',
             '0': 'All messages', '42': 42}


def make_db(path):
    path.parent.mkdir(parents=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE sms (_id INTEGER PRIMARY KEY, thread_id INTEGER, address TEXT, person INTEGER, '
                'date INTEGER, date_sent INTEGER DEFAULT 0, read INTEGER DEFAULT 0, type INTEGER, body TEXT, '
                'service_center TEXT, seen INTEGER DEFAULT 0, error_code INTEGER DEFAULT 0)')
    con.execute('CREATE TABLE pdu (_id INTEGER PRIMARY KEY, thread_id INTEGER, date INTEGER, '
                'date_sent INTEGER DEFAULT 0, msg_box INTEGER, read INTEGER DEFAULT 0)')
    con.execute('CREATE TABLE part (_id INTEGER PRIMARY KEY, mid INTEGER, seq INTEGER DEFAULT 0, ct TEXT, '
                'cl TEXT, _data TEXT, text TEXT)')
    con.execute('CREATE TABLE addr (_id INTEGER PRIMARY KEY, msg_id INTEGER, address TEXT, type INTEGER)')
    for box in SMS_EXPECTED:
        con.execute('INSERT INTO sms (thread_id, address, date, type, body) VALUES (1, ?, ?, ?, ?)',
                    (NUMBER, 1767312000000 + int(box), int(box), box))
    for box in MMS_EXPECTED:
        mid = con.execute('INSERT INTO pdu (thread_id, date, msg_box) VALUES (2, ?, ?)',
                          (1767313000 + int(box), int(box))).lastrowid
        con.execute("INSERT INTO part (mid, ct, text) VALUES (?, 'text/plain', ?)", (mid, box))
        con.execute('INSERT INTO addr (msg_id, address, type) VALUES (?, ?, 137)',
                    (mid, NUMBER if box == '1' else OWN))
    con.commit()
    con.close()


class LocalUserTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self._tmp.name)
        self.db = self.root / 'data/data/com.android.providers.telephony/databases/mmssms.db'
        make_db(self.db)

    def tearDown(self):
        self._tmp.cleanup()

    def rows(self, key):
        context = SimpleNamespace(get_files_found=lambda: [str(self.db)],
                                  get_relative_path=lambda p: str(pathlib.Path(p).relative_to(self.root)))
        headers, rows, _ = getattr(smsmms, key).__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertTrue(all(len(row) == len(names) for row in rows))
        return [dict(zip(names, row)) for row in rows]

    def shown_as_local(self, key, row):
        """The comparison LAVA makes for each message."""
        view = smsmms.__artifacts_v2__[key]['data_views']['conversation']
        return row[view['directionColumn']] == view['directionSentValue']

    def check(self, key, rows, expected, words, box_column):
        self.assertEqual({r['Body']: r['From Local User'] for r in rows}, expected)
        self.assertEqual({r['Body']: r[box_column] for r in rows}, words)
        self.assertEqual({r['Body'] for r in rows if self.shown_as_local(key, r)},
                         {box for box, value in expected.items() if value == 'Yes'})
        view = smsmms.__artifacts_v2__[key]['data_views']['conversation']
        self.assertIn(box_column, view['extraColumns'])

    def test_sms(self):
        rows = self.rows('get_sms_mms')
        self.check('get_sms_mms', rows, SMS_EXPECTED, SMS_WORDS, 'Type')
        self.assertEqual({r['Address'] for r in rows}, {NUMBER})

    def test_mms(self):
        rows = self.rows('get_sms_mms_mms')
        self.check('get_sms_mms_mms', rows, MMS_EXPECTED, MMS_WORDS, 'Direction')
        self.assertEqual({r['From Address'] for r in rows if r['Body'] != '1'}, {OWN})

    def test_combined(self):
        rows = self.rows('get_sms_mms_combined')
        for kind, expected, words in (('SMS', SMS_EXPECTED, SMS_WORDS), ('MMS', MMS_EXPECTED, MMS_WORDS)):
            with self.subTest(kind=kind):
                self.check('get_sms_mms_combined', [r for r in rows if r['Message Type'] == kind],
                           expected, words, 'Direction')


if __name__ == '__main__':
    unittest.main()
