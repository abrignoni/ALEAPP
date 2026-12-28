"""SMS Backup and Restore Messages gets a conversation view, with date_sent beside Timestamp.

The backup file has the element and attribute layout the app writes; every value is invented."""
import datetime
import pathlib
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import smsBackupRestore as module

UTC = datetime.timezone.utc
XML = """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<smses count="3" backup_set="set-1" backup_date="1700000300000" type="full">
  <sms protocol="0" address="+15550000001" date="1700000000123" type="1" body="hello" read="1"
       date_sent="1700000000000" readable_date="Nov 14, 2023 5:13:20 PM" contact_name="(Unknown)" />
  <sms protocol="0" address="+15550000001" date="1700000100000" type="2" body="reply" read="1"
       date_sent="0" readable_date="Nov 14, 2023 5:15:00 PM" contact_name="(Unknown)" />
  <sms protocol="0" address="+15550000002" date="1700000200000" type="5" body="failed" read="0"
       readable_date="Nov 14, 2023 5:16:40 PM" />
</smses>
"""


class SmsBackupRestoreTests(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        root = pathlib.Path(self.tmp.name)
        self.relative = 'data/data/com.riteshsahu.SMSBackupRestore/files/sms-20231114.xml'
        path = root / self.relative
        path.parent.mkdir(parents=True)
        path.write_text(XML, encoding='utf-8')
        self.path = str(path).replace('\\', '/')
        self.context = SimpleNamespace(get_files_found=lambda: [self.path],
                                       get_relative_path=lambda p: pathlib.Path(p).relative_to(root).as_posix())

    def tearDown(self):
        self.tmp.cleanup()

    def test_conversation_view_names_columns_the_artifact_emits(self):
        view = module.__artifacts_v2__['smsbackuprestore_messages']['data_views']['conversation']
        headers, _, _ = module.smsbackuprestore_messages.__wrapped__(self.context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(names, ['Timestamp', 'date_sent', 'From Local User', 'Number', 'Message', 'Direction',
                                 'Contact Name (as stored)', 'Readable Date (as stored)', 'Read (as stored)',
                                 'Backup File', 'Android User'])
        for role in ('conversationDiscriminatorColumn', 'textColumn', 'directionColumn', 'timeColumn',
                     'senderColumn'):
            self.assertIn(view[role], names)
        self.assertEqual(view['directionSentValue'], 'Yes')

    def test_rows_keep_every_public_value_under_its_header(self):
        _, rows, source = module.smsbackuprestore_messages.__wrapped__(self.context)
        self.assertEqual(rows, [
            (datetime.datetime(2023, 11, 14, 22, 16, 40, tzinfo=UTC), '', 'Yes', '+15550000002', 'failed',
             'Failed', '', 'Nov 14, 2023 5:16:40 PM', '0', 'sms-20231114.xml', '0'),
            (datetime.datetime(2023, 11, 14, 22, 15, tzinfo=UTC), '', 'Yes', '+15550000001', 'reply',
             'Sent', '(Unknown)', 'Nov 14, 2023 5:15:00 PM', '1', 'sms-20231114.xml', '0'),
            (datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC), datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC),
             'No', '+15550000001', 'hello', 'Received', '(Unknown)', 'Nov 14, 2023 5:13:20 PM', '1', 'sms-20231114.xml', '0'),
        ])
        self.assertEqual(source, self.path)

    def test_messages_that_were_not_sent_are_the_local_users(self):
        root = pathlib.Path(self.path)
        expected = [('1', 'No', 'Received'), ('2', 'Yes', 'Sent'), ('3', 'Yes', 'Draft'), ('4', 'Yes', 'Outbox'),
                    ('5', 'Yes', 'Failed'), ('6', 'Yes', 'Queued'), ('9', '', '9 (as stored)'), ('', '', '')]
        root.write_text('<smses>' + ''.join(f'<sms address="+15550000001" date="1700000000000" type="{kind}" />'
                                            for kind, _, _ in expected) + '</smses>', encoding='utf-8')
        _, rows, _ = module.smsbackuprestore_messages.__wrapped__(self.context)
        self.assertEqual([(row[2], row[5]) for row in rows], [(side, name) for _, side, name in expected])

    def test_backup_sets_unchanged(self):
        headers, rows, _ = module.smsbackuprestore_backup_sets.__wrapped__(self.context)
        self.assertEqual(headers[0], ('Backup Time', 'datetime'))
        self.assertEqual(rows, [(datetime.datetime(2023, 11, 14, 22, 18, 20, tzinfo=UTC), 'sms-20231114.xml', '3', 3,
                                 'full', 'set-1', '0')])


    def test_same_named_backups_of_two_users_stay_apart(self):
        root = pathlib.Path(self.tmp.name)
        second = root / 'data/user/10/com.riteshsahu.SMSBackupRestore/files/sms-20231114.xml'
        second.parent.mkdir(parents=True)
        second.write_text(XML, encoding='utf-8')
        context = SimpleNamespace(get_files_found=lambda: [self.path, str(second).replace('\\', '/')],
                                  get_relative_path=self.context.get_relative_path)
        _, rows, _ = module.smsbackuprestore_messages.__wrapped__(context)
        self.assertEqual(sorted(row[-1] for row in rows), ['0', '0', '0', '10', '10', '10'])
        _, sets, _ = module.smsbackuprestore_backup_sets.__wrapped__(context)
        self.assertEqual(sorted(row[-1] for row in sets), ['0', '10'])


if __name__ == '__main__':
    unittest.main()
