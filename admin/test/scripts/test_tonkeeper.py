"""tonkeeper reads databases/account, backup, dapps and events.db of every Android user.

The databases are synthetic, written by tonkeeper_fixture.py, so no value comes from an
extraction. The expected addresses come from @ton/ton and @ton/core, not from the parser.
The cases are the v5R1 address on mainnet and testnet, no address for another version, a
Multichain wallet, a type the app does not define or a key that is not 32 bytes, malformed stored
numbers, the label name, empty and missing tables and columns, every backup database read as a source,
no friendly address on an unknown network, the version 4 wallet id, a malformed backup date,
the spam events of events.db (and its events table never read), the stored codes named,
the latest backup record of the same Android user only, the earlier and the version 4 dapps
layouts, the key_pair column never reported, storage views and users, a hot rollback journal
(rolled back, and listed as a source for every database each artifact reads),
an unreadable file and the path patterns.
"""
import fnmatch
import hashlib
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from admin.test.scripts import tonkeeper_fixture as fixture
from scripts.artifacts import tonkeeper as module

PACKAGE = fixture.PACKAGE
WALLET_HEADERS = ('Backup Recorded', 'Android User', 'Wallet Name', 'Address (derived)', 'Raw Address (derived)',
                  'Public Key', 'Wallet Version', 'Wallet Type', 'Wallet ID', 'Backup Source')
DAPP_HEADERS = ('Connected', 'Android User', 'dApp Name', 'dApp URL', 'Wallet Address (derived)', 'Raw Address',
                'Wallet ID',
                'Network', 'Connection Type', 'Provider', 'Client ID')
SPAM_HEADERS = ('Event Time', 'Android User', 'Account', 'Network', 'Scam per TonAPI', 'Action Type', 'Status',
                'Description', 'Value', 'Sender', 'Recipient', 'Amount (smallest unit)', 'Asset', 'Jetton Address',
                'Comment', 'Event ID', 'In Progress')


def digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


class Helpers(unittest.TestCase):

    def test_v5r1_address_matches_an_independent_implementation(self):
        for (key, network), (raw, friendly) in fixture.KNOWN_ADDRESSES.items():
            account = module.v5r1_account_id(key, network)
            self.assertEqual(f'0:{account.hex()}', raw)
            self.assertEqual(module.friendly_address(account, testnet=network == module.TESTNET), friendly)

    def test_v5r1_address_needs_a_32_byte_key(self):
        for key in (None, '', b'\x00' * 31, b'\x00' * 33, 'a' * 32):
            self.assertIsNone(module.v5r1_account_id(key), repr(key))

    def test_parse_raw_address(self):
        raw = fixture.KNOWN_ADDRESSES[(fixture.KEY_ZERO, -239)][0]
        self.assertEqual(module.parse_raw_address(raw), (0, bytes.fromhex(raw[2:])))
        self.assertEqual(module.parse_raw_address('-1:' + 'ab' * 32)[0], -1)
        for text in (None, '', '0:abcd', 'x:' + 'ab' * 32, '0:' + 'zz' * 32, '999:' + 'ab' * 32, 'ab' * 32,
                     '0:' + 'ab' * 31 + '  ', '0:' + 'ab' * 31 + ' a', '0: ' + 'ab' * 31 + 'a'):
            self.assertIsNone(module.parse_raw_address(text), repr(text))

    def test_label_name(self):
        self.assertEqual(module.label_name(fixture.parcel_label('Wallet é\U0001f600')), 'Wallet é\U0001f600')
        self.assertEqual(module.label_name(fixture.parcel_label('')), '')
        for blob in (None, b'', b'\x01', struct_length(-1), struct_length(5000), struct_length(4) + b'ab'):
            self.assertEqual(module.label_name(blob), '', repr(blob))

    def test_int_refuses_what_int_cannot_read(self):
        for value in ('--5', '\u00b2', '5-', '1e3', '', ' ', '0x10', 2.5, float('nan'), float('inf'), True, b'5', None):
            self.assertIsNone(module._int(value), repr(value))  # pylint: disable=protected-access
        for value, number in ((' 7 ', 7), ('+5', 5), ('-3', -3), (4.0, 4), (9, 9)):
            self.assertEqual(module._int(value), number, repr(value))  # pylint: disable=protected-access

    def test_named(self):
        self.assertEqual(module._named('5', module.VERSIONS), 'v5R1 (5)')  # pylint: disable=protected-access
        self.assertEqual(module._named(9, module.TYPES), 'Multichain (9)')  # pylint: disable=protected-access
        self.assertEqual(module._named('77', module.VERSIONS), '77')  # pylint: disable=protected-access
        self.assertEqual(module._named(2.5, module.TYPES), '2.5')  # pylint: disable=protected-access
        self.assertEqual(module._named(None, module.TYPES), '')  # pylint: disable=protected-access


