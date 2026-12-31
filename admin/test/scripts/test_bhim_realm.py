"""BHIM: the encrypted Realm page reader, the embedded object matching and the key pairing.

The pages are built here from Realm Core's layout (an IV table page before every 64 data pages,
AES-256-CBC under the first 32 key bytes, HMAC-SHA224 of the ciphertext under the last 32), so the
second IV slot, a damaged page and a second block are covered; the committed case zip, written by
Realm's own SDK, covers the first slot end to end.
"""
# pylint: disable=protected-access
import hashlib
import hmac
import base64
import pathlib
import shutil
import struct
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

from Crypto.Cipher import AES

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))
from scripts.artifacts import bhim  # noqa: E402  pylint: disable=wrong-import-position

KEY = bytes(range(1, 65))
PAGE = 4096
CASE_ZIP = REPO_ROOT / 'admin/test/cases/data/bhim/testdata.bhim.get_bhim_transactions.case1.zip'
FIRST_USER = 'Dump/data/data/in.org.npci.upiapp'
SECOND_USER = 'Dump/data/user/10/in.org.npci.upiapp'


def plain_page(seed):
    return bytes((seed + index) % 251 for index in range(PAGE))


def encrypted(plain, counter, position, key=KEY):
    vector = struct.pack('<I', counter) + struct.pack('<Q', position) + bytes(4)
    return AES.new(key[:32], AES.MODE_CBC, vector).encrypt(plain)


def mac(page, key=KEY):
    return hmac.new(key[32:], page, hashlib.sha224).digest()


def realm_file(pages):
    """An encrypted file from (kind, plain page) pairs.

    'first': the page's IV and HMAC are in the entry's first slot. 'second': the first slot
    describes a write that never reached the page and the second slot describes the page.
    'unwritten': no IV, zeros on disk. 'damaged': a first slot page with one byte changed.
    'extended': a first slot IV over a page of zeros, as a file extension leaves it.
    'lost': a written page whose table entry is zeros, as a lost IV table page leaves it.
    """
    out = bytearray()
    for start in range(0, len(pages), 64):
        table = bytearray()
        body = bytearray()
        for offset, (kind, plain) in enumerate(pages[start:start + 64]):
            position = (start + offset) * PAGE
            if kind == 'unwritten':
                table += bytes(64)
                body += bytes(PAGE)
                continue
            if kind == 'extended':
                table += struct.pack('<I', 7) + mac(b'another page') + bytes(32)
                body += bytes(PAGE)
                continue
            page = encrypted(plain, 3, position)
            if kind == 'lost':
                table += bytes(64)
                body += page
                continue
            if kind == 'second':
                table += struct.pack('<I', 4) + mac(b'never written') + struct.pack('<I', 3) + mac(page)
            else:
                table += struct.pack('<I', 3) + mac(page) + bytes(32)
            if kind == 'damaged':
                page = bytes([page[0] ^ 1]) + page[1:]
            body += page
        out += table.ljust(PAGE, b'\0') + body
    return bytes(out)


class Context:
    def __init__(self, root, files):
        self.root, self.files = root, files

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(pathlib.Path(path).relative_to(self.root))


class TestBhimRealmPages(unittest.TestCase):
    def test_both_iv_slots_and_an_unwritten_page(self):
        one, two = plain_page(1), plain_page(2)
        data = realm_file([('first', one), ('second', two), ('unwritten', None)])
        plain, verified, failed = bhim._decrypt_realm(data, KEY)
        self.assertEqual((verified, failed), (2, 0))
        self.assertEqual(plain, one + two + bytes(PAGE))

    def test_a_damaged_page_is_zeros_and_counted(self):
        one, two = plain_page(1), plain_page(2)
        plain, verified, failed = bhim._decrypt_realm(realm_file([('damaged', one), ('first', two)]), KEY)
        self.assertEqual((verified, failed), (1, 1))
        self.assertEqual(plain, bytes(PAGE) + two)

    def test_a_zero_page_under_a_stale_entry_is_not_a_failure(self):
        one = plain_page(1)
        plain, verified, failed = bhim._decrypt_realm(realm_file([('first', one), ('extended', None)]), KEY)
        self.assertEqual((verified, failed), (1, 0))
        self.assertEqual(plain, one + bytes(PAGE))

    def test_a_written_page_without_its_table_entry_is_counted(self):
        one = plain_page(1)
        plain, verified, failed = bhim._decrypt_realm(realm_file([('first', one), ('lost', plain_page(2))]), KEY)
        self.assertEqual((verified, failed), (1, 1))
        self.assertEqual(plain, one + bytes(PAGE))

    def test_the_sdk_written_realms_verify_every_written_page(self):
        with zipfile.ZipFile(CASE_ZIP) as archive:
            for folder in (FIRST_USER, SECOND_USER):
                data = archive.read(f'{folder}/files/default.realm')
                text = archive.read(f'{folder}/shared_prefs/BHIMPreferences.xml').decode('utf-8')
                start = text.index('<string name="base64EncryptionKey">') + len('<string name="base64EncryptionKey">')
                key = base64.b64decode(text[start:text.index('<', start)])
                plain, verified, failed = bhim._decrypt_realm(data, key)
                self.assertGreater(verified, 0)
                self.assertEqual(failed, 0)
                self.assertEqual(plain[16:20], b'T-DB')

    def test_another_key_verifies_nothing(self):
        data = realm_file([('first', plain_page(1)), ('first', plain_page(2))])
        plain, verified, failed = bhim._decrypt_realm(data, bytes(range(100, 164)))
        self.assertEqual((verified, failed), (0, 2))
        self.assertEqual(plain, bytes(2 * PAGE))

    def test_the_second_block_has_its_own_table(self):
        pages = [('first', plain_page(index)) for index in range(66)]
        data = realm_file(pages)
        self.assertEqual(len(data), 68 * PAGE)
        plain, verified, failed = bhim._decrypt_realm(data, KEY)
        self.assertEqual((verified, failed), (66, 0))
        self.assertEqual(plain, b''.join(page for _kind, page in pages))

    def test_a_cut_off_file_keeps_its_whole_pages(self):
        data = realm_file([('first', plain_page(1)), ('first', plain_page(2))])
        plain, verified, failed = bhim._decrypt_realm(data[:-100], KEY)
        self.assertEqual((verified, failed), (1, 0))
        self.assertEqual(plain, plain_page(1))


