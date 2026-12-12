"""Signal - Messages reports who deleted a message for everyone and whom it mentions.

Structure copied from the public image pixel7a_a14 (Signal user_version 238; the same tables on the
private sample run): the CREATE TABLE statements of recipient, thread, message and mention are the
stored ones, every value is an example value. No store seen has message.deleted_by, so the test adds
that column to the stored message table to cover the case the module reads it."""
import sqlite3
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import signalAndroid as module

SENT = 1700000000000


REAL_SCHEMA = """
CREATE TABLE recipient (_id INTEGER PRIMARY KEY AUTOINCREMENT, type INTEGER DEFAULT 0,
    e164 TEXT UNIQUE DEFAULT NULL, aci TEXT UNIQUE DEFAULT NULL,
    pni TEXT UNIQUE DEFAULT NULL CHECK (pni LIKE 'PNI:%'), username TEXT UNIQUE DEFAULT NULL,
    email TEXT UNIQUE DEFAULT NULL, group_id TEXT UNIQUE DEFAULT NULL, distribution_list_id INTEGER DEFAULT NULL,
    call_link_room_id TEXT DEFAULT NULL, registered INTEGER DEFAULT 0, unregistered_timestamp INTEGER DEFAULT 0,
    blocked INTEGER DEFAULT 0, hidden INTEGER DEFAULT 0, profile_key TEXT DEFAULT NULL,
    profile_key_credential TEXT DEFAULT NULL, profile_sharing INTEGER DEFAULT 0,
    profile_given_name TEXT DEFAULT NULL, profile_family_name TEXT DEFAULT NULL,
    profile_joined_name TEXT DEFAULT NULL, profile_avatar TEXT DEFAULT NULL, last_profile_fetch INTEGER DEFAULT 0,
    system_given_name TEXT DEFAULT NULL, system_family_name TEXT DEFAULT NULL, system_joined_name TEXT DEFAULT NULL,
    system_nickname TEXT DEFAULT NULL, system_photo_uri TEXT DEFAULT NULL, system_phone_label TEXT DEFAULT NULL,
    system_phone_type INTEGER DEFAULT -1, system_contact_uri TEXT DEFAULT NULL, system_info_pending INTEGER DEFAULT 0,
    notification_channel TEXT DEFAULT NULL, message_ringtone TEXT DEFAULT NULL, message_vibrate INTEGER DEFAULT 0,
    call_ringtone TEXT DEFAULT NULL, call_vibrate INTEGER DEFAULT 0, mute_until INTEGER DEFAULT 0,
    message_expiration_time INTEGER DEFAULT 0, sealed_sender_mode INTEGER DEFAULT 0,
    storage_service_id TEXT UNIQUE DEFAULT NULL, storage_service_proto TEXT DEFAULT NULL,
    mention_setting INTEGER DEFAULT 0, capabilities INTEGER DEFAULT 0, last_session_reset BLOB DEFAULT NULL,
    wallpaper BLOB DEFAULT NULL, wallpaper_uri TEXT DEFAULT NULL, about TEXT DEFAULT NULL,
    about_emoji TEXT DEFAULT NULL, extras BLOB DEFAULT NULL, groups_in_common INTEGER DEFAULT 0,
    avatar_color TEXT DEFAULT NULL, chat_colors BLOB DEFAULT NULL, custom_chat_colors_id INTEGER DEFAULT 0,
    badges BLOB DEFAULT NULL, needs_pni_signature INTEGER DEFAULT 0, reporting_token BLOB DEFAULT NULL,
    phone_number_sharing INTEGER DEFAULT 0, phone_number_discoverable INTEGER DEFAULT 0,
    pni_signature_verified INTEGER DEFAULT 0, nickname_given_name TEXT DEFAULT NULL,
    nickname_family_name TEXT DEFAULT NULL, nickname_joined_name TEXT DEFAULT NULL, note TEXT DEFAULT NULL);
CREATE TABLE thread (_id INTEGER PRIMARY KEY AUTOINCREMENT, date INTEGER DEFAULT 0,
    meaningful_messages INTEGER DEFAULT 0, recipient_id INTEGER NOT NULL UNIQUE REFERENCES recipient (_id)
    ON DELETE CASCADE, read INTEGER DEFAULT 1, type INTEGER DEFAULT 0, error INTEGER DEFAULT 0, snippet TEXT,
    snippet_type INTEGER DEFAULT 0, snippet_uri TEXT DEFAULT NULL, snippet_content_type TEXT DEFAULT NULL,
    snippet_extras TEXT DEFAULT NULL, unread_count INTEGER DEFAULT 0, archived INTEGER DEFAULT 0,
    status INTEGER DEFAULT 0, has_delivery_receipt INTEGER DEFAULT 0, has_read_receipt INTEGER DEFAULT 0,
    expires_in INTEGER DEFAULT 0, last_seen INTEGER DEFAULT 0, has_sent INTEGER DEFAULT 0,
    last_scrolled INTEGER DEFAULT 0, pinned INTEGER DEFAULT 0, unread_self_mention_count INTEGER DEFAULT 0,
    active INTEGER DEFAULT 0, snippet_message_extras BLOB DEFAULT NULL);
CREATE TABLE message (_id INTEGER PRIMARY KEY AUTOINCREMENT, date_sent INTEGER NOT NULL,
    date_received INTEGER NOT NULL, date_server INTEGER DEFAULT -1,
    thread_id INTEGER NOT NULL REFERENCES thread (_id) ON DELETE CASCADE,
    from_recipient_id INTEGER NOT NULL REFERENCES recipient (_id) ON DELETE CASCADE, from_device_id INTEGER,
    to_recipient_id INTEGER NOT NULL REFERENCES recipient (_id) ON DELETE CASCADE, type INTEGER NOT NULL,
    body TEXT, read INTEGER DEFAULT 0, ct_l TEXT, exp INTEGER, m_type INTEGER, m_size INTEGER, st INTEGER,
    tr_id TEXT, subscription_id INTEGER DEFAULT -1, receipt_timestamp INTEGER DEFAULT -1,
    has_delivery_receipt INTEGER DEFAULT 0, has_read_receipt INTEGER DEFAULT 0, viewed INTEGER DEFAULT 0,
    mismatched_identities TEXT DEFAULT NULL, network_failures TEXT DEFAULT NULL, expires_in INTEGER DEFAULT 0,
    expire_started INTEGER DEFAULT 0, notified INTEGER DEFAULT 0, quote_id INTEGER DEFAULT 0,
    quote_author INTEGER DEFAULT 0, quote_body TEXT DEFAULT NULL, quote_missing INTEGER DEFAULT 0,
    quote_mentions BLOB DEFAULT NULL, quote_type INTEGER DEFAULT 0, shared_contacts TEXT DEFAULT NULL,
    unidentified INTEGER DEFAULT 0, link_previews TEXT DEFAULT NULL, view_once INTEGER DEFAULT 0,
    reactions_unread INTEGER DEFAULT 0, reactions_last_seen INTEGER DEFAULT -1, remote_deleted INTEGER DEFAULT 0,
    mentions_self INTEGER DEFAULT 0, notified_timestamp INTEGER DEFAULT 0, server_guid TEXT DEFAULT NULL,
    message_ranges BLOB DEFAULT NULL, story_type INTEGER DEFAULT 0, parent_story_id INTEGER DEFAULT 0,
    export_state BLOB DEFAULT NULL, exported INTEGER DEFAULT 0, scheduled_date INTEGER DEFAULT -1,
    latest_revision_id INTEGER DEFAULT NULL REFERENCES message (_id) ON DELETE CASCADE,
    original_message_id INTEGER DEFAULT NULL REFERENCES message (_id) ON DELETE CASCADE,
    revision_number INTEGER DEFAULT 0, message_extras BLOB DEFAULT NULL);
CREATE TABLE mention(_id INTEGER PRIMARY KEY AUTOINCREMENT, thread_id INTEGER, message_id INTEGER,
    recipient_id INTEGER, range_start INTEGER, range_length INTEGER);
"""


