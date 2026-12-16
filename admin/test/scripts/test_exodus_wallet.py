"""exodusWallet reads Exodus's RKStorage of every Android user.

The databases are synthetic, written by exodus_wallet_fixture.py, so no value comes from an
extraction. The cases are the display-unit conversion, the address-cache path forms (legacy,
asset-prefixed, multisig), every amount field and token of an account state, unspent outputs,
the app's own sent/received and status rules, from/to addresses built like Exodus's export, a
value kept in files/async-storage, a store under data/data and its data/user/0 view read once,
a second Android user, two differing views (shared rows once), a decoy package, a database
without catalystLocalStorage (a source, no rows), invalid UTF-8, a hot rollback journal (read
rolled back, evidence unchanged), an unreadable file (logged without its path) and the path
patterns.
"""
import fnmatch
import hashlib
import json
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from admin.test.scripts import exodus_wallet_fixture as fixture
from scripts.artifacts import exodusWallet as module

PACKAGE = fixture.PACKAGE
ACCOUNT_TAIL = (fixture.ACCOUNT, 'Synthetic Portfolio', 'exodus')
ADDRESS_HEADERS = ('Address', 'Asset', 'Derivation Path', 'Coin Type', 'Multisig Index', 'Synced',
                   'Wallet Account', 'Wallet Account Label', 'Wallet Account Source', 'Android User')
BALANCE_HEADERS = ('Chain', 'Field', 'Token', 'Amount', 'Unit', 'Stored Value', 'Wallet Account',
                   'Wallet Account Label', 'Wallet Account Source', 'Android User')
TX_HEADERS = ('Date', 'Chain', 'Asset', 'Type', 'Amount', 'Unit', 'Fee', 'Fee Unit', 'Fee Asset', 'From Addresses',
              'To Addresses', 'Own Addresses', 'Status', 'Confirmations', 'Error', 'Self Send', 'Tokens',
              'Transaction ID', 'Wallet Account', 'Wallet Account Label', 'Wallet Account Source', 'Android User')


def digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def names(headers):
    return tuple(h if isinstance(h, str) else h[0] for h in headers)


