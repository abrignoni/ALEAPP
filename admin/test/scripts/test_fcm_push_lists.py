"""The FCM push lists read every store, and list a record two copies hold once."""
import json
from pathlib import Path
import shutil
import struct
import tempfile
import unittest
from unittest.mock import patch

from admin.test.scripts.test_fcm_skype_raw_events import checksum, field, varint
from scripts.artifacts import (FCMQueuedMessageKik, FCMQueuedMessageOutlook, FCMQueuedMessagesDump,
                               FCMQueuedMessagesGroupMe, FCMQueuedMessagesJungrammer, fcmQueuedRecords)

STORE = 'com.google.android.gms/app_fcm_queued_messages.ldb/fcm_queued_messages.ldb'
MAIL = {'TenantGuid': 't', 'MailboxGuid': 'm', 'NewMailNotifications': [
    {'ReceivedOrRenewTime': 'r', 'Sender': 's', 'Topic': 'topic', 'Preview': 'p'}]}
PICTURE = 'https://i.groupme.com/1.png'
RECORDS = [
    ('com.example.app', {'title': 'T', 'body': 'B', 'other': 'x'}),
    ('com.example.app', {'message': '{"a": 1}', 'alert': 'words'}),
    ('com.example.app', {}),
    ('com.example.app', {'title': '[Area] words', 'text': '[1, 2]'}),
    ('com.zhiliaoapp.musically', {'payload': json.dumps({'title': 'T', 'text': '', 'open_url': 'app://x'})}),
    ('com.zhiliaoapp.musically', {'payload': json.dumps({'open_url': 'app://silent'})}),
    ('com.zhiliaoapp.musically', {'payload': '{cut'}),
    ('com.instagram.android', {'data': json.dumps({'collapse_key': 'like', 'm': 'M', 's': 'None', 'u': '1'})}),
    ('com.instagram.barcelona', {'data': json.dumps({'c': 'digest', 't': 'T', 'm': 'M', 's': '2', 'u': '1'})}),
    ('com.instagram.android', {'pim': json.dumps({'d': 'encoded'})}),
    ('kik.android', {'gcm.notification.title': 'T', 'gcm.notification.body': 'B'}),
    ('kik.android', {'body': 'B', 'binId': 'bin', 'sts': '1', 'id': 'i'}),
    ('kik.android', {'google.c.sender.id': '1'}),
    ('com.microsoft.office.outlook', {'type': 'BadgeCount'}),
    ('com.microsoft.office.outlook', {'type': 'OutlookPushNotification', 'HxMessage': json.dumps(MAIL)}),
    ('com.microsoft.office.outlook', {'type': 'OutlookPushNotification', 'HxMessage': '{cut'}),
    ('kr.jungrammer.talkchat', {'type': 'MESSAGE', 'fromToken': 'f', 'message': 'hello'}),
    ('com.verizon.messaging.vzmsgs', {'message': 'aGk='}),
    ('com.groupme.android', {'alert': 'a', 'subject': json.dumps(
        {'text': 't', 'attachments': [{'type': 'image', 'url': PICTURE}]})}),
]


def write_store(folder, records):
    folder.mkdir(parents=True, exist_ok=True)
    data = b''
    for number, (package, values) in enumerate(records):
        inner = field(5, package.encode()) + b''.join(
            field(7, field(1, key.encode()) + field(2, value.encode())) for key, value in values.items())
        value = field(2, inner)
        key = f'0:{1700000000000000 + number}%{number:016x}'.encode()
        batch = struct.pack('<QI', number + 1, 1) + b'\x01' + varint(len(key)) + key + varint(len(value)) + value
        assert len(batch) + 7 <= 32768 - len(data)
        data += struct.pack('<IHB', checksum(b'\x01' + batch), len(batch), 1) + batch
    path = folder/'000001.log'
    path.write_bytes(data)
    return path


class Context:
    def __init__(self, root, files):
        self.root, self.files = Path(root), [str(f) for f in files]

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root))

    def get_seeker(self):
        return None


def run(context, module, name):
    headers, rows, source = getattr(module, name).__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows], source


