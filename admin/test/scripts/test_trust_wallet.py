"""trustWallet reads TrustSDK.db of every Android user.

The databases are synthetic, written by trust_wallet_fixture.py, so no value comes from an
extraction. The cases are the balance scaling and the named non-ASCII characters, a store under
data/data and its data/user/0 view read once, a second Android user under data/user/10, two views
of one store that differ (rows they share once), a wallet id with none or two candidates, the last
increase taken only from that wallet's valid times, AssetInfo with a column missing, rows without an
asset id kept apart, an infinite time, zero balances in any form, an Asset Type of 0, a
database with no AssetAccount table (a source, no rows), a hot rollback journal (read rolled back,
listed as a source after its database, evidence unchanged), an unreadable file (logged without its path) and the path pattern.
"""
import fnmatch
import hashlib
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from admin.test.scripts import trust_wallet_fixture as fixture
from scripts.artifacts import trustWallet as module

PACKAGE = fixture.PACKAGE
HEADERS = ('Updated', 'Last Balance Increase', 'Android User', 'Address', 'Asset Name', 'Symbol', 'Asset Type',
           'Available Balance', 'Available Balance (smallest unit)', 'Other Balances', 'Asset ID', 'Wallet ID',
           'Non-ASCII Characters in Name or Symbol', 'isAddedManually (as stored)', 'isEnabled (as stored)')


def column(name):
    return HEADERS.index(name)


def digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


class Helpers(unittest.TestCase):

    def test_scaled_is_exact(self):
        self.assertEqual(module.scaled('2500000000000000000', 18), '2.5')
        self.assertEqual(module.scaled(12000000, 6), '12')
        self.assertEqual(module.scaled('1', 18), '0.000000000000000001')
        uint256 = str(2 ** 256 - 1)
        self.assertEqual(module.scaled(uint256, 6).replace('.', ''), uint256)
        self.assertEqual(module.scaled(uint256, 0), uint256)

    def test_scaled_leaves_what_it_cannot_scale(self):
        self.assertEqual(module.scaled('1000', None), '1000')
        self.assertEqual(module.scaled('1000', 'x'), '1000')
        self.assertEqual(module.scaled('1000', -2), '1000')
        self.assertEqual(module.scaled('1000', 256), '1000')
        self.assertEqual(module.scaled('1.5', 6), '1.5')
        self.assertEqual(module.scaled(None, 6), '')
        self.assertEqual(module.scaled('  ', 6), '')
        self.assertEqual(module.scaled('0', 18), '0')

    def test_fractional_or_odd_decimals_are_not_rounded(self):
        for decimals in (2.5, -0.5, float('inf'), float('nan'), True, '2.5', '1e3', b'2', ''):
            self.assertEqual(module.scaled('1000', decimals), '1000', repr(decimals))
        self.assertEqual(module.scaled('1000', 2.0), '10')
        self.assertEqual(module.scaled('1000', ' 2 '), '10')

    def test_non_ascii_names_each_character_once(self):
        self.assertEqual(module.non_ascii('USDC', 'USDC'), '')
        self.assertEqual(module.non_ascii(fixture.LOOKALIKE, fixture.LOOKALIKE),
                         'U+0421 CYRILLIC CAPITAL LETTER ES')
        self.assertEqual(module.non_ascii(None, ''), '')

    def test_ms_to_utc(self):
        self.assertEqual(module.ms_to_utc(fixture.T0 + 1), datetime(2026, 1, 1, 0, 0, 0, 1000, tzinfo=timezone.utc))
        for value in (None, '', 0, -5, 'x', 10 ** 30, float('inf'), float('-inf'), float('nan')):
            self.assertEqual(module.ms_to_utc(value), '', value)


