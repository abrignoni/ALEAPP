"""Every fairemail database is read, and files are matched within one app folder."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from admin.test.scripts.test_facebook_app import Context, build
from scripts.artifacts import FairEmail

SCHEMA = '''
CREATE TABLE account(id INTEGER, name, host, port, user, password, created, last_connected);
CREATE TABLE identity(account, name, email, display, signature);
CREATE TABLE contact(id, account, name, email, times_contacted, first_contacted, last_contacted);
CREATE TABLE folder(id, name);
CREATE TABLE message(id INTEGER, account, folder, "from", "to", cc, bcc, return_path, subject, sent, received,
                     stored, seen, attachments, infrastructure, preview);
CREATE TABLE attachment(id INTEGER, message);
INSERT INTO account VALUES(1,'acct','host',993,'{user}','pw',1700000000000,0);
INSERT INTO identity VALUES(1,'me','me@example.com',NULL,NULL);
INSERT INTO contact VALUES(1,1,'c','c@example.com',2,1700000000000,1700000000000);
INSERT INTO folder VALUES(1,'INBOX');
INSERT INTO message VALUES(5,1,1,'[{{"address":"a@example.com"}}]',NULL,NULL,NULL,NULL,'{user}',
                           1700000000000,1700000000000,1700000000000,0,1,NULL,'p');
INSERT INTO attachment VALUES(7,5);
'''


class TestFairEmailDatabases(unittest.TestCase):
    def test_users_files_and_damage(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = []
            for storage, user in (('data/data', 'owner'), ('data/user/10', 'second')):
                app = root/storage/'eu.faircode.email'
                files.append(build(app/'databases/fairemail', SCHEMA.format(user=user)))
                for name in ('attachments/7.name.txt', 'messages/5'):
                    path = app/'files'/name
                    path.parent.mkdir(parents=True)
                    path.write_text(user, encoding='utf-8')
                    files.append(path)
            damaged = root/'data/user/11/eu.faircode.email/databases/fairemail'
            damaged.parent.mkdir(parents=True)
            damaged.write_bytes(b'not a database' * 500)
            files.insert(0, damaged)
            # a changed copy in another storage view, with the same message file
            view = root/'data/user/0/eu.faircode.email'
            files.append(build(view/'databases/fairemail', SCHEMA.format(user='owner') + 'CREATE TABLE changed(y);'))
            (view/'files/messages').mkdir(parents=True)
            (view/'files/messages/5').write_text('owner', encoding='utf-8')
            files.append(view/'files/messages/5')
            # a changed rollback copy whose rows repeat the live ones
            files.append(build(root/'data/misc_ce/0/rollback/7/eu.faircode.email/databases/fairemail',
                               SCHEMA.format(user='owner') + 'CREATE TABLE changed(x);'))
            context = Context(root, files)
            with patch.object(FairEmail, 'check_in_media', side_effect=lambda path, _name: path), \
                    patch.object(FairEmail, 'logfunc'):
                for name in ('get_fair_mail_accounts', 'get_fair_mail_contacts', 'get_fair_mail_messages'):
                    headers, rows, source = getattr(FairEmail, name).__wrapped__(context)
                    self.assertEqual([row[-1] for row in rows], ['0', '10'], name)
                    self.assertEqual(len(source.split('\n')), 5)
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            for row, storage in zip(rows, ('data/data', 'data/user/10')):
                for column in ('Content', 'Attachments'):
                    self.assertIn(f'/{storage}/', row[names.index(column)])

    def test_a_copy_takes_its_own_files_first(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            files = []
            for storage, user in (('data/data', 'live'), ('data/user/0', 'view'),
                                  ('data/misc_ce/0/rollback/7', 'snapshot')):
                app = root/storage/'eu.faircode.email'
                files.append(build(app/'databases/fairemail', SCHEMA.format(user=user)))
                for name in ('attachments/7.name.txt', 'messages/5'):
                    path = app/'files'/name
                    path.parent.mkdir(parents=True)
                    if (user, name) != ('snapshot', 'messages/5'):
                        path.write_text(user, encoding='utf-8')
                        files.append(path)
            with patch.object(FairEmail, 'check_in_media', side_effect=lambda path, _name: path):
                headers, rows, _source = FairEmail.get_fair_mail_messages.__wrapped__(Context(root, files))
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            found = {row[names.index('Mail Account')]: [Path(row[names.index(column)]).read_text(encoding='utf-8')
                                                        for column in ('Content', 'Attachments')] for row in rows}
            # the snapshot has no message file of its own, so the live one is shown
            self.assertEqual(found, {'live': ['live', 'live'], 'view': ['view', 'view'],
                                     'snapshot': ['live', 'snapshot']})


if __name__ == '__main__':
    unittest.main()