class TestBhimEmbeddedObjects(unittest.TestCase):
    def test_keys_that_left_their_positions_match_by_rank(self):
        parents = [{'payerInfo': 5}, {'payerInfo': None}, {'payerInfo': 0}, {'payerInfo': 2}]
        targets = [{'name': 'key 0'}, {'name': 'key 2'}, {'name': 'key 5'}]
        matched = bhim._linked(parents, 'payerInfo', targets, 'PayerInfo', 'a/default.realm')
        self.assertEqual(matched, [{'name': 'key 5'}, {}, {'name': 'key 0'}, {'name': 'key 2'}])

    def test_a_count_that_does_not_fit_matches_nothing(self):
        targets = [{'name': 'a'}, {'name': 'b'}]
        for parents in ([{'payerInfo': 0}, {'payerInfo': 0}],          # one object named twice
                        [{'payerInfo': 0}],                            # an object no row names
                        [{'payerInfo': 0}, {'payerInfo': 1}, {'payerInfo': 2}]):
            with self.subTest(parents=parents), patch.object(bhim, 'logfunc') as log:
                self.assertEqual(bhim._linked(parents, 'payerInfo', targets, 'PayerInfo', 'a/default.realm'), [{} for _ in parents])
                self.assertIn('were not matched', log.call_args.args[0])

    def test_no_links_and_no_objects_is_silent(self):
        with patch.object(bhim, 'logfunc') as log:
            self.assertEqual(bhim._linked([{'bill': None}], 'bill', [], 'Bill', 'a/default.realm'), [{}])
        log.assert_not_called()


