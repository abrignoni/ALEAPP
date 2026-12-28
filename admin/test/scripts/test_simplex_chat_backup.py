"""SimpleX Chat reads the app's own backup, files_chat.db.bak, beside the live database: a record only the
backup holds is reported and marked, one both hold is reported once, and a backup with no live database is
read in full. Databases are plain SQLite with made-up rows, handed over in place of the decrypted ones."""
import fnmatch
import pathlib
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import simplexChat as sx

_LIVE = 'data/data/chat.simplex.app/files_chat.db'
_BAK = _LIVE + '.bak'
_SCHEMA = """
    CREATE TABLE contacts (contact_id, contact_profile_id, created_at, updated_at, chat_ts, local_display_name,
        favorite, deleted, contact_status, unread_chat, contact_used, enable_ntfs,
        is_user DEFAULT 0);
    CREATE TABLE contact_profiles (contact_profile_id, display_name, full_name, local_alias, incognito,
        contact_link{short_descr});
    CREATE TABLE chat_items (item_ts, created_at, updated_at, item_sent, contact_id, group_id, item_text,
        item_content, item_status, item_deleted, item_edited, item_deleted_ts, quoted_content, quoted_sent,
        item_live, timed_ttl, timed_delete_at, user_mention, chat_item_id, group_member_id, note_folder_id);
    CREATE TABLE groups (group_id, local_display_name, group_profile_id);
    CREATE TABLE group_profiles (group_profile_id, display_name);
    CREATE TABLE group_members (group_member_id, local_display_name, contact_profile_id, member_profile_id);
    CREATE TABLE files (created_at, updated_at, file_name, file_path, file_size, ci_file_status, contact_id,
        group_id, protocol, cancelled, file_crypto_key, file_crypto_nonce, chat_item_id, file_id);
    CREATE TABLE chat_item_versions (item_version_ts, created_at, updated_at, msg_content, chat_item_id,
        chat_item_version_id);
    CREATE TABLE chat_item_reactions (reaction_ts, created_at, updated_at, reaction, reaction_sent, contact_id,
        group_id, shared_msg_id, chat_item_reaction_id);
"""


