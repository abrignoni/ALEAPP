"""Samsung calls-table message rows go to Samsung Message Logs, not to Call logs."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts.calllog import get_calllog  # pylint: disable=wrong-import-position
from scripts.artifacts.samsungMessageLogs import get_samsung_message_logs  # pylint: disable=wrong-import-position

SMS_DATE = 1700000000000
MMS_DATE = 1700000100000
RCS_DATE = 1700000200000


def make_calllog(root, user_dir, package='com.samsung.android.providers.contacts'):
    path = pathlib.Path(root) / user_dir / package / 'databases/calllog.db'
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE calls(_id INTEGER PRIMARY KEY, date, last_modified, number, name, type, duration, '
                'phone_account_address, geocoded_location, countryiso, _data, mime_type, transcription, deleted, '
                'logtype, messageid TEXT, sec_msg_id, m_subject, m_content)')
    rows = [
        (1, SMS_DATE - 5000, SMS_DATE - 5000, '100', None, 2, 20, None, None, 'US', None, None, None, 0, 1000, None, None, None, None),
        (2, SMS_DATE - 9000, SMS_DATE - 9000, '100', None, 3, 0, None, None, 'US', None, None, None, 0, 100, None, None, None, None),
        (3, SMS_DATE, SMS_DATE, '100', 'KD', 2, 0, None, None, 'US', None, None, None, 0, 300, '7', 'a1', None, 'text one'),
        (4, SMS_DATE + 1, SMS_DATE + 1, '100', 'KD', 1, 0, None, None, 'US', None, None, None, 0, 300, '8', 'a2', None, 'text two'),
        (5, MMS_DATE, MMS_DATE, '100', 'KD', 2, 0, None, None, 'US', None, None, None, 0, 200, '3', 'a3', None, None),
        # RCS rows the provider stored as 300, matched in im and ft; one id and date in both sms and im
        (6, RCS_DATE, RCS_DATE, '100', 'KD', 1, 0, None, None, 'US', None, None, None, 0, 300, '20', 'r1', None, 'chat'),
        (7, RCS_DATE + 1, RCS_DATE + 1, '100', 'KD', 2, 0, None, None, 'US', None, None, None, 0, 300, '21', 'r2', None, None),
        (8, RCS_DATE + 2, RCS_DATE + 2, '100', 'KD', 2, 0, None, None, 'US', None, None, None, 0, 300, '9', 'r3', None, None),
        # the other message log types, and email log types, which stay in Call logs
        (9, RCS_DATE + 3, RCS_DATE + 3, '100', 'KD', 1, 0, None, None, 'US', None, None, None, 0, 1250, '22', 'r4', None, None),
        (10, RCS_DATE + 4, RCS_DATE + 4, '100', 'KD', 1, 0, None, None, 'US', None, None, None, 0, 1300, '30', 'r5', None, None),
        (11, RCS_DATE + 5, RCS_DATE + 5, '100', 'KD', 1, 0, None, None, 'US', None, None, None, 0, 250, '31', None, None, None),
        (12, RCS_DATE + 6, RCS_DATE + 6, '100', None, 1, 0, None, None, 'US', None, None, None, 0, 400, None, None, None, None),
        (13, RCS_DATE + 7, RCS_DATE + 7, '100', None, 1, 0, None, None, 'US', None, None, None, 0, 700, None, None, None, None),
    ]
    con.executemany(f'INSERT INTO calls VALUES({",".join("?" * 19)})', rows)
    con.commit()
    con.close()
    return path


def make_mmssms(root, user_dir, rcs=True):
    path = pathlib.Path(root) / user_dir / 'com.android.providers.telephony/databases/mmssms.db'
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE sms(_id INTEGER PRIMARY KEY, date, type)')
    con.execute('CREATE TABLE pdu(_id INTEGER PRIMARY KEY, date, msg_box)')
    # id 7 matches on id and date; id 8 exists with another date, so it is not a match
    con.executemany('INSERT INTO sms VALUES(?,?,?)',
                    [(7, SMS_DATE, 2), (8, SMS_DATE - 60000, 1), (9, RCS_DATE + 2, 2)])
    con.execute('INSERT INTO pdu VALUES(?,?,?)', (3, MMS_DATE // 1000, 2))
    if rcs:
        con.execute('CREATE TABLE im(_id INTEGER PRIMARY KEY, date)')
        con.execute('CREATE TABLE ft(_id INTEGER PRIMARY KEY, date)')
        con.executemany('INSERT INTO im VALUES(?,?)', [(20, RCS_DATE), (9, RCS_DATE + 2), (22, RCS_DATE + 3)])
        con.execute('INSERT INTO ft VALUES(?,?)', (21, RCS_DATE + 1))
    con.commit()
    con.close()
    return path


def context_for(root, paths):
    return SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                           get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))


class SamsungMessageLogsTest(unittest.TestCase):
    @staticmethod
    def states(headers, rows):
        col = {name if isinstance(name, str) else name[0]: i for i, name in enumerate(headers)}
        return sorted((r[col['Log ID']], r[col['Message Type']], r[col['Direction']],
                       r[col['Telephony Provider Row']]) for r in rows)

    def test_split_and_provider_states(self):
        with tempfile.TemporaryDirectory() as root:
            user0 = make_calllog(root, 'data/data')
            user10 = make_calllog(root, 'data/user/10')
            provider = make_mmssms(root, 'data/data')
            context = context_for(root, [user0, user10, provider])

            _headers, calls, _source = get_calllog.__wrapped__(context)
            self.assertEqual(len(calls), 8)  # 1000, 100, 400 and 700 rows of both users

            headers, rows, source = get_samsung_message_logs.__wrapped__(context)
            self.assertEqual(len(rows), 18)
            self.assertIn(str(provider), source.split('\n'))
            states = self.states(headers, rows)
            not_checked = 'Not checked (no readable mmssms.db for this Android user)'
            self.assertEqual([s for s in states if s[3] != not_checked], [
                (3, 'SMS', 'Sent', 'Matched (same id and date)'),
                (4, 'SMS or RCS (not established)', 'Received', 'No provider row with this id and date'),
                (5, 'MMS', 'Sent', 'Matched (same id and date)'),
                (6, 'RCS chat', 'Received', 'Matched (same id and date)'),
                (7, 'RCS file transfer', 'Sent', 'Matched (same id and date)'),
                (8, 'SMS or RCS (not established)', 'Sent', 'Same id and date in more than one table (sms, im)'),
                (9, 'RCS chat', 'Received', 'Matched (same id and date)'),
                (10, 'RCS file transfer', 'Received', 'No provider row with this id and date'),
                (11, 'Logtype 250 (as stored)', 'Received', 'Not checked (no provider table known for this logtype)'),
                (11, 'Logtype 250 (as stored)', 'Received', 'Not checked (no provider table known for this logtype)'),
            ])
            # user 10 has no mmssms.db; 250 still says why it was not checked
            self.assertEqual([s[:2] for s in states if s[3] == not_checked], [
                (3, 'SMS or RCS (not established)'), (4, 'SMS or RCS (not established)'), (5, 'MMS'),
                (6, 'SMS or RCS (not established)'), (7, 'SMS or RCS (not established)'),
                (8, 'SMS or RCS (not established)'), (9, 'RCS chat'), (10, 'RCS file transfer'),
            ])

    def test_provider_without_rcs_tables(self):
        with tempfile.TemporaryDirectory() as root:
            user0 = make_calllog(root, 'data/data')
            provider = make_mmssms(root, 'data/data', rcs=False)
            headers, rows, _source = get_samsung_message_logs.__wrapped__(context_for(root, [user0, provider]))
            states = {s[0]: s[1:] for s in self.states(headers, rows)}
            self.assertEqual(states[3], ('SMS', 'Sent', 'Matched (same id and date)'))
            self.assertEqual(states[6], ('SMS or RCS (not established)', 'Received',
                                         'No provider row with this id and date'))
            self.assertEqual(states[8], ('SMS', 'Sent', 'Matched (same id and date)'))

    def test_row_without_date_is_not_matched(self):
        with tempfile.TemporaryDirectory() as root:
            user0 = make_calllog(root, 'data/data')
            con = sqlite3.connect(user0)
            # ids 40 and 41 are in no provider table; a NULL date must not read as the missing row's date
            con.execute("INSERT INTO calls(_id, number, type, logtype, messageid) VALUES(14, '100', 1, 1250, '40')")
            con.execute("INSERT INTO calls(_id, number, type, logtype, messageid) VALUES(15, '100', 1, 300, '41')")
            con.commit()
            con.close()
            provider = make_mmssms(root, 'data/data', rcs=False)
            headers, rows, _source = get_samsung_message_logs.__wrapped__(context_for(root, [user0, provider]))
            states = {s[0]: s[1:] for s in self.states(headers, rows)}
            self.assertEqual(states[14], ('RCS chat', 'Received', 'No provider row with this id and date'))
            self.assertEqual(states[15], ('SMS or RCS (not established)', 'Received',
                                          'No provider row with this id and date'))

    def test_filter_applies_only_to_the_samsung_provider(self):
        with tempfile.TemporaryDirectory() as root:
            path = make_calllog(root, 'data/data', package='com.android.providers.contacts')
            _headers, calls, _source = get_calllog.__wrapped__(context_for(root, [path]))
            self.assertEqual(len(calls), 13)

    def test_table_without_logtype_is_not_read(self):
        with tempfile.TemporaryDirectory() as root:
            path = pathlib.Path(root) / 'data/data/com.samsung.android.providers.contacts/databases/calllog.db'
            path.parent.mkdir(parents=True)
            con = sqlite3.connect(path)
            con.execute('CREATE TABLE calls(_id INTEGER PRIMARY KEY, date, type, number)')
            con.execute('INSERT INTO calls VALUES(1, 1, 2, "1")')
            con.commit()
            con.close()
            _headers, rows, _source = get_samsung_message_logs.__wrapped__(context_for(root, [path]))
            self.assertEqual(rows, [])


if __name__ == '__main__':
    unittest.main()
