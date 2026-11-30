"""A Facebook app store key naming a media bank file that is in the Messenger sandbox."""
from pathlib import Path
import base64
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from scripts.artifacts import FacebookMessenger as messenger
from admin.test.scripts.test_messenger_evidence_scope import build_client_store, run, _hash_name

PREVIEW = b'preview bytes'
VALUE = _hash_name(PREVIEW)
PERSISTED = f'media_bank/AdvancedCrypto/42/persistent/prev.{VALUE}.jpg'
KATANA_DB = 'A/data/data/com.facebook.katana/app_mib_msys/v2/42'
ORCA = 'A/data/data/com.facebook.orca'
MEDIA = 'files/bankAndEcho/media_bank/AdvancedCrypto/42/persistent'


def _add_attachment(folder, store_key=False, transport=False):
    db = sqlite3.connect(Path(folder)/'msys_database_42')
    db.execute("INSERT INTO client_attachments VALUES(5,1,7,NULL,NULL,NULL,'p',0)")
    if store_key:
        db.execute("INSERT INTO client_attachment_store_keys VALUES(5,'p',?)", (PERSISTED,))
    if transport:
        db.execute('CREATE TABLE advanced_crypto_transport_attachments('
                   'pk, client_attachment_pk, plaintext_hash)')
        db.execute('INSERT INTO advanced_crypto_transport_attachments VALUES(1,5,?)',
                   (base64.urlsafe_b64decode(VALUE + '='),))
    db.commit()
    db.close()


def _media(root, container):
    folder = Path(root)/container/MEDIA
    folder.mkdir(parents=True, exist_ok=True)
    (folder/f'prev.{VALUE}.jpg').write_bytes(PREVIEW)
    return folder/f'prev.{VALUE}.jpg'


def _fixture(root, orca_store=True):
    """Katana holds the store key, orca holds the file (and, optionally, a store with only
    the recorded hash). A second user and a decoy package hold the same file path."""
    root = Path(root)
    message = [(1, 3, 1700000000000, 8, 'link', None, 1700000000000)]
    build_client_store(root/KATANA_DB, message)
    _add_attachment(root/KATANA_DB, store_key=True)
    if orca_store:
        build_client_store(root/ORCA/'databases', message)
        _add_attachment(root/ORCA/'databases', transport=True)
    found = _media(root, ORCA)
    _media(root, 'A/data/user/10/com.facebook.orca')
    _media(root, 'A/data/data/com.example.decoy')
    return [p for p in root.rglob('*') if p.is_file()], found


def _run(root, files, key):
    with patch.object(messenger, 'check_in_media', side_effect=lambda path, _name: 'media:' + str(path)):
        headers, rows = run(root, files, key)
    return headers, [dict(zip(headers, row)) for row in rows]


class TestSiblingStoreKeys(unittest.TestCase):
    def test_katana_key_links_the_orca_file_and_keeps_the_path(self):
        with tempfile.TemporaryDirectory() as directory:
            files, found = _fixture(directory)
            _headers, rows = _run(directory, files, 'get_fb_msys_client_chats')
            # the two copies of one message merge, taking the copy with file and path
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['Attachment'], 'media:' + str(found))
            self.assertEqual(rows[0]['Attachment Persisted Path'], PERSISTED)
            self.assertIn('; ', rows[0]['Source File'])

    def test_katana_alone_links_the_orca_file(self):
        with tempfile.TemporaryDirectory() as directory:
            files, found = _fixture(directory, orca_store=False)
            _headers, rows = _run(directory, files, 'get_fb_msys_client_chats')
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['Attachment'], 'media:' + str(found))
            self.assertEqual(rows[0]['Attachment Persisted Path'], PERSISTED)

    def test_the_own_container_file_wins(self):
        with tempfile.TemporaryDirectory() as directory:
            files, _found = _fixture(directory, orca_store=False)
            own = _media(directory, 'A/data/data/com.facebook.katana')
            _headers, rows = _run(directory, files + [own], 'get_fb_msys_client_chats')
            self.assertEqual(rows[0]['Attachment'], 'media:' + str(own))

    def test_no_sibling_in_the_same_user_links_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            files, found = _fixture(directory, orca_store=False)
            # without the user 0 Messenger file only the user 10 and decoy copies remain
            files = [f for f in files if f != found]
            _headers, rows = _run(directory, files, 'get_fb_msys_client_chats')
            self.assertEqual(rows[0]['Attachment'], '')
            self.assertEqual(rows[0]['Attachment Persisted Path'], PERSISTED)

    def test_media_bank_names_the_other_app_store(self):
        with tempfile.TemporaryDirectory() as directory:
            files, found = _fixture(directory)
            _headers, rows = _run(directory, files, 'facebook_messenger_media_bank')
            # three files, one each in orca user 0, orca user 10 and the decoy
            self.assertEqual(len(rows), 4)
            linked = [r for r in rows if r['Linked By']]
            self.assertEqual(sorted(r['Linked By'] for r in linked), [
                'advanced_crypto_transport_attachments plaintext_hash',
                'store key persisted_path, other app sandbox'])
            self.assertTrue(all(r['Source File'].startswith(
                str(found.relative_to(directory))) for r in linked))
            sibling = next(r for r in linked if 'other app' in r['Linked By'])
            self.assertTrue(sibling['Source File'].endswith(f'{KATANA_DB}/msys_database_42'))
            self.assertEqual(sum(not r['Linked By'] for r in rows), 2)

    def test_media_bank_skips_the_sibling_when_its_own_container_has_the_file(self):
        with tempfile.TemporaryDirectory() as directory:
            files, _found = _fixture(directory)
            own = _media(directory, 'A/data/data/com.facebook.katana')
            _headers, rows = _run(directory, files + [own], 'facebook_messenger_media_bank')
            self.assertFalse(any('other app' in r['Linked By'] for r in rows))
            katana = next(r for r in rows if r['Source File'].startswith('A/data/data/com.facebook.katana/files'))
            self.assertEqual(katana['Linked By'], 'store key persisted_path')


if __name__ == '__main__':
    unittest.main()
