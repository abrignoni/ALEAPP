"""WhatsApp: the message content columns, the Call label of message_type 90, the registration screen
keys of the user profile and the LID Map and Profile Photos artifacts.

The msgstore.db and wa.db tables copy the schema of the public pixel7a_a14 image, and the preference
files the key names of its shared_prefs; every value is invented. The one-to-one chat holds a message
with a reaction, a reply quoting it, a picture with a stored file hash, a call and a call whose
call_log_row_id has no call_log row; jid_map also holds a row whose LID jid row is gone (a second
user's msgstore.db with no wa.db beside it is read too); the group holds a system event with a message_system_chat_participant row. The public
columns keep their positions.
"""
import os
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import WhatsApp as module

T = 1767225600000  # 2026-01-01 00:00:00 UTC
PEER = '000000000001@s.whatsapp.net'
LID = '100000000000001@lid'
GROUP = '120363000000000001@g.us'
ADMIN = '000000000002@s.whatsapp.net'
CHANNEL = '120363000000000002@newsletter'
PREFS = 'data/data/com.whatsapp/shared_prefs/'
REG = 'com.whatsapp.registration.RegisterPhone.'
PICTURE = 'Media/WhatsApp Images/IMG-0001.jpg'
MSGSTORE_SCHEMA = (
    ('CREATE TABLE jid(_id INTEGER PRIMARY KEY AUTOINCREMENT,user TEXT NOT NULL,server TEXT NOT NULL,a'
     'gent INTEGER,device INTEGER,type INTEGER,raw_string TEXT)'),
    'CREATE TABLE jid_map(lid_row_id INTEGER PRIMARY KEY NOT NULL,jid_row_id INTEGER NOT NULL)',
    ('CREATE TABLE chat(_id INTEGER PRIMARY KEY AUTOINCREMENT,jid_row_id INTEGER UNIQUE,hidden INTEGER'
     ',subject TEXT,created_timestamp INTEGER,display_message_row_id INTEGER,last_message_row_id INTEG'
     'ER,last_read_message_row_id INTEGER,last_read_receipt_sent_message_row_id INTEGER,last_important'
     '_message_row_id INTEGER,archived INTEGER,sort_timestamp INTEGER,mod_tag INTEGER,gen REAL,spam_de'
     'tection INTEGER,unseen_earliest_message_received_time INTEGER,unseen_message_count INTEGER,unsee'
     'n_missed_calls_count INTEGER,unseen_row_count INTEGER,plaintext_disabled INTEGER,vcard_ui_dismis'
     'sed INTEGER,change_number_notified_message_row_id INTEGER,show_group_description INTEGER,ephemer'
     'al_expiration INTEGER,last_read_ephemeral_message_row_id INTEGER,ephemeral_setting_timestamp INT'
     'EGER,ephemeral_displayed_exemptions INTEGER,ephemeral_disappearing_messages_initiator INTEGER,un'
     'seen_important_message_count INTEGER NOT NULL DEFAULT 0,group_type INTEGER NOT NULL DEFAULT 0,la'
     'st_message_reaction_row_id INTEGER,last_seen_message_reaction_row_id INTEGER,unseen_message_reac'
     'tion_count INTEGER,unseen_comment_message_count INTEGER,growth_lock_level INTEGER,growth_lock_ex'
     'piration_ts INTEGER,last_read_message_sort_id INTEGER,display_message_sort_id INTEGER,last_messa'
     'ge_sort_id INTEGER,last_read_receipt_sent_message_sort_id INTEGER,has_new_community_admin_dialog'
     '_been_acknowledged INTEGER NOT NULL DEFAULT 0,history_sync_progress INTEGER,chat_lock INTEGER,ch'
     'at_origin TEXT, participation_status INTEGER)'),
    ('CREATE TABLE message(_id INTEGER PRIMARY KEY AUTOINCREMENT,chat_row_id INTEGER NOT NULL,from_me '
     'INTEGER NOT NULL,key_id TEXT NOT NULL,sender_jid_row_id INTEGER,status INTEGER,broadcast INTEGER'
     ',recipient_count INTEGER,participant_hash TEXT,origination_flags INTEGER,origin INTEGER,timestam'
     'p INTEGER,received_timestamp INTEGER,receipt_server_timestamp INTEGER,message_type INTEGER,text_'
     'data TEXT,starred INTEGER,lookup_tables INTEGER,message_add_on_flags INTEGER,view_mode INTEGER,s'
     'ort_id INTEGER NOT NULL DEFAULT 0)'),
    ('CREATE TABLE message_media(message_row_id INTEGER PRIMARY KEY,chat_row_id INTEGER,autotransfer_r'
     'etry_enabled INTEGER,multicast_id TEXT,media_job_uuid TEXT,transferred INTEGER,transcoded INTEGE'
     'R,file_path TEXT,file_size INTEGER,suspicious_content INTEGER,trim_from INTEGER,trim_to INTEGER,'
     'face_x INTEGER,face_y INTEGER,media_key BLOB,media_key_timestamp INTEGER,width INTEGER,height IN'
     'TEGER,has_streaming_sidecar INTEGER,gif_attribution INTEGER,thumbnail_height_width_ratio REAL,di'
     'rect_path TEXT,first_scan_sidecar BLOB,first_scan_length INTEGER,message_url TEXT,mime_type TEXT'
     ',file_length INTEGER,media_name TEXT,file_hash TEXT,media_duration INTEGER,page_count INTEGER,en'
     'c_file_hash TEXT,partial_media_hash TEXT,partial_media_enc_hash TEXT,is_animated_sticker INTEGER'
     ',original_file_hash TEXT,mute_video INTEGER DEFAULT 0,media_caption TEXT,media_upload_handle TEX'
     'T,sticker_flags INTEGER, raw_transcription_text TEXT)'),
    ('CREATE TABLE message_location(message_row_id INTEGER PRIMARY KEY,chat_row_id INTEGER,latitude RE'
     'AL,longitude REAL,place_name TEXT,place_address TEXT,url TEXT,live_location_share_duration INTEG'
     'ER,live_location_sequence_number INTEGER,live_location_final_latitude REAL,live_location_final_l'
     'ongitude REAL,live_location_final_timestamp INTEGER,map_download_status INTEGER)'),
    ('CREATE TABLE call_log(_id INTEGER PRIMARY KEY AUTOINCREMENT,jid_row_id INTEGER,from_me INTEGER,c'
     'all_id TEXT,transaction_id INTEGER,timestamp INTEGER,video_call INTEGER,duration INTEGER,call_re'
     'sult INTEGER,is_dnd_mode_on INTEGER,bytes_transferred INTEGER,group_jid_row_id INTEGER NOT NULL '
     'DEFAULT 0,is_joinable_group_call INTEGER,call_creator_device_jid_row_id INTEGER NOT NULL DEFAULT'
     ' 0,call_random_id TEXT,call_link_row_id INTEGER NOT NULL DEFAULT 0,call_type INTEGER,offer_silen'
     'ce_reason INTEGER,scheduled_id TEXT)'),
    'CREATE TABLE message_call_log(message_row_id INTEGER PRIMARY KEY,call_log_row_id INTEGER)',
    ('CREATE TABLE message_quoted(message_row_id INTEGER PRIMARY KEY AUTOINCREMENT,chat_row_id INTEGER'
     ' NOT NULL,parent_message_chat_row_id INTEGER NOT NULL,from_me INTEGER NOT NULL,sender_jid_row_id'
     ' INTEGER,key_id TEXT NOT NULL,timestamp INTEGER,message_type INTEGER,origin INTEGER,text_data TE'
     'XT,payment_transaction_id TEXT,lookup_tables INTEGER)'),
    ('CREATE TABLE message_add_on(_id INTEGER PRIMARY KEY AUTOINCREMENT,chat_row_id INTEGER,from_me IN'
     'TEGER,key_id TEXT NOT NULL,sender_jid_row_id INTEGER,parent_message_row_id INTEGER,timestamp INT'
     'EGER,status INTEGER,message_add_on_type INTEGER,received_timestamp INTEGER,expiry_duration_in_se'
     'cs INTEGER,server_timestamp INTEGER,expiry_timestamp INTEGER, expiry_type INTEGER)'),
    ('CREATE TABLE message_add_on_reaction(message_add_on_row_id INTEGER PRIMARY KEY,reaction TEXT,sen'
     'der_timestamp INTEGER)'),
    'CREATE TABLE message_system(message_row_id INTEGER PRIMARY KEY,action_type INTEGER NOT NULL)',
    'CREATE TABLE message_system_chat_participant(message_row_id INTEGER,user_jid_row_id INTEGER)',
)
WA_CONTACTS_SCHEMA = ('CREATE TABLE wa_contacts(_id INTEGER PRIMARY KEY AUTOINCREMENT,jid TEXT NOT NULL,is_whatsapp_use'
            'r BOOLEAN NOT NULL,status TEXT,status_timestamp INTEGER,number TEXT,raw_contact_id INTEGER,displ'
            'ay_name TEXT,phone_type INTEGER,phone_label TEXT,unseen_msg_count INTEGER,photo_ts INTEGER,thumb'
            '_ts INTEGER,photo_id_timestamp INTEGER,given_name TEXT,family_name TEXT,wa_name TEXT,sort_name T'
            'EXT,nickname TEXT,company TEXT,title TEXT,status_autodownload_disabled INTEGER,keep_timestamp IN'
            'TEGER,is_spam_reported INTEGER,is_sidelist_synced BOOLEAN DEFAULT 0,is_business_synced BOOLEAN D'
            'EFAULT 0,disappearing_mode_duration INTEGER,disappearing_mode_timestamp LONG,history_sync_initia'
            'l_phash TEXT,is_starred BOOLEAN,is_wa_created_contact BOOLEAN,sync_policy INTEGER,status_emoji T'
            'EXT,is_contact_synced INTEGER, is_reachable INTEGER)')

