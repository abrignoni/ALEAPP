"""A backup written by adb backup (.ab) given as the source of the window.

leapp_functions.app.input_type.detect knows it by its name, as -t ab, and reads its first
line and its fourth (the encryption) to say whether a password is asked for. Only a LEAPP
whose data/leapp_config.json lists "ab" accepts it; the others refuse it and say which
LEAPP reads it. The files are synthetic: the four header lines of the AOSP format followed
by invented bytes. The supported types are passed in, so the test means the same in every
core.
"""
import os
import pathlib
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from leapp_functions import leapp  # pylint: disable=wrong-import-position
from leapp_functions.app import input_type  # pylint: disable=wrong-import-position

READS_AB = frozenset(('fs', 'tar', 'gz', 'zip', 'raw', 'ab'))
NO_AB = frozenset(('fs', 'tar', 'gz', 'zip', 'raw'))


class AndroidBackupDetectionTest(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix='input_type_ab_')
        self.addCleanup(shutil.rmtree, self.folder, True)

    def backup(self, head, name='backup.ab'):
        path = os.path.join(self.folder, name)
        with open(path, 'wb') as handle:
            handle.write(head + b'\x78\x9c' + b'\0' * 64)
        return path

    def test_a_backup_is_read_as_ab_and_an_encrypted_one_asks_for_its_password(self):
        plain = input_type.detect([self.backup(b'ANDROID BACKUP\n5\n1\nnone\n')], supported=READS_AB)
        self.assertEqual(plain, input_type.Detected('ab', 'Android backup'))
        encrypted = input_type.detect([self.backup(b'ANDROID BACKUP\n5\n1\nAES-256\n00\n', 'B.AB')],
                                      supported=READS_AB)
        self.assertEqual(encrypted, input_type.Detected('ab', 'Android backup, encrypted', encrypted=True))

    def test_a_file_named_ab_that_is_not_a_backup_is_refused(self):
        detected = input_type.detect([self.backup(b'PK\x03\x04')], supported=READS_AB)
        self.assertEqual(detected.kind, '')
        self.assertIn('ANDROID BACKUP', detected.problem)

    def test_a_leapp_without_ab_refuses_it(self):
        detected = input_type.detect([self.backup(b'ANDROID BACKUP\n5\n1\nnone\n')], supported=NO_AB)
        self.assertEqual(detected.problem, f'ALEAPP reads Android backups, {leapp.name} does not.')


if __name__ == '__main__':
    unittest.main()