class SimplexBackup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.paths = {}

    def tearDown(self):
        self.tmp.cleanup()

    def _database(self, relative, items=(), contact='Contact A', short_descr=', short_descr', extra=''):
        """items: (id, creation day, text, status)."""
        path = pathlib.Path(self.tmp.name) / f'{len(self.paths)}.db'
        db = sqlite3.connect(path)
        db.executescript(_SCHEMA.format(short_descr=short_descr) + extra)
        db.execute('INSERT INTO contacts (contact_id, contact_profile_id) VALUES (1, 1)')
        db.execute('INSERT INTO contact_profiles (contact_profile_id, display_name) VALUES (1, ?)', (contact,))
        for item, day, text, status in items:
            db.execute('INSERT INTO chat_items (chat_item_id, item_ts, created_at, item_sent, contact_id, '
                       'item_text, item_status) VALUES (?, ?, ?, 0, 1, ?, ?)',
                       (item, f'2030-01-0{day} 00:00:00', f'2030-01-0{day} 00:00:00', text, status))
        db.commit()
        db.close()
        self.paths[relative] = path

    def _run(self, artifact):
        opened = [(relative, sqlite3.connect(path)) for relative, path in self.paths.items()]
        with patch.object(sx, '_databases', lambda _context: opened), \
                patch.object(sx, 'unique_files', lambda _context: []):
            headers, rows, source = artifact.__wrapped__(SimpleNamespace())
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows], source.split('\n')

    @staticmethod
    def _marks(rows):
        return sorted((r['Message'], r['Record Origin'], r['Recovery Method'], r['Recovery Location'])
                      for r in rows)

    def test_pattern_matches_the_backup(self):
        for name, artifact in sx.__artifacts_v2__.items():
            self.assertTrue(any(fnmatch.fnmatchcase('root/' + _BAK, p) for p in artifact['paths']), name)

    _CHATS = """
        INSERT INTO groups VALUES (1, 'club_1', 1), (2, 'team', NULL), (3, 'club_2', 2);
        INSERT INTO group_profiles VALUES (1, 'Club'), (2, 'Club');
        INSERT INTO contact_profiles (contact_profile_id, display_name) VALUES (7, 'Member profile'), (8, 'Shared');
        INSERT INTO group_members VALUES (5, 'member', 8, 7), (6, 'other', 8, NULL);
        INSERT INTO chat_items (chat_item_id, item_ts, created_at, item_sent, item_text, group_id, group_member_id,
            note_folder_id) VALUES
            (11, '2030-01-01 00:00:00', '2030-01-01 00:00:00', 0, 'club in', 1, 5, NULL),
            (12, '2030-01-02 00:00:00', '2030-01-02 00:00:00', 1, 'club out', 1, NULL, NULL),
            (13, '2030-01-03 00:00:00', '2030-01-03 00:00:00', 0, 'team in', 2, 6, NULL),
            (14, '2030-01-04 00:00:00', '2030-01-04 00:00:00', 0, 'team, no member', 2, NULL, NULL),
            (15, '2030-01-05 00:00:00', '2030-01-05 00:00:00', 1, 'note', NULL, NULL, 1),
            (16, '2030-01-06 00:00:00', '2030-01-06 00:00:00', 0, 'note in', NULL, NULL, 1),
            (17, '2030-01-07 00:00:00', '2030-01-07 00:00:00', 1, 'same name', 3, NULL, NULL);
        """

    def test_groups_and_notes_are_their_own_chats(self):
        self._database(_LIVE, [(1, 1, 'direct', 'read')], extra=self._CHATS)
        rows, _ = self._run(sx.simplex_messages)
        self.assertEqual({r['Message']: (r['Chat'], r['Sender'], r['Conversation Key']) for r in rows}, {
            'direct': ('Contact A', 'Contact A', '0/contact/1/Contact A'),
            'club in': ('Club', 'Member profile', '0/group/1/Club'),
            'club out': ('Club', 'Account Holder', '0/group/1/Club'),
            'team in': ('team', 'Shared', '0/group/2/team'),
            'team, no member': ('team', '', '0/group/2/team'),
            'note': ('Private notes', 'Account Holder', '0/notes/1/Private notes'),
            'same name': ('Club', 'Account Holder', '0/group/3/Club'),
            'note in': ('Private notes', '', '0/notes/1/Private notes')})

    def test_one_contact_of_two_android_users_is_two_conversations(self):
        self._database(_LIVE, [(1, 1, 'owner', 'read')])
        self._database('data/user/10/chat.simplex.app/files_chat.db', [(1, 1, 'second user', 'read')])
        rows, _ = self._run(sx.simplex_messages)
        self.assertEqual({r['Message']: r['Conversation Key'] for r in rows},
                         {'owner': '0/contact/1/Contact A', 'second user': '10/contact/1/Contact A'})

    def test_record_only_the_backup_holds(self):
        self._database(_LIVE, [(1, 1, 'both', 'read')], contact='New name')
        self._database(_BAK, [(1, 1, 'both', 'new'), (2, 2, 'backup only', 'new')], contact='Old name')
        rows, source = self._run(sx.simplex_messages)
        self.assertEqual(self._marks(rows), [
            ('backup only', 'App backup', 'Backup database read', 'files_chat.db.bak'),
            ('both', 'Live', '', '')])
        self.assertEqual({r['Message']: (r['Chat'], r['Sender'], r['Source File']) for r in rows},
                         {'both': ('New name', 'New name', _LIVE), 'backup only': ('Old name', 'Old name', _BAK)})
        self.assertEqual(source, [_LIVE, _BAK])

    def test_same_records_not_repeated(self):
        for relative in (_LIVE, _BAK):
            self._database(relative, [(1, 1, 'both', 'read')])
        rows, source = self._run(sx.simplex_messages)
        self.assertEqual(self._marks(rows), [('both', 'Live', '', '')])
        self.assertEqual(source, [_LIVE])

    def test_same_id_with_another_creation_time_is_another_record(self):
        self._database(_LIVE, [(1, 1, 'imported', 'read')])
        self._database(_BAK, [(1, 2, 'replaced', 'read')])
        self.assertEqual([m[:2] for m in self._marks(self._run(sx.simplex_messages)[0])],
                         [('imported', 'Live'), ('replaced', 'App backup')])

    def test_earlier_text_of_a_message(self):
        self._database(_LIVE, [(1, 1, 'after', 'read')])
        self._database(_BAK, [(1, 1, 'before', 'read')])
        self.assertEqual(self._marks(self._run(sx.simplex_messages)[0]), [
            ('after', 'Live', '', ''),
            ('before', 'Earlier version', 'Backup database read', 'files_chat.db.bak')])

    def test_backup_without_live_database_is_read_in_full(self):
        self._database(_BAK, [(1, 1, 'one', 'read'), (2, 2, 'two', 'read')])
        rows, source = self._run(sx.simplex_messages)
        self.assertEqual([m[:2] for m in self._marks(rows)], [('one', 'App backup'), ('two', 'App backup')])
        self.assertEqual(source, [_BAK])
        rows, source = self._run(sx.simplex_contacts)
        self.assertEqual([(r['Display Name'], r['Source File']) for r in rows], [('Contact A', _BAK)])
        self.assertEqual(source, [_BAK])

    def test_contacts_come_from_the_live_database_when_there_is_one(self):
        self._database(_BAK, contact='Old name')
        self._database(_LIVE, contact='New name')
        rows, source = self._run(sx.simplex_contacts)
        self.assertEqual([r['Display Name'] for r in rows], ['New name'])
        self.assertEqual(source, [_LIVE])

    def test_the_accounts_own_row_is_told_apart(self):
        self._database(_LIVE, extra='INSERT INTO contacts (contact_id, contact_profile_id, is_user) VALUES (2, 2, 1);'
                       "INSERT INTO contact_profiles (contact_profile_id, display_name) VALUES (2, 'Own name');")
        rows, _source = self._run(sx.simplex_contacts)
        self.assertEqual(sorted((r['Display Name'], r['Is User (as stored)']) for r in rows),
                         [('Contact A', '0'), ('Own name', '1')])

    def test_column_the_backup_lacks_is_empty(self):
        self._database(_BAK, short_descr='')
        rows, _source = self._run(sx.simplex_contacts)
        self.assertEqual([(r['Display Name'], r['Short Description']) for r in rows], [('Contact A', '')])

    def test_backup_pairs_with_its_own_user_only(self):
        other = 'data/user/10/chat.simplex.app/files_chat.db.bak'
        self._database(_LIVE, [(1, 1, 'both', 'read')])
        self._database('data/user/0/chat.simplex.app/files_chat.db.bak', [(1, 1, 'both', 'read')])
        self._database(other, [(1, 1, 'both', 'read')])
        rows, source = self._run(sx.simplex_messages)
        self.assertEqual([m[:2] for m in self._marks(rows)], [('both', 'App backup'), ('both', 'Live')])
        self.assertEqual(source, [_LIVE, other])

    def test_files_versions_and_reactions(self):
        row = ("INSERT INTO files (file_id, created_at, file_name) VALUES ({0}, 'c{0}', 'f{0}');"
               "INSERT INTO chat_item_versions (chat_item_version_id, created_at) VALUES ({0}, 'c{0}');"
               "INSERT INTO chat_item_reactions (chat_item_reaction_id, created_at) VALUES ({0}, 'c{0}');")
        self._database(_LIVE, extra=row.format(1))
        self._database(_BAK, extra=row.format(1) + row.format(2))
        for artifact, key in ((sx.simplex_files, 'File ID'), (sx.simplex_message_edits, 'Version ID'),
                              (sx.simplex_reactions, 'Reaction ID')):
            rows, _source = self._run(artifact)
            self.assertEqual(sorted((r[key], r['Record Origin'], r['Recovery Location']) for r in rows),
                             [('1', 'Live', ''), ('2', 'App backup', 'files_chat.db.bak')], key)

    def test_refused_backup_leaves_the_live_rows(self):
        self._database(_LIVE, [(1, 1, 'live', 'read')])
        files = ['Secrets/secrets.json', _LIVE, _BAK]
        logged = []

        def opened(path, _key):
            return None if path == _BAK else sqlite3.connect(self.paths[_LIVE])
        with patch.object(sx, 'unique_files', lambda _context: files), \
                patch.object(sx, '_passphrases', lambda _files: [('0', 'made up')]), \
                patch.object(sx, '_open_decrypted', opened), patch.object(sx, 'logfunc', logged.append):
            _headers, rows, source = sx.simplex_messages.__wrapped__(
                SimpleNamespace(get_relative_path=lambda p: p))
        self.assertEqual((len(rows), source), (1, _LIVE))
        self.assertEqual(logged, [f'SimpleX Chat: no key from secrets.json opened {_BAK}'])


if __name__ == '__main__':
    unittest.main()
