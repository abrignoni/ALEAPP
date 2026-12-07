"""secretCalculatorPhotoVault lists the encrypted files and the key material of com.photovault.secret.calculator.

No extraction holding the app is available, so the files are built here to the format the published research
describes (github.com/4n6chewtoy/SecretCalculatorPhotoVault): encrypted files under
files/calculator_encrypted_DoNotDelete and AppPreferences.xml holding three base64 key entries; every value is
an invented example. The cases are the owner's folder under /data/data and /data/user/0 (one set of rows), a
second Android user under /data/user/10, the file times the seeker records (a UTC time, a reading with no zone,
none), and preference files that do not parse, lack an entry or hold one that is not base64 (each logged,
skipped and left out of the sources).
"""
import base64
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import secretCalculatorPhotoVault as module

PKG = 'com.photovault.secret.calculator'
SALT, WRAPPED, DIGEST = bytes(range(16)), bytes(range(62)), bytes(range(32, 64))


def b64(data):
    return base64.b64encode(data).decode('ascii')


def prefs(salt=b64(SALT), wrapped=b64(WRAPPED), digest=b64(DIGEST)):
    entries = (('pbkdf2_salt', salt), ('symmetric_encrypted_files_encryption_key', wrapped),
               ('hashed_files_encryption_key', digest))
    return '<?xml version="1.0"?><map>' + ''.join(
        f'<string name="{name}">{value}</string>' for name, value in entries if value is not None) + '</map>'


class SecretCalculatorPhotoVaultTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, prefix, relative, data):
        path = self.root / prefix / PKG / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, str):
            path.write_text(data, encoding='utf-8')
        else:
            path.write_bytes(data)
        return str(path)

    def _run(self, function, paths, file_infos=None):
        seeker = SimpleNamespace(file_infos=file_infos or {})
        context = SimpleNamespace(get_files_found=lambda: paths, get_seeker=lambda: seeker,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            result = function.__wrapped__(context)
        return result, log

    def test_paths_are_anchored_on_the_package(self):
        files = module.__artifacts_v2__['secretcalcphotovault']['paths'][0]
        prefs_path = module.__artifacts_v2__['secretcalcphotovault_key']['paths'][0]
        self.assertTrue(fnmatch.fnmatch(f'/data/data/{PKG}/files/calculator_encrypted_DoNotDelete/a1', files))
        self.assertFalse(fnmatch.fnmatch('/data/data/other.app/files/calculator_encrypted_DoNotDelete/a1', files))
        self.assertTrue(fnmatch.fnmatch(f'/data/data/{PKG}/shared_prefs/AppPreferences.xml', prefs_path))
        self.assertFalse(fnmatch.fnmatch('/data/data/other.app/shared_prefs/AppPreferences.xml', prefs_path))

    def test_encrypted_files_listed_once_per_user(self):
        folder = 'files/calculator_encrypted_DoNotDelete/'
        paths = [self._file('data/data', folder + 'a1', bytes(40)),
                 self._file('data/user/0', folder + 'a1', bytes(40)),
                 self._file('data/user/10', folder + 'b2', bytes(7)),
                 self._file('data/user/10', folder + 'c3', bytes(3))]
        infos = {paths[0]: SimpleNamespace(times=SimpleNamespace(modified=1_700_000_000, modified_no_zone='')),
                 paths[2]: SimpleNamespace(times=SimpleNamespace(modified=0, modified_no_zone='2023-11-14 23:13:20'))}

        (headers, rows, source), _ = self._run(module.secretcalcphotovault, paths, infos)

        self.assertEqual(headers, (('File Modified Time', 'datetime'), 'File Modified (no zone, as stored)',
                                   'Android User', 'File Name', 'Stored Size', 'Stored File'))
        rows = sorted(rows, key=lambda row: row[3])
        self.assertEqual([row[1:5] for row in rows], [('', '0', 'a1', 40), ('2023-11-14 23:13:20', '10', 'b2', 7),
                                                      ('', '10', 'c3', 3)])
        self.assertEqual(str(rows[0][0])[:19], '2023-11-14 22:13:20')
        self.assertEqual((rows[1][0], rows[2][0]), ('', ''))
        self.assertEqual(len(source.split('\n')), 3)
        self.assertNotIn('/user/0/', source.replace('\\', '/'))

    def test_key_material_per_user_and_bad_files_logged(self):
        xml = 'shared_prefs/AppPreferences.xml'
        paths = [self._file('data/data', xml, prefs()),
                 self._file('data/user/0', xml, prefs()),
                 self._file('data/user/10', xml, prefs(salt=b64(b'\x01\x02'))),
                 self._file('data/user/11', xml, '<map><string'),
                 self._file('data/user/12', xml, prefs(digest=None)),
                 self._file('data/user/13', xml, prefs(wrapped='not base64!'))]

        (headers, rows, source), log = self._run(module.secretcalcphotovault_key, paths)

        self.assertEqual(headers[0], 'Android User')
        self.assertEqual(sorted(rows), [('0', SALT.hex(), b64(WRAPPED), DIGEST.hex()),
                                        ('10', '0102', b64(WRAPPED), DIGEST.hex())])
        logged = [str(c) for c in log.call_args_list]
        self.assertEqual(len(logged), 3)
        self.assertTrue(any(line.endswith("not read: ParseError')") for line in logged))
        self.assertTrue(any(line.endswith("not base64: Error')") for line in logged))
        self.assertEqual(len(source.split('\n')), 2)      # only the two files that gave a row
        self.assertNotRegex(source.replace('\\', '/'), 'user/1[123]/')


if __name__ == '__main__':
    unittest.main()
