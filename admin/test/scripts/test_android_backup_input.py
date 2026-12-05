"""-t ab: a backup file as adb backup writes it, read by FileSeekerAndroidBackup.

The backups are synthetic: built here to the AOSP format (the header lines of
PerformAdbBackupTask, the master key wrapped and checksummed as PasswordUtils and
BackupPasswordManager do, deflate, a tar with FullBackup.java's domain tokens), with
invented file names and contents and a few PBKDF2 rounds so the test is fast. No backup
taken from a device is used. The patterns searched are read from the artifacts in
scripts/artifacts, so the device paths are checked against what the artifacts ask for.
"""
import ast
import hashlib
import io
import os
import pathlib
import shutil
import sys
import tarfile
import tempfile
import unittest
import zlib
from unittest import mock

from Crypto.Cipher import AES

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

import scripts.android_backup as android_backup  # pylint: disable=wrong-import-position
import scripts.search_files as search_files  # pylint: disable=wrong-import-position
from leapp_functions.app import unlock  # pylint: disable=wrong-import-position

PASSWORD = 'pässwörd'
ROUNDS = 100
MTIME = 1700000000
BIG = b''.join(hashlib.sha256(i.to_bytes(4, 'big')).digest() for i in range(2048))  # 64 KiB
# (name in the backup, content, the artifact, the index of its pattern that must find it
# or None for the first that finds anything, whether that pattern matches the backup's name too)
MEMBERS = (
    ('apps/com.google.android.keep/_manifest', b'1\ncom.google.android.keep\n', None),
    ('apps/com.google.android.keep/db/keep.db', b'SQLite format 3\0keep', ('googleKeepNotes', 0, False)),
    ('apps/com.android.chrome/r/app_chrome/Default/History', b'SQLite format 3\0history', ('chrome', 0, True)),
    ('apps/com.scaleup.chatai/sp/MOMO_PREF_FILE.xml', b'<map />', ('AIChatbotNovaSharedPrefs', 0, False)),
    ('apps/com.mm.android.DMSS/ef/Download/snapshot/a.jpg', b'\xff\xd8\xff', ('dmss', None, False)),
    ('shared/0/DCIM/YouCam Perfect/b.jpg', b'\xff\xd8\xff\xe0', ('youCamPerfect', None, True)),
    ('apps/com.example.big/f/big.bin', BIG, None),
)


def artifact_patterns(module):
    """Every pattern of every artifact the module declares, read from its source."""
    tree = ast.parse((REPO_ROOT / 'scripts' / 'artifacts' / f'{module}.py').read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == '__artifacts_v2__':
            return [p for artifact in ast.literal_eval(node.value).values() for p in artifact['paths']]
    return []


def tar_bytes(members):
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode='w', format=tarfile.PAX_FORMAT) as archive:
        for name, content in members:
            info = tarfile.TarInfo(name)
            info.size, info.mtime = len(content), MTIME
            archive.addfile(info, io.BytesIO(content))
    return out.getvalue()


def pad(data):
    return data + bytes([16 - len(data) % 16]) * (16 - len(data) % 16)


def backup_bytes(tar, compressed=True, password=None, version=5):
    """An adb backup of tar: deflated when compressed, AES-256 encrypted with password."""
    payload = zlib.compress(tar) if compressed else tar
    head = b'ANDROID BACKUP\n%d\n%d\n' % (version, int(compressed))
    if password is None:
        return head + b'none\n' + payload
    user_salt, checksum_salt, user_iv = b'\x01' * 64, b'\x02' * 64, b'\x03' * 16
    master_iv, master_key = b'\x04' * 16, bytes(range(0x70, 0x90))  # bytes at and past 0x80
    if version == 1:  # PBKDF2WithHmacSHA1And8bit
        secret, checksum_input = bytes(ord(c) & 0xFF for c in password), master_key
    else:
        secret = password.encode('utf-8')
        checksum_input = ''.join(chr(b | 0xFF00 if b >= 0x80 else b) for b in master_key).encode('utf-8')
    checksum = hashlib.pbkdf2_hmac('sha1', checksum_input, checksum_salt, ROUNDS, 32)
    blob = bytes([16]) + master_iv + bytes([32]) + master_key + bytes([32]) + checksum
    user_key = hashlib.pbkdf2_hmac('sha1', secret, user_salt, ROUNDS, 32)
    key_blob = AES.new(user_key, AES.MODE_CBC, user_iv).encrypt(pad(blob))
    head += b'AES-256\n' + b'\n'.join(v.hex().upper().encode() for v in (user_salt, checksum_salt)) \
        + b'\n%d\n' % ROUNDS + user_iv.hex().upper().encode() + b'\n' + key_blob.hex().upper().encode() + b'\n'
    return head + AES.new(master_key, AES.MODE_CBC, master_iv).encrypt(pad(payload))


class AndroidBackupInputTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix='leapp_android_backup_')
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.messages = []
        for module in (android_backup, search_files):
            patcher = mock.patch.object(module, 'logfunc', side_effect=self.messages.append)
            patcher.start()
            self.addCleanup(patcher.stop)

    def write(self, content, name='backup.ab'):
        path = os.path.join(self.tmp, name)
        with open(path, 'wb') as handle:
            handle.write(content)
        return path

    def seeker(self, path, password=None, label='report'):
        report = os.path.join(self.tmp, label)
        os.makedirs(report)
        seeker = android_backup.FileSeekerAndroidBackup(path, os.path.join(report, 'data'), password)
        self.addCleanup(seeker.cleanup)
        return seeker, report

    def assert_found_by_artifacts(self, seeker):
        """Each member is found by its artifact's own pattern, staged with its content and mtime,
        where the name it has in the backup does not match a pattern that names an app folder."""
        for name, content, artifact in MEMBERS:
            if artifact is None:
                continue
            module, index, matched_before = artifact
            patterns = artifact_patterns(module)
            pattern = patterns[index] if index is not None else next(
                p for p in patterns if seeker.search(p))
            before = search_files._compile_pattern(pattern)('root/' + name)  # pylint: disable=protected-access
            self.assertEqual(before is not None, matched_before, pattern)
            staged = seeker.search(pattern)
            self.assertEqual(len(staged), 1, (module, pattern, staged))
            self.assertEqual(pathlib.Path(staged[0]).read_bytes(), content)
            self.assertEqual(int(os.path.getmtime(staged[0])), MTIME)

    def test_a_plain_backup_is_searched_under_device_paths(self):
        seeker, report = self.seeker(self.write(backup_bytes(tar_bytes(m[:2] for m in MEMBERS), compressed=False)))
        self.assert_found_by_artifacts(seeker)
        record = pathlib.Path(report, '_HTML', '_Script_Logs', android_backup.RECORD_NAME).read_text(encoding='utf-8')
        self.assertIn('apps/com.google.android.keep/db/keep.db\t'
                      'data/data/com.google.android.keep/databases/keep.db\n', record)
        self.assertIn('shared/0/DCIM/YouCam Perfect/b.jpg\tstorage/emulated/0/DCIM/YouCam Perfect/b.jpg\n', record)
        self.assertIn('apps/com.google.android.keep/_manifest\tapps/com.google.android.keep/_manifest\n', record)
        self.assertTrue(any('7 members of 5 packages' in m for m in self.messages), self.messages)

    def test_a_deflated_backup_reads_the_same(self):
        seeker, _ = self.seeker(self.write(backup_bytes(tar_bytes(m[:2] for m in MEMBERS))))
        self.assert_found_by_artifacts(seeker)

    def test_an_encrypted_backup_opens_with_its_password_and_the_copy_is_deleted(self):
        path = self.write(backup_bytes(tar_bytes(m[:2] for m in MEMBERS), password=PASSWORD))
        seeker, report = self.seeker(path, PASSWORD.encode('utf-8'))
        self.assert_found_by_artifacts(seeker)
        self.assertFalse(any(PASSWORD in m for m in self.messages))
        seeker.cleanup()
        self.assertFalse(os.path.exists(os.path.join(report, android_backup.SPOOL_NAME)))

    def test_a_version_1_backup_opens_with_the_8_bit_key(self):
        path = self.write(backup_bytes(tar_bytes(m[:2] for m in MEMBERS), password=PASSWORD, version=1))
        self.assertTrue(android_backup.password_opens(path, PASSWORD))

    def test_a_wrong_password_is_refused_before_the_run_and_leaves_no_copy(self):
        path = self.write(backup_bytes(tar_bytes(m[:2] for m in MEMBERS), password=PASSWORD))
        wrong = self.write(b'wrong\n', 'wrong.txt')
        right = self.write(PASSWORD.encode('utf-8') + b'\r\n', 'right.txt')
        with self.assertRaises(ValueError):
            android_backup.cli_backup_password(path, password_file=wrong)
        with self.assertRaises(ValueError):
            android_backup.cli_backup_password(path, at_terminal=False)
        self.assertEqual(android_backup.cli_backup_password(path, password_file=right), PASSWORD.encode('utf-8'))
        plain = self.write(backup_bytes(tar_bytes([('a', b'a')])), 'plain.ab')
        self.assertIsNone(android_backup.cli_backup_password(plain, password_file=wrong))
        report = os.path.join(self.tmp, 'refused')
        os.makedirs(report)
        with self.assertRaises(android_backup.BackupError):
            android_backup.FileSeekerAndroidBackup(path, os.path.join(report, 'data'), 'wrong')
        self.assertEqual(os.listdir(report), [])

    def test_the_window_asks_until_the_password_opens_the_backup(self):
        path = self.write(backup_bytes(tar_bytes([('a', b'a')]), password=PASSWORD))
        asker = mock.Mock()
        asker.ask_secret.side_effect = ['wrong', PASSWORD]
        self.assertEqual(unlock.unlock_android_backup(path, asker), unlock.Backup(None, PASSWORD))
        self.assertIn('does not open', asker.ask_secret.call_args_list[1].args[1])
        asker.ask_secret.side_effect = [None]
        self.assertIsNone(unlock.unlock_android_backup(path, asker))

    def test_an_interrupted_backup_is_read_to_where_it_ends(self):
        members = [('apps/com.example.a/f/first.txt', b'FIRST'), ('apps/com.example.big/f/big.bin', BIG)]
        for label, compressed, password in (('plain', False, None), ('encrypted', True, PASSWORD)):
            with self.subTest(label):
                whole = backup_bytes(tar_bytes(members), compressed=compressed, password=password)
                # BIG does not compress, so half the file cuts inside its data
                seeker, _ = self.seeker(self.write(whole[:len(whole) // 2 + 7], f'{label}.ab'), password, label)
                self.assertEqual(pathlib.Path(seeker.search('*/com.example.a/files/first.txt')[0]).read_bytes(), b'FIRST')
                self.assertEqual(seeker.search('*/big.bin'), [])
                self.assertTrue(any('interrupted backup' in m for m in self.messages))
                self.assertTrue(any('apps/com.example.big/f/big.bin is not staged' in m for m in self.messages))

    def test_a_member_named_outside_the_data_folder_is_not_read(self):
        members = [('../../evil.txt', b'x'), ('/abs.txt', b'x'), ('apps/com.example.a/f/..\\..\\evil.txt', b'x'),
                   ('apps/com.example.a/f/ok.txt', b'ok')]
        seeker, report = self.seeker(self.write(backup_bytes(tar_bytes(members))))
        self.assertEqual([os.path.basename(p) for p in seeker.search('*')], ['ok.txt'])
        self.assertTrue(any(m.startswith('Android backup: 3 members with an absolute name') for m in self.messages))
        self.assertFalse(list(pathlib.Path(self.tmp).rglob('evil.txt')) + list(pathlib.Path(self.tmp).rglob('abs.txt')))
        record = pathlib.Path(report, '_HTML', '_Script_Logs', android_backup.RECORD_NAME).read_text(encoding='utf-8')
        self.assertIn('../../evil.txt\t\n', record)

    def test_a_file_that_is_not_a_backup_is_refused(self):
        with self.assertRaises(android_backup.BackupError):
            self.seeker(self.write(b'PK\x03\x04 not a backup'))


if __name__ == '__main__':
    unittest.main()