class TestPushLists(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        # The records are cached by folder, and a temporary folder name can come back.
        fcmQueuedRecords._CACHE.clear()  # pylint: disable=protected-access

    def test_each_list_reads_its_records(self):
        context = Context(self.root, [write_store(self.root/'data/data'/STORE, RECORDS)])
        rows, source = run(context, FCMQueuedMessagesDump, 'get_fcm_dump')
        self.assertEqual(len(rows), len(RECORDS))
        self.assertEqual(source, str(self.root/'data/data'/STORE))
        self.assertEqual(rows[0]['Timestamp'].timestamp(), 1700000000)
        self.assertEqual([(r['Title'], r['Text'], r['Other Fields (JSON)']) for r in rows[:4]],
                         [('T', 'B', '{"other": "x"}'), ('', 'words', '{"message": "{\\"a\\": 1}"}'), ('', '', ''),
                          ('[Area] words', '', '{"text": "[1, 2]"}')])
        with patch.object(FCMQueuedMessagesDump, 'logfunc') as log:
            rows, _source = run(context, FCMQueuedMessagesDump, 'get_fcm_dump_tiktok')
        self.assertEqual([(r['Title'], r['Link (as stored)']) for r in rows], [('T', 'app://x')])
        self.assertEqual(log.call_count, 2)
        rows, _source = run(context, FCMQueuedMessagesDump, 'get_fcm_dump_instagram')
        self.assertEqual([(r['Package'], r['Push Category'], r['Source User ID']) for r in rows],
                         [('com.instagram.android', 'like', ''), ('com.instagram.barcelona', 'digest', '2')])
        rows, _source = run(context, FCMQueuedMessagesDump, 'get_fcm_dump_verizon')
        self.assertEqual([r['Value'] for r in rows], ['hi'])
        rows, _source = run(context, FCMQueuedMessageKik, 'fcm_kik')
        self.assertEqual([(r['Title'], r['Body'], r['Bin ID']) for r in rows], [('T', 'B', ''), ('', 'B', 'bin')])
        with patch.object(FCMQueuedMessageOutlook, 'logfunc') as log:
            rows, _source = run(context, FCMQueuedMessageOutlook, 'fcm_outlook')
        self.assertEqual([r['Topic'] for r in rows], ['topic'])
        self.assertIn('BadgeCount: 1', str(log.call_args_list))
        rows, _source = run(context, FCMQueuedMessagesJungrammer, 'get_fcm_jungrammer')
        self.assertEqual([r['Message'] for r in rows], ['hello'])

    def test_copies_users_and_a_damaged_store(self):
        first = write_store(self.root/'data/data'/STORE, RECORDS[:2])
        same = self.root/'data/user/0'/STORE/'000001.log'
        same.parent.mkdir(parents=True)
        shutil.copy2(first, same)
        longer = write_store(self.root/'data_mirror/data_ce/null/0'/STORE, RECORDS[:4])
        second = write_store(self.root/'data/user/10'/STORE, RECORDS[:2])
        damaged = self.root/'data/user/11'/STORE/'000001.ldb'
        damaged.parent.mkdir(parents=True)
        damaged.write_bytes(b'not a table' * 50)
        missing = self.root/'data/user/12'/STORE/'000001.log'
        with patch.object(fcmQueuedRecords, 'logfunc') as log:
            rows, source = run(Context(self.root, [damaged, missing, first, same, longer, second]),
                               FCMQueuedMessagesDump, 'get_fcm_dump')
        self.assertEqual(sum(r['Android User'] == '0' for r in rows), 4)
        self.assertEqual(sum(r['Android User'] == '10' for r in rows), 2)
        self.assertIn('user/11', str(log.call_args_list))
        self.assertIn(str(second.parent), source)

    def test_groupme_picture_comes_from_the_same_user(self):
        name = str(FCMQueuedMessagesGroupMe._java_string_hash_code(PICTURE)) + '0'  # pylint: disable=protected-access
        files = [write_store(self.root/storage/STORE, RECORDS[-1:]) for storage in ('data/data', 'data/user/10')]
        picture = self.root/'data/media/0/Android/data/com.groupme.android/cache/groupme_image_cache'/name
        picture.parent.mkdir(parents=True)
        picture.write_bytes(b'png')
        with patch.object(FCMQueuedMessagesGroupMe, 'check_in_media', side_effect=lambda path, _name: path):
            rows, _source = run(Context(self.root, files + [picture]), FCMQueuedMessagesGroupMe, 'get_fcm_groupme')
        self.assertEqual({r['Android User']: r['Media'] for r in rows}, {'0': str(picture), '10': ''})
        # a cache path that names no user is still used
        shared = self.root/'sdcard/Android/data/com.groupme.android/cache/groupme_image_cache'/name
        shared.parent.mkdir(parents=True)
        shutil.copy2(picture, shared)
        with patch.object(FCMQueuedMessagesGroupMe, 'check_in_media', side_effect=lambda path, _name: path):
            rows, _source = run(Context(self.root, files + [shared]), FCMQueuedMessagesGroupMe, 'get_fcm_groupme')
        self.assertEqual({r['Media'] for r in rows}, {str(shared)})

    def test_rollback_copy_and_a_store_folder_opened_alone(self):
        live = write_store(self.root/'data/data'/STORE, RECORDS[:2])
        rollback = write_store(self.root/'data/misc_ce/0/rollback/7'/STORE, RECORDS[:3])
        rows, _source = run(Context(self.root, [live, rollback]), FCMQueuedMessagesDump, 'get_fcm_dump')
        self.assertEqual([r['Android User'] for r in rows], ['0', '0', '0'])
        alone = write_store(self.root/'alone/fcm_queued_messages.ldb', RECORDS[:2])
        rows, _source = run(Context(self.root, [alone]), FCMQueuedMessagesDump, 'get_fcm_dump')
        self.assertEqual([r['Android User'] for r in rows], ['', ''])


if __name__ == '__main__':
    unittest.main()
