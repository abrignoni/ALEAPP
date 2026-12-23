"""Cash App payments, account and instruments from synthetic cash_money.db files.

The tables carry the columns the artifacts read. Every value is made up for the test.
"""
import fnmatch
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts import blackboxprotobuf
from scripts.artifacts import cashApp

BASE_MS = 1767225600000  # 2026-01-01 00:00:00 UTC
PACKAGE = 'com.squareup.cash/databases'


class EvidenceContext:
    """Hands an artifact the files its registered paths match."""

    def __init__(self, root, artifact):
        self.root = root
        self.patterns = cashApp.__artifacts_v2__[artifact]['paths']

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file() and any(
            fnmatch.fnmatchcase('/' + self.get_relative_path(path), pattern) for pattern in self.patterns)]

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace('\\', '/')


def _payment(token, amount=1250, currency='USD', recipient='C_two', render_data=None):
    return ('SENDER', 'CASH', 'C_one', recipient, 'COMPLETE', amount, currency, BASE_MS, BASE_MS, 0, 0, 0,
            render_data, token)


def _build(path, payments, cards=True):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript('''
        CREATE TABLE payment (role, orientation, sender_id, recipient_id, state, amount INTEGER, amount_currency,
            display_date INTEGER, created_at INTEGER, captured_at INTEGER, paid_out_at INTEGER,
            refunded_at INTEGER, render_data TEXT, token);
        CREATE TABLE customer (customer_id, customer_display_name, cashtag);
        CREATE TABLE profile (profile_id, full_name, cashtag, address BLOB, country_code, default_currency,
            customer_since INTEGER, is_verified_account INTEGER, has_passcode INTEGER);
        CREATE TABLE profileAlias (canonical_text, verified INTEGER, type);
        CREATE TABLE instrument (cash_instrument_type, card_brand, suffix, bank_name, balance_currency,
            balance_amount INTEGER, display_name, wallet_address);
        INSERT INTO customer VALUES ('C_one', 'First Person', 'first'), ('C_two', 'Second Person', NULL);
        INSERT INTO profileAlias VALUES ('5550100', 1, 'SMS'), ('a@example.com', 0, 'EMAIL');
        INSERT INTO instrument VALUES ('DEBIT_CARD', 'VISA', '0000', 'Test Bank', NULL, NULL, 'Test 0000', NULL),
            ('CASH_BALANCE', NULL, NULL, NULL, 'USD', 2050, NULL, NULL),
            ('CASH_BALANCE', NULL, NULL, NULL, 'BTC', 300, NULL, NULL);''')
    address = blackboxprotobuf.encode_message(
        {'1': b'1 Test St', '6': b'Town', '16': b'00000', '17': 840},
        {number: {'type': 'int' if number == '17' else 'bytes', 'name': ''} for number in ('1', '6', '16', '17')})
    db.execute('INSERT INTO profile VALUES (?,?,?,?,?,?,?,?,?)',
               ('C_one', 'First Person', 'first', bytes(address), 'US', 'USD', BASE_MS, 0, 1))
    if cards:
        db.executescript('''
            CREATE TABLE issuedCard (instrument_type, last_four, cardholder_name, enabled INTEGER,
                activated INTEGER, is_virtual INTEGER);
            INSERT INTO issuedCard VALUES ('VISA', '1111', 'First Person', 1, 0, 1);''')
    db.executemany('INSERT INTO payment VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)', payments)
    db.commit()
    db.close()


class CashAppTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def _run(self, function):
        headers, rows, source = function.__wrapped__(EvidenceContext(self.root, function.__name__))
        names = [header if isinstance(header, str) else header[0] for header in headers]
        for row in rows:
            self.assertEqual(len(names), len(row))
        return [dict(zip(names, row)) for row in rows], source

    def test_both_layouts_and_a_second_user_are_read_once(self):
        _build(self.root / 'data/data' / PACKAGE / 'cash_money.db', [_payment('old')])
        _build(self.root / 'data/data' / PACKAGE / '1/cash_money.db', [_payment('new')])
        _build(self.root / 'data/user/0' / PACKAGE / '1/cash_money.db', [_payment('new')])
        _build(self.root / 'data/user/10' / PACKAGE / '1/cash_money.db', [_payment('other')])
        rows, source = self._run(cashApp.get_cashApp)
        self.assertEqual({('old', '', '0'), ('new', '1', '0'), ('other', '1', '10')},
                         {(row['Payment Token'], row['Database Folder'], row['Android User']) for row in rows})
        self.assertEqual(3, len(rows))
        self.assertEqual(3, len(source.split('\n')))

    def test_a_differing_copy_adds_only_its_own_rows(self):
        _build(self.root / 'data/data' / PACKAGE / '1/cash_money.db', [_payment('shared'), _payment('first')])
        _build(self.root / 'data/user/0' / PACKAGE / '1/cash_money.db', [_payment('shared'), _payment('second')])
        rows, source = self._run(cashApp.get_cashApp)
        self.assertEqual(['first', 'second', 'shared'], sorted(row['Payment Token'] for row in rows))
        self.assertEqual(2, len(source.split('\n')))
        self.assertEqual(1, len(self._run(cashApp.cashapp_account)[0]))
        self.assertEqual(4, len(self._run(cashApp.cashapp_instruments)[0]))

    def test_a_damaged_copy_does_not_stop_the_others(self):
        damaged = self.root / 'data/data' / PACKAGE / '1/cash_money.db'
        _build(damaged, [_payment(f'damaged-{number}') for number in range(500)])
        content = damaged.read_bytes()
        damaged.write_bytes(content[:len(content) // 2] + b'\xff' * (len(content) - len(content) // 2))
        _build(self.root / 'data/user/10' / PACKAGE / '1/cash_money.db', [_payment('kept')])
        with patch.object(cashApp, 'logfunc') as log:
            rows, _source = self._run(cashApp.get_cashApp)
        self.assertEqual(['kept'], [row['Payment Token'] for row in rows if row['Android User'] == '10'])
        self.assertTrue(any('only in part' in str(call) for call in log.call_args_list))

    def test_other_package_is_not_read(self):
        _build(self.root / 'data/data/com.other.cash/databases/cash_money.db', [_payment('other')])
        self.assertEqual([], self._run(cashApp.get_cashApp)[0])

    def test_database_opened_on_its_own(self):
        _build(self.root / 'cash_money.db', [_payment('alone')])
        with patch.object(EvidenceContext, 'get_files_found', lambda context: [str(context.root / 'cash_money.db')]):
            for function in (cashApp.get_cashApp, cashApp.cashapp_account, cashApp.cashapp_instruments):
                rows, _source = self._run(function)
                self.assertEqual({('', '')}, {(row['Database Folder'], row['Android User']) for row in rows})

    def test_payment_values(self):
        render_data = json.dumps({'note': 'Lunch', 'instrument': {'display_name': 'Test 0000'}})
        _build(self.root / 'data/data' / PACKAGE / 'cash_money.db', [
            _payment('usd', render_data=render_data), _payment('btc', 300, 'BTC'),
            _payment('unknown', recipient='C_gone', render_data='{broken'),
            _payment('list', render_data='[1]')])
        rows = {row['Payment Token']: row for row in self._run(cashApp.get_cashApp)[0]}
        self.assertEqual(4, len(rows))
        self.assertEqual(('12.50', 'USD', 1250, 'Lunch', 'Test 0000'), tuple(
            rows['usd'][name] for name in ('Transaction Amount', 'Currency', 'Amount (as stored)', 'Note',
                                           'Payment Instrument')))
        self.assertEqual(('', 300), (rows['btc']['Transaction Amount'], rows['btc']['Amount (as stored)']))
        self.assertEqual(('C_gone', None, ''), tuple(
            rows['unknown'][name] for name in ('Recipient ID', 'Recipient Display Name', 'Note')))
        self.assertEqual('2026-01-01T00:00:00+00:00', rows['usd']['Display Date'].isoformat())
        self.assertEqual('', rows['usd']['Refunded'])

    def test_account(self):
        _build(self.root / 'data/data' / PACKAGE / '1/cash_money.db', [])
        (row,), _source = self._run(cashApp.cashapp_account)
        self.assertEqual('SMS: 5550100 (verified); EMAIL: a@example.com', row['Aliases'])
        self.assertEqual('1 Test St, Town, 00000', row['Address'])
        self.assertEqual(('No', 'Yes'), (row['Verified Account'], row['Has Passcode']))

    def test_truncated_address_leaves_the_account(self):
        path = self.root / 'data/data' / PACKAGE / '1/cash_money.db'
        _build(path, [])
        db = sqlite3.connect(path)
        db.execute('UPDATE profile SET address = ?', (b'\x0d\x01',))  # a fixed32 field cut short
        db.commit()
        db.close()
        (row,), _source = self._run(cashApp.cashapp_account)
        self.assertEqual(('First Person', ''), (row['Name'], row['Address']))

    def test_instruments_with_and_without_issued_cards(self):
        _build(self.root / 'data/data' / PACKAGE / '1/cash_money.db', [])
        _build(self.root / 'data/user/10' / PACKAGE / '1/cash_money.db', [], cards=False)
        rows, _source = self._run(cashApp.cashapp_instruments)
        self.assertEqual({'0': 4, '10': 3}, {user: sum(row['Android User'] == user for row in rows)
                                             for user in ('0', '10')})
        self.assertEqual([('20.50', 'USD', 2050), ('', 'BTC', 300)] * 2, [
            (row['Balance'], row['Currency'], row['Balance (as stored)'])
            for row in rows if row['Type'] == 'CASH_BALANCE'])
        (issued,) = [row for row in rows if row['Stored In'] == 'issuedCard']
        self.assertEqual(('1111', 'Yes', 'No', 'Yes'), tuple(
            issued[name] for name in ('Last Digits', 'Enabled', 'Activated', 'Virtual')))


if __name__ == '__main__':
    unittest.main()
