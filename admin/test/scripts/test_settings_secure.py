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
import time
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


# A value and a defaultValue holding JSON with unescaped double quotes, as on one Android 13 image,
# settings whose value cannot be told apart from an attribute name (a repeated name, and a value
# followed by text shaped like its Base64 form), two that give no row (no id, and a name holding
# a quote in an element that cannot be cut), a valid value holding '/>', and a second root
# element after the settings element. Values are invented.
UNESCAPED = (
    '<?xml version="1.0" encoding="UTF-8" ?>\n'
    '<settings version="210">'
    '<setting id="1" name="first_setting" value="1" package="android" defaultValue="1" defaultSysSet="true" />'
    '<setting id="2" name="json_setting" value="{"list":[{"pkg":"com.example.app","n":-1}],"v":2}" '
    'package="com.example.settings" defaultValue="{"list":[],"v":1}" defaultSysSet="true" preserve_in_restore="true"/>'
    '<setting id="3" name="ambiguous_setting" value="a" name="b" package="com.example.other" />'
    '<setting id="4" name="last_setting" value="x &amp; y" package="android" />'
    '<setting id="5" name="slash_setting" value="a/>b" package="android" />'
    '<setting id="6" name="base64_shaped" value="a" valueBase64="b"" package="android" />'
    '<setting name="no_id" value="a"b" package="android" />'
    '<setting id="8" name="quote"d_name" value="a" valueBase64="b" package="android" />'
    '</settings><namespaceHashes />'
)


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


    def test_a_file_with_unescaped_quotes_keeps_every_setting(self):
        files = [self.write('data/system/users/0/settings_secure.xml', UNESCAPED)]
        context = SimpleNamespace(get_files_found=lambda: files)
        with mock.patch.object(module, 'logdevinfo'), mock.patch.object(module, 'logfunc') as log:
            _headers, rows, source = module.get_settingsSecure.__wrapped__(context)

        self.assertEqual(rows, [
            ('0', 'first_setting', '1', 'android'),
            ('0', 'json_setting', '{"list":[{"pkg":"com.example.app","n":-1}],"v":2}', 'com.example.settings'),
            ('0', 'ambiguous_setting', None, None),
            ('0', 'last_setting', 'x & y', 'android'),
            ('0', 'slash_setting', 'a/>b', 'android'),
            ('0', 'base64_shaped', None, None),
        ])
        self.assertEqual(source, files[0])
        message = log.call_args.args[0]
        self.assertIn('Read 6 setting elements one at a time: 1 with unescaped double quotes', message)
        self.assertIn('2 kept with only their id and name', message)
        self.assertIn('2 could not be read', message)

    def test_the_repaired_element_keeps_every_attribute(self):
        path = self.write('data/system/users/0/settings_secure.xml', UNESCAPED)
        with mock.patch.object(module, 'logfunc'):
            root = module.parse_settings_root(path)
        element = [s for s in root.iter('setting') if s.get('name') == 'json_setting'][0]
        self.assertEqual(element.attrib, {
            'id': '2', 'name': 'json_setting', 'value': '{"list":[{"pkg":"com.example.app","n":-1}],"v":2}',
            'package': 'com.example.settings', 'defaultValue': '{"list":[],"v":1}', 'defaultSysSet': 'true',
            'preserve_in_restore': 'true'})

    def test_a_file_cut_before_its_closing_tag_keeps_the_last_setting(self):
        text = ('<?xml version="1.0" encoding="UTF-8" ?>\n<settings version="210">'
                '<setting id="1" name="bad" value="{"a":1}" package="android" />'
                '<setting id="2" name="last" value="kept" package="android" />')
        path = self.write('data/system/users/0/settings_secure.xml', text)
        with mock.patch.object(module, 'logfunc'):
            root = module.parse_settings_root(path)
        self.assertEqual([dict(s.attrib) for s in root.iter('setting')], [
            {'id': '1', 'name': 'bad', 'value': '{"a":1}', 'package': 'android'},
            {'id': '2', 'name': 'last', 'value': 'kept', 'package': 'android'}])

    def test_a_file_cut_inside_its_closing_tag_keeps_the_last_setting(self):
        for ending in ('</settings', '</sett', '<', '</settings\n'):
            with self.subTest(ending=ending):
                text = ('<?xml version="1.0" encoding="UTF-8" ?>\n<settings version="210">'
                        '<setting id="1" name="bad" value="{"a":1}" package="android" />'
                        '<setting id="9" name="x" value="1" package="android" />' + ending)
                path = self.write('data/system/users/0/settings_secure.xml', text)
                with mock.patch.object(module, 'logfunc'):
                    root = module.parse_settings_root(path)
                self.assertEqual([dict(s.attrib) for s in root.iter('setting')], [
                    {'id': '1', 'name': 'bad', 'value': '{"a":1}', 'package': 'android'},
                    {'id': '9', 'name': 'x', 'value': '1', 'package': 'android'}])

    def test_long_whitespace_in_a_recovered_file_is_read_in_linear_time(self):
        spaces = ' ' * 200000
        text = ('<?xml version="1.0" encoding="UTF-8" ?>\n<settings version="210">'
                '<setting id="1" name="bad" value="{"a":1}" package="android" />'
                '<setting id="2" name="ws" value="a' + spaces + 'b" package="android" />' + spaces + '</settings>')
        path = self.write('data/system/users/0/settings_secure.xml', text)
        started = time.monotonic()
        with mock.patch.object(module, 'logfunc'):
            root = module.parse_settings_root(path)
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual([s.get('value') for s in root.iter('setting')], ['{"a":1}', 'a' + spaces + 'b'])

    def test_many_trailing_closing_tags_are_dropped_in_linear_time(self):
        text = ('<?xml version="1.0" encoding="UTF-8" ?>\n<settings version="210">'
                '<setting id="1" name="bad" value="{"a":1}" package="android" />'
                '<setting id="2" name="last" value="kept" package="android" />' + '</x> ' * 200000)
        path = self.write('data/system/users/0/settings_secure.xml', text)
        started = time.monotonic()
        with mock.patch.object(module, 'logfunc'):
            root = module.parse_settings_root(path)
        self.assertLess(time.monotonic() - started, 5)
        self.assertEqual([s.get('value') for s in root.iter('setting')], ['{"a":1}', 'kept'])

    def test_a_last_element_cut_by_the_end_of_the_file_keeps_its_name(self):
        text = ('<?xml version="1.0" encoding="UTF-8" ?>\n<settings version="210">'
                '<setting id="1" name="ok" value="1" package="android" />'
                '<setting id="2" name="cut" value="1')
        path = self.write('data/system/users/0/settings_secure.xml', text)
        with mock.patch.object(module, 'logfunc'):
            root = module.parse_settings_root(path)
        self.assertEqual([dict(s.attrib) for s in root.iter('setting')], [
            {'id': '1', 'name': 'ok', 'value': '1', 'package': 'android'}, {'id': '2', 'name': 'cut'}])

    def test_a_name_followed_by_value_base64_keeps_its_name_only_row(self):
        text = ('<?xml version="1.0" encoding="UTF-8" ?>\n<settings version="210">'
                '<setting id="1" name="b64" valueBase64="QQ==" value="x"y" package="android" />'
                '</settings>')
        path = self.write('data/system/users/0/settings_secure.xml', text)
        with mock.patch.object(module, 'logfunc'):
            root = module.parse_settings_root(path)
        self.assertEqual([dict(s.attrib) for s in root.iter('setting')], [{'id': '1', 'name': 'b64'}])

    def test_a_file_that_parses_takes_the_plain_path(self):
        path = self.write('data/system/users/0/settings_secure.xml', USER_0)
        with mock.patch.object(module, 'logfunc') as log:
            root = module.parse_settings_root(path)
        self.assertEqual(len(list(root.iter('setting'))), 5)
        log.assert_not_called()

    def test_text_with_no_settings_element_is_still_skipped(self):
        path = self.write('data/system/users/0/settings_secure.xml', '<accounts><authority id="1" "x" /></accounts>')
        with mock.patch.object(module, 'logfunc') as log:
            self.assertIsNone(module.parse_settings_root(path))
        self.assertIn('skipping unparseable', log.call_args.args[0])

    def test_the_path_pattern(self):
        pattern = module.__artifacts_v2__['get_settingsSecure']['paths'][0]
        self.assertTrue(fnmatch.fnmatch((self.root / 'data/system/users/0/settings_secure.xml').as_posix(), pattern))
        self.assertFalse(fnmatch.fnmatch((self.root / 'data/system/users/0/settings_system.xml').as_posix(), pattern))


if __name__ == '__main__':
    unittest.main()
