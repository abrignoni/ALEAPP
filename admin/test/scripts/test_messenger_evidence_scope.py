"""Messenger storage aliases and source-scoped record identity regressions."""
from pathlib import Path
import json
import shutil
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from scripts.artifacts import FacebookMessenger as messenger

# The media bank artifact reports files, and this fixture holds none; its own tests are below.
KEYS = tuple(key for key in messenger.__artifacts_v2__ if key != 'facebook_messenger_media_bank')


def create_fixture(root):
    root = Path(root)
    for scope in ['A/data/data', 'A/data/user/10', 'B/data/data', 'unknown']:
        folder = root/scope/'com.facebook.orca/databases'
        folder.mkdir(parents=True, exist_ok=True)
        (folder/'threads_db2-uid').write_text('42\n42\n', encoding='utf-8')
        db = sqlite3.connect(folder/'msys_database_42')
        db.executescript('''
CREATE TABLE _user_info(facebook_user_id); INSERT INTO _user_info VALUES(42);
CREATE TABLE contacts(id,name,normalized_name_for_search,username,profile_picture_large_url,email_address,phone_number,is_messenger_user,friendship_status,birthday_timestamp);
INSERT INTO contacts VALUES(42,'name','name','user','pic','email','phone',1,0,0);
CREATE TABLE messages(timestamp_ms,sender_id,thread_key,text,is_admin_message,message_id);
INSERT INTO messages VALUES(1700000000000,42,'thread','same <message>',0,'m1');
CREATE TABLE attachments(message_id,title_text,subtitle_text,filename,playable_url_mime_type,playable_url);
INSERT INTO attachments VALUES('m1','title','subtitle','image','image/jpeg','url');
CREATE TABLE attachment_ctas(message_id,native_url);
CREATE TABLE reactions(message_id,reaction,reaction_creation_timestamp_ms);
INSERT INTO reactions VALUES('m1','like',1700000001000);
CREATE TABLE call_log(call_timestamp_ms,call_duration,call_direction,call_media_type,has_been_seen,thread_key);
INSERT INTO call_log VALUES(1700000000000,5,1,2,0,42);
CREATE TABLE client_contacts(pk,displayed_name);
INSERT INTO client_contacts VALUES(7,''); INSERT INTO client_contacts VALUES(8,'peer');
CREATE TABLE fb_transport_contacts(client_contact_pk,server_contact_id);
INSERT INTO fb_transport_contacts VALUES(7,42); INSERT INTO fb_transport_contacts VALUES(8,43);
CREATE TABLE client_threads(pk,thread_name,default_thread_name);
INSERT INTO client_threads VALUES(3,NULL,'peer');
CREATE TABLE client_participants(thread_pk,contact_pk);
INSERT INTO client_participants VALUES(3,7); INSERT INTO client_participants VALUES(3,8);
CREATE TABLE client_messages(pk,thread_pk,display_ts_ms,sender_contact_pk,text,reply_message_text);
INSERT INTO client_messages VALUES(1,3,1700000000000,7,'client <message>',NULL);
CREATE TABLE client_attachments(pk,message_pk,attachment_type,mime_type,filesize,content_token,preview_content_token,attachment_index);
CREATE TABLE client_attachment_store_keys(attachment_pk,content_token,persisted_path);
''')
        db.close()
        db = sqlite3.connect(folder/'threads_db2')
        db.executescript('''
CREATE TABLE threads(thread_key); INSERT INTO threads VALUES('thread');
CREATE TABLE messages(timestamp_ms,sender,thread_key,text,snippet,attachments,shares,msg_id,generic_admin_message_extensible_data,msg_type);
INSERT INTO messages VALUES(1700000000000,'{"name":"name","user_key":"FACEBOOK:42"}','thread','legacy <message>','snippet','[{"filename":"file"}]','[{"name":"share","description":"desc","href":"link"}]','l1',NULL,0);
INSERT INTO messages VALUES(1700000000000,'{"name":"name","user_key":"FACEBOOK:42"}','thread',NULL,NULL,NULL,NULL,'c1','{"call_duration":5,"caller_id":42,"video":false}',0);
CREATE TABLE message_reactions(msg_id,reaction,reaction_timestamp);
INSERT INTO message_reactions VALUES('l1','like',1700000031);
CREATE TABLE thread_users(user_key,first_name,last_name,username,profile_pic_square,is_messenger_user,is_friend,friendship_status,contact_relationship_status);
INSERT INTO thread_users VALUES('FACEBOOK:42','first','last','user','[]',1,1,0,0);
''')
        db.close()
        db = sqlite3.connect(folder/'reverb_db_42.db')
        db.executescript('''
CREATE TABLE local_message_persistence_store_deleted_messages(pk INTEGER PRIMARY KEY,
    deleted_message_payload,thread_id,offline_threading_id,deletion_offline_threading_id,
    deletion_timestamp_ms,is_local_only_message,message_timestamp_ms,deletion_message_payload,
    toplevel_offline_threading_id,supplemental_key);
INSERT INTO local_message_persistence_store_deleted_messages
    VALUES(1,NULL,'42','o1','d1',1700000001000,0,1700000000000,NULL,NULL,NULL);
''')
        db.close()
    original = root/'A/data/data/com.facebook.orca/databases'
    for alias in ['A/data/user/0/com.facebook.orca/databases', 'A/data_mirror/data_ce/null/0/com.facebook.orca/databases']:
        shutil.copytree(original, root/alias)
    copy = root/'A/data/data/com.facebook.katana/app_mib_msys/v2/42'
    copy.mkdir(parents=True)
    shutil.copy2(original/'msys_database_42', copy/'msys_database_42')
    db = sqlite3.connect(copy/'msys_database_42')
    db.execute("UPDATE attachments SET playable_url='other-url'")
    db.execute("UPDATE contacts SET profile_picture_large_url='other-pic'")
    db.commit()
    db.close()
    second = root/'unknown-second/msys_database_42'
    second.parent.mkdir()
    shutil.copy2(original/'msys_database_42', second)
    return [p for p in root.rglob('*') if p.is_file()]


