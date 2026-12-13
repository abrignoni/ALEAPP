"""accounts_ce names the Android user on every row, with one or several user databases, and chooses
its files by their evidence path, never by the name of the examiner's folder. accounts_ce_extras lists
the extras table joined to its account, the same way."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import accounts_ce, googleAccounts  # noqa: E402  pylint: disable=wrong-import-position


def build(path):
    path.parent.mkdir(parents=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE accounts (_id INTEGER PRIMARY KEY, name TEXT, type TEXT, password TEXT)')
    con.execute('CREATE TABLE authtokens (_id INTEGER PRIMARY KEY, accounts_id INTEGER, type TEXT, '
                'authtoken TEXT)')
    con.execute("INSERT INTO accounts VALUES (1, 'n', 't', NULL)")
    con.execute("INSERT INTO authtokens VALUES (1, 1, 'scope', 'token')")
    con.execute('CREATE TABLE extras (_id INTEGER PRIMARY KEY, accounts_id INTEGER, key TEXT, value TEXT)')
    con.execute("INSERT INTO extras VALUES (1, 1, 'k', 'v')")
    con.execute("INSERT INTO extras VALUES (2, 9, 'orphan', 'w')")
    con.execute("INSERT INTO extras VALUES (3, 8, 'orphan', 'x')")
    con.commit()
    con.close()


def run(function, relatives, report_folder='report'):
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder) / report_folder / 'data'
        files = []
        for relative in relatives:
            build(root / relative)
            files.append(str(root / relative))
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
        return function.__wrapped__(context)


class AndroidUser(unittest.TestCase):
    TWO = ['data/system_ce/0/accounts_ce.db', 'data/system_ce/10/accounts_ce.db']

    def test_accounts_rows_name_their_user(self):
        headers, rows, source = run(accounts_ce.accounts_ce, self.TWO)
        self.assertEqual(headers[0], 'Android User')
        self.assertEqual(sorted(row[0] for row in rows), ['0', '10'])
        self.assertNotIn('Source Path', headers)
        self.assertEqual(len(source.split('\n')), 2)

    def test_authtoken_rows_name_their_user(self):
        headers, rows, _source = run(accounts_ce.accounts_ce_authtokens, self.TWO)
        self.assertEqual(headers[0], 'Android User')
        self.assertEqual(sorted(row[0] for row in rows), ['0', '10'])

    def test_extras_rows_name_their_user_and_account_id_and_join_their_account(self):
        headers, rows, source = run(accounts_ce.accounts_ce_extras, self.TWO)
        self.assertEqual(headers, ('Android User', 'Account ID', 'Account Type', 'Account Name', 'Key', 'Value'))
        expected = [(user, *row) for user in ('0', '10') for row in
                    ((1, 't', 'n', 'k', 'v'), (9, None, None, 'orphan', 'w'), (8, None, None, 'orphan', 'x'))]
        self.assertEqual(sorted(rows, key=str), sorted(expected, key=str))
        self.assertEqual(len(source.split('\n')), 2)

    def test_one_user_keeps_the_same_columns(self):
        headers, rows, _source = run(accounts_ce.accounts_ce, self.TWO[:1])
        self.assertEqual(len(headers), 4)
        self.assertEqual(rows, [('0', 't', 'n', None)])


class Paths(unittest.TestCase):
    LIVE = ['data/system_ce/0/accounts_ce.db']

    def test_output_folder_named_mirror_is_still_read(self):
        for function in (accounts_ce.accounts_ce, accounts_ce.accounts_ce_authtokens):
            _headers, rows, _source = run(function, self.LIVE, 'mirror case')
            self.assertEqual(len(rows), 1, function.__name__)
        _headers, rows, _source = run(accounts_ce.accounts_ce_extras, self.LIVE, 'mirror case')
        self.assertEqual(len(rows), 3)

    def test_archive_root_named_mirror_is_still_read(self):
        _headers, rows, _source = run(accounts_ce.accounts_ce, ['mirror_export/data/system_ce/0/accounts_ce.db'])
        self.assertEqual(rows, [('0', 't', 'n', None)])

    def test_google_accounts_output_folder_named_mirror_is_still_read(self):
        def google(path):
            path.parent.mkdir(parents=True)
            con = sqlite3.connect(path)
            con.execute('CREATE TABLE accounts (_id INTEGER PRIMARY KEY, name TEXT, type TEXT)')
            con.execute("INSERT INTO accounts VALUES (1, 'n', 'com.google')")
            con.commit()
            con.close()
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder) / 'mirror case' / 'data'
            path = root / 'data/system_ce/0/accounts_ce.db'
            google(path)
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
            _headers, rows, _source = googleAccounts.googleAccounts.__wrapped__(context)
        self.assertEqual(len(rows), 1)


if __name__ == '__main__':
    unittest.main()
