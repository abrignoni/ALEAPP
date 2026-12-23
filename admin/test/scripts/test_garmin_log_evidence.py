"""Line evidence retains file/user identity, repeats, endings and invalid bytes."""
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from scripts.artifacts import GarminLog as garmin
from admin.test.scripts.test_history_doclist_all_sources import Context


FIRST = (b'ordinary line\n'
         b'access_token: "first:https://example.test/a==",\r\n'
         b'access_token: "first:https://example.test/a==",\r\n'
         b'Authorization: access_token=a==, refresh_token=b=c\n'
         b'Authorization: access_token=later==, id_token=next\n'
         b'refresh_token without colon or equals\n'
         b'access_token: invalid \xff\\xff <log>\n'
         b'ACCESS_TOKEN: ignored\n')
SECOND = b'expires_in: 3600\nAuthorization: token_type=Bearer, id_token=other=='


def create_log_fixture(root, edge=False):
    root = Path(root)
    sources = [(root/'A/data/data/com.garmin.android.apps.connectmobile/files/logs/app.log', FIRST),
               (root/'A/data/data/com.garmin.android.apps.connectmobile/files/logs/app.log.1', SECOND),
               (root/'A/data/user/10/com.garmin.android.apps.connectmobile/files/logs/app.log', SECOND)]
    files = []
    for path, content in sources:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        files.append(path)
    original = sources[0][0]
    for view in ['A/data/user/0', 'A/data_mirror/data_ce/null/0']:
        alias = root/view/'com.garmin.android.apps.connectmobile/files/logs/app.log'
        alias.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(original, alias)
        files.append(alias)
    if edge:
        files.append(root/'missing/app.log')
    return files


class TestGarminLogEvidence(unittest.TestCase):
    def test_sources_repeats_full_values_and_encoding_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            files = create_log_fixture(directory)
            headers, rows, sources = garmin.get_log.__wrapped__(Context(directory, list(reversed(files))))
            self.assertEqual(len(rows), 10)
            self.assertEqual(rows, garmin.get_log.__wrapped__(Context(directory, files))[1])
            self.assertEqual(len(sources.splitlines()), 3)
            self.assertEqual(headers[0], 'Line Number')
            self.assertEqual(headers[-2:], ('Android User', 'Log File Name'))
            self.assertEqual([r[0] for r in rows[:6]], [2, 3, 4, 5, 6, 7])
            self.assertEqual(rows[0][2], rows[1][2])
            self.assertEqual(rows[0][2], 'access_token: "first:https://example.test/a==",\r\n')
            self.assertEqual(rows[2][1], 'access_token, refresh_token, Authorization')
            self.assertEqual(rows[3][1], 'access_token, id_token, Authorization')
            self.assertIn('Invalid UTF-8', rows[5][4])
            self.assertEqual(rows[5][2], 'access_token: invalid \\xff\\xff <log>\n')
            self.assertNotEqual(bytes.fromhex(rows[5][3]), rows[5][2].encode())
            # Source File column is gone; verify the hex bytes against the file the
            # (Log File Name, Android User) pair identifies, which also checks those columns.
            content = {('app.log', '0'): FIRST, ('app.log.1', '0'): SECOND, ('app.log', '10'): SECOND}
            self.assertEqual({(r[-1], r[-2]) for r in rows}, set(content))
            for row in rows:
                original = content[(row[-1], row[-2])].splitlines(keepends=True)
                self.assertEqual(bytes.fromhex(row[3]), original[row[0]-1])
            self.assertFalse(rows[-1][2].endswith('\n'))
            staged = Path(directory)/'mirror-staged/user/0'
            shutil.copytree(Path(directory)/'A', staged/'A')
            staged_files = [staged/p.relative_to(directory) for p in files]
            self.assertEqual(garmin.get_log.__wrapped__(Context(staged, staged_files))[1], rows)


    def test_redacts_long_token_values_in_both_columns(self):
        secret_bearer = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.PAYLOADPAYLOADPAYLOAD.SIGSIGSIGSIG'
        secret_at = 'AAAABBBBCCCCDDDDEEEEFFFF0123456789'
        secret_json = 'eyJjsonFormTokenValue9876543210abc'
        # an OAuth 1.0 Authorization header, the shape seen on the corpus
        oauth_token = 'OAUTHTOKENVALUE0123456789abcdef'
        oauth_sig = 'cBXLbeZ9Sig0mdQ%3D'
        oauth = (f'Authorization: OAuth oauth_consumer_key="CONSUMERKEY0123456789", '
                 f'oauth_nonce="noncevalue123", oauth_signature="{oauth_sig}", '
                 f'oauth_signature_method="HMAC-SHA1", oauth_timestamp="1234567890", '
                 f'oauth_token="{oauth_token}", oauth_version="1.0"')
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory, 'A/data/data/com.garmin.android.apps.connectmobile/files/logs/app.log')
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes((f'Authorization: Bearer {secret_bearer}\n'
                           f'access_token={secret_at}, token_type=Bearer, expires_in=3600\n'
                           f'response {{"access_token":"{secret_json}","token_type":"Bearer"}}\n'
                           f'{oauth}\n').encode())
            rows = garmin.get_log.__wrapped__(Context(directory, [p]))[1]
            self.assertEqual(len(rows), 4)
            text = '\n'.join(r[2] for r in rows)
            hexblob = ''.join(r[3] for r in rows)
            for secret in (secret_bearer, secret_at, secret_json, oauth_token, oauth_sig):
                self.assertNotIn(secret, text)
                self.assertNotIn(secret.encode().hex(), hexblob)
            self.assertIn('Authorization: Bearer <redacted>', rows[0][2])
            self.assertIn('access_token=<redacted>', rows[1][2])
            # a type word and a small integer are not secrets and are left intact
            self.assertIn('token_type=Bearer', rows[1][2])
            self.assertIn('expires_in=3600', rows[1][2])
            # JSON "access_token":"value" form is caught too
            self.assertIn('"access_token":"<redacted>"', rows[2][2])
            # OAuth: token/signature/consumer_key redacted, timestamp and nonce preserved
            self.assertIn('oauth_token="<redacted>"', rows[3][2])
            self.assertIn('oauth_signature="<redacted>"', rows[3][2])
            self.assertIn('oauth_consumer_key="<redacted>"', rows[3][2])
            self.assertIn('oauth_timestamp="1234567890"', rows[3][2])
            self.assertIn('oauth_nonce="noncevalue123"', rows[3][2])

    def test_empty_mirror_only_and_read_error_continue(self):
        with tempfile.TemporaryDirectory() as directory:
            files = create_log_fixture(directory, edge=True)
            self.assertEqual(garmin.get_log.__wrapped__(Context(directory, []))[1], [])
            mirror = [p for p in files if 'data_mirror/' in str(p)]
            self.assertEqual(len(garmin.get_log.__wrapped__(Context(directory, mirror))[1]), 6)
            with patch.object(garmin, 'logfunc') as logs:
                self.assertEqual(len(garmin.get_log.__wrapped__(Context(directory, files))[1]), 10)
            self.assertTrue(any('missing/app.log' in str(c) for c in logs.call_args_list))


if __name__ == '__main__':
    unittest.main()
