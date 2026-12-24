"""Google Pay Messages, Cached Search Transactions, Linked Accounts and Autopay Mandates, run over the
synthetic stores google_pay_stores_fixture.py builds."""
import datetime
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scripts.artifacts import googlePay  # noqa: E402
import google_pay_stores_fixture as fixture  # noqa: E402

UTC = datetime.timezone.utc


class Context:
    def __init__(self, root, files):
        self.root, self.files = root, files

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(pathlib.Path(path).relative_to(self.root))


class TestGooglePayStores(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.root = pathlib.Path(cls.folder.name)
        fixture.write(cls.root)
        session = cls.root / fixture.ROOT
        cls.conversation = session / 'conversation/data.db'
        cls.search = session / 'financialInferenceConfigs/protocache/data.db'
        cls.upi = session / 'upiConfigs/protocache/data.db'

    @classmethod
    def tearDownClass(cls):
        cls.folder.cleanup()

    def run_artifact(self, function, *files, root=None):
        headers, rows, sources = function.__wrapped__(Context(root or self.root, list(files)))
        for row in rows:
            self.assertEqual(len(row), len(headers))
        return headers, rows, sources

    def test_messages(self):
        _headers, rows, sources = self.run_artifact(googlePay.get_googlePay_messages, self.conversation)
        self.assertEqual(sources, str(self.conversation))
        self.assertEqual([row[1:8] for row in rows], [
            ('Received', 'Asha Example', 'Asha Example', 'Hello from the fixture', 1, '/v1/conv-a', 'chat-1'),
            ('Sent', 'Owner Example', 'Asha Example', 'A reply | with a bar', 2, '/v1/conv-a', 'chat-2'),
            ('', '', 'Asha Example', 'No poster on this card', 2, '/v1/conv-a', 'chat-3'),
            ('Sent', 'Owner Example', 'Shop Example', 'To a merchant', 2, '/v1/conv-shop', 'chat-4'),
            # Neither the owner nor the conversation's other end: not called the owner's message.
            ('', 'Third Example', 'Asha Example', 'From a third poster', 2, '/v1/conv-a', 'chat-5'),
        ])
        self.assertEqual(rows[0][0], datetime.datetime(2026, 1, 1, 10, 0, tzinfo=UTC))
        self.assertEqual({row[8] for row in rows}, {fixture.SESSION})

    def test_one_conversation_id_in_two_sessions_is_two_conversations(self):
        second = self.root / fixture.SESSIONS / fixture.SECOND_SESSION / 'conversation/data.db'
        headers, rows, _sources = self.run_artifact(googlePay.get_googlePay_messages, self.conversation, second)
        block = googlePay.__artifacts_v2__['get_googlePay_messages']['data_views']['conversation']
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        key = names.index(block['conversationDiscriminatorColumn'])
        keys = {}
        for row in rows:
            if row[6] == '/v1/conv-a':
                keys.setdefault(row[8], set()).add(row[key])
        self.assertEqual(set(keys), {fixture.SESSION, fixture.SECOND_SESSION})
        self.assertEqual([len(found) for found in keys.values()], [1, 1])
        self.assertTrue(keys[fixture.SESSION].isdisjoint(keys[fixture.SECOND_SESSION]))
        # The second session has no payment card to name its owner, so its direction is not known.
        self.assertEqual([row[1] for row in rows if row[8] == fixture.SECOND_SESSION], [''])

    def test_messages_ignore_a_protocache_database(self):
        _headers, rows, sources = self.run_artifact(googlePay.get_googlePay_messages, self.search)
        self.assertEqual((rows, sources), ([], ''))

    def test_cached_search_transactions(self):
        _headers, rows, sources = self.run_artifact(
            googlePay.get_googlePay_cached_search_transactions, self.search, self.conversation)
        self.assertEqual(sources.split('\n'), [str(self.search), str(self.conversation)])
        cached_first = datetime.datetime(2026, 1, 1, 20, 40, tzinfo=UTC)
        cached_last = datetime.datetime(2026, 1, 1, 21, 40, tzinfo=UTC)
        when = datetime.datetime(2026, 1, 1, 11, 0, 0, 500000, tzinfo=UTC)
        self.assertEqual(rows, [
            (when, 'Sent', 120.0, 'INR', 'Shop Example', 9, 'Yes', '9001', 'CARD1', cached_last, 2,
             fixture.SESSION),
            (when + datetime.timedelta(hours=1), 'Received', 75.0, 'INR', 'Asha Example', 16, 'No', '9002',
             'CARD2', cached_first, 1, fixture.SESSION),
            (when + datetime.timedelta(hours=2), '', 300.0, 'INR', 'Autopay Example', 25, '', '', 'CARD3',
             cached_last, 1, fixture.SESSION),
            (when + datetime.timedelta(hours=3), 'Sent', 5.0, 'INR', 'Bare Example', 9, '', '', '',
             cached_last, 1, fixture.SESSION),
        ])

    def test_cached_search_without_the_conversation_database(self):
        _headers, rows, sources = self.run_artifact(
            googlePay.get_googlePay_cached_search_transactions, self.search)
        self.assertEqual(sources, str(self.search))
        self.assertEqual([row[6] for row in rows], ['', '', '', ''])
        self.assertEqual([row[7] for row in rows], ['9001', '9002', '', ''])

    def test_cached_search_with_unreadable_conversation_cards(self):
        """No says the cards were read, so it is not said of an emptied, damaged or table-less database."""
        def drop_table(path):
            db = sqlite3.connect(path)
            db.execute('DROP TABLE conversation_card')
            db.commit()
            db.close()
        damages = {
            'emptied': lambda path: path.write_bytes(b''),
            'no table': drop_table,
            'damaged': lambda path: path.write_bytes(path.read_bytes()[:100] + b'\xff' * 8000),
        }
        for name, damage in damages.items():
            with self.subTest(name), tempfile.TemporaryDirectory() as folder:
                root = pathlib.Path(folder)
                fixture.write(root)
                session = root / fixture.ROOT
                conversation = session / 'conversation/data.db'
                damage(conversation)
                with patch.object(googlePay, 'logfunc') as log:
                    _headers, rows, _sources = self.run_artifact(
                        googlePay.get_googlePay_cached_search_transactions,
                        session / 'financialInferenceConfigs/protocache/data.db', conversation, root=root)
                self.assertEqual([row[7] for row in rows], ['9001', '9002', '', ''])
                self.assertEqual([row[6] for row in rows], ['', '', '', ''])
                self.assertIn('In Conversation Cards left blank', log.call_args.args[0])

    def test_an_entry_repeated_in_one_cached_result_counts_once(self):
        entry = fixture.search_entry('Shop Example', 120, 1767265200, 9, direction=1, txn_id=9001, card_id='CARD1')
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            path = root / fixture.ROOT / 'financialInferenceConfigs/protocache/data.db'
            path.parent.mkdir(parents=True)
            cache = 'financial_inference_engine.unified_search'
            fixture.cache_db(path, [(cache, 'QQ', entry + entry, 1767300000000),
                                    (cache, 'Qg', entry, 1767303600000)])
            headers, rows, _sources = self.run_artifact(
                googlePay.get_googlePay_cached_search_transactions, path, root=root)
        self.assertEqual([row[headers.index('Cached Results')] for row in rows], [2])

    def test_cached_search_reads_nothing_from_another_store(self):
        _headers, rows, sources = self.run_artifact(
            googlePay.get_googlePay_cached_search_transactions, self.upi, self.conversation)
        self.assertEqual((rows, sources), ([], ''))

    def test_linked_accounts(self):
        _headers, rows, sources = self.run_artifact(googlePay.get_googlePay_linked_accounts, self.upi)
        self.assertEqual(sources, str(self.upi))
        cached = datetime.datetime(2026, 1, 1, 20, 40, tzinfo=UTC)
        self.assertEqual(rows, [
            (cached, 'Savings account', 'Example Bank', 'EXAMPLE', 'XXXXXX1234', '1234', 'holder@okexample',
             'HOLDER EXAMPLE', 'EXMP0000001', '+91 9000000001', '111', '', fixture.SESSION),
            (cached, 'Savings account', 'Example Bank', 'EXAMPLE', 'XXXXXX1234', '1234', 'holder-1@okexample',
             'HOLDER EXAMPLE', 'EXMP0000001', '+91 9000000001', '112', '', fixture.SESSION),
            (cached, 'UPI Lite', '', 'EXAMPLE', '', '1234', '', '', '', '+91 9000000001', '113', '111',
             fixture.SESSION),
        ])

    def test_autopay_mandates(self):
        _headers, rows, sources = self.run_artifact(googlePay.get_googlePay_autopay_mandates, self.upi)
        self.assertEqual(sources, str(self.upi))
        cached = datetime.datetime(2026, 1, 1, 20, 40, 1, tzinfo=UTC)
        self.assertEqual(rows, [
            (cached, datetime.datetime(2025, 12, 31, 18, 30, tzinfo=UTC),
             datetime.datetime(2026, 12, 31, 18, 29, 59, tzinfo=UTC), 'Merchant A', 'merchanta@okexample', 299.0,
             'INR', 'Up to', 'As presented', 'Autopay cancelled \u2022 1 payment completed',
             'Executed on 1 Jan 2026, 9:30\u202fpm', 'Example Bank \u2022\u2022\u2022\u2022 1234',
             'synthautopaynumber0001@okexample', 'synthref0001', 'Synthetic subscription & more', 'MAND1',
             fixture.SESSION),
            (cached, '', '', 'Merchant B', 'merchantb@okexample', 49.5, 'INR', 'Up to', 'As presented',
             'Autopay on \u2022 2 payments completed', 'Executed on 2 Jan 2026, 8:00\u202fam', '', '', '', '',
             'MAND2', fixture.SESSION),
            (cached, '', '', 'Merchant C', 'merchantc@okexample', 1000.0, 'INR', 'Up to', 'As presented',
             'Autopay request expired', '', '', '', '', '', 'MAND3', fixture.SESSION),
        ])

    def test_stores_read_nothing_from_the_conversation_database(self):
        for function in (googlePay.get_googlePay_linked_accounts, googlePay.get_googlePay_autopay_mandates):
            _headers, rows, sources = self.run_artifact(function, self.conversation, self.search)
            self.assertEqual((rows, sources), ([], ''))


if __name__ == '__main__':
    unittest.main()
