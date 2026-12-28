"""Viber: every Android user's databases are read, and their threads are kept apart."""
import hashlib
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import Viber  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position

SENT = 1767225600000


class ViberEveryAndroidUserTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(Context.clear)
        self.root = pathlib.Path(folder.name) / 'data'
        Context.set_data_folder(str(self.root))
        self.files = []
        self._build('Dump/data/data', '0', '0042')
        self._build('Dump/data/user/95', '95', '1234')
        self._copy('Dump/data/user/0')

    def _copy(self, place):
        target = self.root / place / 'com.viber.voip/databases'
        shutil.copytree(self.root / 'Dump/data/data/com.viber.voip/databases', target)
        self.files += [str(path) for path in sorted(target.iterdir())]
        return target

    def _build(self, place, name, pin):
        folder = self.root / place / 'com.viber.voip/databases'
        folder.mkdir(parents=True)
        stored = hashlib.sha256((pin + 'Shawl9_Valid_Yeastv').encode()).hexdigest()
        for store, script in (
                ('viber_data', f'''
                    CREATE TABLE calls (date, canonized_number, type, duration, viber_call_type);
                    INSERT INTO calls VALUES ({SENT}, 'call {name}', 1, 30, 1);
                    CREATE TABLE phonebookcontact (_id, display_name);
                    CREATE TABLE phonebookdata (contact_id, data1, data2, data3);
                    INSERT INTO phonebookcontact VALUES (1, 'contact {name}');
                    INSERT INTO phonebookdata VALUES (1, NULL, 'number {name}', NULL);'''),
                ('viber_messages', f'''
                    CREATE TABLE messages (_id, msg_date, participant_id, conversation_id, body,
                                           send_type, unread, extra_uri);
                    CREATE TABLE participants (_id, conversation_id, participant_info_id);
                    CREATE TABLE participants_info (_id, number);
                    INSERT INTO messages VALUES (1, {SENT}, 1, 7, 'text {name}', 0, 0, NULL);
                    INSERT INTO participants VALUES (1, 7, 1);
                    INSERT INTO participants_info VALUES (1, 'sender {name}');'''),
                ('viber_prefs', f'''
                    CREATE TABLE kvdata (key, value);
                    INSERT INTO kvdata VALUES ('key_hidden_chats_pin', '{stored}');'''),
                ('viberpay_data', 'CREATE TABLE other (a);')):
            con = sqlite3.connect(folder / store)
            con.executescript(script)
            con.close()
            self.files.append(str(folder / store))

    def _run(self, reader, files=None):
        Context.set_files_found(files or self.files)
        headers, rows, source = reader.__wrapped__(Context)
        self.assertTrue(all(len(row) == len(headers) for row in rows))
        return headers, rows, source

    def test_each_user_gives_its_own_rows(self):
        for reader, at, value in ((Viber.get_Viber, 1, 'call'), (Viber.get_Viber_contacts, 0, 'contact'),
                                  (Viber.get_Viber_messages, 3, 'text')):
            headers, rows, source = self._run(reader)
            self.assertEqual(headers[-1], 'Android User')
            self.assertEqual([(row[at], row[-1]) for row in rows],
                             [(f'{value} 0', '0'), (f'{value} 95', '95')])
            self.assertEqual(len(source.split('\n')), 2)

    def test_threads_of_two_users_with_one_number_are_kept_apart(self):
        headers, rows, _ = self._run(Viber.get_Viber_messages)
        key, thread = headers.index('Conversation Key'), headers.index('Thread ID')
        self.assertEqual([(row[thread], row[key]) for row in rows], [(7, '0:7'), (7, '95:7')])

    def test_each_users_pin(self):
        rows = self._run(Viber.get_Viber_additional)[1]
        self.assertEqual([row[1:] for row in rows], [('0042', '0'), ('1234', '95')])

    def test_one_unreadable_store_does_not_cost_the_other(self):
        con = sqlite3.connect(self.root / 'Dump/data/data/com.viber.voip/databases/viber_data')
        con.execute('DROP TABLE calls')
        con.close()
        with mock.patch.object(Viber, 'logfunc') as log:
            rows = self._run(Viber.get_Viber)[1]
        self.assertEqual([row[1] for row in rows], ['call 95'])
        self.assertIn('no such table: calls', log.call_args[0][0])

    def test_a_copy_from_before_an_app_update(self):
        for user, expected in (('0', ['0', '95']), ('10', ['0', '95', '10'])):
            folder = self._copy(f'Dump/data/misc_ce/{user}/rollback/{user}')
            con = sqlite3.connect(folder / 'viber_data')
            con.execute("UPDATE calls SET duration = 31")
            con.commit()
            con.close()
            self.assertEqual([row[-1] for row in self._run(Viber.get_Viber)[1]], expected)

    def test_no_database_gives_no_rows(self):
        self.assertEqual(self._run(Viber.get_Viber, [str(self.root / 'viberpay_data')])[1:], ([], ''))


if __name__ == '__main__':
    unittest.main()