class Helpers(unittest.TestCase):

    def test_default_unit_is_the_last_with_the_highest_power(self):
        self.assertEqual(module.default_unit(fixture.SOL_UNITS), 'SOL')
        self.assertEqual(module.default_unit({'base': 0, 'A': 6, 'B': 6}), 'B')
        for units in (None, {}, {'a': 'x'}, {'a': True}, {'a': 1.5}):
            self.assertIsNone(module.default_unit(units), units)

    def test_in_default_unit_is_exact(self):
        self.assertEqual(module.in_default_unit('1250000000 Lamports', fixture.SOL_UNITS), ('1.25', 'SOL'))
        self.assertEqual(module.in_default_unit('1 wei', fixture.ETH_UNITS), ('0.000000000000000001', 'ETH'))
        self.assertEqual(module.in_default_unit('0.5 SOL', fixture.SOL_UNITS), ('0.5', 'SOL'))
        self.assertEqual(module.in_default_unit('-3 bits', fixture.BTC_UNITS), ('-0.000003', 'BTC'))
        big = str(2 ** 256 - 1)
        self.assertEqual(module.in_default_unit(f'{big} wei', fixture.ETH_UNITS)[0].replace('.', ''), big)
        self.assertEqual(module.in_default_unit('0 wei', fixture.ETH_UNITS), ('0', 'ETH'))
        for stored in ('12 parsecs', 'x SOL', 'NaN SOL', 'Infinity SOL', ''):
            self.assertIsNone(module.in_default_unit(stored, fixture.SOL_UNITS), stored)

    def test_out_of_range_values_are_left_as_stored(self):
        self.assertIsNone(module.in_default_unit('1e5000 SOL', fixture.SOL_UNITS))
        self.assertIsNone(module.in_default_unit('1 a', {'a': 0, 'b': 10 ** 9}))
        self.assertEqual(module.in_default_unit('1e900 Lamports', fixture.SOL_UNITS)[0], '1' + '0' * 891)
        for value in ('0001-01-01T00:00:00+01:00', '9999-12-31T23:59:59-01:00', '2026-01-01T00:00:00', 'x', 5, None):
            self.assertEqual(module._iso_date(value), '', value)  # pylint: disable=protected-access

    def test_unspent_outputs_are_summed_without_rounding(self):
        units = {'base': 0, 'BIG': 6}
        outputs = [{'value': f'{10 ** 40 + n} base'} for n in (1, 2)]
        node = {'t': 'utxocollection', 'v': {'v': {'a': {'utxos': outputs}}, 'u': units}}
        self.assertEqual(module.utxo_total(node), ('2' + '0' * 34 + '.000003', 'BIG', '2 unspent outputs'))

    def test_malformed_unspent_outputs_leave_amount_blank(self):
        units = fixture.BTC_UNITS
        good = {'utxos': [{'value': '1 BTC'}]}
        for value_map in (None, [], 'x', {'a': good, 'b': 'x'}, {'a': good, 'b': {'utxos': 'x'}},
                          {'a': good, 'b': {}}):
            node = {'t': 'utxocollection', 'v': {'v': value_map, 'u': units}}
            if value_map is None:
                del node['v']['v']
            self.assertEqual(module.utxo_total(node)[:2], ('', ''), value_map)
        for value_map in ({}, {'a': {'utxos': []}}):
            node = {'t': 'utxocollection', 'v': {'v': value_map, 'u': units}}
            self.assertEqual(module.utxo_total(node), ('0', 'BTC', '0 unspent outputs'), value_map)

    def test_overflow_name_matches_the_adapter(self):
        key = '!blockchain!!v1!!txs!exodus_0:bitcoin'
        expected = 'files/async-storage/blockchain/v1/txs/' + hashlib.sha256(b'exodus_0:bitcoin').hexdigest()[:20]
        self.assertEqual(module.overflow_name(key), expected)
        self.assertEqual(module.overflow_name(key), fixture.overflow_path(key))
        self.assertIsNone(module.overflow_name('plain'))

    def test_type_and_status_follow_the_app(self):
        self.assertEqual(module.tx_type({'coinAmount': '-1 BTC'}), 'Sent')
        self.assertEqual(module.tx_type({'coinAmount': '0 ETH', 'to': fixture.TOKEN_CONTRACT}), 'Sent')
        self.assertEqual(module.tx_type({'coinAmount': '1 ETH', 'selfSend': True}), 'Sent')
        self.assertEqual(module.tx_type({'coinAmount': '1 ETH'}), 'Received')
        self.assertEqual(module.tx_type({}), 'Received')
        self.assertEqual(module.tx_status({'error': 'x', 'confirmations': 5}), 'Failed')
        self.assertEqual(module.tx_status({'dropped': True, 'confirmations': 0}), 'Dropped')
        self.assertEqual(module.tx_status({'confirmations': 0}), 'Pending')
        self.assertEqual(module.tx_status({'confirmations': -1}), 'Pending')
        self.assertEqual(module.tx_status({}), 'Pending')
        self.assertEqual(module.tx_status({'confirmations': 2}), 'Confirmed')


