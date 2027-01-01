"""IMO messages from imofriends.db and imofriends_<number>.db under both IMO packages.

The stores are built with the columns the artifact reads; the values are made up.
"""
import fnmatch
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.artifacts import imo


class EvidenceContext:
    def __init__(self, root):
        self.root = root

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace('\\', '/')


def friends_db(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE messages (buid TEXT, imdata TEXT, last_message TEXT, timestamp INTEGER, '
               'message_type INTEGER, message_read INTEGER)')
    db.execute('INSERT INTO messages VALUES (?, NULL, ?, 1767225600000000000, 1, 1)', ('peer', text))
    db.commit()
    db.close()


class ImoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'evidence'

    def tearDown(self):
        self.temp.cleanup()

    def test_both_packages_and_both_file_names_are_read(self):
        friends_db(self.root / 'data/data/com.imo.android.imous/databases/imofriends.db', 'old name')
        friends_db(self.root / 'data/data/com.imo.android.imoim/databases/imofriends_123.db', 'new name')
        (self.root / 'data/data/com.imo.android.imoim/databases/imofriends_123.db-journal').write_bytes(b'')
        context = EvidenceContext(self.root)
        patterns = imo.__artifacts_v2__['get_imo_messages']['paths']
        for path in context.get_files_found():
            self.assertTrue(any(fnmatch.fnmatch('root/' + context.get_relative_path(path), pattern)
                                for pattern in patterns))
        _headers, rows, source = imo.get_imo_messages.__wrapped__(context)
        self.assertEqual(sorted(row[5] for row in rows), ['new name', 'old name'])
        self.assertEqual(len(source.split('\n')), 2)
        # The same buid in two databases stays in two conversations (Conversation Key, after the
        # Chat Partner buid column).
        self.assertEqual(sorted(row[11] for row in rows), [
            'data/data/com.imo.android.imoim/databases/imofriends_123.db/peer',
            'data/data/com.imo.android.imous/databases/imofriends.db/peer'])

    def test_chat_partner_name_comes_from_the_friends_display(self):
        path = self.root / 'data/data/com.imo.android.imous/databases/imofriends.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE messages (buid TEXT, imdata TEXT, last_message TEXT, timestamp INTEGER, '
                   'message_type INTEGER, message_read INTEGER)')
        db.execute('CREATE TABLE friends (buid TEXT, display TEXT, name TEXT)')
        db.execute("INSERT INTO friends VALUES ('known', 'Shown Name', 'other')")
        db.execute("INSERT INTO messages VALUES ('known', NULL, 'a', 1767225600000000000, 1, 1)")
        db.execute("INSERT INTO messages VALUES ('nofriend', NULL, 'b', 1767225600000000000, 1, 1)")
        db.commit()
        db.close()
        rows = {r['Last Message']: r for r in _rows(self.root)}
        # Display name where the friends table has one, the buid itself otherwise.
        self.assertEqual({t: r['Chat Partner Name'] for t, r in rows.items()},
                         {'a': 'Shown Name', 'b': 'nofriend'})
        # The buid stays in its own Chat Partner column.
        self.assertEqual({t: r['Chat Partner'] for t, r in rows.items()},
                         {'a': 'known', 'b': 'nofriend'})

    def test_accounts_are_read_from_both_packages(self):
        for package, uid in (('com.imo.android.imous', 'u1'), ('com.imo.android.imoim', 'u2')):
            path = self.root / f'data/data/{package}/databases/accountdb.db'
            path.parent.mkdir(parents=True, exist_ok=True)
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE account (uid TEXT, name TEXT)')
            db.execute('INSERT INTO account VALUES (?, ?)', (uid, 'Name'))
            db.commit()
            db.close()
        context = EvidenceContext(self.root)
        patterns = imo.__artifacts_v2__['get_imo_account']['paths']
        for path in context.get_files_found():
            self.assertTrue(any(fnmatch.fnmatch('root/' + context.get_relative_path(path), pattern)
                                for pattern in patterns))
        _headers, rows, source = imo.get_imo_account.__wrapped__(context)
        self.assertEqual(sorted((row[0], row[2]) for row in rows), [
            ('u1', 'data/data/com.imo.android.imous/databases/accountdb.db'),
            ('u2', 'data/data/com.imo.android.imoim/databases/accountdb.db')])
        self.assertEqual(len(source.split('\n')), 2)