class Context:
    def __init__(self, root, files):
        self.root, self.files = Path(root), files

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root))

    def get_seeker(self):
        return None


def run(root, files, key):
    context = Context(root, files)
    with patch.object(messenger.Context, 'get_relative_path', side_effect=context.get_relative_path):
        headers, rows, _source = getattr(messenger, key).__wrapped__(context)
    return [h[0] if isinstance(h, tuple) else h for h in headers], rows


class TestMessengerEvidenceScope(unittest.TestCase):
    def test_all_artifacts_survive_staging_names_and_distinct_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            normal = Path(directory)/'normal'
            files = create_fixture(normal)
            expected = {}
            for key in KEYS:
                headers, rows = run(normal, files, key)
                expected[key] = rows
                self.assertEqual(len(rows), 5 if 'msys' in key else 8 if 'user_id' in key else 4)
                self.assertEqual(headers[-2:], ['App', 'Android User'])
                self.assertFalse(any('/' in str(value) for r in rows for value in r[-2:]))
                self.assertTrue(any(r[-1] == '10' for r in rows))
                if 'msys' in key:
                    self.assertEqual([('; '.join(sorted(r[-2].split('; '))), r[-1])
                                      for r in rows if 'com.facebook.katana' in r[-2]],
                                     [('com.facebook.katana; com.facebook.orca', '0')])
                    # the two stores outside an app data directory name no user, and one names no app
                    self.assertEqual(sorted(r[-2] for r in rows if r[-1] == ''), ['', 'com.facebook.orca'])
            for name in ['mirror-staging', 'staged/user/0']:
                staged = Path(directory)/name
                shutil.copytree(normal, staged)
                copied = [staged/p.relative_to(normal) for p in files]
                for key in KEYS:
                    self.assertEqual(run(staged, copied, key)[1], expected[key])

    def test_differing_records_within_known_namespace_survive(self):
        with tempfile.TemporaryDirectory() as directory:
            files = create_fixture(directory)
            copied = next(p for p in files if 'katana/' in str(p))
            db = sqlite3.connect(copied)
            db.execute("INSERT INTO messages VALUES(1700000002000,42,'thread','only in copy',0,'m2')")
            db.execute("INSERT INTO call_log VALUES(1700000002000,9,2,1,1,42)")
            db.execute("INSERT INTO client_messages VALUES(2,3,1700000002000,8,'only in copy',NULL)")
            db.execute("INSERT INTO contacts SELECT 43,'other',normalized_name_for_search,"
                       "username,profile_picture_large_url,email_address,phone_number,"
                       "is_messenger_user,friendship_status,birthday_timestamp FROM contacts")
            db.commit()
            db.close()
            for key in KEYS:
                if 'msys' not in key:
                    continue
                headers, rows = run(directory, files, key)
                self.assertEqual(len(rows), 6)
                exclusive = [row for row in rows if row[-2] == 'com.facebook.katana']
                self.assertEqual(len(exclusive), 1)
                if key in ('get_fb_msys_chats', 'get_fb_msys_client_chats'):
                    self.assertEqual(exclusive[0][headers.index('Message')], 'only in copy')

    def test_mirror_only_and_dates_keep_values(self):
        with tempfile.TemporaryDirectory() as directory:
            files = create_fixture(directory)
            mirror = [p for p in files if 'data_mirror/' in str(p)]
            for key in KEYS:
                headers, rows = run(directory, mirror, key)
                self.assertEqual(len(rows), 2 if 'user_id' in key else 1)
                if key == 'get_fb_threads_chats':
                    self.assertEqual(headers[:3], ['Timestamp', 'Message Reaction Timestamp', 'Direction'])
                    self.assertEqual(rows[0][1].timestamp(), 1700000031)
                    self.assertEqual(rows[0][headers.index('Message')], 'legacy <message>')
                if key == 'get_fb_msys_contacts':
                    self.assertEqual(headers[:2], ['Birthdate (MM-DD)', 'Birthday Timestamp (as stored)'])
                    self.assertEqual(rows[0][:2], ('01-01', 0))

    def test_threads_direction_and_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            files = create_fixture(directory)
            folder = Path(directory)/'B/data/data/com.facebook.orca/databases'
            db = sqlite3.connect(folder/'threads_db2')
            db.execute("INSERT INTO messages VALUES(1700000005000,'{\"name\":\"peer\",\"user_key\":\"FACEBOOK:43\"}',"
                       "'thread','reply',NULL,NULL,NULL,'l2',NULL,0)")
            db.commit()
            db.close()
            (folder/'threads_db2-uid').write_text('42', encoding='utf-8')
            inside = [p for p in files if folder in p.parents]
            headers, rows = run(directory, inside, 'get_fb_threads_chats')
            self.assertEqual([r[headers.index('Direction')] for r in rows], ['Outgoing', 'Incoming'])
            headers, rows = run(directory, inside, 'get_fb_threads_calls')
            self.assertNotIn('Direction', headers)
            # a storage copy with another account is compared with the uid file beside it
            view = Path(directory)/'B/data/user/0/com.facebook.orca/databases'
            view.mkdir(parents=True)
            shutil.copy2(folder/'threads_db2', view/'threads_db2')
            (view/'threads_db2-uid').write_text('43', encoding='utf-8')
            db = sqlite3.connect(view/'threads_db2')
            db.execute("UPDATE messages SET text='second ' || text")
            db.commit()
            db.close()
            headers, rows = run(directory, inside + list(view.iterdir()), 'get_fb_threads_chats')
            self.assertEqual([r[headers.index('Direction')] for r in rows],
                             ['Outgoing', 'Incoming', 'Incoming', 'Outgoing'])
            # without the uid file nothing says which side the account is on
            headers, rows = run(directory, [folder/'threads_db2'], 'get_fb_threads_chats')
            self.assertEqual([r[headers.index('Direction')] for r in rows], ['', ''])

    def test_rollback_copy_and_a_second_account(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            create_fixture(root)
            live = root/'A/data/data/com.facebook.orca/databases'
            rollback = root/'A/data/misc_ce/0/rollback/7/com.facebook.orca/databases'
            shutil.copytree(live, rollback)
            for name in ('msys_database_42', 'threads_db2', 'reverb_db_42.db'):
                # a changed copy is read; its rows repeat the live ones
                db = sqlite3.connect(rollback/name)
                db.execute('CREATE TABLE changed(x)')
                db.commit()
                db.close()
            files = [p for folder in (live, rollback) for p in folder.iterdir()]
            for key in KEYS:
                _headers, rows = run(root, files, key)
                self.assertEqual(len(rows), 2 if 'user_id' in key else 1, key)
                self.assertEqual(rows[0][-2:], ('com.facebook.orca', '0'))
            shutil.copy2(live/'msys_database_42', live/'msys_database_77')
            db = sqlite3.connect(live/'msys_database_77')
            db.execute("UPDATE messages SET text='second account'")
            db.commit()
            db.close()
            headers, rows = run(root, files + [live/'msys_database_77'], 'get_fb_msys_chats')
            self.assertEqual({r[headers.index('Message')]: r[headers.index('Account ID')] for r in rows},
                             {'same <message>': '42', 'second account': '77'})

    def test_users_and_accounts_keep_their_conversations_apart(self):
        with tempfile.TemporaryDirectory() as directory:
            files = create_fixture(directory)
            for key in ('get_fb_msys_chats', 'get_fb_msys_client_chats', 'get_fb_threads_chats'):
                view = messenger.__artifacts_v2__[key]['data_views']['conversation']
                headers, rows = run(directory, files, key)
                index = headers.index(view['conversationDiscriminatorColumn'])
                label = headers.index(view['conversationLabelColumn'])
                users = {}
                for row in rows:
                    self.assertTrue(row[index].endswith(str(row[label] or '')))
                    users.setdefault(row[index], set()).add(row[-1])
                self.assertGreater(len(users), 1)
                self.assertTrue(all(len(found) == 1 for found in users.values()))

    def test_a_message_two_accounts_hold_stays_in_each_conversation(self):
        with tempfile.TemporaryDirectory() as directory:
            create_fixture(directory)
            live = Path(directory)/'A/data/data/com.facebook.orca/databases/msys_database_42'
            other = live.with_name('msys_database_77')
            shutil.copy2(live, other)
            for key in ('get_fb_msys_chats', 'get_fb_msys_client_chats'):
                headers, rows = run(directory, [live, other], key)
                self.assertEqual(sorted(r[headers.index('Account ID')] for r in rows), ['42', '77'])
                self.assertEqual(len({r[headers.index('Conversation Key')] for r in rows}), 2)

    def test_a_database_opened_alone(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            create_fixture(root/'made')
            files = []
            for name in ('msys_database_42', 'threads_db2', 'threads_db2-uid', 'reverb_db_42.db'):
                files.append(root/name)
                shutil.copy2(root/'made/A/data/data/com.facebook.orca/databases'/name, root/name)
            for key in KEYS:
                _headers, rows = run(root, files, key)
                self.assertEqual(len(rows), 2 if 'user_id' in key else 1, key)
                self.assertEqual(rows[0][-2:], ('', ''))

    def test_a_damaged_store_does_not_hide_the_others(self):
        with tempfile.TemporaryDirectory() as directory:
            files = create_fixture(directory)
            for name in ('msys_database_42', 'threads_db2'):
                (Path(directory)/'A/data/user/10/com.facebook.orca/databases'/name).write_bytes(b'damaged' * 999)
            missing = Path(directory)/'C/data/data/com.facebook.orca/databases/msys_database_42'
            for key in KEYS:
                if 'user_id' in key or 'reverb' in key:
                    continue
                with patch.object(messenger, 'logfunc'):
                    _headers, rows = run(directory, files + [missing], key)
                self.assertEqual(len(rows), 4 if 'msys' in key else 3)
                self.assertFalse(any(r[-1] == '10' for r in rows))


def build_client_store(folder, rows=()):
    folder.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(folder/'msys_database_42')
    db.executescript('''
CREATE TABLE _user_info(facebook_user_id); INSERT INTO _user_info VALUES(42);
CREATE TABLE contacts(id,name); INSERT INTO contacts VALUES(43,'peer name');
CREATE TABLE client_contacts(pk,displayed_name);
CREATE TABLE fb_transport_contacts(client_contact_pk,server_contact_id);
INSERT INTO fb_transport_contacts VALUES(7,42); INSERT INTO fb_transport_contacts VALUES(8,43);
CREATE TABLE client_threads(pk,thread_name,default_thread_name);
INSERT INTO client_threads VALUES(3,NULL,'peer');
CREATE TABLE client_participants(thread_pk,contact_pk);
INSERT INTO client_participants VALUES(3,8); INSERT INTO client_participants VALUES(3,7);
CREATE TABLE client_messages(pk,thread_pk,display_ts_ms,sender_contact_pk,text,reply_message_text,
authoritative_ts_ms,local_send_ts_ms);
CREATE TABLE client_attachments(pk,message_pk,attachment_type,mime_type,filesize,content_token,preview_content_token,attachment_index);
CREATE TABLE client_attachment_store_keys(attachment_pk,content_token,persisted_path);
''')
    # rows: (pk, thread_pk, display_ts_ms, sender_contact_pk, text, reply, authoritative, local send)
    db.executemany('INSERT INTO client_messages VALUES(?,?,?,?,?,?,?,?)',
                   [tuple(row) + (None,) * (8 - len(row)) for row in rows])
    db.commit()
    db.close()
    return db


class TestMessengerClientMessages(unittest.TestCase):
    KEY = 'get_fb_msys_client_chats'

    def _store(self, folder, rows=()):
        return build_client_store(folder, rows)

    def _run(self, root, files):
        with patch.object(messenger, 'check_in_media', side_effect=lambda path, _name: 'media:' + str(path)):
            headers, rows = run(root, files, self.KEY)
        return headers, rows

    def test_sender_direction_participants_and_sentinel_time(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root/'A/data/data/com.facebook.orca/databases'
            self._store(folder, [(1, 3, 1700000000000, 8, 'in', None),
                                 (2, 3, 1700000001000, 7, 'out', 'in'),
                                 (3, 3, -9223372036854775807, 8, 'notice', None)])
            headers, rows = self._run(root, list(folder.iterdir()))
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(len(rows), 3)
            first = next(r for r in rows if r[col['Message']] == 'in')
            self.assertEqual(first[col['Direction']], 'Incoming')
            self.assertEqual(first[col['Sender']], 'peer name')
            self.assertEqual(first[col['Sender ID']], '43')
            self.assertEqual(first[col['Thread Participant IDs']], '42, 43')
            self.assertEqual(first[col['Message Timestamp']].timestamp(), 1700000000)
            out = next(r for r in rows if r[col['Message']] == 'out')
            self.assertEqual(out[col['Direction']], 'Outgoing')
            self.assertEqual(out[col['Reply To Text']], 'in')
            notice = next(r for r in rows if r[col['Message']] == 'notice')
            self.assertEqual(notice[col['Message Timestamp']], '')

    def test_media_is_found_by_container_and_recorded_path(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            orca = root/'A/data/data/com.facebook.orca'
            self._store(orca/'databases', [(1, 3, 1700000000000, 8, 'photo', None)])
            db = sqlite3.connect(orca/'databases/msys_database_42')
            db.execute("INSERT INTO client_attachments VALUES(5,1,2,'image/jpeg',3,'full','prev',0)")
            db.execute("INSERT INTO client_attachment_store_keys VALUES(5,'prev','media_bank/AdvancedCrypto/42/persistent/prev.x.jpg')")
            db.execute("INSERT INTO client_attachment_store_keys VALUES(5,'full','media_bank/AdvancedCrypto/42/persistent/att.x.jpg')")
            db.commit()
            db.close()
            media = orca/'files/bankAndEcho/media_bank/AdvancedCrypto/42/persistent'
            media.mkdir(parents=True)
            (media/'att.x.jpg').write_bytes(b'abc')
            (media/'prev.x.jpg').write_bytes(b'a')
            # the same recorded path in another user's container must not be linked
            other = root/'A/data/user/10/com.facebook.orca/files/bankAndEcho/media_bank/AdvancedCrypto/42/persistent'
            other.mkdir(parents=True)
            (other/'att.x.jpg').write_bytes(b'xyz')
            # the other container's file comes first, so only the container can reject it
            files = sorted((p for p in root.rglob('*') if p.is_file()),
                           key=lambda p: 'data/user/10/' not in str(p))
            headers, rows = self._run(root, files)
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][col['Attachment Persisted Path']],
                             'media_bank/AdvancedCrypto/42/persistent/att.x.jpg')
            self.assertEqual(rows[0][col['Attachment']], 'media:' + str(media/'att.x.jpg'))

    def test_authoritative_time_leads_and_local_send_fills_from_other_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            orca = root/'A/data/data/com.facebook.orca/databases'
            katana = root/'A/data/data/com.facebook.katana/app_mib_msys/v2/42'
            # authoritative differs from display; only the orca copy records a local send time
            self._store(orca, [(1, 3, 1700000004700, 7, 'out', None, 1700000005000, 1700000005000),
                               (2, 3, 1700000009000, 8, 'fallback', None, -1, None)])
            self._store(katana, [(1, 3, 1700000005000, 7, 'out', None, 1700000005000, None)])
            files = list(katana.iterdir()) + list(orca.iterdir())
            headers, rows = self._run(root, files)
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(len(rows), 2)
            out = next(r for r in rows if r[col['Message']] == 'out')
            self.assertEqual(out[col['Message Timestamp']].timestamp(), 1700000005)
            self.assertEqual(out[col['Local Send Timestamp']].timestamp(), 1700000005)
            self.assertIn('; ', out[-2])
            fallback = next(r for r in rows if r[col['Message']] == 'fallback')
            self.assertEqual(fallback[col['Message Timestamp']].timestamp(), 1700000009)
            self.assertEqual(fallback[col['Local Send Timestamp']], '')

    def test_merged_attachment_and_path_come_from_one_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            copies = {}
            for name, folder, persisted in (
                    ('katana', 'A/data/data/com.facebook.katana/app_mib_msys/v2/42', 'prev.x.jpg'),
                    ('orca', 'A/data/data/com.facebook.orca/databases', 'att.x.jpg')):
                path = root/folder
                self._store(path, [(1, 3, 1700000000000, 8, 'photo', None, 1700000000000)])
                db = sqlite3.connect(path/'msys_database_42')
                db.execute("INSERT INTO client_attachments VALUES(5,1,2,'image/jpeg',3,'t','p',0)")
                db.execute("INSERT INTO client_attachment_store_keys VALUES(5,'t',?)",
                           ('media_bank/AdvancedCrypto/42/persistent/' + persisted,))
                db.commit()
                db.close()
                copies[name] = path
            # only the orca copy's file exists, and the katana copy is read first
            media = root/'A/data/data/com.facebook.orca/files/bankAndEcho/media_bank/AdvancedCrypto/42/persistent'
            media.mkdir(parents=True)
            (media/'att.x.jpg').write_bytes(b'abc')
            files = (list(copies['katana'].iterdir()) + list(copies['orca'].iterdir())
                     + [media/'att.x.jpg'])
            headers, rows = self._run(root, files)
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][col['Attachment']], 'media:' + str(media/'att.x.jpg'))
            self.assertTrue(rows[0][col['Attachment Persisted Path']].endswith('att.x.jpg'))

    def test_a_failed_main_query_is_logged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root/'A/data/data/com.facebook.orca/databases'
            self._store(folder, [(1, 3, 1700000000000, 8, 'x', None)])
            db = sqlite3.connect(folder/'msys_database_42')
            db.execute('DROP TABLE client_threads')
            db.commit()
            db.close()
            with patch.object(messenger, 'logfunc') as log:
                _headers, rows = self._run(root, list(folder.iterdir()))
            self.assertEqual(rows, [])
            self.assertTrue(any('could not read' in str(c) for c in log.call_args_list))

    def test_merge_is_one_to_one_across_copies(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            same = [(1, 3, -9223372036854775808, 8, None, None),
                    (2, 3, -9223372036854775808, 8, None, None)]
            orca = root/'A/data/data/com.facebook.orca/databases'
            katana = root/'A/data/data/com.facebook.katana/app_mib_msys/v2/42'
            self._store(orca, same)
            self._store(katana, same[:1])
            files = list(orca.iterdir()) + list(katana.iterdir())
            _headers, rows = self._run(root, files)
            # two identical rows in one file stay two; the single copy row merges into one
            self.assertEqual(len(rows), 2)
            self.assertEqual(sum('; ' in r[-2] for r in rows), 1)


def _hash_name(data):
    import base64
    import hashlib
    return base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip('=')


class TestMessengerMediaByHash(unittest.TestCase):
    """A media bank file is linked by a hash the store records when no store key names it."""

    def _fixture(self, root, account='42', transport=True, metadata=None, store_key=False):
        root = Path(root)
        orca = root/'A/data/data/com.facebook.orca'
        build_client_store(orca/'databases', [(1, 3, 1700000000000, 8, 'photo', None)])
        image = b'image bytes'
        value = _hash_name(image)
        db = sqlite3.connect(orca/'databases/msys_database_42')
        db.execute('ALTER TABLE client_attachments ADD COLUMN metadata_v2')
        db.execute("INSERT INTO client_attachments VALUES(5,1,2,'image/jpeg',99,'t','p',0,?)",
                   (metadata,))
        db.execute('CREATE TABLE advanced_crypto_transport_attachments('
                   'pk, client_attachment_pk, plaintext_hash)')
        if transport:
            import base64
            raw = base64.urlsafe_b64decode(value + '=')
            db.execute('INSERT INTO advanced_crypto_transport_attachments VALUES(1,5,?)', (raw,))
        if store_key:
            db.execute("INSERT INTO client_attachment_store_keys VALUES(5,'t',?)",
                       (f'media_bank/AdvancedCrypto/{account}/persistent/att.{value}.jpg',))
        db.commit()
        db.close()
        media = orca/f'files/bankAndEcho/media_bank/AdvancedCrypto/{account}/persistent'
        media.mkdir(parents=True)
        (media/f'att.{value}.jpg').write_bytes(image)
        (media/f'prev.{value}.jpg').write_bytes(b'preview')
        (media/'unnamed').write_bytes(b'other')
        return [p for p in root.rglob('*') if p.is_file()], media, value

    def _run(self, root, files, key):
        with patch.object(messenger, 'check_in_media', side_effect=lambda path, _name: 'media:' + str(path)):
            return run(root, files, key)

    def test_transport_hash_links_the_att_file(self):
        with tempfile.TemporaryDirectory() as directory:
            files, media, value = self._fixture(directory)
            headers, rows = self._run(directory, files, 'get_fb_msys_client_chats')
            col = {h: i for i, h in enumerate(headers)}
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][col['Attachment']], 'media:' + str(media/f'att.{value}.jpg'))
            self.assertEqual(rows[0][col['Attachment Persisted Path']], '')

    def test_metadata_v2_hash_links_when_the_transport_table_has_none(self):
        with tempfile.TemporaryDirectory() as directory:
            import base64
            image_hash = base64.b64encode(base64.urlsafe_b64decode(
                _hash_name(b'image bytes') + '=')).decode()
            files, media, value = self._fixture(
                directory, transport=False, metadata=json.dumps({'0': {'plaintext_hash': image_hash}}))
            headers, rows = self._run(directory, files, 'get_fb_msys_client_chats')
            self.assertEqual(rows[0][headers.index('Attachment')], 'media:' + str(media/f'att.{value}.jpg'))

    def test_a_hash_in_another_account_folder_is_not_linked(self):
        with tempfile.TemporaryDirectory() as directory:
            files, _media, _value = self._fixture(directory, account='77')
            headers, rows = self._run(directory, files, 'get_fb_msys_client_chats')
            self.assertEqual(rows[0][headers.index('Attachment')], '')
            headers, rows = self._run(directory, files, 'facebook_messenger_media_bank')
            self.assertEqual(len(rows), 3)
            self.assertTrue(all(row[headers.index('Linked By')] == '' for row in rows))

    def test_media_bank_lists_every_file_with_its_link(self):
        with tempfile.TemporaryDirectory() as directory:
            files, _media, value = self._fixture(directory, store_key=True)
            headers, rows = self._run(directory, files, 'facebook_messenger_media_bank')
            by_name = {row[headers.index('File Name')]: dict(zip(headers, row)) for row in rows}
            self.assertEqual(len(rows), 3)
            att = by_name[f'att.{value}.jpg']
            self.assertEqual(att['Linked By'], 'store key persisted_path; '
                             'advanced_crypto_transport_attachments plaintext_hash')
            self.assertEqual(att['Name Hash Matches Content'], 'Yes')
            self.assertEqual(att['Attachment PK'], 5)
            self.assertEqual(att['Sender ID'], '43')
            self.assertEqual(att['Account ID'], '42')
            self.assertEqual(att['Message Timestamp'].timestamp(), 1700000000)
            prev = by_name[f'prev.{value}.jpg']
            self.assertEqual(prev['Name Hash Matches Content'], 'No')
            self.assertEqual(prev['Linked By'], 'advanced_crypto_transport_attachments plaintext_hash')
            other = by_name['unnamed']
            self.assertEqual((other['Name Hash Matches Content'], other['Linked By']), ('', ''))
            self.assertEqual({row[-2:] for row in rows}, {('com.facebook.orca', '0')})

    def test_media_bank_lists_a_link_once_when_a_storage_copy_differs(self):
        with tempfile.TemporaryDirectory() as directory:
            files, _media, value = self._fixture(directory)
            original = Path(directory)/'A/data/data/com.facebook.orca/databases/msys_database_42'
            alias = Path(directory)/'A/data/user/0/com.facebook.orca/databases/msys_database_42'
            alias.parent.mkdir(parents=True)
            shutil.copy2(original, alias)
            db = sqlite3.connect(alias)
            db.execute("INSERT INTO client_messages(pk,thread_pk,display_ts_ms,sender_contact_pk,text) "
                       "VALUES(9,3,1700000009000,8,'only in the alias')")
            db.commit()
            db.close()
            headers, rows = self._run(directory, files + [alias], 'facebook_messenger_media_bank')
            self.assertEqual(sum(r[headers.index('File Name')] == f'att.{value}.jpg' for r in rows), 1)
            headers, rows = self._run(directory, files + [alias], 'get_fb_msys_client_chats')
            self.assertEqual(sorted(r[headers.index('Message')] for r in rows), ['only in the alias', 'photo'])

    def test_an_unreadable_file_does_not_drop_the_others(self):
        with tempfile.TemporaryDirectory() as directory:
            files, _media, value = self._fixture(directory)
            real = messenger._sha256_url_safe  # pylint: disable=protected-access

            def fail_on_unnamed(path):
                if str(path).endswith('unnamed'):
                    raise PermissionError(13, 'Permission denied')
                return real(path)
            with patch.object(messenger, '_sha256_url_safe', side_effect=fail_on_unnamed), \
                    patch.object(messenger, 'logfunc') as log:
                headers, rows = self._run(directory, files, 'facebook_messenger_media_bank')
            self.assertEqual(len(rows), 3)
            other = next(r for r in rows if r[headers.index('File Name')] == 'unnamed')
            self.assertEqual(other[headers.index('File Size')], '')
            self.assertTrue(any('could not read' in str(c) for c in log.call_args_list))
            att = next(r for r in rows if r[headers.index('File Name')] == f'att.{value}.jpg')
            self.assertEqual(att[headers.index('Name Hash Matches Content')], 'Yes')

    def test_a_found_image_wins_the_merge_over_a_path_to_a_missing_file(self):
        for found_first in (True, False):
            rows = [('t', 'media:x', ''), ('t', '', 'media_bank/missing.jpg')]
            if not found_first:
                rows.reverse()
            sourced = [row + (f'A/data/data/com.facebook.{name}/databases/msys_database_42',)
                       for row, name in zip(rows, ('orca', 'katana'))]
            merged = messenger._merge_across_copies(  # pylint: disable=protected-access
                sourced, volatile=((1, 2),))
            self.assertEqual(len(merged), 1)
            self.assertEqual(merged[0][1:3], ('media:x', ''))


if __name__ == '__main__':
    unittest.main()
