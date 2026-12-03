"""SMS Backup and Restore Messages gets a conversation view, with Date Sent beside Timestamp.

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
        self.assertEqual(names, ['Timestamp', 'Date Sent', 'Direction', 'Number', 'Message',
                                 'Contact Name (as stored)', 'Readable Date (as stored)', 'Read (as stored)',
                                 'Backup File', 'Source File'])
        for role in ('conversationDiscriminatorColumn', 'textColumn', 'directionColumn', 'timeColumn',
                     'senderColumn'):
            self.assertIn(view[role], names)
        self.assertEqual(view['directionSentValue'], 'Sent')

    def test_rows_keep_every_public_value_under_its_header(self):
        _, rows, source = module.smsbackuprestore_messages.__wrapped__(self.context)
        self.assertEqual(rows, [
            (datetime.datetime(2023, 11, 14, 22, 16, 40, tzinfo=UTC), '', '5 (as stored)', '+15550000002', 'failed',
             '', 'Nov 14, 2023 5:16:40 PM', '0', 'sms-20231114.xml', self.relative),
            (datetime.datetime(2023, 11, 14, 22, 15, tzinfo=UTC), '', 'Sent', '+15550000001', 'reply',
             '(Unknown)', 'Nov 14, 2023 5:15:00 PM', '1', 'sms-20231114.xml', self.relative),
            (datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC), datetime.datetime(2023, 11, 14, 22, 13, 20, tzinfo=UTC),
             'Received', '+15550000001', 'hello', '(Unknown)', 'Nov 14, 2023 5:13:20 PM', '1', 'sms-20231114.xml',
             self.relative),
        ])
        self.assertEqual(source, self.path)

    def test_backup_sets_unchanged(self):
        headers, rows, _ = module.smsbackuprestore_backup_sets.__wrapped__(self.context)
        self.assertEqual(headers[0], ('Backup Time', 'datetime'))
        self.assertEqual(rows, [(datetime.datetime(2023, 11, 14, 22, 18, 20, tzinfo=UTC), 'sms-20231114.xml', '3', 3,
                                 'full', 'set-1', self.relative)])


if __name__ == '__main__':
    unittest.main()
