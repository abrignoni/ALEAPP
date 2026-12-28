"""WhatsApp: every Android user's databases are read, and media is linked within one user.

A second Android user (Samsung's Dual Messenger, a work profile, a Secure Folder) holds its own
msgstore.db and wa.db. The readers took the first match, so the other accounts gave no rows.
"""
import os
import pathlib
import shutil
import sqlite3
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from admin.test.scripts import test_whatsapp_lid_contacts as lid_fixture  # pylint: disable=wrong-import-position
from scripts.artifacts import WhatsApp, whatsAppBusiness, whatsAppExtended  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position

NAME = 'WhatsApp Images/same.jpg'
STORES = ('Dump/data/data', 'Dump/data/user/0', 'Dump/data/user/95')


class EveryAndroidUserTests(unittest.TestCase):
    def setUp(self):
        fixture = lid_fixture.WhatsAppLidContactsTest()
        fixture.setUp()
        self.addCleanup(fixture.tearDown)
        fixture._build()  # pylint: disable=protected-access  # Reuse the tested modern-schema fixture.
        self.root = pathlib.Path(fixture.data_folder)
        con = sqlite3.connect(fixture.msgstore)
        con.execute('INSERT INTO message_media(message_row_id, file_path, file_size) VALUES (3, ?, 1)',
                    (f'Media/{NAME}',))
        con.commit()
        con.close()
        source = pathlib.Path(fixture.msgstore).parent
        self.files = []
        for folder in STORES:
            target = self.root / folder / 'com.whatsapp/databases'
            if target != source:
                shutil.copytree(source, target)
            self.files += [str(target / 'msgstore.db'), str(target / 'wa.db')]
        second = self.root / STORES[2] / 'com.whatsapp/databases'
        con = sqlite3.connect(second / 'msgstore.db')
        con.execute("UPDATE message SET text_data = 'second ' || text_data")
        con.commit()
        con.close()
        con = sqlite3.connect(second / 'wa.db')
        con.execute("UPDATE wa_contacts SET wa_name = 'Second ' || wa_name")
        con.commit()
        con.close()

    def _media_file(self, user):
        path = self.root / f'Dump/data/media/{user}/Android/media/com.whatsapp/WhatsApp/Media' / NAME
        path.parent.mkdir(parents=True)
        path.write_bytes(user.encode())
        self.files.append(str(path))
        return str(path)

    def _run(self, reader, files=None):
        Context.set_files_found(files or self.files)
        with mock.patch.object(WhatsApp, '_media', side_effect=lambda path: path or ''):
            return reader.__wrapped__(Context)

    def test_each_user_gives_its_own_rows_with_its_own_contact_names(self):
        headers, rows, source = self._run(WhatsApp.get_whatsapp_one_to_one_messages)
        name, text, user = (headers.index(x) for x in
                            ('Other Participant WA User Name', 'Message', 'Android User'))
        self.assertEqual([row[user] for row in rows], ['0'] * 4 + ['95'] * 4)
        for row in rows:
            self.assertEqual(row[text].startswith('second '), row[user] == '95')
            if '@' not in row[name]:
                self.assertEqual(row[name].startswith('Second '), row[user] == '95')
        key, chat = headers.index('Conversation Key'), headers.index('Other Participant JID')
        self.assertEqual([row[key] for row in rows], [f'{row[user]}:{row[chat]}' for row in rows])
        self.assertEqual(len(source.split('\n')), 2)

    def test_one_user_alone_gives_half_the_rows(self):
        for reader in (WhatsApp.get_whatsapp_call_logs, WhatsApp.get_whatsapp_one_to_one_messages,
                       WhatsApp.get_whatsapp_group_messages,
                       whatsAppBusiness.get_whatsapp_business_call_logs,
                       whatsAppBusiness.get_whatsapp_business_group_messages):
            both = self._run(reader)[1]
            one = self._run(reader, self.files[:2])[1]
            self.assertTrue(one)
            self.assertEqual(len(both), 2 * len(one))

    def test_a_file_of_the_same_name_is_linked_within_its_own_user(self):
        paths = {user: self._media_file(user) for user in ('95', '0')}
        headers, rows, _ = self._run(WhatsApp.get_whatsapp_one_to_one_messages)
        media = [x[0] if isinstance(x, tuple) else x for x in headers].index('Media')
        self.assertEqual({row[-1]: row[media] for row in rows if row[media]}, paths)

    def test_a_file_only_the_other_user_holds_is_not_linked(self):
        path = self._media_file('0')
        headers, rows, _ = self._run(WhatsApp.get_whatsapp_one_to_one_messages)
        media = [x[0] if isinstance(x, tuple) else x for x in headers].index('Media')
        self.assertEqual([(row[-1], row[media]) for row in rows if row[media]], [('0', path)])

    def test_one_unreadable_database_does_not_cost_the_other_user(self):
        for spoil in (lambda path: path.write_bytes(b'SQLite format 3\x00' + b'\xff' * 4096),
                      lambda path: path.unlink()):
            spoil(self.root / STORES[2] / 'com.whatsapp/databases/msgstore.db')
            for reader, users in ((WhatsApp.get_whatsapp_call_logs, {'0'}),
                                  (WhatsApp.get_whatsapp_one_to_one_messages, {'0'}),
                                  (whatsAppExtended.get_whatsapp_system_events, set())):
                with mock.patch.object(WhatsApp, 'logfunc') as log:
                    headers, rows, _ = self._run(reader)
                self.assertEqual({row[-1] for row in rows}, users)
                self.assertEqual(headers[-1], 'Android User')
                self.assertTrue(any('user/95' in call[0][0] for call in log.call_args_list))

    def test_contacts_held_only_under_the_other_path_of_one_user_are_used(self):
        beside = self._run(WhatsApp.get_whatsapp_one_to_one_messages, self.files[:2])
        apart = self._run(WhatsApp.get_whatsapp_one_to_one_messages, [self.files[2], self.files[1]])
        self.assertEqual(apart[1], beside[1])
        self.assertIn('Alice', {row[4] for row in apart[1]})

    def _snapshot(self, user):
        folder = self.root / f'Dump/data/misc_ce/{user}/rollback/1/com.whatsapp/databases'
        shutil.copytree(self.root / STORES[0] / 'com.whatsapp/databases', folder)
        con = sqlite3.connect(folder / 'msgstore.db')
        con.execute('DELETE FROM call_log WHERE _id > 1')
        con.commit()
        con.close()
        return [str(folder / 'msgstore.db'), str(folder / 'wa.db')]

    def test_a_copy_from_before_an_app_update_is_left_out_and_logged(self):
        files = self.files + self._snapshot('0')
        with mock.patch.object(WhatsApp, 'logfunc') as log:
            rows = self._run(WhatsApp.get_whatsapp_call_logs, files)[1]
        self.assertEqual([row[-1] for row in rows], ['0'] * 3 + ['95'] * 3)
        self.assertTrue(any('was not read' in call[0][0] for call in log.call_args_list))

    def test_a_copy_from_before_an_app_update_is_read_when_its_user_has_no_live_database(self):
        rows = self._run(WhatsApp.get_whatsapp_call_logs, self.files + self._snapshot('10'))[1]
        self.assertEqual([row[-1] for row in rows], ['0'] * 3 + ['95'] * 3 + ['10'])

    def test_no_database_gives_no_rows(self):
        for reader in (WhatsApp.get_whatsapp_contacts, whatsAppExtended.get_whatsapp_reactions):
            headers, rows, source = self._run(reader, [os.path.join(str(self.root), 'other.db')])
            self.assertEqual((headers[-1], rows, source), ('Android User', [], ''))


if __name__ == '__main__':
    unittest.main()
