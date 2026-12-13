"""The call's phone account id is resolved to a SIM ICCID only through a recorded link.

A vendor calls.db holding the calls table is read as a calllog.db is, both artifacts' patterns
match it and its -wal, a calls table lacking queried columns keeps its rows with those columns
blank, and a database that cannot be read or has no calls table is logged and skipped without
stopping the other files, while staying in the source paths."""
import datetime
import fnmatch
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import calllog  # pylint: disable=wrong-import-position
from scripts.artifacts.calllog import get_calllog, get_calllog_phone_accounts, TELEPHONY_COMPONENT  # pylint: disable=wrong-import-position

# Synthetic identifiers, not from any device.
ICC_A = '8900000000000000001'
ICC_B = '8900000000000000002'
MESSAGING = 'com.samsung.android.messaging/com.samsung.android.messaging.ui.view.main.WithActivity'
TEAMS = 'com.microsoft.teams/com.microsoft.skype.teams.calling.telecom.TelecomConnectionService'

CALLS = [
    ('1', TELEPHONY_COMPONENT, ICC_A, 'siminfo subscription id'),
    ('2', TELEPHONY_COMPONENT, ICC_B, 'siminfo subscription id'),
    (ICC_A, TELEPHONY_COMPONENT, ICC_A, 'Stored value (matches siminfo)'),
    (ICC_B + 'F', TELEPHONY_COMPONENT, ICC_B, 'Stored value, trailing F removed (matches siminfo)'),
    (ICC_A, MESSAGING, ICC_A, 'Stored value (matches siminfo)'),
    ('1', MESSAGING, '', ''),
    ('9', TELEPHONY_COMPONENT, '', ''),
    ('3', TELEPHONY_COMPONENT, '', ''),
    ('8900000000000000009', TELEPHONY_COMPONENT, '', ''),
    ('0f6b0a8e-0000-0000-0000-000000000000', TEAMS, '', ''),
    (None, None, '', ''),
    ('', TELEPHONY_COMPONENT, '', ''),
]