class TrustWalletAccounts(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _path(self, prefix, package=PACKAGE):
        path = self.root / prefix / package / 'databases' / 'TrustSDK.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _store(self, prefix, **kwargs):
        path = self._path(prefix)
        fixture.build_database(str(path), **kwargs)
        return str(path)

    def _run(self, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, source = module.trust_wallet_accounts.__wrapped__(context)
        return headers, rows, source, log

    def test_pattern_takes_the_database_and_its_sidecars_only(self):
        (pattern,) = module.__artifacts_v2__['trust_wallet_accounts']['paths']
        for suffix in ('', '-wal', '-shm', '-journal'):
            self.assertTrue(fnmatch.fnmatchcase(f'root/data/data/{PACKAGE}/databases/TrustSDK.db{suffix}', pattern))
        for path in (f'root/data/data/{PACKAGE}/databases/other.db',
                     'root/data/data/com.example.decoy/databases/TrustSDK.db',
                     f'root/data/data/{PACKAGE}/databases/trustsdk.db'):
            self.assertFalse(fnmatch.fnmatchcase(path, pattern), path)

    def test_rows(self):
        headers, rows, source, _ = self._run([self._store('data/data')])
        self.assertEqual(headers[0], ('Updated', 'datetime'))
        self.assertEqual(headers[1], ('Last Balance Increase', 'datetime'))
        self.assertEqual(tuple(h if isinstance(h, str) else h[0] for h in headers), HEADERS)
        self.assertEqual(len(rows), len(fixture.ASSET_ACCOUNT))
        self.assertTrue(all(len(row) == len(HEADERS) for row in rows))
        by_asset = {row[column('Asset ID')]: row for row in rows}

        eth = by_asset['c60']
        self.assertEqual(eth[column('Available Balance')], '2.5')
        self.assertEqual(eth[column('Available Balance (smallest unit)')], '2500000000000000000')
        self.assertEqual(eth[column('Other Balances')], '')  # stakedBalance '0' and NULLs are left out
        self.assertEqual(eth[column('Updated')], module.ms_to_utc(fixture.T0 + 1000))
        self.assertEqual(eth[column('Last Balance Increase')], '')
        self.assertEqual(eth[column('Android User')], '0')
        self.assertEqual(eth[column('Wallet ID')], fixture.WALLET)

        token = by_asset[fixture.TOKEN]
        self.assertEqual(token[column('Asset Name')], fixture.LOOKALIKE)
        self.assertEqual(token[column('Non-ASCII Characters in Name or Symbol')],
                         'U+0421 CYRILLIC CAPITAL LETTER ES')
        self.assertEqual(token[column('Asset Type')], 'ERC20')
        self.assertEqual(token[column('Last Balance Increase')], module.ms_to_utc(fixture.T0 + 900))

        tron = by_asset['c195']
        self.assertEqual(tron[column('Available Balance')], '12')
        self.assertEqual(tron[column('Other Balances')],
                         'frozenBalance: 5; energyBalance: 420; bandwidthBalance: 600')

        no_info = by_asset['c501']
        self.assertEqual(no_info[column('Asset Name')], '')
        self.assertEqual(no_info[column('Available Balance')], '1000')
        self.assertEqual(no_info[column('Updated')], '')
        self.assertEqual(source.split('\n'), [str(self._path('data/data'))])

    def test_storage_views_and_users(self):
        files = [self._store('data/data'), self._store('data/user/0'),
                 self._store('data/user/10', accounts=fixture.ASSET_ACCOUNT[:2])]
        _, rows, source, _ = self._run(files)
        users = sorted(row[column('Android User')] for row in rows)
        self.assertEqual(users, ['0'] * len(fixture.ASSET_ACCOUNT) + ['10'] * 2)
        self.assertEqual(len(source.split('\n')), 2)
        self.assertNotIn('/user/0/', source.replace('\\', '/'))

    def test_differing_views_report_shared_rows_once(self):
        extra = ('c2', 'SYNTHETICLITECOIN', '5', fixture.T0, None, None, None, None)
        files = [self._store('data/data'), self._store('data/user/0', extra_accounts=(extra,))]
        _, rows, source, _ = self._run(files)
        self.assertEqual(len(rows), len(fixture.ASSET_ACCOUNT) + 1)
        self.assertEqual(sum(row[column('Asset ID')] == 'c2' for row in rows), 1)
        self.assertEqual(len(source.split('\n')), 2)

    def test_wallet_id_only_when_one(self):
        for wallets in ((), ('synthetic-wallet-0001', 'synthetic-wallet-0002')):
            folder = f'data/user/{len(wallets) + 20}'
            _, rows, _, _ = self._run([self._store(folder, wallets=wallets)])
            self.assertEqual({row[column('Wallet ID')] for row in rows}, {''}, wallets)
            self.assertEqual({row[column('Last Balance Increase')] for row in rows}, {''}, wallets)

    def test_last_increase_only_from_the_wallets_own_rows(self):
        path = self._store('data/data')
        con = sqlite3.connect(path)
        con.executemany('INSERT INTO StablecoinBalanceChange VALUES (?, ?, ?)',
                        [(fixture.TOKEN, None, fixture.T0 + 5000), (fixture.TOKEN, '', fixture.T0 + 6000)])
        con.commit()
        con.close()
        _, rows, _, _ = self._run([path])
        token = next(row for row in rows if row[column('Asset ID')] == fixture.TOKEN)
        # newer rows with no wallet id leave the wallet id resolved and are not attributed to it
        self.assertEqual(token[column('Wallet ID')], fixture.WALLET)
        self.assertEqual(token[column('Last Balance Increase')], module.ms_to_utc(fixture.T0 + 900))

    def test_last_increase_skips_values_that_are_not_times(self):
        path = self._store('data/data')
        con = sqlite3.connect(path)
        con.executemany('INSERT INTO StablecoinBalanceChange VALUES (?, ?, ?)',
                        [(fixture.TOKEN, fixture.WALLET, 'unknown'), (fixture.TOKEN, fixture.WALLET, float('inf')),
                         (None, fixture.WALLET, fixture.T0 + 9000)])
        con.commit()
        con.close()
        _, rows, _, _ = self._run([path])
        token = next(row for row in rows if row[column('Asset ID')] == fixture.TOKEN)
        self.assertEqual(token[column('Last Balance Increase')], module.ms_to_utc(fixture.T0 + 900))

    def test_an_infinite_time_leaves_the_cell_blank_and_keeps_the_rows(self):
        path = self._store('data/data', extra_accounts=[('c2', 'SYNTHETICLITECOIN', '5', float('inf'),
                                                         None, None, None, None)])
        _, rows, _, _ = self._run([path])
        self.assertEqual(len(rows), len(fixture.ASSET_ACCOUNT) + 1)
        self.assertEqual(next(row for row in rows if row[column('Asset ID')] == 'c2')[column('Updated')], '')

    def test_rows_without_an_asset_id_are_not_matched_to_each_other(self):
        path = self._store('data/data', extra_accounts=[(None, 'SYNTHETICNOASSET', '1000', fixture.T0,
                                                         None, None, None, None)])
        con = sqlite3.connect(path)
        con.execute("INSERT INTO AssetInfo VALUES (NULL, 'Unrelated', 'UNR', 2, 'coin')")
        con.commit()
        con.close()
        _, rows, _, _ = self._run([path])
        row = next(row for row in rows if row[column('Address')] == 'SYNTHETICNOASSET')
        self.assertEqual((row[column('Asset Name')], row[column('Symbol')], row[column('Available Balance')]),
                         ('', '', '1000'))

    def test_zero_balances_in_any_form_are_left_out_and_type_zero_is_kept(self):
        extra = [('c3', 'SYNTHETICZERO1', '1', fixture.T0, 0.0, '000', None, None),
                 ('c4', 'SYNTHETICZERO2', '1', fixture.T0, ' 0.00 ', 0, None, None),
                 ('c5', 'SYNTHETICODD', '1', fixture.T0, 'n/a', None, None, None)]
        path = self._store('data/data', extra_accounts=extra)
        con = sqlite3.connect(path)
        con.executemany('INSERT INTO AssetInfo VALUES (?, ?, ?, ?, ?)',
                        [('c3', 'Zero', 'ZRO', 2, 0), ('c4', 'Zero2', 'ZR2', 2, None), ('c5', 'Odd', 'ODD', 2, '0')])
        con.commit()
        con.close()
        _, rows, _, _ = self._run([path])
        by_asset = {row[column('Asset ID')]: row for row in rows}
        self.assertEqual(by_asset['c3'][column('Other Balances')], '')
        self.assertEqual(by_asset['c4'][column('Other Balances')], '')
        self.assertEqual(by_asset['c5'][column('Other Balances')], 'frozenBalance: n/a')
        self.assertEqual((by_asset['c3'][column('Asset Type')], by_asset['c4'][column('Asset Type')],
                          by_asset['c5'][column('Asset Type')]), ('0', '', '0'))

    def test_added_manually_and_enabled_for_the_wallet_only(self):
        _, rows, _, _ = self._run([self._store('data/data')])
        by_asset = {row[column('Asset ID')]: row for row in rows}
        pick = lambda asset: (by_asset[asset][column('isAddedManually (as stored)')],  # noqa: E731
                              by_asset[asset][column('isEnabled (as stored)')])
        self.assertEqual((pick('c60'), pick(fixture.TOKEN), pick('c195')), (('0', '1'), ('1', '0'), ('', '')))
        _, rows, _, _ = self._run([self._store('data/user/20', wallets=('w-1', 'w-2'))])
        self.assertEqual({(row[column('isAddedManually (as stored)')], row[column('isEnabled (as stored)')])
                          for row in rows}, {('', '')})

    def test_asset_info_columns_are_read_one_by_one(self):
        path = self._path('data/data')
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE AssetInfo (assetID, symbol, decimals)')
        con.execute("INSERT INTO AssetInfo VALUES ('c60', 'ETH', 18)")
        con.execute(f'CREATE TABLE AssetAccount ({", ".join(fixture.ACCOUNT_COLUMNS)})')
        con.execute('INSERT INTO AssetAccount VALUES (?, ?, ?, ?, ?, ?, ?, ?)', fixture.ASSET_ACCOUNT[0])
        con.commit()
        con.close()
        _, rows, _, _ = self._run([str(path)])
        (row,) = rows
        self.assertEqual((row[column('Asset Name')], row[column('Symbol')], row[column('Asset Type')]), ('', 'ETH', ''))
        self.assertEqual(row[column('Available Balance')], '2.5')

    def test_database_without_asset_account_is_a_source_without_rows(self):
        path = self._path('data/data')
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE AssetInfo (assetID, name, symbol, decimals)')
        con.close()
        _, rows, source, log = self._run([str(path)])
        self.assertEqual(rows, [])
        self.assertEqual(source, str(path))
        self.assertIn('no AssetAccount table', log.call_args.args[0])

    def test_hot_journal_is_rolled_back_and_evidence_unchanged(self):
        source_db = self.root / 'source.db'
        many = [(f'c{n}', f'SYNTHETIC{n:05}' + 'x' * 200, '100', fixture.T0, None, None, None, None)
                for n in range(1000, 1400)]
        fixture.build_database(str(source_db), extra_accounts=many)
        target = self._path('data/data')
        con = sqlite3.connect(source_db)
        con.isolation_level = None
        con.execute('PRAGMA cache_size=1')
        con.execute('BEGIN IMMEDIATE')
        con.execute("UPDATE AssetAccount SET availableBalance = '999'")
        shutil.copyfile(source_db, target)
        shutil.copyfile(f'{source_db}-journal', f'{target}-journal')
        con.execute('COMMIT')
        con.close()
        before = digest(target), digest(f'{target}-journal')
        with mock.patch('scripts.sqlite_journal.logfunc') as journal_log:
            _, rows, source, _ = self._run([str(target), f'{target}-journal'])
        self.assertEqual(source.split('\n'), [str(target), f'{target}-journal'])
        self.assertEqual(len(rows), len(fixture.ASSET_ACCOUNT) + len(many))
        self.assertNotIn('999', {row[column('Available Balance (smallest unit)')] for row in rows})
        self.assertIn('rolled it back', journal_log.call_args.args[0])
        self.assertEqual((digest(target), digest(f'{target}-journal')), before)

    def test_unreadable_file_is_logged_without_its_path(self):
        path = self._path('data/data')
        path.write_bytes(b'SQLite format 3\x00' + b'\xff' * 2000)
        _, rows, source, log = self._run([str(path)])
        self.assertEqual(rows, [])
        self.assertEqual(source, '')
        message = ' '.join(str(call.args[0]) for call in log.call_args_list)
        self.assertIn('not read', message)
        self.assertNotIn(str(self.root), message)


if __name__ == '__main__':
    unittest.main()