NS = 1767225600000000000  # 2026-01-01 00:00:00 UTC in nanoseconds


def new_friends_db(path):
    """A store with the newer messages, calls and record schemas; values are made up."""
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE messages (buid TEXT, imdata TEXT, last_message TEXT, timestamp INTEGER, '
               'message_type INTEGER, message_read INTEGER, sender_timestamp_nano INTEGER)')
    db.execute('CREATE TABLE message_delete_record (_id INTEGER PRIMARY KEY, buid TEXT, '
               'sender_delete_ts INTEGER, delete_type INTEGER)')
    db.execute('CREATE TABLE message_replace_record (_id INTEGER PRIMARY KEY, buid TEXT, timestamp INTEGER, '
               'replace_sender_im_ts INTEGER, last_message TEXT, imdata TEXT, replace_message_status INTEGER)')
    db.execute('CREATE TABLE calls_only (_id INTEGER PRIMARY KEY, chat_type TEXT, call_type TEXT, buid TEXT, '
               'name TEXT, imdata TEXT, icon TEXT, last_message TEXT, timestamp INTEGER, duration INTEGER, '
               'state TEXT, initiator_uid TEXT, initiator_nickname TEXT, is_group INTEGER, conv_id TEXT, '
               'data_from INTEGER, call_history_data TEXT)')
    return db


class ImoRecordAndCallTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'evidence'
        self.path = self.root / 'data/data/com.imo.android.imoim/databases/imofriends_9.db'

    def tearDown(self):
        self.temp.cleanup()

    def messages(self):
        headers, rows, _source = imo.get_imo_messages.__wrapped__(EvidenceContext(self.root))
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_delete_and_edit_records_land_on_their_message(self):
        db = new_friends_db(self.path)
        db.execute('INSERT INTO messages VALUES (?, NULL, ?, ?, 1, 1, ?)', ('p', 'gone', NS, NS + 5))
        db.execute('INSERT INTO messages VALUES (?, NULL, ?, ?, 0, 1, ?)', ('p', 'edited', NS + 10, NS + 11))
        db.execute('INSERT INTO messages VALUES (?, NULL, ?, ?, 0, 1, ?)', ('p', 'plain', NS + 20, NS + 21))
        db.execute('INSERT INTO message_delete_record VALUES (1, ?, ?, 0)', ('p', NS + 5))
        db.execute('INSERT INTO message_delete_record VALUES (2, ?, ?, 2)', ('p', NS + 5))
        # status 1 then status 0 for the same message: status 0 is shown
        db.execute('INSERT INTO message_replace_record VALUES (1, ?, 0, ?, NULL, NULL, 1)', ('p', NS + 11))
        db.execute('INSERT INTO message_replace_record VALUES (2, ?, ?, ?, NULL, NULL, 0)',
                   ('p', NS + 60000000000, NS + 11))
        db.commit()
        db.close()
        rows = {r['Last Message']: r for r in self.messages()}
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows['gone']['Deletion Type'], 'Revoke, Sync delete')
        self.assertEqual(rows['gone']['Edit Record Timestamp'], '')
        self.assertEqual(rows['edited']['Deletion Type'], '')
        self.assertEqual(rows['edited']['Edit Record Status'], 0)
        self.assertEqual(str(rows['edited']['Edit Record Timestamp']), '2026-01-01 00:01:00+00:00')
        self.assertEqual((rows['plain']['Deletion Type'], rows['plain']['Edit Record Status']), ('', ''))
        self.assertEqual({r['Row Source'] for r in rows.values()}, {'messages'})

    def test_direction_and_sender(self):
        db = new_friends_db(self.path)
        db.execute('ALTER TABLE messages ADD COLUMN author TEXT')
        for text, buid, kind, author in (('sent', 'peer', 0, None), ('received', 'peer', 1, None),
                                         ('sent to group', 'group;', 0, 'owner;x'),
                                         ('from member', 'group;', 1, 'member;x'), ('other', 'peer', 7, None)):
            db.execute('INSERT INTO messages VALUES (?, NULL, ?, ?, ?, 1, ?, ?)', (buid, text, NS, kind, NS, author))
        db.execute('INSERT INTO message_delete_record VALUES (1, ?, ?, 0)', ('gone', NS))
        db.commit()
        db.close()
        rows = {r['Last Message']: (r['Direction'], r['From ID'], r['To ID']) for r in self.messages()}
        self.assertEqual(rows, {'sent': ('Outgoing', '', 'peer'), 'received': ('Incoming', 'peer', ''),
                                'sent to group': ('Outgoing', '', 'group;'),
                                'from member': ('Incoming', 'member;x', ''),
                                'other': (7, '', ''), '': ('', '', '')})
        # The sender shown must be empty on a row that is not known to be received.
        view = imo.__artifacts_v2__['get_imo_messages']['data_views']['conversation']
        self.assertEqual((view['senderColumn'], view['directionSentValue'], view['sentMessageStaticLabel']),
                         ('From ID', 'Outgoing', 'Local User'))

    def test_a_record_without_its_message_gets_its_own_row(self):
        db = new_friends_db(self.path)
        db.execute('INSERT INTO messages VALUES (?, NULL, ?, ?, 1, 1, ?)', ('p', 'kept', NS, NS + 1))
        db.execute('INSERT INTO message_delete_record VALUES (1, ?, ?, 7)', ('q', NS + 3000000000))
        db.commit()
        db.close()
        rows = self.messages()
        orphan = [r for r in rows if r['Row Source'] == 'record only']
        self.assertEqual(len(orphan), 1)
        self.assertEqual(orphan[0]['Chat Partner'], 'q')
        self.assertEqual(orphan[0]['Deletion Type'], 7)  # unknown code reported as stored
        self.assertEqual(str(orphan[0]['Timestamp']), '2026-01-01 00:00:03+00:00')
        self.assertEqual(orphan[0]['Last Message'], '')

    def test_old_messages_schema_reports_records_as_record_only(self):
        friends_db(self.path, 'old')
        db = sqlite3.connect(self.path)
        db.execute('CREATE TABLE message_delete_record (_id INTEGER PRIMARY KEY, buid TEXT, '
                   'sender_delete_ts INTEGER, delete_type INTEGER)')
        db.execute('INSERT INTO message_delete_record VALUES (1, ?, ?, 3)', ('peer', NS))
        db.commit()
        db.close()
        rows = self.messages()
        self.assertEqual(sorted(r['Row Source'] for r in rows), ['messages', 'record only'])
        self.assertEqual([r['Deletion Type'] for r in rows if r['Row Source'] == 'record only'], ['Burnt'])

    def test_calls_new_and_old_schema(self):
        db = new_friends_db(self.path)
        db.execute("INSERT INTO calls_only (chat_type, call_type, buid, name, timestamp, duration, state, "
                   "initiator_uid, initiator_nickname, is_group, conv_id) VALUES "
                   "('outgoing_audio_call', 'audio', 'b1', 'N1', ?, 4242, 'out_answered', NULL, NULL, 0, 'c1')",
                   (NS,))
        db.commit()
        db.close()
        old = self.root / 'data/data/com.imo.android.imous/databases/imofriends.db'
        old.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(old)
        db.execute('CREATE TABLE calls_only (_id INTEGER PRIMARY KEY, chat_type TEXT, call_type TEXT, buid TEXT, '
                   'name TEXT, imdata TEXT, icon TEXT, last_message TEXT, timestamp INTEGER)')
        db.execute("INSERT INTO calls_only (chat_type, call_type, buid, name, timestamp) VALUES "
                   "('incoming_video_call', 'video', 'b2', 'N2', ?)", (NS + 2000000000,))
        db.commit()
        db.close()
        context = EvidenceContext(self.root)
        patterns = imo.__artifacts_v2__['get_imo_calls']['paths']
        for path in context.get_files_found():
            self.assertTrue(any(fnmatch.fnmatch('root/' + context.get_relative_path(path), pattern)
                                for pattern in patterns))
        headers, rows, source = imo.get_imo_calls.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        rows = {r[names.index('Buddy ID')]: dict(zip(names, r)) for r in rows}
        self.assertEqual(len(source.split('\n')), 2)
        new, old_row = rows['b1'], rows['b2']
        self.assertEqual(str(new['Call Time']), '2026-01-01 00:00:00+00:00')
        self.assertEqual(new['Call Time (as stored)'], NS)
        self.assertEqual((new['Call Kind'], new['Media'], new['State'], new['Duration (as stored)']),
                         ('outgoing_audio_call', 'audio', 'out_answered', 4242))
        self.assertEqual((new['Group Call'], new['Conversation ID'], new['Name']), (0, 'c1', 'N1'))
        self.assertEqual((old_row['State'], old_row['Duration (as stored)'], old_row['Group Call']),
                         ('', '', ''))
        self.assertEqual(str(old_row['Call Time']), '2026-01-01 00:00:02+00:00')

    def test_store_without_calls_table_still_named_as_source(self):
        friends_db(self.path, 'x')
        _headers, rows, source = imo.get_imo_calls.__wrapped__(EvidenceContext(self.root))
        self.assertEqual(rows, [])
        self.assertTrue(source.endswith('imofriends_9.db'))