def struct_length(value):
    return value.to_bytes(4, 'little', signed=True)


class TonkeeperArtifacts(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)

    def _path(self, prefix, name, package=PACKAGE):
        path = self.root / prefix / package / 'databases' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _stores(self, prefix='data/data', dapps=fixture.build_dapps_v3, **kwargs):
        files = []
        for name, builder in (('account', fixture.build_account), ('backup', fixture.build_backup),
                              ('dapps', dapps)):
            path = self._path(prefix, name)
            builder(str(path), **kwargs.get(name, {}))
            files.append(str(path))
        return files

    def _run(self, function, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, source = function.__wrapped__(context)
        return headers, rows, source, log

    @staticmethod
    def _names(headers):
        return tuple(h if isinstance(h, str) else h[0] for h in headers)

    def test_patterns(self):
        wallets = module.__artifacts_v2__['tonkeeper_wallets']['paths']
        dapps = module.__artifacts_v2__['tonkeeper_dapp_connections']['paths']
        for name in ('account', 'account-journal', 'account-wal', 'backup', 'backup-shm'):
            self.assertTrue(any(fnmatch.fnmatchcase(f'root/data/data/{PACKAGE}/databases/{name}', p) for p in wallets))
        self.assertTrue(fnmatch.fnmatchcase(f'root/data/user/999/{PACKAGE}/databases/dapps-wal', dapps[0]))
        for path in ('root/data/data/com.example.decoy/databases/account', f'root/data/data/{PACKAGE}/files/dapps'):
            self.assertFalse(any(fnmatch.fnmatchcase(path, p) for p in wallets + dapps), path)

    def test_wallets(self):
        headers, rows, source, _ = self._run(module.tonkeeper_wallets, self._stores())
        self.assertEqual(self._names(headers), WALLET_HEADERS)
        self.assertEqual(headers[0], ('Backup Recorded', 'datetime'))
        by_id = {row[WALLET_HEADERS.index('Wallet ID')]: dict(zip(WALLET_HEADERS, row)) for row in rows}
        self.assertEqual(set(by_id), {w[0] for w in fixture.WALLETS})

        main = by_id['wallet-default']
        raw, friendly = fixture.KNOWN_ADDRESSES[(fixture.KEY_ZERO, -239)]
        self.assertEqual((main['Address (derived)'], main['Raw Address (derived)']), (friendly, raw))
        self.assertEqual((main['Wallet Name'], main['Wallet Version'], main['Wallet Type']),
                         ('Main', 'v5R1 (5)', 'Default (0)'))
        self.assertEqual(main['Public Key'], fixture.KEY_ZERO.hex())
        self.assertEqual(main['Backup Recorded'], module._utc(fixture.T0_MS + 5000, 'milliseconds'))  # pylint: disable=protected-access
        self.assertEqual((main['Backup Source'], main['Android User']), ('LOCAL', '0'))

        test = by_id['wallet-testnet']
        self.assertEqual((test['Address (derived)'], test['Raw Address (derived)']),
                         fixture.KNOWN_ADDRESSES[(fixture.KEY_ONES, -3)][::-1])
        self.assertEqual(test['Wallet Type'], 'Testnet (2)')

        for wallet_id in ('wallet-v4', 'wallet-multichain', 'wallet-unknown'):
            self.assertEqual((by_id[wallet_id]['Address (derived)'], by_id[wallet_id]['Raw Address (derived)']), ('', ''), wallet_id)
            self.assertEqual(by_id[wallet_id]['Backup Recorded'], '', wallet_id)
        self.assertEqual(by_id['wallet-v4']['Wallet Version'], 'v4R2 (0)')
        self.assertEqual((by_id['wallet-unknown']['Wallet Version'], by_id['wallet-unknown']['Wallet Type']),
                         ('77', '42'))
        self.assertEqual(by_id['wallet-unknown']['Wallet Name'], '')
        self.assertEqual(source.split('\n'), [str(self._path('data/data', 'account')),
                                              str(self._path('data/data', 'backup'))])

    def test_malformed_stored_numbers_do_not_stop_the_artifact(self):
        wallets = fixture.WALLETS + (('wallet-odd', fixture.KEY_ZERO, '\u00b2', '--5', fixture.parcel_label('Odd')),)
        files = self._stores(account={'wallets': wallets})
        _, rows, _, _ = self._run(module.tonkeeper_wallets, files)
        self.assertEqual(len(rows), len(wallets))
        odd = next(dict(zip(WALLET_HEADERS, row)) for row in rows if row[8] == 'wallet-odd')
        self.assertEqual((odd['Address (derived)'], odd['Wallet Version'], odd['Wallet Type']), ('', '--5', '\u00b2'))

    def test_no_address_without_a_type_the_app_defines(self):
        wallets = (('wallet-null-type', fixture.KEY_ZERO, None, '5', fixture.parcel_label('A')),
                   ('wallet-odd-type', fixture.KEY_ZERO, 8, '5', fixture.parcel_label('B')))
        path = self._path('data/data', 'account')
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE wallet (id TEXT PRIMARY KEY, public_key BLOB, version TEXT, label BLOB)')
        con.execute("INSERT INTO wallet VALUES ('wallet-no-type-column', ?, '5', ?)",
                    (fixture.KEY_ZERO, fixture.parcel_label('C')))
        con.commit()
        con.close()
        _, rows, _, _ = self._run(module.tonkeeper_wallets, [str(path)])
        self.assertEqual([(row[8], row[3], row[4]) for row in rows], [('wallet-no-type-column', '', '')])
        _, rows, _, _ = self._run(module.tonkeeper_wallets, self._stores('data/user/10', account={'wallets': wallets}))
        self.assertEqual({row[8]: (row[3], row[4]) for row in rows},
                         {'wallet-null-type': ('', ''), 'wallet-odd-type': ('', '')})

    def test_every_backup_database_read_is_a_source(self):
        files = self._stores(backup={'backups': ((fixture.T0_MS, 'wallet-elsewhere', 'LOCAL'),)})
        files += self._stores('data/user/10', backup={'backups': ()})
        _, rows, source, _ = self._run(module.tonkeeper_wallets, files)
        self.assertEqual({row[0] for row in rows}, {''})
        self.assertTrue({str(self._path('data/data', 'backup')), str(self._path('data/user/10', 'backup'))}
                        <= set(source.split('\n')))

    def test_a_malformed_backup_date_neither_wins_nor_lends_its_source(self):
        backups = ((fixture.T0_MS, 'wallet-default', 'LOCAL'), (10 ** 17, 'wallet-default', 'BAD'),
                   ('not a date', 'wallet-default', 'WORSE'))
        _, rows, _, _ = self._run(module.tonkeeper_wallets, self._stores(backup={'backups': backups}))
        main = next(dict(zip(WALLET_HEADERS, row)) for row in rows if row[8] == 'wallet-default')
        self.assertEqual((main['Backup Recorded'], main['Backup Source']),
                         (module._utc(fixture.T0_MS, 'milliseconds'), 'LOCAL'))  # pylint: disable=protected-access

    def test_backups_belong_to_their_own_android_user(self):
        files = self._stores('data/data', backup={'backups': ()})
        files += self._stores('data/user/10', account={'wallets': fixture.WALLETS[:1]})
        _, rows, _, _ = self._run(module.tonkeeper_wallets, files)
        dated = {(row[1], row[8]): row[0] for row in rows if row[8] == 'wallet-default'}
        self.assertEqual(dated[('0', 'wallet-default')], '')
        self.assertEqual(dated[('10', 'wallet-default')], module._utc(fixture.T0_MS + 5000, 'milliseconds'))  # pylint: disable=protected-access

    def test_storage_views_and_users(self):
        files = self._stores('data/data') + self._stores('data/user/0') \
            + self._stores('data/user/999', account={'wallets': fixture.WALLETS[:2]})
        _, rows, source, _ = self._run(module.tonkeeper_wallets, files)
        users = sorted(row[1] for row in rows)
        self.assertEqual(users, ['0'] * len(fixture.WALLETS) + ['999'] * 2)
        self.assertNotIn('/user/0/', source.replace('\\', '/'))
        _, rows, _, _ = self._run(module.tonkeeper_dapp_connections, files)
        self.assertEqual(sorted(row[1] for row in rows), ['0', '0', '999', '999'])

    def test_dapps_earlier_layout(self):
        headers, rows, source, _ = self._run(module.tonkeeper_dapp_connections, self._stores())
        self.assertEqual(self._names(headers), DAPP_HEADERS)
        self.assertEqual(len(rows), 2)
        first, second = (dict(zip(DAPP_HEADERS, row)) for row in rows)
        raw, friendly = fixture.KNOWN_ADDRESSES[(fixture.KEY_ZERO, -239)]
        self.assertEqual((first['Raw Address'], first['Wallet Address (derived)']), (raw, friendly))
        self.assertEqual((first['dApp Name'], first['dApp URL']), ('Example dApp', fixture.DAPP_URL))
        self.assertEqual((first['Network'], first['Connection Type'], first['Provider']),
                         ('mainnet (-239)', 'Internal (1)', ''))
        self.assertEqual(first['Connected'], module._utc(fixture.T0_SECONDS + 60, 'seconds'))  # pylint: disable=protected-access
        self.assertEqual(first['Client ID'], 'aa' * 32)
        self.assertEqual(second['Wallet Address (derived)'], fixture.KNOWN_ADDRESSES[(fixture.KEY_ONES, -3)][1])
        self.assertEqual((second['Network'], second['Connection Type'], second['dApp Name']),
                         ('testnet (-3)', 'External (2)', ''))
        self.assertEqual(source, str(self._path('data/data', 'dapps')))

    def test_dapps_version_4_layout_never_reports_the_key_pair(self):
        files = self._stores(dapps=fixture.build_dapps_v4)
        _, rows, _, _ = self._run(module.tonkeeper_dapp_connections, files)
        self.assertEqual(len(rows), 2)
        values = next(dict(zip(DAPP_HEADERS, row)) for row in rows if row[10] == 'cc' * 32)
        self.assertEqual((values['Provider'], values['Client ID'], values['Network'], values['Wallet ID']),
                         ('ton_connect', 'cc' * 32, 'mainnet (-239)', 'wallet-default'))
        text = repr(rows)
        self.assertNotIn(fixture.KEY_PAIR_SENTINEL.decode(), text)
        self.assertNotIn(fixture.KEY_PAIR_SENTINEL.hex(), text)
        self.assertNotIn('SYNTHETIC-SOURCE', text)
        executed = []
        con = sqlite3.connect(files[2])
        con.set_trace_callback(executed.append)
        module._read_connections(con)  # pylint: disable=protected-access
        con.close()
        self.assertTrue(any('FROM connect' in sql for sql in executed))
        self.assertFalse(any('key_pair' in sql or 'source' in sql.split('FROM')[0] for sql in executed
                             if 'FROM connect' in sql))

    def test_connect_without_app_url_or_timestamp_still_gives_rows(self):
        path = self._path('data/data', 'dapps')
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE app (url TEXT PRIMARY KEY, name TEXT, icon_url TEXT)')
        con.execute("INSERT INTO app VALUES ('https://dapp.example.invalid', 'Example dApp', NULL)")
        con.execute('CREATE TABLE connect (client_id TEXT PRIMARY KEY, account_id TEXT, network INTEGER, type INTEGER)')
        con.executemany('INSERT INTO connect VALUES (?, ?, ?, ?)',
                        [('aa' * 32, fixture.KNOWN_ADDRESSES[(fixture.KEY_ZERO, -239)][0], -239, 1),
                         ('bb' * 32, fixture.KNOWN_ADDRESSES[(fixture.KEY_ONES, -239)][0], -239, 2)])
        con.commit()
        con.close()
        _, rows, _, _ = self._run(module.tonkeeper_dapp_connections, [str(path)])
        self.assertEqual([(row[0], row[2], row[3], row[10]) for row in rows],
                         [('', '', '', 'aa' * 32), ('', '', '', 'bb' * 32)])

    def test_no_friendly_address_for_an_unknown_network(self):
        files = self._stores()
        con = sqlite3.connect(files[2])
        con.execute("UPDATE connect SET network = NULL WHERE client_id = ?", ('aa' * 32,))
        con.execute("UPDATE connect SET network = 1 WHERE client_id = ?", ('bb' * 32,))
        con.commit()
        con.close()
        _, rows, _, _ = self._run(module.tonkeeper_dapp_connections, files)
        by_client = {row[10]: dict(zip(DAPP_HEADERS, row)) for row in rows}
        for client, network in (('aa' * 32, ''), ('bb' * 32, '1')):
            self.assertEqual(by_client[client]['Wallet Address (derived)'], '', client)
            self.assertTrue(by_client[client]['Raw Address'], client)
            self.assertEqual(by_client[client]['Network'], network, client)

    def test_dapps_version_4_wallet_id_without_an_account(self):
        _, rows, _, _ = self._run(module.tonkeeper_dapp_connections, self._stores(dapps=fixture.build_dapps_v4))
        wc = next(dict(zip(DAPP_HEADERS, row)) for row in rows if row[10] == 'dd' * 32)
        self.assertEqual((wc['Wallet ID'], wc['Raw Address'], wc['Wallet Address (derived)'], wc['Provider'],
                          wc['Network']),
                         ('wallet-testnet', '', '', 'wallet_connect', '1'))
        _, rows, _, _ = self._run(module.tonkeeper_dapp_connections, self._stores('data/user/10'))
        self.assertEqual({row[6] for row in rows}, {''})

    def test_spam_events(self):
        path = self._path('data/data', 'events.db')
        fixture.build_events(str(path))
        headers, rows, source, log = self._run(module.tonkeeper_spam_events, [str(path)])
        self.assertEqual(self._names(headers), SPAM_HEADERS)
        self.assertEqual(source, str(path))
        self.assertEqual(len(rows), 3)
        by_id = {row[SPAM_HEADERS.index('Event ID')]: dict(zip(SPAM_HEADERS, row)) for row in rows}
        ton = by_id['ee' * 32]
        self.assertEqual((ton['Scam per TonAPI'], ton['Action Type'], ton['Status'], ton['Value']),
                         ('Yes', 'TonTransfer', 'ok', '0.000000001 TON'))
        self.assertEqual((ton['Sender'], ton['Amount (smallest unit)'], ton['Asset'], ton['Jetton Address'],
                          ton['Comment']),
                         (fixture.SENDER, '1', 'TON', '', 'synthetic comment'))
        self.assertEqual((ton['Account'], ton['Network'], ton['In Progress']),
                         (fixture.KNOWN_ADDRESSES[(fixture.KEY_ZERO, -239)][0], 'mainnet', 'No'))
        self.assertEqual(ton['Event Time'], module._utc(fixture.T0_SECONDS + 300, 'seconds'))  # pylint: disable=protected-access
        jetton = by_id['ff' * 32]
        self.assertEqual((jetton['Scam per TonAPI'], jetton['Status'], jetton['Asset'], jetton['Amount (smallest unit)'],
                          jetton['Recipient'], jetton['Description']),
                         ('No', 'failed', 'SYN', '2500000000', fixture.SENDER, 'Sent 2.5 SYN'))
        # the jetton's address from JettonPreview.address, so two jettons with one symbol stay apart
        self.assertEqual(jetton['Jetton Address'], '0:' + '55' * 32)
        empty = by_id['aa' * 31 + 'ab']
        self.assertEqual((empty['Action Type'], empty['Sender'], empty['Jetton Address'], empty['Scam per TonAPI']),
                         ('', '', '', 'Yes'))
        self.assertIn('1 spam row(s) without a readable JSON body skipped', log.call_args.args[0])
        self.assertNotIn(fixture.EVENTS_SENTINEL.decode(), repr(rows))

    def test_spam_events_never_query_the_events_table(self):
        path = self._path('data/data', 'events.db')
        fixture.build_events(str(path))
        executed = []
        con = sqlite3.connect(path)
        con.set_trace_callback(executed.append)
        module._spam_rows(con)  # pylint: disable=protected-access
        con.close()
        self.assertTrue(any('FROM spam' in sql for sql in executed))
        self.assertFalse(any('FROM events' in sql or "'events'" in sql for sql in executed))

    def test_spam_events_missing_table_and_views(self):
        path = self._path('data/data', 'events.db')
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE other (x)')
        con.close()
        _, rows, source, log = self._run(module.tonkeeper_spam_events, [str(path)])
        self.assertEqual((rows, source), ([], str(path)))
        self.assertIn('no spam table', log.call_args.args[0])
        files = []
        for prefix in ('data/user/0', 'data/user/999'):
            other = self._path(prefix, 'events.db')
            fixture.build_events(str(other))
            files.append(str(other))
        _, rows, _, _ = self._run(module.tonkeeper_spam_events, [str(path)] + files)
        self.assertEqual(sorted(row[1] for row in rows), ['0'] * 3 + ['999'] * 3)

    def test_missing_tables_are_sources_without_rows(self):
        account = self._path('data/data', 'account')
        dapps = self._path('data/data', 'dapps')
        for path in (account, dapps):
            con = sqlite3.connect(path)
            con.execute('CREATE TABLE other (x)')
            con.close()
        _, rows, source, log = self._run(module.tonkeeper_wallets, [str(account)])
        self.assertEqual((rows, source), ([], str(account)))
        self.assertIn('no wallet table', log.call_args.args[0])
        _, rows, source, log = self._run(module.tonkeeper_dapp_connections, [str(dapps)])
        self.assertEqual((rows, source), ([], str(dapps)))
        self.assertIn('no connect table', log.call_args.args[0])

    def test_empty_tables_are_sources_without_rows_or_a_missing_table_message(self):
        files = self._stores(account={'wallets': ()})
        con = sqlite3.connect(files[2])
        con.execute('DELETE FROM connect')
        con.commit()
        con.close()
        for function, path in ((module.tonkeeper_wallets, files[0]), (module.tonkeeper_dapp_connections, files[2])):
            _, rows, source, log = self._run(function, files)
            self.assertEqual(rows, [])
            self.assertIn(path, source.split('\n'))
            self.assertFalse(any('no wallet table' in str(c.args[0]) or 'no connect table' in str(c.args[0])
                                 for c in log.call_args_list))

    def test_hot_journal_is_rolled_back_and_evidence_unchanged(self):
        source_db = self.root / 'source'
        many = fixture.WALLETS + tuple((f'w{n:04}', bytes([n % 256]) * 32, 0, '5', fixture.parcel_label('x' * 200))
                                       for n in range(400))
        fixture.build_account(str(source_db), wallets=many)
        target = self._path('data/data', 'account')
        con = sqlite3.connect(source_db)
        con.isolation_level = None
        con.execute('PRAGMA cache_size=1')
        con.execute('BEGIN IMMEDIATE')
        con.execute("UPDATE wallet SET version = '0'")
        shutil.copyfile(source_db, target)
        shutil.copyfile(f'{source_db}-journal', f'{target}-journal')
        con.execute('COMMIT')
        con.close()
        before = digest(target), digest(f'{target}-journal')
        with mock.patch('scripts.sqlite_journal.logfunc') as journal_log:
            _, rows, _, _ = self._run(module.tonkeeper_wallets, [str(target), f'{target}-journal'])
        self.assertEqual(len(rows), len(many))
        self.assertNotIn('v4R2 (0)', {row[6] for row in rows if row[8] != 'wallet-v4'})
        self.assertIn('rolled it back', journal_log.call_args.args[0])
        self.assertEqual((digest(target), digest(f'{target}-journal')), before)

    @staticmethod
    def _make_hot(source_db, target):
        """Copy source_db to target with a hot rollback journal: a padding table spilled mid-transaction."""
        con = sqlite3.connect(source_db)
        con.execute('CREATE TABLE pad (x)')
        con.executemany('INSERT INTO pad VALUES (?)', [('p' * 200,)] * 2000)
        con.commit()
        con.isolation_level = None
        con.execute('PRAGMA cache_size=1')
        con.execute('BEGIN IMMEDIATE')
        con.execute("UPDATE pad SET x = 'q' || x")
        shutil.copyfile(source_db, target)
        shutil.copyfile(f'{source_db}-journal', f'{target}-journal')
        con.execute('COMMIT')
        con.close()

    def test_a_rolled_back_journal_is_a_source(self):
        cases = (
            (module.tonkeeper_wallets, (('account', fixture.build_account), ('backup', fixture.build_backup))),
            (module.tonkeeper_dapp_connections, (('dapps', fixture.build_dapps_v3),)),
            (module.tonkeeper_spam_events, (('events.db', fixture.build_events),)),
        )
        for function, stores in cases:
            with self.subTest(function.__name__):
                files = []
                for name, builder in stores:
                    built = self.root / f'built-{name}'
                    builder(str(built))
                    target = self._path('data/data', name)
                    self._make_hot(built, target)
                    files += [str(target), f'{target}-journal']
                with mock.patch('scripts.sqlite_journal.logfunc') as journal_log:
                    _, rows, source, _ = self._run(function, files)
                self.assertTrue(rows)
                self.assertTrue(all('rolled it back' in str(c.args[0]) for c in journal_log.call_args_list))
                self.assertEqual(source.split('\n'), files)

    def test_unreadable_file_is_logged_without_its_path(self):
        path = self._path('data/data', 'dapps')
        path.write_bytes(b'SQLite format 3\x00' + b'\xff' * 2000)
        _, rows, source, log = self._run(module.tonkeeper_dapp_connections, [str(path)])
        self.assertEqual((rows, source), ([], ''))
        message = ' '.join(str(call.args[0]) for call in log.call_args_list)
        self.assertIn('not read', message)
        self.assertNotIn(str(self.root), message)


if __name__ == '__main__':
    unittest.main()
