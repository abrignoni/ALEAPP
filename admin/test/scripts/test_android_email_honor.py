"""androidEmail reads EmailProvider.db of the AOSP Email app and of HONOR Email (com.hihonor.email).

The tables carry the AOSP provider columns the module reads, with invented values. The cases are the path
patterns of the three artifacts (with a decoy package), the App column on the rows of each package (the folder right above databases, so a nested copy is
named by its own package), an Attachment table without fileName (logged, the messages kept), Mailbox and
Account rows without _id (not given to a message whose keys are NULL), a packed
address list shown as names and addresses while an unpacked one stays as stored, and RecipientAddressProvider.db
(rows, a second Android user, a store without the table logged by error type and left out of the source paths).
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import androidEmail as module

PROVIDER = '''
CREATE TABLE Account (_id INTEGER PRIMARY KEY, displayName TEXT, emailAddress TEXT, senderName TEXT,
    syncInterval INTEGER, hostAuthKeyRecv INTEGER, hostAuthKeySend INTEGER);
CREATE TABLE HostAuth (_id INTEGER PRIMARY KEY, protocol TEXT, address TEXT, port INTEGER, login TEXT,
    password TEXT);
CREATE TABLE Mailbox (_id INTEGER PRIMARY KEY, displayName TEXT, type INTEGER);
CREATE TABLE Message (_id INTEGER PRIMARY KEY, timeStamp INTEGER, mailboxKey INTEGER, accountKey INTEGER,
    fromList TEXT, toList TEXT, ccList TEXT, bccList TEXT, replyToList TEXT, subject TEXT, flagRead INTEGER,
    flagFavorite INTEGER, flagLoaded INTEGER, messageId TEXT, syncServerId TEXT);
CREATE TABLE Attachment (_id INTEGER PRIMARY KEY, messageKey INTEGER, fileName TEXT);
INSERT INTO HostAuth VALUES (1, 'imap', 'imap.example.org', 993, 'user@example.org', 'secret');
INSERT INTO HostAuth VALUES (2, 'smtp', 'smtp.example.org', 465, 'user@example.org', '');
INSERT INTO Account VALUES (1, 'Work', 'user@example.org', 'Example User', 15, 1, 2);
INSERT INTO Mailbox VALUES (1, 'Inbox', 0);
'''


class AndroidEmailHonorTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _path(self, prefix, package, name):
        path = self.root / prefix / package / 'databases' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _provider(self, package, from_list, subject, prefix='data/data', script=PROVIDER):
        path = self._path(prefix, package, 'EmailProvider.db')
        db = sqlite3.connect(path)
        db.executescript(script)
        db.execute("INSERT INTO Message VALUES (1, 1700000000000, 1, 1, ?, 'user@example.org', NULL, NULL, NULL, "
                   "?, 1, 0, 1, '<m1@example.org>', '1')", (from_list, subject))
        db.commit()
        db.close()
        return str(path)

    def _recipients(self, prefix, rows, table=True):
        path = self._path(prefix, 'com.hihonor.email', 'RecipientAddressProvider.db')
        db = sqlite3.connect(path)
        if table:
            db.execute('CREATE TABLE RecipientAddress (_id INTEGER PRIMARY KEY, lastUseTimestamp INTEGER, '
                       'name TEXT, address TEXT, count INTEGER, accountKey INTEGER, office TEXT)')
            db.executemany('INSERT INTO RecipientAddress VALUES (?, ?, ?, ?, ?, ?, ?)', rows)
        else:
            db.execute('CREATE TABLE other (x)')
        db.commit()
        db.close()
        return str(path)

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return function.__wrapped__(context)

    def test_the_patterns_take_both_packages(self):
        for name, store in (('androidEmailMessages', 'EmailProvider.db'), ('androidEmailAccounts', 'EmailProvider.db'),
                            ('androidEmailRecipients', 'RecipientAddressProvider.db')):
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch(f'x/data/data/com.hihonor.email/databases/{store}', p)
                                for p in patterns), name)
            if name != 'androidEmailRecipients':  # the stock app's store stays found
                self.assertTrue(any(fnmatch.fnmatch(f'x/data/data/com.android.email/databases/{store}', p)
                                    for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch(f'x/data/data/com.hihonor.email.decoy/databases/{store}', p)
                                 for p in patterns), name)

    def test_only_stock_email_uses_aosp_load_state_names(self):
        paths = [self._provider('com.android.email', 'a@example.org', 'stock'),
                 self._provider('com.hihonor.email', 'b@example.org', 'vendor')]
        headers, rows, _ = self._run(module.androidEmailMessages, paths)
        states = {row[headers.index('App')]: row[headers.index('Load State')] for row in rows}
        self.assertEqual(states, {'com.android.email': 'COMPLETE (1)', 'com.hihonor.email': '1'})

    def test_notes_scope_the_aosp_observations(self):
        for key in ('androidEmailMessages', 'androidEmailAccounts'):
            notes = module.__artifacts_v2__[key]['notes']
            self.assertIn('com.hihonor.email', notes)
            self.assertNotIn('Tested only with the known data', notes)
        self.assertIn('HONOR Email shows the stored flagLoaded value',
                      module.__artifacts_v2__['androidEmailMessages']['notes'])

    def test_each_row_names_its_app_and_packed_addresses_are_unpacked(self):
        paths = [self._provider('com.android.email', 'Sender <sender@example.org>', 'aosp'),
                 self._provider('com.hihonor.email', 'a@example.org\x02Name A\x01b@example.org', 'honor')]
        headers, rows, _ = self._run(module.androidEmailMessages, paths)
        app, sender, subject = headers.index('App'), headers.index('From'), headers.index('Subject')
        self.assertEqual(sorted((row[app], row[sender], row[subject]) for row in rows),
                         [('com.android.email', 'Sender <sender@example.org>', 'aosp'),
                          ('com.hihonor.email', 'Name A <a@example.org>; b@example.org', 'honor')])
        headers, rows, _ = self._run(module.androidEmailAccounts, paths)
        self.assertEqual(sorted((row[headers.index('App')], row[headers.index('Host Record')]) for row in rows),
                         [('com.android.email', 'Receive'), ('com.android.email', 'Send'),
                          ('com.hihonor.email', 'Receive'), ('com.hihonor.email', 'Send')])

    def test_a_nested_store_is_named_by_its_own_package_and_an_odd_attachment_table_keeps_the_messages(self):
        path = self._provider('com.android.email', 'a@example.org', 'kept', 'export/com.hihonor.email/data/data',
                              PROVIDER.replace('fileName TEXT', 'name TEXT'))
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, _ = self._run(module.androidEmailMessages, [path])
        self.assertEqual([(row[headers.index('App')], row[headers.index('Subject')]) for row in rows],
                         [('com.android.email', 'kept')])
        self.assertEqual(sum('Attachment in' in str(call) and 'OperationalError' in str(call)
                             for call in log.call_args_list), 1)

    def test_honor_shows_the_stored_mailbox_number_and_an_account_without_address_keeps_the_messages(self):
        script = PROVIDER.replace('emailAddress TEXT,', '').replace("'Work', 'user@example.org',", "'Work',")
        honor = self._provider('com.hihonor.email', 'a@example.org', 'honor', script=script)
        aosp = self._provider('com.android.email', 'a@example.org', 'aosp')
        headers, rows, _ = self._run(module.androidEmailMessages, [honor, aosp])
        got = {row[headers.index('App')]: (row[headers.index('Mailbox Type')], row[headers.index('Account')])
               for row in rows}
        self.assertEqual(got, {'com.hihonor.email': ('0', ''), 'com.android.email': ('INBOX (0)', 'user@example.org')})

    def test_a_mailbox_table_without_name_or_type_keeps_the_messages(self):
        script = PROVIDER.replace('CREATE TABLE Mailbox (_id INTEGER PRIMARY KEY, displayName TEXT, type INTEGER);',
                                  'CREATE TABLE Mailbox (_id INTEGER PRIMARY KEY);').replace(
            "INSERT INTO Mailbox VALUES (1, 'Inbox', 0);", 'INSERT INTO Mailbox VALUES (1);')
        path = self._provider('com.hihonor.email', 'a@example.org', 'kept', script=script)
        headers, rows, _ = self._run(module.androidEmailMessages, [path])
        self.assertEqual([(row[headers.index('Subject')], row[headers.index('Mailbox')],
                           row[headers.index('Mailbox Type')]) for row in rows], [('kept', '', '')])

    def test_mailbox_and_account_rows_without_id_are_not_given_to_a_message_without_keys(self):
        script = PROVIDER.replace('CREATE TABLE Mailbox (_id INTEGER PRIMARY KEY,', 'CREATE TABLE Mailbox (').replace(
            "INSERT INTO Mailbox VALUES (1, 'Inbox', 0);", "INSERT INTO Mailbox VALUES ('Inbox', 0);").replace(
            'CREATE TABLE Account (_id INTEGER PRIMARY KEY,', 'CREATE TABLE Account (').replace(
            "INSERT INTO Account VALUES (1, ", 'INSERT INTO Account VALUES (')
        path = self._provider('com.android.email', 'a@example.org', 'kept', script=script)
        db = sqlite3.connect(path)
        db.execute('UPDATE Message SET mailboxKey = NULL, accountKey = NULL')
        db.commit()
        db.close()
        headers, rows, _ = self._run(module.androidEmailMessages, [path])
        self.assertEqual([(row[headers.index('Subject')], row[headers.index('Mailbox')],
                           row[headers.index('Mailbox Type')], row[headers.index('Account')]) for row in rows],
                         [('kept', '', '', '')])

    def test_an_address_column_holding_a_blob_keeps_the_message(self):
        path = self._provider('com.hihonor.email', b'\x01\x02blob', 'kept')
        headers, rows, _ = self._run(module.androidEmailMessages, [path])
        self.assertEqual([(row[headers.index('Subject')], row[headers.index('From')]) for row in rows],
                         [('kept', b'\x01\x02blob')])

    def test_recipient_addresses_per_user(self):
        owner = self._recipients('data/data', [(1, 1700000000000, 'A', 'a@example.org', 3, None, None),
                                               (2, 1700000100000, None, 'b@example.org', 1, None, None)])
        second = self._recipients('data/user/10', [(1, 1700000200000, 'C', 'c@example.org', 2, None, None)])
        headers, rows, source = self._run(module.androidEmailRecipients, [owner, second])
        self.assertEqual(headers[:2], (('Last Used (UTC)', 'datetime'), 'Android User'))
        self.assertEqual([(str(row[1]), row[2], row[3], row[4], row[5]) for row in rows],
                         [('10', 'C', 'c@example.org', 2, ''), ('0', '', 'b@example.org', 1, ''),
                          ('0', 'A', 'a@example.org', 3, '')])
        self.assertEqual(source, f'{owner}\n{second}')

    def test_a_store_without_recipient_address_is_logged_and_left_out(self):
        bad = self._recipients('data/user/11', [], table=False)
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run(module.androidEmailRecipients, [bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertEqual(sum('OperationalError' in str(call) for call in log.call_args_list), 1)


if __name__ == '__main__':
    unittest.main()
