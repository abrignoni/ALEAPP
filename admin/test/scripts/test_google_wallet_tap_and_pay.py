"""googleWalletTapAndPay reads <hash>_tapandpay.db of com.google.android.apps.walletnfcrel.

The table layouts are copied from the public image pixel3_a12 (its <hash>_tapandpay.db has the 44 tables, only keys_values
holds rows there); every value is an invented example. The cases are the path pattern (decoys beside it), the
owner's store under /data/data and /data/user/0 (read once), a second Android user under /data/user/10 (its own
rows), two files of one user (File Name Hash from each file name), the exact rows of each artifact, a blob
that is not a protobuf, a store that is not a database and a store without the tables (logged by error type and
skipped), a /data/user/0 copy that reads differently (its extra row added once) and an older store with a column
removed from a table (that column blank).
"""
import fnmatch
import json
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import googleWalletTapAndPay as module
from scripts.ilapfuncs import check_output_types

PKG = 'com.google.android.apps.walletnfcrel'
MS = 1_700_000_000_000  # 2023-11-14 22:13:20 UTC
BLOB = b'\x08\x01\x12\x04Visa'  # field 1 = 1, field 2 = 'Visa'
NOT_PROTO = b'\x07'  # wire type 7 does not exist


def _at(seconds):
    return datetime.fromtimestamp(seconds, tz=timezone.utc)


def _insert(db, table, **values):
    db.execute(f'INSERT INTO {table} ({", ".join(values)}) VALUES ({", ".join("?" * len(values))})',
               tuple(values.values()))


def _store(path):
    db = sqlite3.connect(path)
    db.executescript('''
        CREATE TABLE keys_values (key TEXT PRIMARY KEY, value BLOB);
        CREATE TABLE synced_payment_cards (_id INTEGER PRIMARY KEY AUTOINCREMENT, payment_card_id TEXT
            DEFAULT NULL, last_sync_time INTEGER DEFAULT 0, last_sync_token_last_digits TEXT,
            sync_card_at_next_chance INTEGER DEFAULT 0);
        CREATE TABLE google_pay_transactions (transaction_id text PRIMARY KEY, timestamp_ms integer NOT
            NULL, hash integer NOT NULL, proto blob NOT NULL,user_action_required integer NOT NULL,
            transaction_display_status integer NOT NULL, type_specific_details_indicator integer,
            user_visible_id text, se_card_id TEXT DEFAULT NULL, se_transaction_id INT);
        CREATE TABLE transactions (_id INTEGER PRIMARY KEY AUTOINCREMENT, transaction_id TEXT DEFAULT NULL,
            payment_card_id TEXT DEFAULT NULL, sort_key INTEGER DEFAULT 0, hash INTEGER DEFAULT 0, proto BLOB
            DEFAULT NULL);
        CREATE TABLE nfc_taps (tap_id text primary key, payment_card_id text not null, sort_key int not
            null, proto blob not null);
        CREATE TABLE "se_transactions" (_id INTEGER PRIMARY KEY AUTOINCREMENT, card_id TEXT DEFAULT NULL,
            transaction_id INTEGER DEFAULT 0, transaction_time_ms INTEGER DEFAULT 0, amount INTEGER DEFAULT 0,
            currency TEXT DEFAULT NULL, type INTEGER DEFAULT 0, upload_pending INTEGER DEFAULT 1,
            remaining_balance INTEGER DEFAULT 0, additional_data BLOB DEFAULT NULL, UNIQUE
            (card_id,transaction_id,type), FOREIGN KEY(card_id) REFERENCES se_cards(card_id) ON DELETE CASCADE
            ON UPDATE CASCADE);
        CREATE TABLE smart_tap_history (_id INTEGER PRIMARY KEY AUTOINCREMENT, valuable_id TEXT DEFAULT
            NULL, service_id TEXT DEFAULT NULL, tap_id BLOB DEFAULT NULL, merchant_id INTEGER DEFAULT 0,
            merchant_name TEXT DEFAULT NULL, terminal_id BLOB DEFAULT NULL, location_id BLOB DEFAULT NULL,
            tap_time_millis INTEGER DEFAULT 0, transaction_counter INTEGER DEFAULT 0);
        CREATE TABLE valuables (_id INTEGER PRIMARY KEY AUTOINCREMENT, valuable_id TEXT DEFAULT NULL UNIQUE,
            category_id INTEGER DEFAULT 0, vertical_id INTEGER DEFAULT 0, sort_key TEXT DEFAULT NULL, class_id
            TEXT DEFAULT NULL, notifications_enabled INTEGER DEFAULT 1, auto_redemption_enabled INTEGER DEFAULT
            1, encrypt_required INTEGER DEFAULT 0, live_auth_required INTEGER DEFAULT 0,
            expiration_notification_displayed INTEGER DEFAULT 0, is_card_linked INTEGER DEFAULT 0,
            is_device_linked INTEGER DEFAULT 0, transaction_counter INTEGER DEFAULT 0, need_transaction_sync
            INTEGER DEFAULT 0, last_transaction_sync_epoch_time_millis INTEGER DEFAULT 0, hash INTEGER DEFAULT
            0, proto BLOB DEFAULT NULL, external_object_id TEXT, grouping_id TEXT);
    ''')
    _insert(db, 'keys_values', key='payment_methods_cache_data', value=BLOB)
    _insert(db, 'keys_values', key='place_notification_data', value=b'')
    _insert(db, 'synced_payment_cards', payment_card_id='card-1', last_sync_time=MS,
            last_sync_token_last_digits='4242', sync_card_at_next_chance=0)
    _insert(db, 'google_pay_transactions', transaction_id='tx-1', timestamp_ms=MS, hash=0, proto=BLOB,
            user_action_required=0, transaction_display_status=2, user_visible_id='V-1', se_card_id='se-1')
    _insert(db, 'transactions', transaction_id='tx-2', payment_card_id='card-1', sort_key=7, proto=NOT_PROTO)
    _insert(db, 'nfc_taps', tap_id='tap-1', payment_card_id='card-1', sort_key=8, proto=b'')
    _insert(db, 'se_transactions', card_id='se-1', transaction_id=4412, transaction_time_ms=MS, amount=250,
            currency='USD', type=3, remaining_balance=1000)
    _insert(db, 'smart_tap_history', valuable_id='pass-1', service_id='svc-4', tap_id=bytes.fromhex('0a0b'),
            merchant_id=9, merchant_name='Example Shop', location_id=bytes.fromhex('ff'), tap_time_millis=MS,
            transaction_counter=5)
    _insert(db, 'valuables', valuable_id='pass-1', class_id='class-1', category_id=2, vertical_id=3,
            transaction_counter=6, external_object_id='ext-1', last_transaction_sync_epoch_time_millis=MS, proto=BLOB)
    db.commit()
    db.close()


class GoogleWalletTapAndPayTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _app(self, prefix, name='acct1_tapandpay.db'):
        databases = self.root / prefix / PKG / 'databases'
        databases.mkdir(parents=True, exist_ok=True)
        _store(str(databases / name))
        return [str(databases / name)]

    def _run(self, name, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        return getattr(module, name).__wrapped__(context)

    def test_path_pattern_is_anchored_on_the_package(self):
        pattern = module.__artifacts_v2__['google_wallet_transactions']['paths'][0]
        self.assertTrue(fnmatch.fnmatch(f'/data/data/{PKG}/databases/acct1_tapandpay.db', pattern))
        self.assertTrue(fnmatch.fnmatch(f'/data/user/10/{PKG}/databases/acct1_tapandpay.db-wal', pattern))
        self.assertFalse(fnmatch.fnmatch('/data/data/com.google.android.gms/databases/acct1_tapandpay.db', pattern))
        self.assertFalse(fnmatch.fnmatch(f'/data/data/{PKG}/databases/tapandpay_cache.db', pattern))

    def test_owner_views_read_once_and_a_second_user_adds_its_rows(self):
        paths = self._app('data/data') + self._app('data/user/0') + self._app('data/user/10')
        counts = {'google_wallet_payment_methods': 1, 'google_wallet_synced_cards': 1,
                  'google_wallet_transactions': 3, 'google_wallet_stored_value_transactions': 1,
                  'google_wallet_smart_taps': 1, 'google_wallet_passes': 1}
        self.assertEqual(set(counts), set(module.__artifacts_v2__))
        for name, per_user in counts.items():
            headers, rows, source = self._run(name, paths)
            self.assertEqual(len(rows), 2 * per_user, name)
            users = headers.index('Android User')
            self.assertEqual(sorted({row[users] for row in rows}), ['0', '10'], name)
            self.assertEqual(source.split('\n'), [paths[0], paths[2]], name)
            self.assertEqual(headers[users + 1], 'File Name Hash', name)
            self.assertTrue(all(len(row) == len(headers) for row in rows), name)

    def test_two_account_files_of_one_user_name_their_account(self):
        paths = self._app('data/data') + self._app('data/data', 'acct2_tapandpay.db')
        _, rows, source = self._run('google_wallet_synced_cards', paths)
        self.assertEqual([row[2] for row in rows], ['acct1', 'acct2'])
        self.assertEqual(source, '\n'.join(paths))

    def test_undated_payment_cache_keeps_the_android_user_out_of_the_timeline(self):
        outputs = module.__artifacts_v2__['google_wallet_payment_methods']['output_types']
        self.assertFalse(check_output_types('timeline', outputs))
        for export in ('html', 'tsv', 'lava'):
            self.assertTrue(check_output_types(export, outputs))

    def test_the_rows_of_one_store(self):
        paths = self._app('data/data')

        _, rows, _ = self._run('google_wallet_payment_methods', paths)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][:3], ('0', 'acct1', len(BLOB)))
        self.assertEqual(json.loads(rows[0][3])['1'], 1)
        self.assertIn('Visa', rows[0][3])

        _, rows, _ = self._run('google_wallet_synced_cards', paths)
        self.assertEqual(rows, [(_at(1_700_000_000), '0', 'acct1', 'card-1', '4242', 0, 1)])

        _, rows, _ = self._run('google_wallet_transactions', paths)
        self.assertEqual(rows[0][:9], (_at(1_700_000_000), '0', 'acct1', 'google_pay_transactions', 'tx-1', 'se-1', '',
                                       'V-1', 2))
        self.assertIn('Visa', rows[0][9])
        self.assertEqual(rows[1][:9], ('', '0', 'acct1', 'transactions', 'tx-2', 'card-1', 7, '', ''))
        self.assertTrue(rows[1][9].startswith('not decoded: '))
        self.assertEqual(rows[2], ('', '0', 'acct1', 'nfc_taps', 'tap-1', 'card-1', 8, '', '', ''))

        _, rows, _ = self._run('google_wallet_stored_value_transactions', paths)
        self.assertEqual(rows, [(_at(1_700_000_000), '0', 'acct1', 'se-1', 4412, 250, 'USD', 3, 1000, 1, '', 1)])

        _, rows, _ = self._run('google_wallet_smart_taps', paths)
        self.assertEqual(rows, [(_at(1_700_000_000), '0', 'acct1', 'Example Shop', 9, 'pass-1', 'svc-4', '0a0b', '',
                                 'ff', 5, 1)])

        _, rows, _ = self._run('google_wallet_passes', paths)
        self.assertEqual(rows[0][:9], (_at(1_700_000_000), '0', 'acct1', 'pass-1', 'class-1', 2, 3, 6, 'ext-1'))
        self.assertIn('Visa', rows[0][9])
        self.assertEqual(rows[0][10:], (1,))

    def test_a_bad_store_is_logged_and_skipped(self):
        paths = self._app('data/data')
        bad = self.root / 'data/user/10' / PKG / 'databases'
        bad.mkdir(parents=True)
        (bad / 'acct1_tapandpay.db').write_bytes(b'not a database at all, just bytes')
        empty = self.root / 'data/user/11' / PKG / 'databases'
        empty.mkdir(parents=True)
        other = sqlite3.connect(str(empty / 'acct1_tapandpay.db'))
        other.execute('CREATE TABLE android_metadata (locale TEXT)')
        other.commit()
        other.close()
        paths += [str(bad / 'acct1_tapandpay.db'), str(empty / 'acct1_tapandpay.db')]
        for name in module.__artifacts_v2__:
            with mock.patch.object(module, 'logfunc') as log:
                headers, rows, source = self._run(name, paths)
            users = headers.index('Android User')
            self.assertEqual({row[users] for row in rows}, {'0'}, name)
            self.assertEqual(len(source.split('\n')), 3, name)
            self.assertEqual(log.call_count, 2, name)
            self.assertEqual(sorted(c.args[0].rsplit(' ', 1)[-1] for c in log.call_args_list),
                             ['DatabaseError', 'OperationalError'], name)

    def test_a_differing_copy_adds_only_its_own_rows(self):
        paths = self._app('data/data') + self._app('data/user/0')
        db = sqlite3.connect(paths[1])
        _insert(db, 'synced_payment_cards', payment_card_id='card-2', last_sync_time=MS,
                last_sync_token_last_digits='1881', sync_card_at_next_chance=1)
        db.commit()
        db.close()
        _, rows, source = self._run('google_wallet_synced_cards', paths)
        self.assertEqual([row[3] for row in rows], ['card-1', 'card-2'])
        self.assertEqual(source.split('\n'), paths)

    def test_a_column_removed_from_one_table_reads_as_blank(self):
        paths = self._app('data/data')
        db = sqlite3.connect(paths[0])
        db.execute('ALTER TABLE synced_payment_cards DROP COLUMN last_sync_token_last_digits')
        db.execute('ALTER TABLE google_pay_transactions DROP COLUMN se_card_id')
        db.commit()
        db.close()
        _, rows, _ = self._run('google_wallet_synced_cards', paths)
        self.assertEqual(rows, [(_at(1_700_000_000), '0', 'acct1', 'card-1', '', 0, 1)])
        _, rows, _ = self._run('google_wallet_transactions', paths)
        self.assertEqual(rows[0][3:6], ('google_pay_transactions', 'tx-1', ''))
        self.assertEqual(len(rows), 3)

    def test_sidecars_and_other_files_are_not_opened(self):
        paths = self._app('data/data')
        wal = paths[0] + '-wal'
        pathlib.Path(wal).write_bytes(b'')
        _, rows, source = self._run('google_wallet_synced_cards', paths + [wal])
        self.assertEqual(len(rows), 1)
        self.assertEqual(source, paths[0])


if __name__ == '__main__':
    unittest.main()
