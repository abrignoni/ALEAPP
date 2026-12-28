"""Claude Messages: rows from a made-up conversation_snapshots.db beside a claude_cache.db.

The tables keep the columns and primary keys of the app's Room schema. The message bodies
use the JSON shape the app stores (blocks holding a text item or a rest item wrapping a
server block). Every value is invented.
"""
import json
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import claude  # pylint: disable=wrong-import-position

PREFIX = 'acc_11111111-2222-3333-4444-555555555555_org_66666666-7777-8888-9999-000000000000'
CACHE = ('CREATE TABLE `cachedConversations` (`uuid` TEXT NOT NULL, `updated_at` INTEGER NOT '
         'NULL, `conversation_json` TEXT NOT NULL, PRIMARY KEY(`uuid`))')
CACHE_MESSAGES = ('CREATE TABLE `cachedMessages` (`uuid` TEXT NOT NULL, `conversation_uuid` TEXT '
                  'NOT NULL, `message_json` TEXT NOT NULL, PRIMARY KEY(`uuid`))')
SNAPSHOTS = ('CREATE TABLE `snapshot_messages` (`account_id` TEXT NOT NULL, `conversation_id` '
             'TEXT NOT NULL, `message_id` TEXT NOT NULL, `parent_message_id` TEXT, `fingerprint` '
             'INTEGER NOT NULL, `complete_blocks` INTEGER NOT NULL, `body` BLOB NOT NULL, '
             'PRIMARY KEY(`account_id`, `conversation_id`, `message_id`))')
T0 = 1767225600000  # 2026-01-01 00:00:00 UTC, in milliseconds


def rest(index, kind, **fields):
    return {'index': index, 'content': {'type': 'rest', 'block': dict(type=kind, **fields)}}


def body(sender, blocks, created_at=T0):
    message = {'format': 1, 'id': 'x', 'sender': sender, 'index': 0, 'is_complete': True,
               'blocks': blocks, 'attachments': [], 'folders': []}
    if created_at is not None:
        message['created_at'] = created_at
    return json.dumps(message)


class ClaudeSnapshotTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        base = Path(self.temp.name, 'data', 'data', 'com.anthropic.claude', 'databases')
        base.mkdir(parents=True)
        self.cache = base / f'{PREFIX}_claude_cache.db'
        self.snapshots = base / f'{PREFIX}_conversation_snapshots.db'
        con = sqlite3.connect(self.cache)
        con.execute(CACHE)
        con.execute(CACHE_MESSAGES)
        con.execute('INSERT INTO cachedConversations VALUES (?, ?, ?)',
                    ('conv-1', 1, json.dumps({'name': 'Trip plans'})))
        con.execute('INSERT INTO cachedMessages VALUES (?, ?, ?)',
                    ('cache-1', 'conv-1', json.dumps({
                        'created_at': '2026-01-02T03:04:05Z', 'sender': 'human',
                        'content': [{'type': 'thinking', 'thinking': 'hidden'}, {'type': 'text', 'text': 'from the cache'},
                                    {'type': 'tool_use', 'name': 'web_search', 'input': '{"query":"trains"}'},
                                    {'type': 'tool_use', 'name': 'list', 'input': {}},
                                    {'type': 'tool_result', 'content': []}],
                        'files': [{'file_name': 'notes.txt'}]})))
        con.commit()
        con.close()
        con = sqlite3.connect(self.snapshots)
        con.execute(SNAPSHOTS)
        rows = [
            ('m1', body('human', [{'index': 0, 'content': {'type': 'text', 'foldsIntoRun': False},
                                    'text': 'hello there'}])),
            ('m2', body('assistant', [rest(2, 'text', text='second part'),
                                      rest(0, 'thinking', thinking='hidden'),
                                      rest(1, 'text', text='first part'),
                                      rest(3, 'tool_use', name='search', input={'query': 'trains'}),
                                      rest(4, 'tool_use', name='search')],
                        created_at=T0 + 1500)),
            ('m3', body('assistant', [rest(0, 'text', text='no time')], created_at=None)),
            ('m4', 'not json'),
        ]
        # The app stores body as a BLOB; m2 and m4 are bound as bytes so the BLOB path is read.
        con.executemany('INSERT INTO snapshot_messages VALUES (?, ?, ?, NULL, 0, 1, ?)',
                        [('acc', 'conv-1', mid, b.encode() if mid in ('m2', 'm4') else b)
                         for mid, b in rows])
        con.commit()
        con.close()

    def tearDown(self):
        self.temp.cleanup()

    def run_messages(self, files):
        context = SimpleNamespace(get_files_found=lambda: [str(f) for f in files],
                                  get_relative_path=str)
        headers, rows, source = claude.claudeMessages.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return names, [dict(zip(names, r)) for r in rows], source

    def test_snapshot_messages_are_read_with_text_in_block_order(self):
        names, rows, source = self.run_messages([self.cache, self.snapshots])
        self.assertIn('Other Blocks', names)
        self.assertIn(str(self.snapshots), source.split('\n'))
        by_text = {r['Message']: r for r in rows if r['Message'] != 'from the cache'}
        self.assertEqual(set(by_text), {'hello there', 'first part second part', 'no time'})
        second = by_text['first part second part']
        self.assertEqual(second['Message Created Time'],
                         datetime(2026, 1, 1, 0, 0, 1, 500000, tzinfo=timezone.utc))
        self.assertEqual(second['Other Blocks'], 'thinking 1')
        self.assertEqual(second['Tool Calls'], 'search: {"query": "trains"}\nsearch')
        self.assertEqual(second['Sender'], 'assistant')
        self.assertEqual(second['Conversation Name'], 'Trip plans')
        self.assertEqual(second['Conversation ID'], 'conv-1')
        self.assertEqual(second['Android User'], '0')
        self.assertIsNone(by_text['no time']['Message Created Time'])
        self.assertEqual(by_text['hello there']['First Stored File Name'], '')

    def test_a_body_that_is_not_json_is_skipped(self):
        _names, rows, _source = self.run_messages([self.cache, self.snapshots])
        self.assertEqual(sum(1 for r in rows if r['Message'] != 'from the cache'), 3)

    def test_cache_rows_keep_their_columns(self):
        _names, rows, _source = self.run_messages([self.cache, self.snapshots])
        cache_rows = [r for r in rows if r['Message'] == 'from the cache']
        self.assertEqual(cache_rows, [{
            'Message Created Time': datetime(2026, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
            'Sender': 'human', 'Conversation Name': 'Trip plans', 'Message': 'from the cache',
            'Tool Calls': 'web_search: {"query":"trains"}\nlist: {}',
            'First Stored File Name': 'notes.txt', 'Other Blocks': 'thinking 1; tool_result 1',
            'Conversation ID': 'conv-1', 'Android User': '0'}])

    def test_without_the_cache_database_names_are_blank(self):
        self.cache.unlink()
        _names, rows, _source = self.run_messages([self.snapshots])
        self.assertEqual({r['Conversation Name'] for r in rows}, {''})
        self.assertEqual(len(rows), 3)


if __name__ == '__main__':
    unittest.main()