def database(with_columns=True):
    connection = sqlite3.connect(':memory:')
    connection.executescript(REAL_SCHEMA)
    if with_columns:
        connection.execute('ALTER TABLE message ADD COLUMN deleted_by INTEGER DEFAULT NULL')
    connection.executemany(
        'INSERT INTO recipient (_id, e164, profile_joined_name) VALUES (?, ?, ?)',
        [(1, '+15550000001', 'Local'), (2, '+15550000002', 'Alice'), (3, '+15550000003', None), (4, None, None)])
    connection.execute('INSERT INTO thread (_id, recipient_id) VALUES (1, 2)')
    rows = [(1, 20, 'hi @Local @someone', 2, 1, 0, 1),
            (2, 20, '', 2, 1, 2, 0),
            (3, 23, 'plain', 1, 2, None, None),
            (4, 20, '', 2, 1, 4, None)]
    for message_id, kind, body, sender, receiver, deleted_by, mentions_self in rows:
        connection.execute(
            'INSERT INTO message (_id, date_sent, date_received, thread_id, type, body, from_recipient_id, '
            'to_recipient_id, mentions_self) VALUES (?, ?, ?, 1, ?, ?, ?, ?, ?)',
            (message_id, SENT + message_id * 1000, SENT + message_id * 1000, kind, body, sender, receiver,
             mentions_self))
        if with_columns:
            connection.execute('UPDATE message SET deleted_by = ? WHERE _id = ?', (deleted_by, message_id))
    connection.executemany(
        'INSERT INTO mention (thread_id, message_id, recipient_id, range_start, range_length) VALUES (?, ?, ?, ?, ?)',
        [(1, 1, 3, 10, 8), (1, 1, 1, 3, 6)])
    return connection


