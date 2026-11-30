"""Messenger reverb_db deleted-message records."""
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from scripts.artifacts import FacebookMessenger as messenger
from admin.test.scripts.test_messenger_evidence_scope import run

KEY = 'get_fb_reverb_deleted_messages'
FULL = '''CREATE TABLE local_message_persistence_store_deleted_messages(pk INTEGER PRIMARY KEY,
    deleted_message_payload BLOB, thread_id TEXT, offline_threading_id TEXT,
    deletion_offline_threading_id TEXT, deletion_timestamp_ms INTEGER,
    is_local_only_message INTEGER, message_timestamp_ms INTEGER, deletion_message_payload BLOB,
    toplevel_offline_threading_id TEXT, supplemental_key TEXT);'''
# A table without the three optional columns. Not seen on the corpus, where the older
# shape lacks only supplemental_key.
OLD = '''CREATE TABLE local_message_persistence_store_deleted_messages(pk INTEGER PRIMARY KEY,
    deleted_message_payload BLOB, thread_id TEXT, offline_threading_id TEXT,
    deletion_offline_threading_id TEXT, deletion_timestamp_ms INTEGER,
    is_local_only_message INTEGER, message_timestamp_ms INTEGER);'''


def store(folder, rows, schema=FULL, name='reverb_db_42.db'):
    folder.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(folder/name)
    db.executescript(schema)
    width = len([c for c in db.execute(
        'PRAGMA table_info(local_message_persistence_store_deleted_messages)')])
    db.executemany(f'INSERT INTO local_message_persistence_store_deleted_messages '
                   f'VALUES({",".join("?" * width)})', rows)
    db.commit()
    db.close()
    return folder/name


ORCA = 'A/data/data/com.facebook.orca/databases'
KATANA = 'A/data/data/com.facebook.katana/app_mib_msys/v2/42'


