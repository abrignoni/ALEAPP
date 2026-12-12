"""Check Android administrator registrations and profile owners using invented values."""
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import deviceAdmins as module

POLICIES_0 = (b'<?xml version="1.0" encoding="utf-8"?>\n<policies setup-complete="true">'
              b'<admin name="com.example.mdm/.AdminReceiver"><policies flags="17" /></admin>'
              b'<admin name="com.example.find/com.example.find.Receiver" /></policies>')
POLICIES_10 = b'<policies><admin name="com.example.work/.Admin" /></policies>'
PROFILE_10 = b'<root><profile-owner package="com.example.work" name="" component="com.example.work/.Admin" /></root>'


class DeviceAdminsTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, data):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return str(path)

    def _run(self, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return module.deviceAdmins.__wrapped__(context)

    def test_the_patterns(self):
        patterns = module.__artifacts_v2__['deviceAdmins']['paths']
        for path in ('x/data/system/device_policies.xml', 'x/data/system/users/10/device_policies.xml',
                     'x/data/system/users/10/profile_owner.xml'):
            self.assertTrue(any(fnmatch.fnmatch(path, p) for p in patterns), path)
        for path in ('x/data/system/device_policies.xml.bak', 'x/data/system/users/10/profile_owner.xml.tmp'):
            self.assertFalse(any(fnmatch.fnmatch(path, p) for p in patterns), path)

    def test_admins_and_owners_per_user(self):
        policies = self._file('data/system/device_policies.xml', POLICIES_0)
        work = self._file('data/system/users/10/device_policies.xml', POLICIES_10)
        profile = self._file('data/system/users/10/profile_owner.xml', PROFILE_10)
        empty = self._file('data/system/users/11/device_policies.xml', b'<policies setup-complete="true" />')
        headers, rows, source = self._run([policies, policies, work, profile, empty])
        self.assertEqual(headers, ('Android User', 'Role', 'Package', 'Admin Component'))
        self.assertEqual(rows, [
            ('0', 'device admin', 'com.example.mdm', 'com.example.mdm/.AdminReceiver'),
            ('0', 'device admin', 'com.example.find', 'com.example.find/com.example.find.Receiver'),
            ('10', 'device admin', 'com.example.work', 'com.example.work/.Admin'),
            ('10', 'profile owner', 'com.example.work', 'com.example.work/.Admin')])
        self.assertEqual(source.split('\n'), [policies, work, profile, empty])

    def test_windows_path_and_ordinary_mirror_folder(self):
        path = self._file('data/system/users/10/device_policies.xml', POLICIES_10)
        for prefix, separator in (('case', '\\'), ('mirror', '/')):
            relative = separator.join((prefix, 'data', 'system', 'users', '10', 'device_policies.xml'))
            context = SimpleNamespace(get_files_found=lambda: [path], get_relative_path=lambda _, value=relative: value)
            with self.subTest(relative=relative):
                _, rows, _ = module.deviceAdmins.__wrapped__(context)
                self.assertEqual(rows, [('10', 'device admin', 'com.example.work', 'com.example.work/.Admin')])

    def test_invalid_path_and_unrelated_elements(self):
        files = [
            self._file('data/system/users/10/backup/device_policies.xml', POLICIES_10),
            self._file('data/system/users/other/profile_owner.xml', PROFILE_10),
            self._file('data/system/device_policies.xml', b'<other><admin name="x/.A"/></other>'),
            self._file('data/system/users/7/device_policies.xml',
                       b'<policies><group><admin name="x/.A"/></group></policies>'),
            self._file('data/system/users/8/profile_owner.xml', b'<root><device-owner component="x/.A"/></root>'),
        ]
        _, rows, _ = self._run(files)
        self.assertEqual(rows, [])

    def test_truncated_abx_keeps_other_user(self):
        bad = self._file('data/system/device_policies.xml', b'ABX\x00\x10')
        good = self._file('data/system/users/10/device_policies.xml', POLICIES_10)
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, sources = self._run([bad, good])
        self.assertEqual(len(rows), 1)
        self.assertEqual(sources, good)
        self.assertIn('data/system/device_policies.xml', log.call_args.args[0])

    def test_a_file_that_is_not_xml_is_logged_by_its_error_type(self):
        bad = self._file('data/system/device_policies.xml', b'not xml <')
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run([bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertEqual(sum('not read: ParseError' in str(call) for call in log.call_args_list), 1)


if __name__ == '__main__':
    unittest.main()
