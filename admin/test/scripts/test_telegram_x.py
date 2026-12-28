"""Tests for scripts/artifacts/telegramX.py on synthetic TDLib account folders.

The fixture (telegram_x_fixture.py) writes td.binlog and db.sqlite encrypted as TDLib writes them
when the app sets no key, with the stored objects in tdlib/td's parse() order; every value is
invented.
"""
import hashlib
import collections
import inspect
import os
import pathlib
import shutil
import sqlite3
import struct
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from admin.test.scripts import telegram_x_fixture as fixture
from scripts.artifacts import telegramX as module

ACCOUNT_HEADERS = ('Account Folder', 'Android User', 'User ID', 'Name', 'Phone', 'Database', 'Chats', 'Messages',
                   'Location')
MESSAGE_HEADERS = ('Date', 'Edited', 'Original Message Sent', 'Direction', 'Sender Name', 'Chat Name', 'Text', 'Account Folder',
                   'Android User', 'Chat ID', 'Chat Type', 'Message ID', 'Sender ID', 'Content Type', 'Forwarded From',
                   'Author Signature', 'Pinned', 'Send Failed', 'Decoding Note', 'Thread')


def utc(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc)


def digest(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


class TelegramX(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        module._stores.clear()  # pylint: disable=protected-access
        self.addCleanup(module._stores.clear)  # pylint: disable=protected-access

    def _account(self, folder='data/data', name='tdlib', **kwargs):
        return list(fixture.build_account(str(self.root / folder / fixture.PACKAGE / 'files' / name), **kwargs))

    def _run(self, artifact, files):
        report = self.root / 'report'
        context = SimpleNamespace(get_files_found=lambda: files, get_report_folder=lambda: str(report),
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        log = []
        with mock.patch.object(module, 'logfunc', log.append):
            headers, rows, source = getattr(module, artifact).__wrapped__(context)
        return headers, rows, source, log

    def _messages(self, files):
        headers, rows, source, log = self._run('telegram_x_messages', files)
        self.assertEqual(tuple(h[0] if isinstance(h, tuple) else h for h in headers), MESSAGE_HEADERS)
        by_text = {}
        for row in rows:
            by_text[(row[MESSAGE_HEADERS.index('Chat ID')], row[MESSAGE_HEADERS.index('Date')])] = row
        return rows, by_text, source, log

    def test_account_is_decrypted_and_described(self):
        files = self._account()
        _, rows, source, log = self._run('telegram_x_accounts', files)
        self.assertEqual(log, [])
        self.assertEqual(rows, [('tdlib', '0', fixture.ME, 'Owner Account', '15550000001', 'read', 6, 8,
                                 f'data/data/{fixture.PACKAGE}/files/tdlib')])
        self.assertEqual(source.split('\n'), files)

    def test_messages_are_decoded(self):
        rows, by_key, _, log = self._messages(self._account())
        self.assertEqual(log, [])
        self.assertEqual(len(rows), 8)
        col = MESSAGE_HEADERS.index

        hello = by_key[(fixture.ALICE, utc(fixture.T0 + 60))]
        self.assertEqual((hello[col('Text')], hello[col('Sender Name')], hello[col('Direction')],
                          hello[col('Message ID')], hello[col('Chat Type')], hello[col('Chat Name')]),
                         ('Hello from Alice', 'Alice Example', 'Incoming', 1, 'Private chat', 'Alice Example'))

        reply = by_key[(fixture.ALICE, utc(fixture.T0 + 120))]
        self.assertEqual((reply[col('Text')], reply[col('Direction')], reply[col('Edited')], reply[col('Pinned')],
                          reply[col('Sender Name')]),
                         ('Reply with emoji \U0001f600', 'Outgoing', utc(fixture.T0 + 180), 'Yes', 'Owner Account'))

        photo = by_key[(fixture.ALICE, utc(fixture.T0 + 240))]
        self.assertEqual((photo[col('Content Type')], photo[col('Text')], photo[col('Decoding Note')]),
                         ('Photo', '', ''))

        long_text = by_key[(-fixture.GROUP, utc(fixture.T0 + 300))]
        self.assertEqual(long_text[col('Text')], 'x' * 300)
        self.assertEqual((long_text[col('Forwarded From')], long_text[col('Original Message Sent')]),
                         ('Alice Example', utc(fixture.T0 + 300 - 3600)))

        hidden = by_key[(-fixture.GROUP, utc(fixture.T0 + 360))]
        self.assertEqual((hidden[col('Sender ID')], hidden[col('Sender Name')], hidden[col('Forwarded From')]),
                         (fixture.UNKNOWN_USER, '', 'Hidden Name'))

        post = by_key[(fixture.CHANNEL_DIALOG, utc(fixture.T0 + 420))]
        self.assertEqual((post[col('Text')], post[col('Chat Type')], post[col('Sender Name')],
                          post[col('Forwarded From')], post[col('Message ID')]),
                         ('Channel post', 'Channel', 'Example Channel', 'Example Supergroup', 10))

        secret = by_key[(fixture.SECRET_DIALOG, utc(fixture.T0 + 540))]
        self.assertEqual((secret[col('Chat Type')], secret[col('Chat Name')], secret[col('Message ID')],
                          secret[col('Text')]), ('Secret chat', 'Alice Example', '', 'Secret hello'))
        self.assertEqual(secret[col('Thread')], f'tdlib 0 {fixture.SECRET_DIALOG}')

    def test_a_field_not_read_leaves_the_header_and_says_so(self):
        _, by_key, _, _ = self._messages(self._account())
        col = MESSAGE_HEADERS.index
        draft = by_key[(fixture.SUPERGROUP_DIALOG, utc(fixture.T0 + 480))]
        self.assertEqual((draft[col('Chat Type')], draft[col('Sender Name')], draft[col('Message ID')],
                          draft[col('Content Type')], draft[col('Text')]),
                         ('Supergroup', 'Bob', 5, '', ''))
        self.assertIn('thread draft', draft[col('Decoding Note')])

    def test_chats_list_dialogs_without_messages(self):
        _, rows, _, _ = self._run('telegram_x_chats', self._account())
        chats = {row[4]: row for row in rows}
        self.assertEqual(set(chats), {fixture.ALICE, fixture.BOB, -fixture.GROUP, fixture.CHANNEL_DIALOG,
                                      fixture.SUPERGROUP_DIALOG, fixture.SECRET_DIALOG})
        self.assertEqual(chats[fixture.BOB][5:], ('Private chat', 'Bob', 0))
        self.assertEqual(chats[fixture.BOB][:2], ('', ''))
        self.assertEqual(chats[fixture.ALICE][:2], (utc(fixture.T0 + 240), utc(fixture.T0 + 60)))
        self.assertEqual(chats[-fixture.GROUP][5:], ('Group', 'Example Group', 2))

    def test_users(self):
        _, rows, _, _ = self._run('telegram_x_users', self._account())
        users = {row[2]: row for row in rows}
        self.assertEqual(users[fixture.ALICE][3:], ('Alice', 'Example', '15550000002', 'Yes', 'Yes', 'No', 'No',
                                                    'No'))
        self.assertEqual(users[fixture.ME][-1], 'Yes')
        self.assertEqual(users[1000004][8], 'Yes')

    def test_account_owner_is_blank_without_my_id(self):
        _, rows, _, _ = self._run('telegram_x_users', self._account(my_id=None))
        self.assertEqual({row[-1] for row in rows}, {''})

    def test_binlog_events_are_replayed(self):
        """Event 2 is rewritten with the real sqlite_key; my_id I999 (event 3) is erased."""
        files = self._account(my_id=None)
        _, rows, _, _ = self._run('telegram_x_accounts', files)
        self.assertEqual(rows[0][2], '')
        self.assertEqual(rows[0][5], 'read')

    def test_wrong_binlog_key_reads_nothing(self):
        files = self._account(binlog_key=b'not cucumber')
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertTrue(rows[0][5].startswith('not read: '))
        self.assertEqual(rows[0][6:8], ('', ''))
        self.assertEqual(self._run('telegram_x_messages', files)[1], [])
        self.assertEqual(rows[0][5], 'not read: td.binlog could not be replayed (it is not encrypted with the '
                                     'key TDLib uses when the app sets none)')
        self.assertFalse(any('holds no sqlite_key' in line for line in log))

    def test_damaged_binlog_event_is_skipped_and_logged(self):
        files = self._account()
        fixture.build_binlog(files[0], b'K' * 32, damaged=True)
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertEqual(rows[0][2], '')  # the damaged last event held my_id
        self.assertEqual(rows[0][5], 'read')
        self.assertTrue(any('failed their checksum' in line for line in log))

    def test_invalid_event_size_ends_replay_and_is_logged(self):
        files = self._account()
        fixture.build_binlog(files[0], b'K' * 32, tail=struct.pack('<i', 6) + b'\0' * 36)
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertEqual((rows[0][2], rows[0][5]), (fixture.ME, 'read'))
        self.assertTrue(any('replay stopped after' in line and 'invalid size' in line for line in log))

    def test_missing_binlog(self):
        files = self._account()[1:]
        _, rows, source, log = self._run('telegram_x_accounts', files)
        self.assertEqual(rows[0][5], 'not read: no td.binlog')
        self.assertEqual(source, files[0])
        self.assertEqual(len(log), 1)

    def test_folder_with_only_a_binlog(self):
        files = self._account()[:1]
        _, rows, source, log = self._run('telegram_x_accounts', files)
        self.assertEqual((rows[0][2], rows[0][5], rows[0][6], rows[0][7]),
                         (fixture.ME, 'not read: no db.sqlite', '', ''))
        self.assertEqual(source, files[0])
        self.assertEqual(len(log), 1)

    def test_wrong_sqlite_key_is_not_read(self):
        files = self._account()
        fixture.build_binlog(files[0], b'Z' * 32)
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertEqual(rows[0][5], 'not read: the sqlite_key in td.binlog does not authenticate it')
        self.assertEqual(len(log), 1)

    def test_entities_outside_the_text_are_flagged(self):
        rows = [(fixture.ALICE, fixture._server(1), fixture.ALICE,  # pylint: disable=protected-access
                 fixture.message(fixture._server(1), fixture.T0, sender=fixture.ALICE,  # pylint: disable=protected-access
                                 text='short', entities=((5, 2, 10),)))]
        _, by_key, _, _ = self._messages(self._account(rows=rows))
        note = by_key[(fixture.ALICE, utc(fixture.T0))][MESSAGE_HEADERS.index('Decoding Note')]
        self.assertIn('formatting entities lie outside the text', note)

    def test_entity_offsets_count_utf16_units(self):
        text = '\U0001f600 bold'  # the emoji is two UTF-16 code units
        rows = [(fixture.ALICE, fixture._server(1), fixture.ALICE,  # pylint: disable=protected-access
                 fixture.message(fixture._server(1), fixture.T0, sender=fixture.ALICE,  # pylint: disable=protected-access
                                 text=text, entities=((5, 3, 4),)))]
        _, by_key, _, _ = self._messages(self._account(rows=rows))
        row = by_key[(fixture.ALICE, utc(fixture.T0))]
        self.assertEqual((row[MESSAGE_HEADERS.index('Text')], row[MESSAGE_HEADERS.index('Decoding Note')]),
                         (text, ''))

    def test_two_accounts_and_two_android_users(self):
        files = self._account() + self._account(name='tdlib1', sqlite_key=b'L' * 32) + \
            self._account(folder='data/user/10', sqlite_key=b'M' * 32)
        _, rows, source, _ = self._run('telegram_x_accounts', files)
        self.assertEqual([(row[0], row[1], row[5]) for row in rows],
                         [('tdlib', '0', 'read'), ('tdlib1', '0', 'read'), ('tdlib', '10', 'read')])
        self.assertEqual(len(source.split('\n')), 6)
        self.assertEqual(len(self._run('telegram_x_messages', files)[1]), 24)

    def test_threads_keep_android_users_apart(self):
        files = self._account() + self._account(folder='data/user/10', sqlite_key=b'M' * 32)
        rows = self._run('telegram_x_messages', files)[1]
        col = MESSAGE_HEADERS.index
        threads = {}
        for row in rows:
            threads.setdefault(row[col('Thread')], set()).add(row[col('Android User')])
        self.assertIn(f'tdlib 0 {fixture.ALICE}', threads)
        self.assertIn(f'tdlib 10 {fixture.ALICE}', threads)
        self.assertTrue(all(len(users) == 1 for users in threads.values()))

    def test_first_and_last_message_follow_dates(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.ALICE, server(1), fixture.ALICE,
                 fixture.message(server(1), fixture.T0 + 500, sender=fixture.ALICE, text='late, low id')),
                (fixture.ALICE, server(2), fixture.ALICE,
                 fixture.message(server(2), fixture.T0 + 100, sender=fixture.ALICE, text='early')),
                (fixture.ALICE, server(3), fixture.ALICE, b'damaged')]
        _, chats, _, _ = self._run('telegram_x_chats', self._account(rows=rows))
        alice = {row[4]: row for row in chats}[fixture.ALICE]
        self.assertEqual((alice[0], alice[1], alice[7]), (utc(fixture.T0 + 500), utc(fixture.T0 + 100), 3))

    def test_sender_comes_from_the_record_without_the_column(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.ALICE, server(1), None,
                 fixture.message(server(1), fixture.T0, sender=fixture.ALICE, text='hi'))]
        col = MESSAGE_HEADERS.index
        for files in (self._account(rows=rows), self._account(name='tdlib2', rows=rows, sender_column=False)):
            module._stores.clear()  # pylint: disable=protected-access
            row = self._run('telegram_x_messages', files)[1][0]
            self.assertEqual((row[col('Sender ID')], row[col('Sender Name')]), (fixture.ALICE, 'Alice Example'))

    def test_a_nested_copy_is_not_another_account(self):
        files = self._account()
        nested = self.root / 'data/data' / fixture.PACKAGE / 'files' / 'tdlib' / 'backup' / 'tdlib1'
        shutil.copytree(pathlib.Path(files[0]).parent, nested, ignore=shutil.ignore_patterns('backup'))
        files += [str(nested / 'td.binlog'), str(nested / 'db.sqlite')]
        _, rows, source, _ = self._run('telegram_x_accounts', files)
        self.assertEqual([(row[0], row[1]) for row in rows], [('tdlib', '0')])
        self.assertNotIn('backup', source)

    def test_a_damaged_common_table_keeps_the_messages(self):
        files = self._account(broken_common=True)
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertEqual((rows[0][3], rows[0][5]), ('', 'read'))
        self.assertTrue(any('the common table could not be read' in line for line in log))
        _, by_key, _, _ = self._messages(files)
        alice = by_key[(fixture.ALICE, utc(fixture.T0 + 60))]
        self.assertEqual((alice[MESSAGE_HEADERS.index('Text')], alice[MESSAGE_HEADERS.index('Chat Name')]),
                         ('Hello from Alice', ''))

    def test_a_channel_post_keeps_its_sender_without_the_column(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.CHANNEL_DIALOG, server(10), None,
                 fixture.message(server(10), fixture.T0, text='Post', sender_dialog=fixture.CHANNEL_DIALOG))]
        col = MESSAGE_HEADERS.index
        for files in (self._account(rows=rows), self._account(name='tdlib2', rows=rows, sender_column=False)):
            module._stores.clear()  # pylint: disable=protected-access
            row = self._run('telegram_x_messages', files)[1][0]
            self.assertEqual((row[col('Sender ID')], row[col('Sender Name')]),
                             (fixture.CHANNEL_DIALOG, 'Example Channel'))

    def test_rows_without_a_chat_identifier_are_skipped_and_logged(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(None, server(1), fixture.ALICE, fixture.message(server(1), fixture.T0, sender=fixture.ALICE,
                                                                 text='No chat')),
                (fixture.ALICE, server(2), fixture.ALICE, fixture.message(server(2), fixture.T0 + 1,
                                                                          sender=fixture.ALICE, text='Kept'))]
        files = self._account(rows=rows, dialogs=(None, fixture.ALICE, fixture.BOB))
        _, chats, _, _ = self._run('telegram_x_chats', files)
        self.assertEqual(sorted(row[4] for row in chats), sorted([fixture.BOB, fixture.ALICE]))
        _, accounts, _, _ = self._run('telegram_x_accounts', files)
        self.assertEqual((accounts[0][6], accounts[0][7]), (2, 2))
        _, messages, _, log = self._run('telegram_x_messages', files)
        self.assertEqual([row[MESSAGE_HEADERS.index('Text')] for row in messages], ['Kept'])
        self.assertIn('Telegram X: 1 message record(s) have no chat identifier and are not listed', log)

    def test_a_damaged_messages_table_does_not_stop_other_accounts(self):
        files = self._account(messages_table='no data') + self._account(name='tdlib1', sqlite_key=b'L' * 32)
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertEqual([(row[0], row[5]) for row in rows], [('tdlib', 'read'), ('tdlib1', 'read')])
        _, chats, _, log = self._run('telegram_x_chats', files)
        broken = [row for row in chats if row[2] == 'tdlib']
        # the counts still come from the table; the dates need the records
        self.assertEqual({row[4]: row[7] for row in broken},
                         {row[4]: row[7] for row in chats if row[2] == 'tdlib1'})
        self.assertTrue(broken and all(row[0] == '' and row[1] == '' for row in broken))
        self.assertTrue(any(row[2] == 'tdlib1' and row[7] for row in chats))
        self.assertTrue(any('tdlib: the messages table could not be read' in line for line in log))
        _, messages, _, log = self._run('telegram_x_messages', files)
        self.assertEqual({row[MESSAGE_HEADERS.index('Account Folder')] for row in messages}, {'tdlib1'})
        self.assertTrue(any('the messages table could not be read' in line for line in log))

    def test_a_missing_messages_table_leaves_counts_blank(self):
        files = self._account(messages_table='missing')
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertEqual((rows[0][5], rows[0][6], rows[0][7]), ('read', '', ''))
        self.assertTrue(any('has no messages table' in line for line in log))
        _, chats, _, _ = self._run('telegram_x_chats', files)
        self.assertTrue(chats and all(row[7] == '' for row in chats))

    def test_a_sender_that_is_not_a_number_falls_back_to_the_record(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.ALICE, server(1), 'text', fixture.message(server(1), fixture.T0, sender=fixture.ALICE,
                                                                   text='One')),
                (fixture.ALICE, server(2), b'\x01', fixture.message(server(2), fixture.T0 + 1, sender=fixture.ALICE,
                                                                     text='Two'))]
        col = MESSAGE_HEADERS.index
        messages = self._run('telegram_x_messages', self._account(rows=rows))[1]
        self.assertEqual([(row[col('Sender ID')], row[col('Sender Name')]) for row in messages],
                         [(fixture.ALICE, 'Alice Example')] * 2)

    def test_a_new_report_run_reads_the_files_again(self):
        files = self._account()
        def context(report):
            return SimpleNamespace(get_files_found=lambda: files, get_report_folder=lambda: str(self.root / report),
                                   get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc', lambda _: None):
            first = module.telegram_x_accounts.__wrapped__(context('report1'))[1]
            self._account(my_id=fixture.ALICE)  # the same paths now hold another account
            second = module.telegram_x_accounts.__wrapped__(context('report2'))[1]
        self.assertEqual((first[0][2], second[0][2]), (fixture.ME, fixture.ALICE))

    def test_a_malformed_my_id_leaves_the_owner_unknown(self):
        files = self._account()
        fixture.build_binlog(files[0], b'K' * 32, my_id='--1')
        _, rows, _, _ = self._run('telegram_x_accounts', files)
        self.assertEqual((rows[0][2], rows[0][5]), ('', 'read'))
        _, users, _, _ = self._run('telegram_x_users', files)
        self.assertEqual({row[-1] for row in users}, {''})

    def test_a_signed_secret_chat_key_names_its_chat(self):
        dialog = -2000000000000 - 4002
        files = self._account(dialogs=(dialog,), extra_common=(('sc-4002', fixture.secret_chat(fixture.BOB)),))
        _, chats, _, _ = self._run('telegram_x_chats', files)
        self.assertIn((dialog, 'Secret chat', 'Bob'), [(row[4], row[5], row[6]) for row in chats])

    def test_a_missing_dialogs_table_is_logged(self):
        files = self._account(dialogs_table=False)
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertEqual((rows[0][5], rows[0][6]), ('read', ''))
        self.assertTrue(any('has no dialogs table; Chats is blank' in line for line in log))
        _, chats, _, log = self._run('telegram_x_chats', files)
        self.assertTrue(chats and all(row[7] for row in chats))  # chats found in messages are kept
        self.assertTrue(any('has no dialogs table; only chats found in the messages table' in line for line in log))

    def test_identical_storage_views_are_read_once(self):
        files = self._account()
        mirror = self.root / 'data/user/0' / fixture.PACKAGE / 'files' / 'tdlib'
        shutil.copytree(pathlib.Path(files[0]).parent, mirror)
        files += [str(mirror / 'td.binlog'), str(mirror / 'db.sqlite')]
        _, rows, _, _ = self._run('telegram_x_accounts', files)
        self.assertEqual(len(rows), 1)

    def test_evidence_is_unchanged(self):
        files = self._account()
        before = [digest(path) for path in files]
        listing = sorted(os.listdir(os.path.dirname(files[0])))
        for artifact in ('telegram_x_accounts', 'telegram_x_chats', 'telegram_x_messages', 'telegram_x_users'):
            self._run(artifact, files)
        self.assertEqual([digest(path) for path in files], before)
        self.assertEqual(sorted(os.listdir(os.path.dirname(files[0]))), listing)
        decrypted = list((self.root / 'report' / 'telegram_x_decrypted').iterdir())
        self.assertEqual(len(decrypted), 1)
        self.assertEqual(decrypted[0].read_bytes()[:16], b'SQLite format 3\x00')

    def test_32_bit_ids_before_version_33(self):
        blob = (struct.pack('<i', 30) + struct.pack('<I', (1 << 10) | (1 << 29)) + struct.pack('<I', 0)
                + struct.pack('<q', fixture._server(4)) + struct.pack('<i', 777)  # pylint: disable=protected-access
                + struct.pack('<i', fixture.T0) + struct.pack('<i', 0) + fixture.tl_bytes('old format'))
        message = module._message(blob + struct.pack('<i', 0))  # pylint: disable=protected-access
        self.assertEqual((message['date'], message['text'], message['note']), (fixture.T0, 'old format', ''))
        cut = module._message(blob)  # pylint: disable=protected-access
        self.assertEqual(cut['text'], 'old format')
        self.assertTrue(cut['note'].startswith('the record is damaged after the text'))

    def test_chat_kinds_follow_dialog_id_ranges(self):
        kind = module._chat_kind  # pylint: disable=protected-access
        self.assertEqual([kind(5), kind(-5), kind(-1000000000005), kind(-2000000000000 + 5)],
                         ['Private chat', 'Group', 'Channel', 'Secret chat'])
        monoforum = -1000000000000 - (1000000000000 + (1 << 31) + 1)
        self.assertEqual([kind(monoforum), kind(-1000000000000 - 3000000000000)], ['Channel'] * 2)
        self.assertEqual({kind(0), kind(-1000000000000), kind(-2000000000000), kind(1 << 40),
                          kind(-1000000000000 - 3000000000000 - 1)}, {'Invalid chat ID'})

    def test_a_value_of_255_bytes_is_read_and_a_bad_field_is_not_called_a_checksum_failure(self):
        path = str(self.root / 'td.binlog')
        long_value = b'V' * 255
        fixture.build_binlog(path, b'K' * 32, extra_events=(
            (0x1f18, fixture._key_value(b'long', long_value)),  # pylint: disable=protected-access
            (0x1f18, b'\xff\0\0\0')))
        _, config_pmc, note = module._read_binlog(path)  # pylint: disable=protected-access
        self.assertEqual(config_pmc[b'long'], long_value)
        self.assertEqual(note, '1 binlog key-value event(s) could not be decoded and were skipped')

    def test_a_missing_common_table_is_logged(self):
        files = self._account(common_table=False)
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertEqual(rows[0][5], 'read')
        self.assertTrue(any('has no common table; user and chat names are blank' in line for line in log))

    def test_messages_alone_logs_a_missing_messages_table(self):
        _, rows, _, log = self._run('telegram_x_messages', self._account(messages_table='missing'))
        self.assertEqual(rows, [])
        self.assertTrue(any('tdlib: db.sqlite has no messages table' in line for line in log))

    def _replace_queries(self, files, folder, replace):
        """Run Accounts so the stores are built, then pass one account's get_sqlite_db_records results through
        replace(records, query)."""
        self._run('telegram_x_accounts', files)
        target = next(s['database'] for s in module._stores.values()  # pylint: disable=protected-access
                      if s['folder'] == folder)
        real = module.get_sqlite_db_records

        def records(path, query):
            found = real(path, query)
            return replace(found, query) if path == target else found

        patcher = mock.patch.object(module, 'get_sqlite_db_records', records)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_a_messages_table_that_fails_part_way_lists_nothing_from_it(self):
        files = self._account() + self._account(name='tdlib1', sqlite_key=b'L' * 32)

        def replace(records, query):
            if 'data FROM messages' not in query:
                return records

            def failing():
                for index, row in enumerate(records):
                    if index == 2:
                        raise sqlite3.DatabaseError('database disk image is malformed')
                    yield row
            return failing()

        self._replace_queries(files, 'tdlib', replace)
        _, messages, _, log = self._run('telegram_x_messages', files)
        self.assertEqual({row[MESSAGE_HEADERS.index('Account Folder')] for row in messages}, {'tdlib1'})
        self.assertTrue(any('tdlib: the messages table could not be read (DatabaseError)' in line for line in log))
        self.assertFalse(any('could not be read and are not listed' in line for line in log))
        _, chats, _, _ = self._run('telegram_x_chats', files)
        broken = [row for row in chats if row[2] == 'tdlib']
        self.assertEqual({row[4]: row[7] for row in broken},
                         {row[4]: row[7] for row in chats if row[2] == 'tdlib1'})
        self.assertTrue(broken and all(row[0] == '' and row[1] == '' for row in broken))

    def test_chats_keep_message_only_chats_when_the_records_cannot_be_read(self):
        files = self._account(messages_table='no data', dialogs=(fixture.ALICE,))
        with_records = {row[4] for row in self._run('telegram_x_chats', self._account(
            name='tdlib1', sqlite_key=b'L' * 32, dialogs=(fixture.ALICE,)))[1]}
        module._stores.clear()  # pylint: disable=protected-access
        _, chats, _, _ = self._run('telegram_x_chats', files)
        self.assertEqual({row[4] for row in chats}, with_records)
        self.assertGreater(len(with_records), 1)
        self.assertTrue(all(row[0] == '' and row[1] == '' for row in chats))
        self.assertTrue(any(row[7] for row in chats))

    def test_a_message_that_failed_to_send_is_marked(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.ALICE, server(1), fixture.ME, fixture.message(server(1), fixture.T0, sender=fixture.ME,
                                                                       outgoing=True, text='Sent')),
                (fixture.ALICE, server(2), fixture.ME, fixture.message(server(2), fixture.T0 + 1, sender=fixture.ME,
                                                                       outgoing=True, text='Not sent', failed=True))]
        col = MESSAGE_HEADERS.index
        messages = self._run('telegram_x_messages', self._account(rows=rows))[1]
        self.assertEqual([(row[col('Text')], row[col('Direction')], row[col('Send Failed')]) for row in messages],
                         [('Sent', 'Outgoing', 'No'), ('Not sent', 'Outgoing', 'Yes')])

    def test_a_negative_entity_count_marks_the_record_damaged(self):
        server = fixture._server  # pylint: disable=protected-access
        data = fixture.message(server(1), fixture.T0, sender=fixture.ALICE, text='Hello')
        self.assertEqual(data[-4:], fixture.tl_int(0))
        rows = [(fixture.ALICE, server(1), fixture.ALICE, data[:-4] + fixture.tl_int(-1))]
        col = MESSAGE_HEADERS.index
        messages = self._run('telegram_x_messages', self._account(rows=rows))[1]
        self.assertEqual(messages[0][col('Text')], 'Hello')
        self.assertTrue(messages[0][col('Decoding Note')].startswith('the record is damaged after the text'))


    def test_a_zero_chat_id_is_not_given_a_type(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(0, server(1), fixture.ALICE, fixture.message(server(1), fixture.T0, sender=fixture.ALICE, text='X'))]
        messages = self._run('telegram_x_messages', self._account(rows=rows, dialogs=()))[1]
        col = MESSAGE_HEADERS.index
        self.assertEqual((messages[0][col('Chat Type')], messages[0][col('Chat Name')]), ('Invalid chat ID', ''))

    def test_a_relative_report_folder_still_opens_the_database(self):
        files = self._account()
        previous = os.getcwd()
        os.chdir(self.root)
        self.addCleanup(os.chdir, previous)
        context = SimpleNamespace(get_files_found=lambda: files, get_report_folder=lambda: 'relative_report',
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc', lambda _: None):
            rows = module.telegram_x_accounts.__wrapped__(context)[1]
        self.assertEqual(rows[0][5], 'read')

    def test_chats_log_records_whose_date_cannot_be_read(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.ALICE, server(1), fixture.ALICE, fixture.message(server(1), fixture.T0, sender=fixture.ALICE,
                                                                          text='Dated')),
                (fixture.ALICE, server(2), fixture.ALICE, None),
                (fixture.ALICE, server(3), fixture.ALICE, fixture.message(server(4), fixture.T0 + 9,
                                                                          sender=fixture.ALICE, text='Wrong id'))]
        _, chats, _, log = self._run('telegram_x_chats', self._account(rows=rows, dialogs=(fixture.ALICE,)))
        alice = [row for row in chats if row[4] == fixture.ALICE][0]
        self.assertEqual((alice[7], alice[1], alice[0]), (3, utc(fixture.T0), utc(fixture.T0)))
        self.assertIn('Telegram X: data/data/org.thunderdog.challegram/files/tdlib: 2 message record(s) have no '
                      'readable date; they are counted in Messages but First Message and Last Message leave them out',
                      log)


    def test_a_my_id_that_is_no_user_id_leaves_the_owner_unknown(self):
        for value in ('0', '-1', str(1 << 40)):
            with self.subTest(my_id=value):
                module._stores.clear()  # pylint: disable=protected-access
                files = self._account()
                fixture.build_binlog(files[0], b'K' * 32, my_id=value)
                _, rows, _, _ = self._run('telegram_x_accounts', files)
                self.assertEqual((rows[0][2], rows[0][5]), ('', 'read'))
                _, users, _, _ = self._run('telegram_x_users', files)
                self.assertEqual({row[-1] for row in users}, {''})

    def test_a_message_id_that_is_not_a_server_id_leaves_message_id_blank(self):
        rows = [(fixture.ALICE, 0, fixture.ALICE, fixture.message(0, fixture.T0, sender=fixture.ALICE, text='Zero')),
                (fixture.ALICE, -(1 << 20), fixture.ALICE,
                 fixture.message(-(1 << 20), fixture.T0 + 1, sender=fixture.ALICE, text='Negative')),
                (fixture.ALICE, 7 << 20, fixture.ALICE,
                 fixture.message(7 << 20, fixture.T0 + 2, sender=fixture.ALICE, text='Server'))]
        col = MESSAGE_HEADERS.index
        messages = self._run('telegram_x_messages', self._account(rows=rows))[1]
        self.assertEqual(sorted((row[col('Text')], row[col('Message ID')]) for row in messages),
                         [('Negative', ''), ('Server', 7), ('Zero', '')])

    def test_a_messages_schema_that_cannot_be_read_skips_only_that_account(self):
        files = self._account() + self._account(name='tdlib1', sqlite_key=b'L' * 32)

        def replace(records, query):
            if query.startswith('PRAGMA table_info(messages)'):
                raise sqlite3.DatabaseError('database disk image is malformed')
            return records

        self._replace_queries(files, 'tdlib', replace)
        _, messages, _, log = self._run('telegram_x_messages', files)
        self.assertEqual({row[MESSAGE_HEADERS.index('Account Folder')] for row in messages}, {'tdlib1'})
        self.assertTrue(any('tdlib: the messages table schema could not be read (DatabaseError)' in line
                            for line in log))

    def test_a_schema_that_cannot_be_read_skips_only_that_account(self):
        files = self._account() + self._account(name='tdlib1', sqlite_key=b'L' * 32)
        # get_sqlite_db_records returns [] (and logs why) when a query fails
        self._replace_queries(files, 'tdlib', lambda records, query: [] if 'sqlite_master' in query else records)
        for name, folder_column in (('telegram_x_messages', MESSAGE_HEADERS.index('Account Folder')),
                                    ('telegram_x_chats', 2)):
            _, rows, _, log = self._run(name, files)
            self.assertEqual({row[folder_column] for row in rows}, {'tdlib1'})
            self.assertTrue(any('tdlib: the database schema could not be read (OperationalError)' in line
                                for line in log))
        _, accounts, _, _ = self._run('telegram_x_accounts', files)
        self.assertEqual({row[0]: (row[6], row[7]) for row in accounts}['tdlib'], ('', ''))

    def test_a_real_message_id_is_read_like_an_integer(self):
        files = self._account() + self._account(name='tdlib1', sqlite_key=b'L' * 32)
        col = MESSAGE_HEADERS.index
        expected = sorted((row[col('Text')], row[col('Message ID')]) for row in self._run('telegram_x_messages', files)[1]
                          if row[col('Account Folder')] == 'tdlib')

        def replace(records, query):
            if 'ORDER BY dialog_id, message_id' not in query:
                return records
            return ((d, float(m) if isinstance(m, int) else m, s, b) for d, m, s, b in records)

        self._replace_queries(files, 'tdlib', replace)
        messages = self._run('telegram_x_messages', files)[1]
        self.assertEqual(sorted((row[col('Text')], row[col('Message ID')]) for row in messages
                                if row[col('Account Folder')] == 'tdlib'), expected)


    def test_a_database_with_a_page_that_fails_authentication_is_not_read(self):
        files = self._account()
        database = next(path for path in files if path.endswith('db.sqlite'))
        with open(database, 'r+b') as handle:  # flip one byte inside the last page's ciphertext
            handle.seek(-100, os.SEEK_END)
            value = handle.read(1)
            handle.seek(-100, os.SEEK_END)
            handle.write(bytes([value[0] ^ 0xFF]))
        _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertTrue(any('db.sqlite not read: 1 of' in line for line in log))
        self.assertRegex(rows[0][5], r'^not read: 1 of \d+ pages failed authentication$')
        self.assertEqual(self._run('telegram_x_messages', files)[1], [])
        self.assertEqual(self._run('telegram_x_users', files)[1], [])
        copies = self.root / 'report' / 'telegram_x_decrypted'
        self.assertEqual(list(copies.iterdir()) if copies.exists() else [], [])

    def test_a_common_table_that_fails_part_way_publishes_no_names(self):
        files = self._account()
        real_stream = module._stream  # pylint: disable=protected-access

        def stream(store, sql, what, failed):
            if 'FROM common' not in sql:
                yield from real_stream(store, sql, what, failed)
                return
            for index, row in enumerate(real_stream(store, sql, what, failed)):
                if index == 2:
                    module.logfunc(f"Telegram X: {store['relative']}: the {what} could not be read (DatabaseError)")
                    failed.append(True)
                    return
                yield row

        with mock.patch.object(module, '_stream', stream):
            _, users, _, log = self._run('telegram_x_users', files)
        self.assertEqual(users, [])
        self.assertIn('Telegram X: data/data/org.thunderdog.challegram/files/tdlib: user and chat names are blank', log)


    def test_a_wrong_key_leaves_no_decrypted_copy(self):
        files = self._account(sqlite_key=b'L' * 32)
        binlog = next(path for path in files if path.endswith('td.binlog'))
        fixture.build_binlog(binlog, b'K' * 32)  # the binlog names another key than the database's
        rows = self._run('telegram_x_accounts', files)[1]
        self.assertEqual(rows[0][5], 'not read: the sqlite_key in td.binlog does not authenticate it')
        copies = self.root / 'report' / 'telegram_x_decrypted'
        self.assertEqual(list(copies.iterdir()) if copies.exists() else [], [])

    def test_two_inputs_with_the_same_account_folder_get_separate_threads(self):
        files = self._account() + self._account(folder='second_extraction/data/data')
        col = MESSAGE_HEADERS.index
        messages = self._run('telegram_x_messages', files)[1]
        by_chat = collections.defaultdict(set)
        for row in messages:
            by_chat[row[col('Chat ID')]].add(row[col('Thread')])
        self.assertTrue(by_chat and all(len(found) == 2 for found in by_chat.values()))
        self.assertTrue(all(thread.startswith(('data/data/', 'second_extraction/'))
                            for found in by_chat.values() for thread in found))

    def test_one_account_keeps_the_short_thread_key(self):
        col = MESSAGE_HEADERS.index
        messages = self._run('telegram_x_messages', self._account())[1]
        self.assertTrue(all(row[col('Thread')].startswith('tdlib 0 ') for row in messages))


    def test_two_inputs_with_the_same_account_folder_are_told_apart_on_every_artifact(self):
        files = self._account() + self._account(folder='second_extraction/data/data')
        expected = {'data/data/org.thunderdog.challegram/files/tdlib',
                    'second_extraction/data/data/org.thunderdog.challegram/files/tdlib'}
        self.assertEqual({row[0] for row in self._run('telegram_x_accounts', files)[1]}, expected)
        self.assertEqual({row[2] for row in self._run('telegram_x_chats', files)[1]}, expected)
        self.assertEqual({row[0] for row in self._run('telegram_x_users', files)[1]}, expected)
        messages = self._run('telegram_x_messages', files)[1]
        self.assertEqual({row[MESSAGE_HEADERS.index('Account Folder')] for row in messages}, expected)

    def test_a_null_message_id_keeps_the_record_with_a_note(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.ALICE, None, fixture.ALICE, fixture.message(server(5), fixture.T0 + 50, sender=fixture.ALICE,
                                                                     text='No id column')),
                (fixture.ALICE, server(1), fixture.ALICE, fixture.message(server(1), fixture.T0, sender=fixture.ALICE,
                                                                          text='Checked'))]
        col = MESSAGE_HEADERS.index
        files = self._account(rows=rows, dialogs=(fixture.ALICE,))
        messages = {row[col('Text')]: row for row in self._run('telegram_x_messages', files)[1]}
        self.assertEqual(messages['No id column'][col('Message ID')], 5)
        self.assertEqual(messages['No id column'][col('Decoding Note')],
                         "the message_id column is empty, so the record's identifier could not be checked")
        self.assertEqual(messages['Checked'][col('Decoding Note')], '')
        alice = [row for row in self._run('telegram_x_chats', files)[1] if row[4] == fixture.ALICE][0]
        self.assertEqual((alice[7], alice[0], alice[1]), (2, utc(fixture.T0 + 50), utc(fixture.T0)))


    def test_the_decrypted_copy_is_read_only_through_get_sqlite_db_records(self):
        files = self._account()
        real = module.get_sqlite_db_records
        paths = set()

        def records(path, query):
            paths.add(path)
            return real(path, query)

        self.assertNotIn('sqlite3.connect(', inspect.getsource(module))
        with mock.patch.object(module, 'get_sqlite_db_records', records):
            for name in ('telegram_x_accounts', 'telegram_x_chats', 'telegram_x_messages', 'telegram_x_users'):
                self.assertTrue(self._run(name, files)[1])
        self.assertEqual(len(paths), 1)
        self.assertTrue(next(iter(paths)).startswith(str(self.root / 'report' / 'telegram_x_decrypted')))

    def test_a_decrypted_copy_that_does_not_open_is_not_read(self):
        files = self._account()
        with mock.patch.object(module, 'get_sqlite_db_records', lambda path, query: []):
            _, rows, _, log = self._run('telegram_x_accounts', files)
        self.assertEqual(rows[0][5], 'not read: the decrypted database does not open')
        self.assertTrue(any('the decrypted database could not be read' in line for line in log))


    def test_a_binlog_without_a_sqlite_key_still_says_so(self):
        files = self._account()
        fixture.build_binlog(files[0], b'short')  # a value that is no 32-byte key
        _, rows, _, _ = self._run('telegram_x_accounts', files)
        self.assertEqual(rows[0][5], 'not read: td.binlog holds no sqlite_key')

    def test_a_copy_being_written_when_decryption_fails_is_removed(self):
        files = self._account()
        real = module.decrypt_sqlcipher_db

        def failing(path, key, output, **kwargs):
            real(path, key, output, **kwargs)
            raise OSError('disk full')

        with mock.patch.object(module, 'decrypt_sqlcipher_db', failing):
            _, rows, _, _ = self._run('telegram_x_accounts', files)
        self.assertEqual(rows[0][5], 'not read: decryption failed (OSError)')
        copies = self.root / 'report' / 'telegram_x_decrypted'
        self.assertEqual(list(copies.iterdir()) if copies.exists() else [], [])

    def test_a_signed_forward_from_a_channel_keeps_the_signature(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.ALICE, server(1), fixture.ALICE,
                 fixture.message(server(1), fixture.T0, sender=fixture.ALICE, text='Signed',
                                 forward=('signed chat', (fixture.CHANNEL_DIALOG, 'An Author'))))]
        col = MESSAGE_HEADERS.index
        message = self._run('telegram_x_messages', self._account(rows=rows))[1][0]
        self.assertEqual(message[col('Forwarded From')], 'Example Channel (signed: An Author)')


    def test_a_signed_channel_post_keeps_its_author_signature(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.CHANNEL_DIALOG, server(1), None,
                 fixture.message(server(1), fixture.T0, sender_dialog=fixture.CHANNEL_DIALOG, text='Post',
                                 signature='An Author')),
                (fixture.CHANNEL_DIALOG, server(2), None,
                 fixture.message(server(2), fixture.T0 + 1, sender_dialog=fixture.CHANNEL_DIALOG, text='Unsigned'))]
        col = MESSAGE_HEADERS.index
        messages = {row[col('Text')]: row for row in self._run('telegram_x_messages', self._account(rows=rows))[1]}
        self.assertEqual((messages['Post'][col('Author Signature')], messages['Post'][col('Forwarded From')]),
                         ('An Author', ''))
        self.assertEqual(messages['Unsigned'][col('Author Signature')], '')

    def test_an_empty_or_undecodable_record_is_listed_with_its_column_values(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.ALICE, server(1), fixture.ALICE, None),
                (fixture.ALICE, server(2), fixture.ALICE, b'\x01\x00'),
                (fixture.ALICE, server(3), fixture.ALICE, fixture.message(server(3), fixture.T0, sender=fixture.ALICE,
                                                                          text='Readable'))]
        col = MESSAGE_HEADERS.index
        _, messages, _, log = self._run('telegram_x_messages', self._account(rows=rows, dialogs=(fixture.ALICE,)))
        by_id = {row[col('Message ID')]: row for row in messages}
        self.assertEqual(sorted(by_id), [1, 2, 3])
        for number, reason in ((1, 'the data column holds no message record'),
                               (2, 'the message record could not be decoded (')):
            row = by_id[number]
            self.assertTrue(row[col('Decoding Note')].startswith(reason))
            self.assertTrue(row[col('Decoding Note')].endswith('only the column values are listed'))
            self.assertEqual((row[col('Date')], row[col('Text')], row[col('Direction')], row[col('Sender ID')],
                              row[col('Chat ID')]), ('', '', '', fixture.ALICE, fixture.ALICE))
            self.assertEqual(row[col('Sender Name')], 'Alice Example')
        self.assertEqual(by_id[3][col('Text')], 'Readable')
        self.assertIn('Telegram X: 2 message record(s) are empty or could not be decoded; they are listed with their '
                      'column values only', log)

    def test_text_with_bytes_that_are_not_utf8_says_so(self):
        server = fixture._server  # pylint: disable=protected-access
        rows = [(fixture.ALICE, server(1), fixture.ALICE,
                 fixture.message(server(1), fixture.T0, sender=fixture.ALICE, text=b'bad \xff byte')),
                (fixture.ALICE, server(2), fixture.ALICE,
                 fixture.message(server(2), fixture.T0 + 1, sender=fixture.ALICE, text='literal \ufffd mark'))]
        col = MESSAGE_HEADERS.index
        messages = {row[col('Message ID')]: row for row in self._run('telegram_x_messages', self._account(rows=rows))[1]}
        self.assertEqual(messages[1][col('Text')], 'bad \ufffd byte')
        self.assertEqual(messages[1][col('Decoding Note')],
                         'the text holds bytes that are not valid UTF-8; each is shown as U+FFFD')
        self.assertEqual((messages[2][col('Text')], messages[2][col('Decoding Note')]), ('literal \ufffd mark', ''))



if __name__ == '__main__':
    unittest.main()
