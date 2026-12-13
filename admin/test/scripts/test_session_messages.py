"""sessionMessages decrypts Session's message database with the key from secrets.json.

Structure copied from one seen on a private sample (session.db: the CREATE TABLE statements of
thread, sms, mms, part, session_contact_database and groups); every value replaced with an example
value invented here. The databases are plaintext SQLite files written here, and decrypt_sqlcipher_db is
replaced by a stand-in that "authenticates" a file only for the key and SQLCipher setting stored
in it, so the test covers which keys and settings are tried, not the cipher (sqlcipher_decrypt has
its own tests). The cases are the path patterns (decoys beside them), the owner's database under
/data/data and /data/user/0 (read once), a second Android user under /data/user/10 with its own
key, exact rows from sms and mms, the database's own user's key tried first, a script_output that is not
a list skipped, and a run without a usable key (logged by error type, no rows, the database still a
source, and the unverified decrypted copy deleted from the report folder).
"""
import fnmatch
import json
import os
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import sessionMessages as module

PACKAGE = 'network.loki.messenger'

# The tables the module reads, as stored (session.db, user_version 72).
REAL_TABLES = """
CREATE TABLE thread (_id INTEGER PRIMARY KEY, date INTEGER DEFAULT 0, message_count INTEGER DEFAULT 0,
    recipient_ids TEXT, snippet TEXT, snippet_cs INTEGER DEFAULT 0, read INTEGER DEFAULT 1,
    type INTEGER DEFAULT 0, error INTEGER DEFAULT 0, snippet_type INTEGER DEFAULT 0,
    snippet_uri TEXT DEFAULT NULL, archived INTEGER DEFAULT 0, status INTEGER DEFAULT 0,
    delivery_receipt_count INTEGER DEFAULT 0, expires_in INTEGER DEFAULT 0, last_seen INTEGER DEFAULT 0,
    has_sent INTEGER DEFAULT 0, read_receipt_count INTEGER DEFAULT 0, unread_count INTEGER DEFAULT 0,
    is_pinned INTEGER DEFAULT 0, unread_mention_count INTEGER DEFAULT 0, snippet_content TEXT DEFAULT NULL);
CREATE TABLE sms (_id integer PRIMARY KEY, thread_id INTEGER, address TEXT, address_device_id INTEGER DEFAULT 1,
    person INTEGER, date INTEGER, date_sent INTEGER, protocol INTEGER, read INTEGER DEFAULT 0,
    status INTEGER DEFAULT -1,type INTEGER, reply_path_present INTEGER, delivery_receipt_count INTEGER DEFAULT 0,
    subject TEXT, body TEXT, mismatched_identities TEXT DEFAULT NULL, service_center TEXT,
    subscription_id INTEGER DEFAULT -1, expires_in INTEGER DEFAULT 0, expire_started INTEGER DEFAULT 0,
    notified DEFAULT 0, read_receipt_count INTEGER DEFAULT 0, unidentified INTEGER DEFAULT 0,
    is_deleted GENERATED ALWAYS AS ((type & 31) IN (28, 19)) VIRTUAL, reactions_unread INTEGER DEFAULT 0,
    has_mention INTEGER DEFAULT 0, is_group_update BOOL GENERATED ALWAYS AS (type & 524288 != 0) VIRTUAL);
CREATE TABLE mms (_id INTEGER PRIMARY KEY AUTOINCREMENT, thread_id INTEGER, date INTEGER, date_received INTEGER,
    msg_box INTEGER, read INTEGER DEFAULT 0, m_id TEXT, sub TEXT, sub_cs INTEGER, body TEXT, part_count INTEGER,
    ct_t TEXT, ct_l TEXT, address TEXT, address_device_id INTEGER, exp INTEGER, m_cls TEXT, m_type INTEGER,
    v INTEGER, m_size INTEGER, pri INTEGER, rr INTEGER, rpt_a INTEGER, resp_st INTEGER, st INTEGER, tr_id TEXT,
    retr_st INTEGER, retr_txt TEXT, retr_txt_cs INTEGER, read_status INTEGER, ct_cls INTEGER, resp_txt TEXT,
    d_tm INTEGER, delivery_receipt_count INTEGER DEFAULT 0, mismatched_identities TEXT DEFAULT NULL,
    network_failures TEXT DEFAULT NULL, d_rpt INTEGER, subscription_id INTEGER DEFAULT -1,
    expires_in INTEGER DEFAULT 0, expire_started INTEGER DEFAULT 0, notified INTEGER DEFAULT 0,
    read_receipt_count INTEGER DEFAULT 0, quote_id INTEGER DEFAULT 0, quote_author TEXT, quote_body TEXT,
    quote_attachment INTEGER DEFAULT -1, quote_missing INTEGER DEFAULT 0, shared_contacts TEXT,
    unidentified INTEGER DEFAULT 0, previews TEXT,
    is_deleted GENERATED ALWAYS AS ((msg_box & 31) IN (28, 19)) VIRTUAL,
    message_request_response INTEGER DEFAULT 0, reactions_unread INTEGER DEFAULT 0,
    reactions_last_seen INTEGER DEFAULT 0, has_mention INTEGER DEFAULT 0,
    is_group_update BOOL GENERATED ALWAYS AS (msg_box & 524288 != 0) VIRTUAL, message_content TEXT DEFAULT NULL);
CREATE TABLE part (_id INTEGER PRIMARY KEY, mid INTEGER, seq INTEGER DEFAULT 0, ct TEXT, name TEXT, chset INTEGER,
    cd TEXT, fn TEXT, cid TEXT, cl TEXT, ctt_s INTEGER, ctt_t TEXT, encrypted INTEGER, pending_push INTEGER,
    _data TEXT, data_size INTEGER, file_name TEXT, thumbnail TEXT, aspect_ratio REAL, unique_id INTEGER NOT NULL,
    digest BLOB, fast_preflight_id TEXT, voice_note INTEGER DEFAULT 0, data_random BLOB, thumbnail_random BLOB,
    quote INTEGER DEFAULT 0, width INTEGER DEFAULT 0, height INTEGER DEFAULT 0, caption TEXT DEFAULT NULL,
    url TEXT, sticker_pack_id TEXT DEFAULT NULL, sticker_pack_key DEFAULT NULL, sticker_id INTEGER DEFAULT -1,
    audio_visual_samples BLOB, audio_duration INTEGER);
CREATE TABLE session_contact_database (session_id STRING PRIMARY KEY, name TEXT DEFAULT NULL,
    nickname TEXT DEFAULT NULL, profile_picture_url TEXT DEFAULT NULL, profile_picture_file_name TEXT DEFAULT NULL,
    profile_picture_encryption_key BLOB DEFAULT NULL, thread_id INTEGER DEFAULT -1, is_trusted INTEGER DEFAULT 0);
CREATE TABLE groups (_id INTEGER PRIMARY KEY, group_id TEXT, title TEXT, members TEXT, zombie_members TEXT,
    avatar BLOB, avatar_id INTEGER, avatar_key BLOB, avatar_content_type TEXT, avatar_relay TEXT,
    timestamp INTEGER, active INTEGER DEFAULT 1, avatar_digest BLOB, avatar_url TEXT, admins TEXT,
    mms INTEGER DEFAULT 0, updated INTEGER DEFAULT 0);
"""


