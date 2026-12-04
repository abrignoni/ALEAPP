"""deviceAdmins lists device admins, the device owner and profile owners per user.

The files follow the AOSP element and attribute names with invented values, so no value comes from an
extraction. The cases are the path patterns (with a decoy), admins of user 0 and of user 10, a device owner
whose user comes from device-owner-context, a profile owner of user 10, the same file passed twice (read
once), a Magisk mirror copy (skipped), a policies file with no admin (left out of the source paths) and a
file that is not XML (logged by its error type).
"""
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
OWNERS = (b'<root><device-owner package="com.example.mdm" name="" component="com.example.mdm/.AdminReceiver" />'
          b'<device-owner-context userId="0" /></root>')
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
                     'x/data/system/device_owner_2.xml', 'x/data/system/users/10/profile_owner.xml'):
            self.assertTrue(any(fnmatch.fnmatch(path, p) for p in patterns), path)
        for path in ('x/data/system/device_policies.xml.bak', 'x/data/system/users/10/profile_owner.xml.tmp'):
            self.assertFalse(any(fnmatch.fnmatch(path, p) for p in patterns), path)

    def test_admins_and_owners_per_user(self):
        policies = self._file('data/system/device_policies.xml', POLICIES_0)
        work = self._file('data/system/users/10/device_policies.xml', POLICIES_10)
        owners = self._file('data/system/device_owner_2.xml', OWNERS)
        profile = self._file('data/system/users/10/profile_owner.xml', PROFILE_10)
        mirror = self._file('data/adb/magisk/mirror/data/system/device_policies.xml', POLICIES_0)
        empty = self._file('data/system/users/11/device_policies.xml', b'<policies setup-complete="true" />')
        headers, rows, source = self._run([policies, policies, work, owners, profile, mirror, empty])
        self.assertEqual(headers, ('Android User', 'Role', 'Package', 'Admin Component'))
        self.assertEqual(rows, [
            ('0', 'device admin', 'com.example.mdm', 'com.example.mdm/.AdminReceiver'),
            ('0', 'device admin', 'com.example.find', 'com.example.find/com.example.find.Receiver'),
            ('10', 'device admin', 'com.example.work', 'com.example.work/.Admin'),
            ('0', 'device owner', 'com.example.mdm', 'com.example.mdm/.AdminReceiver'),
            ('10', 'profile owner', 'com.example.work', 'com.example.work/.Admin')])
        self.assertEqual(source.split('\n'), [policies, work, owners, profile])

    def test_a_file_that_is_not_xml_is_logged_by_its_error_type(self):
        bad = self._file('data/system/device_policies.xml', b'not xml <')
        with mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = self._run([bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertEqual(sum('not read: ParseError' in str(call) for call in log.call_args_list), 1)


if __name__ == '__main__':
    unittest.main()