def make_calllog(path, with_account_columns=True, dates=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    extra = ',subscription_id,subscription_component_name' if with_account_columns else ''
    con.execute('CREATE TABLE calls(date,phone_account_address,number,type,duration,geocoded_location,'
                f'countryiso,_data,mime_type,transcription,deleted{extra})')
    for index, (account_id, component, _, _) in enumerate(CALLS):
        values = [dates[index] if dates else 1700000000123, None, '+15551234567', 1, 5, None, 'US', None, None, None, 0]
        if with_account_columns:
            values += [account_id, component]
        con.execute(f'INSERT INTO calls VALUES({",".join("?" * len(values))})', values)
    con.commit()
    con.close()


def make_telephony(path, siminfo):
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    if siminfo is not None:
        con.execute('CREATE TABLE siminfo(_id INTEGER PRIMARY KEY, icc_id TEXT)')
        con.executemany('INSERT INTO siminfo VALUES(?,?)', siminfo)
    else:
        con.execute('CREATE TABLE carriers(_id INTEGER PRIMARY KEY)')
    con.commit()
    con.close()


def run(root, paths, artifact=get_calllog, users=None):
    """The artifact's result with its Android User column taken out; the users go into users."""
    context = SimpleNamespace(get_files_found=lambda: list(map(str, paths)),
                              get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
    headers, rows, source = artifact.__wrapped__(context)
    index = headers.index('Android User')
    if users is not None:
        users.extend(row[index] for row in rows)
    drop = lambda seq: tuple(seq[:index]) + tuple(seq[index + 1:])
    return drop(headers), [drop(row) for row in rows], source


class CalllogSimIccidTest(unittest.TestCase):
    def test_resolution_paths_and_refusals(self):
        with tempfile.TemporaryDirectory() as root:
            base = pathlib.Path(root)
            calllog_db = base / 'data/data/com.android.providers.contacts/databases/calllog.db'
            telephony = base / 'data/user_de/0/com.android.providers.telephony/databases/telephony.db'
            second = base / 'data/user_de/10/com.android.providers.telephony/databases/telephony.db'
            make_calllog(calllog_db)
            # Subscription 3 maps to two different ICCIDs across the two files, so it is ambiguous.
            make_telephony(telephony, [(1, ICC_A), (2, ICC_B), (3, ICC_A)])
            make_telephony(second, [(3, ICC_B)])
            headers, rows, source = run(root, [calllog_db, telephony, second])
            self.assertEqual(headers[2:4], ('SIM ICCID', 'Phone Account Package'))
            self.assertEqual(len(rows), len(CALLS))
            for row, (_, component, iccid, _) in zip(rows, CALLS):
                self.assertEqual(row[2:4], (iccid, component.split('/')[0] if component else ''))
            self.assertEqual(source.splitlines(), [str(calllog_db), str(telephony), str(second)])

            headers, accounts, account_source = run(root, [calllog_db, telephony, second], get_calllog_phone_accounts)
            self.assertEqual(headers[2:7], ('SIM ICCID', 'ICCID Resolved Via', 'Phone Account ID (as stored)',
                                            'Phone Account Component', 'Calls'))
            expected = {}
            for account_id, component, iccid, via in CALLS:
                key = ('' if account_id is None else account_id, '' if component is None else component)
                count = expected.get(key, (iccid, via, 0))[2]
                expected[key] = (iccid, via, count + 1)
            self.assertEqual({(row[4], row[5]): (row[2], row[3], row[6]) for row in accounts}, expected)
            self.assertEqual(len(accounts), len(expected))
            self.assertEqual(sum(row[6] for row in accounts), len(CALLS))
            self.assertEqual(account_source, source)

    def test_no_siminfo_resolves_nothing_and_cites_no_telephony_db(self):
        with tempfile.TemporaryDirectory() as root:
            base = pathlib.Path(root)
            calllog_db = base / 'data/data/com.android.providers.contacts/databases/calllog.db'
            telephony = base / 'data/user_de/0/com.android.providers.telephony/databases/telephony.db'
            make_calllog(calllog_db)
            make_telephony(telephony, None)
            _, rows, source = run(root, [calllog_db, telephony])
            self.assertEqual(len(rows), len(CALLS))
            self.assertEqual({row[2] for row in rows}, {''})
            self.assertEqual(source, str(calllog_db))

    def test_table_without_account_columns_keeps_its_rows(self):
        with tempfile.TemporaryDirectory() as root:
            base = pathlib.Path(root)
            calllog_db = base / 'data/data/com.android.providers.contacts/databases/calllog.db'
            telephony = base / 'data/user_de/0/com.android.providers.telephony/databases/telephony.db'
            make_calllog(calllog_db, with_account_columns=False)
            make_telephony(telephony, [(1, ICC_A)])
            _, rows, source = run(root, [calllog_db, telephony])
            self.assertEqual(len(rows), len(CALLS))
            self.assertEqual({row[2:4] for row in rows}, {('', '')})
            self.assertEqual(source, str(calllog_db))

    def test_accounts_first_last_and_order(self):
        with tempfile.TemporaryDirectory() as root:
            base = pathlib.Path(root)
            calllog_db = base / 'data/data/com.android.providers.contacts/databases/calllog.db'
            second_user = base / 'data/user/10/com.android.providers.contacts/databases/calllog.db'
            telephony = base / 'data/user_de/0/com.android.providers.telephony/databases/telephony.db'
            dates = [1700000000000 + 1000 * (len(CALLS) - index) for index in range(len(CALLS))]
            dates[0] = 0  # A missing date is counted but does not set First Call or Last Call.
            make_calllog(calllog_db, dates=dates)
            make_calllog(second_user, dates=[1600000000000] * len(CALLS))
            make_telephony(telephony, [(1, ICC_A), (2, ICC_B)])
            users = []
            _, accounts, _ = run(root, [calllog_db, second_user, telephony], get_calllog_phone_accounts, users)
            self.assertEqual(sum(row[6] for row in accounts), 2 * len(CALLS))
            self.assertEqual(set(users), {'0', '10'})
            firsts = [row[0] for row in accounts]
            # Rows are ordered by First Call, an account with no dated call last.
            self.assertEqual(firsts, sorted(firsts, key=lambda first: (first == '', str(first))))
            # Each user's calls on one account are a row of their own.
            subscription_one = [(user, row) for user, row in zip(users, accounts)
                                if (row[4], row[5]) == ('1', TELEPHONY_COMPONENT)]
            self.assertEqual(sorted(user for user, _ in subscription_one), ['0', '10'])
            second = next(row for user, row in subscription_one if user == '10')
            utc = datetime.timezone.utc
            self.assertEqual(second[0], datetime.datetime.fromtimestamp(1600000000, utc))
            self.assertEqual(second[1], datetime.datetime.fromtimestamp(1600000000, utc))
            self.assertEqual(second[6], 1)

    def test_telephony_db_alone_returns_nothing(self):
        with tempfile.TemporaryDirectory() as root:
            telephony = pathlib.Path(root) / 'data/user_de/0/com.android.providers.telephony/databases/telephony.db'
            make_telephony(telephony, [(1, ICC_A)])
            _, rows, source = run(root, [telephony])
            self.assertEqual((rows, source), ([], ''))


class CalllogVendorCallsDbTest(unittest.TestCase):
    def test_calls_db_gives_the_rows_a_calllog_db_gives(self):
        with tempfile.TemporaryDirectory() as root:
            base = pathlib.Path(root)
            calllog_db = base / 'data/data/com.android.providers.contacts/databases/calllog.db'
            calls_db = base / 'other/data/data/com.android.providers.contacts/databases/calls.db'
            telephony = base / 'data/user_de/0/com.android.providers.telephony/databases/telephony.db'
            make_calllog(calllog_db)
            calls_db.parent.mkdir(parents=True)
            shutil.copy2(calllog_db, calls_db)
            make_telephony(telephony, [(1, ICC_A), (2, ICC_B)])

            expected_headers, expected, _ = run(root, [calllog_db, telephony])
            headers, rows, source = run(root, [calls_db, telephony])
            self.assertEqual(headers, expected_headers)
            self.assertEqual(rows, expected)
            self.assertEqual(rows[0][2:5], (ICC_A, 'com.android.phone', '+15551234567'))
            self.assertEqual(rows[0][6], 'Incoming' + calllog.CALL_TYPE_ICONS['Incoming'])
            self.assertEqual(source.splitlines(), [str(calls_db), str(telephony)])

            _, accounts, _ = run(root, [calls_db, telephony], get_calllog_phone_accounts)
            self.assertEqual(sum(row[6] for row in accounts), len(CALLS))

    def test_the_alex_filter_reads_calllog_db_only(self):
        """user_version 0 and a TEXT _id mark an ALEX rebuild, which ALEX writes as calllog.db only."""
        with tempfile.TemporaryDirectory() as root:
            base = pathlib.Path(root) / 'data/data/com.android.providers.contacts/databases'
            base.mkdir(parents=True)
            for name in ('calllog.db', 'calls.db'):
                con = sqlite3.connect(base / name)
                con.execute('CREATE TABLE calls(_id TEXT, date, number, type, duration, deleted)')
                con.execute("INSERT INTO calls VALUES('0', 1700000000123, '+15551234567', 1, 5, 0)")
                con.commit()
                con.close()
            _, rows, _ = run(root, [base / 'calllog.db'])
            self.assertEqual(rows, [])
            _, rows, _ = run(root, [base / 'calls.db'])
            self.assertEqual(len(rows), 1)

    def test_a_calls_db_wal_is_not_read_as_a_database(self):
        with tempfile.TemporaryDirectory() as root:
            wal = pathlib.Path(root) / 'data/data/com.android.providers.contacts/databases/calls.db-wal'
            wal.parent.mkdir(parents=True)
            wal.write_bytes(b'')
            _, rows, source = run(root, [wal])
            self.assertEqual((rows, source), ([], ''))

    def test_patterns_match_calls_db_and_its_wal_on_both_artifacts(self):
        for name in ('get_calllog', 'get_calllog_phone_accounts'):
            patterns = calllog.__artifacts_v2__[name]['paths']
            for path in ('x/data/data/com.android.providers.contacts/databases/calls.db',
                         'x/data/data/com.android.providers.contacts/databases/calls.db-wal',
                         'x/data/user/10/com.android.providers.contacts/databases/calls.db'):
                self.assertTrue(any(fnmatch.fnmatch(path, p) for p in patterns), (name, path))

    def test_narrow_table_keeps_its_rows_and_unreadable_databases_are_logged(self):
        with tempfile.TemporaryDirectory() as root:
            base = pathlib.Path(root)
            garbage = base / 'a/data/data/com.android.providers.contacts/databases/calllog.db'
            garbage.parent.mkdir(parents=True)
            garbage.write_bytes(b'not a database' * 100)
            narrow = base / 'b/data/data/com.android.providers.contacts/databases/calls.db'
            narrow.parent.mkdir(parents=True)
            con = sqlite3.connect(narrow)
            con.execute('CREATE TABLE calls(date, number, type)')
            con.execute('INSERT INTO calls VALUES(1700000000123, ?, 1)', ('+15550000000',))
            con.commit()
            con.close()
            no_table = base / 'd/data/data/com.android.providers.contacts/databases/calls.db'
            no_table.parent.mkdir(parents=True)
            con = sqlite3.connect(no_table)
            con.execute('CREATE TABLE other(a)')
            con.commit()
            con.close()
            good = base / 'c/data/data/com.android.providers.contacts/databases/calllog.db'
            make_calllog(good)

            with mock.patch.object(calllog, 'logfunc') as log:
                _, rows, source = run(root, [garbage, narrow, no_table, good])
            self.assertEqual(len(rows), len(CALLS) + 1)
            narrow_row = [row for row in rows if row[4] == '+15550000000'][0]
            self.assertEqual(narrow_row[0], datetime.datetime(2023, 11, 14, 22, 13, 20, 123000,
                                                              tzinfo=datetime.timezone.utc))
            self.assertEqual(narrow_row[6], 'Incoming' + calllog.CALL_TYPE_ICONS['Incoming'])
            self.assertEqual((narrow_row[1], narrow_row[9], narrow_row[10], narrow_row[15]), (' ', '', ' ', ''))
            self.assertEqual(source.splitlines(), [str(garbage), str(narrow), str(no_table), str(good)])
            messages = [str(call) for call in log.call_args_list]
            self.assertEqual(sum('could not read' in message for message in messages), 1)
            self.assertEqual(sum('no calls table' in message for message in messages), 1)


if __name__ == '__main__':
    unittest.main()
