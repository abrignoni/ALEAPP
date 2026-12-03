"""settingsSecure reports each setting of settings_secure.xml with its package attribute.

The files have the element layout of the public images' files (id, name, value, package,
defaultValue, defaultSysSet) and invented values. The cases are two
Android users, a Magisk mirror copy (skipped), a folder that is not a user id (skipped), a setting
without a package attribute, and the Bluetooth name and address still sent to the device information.
"""
import fnmatch
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import settingsSecure as module

USER_0 = '''<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<settings version="34">
  <setting id="1" name="android_id" value="0123456789abcdef" package="android" defaultValue="0123456789abcdef" defaultSysSet="true" />
  <setting id="2" name="bluetooth_name" value="Phone" package="com.android.bluetooth" />
  <setting id="3" name="bluetooth_address" value="00:11:22:33:44:55" package="com.android.bluetooth" />
  <setting id="4" name="default_input_method" value="com.example.ime/.Ime" package="com.android.settings" />
  <setting id="5" name="enabled_accessibility_services" value="com.example.a11y/.Service" />
</settings>
'''
USER_10 = '''<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<settings version="34">
  <setting id="1" name="mock_location" value="0" package="android" />
</settings>
'''


class SettingsSecure(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def write(self, relative, text):
        path = self.root.joinpath(*relative.split('/'))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return str(path)

    def test_each_setting_is_a_row_with_its_package(self):
        files = [self.write('data/system/users/0/settings_secure.xml', USER_0),
                 self.write('data/system/users/10/settings_secure.xml', USER_10),
                 self.write('mirror/data/system/users/0/settings_secure.xml', USER_10),
                 self.write('data/system/users/backup/settings_secure.xml', USER_10)]
        context = SimpleNamespace(get_files_found=lambda: files)
        with mock.patch.object(module, 'logdevinfo') as devinfo:
            headers, rows, source = module.get_settingsSecure.__wrapped__(context)

        self.assertEqual(headers, ('User', 'Name', 'Value', 'Package'))
        self.assertEqual(rows, [
            ('0', 'android_id', '0123456789abcdef', 'android'),
            ('0', 'bluetooth_name', 'Phone', 'com.android.bluetooth'),
            ('0', 'bluetooth_address', '00:11:22:33:44:55', 'com.android.bluetooth'),
            ('0', 'default_input_method', 'com.example.ime/.Ime', 'com.android.settings'),
            ('0', 'enabled_accessibility_services', 'com.example.a11y/.Service', None),
            ('10', 'mock_location', '0', 'android'),
        ])
        self.assertEqual(source, '\n'.join(files[:2]))
        self.assertEqual([call.args[0] for call in devinfo.call_args_list],
                         ['<b>Bluetooth name: </b>Phone', '<b>Bluetooth address: </b>00:11:22:33:44:55'])


    def test_the_path_pattern(self):
        pattern = module.__artifacts_v2__['get_settingsSecure']['paths'][0]
        self.assertTrue(fnmatch.fnmatch((self.root / 'data/system/users/0/settings_secure.xml').as_posix(), pattern))
        self.assertFalse(fnmatch.fnmatch((self.root / 'data/system/users/0/settings_system.xml').as_posix(), pattern))


if __name__ == '__main__':
    unittest.main()