def _msg_db(path, imdata, buid='peer'):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE messages (buid TEXT, imdata TEXT, last_message TEXT, timestamp INTEGER, '
               'message_type INTEGER, message_read INTEGER)')
    db.execute('INSERT INTO messages VALUES (?, ?, ?, 1767225600000000000, 1, 1)', (buid, imdata, 'hi'))
    db.commit()
    db.close()


def _cache_file(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def _rows(root):
    headers, rows, _s = imo.get_imo_messages.__wrapped__(EvidenceContext(root))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


class ImoMediaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'evidence'

    def tearDown(self):
        self.temp.cleanup()

    def test_cached_attachment_is_matched_per_user_not_by_name(self):
        # Two users, same package, same cached file name, different bytes. Each message must
        # resolve to its own user's file, never the other's.
        pkg = 'com.imo.android.imous'
        _msg_db(self.root / f'data/data/{pkg}/databases/imofriends.db',
                '{"local_path": "/data/user/0/%s/cache/IMG_SAME.webp"}' % pkg)
        _msg_db(self.root / f'data/user/10/{pkg}/databases/imofriends.db',
                '{"local_path": "/data/user/10/%s/cache/IMG_SAME.webp"}' % pkg)
        _cache_file(self.root / f'data/data/{pkg}/cache/IMG_SAME.webp', b'USER0')
        _cache_file(self.root / f'data/user/10/{pkg}/cache/IMG_SAME.webp', b'USER10')
        with mock.patch.object(imo, 'check_in_media', side_effect=lambda p, n: Path(p).read_bytes().decode()):
            rows = _rows(self.root)
        got = {r['Database']: r['Attachment Media'] for r in rows if r['Row Source'] == 'messages'}
        self.assertEqual(got, {
            f'data/data/{pkg}/databases/imofriends.db': 'USER0',
            f'data/user/10/{pkg}/databases/imofriends.db': 'USER10'})

    def test_duplicate_storage_views_of_the_cache_file_resolve_to_one(self):
        pkg = 'com.imo.android.imous'
        _msg_db(self.root / f'data/data/{pkg}/databases/imofriends.db',
                '{"local_path": "/data/user/0/%s/cache/IMG_X.webp"}' % pkg)
        # The same cache file appears under two storage spellings of user 0; both collapse.
        _cache_file(self.root / f'data/data/{pkg}/cache/IMG_X.webp', b'SAME')
        _cache_file(self.root / f'data/user/0/{pkg}/cache/IMG_X.webp', b'SAME')
        with mock.patch.object(imo, 'check_in_media', side_effect=lambda p, n: 'MEDIA'):
            rows = [r for r in _rows(self.root) if r['Row Source'] == 'messages']
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Attachment Media'], 'MEDIA')

    def _snapshot_pair(self, live_bytes, snap_bytes):
        """A live store and a differing rollback snapshot of it, both naming the same cached
        file. Writes the snapshot cache only when snap_bytes is not None. Returns the package."""
        pkg = 'com.imo.android.imous'
        local = '/data/user/0/%s/cache/IMG.webp' % pkg
        _msg_db(self.root / f'data/data/{pkg}/databases/imofriends.db',
                '{"local_path": "%s"}' % local, buid='live')
        _msg_db(self.root / f'data/misc_ce/0/rollback/1/{pkg}/databases/imofriends.db',
                '{"local_path": "%s"}' % local, buid='snap')
        _cache_file(self.root / f'data/data/{pkg}/cache/IMG.webp', live_bytes)
        if snap_bytes is not None:
            _cache_file(self.root / f'data/misc_ce/0/rollback/1/{pkg}/cache/IMG.webp', snap_bytes)
        return pkg

    def _by_store(self, rows):
        return {('snapshot' if 'rollback' in r['Database'] else 'live'): r['Attachment Media']
                for r in rows if r['Row Source'] == 'messages'}

    def test_snapshot_message_takes_its_own_file_not_the_live_one(self):
        # A rollback snapshot whose cached file differs from the live copy must show its own.
        self._snapshot_pair(b'LIVE', b'SNAP')
        with mock.patch.object(imo, 'check_in_media', side_effect=lambda p, n: Path(p).read_bytes().decode()):
            got = self._by_store(_rows(self.root))
        self.assertEqual(got, {'live': 'LIVE', 'snapshot': 'SNAP'})

    def test_snapshot_and_live_sharing_identical_bytes_each_show_the_file(self):
        self._snapshot_pair(b'SAME', b'SAME')
        with mock.patch.object(imo, 'check_in_media', side_effect=lambda p, n: Path(p).read_bytes().decode()):
            got = self._by_store(_rows(self.root))
        self.assertEqual(got, {'live': 'SAME', 'snapshot': 'SAME'})

    def test_snapshot_without_its_cache_file_is_blank_not_the_live_file(self):
        # No snapshot cache present: the snapshot message is blank, never served the live file.
        self._snapshot_pair(b'LIVE', None)
        with mock.patch.object(imo, 'check_in_media', side_effect=lambda p, n: Path(p).read_bytes().decode()):
            got = self._by_store(_rows(self.root))
        self.assertEqual(got, {'live': 'LIVE', 'snapshot': ''})

    def test_differing_storage_views_show_the_preferred_copy(self):
        # Two spellings of one user's cache file with different bytes. The database is read from
        # the preferred data/data copy, so its picture must come from that copy too, whatever
        # order the files are listed in.
        pkg = 'com.imo.android.imous'
        _msg_db(self.root / f'data/data/{pkg}/databases/imofriends.db',
                '{"local_path": "/data/user/0/%s/cache/IMG.webp"}' % pkg)
        _cache_file(self.root / f'data/user/0/{pkg}/cache/IMG.webp', b'NONPREFERRED')
        _cache_file(self.root / f'data/data/{pkg}/cache/IMG.webp', b'PREFERRED')
        with mock.patch.object(imo, 'check_in_media', side_effect=lambda p, n: Path(p).read_bytes().decode()):
            rows = [r for r in _rows(self.root) if r['Row Source'] == 'messages']
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Attachment Media'], 'PREFERRED')

    def test_malformed_imdata_keeps_its_row(self):
        pkg = 'com.imo.android.imous'
        _msg_db(self.root / f'data/data/{pkg}/databases/imofriends.db', 'not json at all {')
        logged = []
        with mock.patch.object(imo, 'logfunc', side_effect=logged.append):
            rows = [r for r in _rows(self.root) if r['Row Source'] == 'messages']
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]['Attachment'], rows[0]['Attachment Media']), ('', ''))
        self.assertTrue(any('could not read imdata' in line for line in logged))

    def test_account_survives_an_unopenable_database(self):
        pkg = 'com.imo.android.imous'
        bad = self.root / f'data/data/{pkg}/databases/accountdb.db'
        bad.parent.mkdir(parents=True, exist_ok=True)
        bad.write_bytes(b'not a database' * 10)
        logged = []
        with mock.patch.object(imo, 'open_sqlite_db_readonly', return_value=None), \
                mock.patch.object(imo, 'logfunc', side_effect=logged.append):
            _h, rows, _s = imo.get_imo_account.__wrapped__(EvidenceContext(self.root))
        self.assertEqual(rows, [])
        self.assertTrue(any('could not open' in line for line in logged))


