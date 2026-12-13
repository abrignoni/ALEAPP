"""lockedSecretCalculatorVault decrypts the share_locked_vault.xml preferences of com.lkd.calculator.

No extraction holding the app is available, so the files are built here to the format the published
research describes (theincidentalchewtoy.wordpress.com/2022/02/05/decrypting-locked-secret-calculator-vault/,
github.com/4n6chewtoy/LockedSecretCalculatorVault): entry names and string values are hexadecimal AES-128-CBC
ciphertext under the fixed key; every value is an invented example. The cases are the path pattern (decoys
with another file name and under another package), the owner's file under /data/data and /data/user/0 (one set
of rows), a second Android user under /data/user/10, a value the key does not open, and an XML file that does not
parse (logged by type name and skipped).
"""
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

from scripts.artifacts import lockedSecretCalculatorVault as module

KEY = bytes.fromhex('526e7934384e693861506a59436e5549')


def enc(text):
    return AES.new(KEY, AES.MODE_CBC, KEY).encrypt(pad(text.encode(), AES.block_size)).hex()


def prefs(entries):
    return '<?xml version="1.0"?><map>' + ''.join(entries) + '</map>'


class LockedSecretCalculatorVaultTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _prefs(self, prefix, text):
        path = self.root / prefix / 'com.lkd.calculator' / 'shared_prefs' / 'share_locked_vault.xml'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return str(path)

    def test_paths_match_the_package_file_only(self):
        pattern = module.__artifacts_v2__['lkd_locked_vault_preferences']['paths'][0]
        self.assertTrue(fnmatch.fnmatch('/data/data/com.lkd.calculator/shared_prefs/share_locked_vault.xml',
                                        pattern))
        self.assertFalse(fnmatch.fnmatch('/data/data/com.lkd.calculator/shared_prefs/old/share_locked_vault.xml.bak',
                                         pattern))
        self.assertFalse(fnmatch.fnmatch('/data/data/com.other.calculator/shared_prefs/share_locked_vault.xml',
                                         pattern))

    def test_rows_per_user_with_pattern_grid_and_bad_inputs(self):
        owner = prefs([f'<string name="{enc("number_password")}">{enc("2580")}</string>',
                       f'<string name="{enc("gesture_password")}">{enc("01258")}</string>',
                       f'<int name="{enc("error_count")}" value="3" />',
                       f'<set name="{enc("hints")}"><string>{enc("a")}</string><string>{enc("b")}</string></set>'])
        other = prefs([f'<string name="{enc("number_password")}">zz</string>'])
        paths = [self._prefs('data/data', owner), self._prefs('data/user/0', owner),
                 self._prefs('data/user/10', other), self._prefs('data/user/11', '<map><string')]
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())

        with mock.patch.object(module, 'logfunc') as log, \
                mock.patch('scripts.artifacts.hldPrivacySafe.logfunc') as decrypt_log:
            headers, rows, source = module.lkd_locked_vault_preferences.__wrapped__(context)

        self.assertEqual(headers[0], 'Android User')
        self.assertEqual([row[:4] for row in rows], [
            ('0', 'error_count', '3', ''),
            ('0', 'gesture_password', '01258', 'XXX ..X ..X'),
            ('0', 'hints', 'a; b', ''),
            ('0', 'number_password', '2580', ''),
            ('10', 'number_password', '', ''),
        ])
        self.assertEqual(rows[2][5], f'{enc("a")}; {enc("b")}')
        self.assertEqual(rows[2][6], 'set')
        self.assertEqual(rows[4][5], 'zz')
        self.assertEqual(rows[0][6], 'int')
        self.assertEqual([str(c) for c in log.call_args_list if 'not read' in str(c)],
                         [str(mock.call('Locked Vault: data/user/11/com.lkd.calculator/shared_prefs/'
                                        'share_locked_vault.xml not read: ParseError'))])
        self.assertEqual(decrypt_log.call_count, 1)
        self.assertEqual(len(source.split('\n')), 2)
        self.assertNotIn('/user/0/', source.replace('\\', '/'))

    def test_pattern_cells_only_for_digits_0_to_8(self):
        self.assertEqual(module._pattern_cells('048'), 'X.. .X. ..X')  # pylint: disable=protected-access
        self.assertEqual(module._pattern_cells('049'), '')  # pylint: disable=protected-access
        self.assertEqual(module._pattern_cells(''), '')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
