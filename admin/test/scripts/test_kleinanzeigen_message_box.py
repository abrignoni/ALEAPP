"""kleinanzeigen.de Messagebox and Messages read both message stores the app has used.

Every value is invented. The tables carry only the columns the artifacts read. The cases are
message-box.db under two storage spellings of one user (read once), a second Android user with
its own rows, a decoy package (not matched by the paths), the older messageBoxDatabase.db next to
the newer store, the 0 the app writes for a missing date, a boundness other than OUTBOUND or
INBOUND, a conversation with no role, and a message with no overview row.
"""
import fnmatch
import importlib.util
import json
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

_SPEC = importlib.util.spec_from_file_location(
    'kleinanzeigen_de', pathlib.Path(__file__).resolve().parents[3] / 'scripts' / 'artifacts'
    / 'kleinanzeigen.de.py')
module = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(module)

PKG = 'com.ebay.kleinanzeigen'
OVERVIEW = ('CREATE TABLE conversation_overview (conversationId TEXT NOT NULL PRIMARY KEY, '
            'role TEXT, buyerUserId TEXT NOT NULL, buyerName TEXT NOT NULL, '
            'sellerUserId TEXT NOT NULL, sellerName TEXT NOT NULL, '
            'textShortTrimmed TEXT NOT NULL, receivedDate INTEGER NOT NULL, '
            'unreadMessagesCount INTEGER NOT NULL, adId TEXT NOT NULL, adTitle TEXT NOT NULL, '
            'adStatus TEXT NOT NULL)')
MESSAGE = ('CREATE TABLE conversation_message (messageId TEXT NOT NULL PRIMARY KEY, '
           'conversationId TEXT NOT NULL, type TEXT NOT NULL, boundness TEXT NOT NULL, '
           'textShort TEXT NOT NULL, receivedDate INTEGER NOT NULL, localStatus TEXT NOT NULL, '
           'text TEXT NOT NULL)')
OLD = ('CREATE TABLE conversations (identifier TEXT NOT NULL PRIMARY KEY, ad TEXT NOT NULL, '
       'counterParty TEXT NOT NULL, unreadCount INTEGER NOT NULL, messages TEXT NOT NULL, '
       'sortByDate INTEGER NOT NULL)')

MS_1 = 1700000000000  # 2023-11-14 22:13:20 UTC
MS_2 = 1700000600000
MS_3 = 1700001200000


def _utc(ms):
    return datetime.fromtimestamp(ms / 1000, timezone.utc)


def _conv(cid, role, ms, buyer='Buyer A', seller='Seller B'):
    return {'conversationId': cid, 'role': role, 'buyerUserId': 'b-' + cid,
            'buyerName': buyer, 'sellerUserId': 's-' + cid, 'sellerName': seller,
            'textShortTrimmed': 'last ' + cid, 'receivedDate': ms, 'unreadMessagesCount': 0,
            'adId': 'ad-' + cid, 'adTitle': 'Title ' + cid, 'adStatus': 'ACTIVE'}


def _msg(mid, cid, boundness, ms, text):
    return {'messageId': mid, 'conversationId': cid, 'type': 'MESSAGE',
            'boundness': boundness, 'textShort': text, 'receivedDate': ms,
            'localStatus': 'DELIVERED', 'text': ''}


class KleinanzeigenMessageBoxTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, prefix, name, tables, package=PKG):
        path = self.root / prefix / package / 'databases' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        for schema, table, rows in tables:
            db.execute(schema)
            for row in rows:
                db.execute(f"INSERT INTO {table} ({', '.join(row)}) VALUES "
                           f"({', '.join('?' for _ in row)})", tuple(row.values()))
        db.commit()
        db.close()
        return str(path)

    def _new(self, prefix, convs, msgs, package=PKG):
        return self._db(prefix, 'message-box.db',
                        [(OVERVIEW, 'conversation_overview', convs),
                         (MESSAGE, 'conversation_message', msgs)], package)

    def _matched(self, func, paths):
        globs = module.__artifacts_v2__[func]['paths']
        return [p for p in paths if any(fnmatch.fnmatch(p, g) for g in globs)]

    def _run(self, func, paths):
        paths = self._matched(func, paths)
        context = SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc'):
            return getattr(module, func).__wrapped__(context)

    def _rows(self, headers, rows):
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_paths_take_both_stores_and_sidecars_only_for_the_app(self):
        for func in ('get_kleinanzeigenmessages', 'get_kleinanzeigenmessagebox'):
            globs = module.__artifacts_v2__[func]['paths']
            for name in ('message-box.db', 'message-box.db-wal', 'messageBoxDatabase.db',
                         'messageBoxDatabase.db-wal'):
                self.assertTrue(any(fnmatch.fnmatch(f'x/data/data/{PKG}/databases/{name}', g)
                                    for g in globs), name)
            self.assertFalse(any(fnmatch.fnmatch('x/data/data/com.fake.app/databases/'
                                                 'message-box.db', g) for g in globs))

    def _tree(self):
        convs = [_conv('c1', 'Buyer', MS_2), _conv('c2', 'Seller', MS_3), _conv('c3', None, MS_1)]
        msgs = [_msg('m1', 'c1', 'OUTBOUND', MS_1, 'hello'),
                _msg('m2', 'c1', 'INBOUND', MS_2, 'reply'),
                _msg('m3', 'c2', 'UNKNOWN', MS_3, 'odd'),
                _msg('m4', 'c3', 'INBOUND', 0, 'no date'),
                _msg('m5', 'gone', 'INBOUND', MS_1 + 1, 'orphan')]
        paths = [self._new('data/data', convs, msgs), self._new('data/user/0', convs, msgs),
                 self._new('data/user/10', [_conv('u10', 'Buyer', MS_1, seller='Other S')],
                           [_msg('x1', 'u10', 'OUTBOUND', MS_1, 'second user')]),
                 self._new('data/data', convs, msgs, package='com.fake.app')]
        return paths

    def test_messages_read_once_per_user_with_direction_and_counterparty(self):
        headers, rows, source = self._run('get_kleinanzeigenmessages', self._tree())
        rows = self._rows(headers, rows)
        self.assertEqual(sorted(r['Message ID'] for r in rows),
                         ['m1', 'm2', 'm3', 'm4', 'm5', 'x1'])
        by_id = {r['Message ID']: r for r in rows}
        self.assertEqual(by_id['m1']['Direction'], 'Outgoing')
        self.assertEqual(by_id['m2']['Direction'], 'Incoming')
        self.assertEqual(by_id['m3']['Direction'], 'UNKNOWN')
        self.assertEqual(by_id['m1']['Counterparty'], 'Seller B')
        self.assertEqual(by_id['m3']['Counterparty'], 'Buyer A')
        self.assertEqual(by_id['m4']['Counterparty'], '')
        self.assertEqual((by_id['m5']['Counterparty'], by_id['m5']['Ad Title']), ('', ''))
        self.assertEqual(by_id['m4']['Timestamp'], '')
        self.assertEqual(by_id['m1']['Timestamp'], _utc(MS_1))
        self.assertEqual(by_id['m1']['Message Text'], 'hello')
        self.assertEqual(by_id['m1']['Message State'], 'delivered')
        self.assertEqual(by_id['x1']['Android User'], '10')
        self.assertEqual(by_id['x1']['Counterparty'], 'Other S')
        self.assertEqual(by_id['m1']['Android User'], '0')
        self.assertEqual([r['Message ID'] for r in rows][0], 'm3')
        self.assertEqual([r['Message ID'] for r in rows][-1], 'm4')
        self.assertNotIn('com.fake.app', source)

    def test_messagebox_counterparty_from_role_and_message_count(self):
        headers, rows, _source = self._run('get_kleinanzeigenmessagebox', self._tree())
        rows = self._rows(headers, rows)
        self.assertEqual(sorted(r['Conversation ID'] for r in rows), ['c1', 'c2', 'c3', 'u10'])
        by_id = {r['Conversation ID']: r for r in rows}
        self.assertEqual((by_id['c1']['Counterparty'], by_id['c1']['Counterparty Identifier']),
                         ('Seller B', 's-c1'))
        self.assertEqual((by_id['c2']['Counterparty'], by_id['c2']['Counterparty Identifier']),
                         ('Buyer A', 'b-c2'))
        self.assertEqual((by_id['c3']['Counterparty'], by_id['c3']['Account Role'],
                          by_id['c3']['Buyer Name'], by_id['c3']['Seller Name']),
                         ('', '', 'Buyer A', 'Seller B'))
        self.assertEqual(by_id['c1']['Number of Messages'], 2)
        self.assertEqual(by_id['c1']['Last Message Time'], _utc(MS_2))
        self.assertEqual(by_id['u10']['Android User'], '10')
        self.assertEqual(rows[0]['Conversation ID'], 'c2')

    def test_differing_copies_report_shared_messages_once(self):
        convs = [_conv('c1', 'Buyer', MS_2)]
        shared = [_msg('m1', 'c1', 'OUTBOUND', MS_1, 'hello')]
        paths = [self._new('data/data', convs, shared),
                 self._new('data/user/0', convs,
                           shared + [_msg('m2', 'c1', 'INBOUND', MS_2, 'only here')])]
        headers, rows, _ = self._run('get_kleinanzeigenmessages', paths)
        self.assertEqual(sorted(r['Message ID'] for r in self._rows(headers, rows)), ['m1', 'm2'])

    def test_old_store_is_still_read_beside_the_new_one(self):
        messages = json.dumps([{'sender': 'ME', 'text': 'old hello',
                                'sortByDate': '2023-11-14T22:13:20Z', 'state': 'SENT'}])
        old = self._db('data/data', 'messageBoxDatabase.db', [(OLD, 'conversations', [
            {'identifier': 'o1', 'ad': json.dumps({'displayTitle': 'Old ad', 'identifier': 'a9'}),
             'counterParty': json.dumps({'name': 'Old P', 'identifier': 'p9'}),
             'unreadCount': 1, 'messages': messages, 'sortByDate': MS_1}])])
        new = self._new('data/data', [_conv('c1', 'Buyer', MS_2)],
                        [_msg('m1', 'c1', 'OUTBOUND', MS_2, 'hello')])
        headers, rows, _ = self._run('get_kleinanzeigenmessages', [old, new])
        rows = self._rows(headers, rows)
        self.assertEqual(sorted(r['Message Text'] for r in rows), ['hello', 'old hello'])
        old_row = [r for r in rows if r['Conversation ID'] == 'o1'][0]
        self.assertEqual((old_row['Direction'], old_row['Counterparty']), ('Outgoing', 'Old P'))
        headers, rows, _ = self._run('get_kleinanzeigenmessagebox', [old, new])
        rows = self._rows(headers, rows)
        self.assertEqual(sorted(r['Conversation ID'] for r in rows), ['c1', 'o1'])
        old_row = [r for r in rows if r['Conversation ID'] == 'o1'][0]
        self.assertEqual((old_row['Counterparty'], old_row['Number of Messages'],
                          old_row['Unread Messages']), ('Old P', 1, 1))

    def test_store_without_the_tables_logs_and_gives_no_rows(self):
        path = self._db('data/data', 'message-box.db',
                        [('CREATE TABLE other (x TEXT)', 'other', [])])
        _headers, rows, source = self._run('get_kleinanzeigenmessages', [path])
        self.assertEqual(rows, [])
        self.assertIn('message-box.db', source)


if __name__ == '__main__':
    unittest.main()
