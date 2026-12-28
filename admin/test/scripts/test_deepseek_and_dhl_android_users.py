"""DeepSeek and DHL: every Android user is read, copies that differ are joined, and one bad file loses only itself.

Every value is invented.
"""
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import Deepseek_ChatInfo, Deepseek_ChatMessages, dhl  # pylint: disable=wrong-import-position

DEEPSEEK = 'com.deepseek.chat/databases/deepseek_chat_1.db'
DHL = 'com.dhl.exp.dhlmobile/databases/dhledb.db'


class AndroidUsersTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def database(self, relative, *statements):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        for statement, values in statements:
            db.execute(statement, values)
        db.commit()
        db.close()
        return path

    def rows(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: [str(path) for path in paths],
                                  get_relative_path=lambda path: str(Path(path).relative_to(self.root)))
        headers, rows, _source = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def chat(self, relative, table, sessions, *messages):
        return self.database(
            relative, ('CREATE TABLE chat_session_list(id, title, updated_at)', ()),
            *(('INSERT INTO chat_session_list VALUES (?, ?, 1000)', session) for session in sessions),
            (f'CREATE TABLE "{table}"(role, inserted_at, fragments)', ()),
            *((f'INSERT INTO "{table}" VALUES (?, ?, ?)', (role, time, json.dumps([{'type': 'REQUEST', 'content': text}])))
              for role, time, text in messages))

    def test_a_message_carries_its_chat_title_direction_and_android_user(self):
        paths = [self.chat(f'data/{view}/{DEEPSEEK}', 'chat_session_messages_ab_1', [('ab-1', title)],
                           ('USER', 1, 'q'), ('ASSISTANT', 2, 'a'))
                 for view, title in (('data', 'First'), ('user/10', 'Second'))]
        # side files sit beside the database and are not databases themselves
        side = paths[0].with_name(paths[0].name + '-wal')
        side.write_bytes(b'')
        rows = self.rows(Deepseek_ChatMessages.deepseek_chat_messages, [*paths, side])
        self.assertEqual([(row['Chat'], row['Direction'], row['Message Content'], row['Android User']) for row in rows], [
            ('First', 'Outgoing', 'q', '0'), ('First', 'Incoming', 'a', '0'),
            ('Second', 'Outgoing', 'q', '10'), ('Second', 'Incoming', 'a', '10')])
        self.assertEqual(len({row['Chat Key'] for row in rows}), 2)

    def test_a_value_that_cannot_be_parsed_is_kept_beside_the_others(self):
        path = self.chat(f'data/data/{DEEPSEEK}', 'chat_session_messages_1', [('1', 'T')], ('USER', 1, 'good'))
        nested = '[' * 200000
        db = sqlite3.connect(path)
        db.execute('INSERT INTO chat_session_messages_1 VALUES (?, ?, ?)', ('USER', 2, nested))
        db.commit()
        db.close()
        rows = self.rows(Deepseek_ChatMessages.deepseek_chat_messages, [path])
        self.assertEqual([row['Message Content'] for row in rows], ['good', nested])

    def test_two_chats_that_fit_one_table_name_give_no_title(self):
        path = self.chat(f'data/data/{DEEPSEEK}', 'chat_session_messages_ab_1', [('ab-1', 'One'), ('ab_1', 'Two')],
                         ('USER', 1, 'q'))
        rows = self.rows(Deepseek_ChatMessages.deepseek_chat_messages, [path])
        self.assertEqual(rows[0]['Chat'], 'chat_session_messages_ab_1')

    def test_copies_that_differ_share_their_common_rows(self):
        first = self.chat(f'data/data/{DEEPSEEK}', 'chat_session_messages_1', [('1', 'T')], ('USER', 1, 'both'))
        second = self.chat(f'data/user/0/{DEEPSEEK}', 'chat_session_messages_1', [('1', 'T')],
                           ('USER', 1, 'both'), ('USER', 2, 'later'))
        rows = self.rows(Deepseek_ChatMessages.deepseek_chat_messages, [first, second])
        self.assertEqual([row['Message Content'] for row in rows], ['both', 'later'])

    def test_a_damaged_database_does_not_stop_the_next(self):
        bad = self.root / f'data/data/{DEEPSEEK}'
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'not a database' * 100)
        good = self.chat(f'data/user/10/{DEEPSEEK}', 'chat_session_messages_1', [('1', 'T')], ('USER', 1, 'q'))
        rows = self.rows(Deepseek_ChatInfo.deepseek_chat_info, [bad, good])
        self.assertEqual([(row['Title'], row['Android User']) for row in rows], [('T', '10')])

    def test_dhl_rows_name_the_android_user(self):
        table = ('CREATE TABLE TBL_TRACK_SHIPMENT(user_id, airWayBill, search_date)', ())
        paths = [self.database(f'data/{view}/{DHL}', table,
                               ('INSERT INTO TBL_TRACK_SHIPMENT VALUES (1, ?, ?)', (bill, '2026-01-01')))
                 for view, bill in (('data', 'A'), ('user/0', 'A'), ('user/10', 'B'))]
        rows = self.rows(dhl.dhl_tracked_shipments, paths)
        self.assertEqual([(row['Airway Bill'], row['Android User']) for row in rows], [('B', '10'), ('A', '0')])


if __name__ == '__main__':
    unittest.main()