class ExodusWallet(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _path(self, prefix, package=PACKAGE):
        path = self.root / prefix / package / 'databases' / 'RKStorage'
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _store(self, prefix, package=PACKAGE, **kwargs):
        path = self._path(prefix, package)
        overflow = fixture.build_database(str(path), **kwargs)
        return [str(path)] + ([overflow] if overflow else [])

    def _run(self, function, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, source = getattr(module, function).__wrapped__(context)
        return headers, rows, source, log

    def test_patterns_take_the_database_sidecars_and_overflow_files_only(self):
        for name, block in module.__artifacts_v2__.items():
            patterns = block['paths']
            hit = lambda path, patterns=patterns: any(fnmatch.fnmatchcase(path, p) for p in patterns)
            for suffix in ('', '-wal', '-shm', '-journal'):
                self.assertTrue(hit(f'root/data/data/{PACKAGE}/databases/RKStorage{suffix}'), name)
            self.assertTrue(hit(f'root/data/data/{PACKAGE}/files/async-storage/blockchain/v1/txs/abc'), name)
            for path in (f'root/data/data/{PACKAGE}/databases/other.db',
                         'root/data/data/com.example.decoy/databases/RKStorage',
                         f'root/data/data/{PACKAGE}/files/icons/a.svg',
                         f'root/data/data/{PACKAGE}/databases/rkstorage'):
                self.assertFalse(hit(path), path)

    def test_addresses(self):
        files = self._store('data/data')
        headers, rows, source, _ = self._run('exodus_wallet_addresses', files)
        self.assertEqual(names(headers), ADDRESS_HEADERS)
        self.assertEqual(len(rows), 6)
        by_address = {row[0]: row for row in rows}
        self.assertEqual(by_address[fixture.SOL][:6], (fixture.SOL, '', "m/44'/501'/0'/0/0", '501', '', 'true'))
        self.assertEqual(by_address[fixture.BTC][5], 'false')
        self.assertEqual(by_address[fixture.BASE][:4], (fixture.BASE, 'basemainnet', "m/44'/60'/0'/0/0", '60'))
        self.assertEqual(by_address[fixture.MULTISIG][1:5], ('bitcoin', "m/48'/0'/0'/2'/0/0", '0', '2'))
        self.assertEqual(by_address[fixture.ALGO][5], '')
        self.assertEqual(by_address[fixture.SOL][6:], ACCOUNT_TAIL + ('0',))
        self.assertEqual(source.split('\n'), [files[0]])  # the overflow file is not read for addresses

    def test_balances(self):
        headers, rows, _, log = self._run('exodus_wallet_balances', self._store('data/data'))
        self.assertEqual(names(headers), BALANCE_HEADERS)
        got = {(row[0], row[1], row[2]): row[3:6] for row in rows}
        self.assertEqual(got[('solana', 'balance', '')], ('1.25', 'SOL', '1250000000 Lamports'))
        self.assertEqual(got[('solana', 'rentExemptAmount', '')], ('0', 'SOL', '0 Lamports'))
        self.assertEqual(got[('solana', 'tokenBalances', 'usdcoin_solana')], ('2.5', 'USDC', '2500000 base'))
        self.assertEqual(got[('solana', 'tokenBalances', 'emptytoken_solana')], ('0', 'USDC', '0 base'))
        self.assertEqual(got[('ethereum', 'balance', '')], ('0.000000000000000001', 'ETH', '1 wei'))
        self.assertEqual(got[('bitcoin', 'utxos', '')], ('1.25050001', 'BTC', '3 unspent outputs'))
        self.assertEqual(got[('bitcoin', 'reservedUtxos', '')], ('0', 'BTC', '0 unspent outputs'))
        self.assertEqual(got[('odd', 'balance', '')], ('', '', '12 parsecs'))
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(row[6:] == ACCOUNT_TAIL + ('0',) for row in rows))
        self.assertIn('1 value(s)', ' '.join(str(c.args[0]) for c in log.call_args_list))  # the broken state

    def test_transactions(self):
        files = self._store('data/data')
        headers, rows, source, _ = self._run('exodus_wallet_transactions', files)
        self.assertEqual(headers[0], ('Date', 'datetime'))
        self.assertEqual(names(headers), TX_HEADERS)
        self.assertTrue(all(len(row) == len(TX_HEADERS) for row in rows))
        by_id = {row[TX_HEADERS.index('Transaction ID')]: dict(zip(TX_HEADERS, row)) for row in rows}
        self.assertEqual(len(by_id), 8)

        sent = by_id[fixture.txid(10)]
        self.assertEqual(sent['Date'], datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc))
        self.assertEqual((sent['Type'], sent['Amount'], sent['Unit']), ('Sent', '-0.1', 'BTC'))
        self.assertEqual((sent['Fee'], sent['Fee Unit'], sent['Fee Asset']), ('0.0001', 'BTC', 'bitcoin'))
        self.assertEqual(sent['To Addresses'], f'{fixture.BTC_OTHER} | {fixture.BTC_OTHER_2}')
        self.assertEqual(sent['Own Addresses'], fixture.BTC)
        self.assertEqual(sent['Status'], 'Confirmed')

        received = by_id[fixture.txid(11)]
        self.assertEqual((received['Type'], received['Status']), ('Received', 'Pending'))
        self.assertEqual(received['From Addresses'], f'{fixture.BTC_OTHER} | {fixture.BTC_OTHER_2}')
        self.assertEqual(received['To Addresses'], '')

        token_fee = by_id[fixture.txid(21)]
        self.assertEqual((token_fee['Type'], token_fee['Amount'], token_fee['Tokens']),
                         ('Sent', '0', 'usdcoin_ethereum'))
        self.assertEqual(token_fee['To Addresses'], fixture.TOKEN_CONTRACT)
        self.assertEqual((by_id[fixture.txid(22)]['Type'], by_id[fixture.txid(22)]['Self Send']), ('Sent', 'true'))
        self.assertEqual((by_id[fixture.txid(23)]['Status'], by_id[fixture.txid(23)]['Error']), ('Failed', 'Reverted'))
        self.assertEqual(by_id[fixture.txid(24)]['Status'], 'Dropped')

        kept_in_file = by_id[fixture.txid(30)]
        self.assertEqual((kept_in_file['Chain'], kept_in_file['Asset'], kept_in_file['Amount']),
                         ('usdcoin_ethereum', 'usdcoin_ethereum', '-25'))
        self.assertEqual(source.split('\n'), files)
        self.assertEqual(tuple(sent[h] for h in TX_HEADERS[-4:]), ACCOUNT_TAIL + ('0',))

    def test_missing_overflow_file_is_logged(self):
        files = self._store('data/data')
        _, rows, source, log = self._run('exodus_wallet_transactions', files[:1])
        self.assertNotIn(fixture.txid(30), {row[TX_HEADERS.index('Transaction ID')] for row in rows})
        self.assertIn('does not hold', ' '.join(str(c.args[0]) for c in log.call_args_list))
        self.assertEqual(source, files[0])

    def test_overflow_file_with_invalid_utf8_is_counted(self):
        files = self._store('data/data')
        raw = pathlib.Path(files[1]).read_bytes()
        damaged = fixture.EVM_OTHER[:-1].encode() + b'\xff'
        pathlib.Path(files[1]).write_bytes(raw.replace(fixture.EVM_OTHER.encode(), damaged))
        _, rows, _, log = self._run('exodus_wallet_transactions', files)
        to = {row[TX_HEADERS.index('Transaction ID')]: row[TX_HEADERS.index('To Addresses')] for row in rows}
        self.assertEqual(to[fixture.txid(30)], fixture.EVM_OTHER[:-1] + '\ufffd')
        self.assertIn('1 value(s) held invalid UTF-8', ' '.join(str(c.args[0]) for c in log.call_args_list))

    def test_oversized_and_unreadable_overflow_files_are_logged_apart(self):
        files = self._store('data/data')
        with mock.patch.object(module, '_MAX_FILE_BYTES', 10):
            _, rows, _, log = self._run('exodus_wallet_transactions', files)
        messages = ' '.join(str(c.args[0]) for c in log.call_args_list)
        self.assertNotIn(fixture.txid(30), {row[TX_HEADERS.index('Transaction ID')] for row in rows})
        self.assertIn('are in files larger than', messages)
        self.assertNotIn('does not hold', messages)
        overflow = pathlib.Path(files[1])
        overflow.unlink()
        overflow.mkdir()  # a path that exists but cannot be read as a file
        _, rows, _, log = self._run('exodus_wallet_transactions', files)
        messages = ' '.join(str(c.args[0]) for c in log.call_args_list)
        self.assertIn('are in files that could not be read', messages)
        self.assertNotIn('does not hold', messages)
        self.assertNotIn(str(self.root), messages)

    def test_transaction_entries_without_id_or_amount_are_skipped_and_counted(self):
        txs = {'bitcoin': [{}, {'txId': ' ', 'coinAmount': ''}, {'txId': None, 'date': '2026-01-01T00:00:00Z'},
                           fixture.make_tx(40, '2026-01-01T00:00:00Z', 'bitcoin', '1 BTC'),
                           {'coinAmount': '2 BTC'}]}
        files = self._store('data/data', rows=fixture.entries(txs=txs), overflow=False)
        _, rows, _, log = self._run('exodus_wallet_transactions', files)
        self.assertEqual(len(rows), 2)
        self.assertIn('3 value(s) or entries', ' '.join(str(c.args[0]) for c in log.call_args_list))

    def test_only_the_artifact_keys_leave_the_database(self):
        path = self._path('data/data')
        rows = fixture.entries() + [('!orders!orders', 'x'), ('!wallet!seedMetadata', 'y')]
        fixture.build_database(str(path), rows=rows, overflow=False)
        con = sqlite3.connect(path)
        con.execute("INSERT INTO catalystLocalStorage VALUES ('!analytics!damaged', CAST(? AS TEXT))", (b'\xff',))
        con.commit()
        fetched = []
        con.set_trace_callback(fetched.append)
        values, replaced, damaged = module._read_values(con, module.TXS)  # pylint: disable=protected-access
        con.close()
        self.assertEqual(set(values), {module.WALLET_ACCOUNTS} | {k for k, _ in rows if k.startswith(module.TXS)})
        self.assertEqual((replaced, damaged), (0, 0))  # the damaged analytics value is never fetched
        self.assertIn('WHERE', fetched[-1])

    def test_keys_with_invalid_utf8_are_skipped_and_counted(self):
        path = self._path('data/data')
        fixture.build_database(str(path), overflow=False)
        con = sqlite3.connect(path)
        log = json.dumps([fixture.make_tx(50, '2026-01-01T00:00:00Z', 'bitcoin', '1 BTC')])
        for bad in (b'\xff', b'\xfe'):
            con.execute('INSERT INTO catalystLocalStorage VALUES (CAST(? AS TEXT), ?)',
                        (module.TXS.encode() + b'exodus_0:' + bad, log))
        con.commit()
        con.close()
        _, rows, _, log_calls = self._run('exodus_wallet_transactions', [str(path)])
        self.assertNotIn(fixture.txid(50), {row[TX_HEADERS.index('Transaction ID')] for row in rows})
        self.assertIn('2 key(s) held invalid UTF-8', ' '.join(str(c.args[0]) for c in log_calls.call_args_list))

    def test_identical_databases_with_differing_overflow_files_keep_both(self):
        first = self._store('data/data')
        second = self._store('data/user/0')
        shutil.copyfile(first[0], second[0])  # the two databases are byte-identical
        extra = fixture.OVERFLOW_TXS + [fixture.make_tx(60, '2026-03-01T00:00:00Z', 'usdcoin_ethereum', '5 USDC')]
        pathlib.Path(second[1]).write_text(json.dumps(extra), encoding='utf-8')
        _, rows, source, _ = self._run('exodus_wallet_transactions', first + second)
        ids = [row[TX_HEADERS.index('Transaction ID')] for row in rows]
        self.assertEqual(ids.count(fixture.txid(30)), 1)
        self.assertEqual(ids.count(fixture.txid(60)), 1)
        self.assertEqual(len(ids), 9)
        self.assertIn(second[1], source.split('\n'))
        self.assertEqual(source.split('\n').count(first[0]), 1)

    def test_overflow_file_from_another_storage_view(self):
        database = self._store('data/data')[0]
        other = self._store('data/user/0')[1]
        _, rows, source, _ = self._run('exodus_wallet_transactions', [database, other])
        self.assertIn(fixture.txid(30), {row[TX_HEADERS.index('Transaction ID')] for row in rows})
        self.assertEqual(source.split('\n'), [database, other])

    def test_storage_views_and_users(self):
        second = fixture.entries(txs={'bitcoin': fixture.TXS['bitcoin'][:1]})
        files = self._store('data/data') + self._store('data/user/0') + self._store('data/user/10', rows=second)
        _, rows, source, _ = self._run('exodus_wallet_transactions', files)
        users = sorted(row[-1] for row in rows)
        self.assertEqual(users, ['0'] * 8 + ['10'] * 2)  # user 10: one bitcoin transaction and its overflow file
        self.assertEqual(len(source.split('\n')), 4)  # two databases, each with its own overflow file
        self.assertNotIn('/user/0/', source.replace('\\', '/'))

    def test_differing_views_report_shared_rows_once(self):
        txs = {'bitcoin': fixture.TXS['bitcoin'] + [fixture.make_tx(99, '2026-03-01T00:00:00Z', 'bitcoin', '1 BTC')]}
        files = self._store('data/data') + self._store('data/user/0', rows=fixture.entries(txs=txs))
        _, rows, source, _ = self._run('exodus_wallet_transactions', files)
        ids = [row[TX_HEADERS.index('Transaction ID')] for row in rows]
        self.assertEqual(len(ids), 9)
        self.assertEqual(ids.count(fixture.txid(99)), 1)
        self.assertEqual(ids.count(fixture.txid(10)), 1)
        self.assertEqual(len(source.split('\n')), 4)  # both views and the overflow file beside each

    def test_database_without_the_table_is_a_source_without_rows(self):
        path = self._path('data/data')
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE android_metadata (locale TEXT)')
        con.close()
        _, rows, source, log = self._run('exodus_wallet_addresses', [str(path)])
        self.assertEqual(rows, [])
        self.assertEqual(source, str(path))
        self.assertIn('no catalystLocalStorage table', log.call_args.args[0])

    def test_invalid_utf8_is_counted_and_rows_kept(self):
        path = self._path('data/data')
        fixture.build_database(str(path), overflow=False)
        con = sqlite3.connect(path)
        bad = json.dumps({"m/44'/501'/0'/0/0": {'synced': True, 'address': 'SYNTHETICX'}}).encode()
        con.execute('INSERT INTO catalystLocalStorage VALUES (?, CAST(? AS TEXT))',
                    ('!addressCache!!caches!exodus_1', bad.replace(b'X', b'\xff')))
        con.commit()
        con.close()
        _, rows, _, log = self._run('exodus_wallet_addresses', [str(path)])
        self.assertIn('SYNTHETIC�', {row[0] for row in rows})
        self.assertIn('1 value(s) held invalid UTF-8', ' '.join(str(c.args[0]) for c in log.call_args_list))

    def test_hot_journal_is_rolled_back_and_evidence_unchanged(self):
        source_db = self.root / 'source.db'
        filler = [(f'!marketHistory!synthetic{n}', json.dumps('x' * 300)) for n in range(600)]
        fixture.build_database(str(source_db), rows=fixture.entries() + filler, overflow=False)
        target = self._path('data/data')
        con = sqlite3.connect(source_db)
        con.isolation_level = None
        con.execute('PRAGMA cache_size=1')
        con.execute('BEGIN IMMEDIATE')
        con.execute("UPDATE catalystLocalStorage SET value = '[]' WHERE key LIKE '!blockchain!!v1!!txs!%'")
        con.execute("UPDATE catalystLocalStorage SET value = value || ' ' WHERE key LIKE '!marketHistory!%'")
        shutil.copyfile(source_db, target)
        shutil.copyfile(f'{source_db}-journal', f'{target}-journal')
        con.execute('COMMIT')
        con.close()
        before = digest(target), digest(f'{target}-journal')
        with mock.patch('scripts.sqlite_journal.logfunc') as journal_log:
            _, rows, _, _ = self._run('exodus_wallet_transactions', [str(target), f'{target}-journal'])
        self.assertEqual(len(rows), 7)
        self.assertIn('rolled it back', journal_log.call_args.args[0])
        self.assertEqual((digest(target), digest(f'{target}-journal')), before)

    def test_unreadable_file_is_logged_without_its_path(self):
        path = self._path('data/data')
        path.write_bytes(b'SQLite format 3\x00' + b'\xff' * 2000)
        _, rows, source, log = self._run('exodus_wallet_balances', [str(path)])
        self.assertEqual(rows, [])
        self.assertEqual(source, '')
        message = ' '.join(str(call.args[0]) for call in log.call_args_list)
        self.assertIn('not read', message)
        self.assertNotIn(str(self.root), message)


if __name__ == '__main__':
    unittest.main()
