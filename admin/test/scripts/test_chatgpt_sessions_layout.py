"""ChatGPT: the files/sessions layout and both DBMessageChunk schemas.

The tables keep the columns and primary keys of both DBMessageChunk schemas the module
reads; foreign keys and the tab_group_id column are left out. Every value is invented.
"""
import fnmatch
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import chatgpt, chatgpt2  # pylint: disable=wrong-import-position

CONVERSATION = 'CREATE TABLE DBConversation ( id TEXT NOT NULL PRIMARY KEY, conversation TEXT NOT NULL )'
NEW_MESSAGE = ('CREATE TABLE DBMessage ( id TEXT NOT NULL, conversationId TEXT NOT NULL, '
               'PRIMARY KEY(conversationId, id) )')
NEW_CHUNK = ('CREATE TABLE DBMessageChunk ( messageId TEXT NOT NULL, conversationId TEXT NOT NULL, '
             'chunkIndex INTEGER NOT NULL, chunk BLOB NOT NULL, '
             'PRIMARY KEY(conversationId, messageId, chunkIndex) )')
OLD_MESSAGE = ('CREATE TABLE DBMessage ( id TEXT NOT NULL PRIMARY KEY, '
               'conversationId TEXT NOT NULL )')
OLD_CHUNK = ('CREATE TABLE DBMessageChunk ( messageId TEXT NOT NULL, chunkIndex INTEGER NOT NULL, '
             'chunk BLOB NOT NULL, PRIMARY KEY(messageId, chunkIndex) )')
SESSION_DB = ('data/com.openai.chatgpt/files/sessions/user-abc-1111/2222/databases/'
              'user-abc__2222_conversations.db')
SESSION_PREFS = 'data/com.openai.chatgpt/files/sessions/user-abc-1111/2222/preferences/'


def message(conversation, role, text):
    return json.dumps({'role': role, 'conversation_id': conversation,
                       'created_date': '2026-01-01T00:00:00Z',
                       'content': {'content': text}})


def run(module, name, files):
    context = SimpleNamespace(get_files_found=lambda: [str(f) for f in files],
                              get_relative_path=str)
    return getattr(module, name).__wrapped__(context)


class ChatgptSessionsLayoutTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def make_db(self, relative, new_schema=True):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute(CONVERSATION)
        con.execute(NEW_MESSAGE if new_schema else OLD_MESSAGE)
        con.execute(NEW_CHUNK if new_schema else OLD_CHUNK)
        for conv in ('c1', 'c2'):
            con.execute('INSERT INTO DBConversation VALUES (?, ?)',
                        (conv, json.dumps({'id': conv, 'title': f'Title {conv}'})))
        if new_schema:
            rows = [('client-created-root', 'c1', message('c1', 'system', '')),
                    ('client-created-root', 'c2', message('c2', 'system', '')),
                    ('m1', 'c1', message('c1', 'user', 'first')),
                    ('m2', 'c2', message('c2', 'user', 'second'))]
            for msg_id, conv, body in rows:
                con.execute('INSERT INTO DBMessage VALUES (?, ?)', (msg_id, conv))
                half = len(body) // 2
                con.execute('INSERT INTO DBMessageChunk VALUES (?, ?, 1, ?)',
                            (msg_id, conv, body[half:].encode()))
                con.execute('INSERT INTO DBMessageChunk VALUES (?, ?, 0, ?)',
                            (msg_id, conv, body[:half].encode()))
        else:
            for msg_id, conv, body in (('m1', 'c1', message('c1', 'user', 'first')),
                                       ('m2', 'c2', message('c2', 'assistant', 'reply'))):
                con.execute('INSERT INTO DBMessage VALUES (?, ?)', (msg_id, conv))
                con.execute('INSERT INTO DBMessageChunk VALUES (?, 0, ?)', (msg_id, body.encode()))
        con.commit()
        con.close()
        return path

    def test_paths_match_the_sessions_layout(self):
        for module, key in ((chatgpt, 'get_chatgpt'), (chatgpt2, 'get_chatpgt2')):
            patterns = module.__artifacts_v2__[key]['paths']
            self.assertTrue(any(fnmatch.fnmatchcase('root/' + SESSION_DB, p) for p in patterns),
                            key)
        patterns = chatgpt.__artifacts_v2__['get_chatgpt_user']['paths']
        self.assertTrue(any(fnmatch.fnmatchcase('root/' + SESSION_PREFS + 'user-abc_user.json', p)
                            for p in patterns))

    def test_a_root_message_id_shared_by_conversations_gives_one_row_each(self):
        db = self.make_db(SESSION_DB)
        _headers, (rows, _html), _source = run(chatgpt2, 'get_chatpgt2', [db])
        got = sorted((r[7], r[6], r[2], r[4]) for r in rows)
        self.assertEqual(got, [('c1', 'client-created-root', 'system', ''),
                               ('c1', 'm1', 'user', 'first'),
                               ('c2', 'client-created-root', 'system', ''),
                               ('c2', 'm2', 'user', 'second')])
        self.assertEqual({r[3] for r in rows}, {'Title c1', 'Title c2'})

    def test_conversation_id_falls_back_to_the_chunk_row(self):
        db = self.make_db(SESSION_DB)
        con = sqlite3.connect(db)
        for msg_id, value in (('m1', None), ('m2', '')):
            chunks = [r[0] for r in con.execute(
                'SELECT chunk FROM DBMessageChunk WHERE messageId = ? ORDER BY chunkIndex',
                (msg_id,))]
            stored = json.loads(b''.join(chunks).decode())
            if value is None:
                del stored['conversation_id']
            else:
                stored['conversation_id'] = value
            con.execute('DELETE FROM DBMessageChunk WHERE messageId = ?', (msg_id,))
            conv = 'c1' if msg_id == 'm1' else 'c2'
            con.execute('INSERT INTO DBMessageChunk VALUES (?, ?, 0, ?)',
                        (msg_id, conv, json.dumps(stored).encode()))
        con.commit()
        con.close()
        _headers, (rows, _html), _source = run(chatgpt2, 'get_chatpgt2', [db])
        got = {r[6]: (r[7], r[3]) for r in rows if r[6] in ('m1', 'm2')}
        self.assertEqual(got, {'m1': ('c1', 'Title c1'), 'm2': ('c2', 'Title c2')})

    def test_the_older_chunk_schema_still_reads(self):
        db = self.make_db('data/com.openai.chatgpt/databases/user-abc__2222_conversations.db',
                          new_schema=False)
        _headers, (rows, _html), _source = run(chatgpt2, 'get_chatpgt2', [db])
        self.assertEqual(sorted((r[6], r[4]) for r in rows), [('m1', 'first'), ('m2', 'reply')])

    def test_metadata_reads_the_sessions_database(self):
        db = self.make_db(SESSION_DB)
        _headers, rows, _source = run(chatgpt, 'get_chatgpt', [db])
        self.assertEqual(sorted(r[3] for r in rows), ['Title c1', 'Title c2'])
        self.assertEqual({r[1] for r in rows}, {'user-abc__2222'})

    def write_prefs(self, name, payload):
        path = self.root / SESSION_PREFS / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload), encoding='utf-8')
        return path

    def test_json_preferences_are_read_from_d(self):
        user = self.write_prefs('user-abc_user.json', {'v': 1, 'd': {
            'id': 'user-abc', 'email': 'someone@example.com', 'name': 'Some One',
            'created': 1767225600, 'picture': ''}})
        _headers, rows, _source = run(chatgpt, 'get_chatgpt_user', [user])
        self.assertEqual(rows[0][1:4], ('user-abc', 'someone@example.com', 'Some One'))
        settings = self.write_prefs('user-abc__2222_user_settings.json', {'v': 1, 'd': {
            'history_disabled': True}})
        _headers, rows, _source = run(chatgpt, 'get_chatgpt_usersettings', [settings])
        self.assertTrue(rows[0][0])

    def test_json_account_and_instruction_preferences(self):
        account = {'account_id': 'acc-1', 'account_user_id': 'au-1', 'plan_type': 'free',
                   'structure': 'personal', 'subscription': {'plan': 'free'}}
        status = self.write_prefs('user-abc_accountstatus.json', {'v': 1, 'd': {
            'accounts': {'acc-1': account}}})
        _headers, rows, _source = run(chatgpt, 'get_chatgpt_accountstatus', [status])
        self.assertEqual(rows[0][:4], ('acc-1', 'acc-1', 'au-1', 'free'))
        state = self.write_prefs('user-abc_accountuser_state.json', {'v': 1, 'd': {
            'active_account_id': 'acc-1',
            'available_account_users': [{'account': account, 'user': {'id': 'user-abc'}}]}})
        _headers, rows, _source = run(chatgpt, 'get_chatgpt_accountuserstate', [state])
        self.assertEqual(rows[0][1:4], ('Yes', 'acc-1', 'user-abc'))
        instructions = self.write_prefs('user-abc__2222_custom_instructions.json', {'v': 1, 'd': {
            'enabled': True, 'about_user_message': 'about', 'about_model_message': 'model'}})
        _headers, rows, _source = run(chatgpt, 'get_chatgpt_custominstructions', [instructions])
        self.assertEqual(rows, [(True, 'about', 'model')])

    def test_json_without_d_gives_no_row(self):
        user = self.write_prefs('user-abc_user.json', {'id': 'user-abc'})
        _headers, rows, _source = run(chatgpt, 'get_chatgpt_user', [user])
        self.assertEqual(rows, [])


if __name__ == '__main__':
    unittest.main()