class TestReverbDeletedMessages(unittest.TestCase):
    def test_values_times_and_payload_sizes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = store(root/ORCA, [
                (1, b'abc', '43', 'o1', 'd1', 1700000005000, 0, 1700000000000, b'de', 't1', 'k1'),
                (2, None, '43', 'o2', None, 1700000006000, 1, -1, None, None, None)])
            headers, rows = run(root, [path], KEY)
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(len(rows), 2)
            first, second = rows
            self.assertEqual(first[col['Deletion Timestamp']].timestamp(), 1700000005)
            self.assertEqual(first[col['Message Timestamp']].timestamp(), 1700000000)
            self.assertEqual([first[col[h]] for h in (
                'Thread ID', 'Offline Threading ID', 'Deletion Offline Threading ID',
                'Top-level Offline Threading ID', 'Supplemental Key', 'Local Only (as stored)',
                'Deleted Message Payload Size', 'Deletion Message Payload Size')],
                ['43', 'o1', 'd1', 't1', 'k1', 0, 3, 2])
            self.assertEqual(second[col['Message Timestamp']], '')
            self.assertEqual(second[col['Deleted Message Payload Size']], '')
            self.assertEqual(second[col['Local Only (as stored)']], 1)
            self.assertEqual(first[col['Source File']], f'{ORCA}/reverb_db_42.db')

    def test_older_table_without_added_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = store(root/ORCA, [(1, None, '43', 'o1', 'd1', 1700000005000, 0, 1700000000000)],
                         schema=OLD)
            headers, rows = run(root, [path], KEY)
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][col['Top-level Offline Threading ID']], '')
            self.assertEqual(rows[0][col['Deletion Message Payload Size']], '')

    def test_both_sandboxes_merge_one_to_one(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            row = (1, None, '43', 'o1', 'd1', 1700000005000, 0, 1700000000000, None, None, None)
            other = (2, None, '43', 'o2', 'd1', 1700000005000, 0, 1700000001000, None, None, None)
            orca = store(root/ORCA, [row, other])
            katana = store(root/KATANA, [row])
            # another Android user's copy of the same record stays its own row
            user10 = store(root/'A/data/user/10/com.facebook.orca/databases', [row])
            _headers, rows = run(root, [katana, orca, user10], KEY)
            self.assertEqual(len(rows), 3)
            merged = [r for r in rows if '; ' in r[-1]]
            self.assertEqual(len(merged), 1)
            self.assertIn('com.facebook.katana', merged[0][-1])
            self.assertIn('com.facebook.orca', merged[0][-1])
            self.assertEqual(sum('data/user/10/' in r[-1] for r in rows), 1)

    def test_copies_differing_in_deletion_time_and_payload_merge_with_both_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # The same records, the Facebook app copy 3,000 ms later or with a longer
            # deletion payload, and one whose message time differs.
            orca = store(root/ORCA, [
                (1, None, '43', 'o1', 'd1', 1700000005000, 0, 1700000000000, b'x' * 10, None, None),
                (2, None, '43', 'o2', 'd2', 1700000006000, 0, 1700000001000, b'x' * 10, None, None),
                (3, None, '43', 'o3', 'd3', 1700000007000, 0, 1700000002000, None, None, None)])
            katana = store(root/KATANA, [
                (1, None, '43', 'o1', 'd1', 1700000008000, 0, 1700000000000, b'x' * 10, None, None),
                (2, None, '43', 'o2', 'd2', 1700000006000, 0, 1700000001000, b'x' * 12, None, None),
                (3, None, '43', 'o3', 'd3', 1700000007000, 0, 1700000002500, None, None, None)])
            alias = store(root/'A/data/user/0/com.facebook.orca/databases', [
                (1, None, '43', 'o1', 'd1', 1700000005000, 0, 1700000000000, b'x' * 10, None, None),
                (9, None, '43', 'o9', 'd9', 1700000009000, 0, 1700000009000, None, None, None)])
            headers, rows = run(root, [orca, katana, alias], KEY)
            col = {h: i for i, h in enumerate(headers)}
            by_id = {}
            for row in rows:
                by_id.setdefault(row[col['Offline Threading ID']], []).append(row)
            self.assertEqual({k: len(v) for k, v in by_id.items()},
                             {'o1': 1, 'o2': 1, 'o3': 2, 'o9': 1})
            first = by_id['o1'][0]
            # the first file's value is shown and the other copy's is listed with its file
            self.assertEqual(first[col['Deletion Timestamp']].timestamp(), 1700000005)
            self.assertEqual(first[col['Differing Values in Other Copies']],
                             f'deletion_timestamp_ms 1700000008000 in {KATANA}/reverb_db_42.db')
            self.assertEqual(first[col['Source File']].count('; '), 2)
            second = by_id['o2'][0]
            self.assertEqual(second[col['Deletion Message Payload Size']], 10)
            self.assertEqual(second[col['Differing Values in Other Copies']],
                             f'deletion_message_payload length 12 in {KATANA}/reverb_db_42.db')
            self.assertTrue(all(r[col['Differing Values in Other Copies']] == ''
                                for r in by_id['o3'] + by_id['o9']))

    def test_identical_rows_of_one_file_stay_apart(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            row = (None, '43', 'o1', 'd1', 1700000005000, 0, 1700000000000, None, None, None)
            orca = store(root/ORCA, [(1,) + row, (2,) + row])
            katana = store(root/KATANA, [(1, None, '43', 'o1', 'd1', 1700000006000, 0,
                                          1700000000000, None, None, None)])
            headers, rows = run(root, [orca, katana], KEY)
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(len(rows), 2)
            self.assertEqual(sum(r[col['Differing Values in Other Copies']] != '' for r in rows), 1)

    def test_an_exact_copy_is_paired_before_a_differing_one(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # two records of one file equal but for the deletion time; the other file
            # holds only the later one
            base = (None, '43', 'o1', 'd1')
            tail = (0, 1700000000000, None, None, None)
            orca = store(root/ORCA, [(1,) + base + (1700000005000,) + tail,
                                     (2,) + base + (1700000008000,) + tail])
            katana = store(root/KATANA, [(1,) + base + (1700000008000,) + tail])
            headers, rows = run(root, [orca, katana], KEY)
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(len(rows), 2)
            later = next(r for r in rows if r[col['Deletion Timestamp']].timestamp() == 1700000008)
            earlier = next(r for r in rows if r[col['Deletion Timestamp']].timestamp() == 1700000005)
            self.assertIn('com.facebook.katana', later[col['Source File']])
            self.assertNotIn('com.facebook.katana', earlier[col['Source File']])
            self.assertTrue(all(r[col['Differing Values in Other Copies']] == '' for r in rows))

    def test_two_accounts_of_one_user_stay_apart(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            row = (1, None, '43', 'o1', 'd1', 1700000005000, 0, 1700000000000, None, None, None)
            first = store(root/ORCA, [row], name='reverb_db_42.db')
            second = store(root/ORCA, [row], name='reverb_db_77.db')
            headers, rows = run(root, [first, second], KEY)
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(sorted(r[col['Account ID']] for r in rows), ['42', '77'])
            self.assertFalse(any('; ' in r[-1] for r in rows))

    def test_a_differing_storage_view_is_read_and_merged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            shared = (1, None, '43', 'o1', 'd1', 1700000005000, 0, 1700000000000, None, None, None)
            extra = (2, None, '43', 'o2', 'd2', 1700000006000, 0, 1700000001000, None, None, None)
            # the conventional path holds less than the other spelling of the same folder
            preferred = store(root/ORCA, [shared])
            alias = store(root/'A/data/user/0/com.facebook.orca/databases', [shared, extra])
            headers, rows = run(root, [preferred, alias], KEY)
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(sorted(r[col['Offline Threading ID']] for r in rows), ['o1', 'o2'])
            self.assertEqual(sum('; ' in r[-1] for r in rows), 1)

    def test_other_files_and_a_missing_table_give_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root/ORCA
            folder.mkdir(parents=True)
            sqlite3.connect(folder/'reverb_db_42.db').execute('CREATE TABLE other(x)').connection.close()
            decoy = store(root/ORCA, [(1, None, '43', 'o1', 'd1', 1, 0, 1, None, None, None)],
                          name='msys_database_42')
            files = [folder/'reverb_db_42.db', decoy]
            _headers, rows = run(root, files, KEY)
            self.assertEqual(rows, [])

    def test_a_failed_read_is_logged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            # a table that names the columns but cannot answer the query
            path = store(root/ORCA, [], schema='''CREATE TABLE
                local_message_persistence_store_deleted_messages(pk, thread_id);''')
            with patch.object(messenger, 'logfunc') as log:
                _headers, rows = run(root, [path], KEY)
            self.assertEqual(rows, [])
            self.assertTrue(any('could not read' in str(c) for c in log.call_args_list))


if __name__ == '__main__':
    unittest.main()