def fake_decrypt(path, key, output, **kwargs):
    """Copy the plaintext test database when key and setting match the ones stored in it."""
    con = sqlite3.connect(path)
    wanted = con.execute('SELECT key, algorithm, iterations FROM test_key').fetchone()
    con.close()
    shutil.copyfile(path, output)  # written whether or not the key is right, as the real decryption does
    if wanted != (key, kwargs['hmac_algorithm'], kwargs['kdf_iterations']):
        return 2, 0
    return 2, 2


class SessionMessagesTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.out = self.root / 'out'

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _database(self, prefix, key, sms, mms=None, extra=()):
        path = self.root / prefix / PACKAGE / 'databases' / 'session.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE test_key (key TEXT, algorithm TEXT, iterations INTEGER)')
        con.executescript(REAL_TABLES)
        con.execute('INSERT INTO test_key VALUES (?, ?, ?)', (key, 'sha512', 1))
        con.executemany('INSERT INTO thread (_id, recipient_ids) VALUES (?, ?)', [(1, '05aa'), (2, 'group-1')])
        con.executemany('INSERT INTO sms (_id, thread_id, address, date_sent, date, type, body, expires_in) '
                        'VALUES (?, ?, ?, ?, ?, ?, ?, ?)', sms)
        con.executemany('INSERT INTO mms (_id, thread_id, address, date, date_received, msg_box, body, '
                        'expires_in, quote_author, quote_body) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', mms or [])
        for statement, rows in extra:
            con.executemany(statement, rows)
        con.commit()
        con.close()
        return str(path)

    def _secrets(self, keys, text=None, entries=None):
        path = self.root / 'extra' / 'Secrets' / 'secrets.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        entries = entries or [
            {'app': PACKAGE, 'script_output': 1},
            {'app': PACKAGE, 'script_output': [{'payload': {'sqlite db key': key}} for key in keys]},
            {'app': 'org.thoughtcrime.securesms', 'script_output': [{'payload': {'sqlite db key': 'other'}}]}]
        path.write_text(text if text is not None else json.dumps(entries), encoding='utf-8')
        return str(path)

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths, get_report_folder=lambda: str(self.out),
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'decrypt_sqlcipher_db', side_effect=fake_decrypt) as decrypt, \
                mock.patch.object(module, 'logfunc') as log:
            result = module.get_sessionMessages.__wrapped__(context)
        return result, decrypt, log

    def test_path_patterns_are_anchored_on_the_package(self):
        patterns = module.__artifacts_v2__['get_sessionMessages']['paths']
        matches = lambda path: any(fnmatch.fnmatch(path, pattern) for pattern in patterns)
        for path in (f'/data/data/{PACKAGE}/databases/session.db', f'/data/user/10/{PACKAGE}/databases/signal_v4.db-wal',
                     f'/data/data/{PACKAGE}/databases/signal.db', '/extra/Secrets/secrets.json'):
            self.assertTrue(matches(path), path)
        for path in ('/data/data/org.thoughtcrime.securesms/databases/signal.db',
                     f'/data/data/{PACKAGE}/databases/session_attachments.db', '/extra/secrets.json'):
            self.assertFalse(matches(path), path)

    def test_messages_owner_views_once_and_second_user_with_its_own_key(self):
        sms = [(1, 1, '05aa', 1_700_000_000_000, 1_700_000_001_000, 20, 'hi', 0),
               (2, 1, '05aa', 1_700_000_002_000, 1_700_000_002_000, 23, 'hello back', 60_000)]
        mms = [(5, 2, '05bb', 1_700_000_003_000, 1_700_000_004_000, 19 | 0x2000, None, None, '05aa', 'hi')]
        extra = (('INSERT INTO part (mid, unique_id) VALUES (?, ?)', [(5, 1), (5, 2)]),
                 ('INSERT INTO session_contact_database (session_id, name, nickname) VALUES (?, ?, ?)', [('05aa', 'Alice', 'Al')]),
                 ('INSERT INTO "groups" (group_id, title) VALUES (?, ?)', [('group-1', 'Book club')]))
        owner = self._database('data/data', 'key-owner', sms, mms, extra)
        owner_view = self._database('data/user/0', 'key-owner', sms, mms, extra)
        second = self._database('data/user/10', 'key-ten', [(9, 1, '05cc', 1_700_000_005_000, None, 20, 'yo', None)])
        secrets = self._secrets(['key-owner', 'key-ten'])

        (headers, rows, source), decrypt, _log = self._run([owner, owner_view, second, secrets])

        self.assertEqual(headers[0], ('Date Sent', 'datetime'))
        self.assertEqual(len(headers), 17)
        self.assertEqual(len(rows), 4)
        incoming, outgoing, media, other_user = rows
        self.assertEqual(str(incoming[0])[:19], '2023-11-14 22:13:20')
        self.assertEqual(str(incoming[1])[:19], '2023-11-14 22:13:21')
        self.assertEqual(incoming[2:], ('0', 1, 1, '05aa', 'Al', 'Al', 'Incoming', 'hi', '', '', 0, '', '', 'sms',
                                        'session.db'))
        self.assertEqual(outgoing[5:15], ('', 'Al', 'Local user', 'Outgoing', 'hello back', '', '', 0, '', 60))
        self.assertEqual(media[2:16], ('0', 2, 5, '05bb', 'Book club', '05bb', 'Incoming', '', 'Yes',
                                       'Screenshot taken', 2, 'Al: hi', '', 'mms'))
        self.assertEqual(other_user[2:10], ('10', 1, 9, '05cc', '05aa', '05cc', 'Incoming', 'yo'))
        self.assertFalse(other_user[1])
        self.assertEqual(source.split('\n'), [owner, second, secrets])
        tried = [(call.args[1], call.kwargs['hmac_algorithm'], call.kwargs['kdf_iterations'])
                 for call in decrypt.call_args_list]
        self.assertEqual(tried, [('key-owner', 'sha512', 1),
                                 ('key-owner', 'sha512', 1), ('key-owner', 'sha512', 256000),
                                 ('key-owner', 'sha1', 1), ('key-ten', 'sha512', 1)])

    def test_without_a_usable_key_nothing_is_reported_and_it_is_logged(self):
        database = self._database('data/data', 'key-owner', [(1, 1, '05aa', 1, 1, 20, 'hi', 0)])
        (_, rows, source), decrypt, log = self._run([database])
        self.assertEqual((rows, source), ([], database))
        decrypt.assert_not_called()
        self.assertIn('stay encrypted', str(log.call_args_list))

        broken = self._secrets([], text='{not json')
        (_, rows, _), _, log = self._run([database, broken])
        self.assertEqual(rows, [])
        self.assertIn('not read: JSONDecodeError', str(log.call_args_list))

        wrong = self._secrets(['wrong-key'])
        (_, rows, source), _, log = self._run([database, wrong])
        self.assertEqual((rows, source.split('\n')), ([], [database, wrong]))
        self.assertIn('authenticated', str(log.call_args_list))
        self.assertEqual(os.listdir(self.out / 'session_decrypted'), [])

    def test_the_database_users_own_key_is_tried_first(self):
        database = self._database('data/data', 'key-owner', [(1, 1, '05aa', 1, 1, 20, 'hi', 0)])
        secrets = self._secrets([], entries=[
            {'app': PACKAGE, 'user_id': 10, 'script_output': [{'payload': {'sqlite db key': 'key-ten'}}]},
            {'app': PACKAGE, 'user_id': 0, 'script_output': [{'payload': {'sqlite db key': 'key-owner'}}]}])
        (_, rows, _), decrypt, _ = self._run([database, secrets])
        self.assertEqual(len(rows), 1)
        self.assertEqual([call.args[1] for call in decrypt.call_args_list], ['key-owner'])
        self.assertEqual(len(os.listdir(self.out / 'session_decrypted')), 1)


    def test_a_key_that_is_not_text_is_skipped_and_the_next_key_is_used(self):
        database = self._database('data/data', 'key-owner', [(1, 1, '05aa', 1, 1, 20, 'hi', 0)])
        secrets = self._secrets([], entries=[
            {'app': PACKAGE, 'script_output': [{'payload': {'sqlite db key': ['a']}},
                                               {'payload': {'sqlite db key': {'a': 1}}},
                                               {'payload': {'sqlite db key': 'key-owner'}}]}])
        (_, rows, _), decrypt, _ = self._run([database, secrets])
        self.assertEqual(len(rows), 1)
        self.assertEqual([call.args[1] for call in decrypt.call_args_list], ['key-owner'])

    def test_a_non_empty_wal_is_logged_as_not_read(self):
        database = self._database('data/data', 'key-owner', [(1, 1, '05aa', 1, 1, 20, 'hi', 0)])
        secrets = self._secrets(['key-owner'])
        wal = database + '-wal'
        pathlib.Path(wal).write_bytes(b'')
        (_, rows, _), _, log = self._run([database, wal, secrets])
        self.assertEqual(len(rows), 1)
        self.assertNotIn('is not read', str(log.call_args_list))
        pathlib.Path(wal).write_bytes(b'x' * 32)
        (_, rows, _), _, log = self._run([database, wal, secrets])
        self.assertEqual(len(rows), 1)
        self.assertIn('session.db-wal is not read', str(log.call_args_list))

if __name__ == '__main__':
    unittest.main()
