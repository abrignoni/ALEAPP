"""accounts_ce names the Android user on every row, with one or several user databases."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import accounts_ce  # noqa: E402  pylint: disable=wrong-import-position


def build(path):
    path.parent.mkdir(parents=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE accounts (_id INTEGER PRIMARY KEY, name TEXT, type TEXT, password TEXT)')
    con.execute('CREATE TABLE authtokens (_id INTEGER PRIMARY KEY, accounts_id INTEGER, type TEXT, authtoken TEXT)')
    con.execute("INSERT INTO accounts VALUES (1, 'n', 't', NULL)")
    con.execute("INSERT INTO authtokens VALUES (1, 1, 'scope', 'token')")
    con.commit()
    con.close()


def run(function, relatives):
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder) / 'report' / 'data'
        files = []
        for relative in relatives:
            build(root / relative)
            files.append(str(root / relative))
        context = SimpleNamespace(get_files_found=lambda: files)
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

    def test_one_user_keeps_the_same_columns(self):
        headers, rows, _source = run(accounts_ce.accounts_ce, self.TWO[:1])
        self.assertEqual(len(headers), 4)
        self.assertEqual(rows, [('0', 't', 'n', None)])


if __name__ == '__main__':
    unittest.main()