class TestBhimKeyPairing(unittest.TestCase):
    """Each default.realm is opened with the key from its own app data folder."""

    def _run(self, change):
        return self._read(change)[:2]

    def _read(self, change):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            with zipfile.ZipFile(CASE_ZIP) as archive:
                archive.extractall(root)
            change(root)
            files = sorted(str(path) for path in root.rglob('*') if path.is_file())
            with patch.object(bhim, 'logfunc') as log:
                _headers, rows, sources = bhim.get_bhim_transactions.__wrapped__(Context(root, files))
            names = [pathlib.Path(path).relative_to(root).as_posix() for path in sources.split('\n')]
        return rows, [call.args[0] for call in log.call_args_list], names

    def test_each_user_is_read_with_its_own_key(self):
        rows, messages = self._run(lambda root: None)
        self.assertEqual(sorted(set(row[-1] for row in rows)), ['0', '10'])
        self.assertEqual([row[-1] for row in rows].count('10'), 1)
        # The fixture's one payLoad that is not JSON is the only thing the run log has to say.
        self.assertEqual(len(messages), 1, messages)
        self.assertIn('payLoad value(s) are not a JSON object', messages[0])

    def test_another_users_key_opens_nothing(self):
        def swap(root):
            other = (root / SECOND_USER / 'shared_prefs/BHIMPreferences.xml').read_bytes()
            (root / FIRST_USER / 'shared_prefs/BHIMPreferences.xml').write_bytes(other)
        rows, messages = self._run(swap)
        self.assertEqual(set(row[-1] for row in rows), {'10'})
        self.assertTrue(any('was not decrypted: no page verified' in message for message in messages), messages)

    def test_a_realm_without_its_preferences_is_logged(self):
        rows, messages = self._run(lambda root: (root / FIRST_USER / 'shared_prefs/BHIMPreferences.xml').unlink())
        self.assertEqual(set(row[-1] for row in rows), {'10'})
        self.assertTrue(any('no BHIMPreferences.xml' in message for message in messages), messages)

    def test_a_key_that_is_not_64_bytes_is_logged(self):
        def shorten(root):
            path = root / FIRST_USER / 'shared_prefs/BHIMPreferences.xml'
            text = path.read_text(encoding='utf-8')
            start = text.index('<string name="base64EncryptionKey">') + len('<string name="base64EncryptionKey">')
            path.write_text(text[:start] + 'AAAA' + text[text.index('</string>', start):], encoding='utf-8')
        rows, messages = self._run(shorten)
        self.assertEqual(set(row[-1] for row in rows), {'10'})
        self.assertTrue(any('is not a 64-byte key' in message for message in messages), messages)

    def test_a_key_kept_only_encrypted_is_logged(self):
        def hide(root):
            path = root / FIRST_USER / 'shared_prefs/BHIMPreferences.xml'
            text = path.read_text(encoding='utf-8')
            path.write_text(text.replace('"base64EncryptionKey"', '"ks_base64EncryptionKey"'), encoding='utf-8')
        rows, messages = self._run(hide)
        self.assertEqual(set(row[-1] for row in rows), {'10'})
        self.assertTrue(any('only as the encrypted entry' in message for message in messages), messages)

    def test_a_preferences_file_with_an_unknown_encoding_is_logged(self):
        def declare(root):
            path = root / FIRST_USER / 'shared_prefs/BHIMPreferences.xml'
            text = path.read_text(encoding='utf-8')
            path.write_text(text.replace("encoding='utf-8'", "encoding='no-such'").replace(
                'encoding="utf-8"', 'encoding="no-such"'), encoding='utf-8')
        rows, messages = self._run(declare)
        self.assertEqual(set(row[-1] for row in rows), {'10'})
        self.assertTrue(any('was not read' in message for message in messages), messages)

    def test_a_rollback_snapshot_adds_only_what_the_live_file_lacks(self):
        live, _messages = self._run(lambda root: None)

        def snapshot(root):
            target = root / 'Dump/data/misc_ce/0/rollback/77/in.org.npci.upiapp'
            shutil.copytree(root / FIRST_USER, target)
            # Not byte for byte the live file, so the storage views keep it, but the same rows.
            with open(target / 'files/default.realm', 'ab') as handle:
                handle.write(bytes(100))
        rows, _messages = self._run(snapshot)
        self.assertEqual(sorted(map(repr, rows)), sorted(map(repr, live)))

        def snapshot_only(root):
            snapshot(root)
            shutil.rmtree(root / FIRST_USER)
        rows, _messages = self._run(snapshot_only)
        self.assertEqual(len(rows), len(live))
        self.assertEqual(set(row[-1] for row in rows), {'0 (rollback snapshot 77)', '10'})

    def test_the_role_and_the_source_follow_the_key_that_opened_the_realm(self):
        """A snapshot whose own preferences hold another key and UPI ID is opened with the live folder's."""
        preferences = 'shared_prefs/BHIMPreferences.xml'

        def change(root):
            target = root / 'Dump/data/misc_ce/0/rollback/77/in.org.npci.upiapp'
            shutil.copytree(root / FIRST_USER, target)
            with open(target / 'files/default.realm', 'ab') as handle:
                handle.write(bytes(100))
            (root / FIRST_USER / 'files/default.realm').unlink()
            shutil.copy(root / SECOND_USER / preferences, target / preferences)
        rows, messages, sources = self._read(change)
        snapshot = [row for row in rows if row[-1] == '0 (rollback snapshot 77)']
        self.assertTrue(snapshot, messages)
        roles = {row[6] for row in snapshot}
        self.assertIn('Payer', roles)
        for row in snapshot:
            self.assertEqual(row[6] == 'Payer', row[8] == 'asha.synth@upi')
        self.assertIn(f'{FIRST_USER}/{preferences}', sources)
        self.assertNotIn(f'Dump/data/misc_ce/0/rollback/77/in.org.npci.upiapp/{preferences}', sources)

    def test_a_key_without_a_upi_id_leaves_the_role_blank(self):
        def change(root):
            path = root / FIRST_USER / 'shared_prefs/BHIMPreferences.xml'
            text = path.read_text(encoding='utf-8')
            path.write_text(text.replace('name="vpa"', 'name="other"'), encoding='utf-8')
        rows, _messages = self._run(change)
        self.assertEqual({row[6] for row in rows if row[-1] == '0'}, {''})


class TestBhimText(unittest.TestCase):
    def test_half_a_surrogate_pair_can_be_written_out(self):
        for value in ('cut \ud83d', {'a': 'cut \ud83d'}, ['\udc00']):
            with self.subTest(value=value):
                bhim._text(value).encode('utf-8')

    def test_no_notes_field_holds_a_template_token(self):
        for block in bhim.__artifacts_v2__.values():
            self.assertNotIn('PLACEHOLDER', block['notes'] + block['description'])
            self.assertNotIn('{', block['notes'])


if __name__ == '__main__':
    unittest.main()
