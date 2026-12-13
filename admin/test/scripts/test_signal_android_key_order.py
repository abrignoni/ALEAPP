"""Signal opens its database with its own Android user's secrets.json key first,
and tries the other entries only when that key does not authenticate it.

The secrets.json entries copy the structure seen on a private sample (app, script_title, user_id and
script_output: one payload holding the "sqlite db key", one the "signal attachment key" with its
classicCipherKey, classicMacKey and modernKey); every value is made up and the decryption is mocked."""
import json
import pathlib
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from scripts.artifacts import signalAndroid as sig

DATABASE = 'org.thoughtcrime.securesms/databases/signal.db'


class SignalKeyOrder(unittest.TestCase):
    def setUp(self):
        sig._decrypted_cache.clear()  # pylint: disable=protected-access
        sig._secrets_cache.clear()  # pylint: disable=protected-access
        sig._container_keys.clear()  # pylint: disable=protected-access
        self.tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.root = pathlib.Path(self.tmp.name)
        self.tried = []

    def tearDown(self):
        self.tmp.cleanup()

    def _open(self, entries, right, folder, name='signal.db'):
        secrets = self.root / 'extra/Secrets/secrets.json'
        secrets.parent.mkdir(parents=True)
        secrets.write_text(json.dumps([
            {'app': sig.SIGNAL_PACKAGE, 'user_id': user, 'script_title': 'Example keys',
             'script_output': [{'payload': {'sqlite db key': key}},
                               {'payload': {'signal attachment key': {
                                   'classicCipherKey': 'Yw==', 'classicMacKey': 'ZA==', 'modernKey': att}}}]}
            for user, key, att in entries]), encoding='utf-8')
        database = str(self.root / folder / DATABASE.replace('signal.db', name))
        files = [str(secrets), database]
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())

        def fake(_path, key, _out, **_kwargs):
            self.tried.append(key)
            return (5, 5) if key == right else (5, 0)

        with patch.object(sig, 'decrypt_sqlcipher_db', side_effect=fake), patch.object(sig, 'logfunc'):
            return context, database, sig._decrypted_database(context, database)  # pylint: disable=protected-access

    def test_own_key_first_and_only(self):
        _, _, out = self._open([(10, 'k10', 'YQ=='), (0, 'k0', 'Yg==')], 'k0', 'data/data')
        self.assertTrue(out)
        self.assertEqual(self.tried, ['k0'])

    def test_other_entry_only_when_own_fails(self):
        context, database, out = self._open([(0, 'k0', 'YQ=='), (10, 'k10', 'Yg==')], 'k10', 'data/data')
        self.assertTrue(out)
        self.assertEqual(self.tried, ['k0', 'k10'])
        # the attachment key is the one stored with the database key that worked
        self.assertEqual(sig._modern_key(context, database), b'b')  # pylint: disable=protected-access

    def test_no_media_when_the_database_belongs_to_a_different_entry_without_an_attachment_key(self):
        context, database, out = self._open([(0, 'k0', 'YQ=='), (10, 'k10', None)], 'k10', 'data/data')
        self.assertTrue(out)
        self.assertIsNone(sig._modern_key(context, database))  # pylint: disable=protected-access

    def test_separate_entries_for_the_same_user_keep_the_attachment_mapping(self):
        context, database, out = self._open([(0, 'k0', None), (0, None, 'YQ==')], 'k0', 'data/data')
        self.assertTrue(out)
        self.assertEqual(sig._modern_key(context, database), b'a')  # pylint: disable=protected-access

    def test_failed_entry_for_the_same_user_cannot_supply_media(self):
        context, database, out = self._open([(0, 'stale', 'YQ=='), (0, 'k0', None)], 'k0', 'data/data')
        self.assertTrue(out)
        self.assertIsNone(sig._modern_key(context, database))  # pylint: disable=protected-access

    def test_conflicting_separate_entries_leave_media_unavailable(self):
        context, database, out = self._open([(0, 'k0', None), (0, None, 'YQ=='), (0, None, 'Yg==')],
                                            'k0', 'data/data')
        self.assertTrue(out)
        self.assertIsNone(sig._modern_key(context, database))  # pylint: disable=protected-access

    def test_second_user_database(self):
        _, _, out = self._open([(0, 'k0', 'YQ=='), (10, 'k10', 'Yg==')], 'k10', 'data/user/10')
        self.assertTrue(out)
        self.assertEqual(self.tried, ['k10'])

    def test_attachments_never_use_another_users_key(self):
        # No key opened anything for user 0's directory: its own user's attachment key, never user 10's.
        context, database, out = self._open([(10, 'k10', 'Yg==')], 'none', 'data/data')
        self.assertIsNone(out)
        self.assertIsNone(sig._modern_key(context, database))  # pylint: disable=protected-access

    def test_key_value_store_does_not_set_the_attachment_key(self):
        context, database, out = self._open([(0, 'k0', 'YQ=='), (10, 'k10', 'Yg==')], 'k10', 'data/data',
                                            'signal-key-value.db')
        self.assertTrue(out)
        self.assertEqual(sig._container_keys, {})  # pylint: disable=protected-access
        self.assertEqual(sig._modern_key(context, database), b'a')  # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