def run(connection):
    context = SimpleNamespace(get_files_found=lambda: [], get_relative_path=lambda path: path)
    with mock.patch.object(module, '_open_signal_database',
                           return_value=iter([(connection, 'signal.db')])), \
            mock.patch.object(module, '_modern_key', return_value=None), \
            mock.patch.object(module, '_container', return_value=''):
        return module.get_signalMessages.__wrapped__(context)


def names(headers):
    return [h[0] if isinstance(h, tuple) else h for h in headers]


class SignalDeletionsAndMentionsTest(unittest.TestCase):

    def test_columns_follow_the_public_ones(self):
        headers, rows, source = run(database())
        self.assertEqual(names(headers)[-6:], ['Revision Number', 'Latest Revision ID',
                                               'Original Message ID', 'Deleted By', 'Mentions',
                                               'Mentions Me'])
        self.assertEqual(source, 'signal.db')
        self.assertEqual({len(row) for row in rows}, {len(headers)})

    def test_deleted_by_and_mentions_are_named_per_message(self):
        headers, rows, _ = run(database())
        col = {name: i for i, name in enumerate(names(headers))}
        by_id = {row[col['Message ID']]: row for row in rows}
        extras = {message_id: tuple(row[col[c]] for c in ('Deleted By', 'Mentions', 'Mentions Me'))
                  for message_id, row in by_id.items()}
        self.assertEqual(extras, {
            1: ('', 'Local, +15550000003', 'Yes'),     # range_start order, not row order
            2: ('Alice', '', ''),
            3: ('', '', ''),
            4: ('4', '', ''),                           # no display name: the recipient _id
        })
        # The public columns of a row are unchanged.
        self.assertEqual([by_id[1][col[c]] for c in ('Direction', 'Sender', 'Conversation', 'Message')],
                         ['Incoming', 'Alice', 'Alice', 'hi @Local @someone'])
        self.assertEqual(by_id[3][col['Direction']], 'Outgoing')

    def test_remote_deleted_accepts_the_current_recipient_and_the_legacy_flag(self):
        connection = database()
        connection.execute('UPDATE message SET remote_deleted = 1 WHERE _id = 3')
        headers, rows, _ = run(connection)
        col = {name: i for i, name in enumerate(names(headers))}
        self.assertEqual({row[col['Message ID']]: row[col['Remote Deleted']] for row in rows},
                         {1: 'No', 2: 'Yes', 3: 'Yes', 4: 'Yes'})

    def test_the_stored_schema_has_no_deleted_by_and_leaves_it_blank(self):
        headers, rows, _ = run(database(with_columns=False))
        col = {name: i for i, name in enumerate(names(headers))}
        self.assertEqual(len(rows), 4)
        self.assertEqual({row[col['Deleted By']] for row in rows}, {''})
        self.assertEqual({row[col['Message ID']]: row[col['Mentions']] for row in rows if row[col['Mentions']]},
                         {1: 'Local, +15550000003'})
        self.assertEqual(names(headers)[-3:], ['Deleted By', 'Mentions', 'Mentions Me'])

    def test_a_build_without_the_mention_table_keeps_its_messages(self):
        connection = database()
        connection.execute('DROP TABLE mention')
        headers, rows, _ = run(connection)
        col = {name: i for i, name in enumerate(names(headers))}
        self.assertEqual(len(rows), 4)
        self.assertEqual({row[col['Mentions']] for row in rows}, {''})
        self.assertEqual({row[col['Message ID']]: row[col['Deleted By']] for row in rows if row[col['Deleted By']]},
                         {2: 'Alice', 4: '4'})

    def test_a_mention_without_a_recipient_is_skipped(self):
        connection = database()
        connection.execute('INSERT INTO mention (thread_id, message_id, recipient_id, range_start, range_length) '
                           'VALUES (1, 3, NULL, 0, 4)')
        headers, rows, _ = run(connection)
        col = {name: i for i, name in enumerate(names(headers))}
        self.assertEqual({row[col['Message ID']]: row[col['Mentions']] for row in rows if row[col['Mentions']]},
                         {1: 'Local, +15550000003'})


if __name__ == '__main__':
    unittest.main()