def _attachment_rows(root):
    headers, rows, source = imo.get_imo_attachments.__wrapped__(EvidenceContext(root))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows], source


class ImoAttachmentTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'evidence'

    def tearDown(self):
        self.temp.cleanup()

    def rows(self):
        with mock.patch.object(imo, 'check_in_media',
                               side_effect=lambda p, n: Path(p).read_bytes().decode()):
            return _attachment_rows(self.root)

    def test_orphan_without_any_database_gets_a_row(self):
        pkg = 'com.imo.android.imous'
        _cache_file(self.root / f'data/data/{pkg}/cache/ORPHAN.webp', b'ORPHAN')
        rows, source = self.rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Attachment Media'], 'ORPHAN')
        self.assertEqual((rows[0]['File Name'], rows[0]['File Type']), ('ORPHAN.webp', 'webp'))
        self.assertEqual(rows[0]['Package'], pkg)
        self.assertEqual(rows[0]['Path Below Package'], 'cache/ORPHAN.webp')
        self.assertTrue(source.endswith('cache/ORPHAN.webp'))

    def test_both_packages_and_several_files(self):
        _cache_file(self.root / 'data/data/com.imo.android.imous/cache/A.jpg', b'A')
        _cache_file(self.root / 'data/data/com.imo.android.imous/cache/B.mp4', b'B')
        _cache_file(self.root / 'data/data/com.imo.android.imoim/cache/C.png', b'C')
        rows, source = self.rows()
        self.assertEqual(sorted((r['Package'], r['File Name']) for r in rows), [
            ('com.imo.android.imoim', 'C.png'),
            ('com.imo.android.imous', 'A.jpg'),
            ('com.imo.android.imous', 'B.mp4')])
        self.assertEqual(len(source.split('\n')), 3)

    def test_duplicate_storage_spellings_collapse_to_preferred_copy(self):
        pkg = 'com.imo.android.imous'
        _cache_file(self.root / f'data/user/0/{pkg}/cache/IMG.webp', b'NONPREFERRED')
        _cache_file(self.root / f'data/data/{pkg}/cache/IMG.webp', b'PREFERRED')
        rows, _source = self.rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Attachment Media'], 'PREFERRED')
        self.assertEqual(rows[0]['Source File'], f'data/data/{pkg}/cache/IMG.webp')

    def test_second_user_and_snapshot_keep_their_own_rows(self):
        pkg = 'com.imo.android.imous'
        _cache_file(self.root / f'data/data/{pkg}/cache/IMG.webp', b'USER0')
        _cache_file(self.root / f'data/user/10/{pkg}/cache/IMG.webp', b'USER10')
        _cache_file(self.root / f'data/misc_ce/0/rollback/1/{pkg}/cache/IMG.webp', b'SNAP')
        rows, _source = self.rows()
        self.assertEqual(sorted(r['Attachment Media'] for r in rows), ['SNAP', 'USER0', 'USER10'])
        self.assertEqual(len({r['Store'] for r in rows}), 3)

    def test_non_media_and_nested_files_are_not_reported(self):
        pkg = 'com.imo.android.imous'
        _cache_file(self.root / f'data/data/{pkg}/cache/notes.txt', b'x')
        _cache_file(self.root / f'data/data/{pkg}/cache/sub/IMG.webp', b'x')
        _cache_file(self.root / f'data/data/{pkg}/files/IMG.webp', b'x')
        _cache_file(self.root / f'data/data/{pkg}/cache/OK.gif', b'OK')
        rows, _source = self.rows()
        self.assertEqual([r['File Name'] for r in rows], ['OK.gif'])
        # The seeker patterns collect cache media only (a nested file may be collected by
        # the glob, but the artifact above does not report it).
        patterns = imo.__artifacts_v2__['get_imo_attachments']['paths']
        context = EvidenceContext(self.root)
        matched = [context.get_relative_path(p) for p in context.get_files_found()
                   if any(fnmatch.fnmatch('root/' + context.get_relative_path(p), pattern)
                          for pattern in patterns)]
        self.assertNotIn(f'data/data/{pkg}/cache/notes.txt', matched)
        self.assertNotIn(f'data/data/{pkg}/files/IMG.webp', matched)
        self.assertIn(f'data/data/{pkg}/cache/OK.gif', matched)



