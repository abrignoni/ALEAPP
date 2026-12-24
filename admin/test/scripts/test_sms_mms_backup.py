"""The SMS and MMS backup artifacts read the telephony provider's *_backup files from an adb backup archive
and from the provider's files folder in user_de, keeping one copy when data_mirror/data_de holds the same file.
The files follow TelephonyBackupAgent's format (zlib-compressed JSON array); the values are made up."""
import fnmatch
import json
import pathlib
import sys
import tempfile
import unittest
import zlib
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import smsmmsBackup as module

SMS = [{'address': '+15550100', 'body': 'test body', 'date': '1700000000000', 'date_sent': '1700000000000',
        'type': '1', 'read': '1', 'status': '-1', 'recipients': ['+15550100']}]
MMS = [{'date': '1700000000', 'date_sent': '1700000000', 'msg_box': '2', 'recipients': ['+15550101'],
        'mms_body': 'test mms', 'sub': '', 'read': '1', 'm_type': '128', 'v': '18', 'tr_id': 'T1'}]

USER_DE = 'data/user_de/10/com.android.providers.telephony/files/'
MIRROR = 'data_mirror/data_de/null/10/com.android.providers.telephony/files/'
AB = 'apps/com.android.providers.telephony/d_f/'


def rows_for(artifact, relatives):
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder) / 'data'
        files = []
        for relative in relatives:
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            content = MMS if relative.endswith('mms_backup') else SMS
            path.write_bytes(zlib.compress(json.dumps(content).encode('utf-8')))
            files.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
        _headers, rows, _source = getattr(module, artifact).__wrapped__(context)
    return rows


class UserDeFiles(unittest.TestCase):

    def test_sms_file_in_user_de_is_read(self):
        rows = rows_for('get_sms_from_backup', [USER_DE + '000000_sms_backup'])
        self.assertEqual([row[2:6] for row in rows], [('No', '+15550100', 'test body', 'Received')])

    def test_mms_file_in_user_de_is_read(self):
        rows = rows_for('get_mms_from_backup', [USER_DE + '000000_mms_backup'])
        self.assertEqual([row[2:6] for row in rows], [('Yes', '+15550101', 'test mms', 'Sent')])

    def test_data_mirror_copy_of_the_same_file_is_read_once(self):
        rows = rows_for('get_sms_from_backup', [USER_DE + '000000_sms_backup', MIRROR + '000000_sms_backup'])
        self.assertEqual(len(rows), 1)

    def test_data_mirror_alone_is_read(self):
        self.assertEqual(len(rows_for('get_sms_from_backup', [MIRROR + '000000_sms_backup'])), 1)

    def test_adb_backup_file_is_still_read(self):
        self.assertEqual(len(rows_for('get_sms_from_backup', [AB + '000000_sms_backup'])), 1)

    def check_local_user_boxes(self, kind, key, message, expected):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / f'000000_{kind}_backup'
            path.write_bytes(zlib.compress(json.dumps([{**message, key: value} for value, _ in expected]).encode()))
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_relative_path=lambda _path: f'{USER_DE}000000_{kind}_backup')
            headers, rows, _source = getattr(module, f'get_{kind}_from_backup').__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        view = module.__artifacts_v2__[f'get_{kind}_from_backup']['data_views']['conversation']
        self.assertEqual([row[names.index(view['directionColumn'])] for row in rows], [side for _, side in expected])
        self.assertEqual(view['directionSentValue'], 'Yes')
        self.assertTrue(set(view['extraColumns']) <= set(names))

    def test_texts_that_were_not_sent_are_the_local_users(self):
        self.check_local_user_boxes('sms', 'type', SMS[0], [
            ('1', 'No'), ('2', 'Yes'), ('3', 'Yes'), ('4', 'Yes'), ('5', 'Yes'), ('6', 'Yes'), ('9', ''), ('', '')])

    def test_mms_that_were_not_sent_are_the_local_users(self):
        self.check_local_user_boxes('mms', 'msg_box', MMS[0], [
            ('0', ''), ('1', 'No'), ('2', 'Yes'), ('3', 'Yes'), ('4', 'Yes'), ('5', 'Yes'), ('9', '')])

    def test_sources_include_only_backups_that_supplied_messages(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            for kind, messages in [('sms', SMS), ('mms', MMS)]:
                with self.subTest(kind=kind):
                    files = []
                    for prefix, data in [(AB, messages), (USER_DE, messages), (USER_DE, [])]:
                        path = root / prefix / f'{len(files):06}_{kind}_backup'
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_bytes(zlib.compress(json.dumps(data).encode()))
                        files.append(str(path))
                    context = SimpleNamespace(get_files_found=lambda files=files: files,
                                              get_relative_path=lambda path: pathlib.Path(path).relative_to(root).as_posix())
                    _, rows, sources = getattr(module, f'get_{kind}_from_backup').__wrapped__(context)
                    self.assertEqual(len(rows), 2)
                    self.assertEqual(sources.splitlines(), files[:2])

    def test_source_files_and_conversations_across_android_users(self):
        for kind in ('sms', 'mms'):
            with self.subTest(kind=kind):
                artifact = f'get_{kind}_from_backup'
                name = f'000000_{kind}_backup'
                paths = [USER_DE + name, MIRROR + name, MIRROR + '000001_' + kind + '_backup',
                         USER_DE.replace('/10/', '/11/') + name, AB + name]
                rows = rows_for(artifact, paths)
                self.assertCountEqual([row[-2] for row in rows], [paths[i] for i in (0, 2, 3, 4)])
                conversations = {row[-2]: row[-1] for row in rows}
                self.assertEqual(conversations[paths[0]], conversations[paths[2]])
                self.assertEqual(len(set(conversations.values())), 3)
                view = module.__artifacts_v2__[artifact]['data_views']['conversation']
                self.assertEqual(view['conversationDiscriminatorColumn'], 'Conversation Key')

    def test_magisk_mirror_does_not_double_a_live_message(self):
        for kind in ('sms', 'mms'):
            with self.subTest(kind=kind):
                live = USER_DE + '000000_' + kind + '_backup'
                rows = rows_for(f'get_{kind}_from_backup', [live, 'sbin/.magisk/mirror/' + live])
                self.assertEqual(len(rows), 1)

    def test_patterns_match_user_de_and_data_mirror_but_not_data_data(self):
        decoy = 'extraction/data/data/com.android.providers.telephony/files/000000_sms_backup'
        for key in ('get_sms_from_backup', 'get_mms_from_backup'):
            paths = module.__artifacts_v2__[key]['paths']
            for found in (USER_DE, MIRROR):
                self.assertTrue(any(fnmatch.fnmatch('extraction/' + found + '000000_sms_backup', p) for p in paths))
            self.assertFalse(any(fnmatch.fnmatch(decoy, pattern) for pattern in paths))


if __name__ == '__main__':
    unittest.main()
