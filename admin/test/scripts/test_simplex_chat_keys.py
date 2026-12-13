"""SimpleX Chat refuses a key that authenticates no page, and tries its own Android user's secrets.json
key before the others. secrets.json has the shape of the acquisition's file (app, user_id, script_output
payload); the keys are made up and the decryption is mocked: a wrong key writes a copy that authenticates no
page, as the decryptor does."""
import json
import pathlib
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import simplexChat as sx


class SimplexKeys(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.root = pathlib.Path(self.tmp.name)
        self.tried = []

    def tearDown(self):
        self.tmp.cleanup()

    def _fake(self, right):
        def fake(_source, key, output, **_kwargs):
            self.tried.append(key)
            if key != right:  # a wrong key still writes a copy, of unreadable pages
                pathlib.Path(output).write_bytes(bytes(4096))
                return 4, 0
            pathlib.Path(output).unlink(missing_ok=True)  # the decryptor overwrites its output
            db = sqlite3.connect(output)
            db.execute('CREATE TABLE IF NOT EXISTS t (v)')
            db.commit()
            db.close()
            return 4, 4
        return fake

    def _databases(self, entries, right):
        secrets = self.root / 'Secrets' / 'secrets.json'
        secrets.parent.mkdir()
        secrets.write_text(json.dumps([
            {'app': sx._PACKAGE, 'user_id': user,  # pylint: disable=protected-access
             'script_output': [{'payload': {sx._PAYLOAD_KEY: key}}]}  # pylint: disable=protected-access
            for user, key in entries]), encoding='utf-8')
        database = self.root / 'data/data/chat.simplex.app/files' / sx._DATABASE  # pylint: disable=protected-access
        files = [str(secrets), str(database)]
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with patch.object(tempfile, 'tempdir', self.tmp.name), \
                patch.object(sx, 'decrypt_sqlcipher_db', self._fake(right)), \
                patch.object(sx, 'unique_files', lambda c: c.get_files_found()), \
                patch.object(sx, 'logfunc'):
            opened = sx._databases(context)  # pylint: disable=protected-access
        for _, connection in opened:
            connection.close()
        return opened

    def test_wrong_key_refused(self):
        self.assertEqual(self._databases([(0, 'wrong')], 'right'), [])

    def test_wrong_key_copy_deleted(self):
        self._databases([(0, 'wrong')], 'right')
        self.assertEqual(self.tried, ['wrong'])
        self.assertEqual(list((self.root / 'aleapp_simplex').iterdir()), [])

    def test_unreadable_copy_deleted(self):
        def unreadable(_source, _key, output, **_kwargs):
            pathlib.Path(output).write_bytes(b'not a database' * 400)
            return 4, 4
        with patch.object(self, '_fake', lambda _right: unreadable):
            self.assertEqual(self._databases([(0, 'k0')], 'k0'), [])
        self.assertEqual(list((self.root / 'aleapp_simplex').iterdir()), [])

    def test_failed_decryption_copy_deleted(self):
        def failing(_source, _key, output, **_kwargs):
            pathlib.Path(output).write_bytes(bytes(4096))
            raise ValueError('made up')
        with patch.object(self, '_fake', lambda _right: failing):
            self.assertEqual(self._databases([(0, 'k0')], 'k0'), [])
        self.assertEqual(list((self.root / 'aleapp_simplex').iterdir()), [])

    def test_script_output_not_a_list_skipped(self):
        secrets = self.root / 'secrets.json'
        secrets.write_text(json.dumps([
            {'app': sx._PACKAGE, 'user_id': 0,  # pylint: disable=protected-access
             'script_output': [{'payload': {sx._PAYLOAD_KEY: 'k0'}}]},  # pylint: disable=protected-access
            {'app': sx._PACKAGE, 'user_id': 10, 'script_output': 5}]),  # pylint: disable=protected-access
            encoding='utf-8')
        self.assertEqual(sx._passphrases([str(secrets)]), [('0', 'k0')])  # pylint: disable=protected-access

    def test_own_key_first(self):
        self.assertEqual(len(self._databases([(10, 'k10'), (0, 'k0')], 'k0')), 1)
        self.assertEqual(self.tried, ['k0'])

    def test_other_key_when_own_fails(self):
        self.assertEqual(len(self._databases([(0, 'k0'), (10, 'k10')], 'k10')), 1)
        self.assertEqual(self.tried, ['k0', 'k10'])


class SimplexBlobColumns(unittest.TestCase):
    """Contact Link and Shared Message ID are BLOB columns: text when printable UTF-8, else hex."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.database = str(pathlib.Path(self.tmp.name) / 'plain.db')

    def tearDown(self):
        self.tmp.cleanup()

    def _column(self, artifact, script, header):
        db = sqlite3.connect(self.database)
        db.executescript(script)
        db.close()
        opened = [('data/data/chat.simplex.app/files_chat.db', sqlite3.connect(self.database))]
        with patch.object(sx, '_databases', lambda _context: opened):
            headers, rows, _source = artifact.__wrapped__(SimpleNamespace())
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [row[names.index(header)] for row in rows]

    def test_contact_link(self):
        shown = self._column(sx.simplex_contacts, """
            CREATE TABLE contacts (contact_id, contact_profile_id, created_at, updated_at, chat_ts,
                local_display_name, favorite, deleted, contact_status, unread_chat, contact_used, enable_ntfs);
            CREATE TABLE contact_profiles (contact_profile_id, display_name, full_name, local_alias,
                incognito, contact_link, short_descr);
            INSERT INTO contacts (contact_id, contact_profile_id) VALUES (1, 1), (2, 2), (3, 3);
            INSERT INTO contact_profiles (contact_profile_id, contact_link)
                VALUES (1, CAST('simplex:/made-up' AS BLOB)), (2, X'FF00FE'), (3, NULL);""", 'Contact Link')
        self.assertEqual(sorted(shown), ['', 'ff00fe', 'simplex:/made-up'])

    def test_shared_message_id(self):
        shown = self._column(sx.simplex_reactions, """
            CREATE TABLE contacts (contact_id, contact_profile_id, local_display_name);
            CREATE TABLE contact_profiles (contact_profile_id, display_name);
            CREATE TABLE chat_item_reactions (reaction_ts, created_at, updated_at, reaction, reaction_sent,
                contact_id, group_id, shared_msg_id, chat_item_reaction_id);
            INSERT INTO chat_item_reactions (shared_msg_id, chat_item_reaction_id)
                VALUES (CAST('bWFkZS11cC1pZA==' AS BLOB), 1), (X'0102', 2);""", 'Shared Message ID')
        self.assertEqual(sorted(shown), ['0102', 'bWFkZS11cC1pZA=='])


if __name__ == '__main__':
    unittest.main()