if __name__ == '__main__':
    unittest.main()


class ImoUnreadableStoreTests(unittest.TestCase):
    def test_a_store_that_will_not_open_does_not_cost_the_others(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name) / 'evidence'
        good = root / 'data/data/com.imo.android.imoim/databases/imofriends_1.db'
        db = new_friends_db(good)
        db.execute("INSERT INTO calls_only (chat_type, buid, timestamp) VALUES ('incoming_audio_call', 'b', ?)", (NS,))
        db.commit()
        db.close()
        bad = root / 'data/data/com.imo.android.imoim/databases/imofriends_2.db'
        bad.write_bytes(b'not a database at all, just bytes' * 40)
        real_open = imo.open_sqlite_db_readonly
        logged = []
        with mock.patch.object(imo, 'open_sqlite_db_readonly',
                               side_effect=lambda p: None if p.endswith('_2.db') else real_open(p)), \
                mock.patch.object(imo, 'logfunc', side_effect=logged.append):
            _h, rows, _s = imo.get_imo_calls.__wrapped__(EvidenceContext(root))
            _h, msgs, _s = imo.get_imo_messages.__wrapped__(EvidenceContext(root))
        self.assertEqual(len(rows), 1)
        self.assertEqual(msgs, [])
        self.assertEqual(sum('could not open' in line for line in logged), 2)

    def test_a_column_read_error_is_logged(self):
        logged = []
        cursor = mock.Mock()
        cursor.execute.side_effect = sqlite3.DatabaseError('x')
        with mock.patch.object(imo, 'logfunc', side_effect=logged.append):
            self.assertEqual(imo._columns(cursor, 'calls_only', 'some/file.db'), set())  # pylint: disable=protected-access
        self.assertEqual(logged, ['IMO: could not read the calls_only columns of some/file.db: DatabaseError'])