# (_id, chat_row_id, from_me, sender_jid_row_id, timestamp, message_type, text_data)
MESSAGES = [
    (1, 1, 0, None, T + 1000, 0, 'hello'),
    (2, 1, 1, None, T + 2000, 0, 'reply'),
    (3, 1, 0, None, T + 3000, 1, None),
    (4, 1, 0, None, T + 4000, 90, None),
    (5, 2, 0, 4, T + 5000, 7, None),
    (6, 1, 0, None, T + 6000, 90, None),
    (7, 3, 0, None, T + 7000, 0, 'news'),
]


def fake_media(path):
    return f'ref:{path}' if path else ''


class WhatsAppTests(unittest.TestCase):

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.files = []

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, relative):
        path = os.path.join(self.root, *relative.split('/'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.files.append(path)
        return path

    def _write(self, relative, text):
        with open(self._path(relative), 'w', encoding='utf-8') as handle:
            handle.write(text)

    def _build(self):
        con = sqlite3.connect(self._path('data/data/com.whatsapp/databases/msgstore.db'))
        for statement in MSGSTORE_SCHEMA:
            con.execute(statement)
        for row_id, raw in enumerate((PEER, LID, GROUP, ADMIN, CHANNEL), 1):
            user, server = raw.split('@')
            con.execute('INSERT INTO jid(_id, user, server, raw_string) VALUES (?, ?, ?, ?)',
                        (row_id, user, server, raw))
        con.executemany('INSERT INTO jid_map VALUES (?, ?)', [(2, 1), (9, 1)])
        con.executemany('INSERT INTO chat(_id, jid_row_id, subject, created_timestamp) VALUES (?, ?, ?, 0)',
                        [(1, 1, None), (2, 3, 'Club'), (3, 5, None)])
        for row in MESSAGES:
            con.execute('INSERT INTO message(_id, chat_row_id, from_me, sender_jid_row_id, timestamp, message_type, '
                        'text_data, key_id, received_timestamp, recipient_count) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, 0)',
                        row + (f'key{row[0]}',))
        con.execute('INSERT INTO message_media(message_row_id, file_path, file_size, file_hash) '
                    "VALUES (3, ?, 10, 'AQID')", (PICTURE,))
        con.execute('INSERT INTO call_log(_id, jid_row_id, from_me, timestamp, video_call, duration, call_result) '
                    'VALUES (1, 1, 0, ?, 0, 65, 5)', (T + 4000,))
        con.executemany('INSERT INTO message_call_log VALUES (?, ?)', [(4, 1), (6, 99)])
        con.execute('INSERT INTO message_quoted(message_row_id, chat_row_id, parent_message_chat_row_id, from_me, '
                    "key_id, text_data, message_type) VALUES (2, 1, 1, 0, 'key1', 'hello', 0)")
        con.executemany('INSERT INTO message_add_on(_id, chat_row_id, from_me, key_id, parent_message_row_id, '
                        'timestamp) VALUES (?, ?, ?, ?, ?, ?)',
                        [(1, 1, 1, 'add1', 1, T + 1500), (2, 3, 0, 'add2', 7, T + 7500)])
        con.executemany('INSERT INTO message_add_on_reaction(message_add_on_row_id, reaction) VALUES (?, ?)',
                        [(1, '+1'), (2, 'x')])
        con.execute('INSERT INTO message_system VALUES (5, 12)')
        con.execute('INSERT INTO message_system_chat_participant VALUES (5, 2)')
        con.commit()
        con.close()
        con = sqlite3.connect(self._path('data/data/com.whatsapp/databases/wa.db'))
        con.execute(WA_CONTACTS_SCHEMA)
        con.execute('INSERT INTO wa_contacts(jid, is_whatsapp_user, wa_name) VALUES (?, 1, ?)', (PEER, 'Peer'))
        con.commit()
        con.close()

    def _run(self, func):
        context = SimpleNamespace(
            get_files_found=lambda: list(self.files),
            get_relative_path=lambda path: os.path.relpath(path, self.root).replace('\\', '/'))
        with mock.patch.object(module, '_media', side_effect=fake_media):
            return func.__wrapped__(context)

    def test_one_to_one_content_columns(self):
        self._build()
        headers, rows, _ = self._run(module.get_whatsapp_one_to_one_messages)
        self.assertEqual(len(headers), 22)
        self.assertEqual(headers[8], 'Message Type')
        self.assertEqual(headers[9:14], module._CONTENT_HEADERS)  # pylint: disable=protected-access
        self.assertEqual(headers[14], 'Local Path To Media')
        self.assertEqual(headers[-1], 'Other Participant JID')
        self.assertTrue(all(len(row) == len(headers) for row in rows))
        by_text = {row[5]: row for row in rows if row[5]}
        self.assertEqual(by_text['hello'][9:14], ('', '', '', '+1 Self', ''))
        self.assertEqual(by_text['hello'][-1], PEER)
        self.assertEqual(by_text['reply'][10:12], (PEER, 'hello'))
        picture = next(row for row in rows if row[8] == 'Picture')
        self.assertEqual((picture[13], picture[6], picture[14]), ('AQID', f'ref:{PICTURE}', PICTURE))
        calls = sorted(row[9] for row in rows if row[8] == 'Call')
        self.assertEqual(calls, ['Call: call_log holds no row with its call_log_row_id',
                                 'Voice call, duration 00:01:05, answered (call result 5)'])

    def test_group_content_column_and_channel_columns_unchanged(self):
        self._build()
        headers, rows, _ = self._run(module.get_whatsapp_group_messages)
        self.assertEqual((len(headers), headers[9], headers[10], headers[-1]),
                         (23, 'Message Type', 'Content', 'Group JID'))
        self.assertEqual([(row[9], row[10]) for row in rows], [
            ('System Message', 'System event: contact added to the group or community (action type 12); '
                               f'chat_participant: user_jid {LID}')])
        self.assertEqual({row[-1] for row in rows}, {GROUP})

        headers, rows, _ = self._run(module.get_whatsapp_channel_messages)
        self.assertEqual((len(headers), headers[6], headers[7]), (12, 'Message Type', 'Channel JID'))
        self.assertEqual([(row[4], row[7]) for row in rows], [('news', CHANNEL)])

    def test_lid_map(self):
        self._build()
        _, rows, _ = self._run(module.get_whatsapp_lid_map)
        self.assertEqual(rows, [('0', LID, PEER, 'Peer'), ('0', 'no jid row 9', PEER, 'Peer')])

    def test_lid_map_reads_every_users_msgstore_with_its_own_wa_db(self):
        self._build()
        shutil.copyfile(self.files[0], self._path('data/user/10/com.whatsapp/databases/msgstore.db'))
        _, rows, source = self._run(module.get_whatsapp_lid_map)
        self.assertEqual(rows, [('0', LID, PEER, 'Peer'), ('0', 'no jid row 9', PEER, 'Peer'),
                                ('10', LID, PEER, None), ('10', 'no jid row 9', PEER, None)])
        self.assertEqual(len(source.split('\n')), 2)

    def test_a_quote_table_without_text_data_keeps_the_quoted_sender(self):
        self._build()
        con = sqlite3.connect(self.files[0])
        con.execute('DROP TABLE message_quoted')
        con.execute(MSGSTORE_SCHEMA[8].replace('text_data TEXT,', ''))
        con.execute('INSERT INTO message_quoted(message_row_id, chat_row_id, parent_message_chat_row_id, from_me, '
                    "key_id, message_type) VALUES (2, 1, 1, 0, 'key1', 0)")
        con.commit()
        con.close()
        _, rows, _ = self._run(module.get_whatsapp_one_to_one_messages)
        self.assertEqual(next(row[10:12] for row in rows if row[5] == 'reply'), (PEER, '[message type 0]'))

    def test_a_reaction_table_without_reaction_keeps_the_other_content(self):
        self._build()
        con = sqlite3.connect(self.files[0])
        con.execute('DROP TABLE message_add_on_reaction')
        con.execute('CREATE TABLE message_add_on_reaction(message_add_on_row_id INTEGER PRIMARY KEY)')
        con.execute('DROP TABLE call_log')
        con.commit()
        con.close()
        _, rows, _ = self._run(module.get_whatsapp_one_to_one_messages)
        self.assertEqual({row[12] for row in rows}, {''})
        self.assertEqual(sorted(row[9] for row in rows if row[8] == 'Call'),
                         ['Call: call_log not read (no call_log table or _id column)'] * 2)
        self.assertEqual(next(row[13] for row in rows if row[8] == 'Picture'), 'AQID')

    def test_a_system_table_without_rowid_and_a_quoted_column_name_is_read(self):
        self._build()
        con = sqlite3.connect(self.files[0])
        con.execute('CREATE TABLE message_system_odd(message_row_id INTEGER PRIMARY KEY, "odd col" TEXT) WITHOUT ROWID')
        con.execute("INSERT INTO message_system_odd VALUES (5, 'v')")
        con.commit()
        con.close()
        _, rows, _ = self._run(module.get_whatsapp_group_messages)
        self.assertIn('odd: odd col v', rows[0][10])
        self.assertIn('chat_participant', rows[0][10])

    def test_call_log_without_id_keeps_the_other_content(self):
        self._build()
        con = sqlite3.connect(self.files[0])
        con.execute('DROP TABLE call_log')
        con.execute('CREATE TABLE call_log(jid_row_id INTEGER, duration INTEGER)')
        con.commit()
        con.close()
        _, rows, _ = self._run(module.get_whatsapp_one_to_one_messages)
        self.assertEqual(next(row[13] for row in rows if row[8] == 'Picture'), 'AQID')
        self.assertEqual(sorted(row[9] for row in rows if row[8] == 'Call'),
                         ['Call: call_log not read (no call_log table or _id column)'] * 2)

    def test_a_jid_row_without_raw_string_is_not_a_missing_row(self):
        self._build()
        con = sqlite3.connect(self.files[0])
        con.execute("INSERT INTO jid(_id, user, server, raw_string) VALUES (6, 'u', 's', NULL)")
        con.execute('INSERT INTO jid_map VALUES (6, 1)')
        con.commit()
        con.close()
        _, rows, _ = self._run(module.get_whatsapp_lid_map)
        self.assertEqual(rows[1], ('0', 'jid row 6 has no raw string', PEER, 'Peer'))

    def test_a_system_detail_naming_a_jid_row_without_raw_string_is_not_a_missing_row(self):
        self._build()
        con = sqlite3.connect(self.files[0])
        con.execute("INSERT INTO jid(_id, user, server, raw_string) VALUES (6, 'u', 's', NULL)")
        con.execute('INSERT INTO message_system_chat_participant VALUES (5, 6)')
        con.commit()
        con.close()
        _, rows, _ = self._run(module.get_whatsapp_group_messages)
        self.assertIn('6 (jid row has no raw string)', rows[0][10])
        self.assertNotIn('not in jid', rows[0][10])

    def test_a_reaction_table_without_rowid_keeps_the_enrichment(self):
        self._build()
        con = sqlite3.connect(self.files[0])
        con.execute('DROP TABLE message_add_on_reaction')
        con.execute('CREATE TABLE message_add_on_reaction(message_add_on_row_id INTEGER PRIMARY KEY, reaction TEXT, '
                    'sender_timestamp INTEGER) WITHOUT ROWID')
        con.execute("INSERT INTO message_add_on_reaction(message_add_on_row_id, reaction) VALUES (1, '+1')")
        con.commit()
        con.close()
        _, rows, _ = self._run(module.get_whatsapp_one_to_one_messages)
        self.assertIn('+1', {row[12] for row in rows if '+1' in row[12]}.pop())
        self.assertEqual(next(row[13] for row in rows if row[8] == 'Picture'), 'AQID')

    def test_a_profile_entry_without_a_name_is_skipped(self):
        self._write(PREFS + 'com.whatsapp_preferences_light.xml',
                    "<?xml version='1.0' encoding='utf-8' standalone='yes' ?><map>"
                    '<string value="orphan" /><string name="push_name">Tester</string></map>')
        _, rows, _ = self._run(module.get_whatsapp_user_profile)
        self.assertEqual(rows[0][1], 'Tester')

    def test_registration_keys_are_read_only_from_register_phone_prefs(self):
        self._write(PREFS + 'com.whatsapp_preferences_light.xml',
                    "<?xml version='1.0' encoding='utf-8' standalone='yes' ?><map>"
                    '<string name="push_name">Tester</string>'
                    f'<string name="{REG}country_code">stale</string></map>')
        self._write(PREFS + 'register_phone_prefs.xml',
                    "<?xml version='1.0' encoding='utf-8' standalone='yes' ?><map>"
                    f'<string name="{REG}country_code">1</string></map>')
        _, rows, _ = self._run(module.get_whatsapp_user_profile)
        self.assertEqual(rows[0][5], '1')

    def test_register_phone_prefs_gives_only_the_registration_keys(self):
        self._write(PREFS + 'register_phone_prefs.xml',
                    "<?xml version='1.0' encoding='utf-8' standalone='yes' ?><map>"
                    f'<string name="{REG}country_code">1</string><string name="push_name">Other</string></map>')
        _, rows, _ = self._run(module.get_whatsapp_user_profile)
        self.assertEqual(rows[0][1], '')
        self.assertEqual(rows[0][5], '1')

    def test_user_profile_reads_the_registration_screen_keys(self):
        self._write(PREFS + 'startup_prefs.xml',
                    "<?xml version='1.0' encoding='utf-8' standalone='yes' ?><map>"
                    '<string name="push_name">Tester</string><string name="version">2.0</string></map>')
        self._write(PREFS + 'register_phone_prefs.xml',
                    "<?xml version='1.0' encoding='utf-8' standalone='yes' ?><map>"
                    f'<string name="{REG}country_code">1</string>'
                    f'<string name="{REG}phone_number">0000000000</string>'
                    f'<int name="{REG}verification_state" value="3" />'
                    '<int name="version" value="7" /></map>')
        headers, rows, _ = self._run(module.get_whatsapp_user_profile)
        self.assertEqual(len(headers), 9)
        self.assertEqual(rows, [('2.0', 'Tester', '', '', '', '1', '0000000000', '3',
                                 PREFS + 'register_phone_prefs.xml, ' + PREFS + 'startup_prefs.xml')])

    def test_profile_photos_one_row_per_file_and_user(self):
        for prefix in ('data/data', 'data/user/0'):
            self._write(f'{prefix}/com.whatsapp/files/Avatars/{PEER}.j', 'jpeg')
        self._write('data/data/com.whatsapp/files/Avatars/me.j', 'jpeg')
        self._write(f'data/data/com.whatsapp/files/Avatars/{CHANNEL}.j', 'jpeg')
        self._write(f'data/user/10/com.whatsapp/files/Avatars/{GROUP}.j', 'jpeg')
        self._write('data/data/com.whatsapp/files/Avatars/other.txt', 'text')
        headers, rows, source = self._run(module.get_whatsapp_profile_photos)
        self.assertEqual(headers, ('Android User', 'JID', 'Kind', ('Photo', 'media')))
        self.assertEqual(sorted(row[:3] for row in rows),
                         sorted([('0', PEER, 'Contact'), ('10', GROUP, 'Group'), ('0', CHANNEL, 'Channel'),
                                 ('0', 'me', 'Own')]))
        self.assertEqual(len(source.split('\n')), 4)


if __name__ == '__main__':
    unittest.main()
