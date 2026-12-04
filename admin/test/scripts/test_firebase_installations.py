"""firebaseInstallations reads the PersistedInstallation.<app name>+<app id>.json files.

The structure of the files is copied from the public images in sample_data and from private samples:
the base64 file name, the six keys of a registered installation, a JWT AuthToken with the appId, exp,
fid and projectNumber claims, and a registration error with FisError and no token. Every value is
replaced with an example value. The cases are the path pattern, the owner's file under /data/data and
/data/user/0 (one row), a second Android user under /data/user/10 (its own row), a second app, a
registration error, the Garmin Connect copy, a creation time that is not a number, a file at the top of
the input (no package taken from the staged folder) and files that are not a JSON object (logged, no row,
not among the source paths).
"""
import base64
import fnmatch
import json
import pathlib
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import firebaseInstallations


def b64(text):
    return base64.urlsafe_b64encode(text.encode()).decode().rstrip('=')


APP_ID = '1:123456789012:android:0123456789abcdef'
NAME = f'PersistedInstallation.{b64("[DEFAULT]")}+{b64(APP_ID)}.json'


def jwt(claims):
    return '.'.join((b64('{"alg":"ES256","typ":"JWT"}'), b64(json.dumps(claims)), 'c2lnbmF0dXJl'))


def registered(fid, created=1_700_000_000):
    claims = {'appId': APP_ID, 'exp': created + 604_801, 'fid': fid, 'projectNumber': 123456789012}
    return {'Fid': fid, 'Status': 3, 'AuthToken': jwt(claims), 'RefreshToken': '3_AS3qfwExampleRefresh',
            'TokenCreationEpochInSecs': created, 'ExpiresInSecs': 604800}


def utc(*parts):
    return datetime(*parts, tzinfo=timezone.utc)


class FirebaseInstallationsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, prefix, package, content):
        path = self.root / prefix / package / 'files' / NAME
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding='utf-8')
        return str(path)

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return firebaseInstallations.firebaseInstallations.__wrapped__(context)

    def test_the_path_pattern(self):
        patterns = firebaseInstallations.__artifacts_v2__['firebaseInstallations']['paths']
        for path, expected in ((f'/x/data/data/com.example.one/files/{NAME}', True),
                               (f'/x/data/user/10/com.example.one/files/{NAME}', True),
                               ('/x/data/data/com.example.one/files/PersistedInstallation.json.bak', False),
                               ('/x/data/data/com.example.one/files/Installation.json', False)):
            self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)

    def test_one_row_per_file_and_user_with_the_owner_views_read_once(self):
        owner = registered('cExampleFid0000000001')
        paths = [self._file('data/data', 'com.example.one', owner),
                 self._file('data/user/0', 'com.example.one', owner),
                 self._file('data/user/10', 'com.example.one', registered('cExampleFid0000000002')),
                 self._file('data/data', 'com.example.two',
                            {'Fid': 'cExampleFid0000000003', 'Status': 4, 'TokenCreationEpochInSecs': 0,
                             'ExpiresInSecs': 0, 'FisError': 'BAD CONFIG'}),
                 self._file('data/data', 'com.garmin.android.apps.connectmobile', registered('cExampleFid0000000004'))]

        headers, rows, source = self._run(paths)

        self.assertEqual(headers, (('Token Created', 'datetime'), 'Android User', ('Token Expires (server)', 'datetime'),
                                   'Package', 'Firebase App Name', 'Firebase App ID', 'Installation ID',
                                   'Status (as stored)', 'Registration Error', 'Expires In (seconds)'))
        self.assertEqual(sorted((row[1], row[3], row[6]) for row in rows),
                         [('0', 'com.example.one', 'cExampleFid0000000001'),
                          ('0', 'com.example.two', 'cExampleFid0000000003'),
                          ('0', 'com.garmin.android.apps.connectmobile', 'cExampleFid0000000004'),
                          ('10', 'com.example.one', 'cExampleFid0000000002')])
        row = next(row for row in rows if row[6] == 'cExampleFid0000000001')
        self.assertEqual((row[0], row[2]), (utc(2023, 11, 14, 22, 13, 20), utc(2023, 11, 21, 22, 13, 21)))
        self.assertEqual(row[4:6], ('[DEFAULT]', APP_ID))
        self.assertEqual(row[7:], (3, '', 604800))
        self.assertNotIn('3_AS3qfwExampleRefresh', row)
        error = next(row for row in rows if row[6] == 'cExampleFid0000000003')
        self.assertEqual((error[0], error[2]), ('', ''))
        self.assertEqual(error[7:], (4, 'BAD CONFIG', 0))
        self.assertEqual(sorted(source.split('\n')), sorted([paths[0], paths[2], paths[3], paths[4]]))

    def test_a_creation_time_that_is_not_a_number_is_blank_and_logged(self):
        text = self._file('data/data', 'com.example.text', dict(registered('cExampleFid0000000006'),
                                                                 TokenCreationEpochInSecs='soon'))
        huge = self._file('data/data', 'com.example.huge', dict(registered('cExampleFid0000000007'),
                                                                 TokenCreationEpochInSecs=float('inf')))
        with mock.patch.object(firebaseInstallations, 'logfunc') as log:
            _, rows, _ = self._run([text, huge])
        self.assertEqual(sorted((row[6], row[0]) for row in rows),
                         [('cExampleFid0000000006', ''), ('cExampleFid0000000007', '')])
        self.assertEqual(sum('not a usable Unix time' in str(call) for call in log.call_args_list), 2)

    def test_booleans_and_deep_nesting_are_handled(self):
        false = self._file('data/data', 'com.example.false', dict(registered('cExampleFid0000000010'),
                                                                   TokenCreationEpochInSecs=False))
        deep = self._file('data/data', 'com.example.deep', '[' * 200000)
        segment = base64.urlsafe_b64encode(('[' * 200000).encode()).decode().rstrip('=')
        token = self._file('data/data', 'com.example.token', dict(registered('cExampleFid0000000011'),
                                                                   AuthToken=f'a.{segment}.c'))
        with mock.patch.object(firebaseInstallations, 'logfunc') as log:
            _, rows, _ = self._run([false, deep, token])
        self.assertEqual({row[6]: (row[0] == '', row[2] == '') for row in rows},
                         {'cExampleFid0000000010': (True, False), 'cExampleFid0000000011': (False, True)})
        self.assertEqual(sum('not a usable Unix time' in str(call) for call in log.call_args_list), 1)
        self.assertEqual(sum('RecursionError' in str(call) for call in log.call_args_list), 1)

    def test_a_token_that_is_not_three_non_empty_segments_gives_no_expiry(self):
        good = registered('cExampleFid0000000009')
        claims = jwt({'exp': 1_700_604_801}).split('.')[1]
        paths = []
        for i, token in enumerate((f'x.{claims}', f'a.{claims}.c.d', f'a.{claims}.', jwt({'exp': 1_700_604_801}))):
            paths.append(self._file(f'data/user/{i + 10}', 'com.example.seg', dict(good, AuthToken=token)))
        _, rows, _ = self._run(paths)
        self.assertEqual([bool(row[2]) for row in sorted(rows, key=lambda r: r[1])], [False, False, False, True])

    def test_a_payload_that_is_raw_json_gives_no_expiry(self):
        token = '.'.join(('c', json.dumps({'exp': 1_700_604_801}), 'c2ln'))
        path = self._file('data/data', 'com.example.raw', dict(registered('cExampleFid0000000011'), AuthToken=token))
        _, rows, _ = self._run([path])
        self.assertEqual([row[2] for row in rows], [''])

    def test_the_package_comes_from_the_evidence_path(self):
        path = self.root / 'files' / NAME
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(registered('cExampleFid0000000008')), encoding='utf-8')
        _, rows, _ = self._run([str(path)])
        self.assertEqual([row[3] for row in rows], [''])

    def test_a_file_that_is_not_a_json_object_is_logged_and_gives_no_row(self):
        bad = self._file('data/data', 'com.example.bad', '{not json')
        listed = self._file('data/user/10', 'com.example.bad', '[1, 2]')
        good = self._file('data/data', 'com.example.good', registered('cExampleFid0000000005'))
        with mock.patch.object(firebaseInstallations, 'logfunc') as log:
            _, rows, source = self._run([bad, listed, good])
        self.assertEqual([row[6] for row in rows], ['cExampleFid0000000005'])
        self.assertEqual(source, good)
        messages = [str(call) for call in log.call_args_list]
        self.assertEqual(sum('not read' in message for message in messages), 2)
        self.assertFalse(any(str(self.root) in message for message in messages))


if __name__ == '__main__':
    unittest.main()
