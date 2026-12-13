"""Plain and binary Android network policies, package attribution and multiple source directories."""
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from admin.test.scripts.reset_boot_setup_fixture import AbxWriter
from scripts.artifacts import networkPolicy as module

POLICY = ("<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n"
          '<policy-list version="13" restrictBackground="false">'
          '<network-policy networkTemplate="10" subscriberId="001010000000001" subscriberIdMatchRule="0" '
          'templateMetered="-1" cycleStart="2023-11-01T00:00Z[UTC]" cyclePeriod="P1M" warningBytes="-1" '
          'limitBytes="-1" lastWarningSnooze="-1" lastLimitSnooze="-1" metered="true" inferred="true" '
          'extraAttr="z" />'
          '<uid-policy uid="10100" policy="4" /><uid-policy uid="1000" policy="6" />'
          '<uid-policy uid="1010100" policy="4" /><uid-policy uid="10200" policy="1" />'
          '<subscription-plan subId="1" ownerPackage="com.example.carrier" />'
          '<mystery a="1"> text </mystery></policy-list>'
          '<whitelist><revoked-restrict-background uid="10100" /></whitelist>')
PACKAGES = ('<packages><package name="com.example.app" userId="10100" />'
            '<package name="com.example.shared" sharedUserId="1000" />'
            '<shared-user name="android.uid.system" userId="1000" /></packages>')


class NetworkPolicyTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.policy = self._file('data/system/netpolicy.xml', POLICY)
        self.packages = self._file('data/system/packages.xml', PACKAGES)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return str(path)

    def _run(self, func, paths=None):
        paths = [self.policy, self.policy, self.packages] if paths is None else paths
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            return func.__wrapped__(context), str(log.call_args_list)

    def test_the_patterns(self):
        for name in ('networkPolicySettings', 'networkPolicyNetworks', 'networkPolicyUids'):
            patterns = module.__artifacts_v2__[name]['paths']
            self.assertTrue(any(fnmatch.fnmatch('x/data/system/netpolicy.xml', p) for p in patterns), name)
            self.assertFalse(any(fnmatch.fnmatch('x/data/system/netpolicy.xml.bak', p) for p in patterns), name)
            self.assertEqual(any(fnmatch.fnmatch('x/data/system/packages.xml', p) for p in patterns),
                             name == 'networkPolicyUids')
            self.assertEqual(module.__artifacts_v2__[name]['output_types'], ['html', 'tsv', 'lava'])

    def test_settings_and_populated_whitelist(self):
        (headers, rows, source), _ = self._run(module.networkPolicySettings)
        self.assertEqual(headers, ('Element', 'Attribute', 'Value (as stored)'))
        self.assertEqual(rows, [('policy-list', 'version', '13'),
                                ('policy-list', 'restrictBackground', 'false'),
                                ('policy-list/subscription-plan[1]', 'subId', '1'),
                                ('policy-list/subscription-plan[1]', 'ownerPackage', 'com.example.carrier'),
                                ('whitelist/revoked-restrict-background', 'uid', '10100')])
        self.assertEqual(source, self.policy)

    def test_plan_attributes_group_by_plan_within_each_file(self):
        xml = ('<policy-list><subscription-plan subId="1" title="A"/>'
               '<subscription-plan subId="1" title="B"/></policy-list>'
               '<subscription-plan subId="2" title="C"/>')
        other = self._file('second/system/netpolicy.xml', xml)
        (_, rows, _), _ = self._run(module.networkPolicySettings, [self.policy, other])
        groups = {}
        for element, attribute, value, source in sorted(rows):
            if 'subscription-plan' in element:
                groups.setdefault((source, element), {})[attribute] = value
        first = 'data/system/netpolicy.xml'
        second = 'second/system/netpolicy.xml'
        self.assertEqual(groups, {
            (first, 'policy-list/subscription-plan[1]'): {'subId': '1', 'ownerPackage': 'com.example.carrier'},
            (second, 'policy-list/subscription-plan[1]'): {'subId': '1', 'title': 'A'},
            (second, 'policy-list/subscription-plan[2]'): {'subId': '1', 'title': 'B'},
            (second, 'subscription-plan[3]'): {'subId': '2', 'title': 'C'}})

    def test_network_policy_row(self):
        (_, rows, _), _ = self._run(module.networkPolicyNetworks)
        self.assertEqual(rows, [('2023-11-01T00:00Z[UTC]', '', '10', 'CARRIER', '001010000000001',
                                 '0 (EXACT)', '', '-1', 'P1M', '-1 (WARNING_DISABLED)',
                                 '-1 (LIMIT_DISABLED)', '-1 (SNOOZE_NEVER)', '-1 (SNOOZE_NEVER)', 'true', 'true',
                                 '', '{"extraAttr": "z"}')])

    def test_app_policies_named_from_packages_xml(self):
        (_, rows, source), _ = self._run(module.networkPolicyUids)
        self.assertEqual(rows, [
            ('10100', '0', 'com.example.app', 'package', '4', 'POLICY_ALLOW_METERED_BACKGROUND', ''),
            ('1000', '0', 'android.uid.system', 'shared-user', '6',
             'POLICY_ALLOW_METERED_BACKGROUND, unknown(0x2)', ''),
            ('1010100', '10', 'com.example.app', 'package', '4', 'POLICY_ALLOW_METERED_BACKGROUND', ''),
            ('10200', '0', '', '', '1', 'POLICY_REJECT_METERED_BACKGROUND', '')])
        self.assertEqual(source, f'{self.policy}\n{self.packages}')

    def test_abx_matches_xml_with_two_top_level_elements(self):
        import xml.etree.ElementTree as ET
        writer = AbxWriter()
        writer.out.append(0x10)
        for top in ET.fromstring('<root>' + POLICY.split('?>')[1] + '</root>'):
            writer.start(top.tag)
            for name, value in top.attrib.items():
                writer.attribute(name, value)
            for child in top:
                writer.start(child.tag)
                for name, value in child.attrib.items():
                    writer.attribute(name, value)
                writer.end(child.tag)
            writer.end(top.tag)
        writer.out.append(0x11)
        for func in (module.networkPolicySettings, module.networkPolicyNetworks, module.networkPolicyUids):
            path = pathlib.Path(self.policy)
            path.write_text(POLICY, encoding='utf-8')
            plain = self._run(func)
            path.write_bytes(bytes(writer.out))
            self.assertEqual(plain, self._run(func))

    def test_distinct_registries_and_empty_policy_source(self):
        second = self._file('second/system/netpolicy.xml', '\ufeff' + POLICY)
        registry = self._file('second/system/PACKAGES.XML', PACKAGES.replace('example.app', 'example.other'))
        empty = self._file('empty/system/netpolicy.xml', '<policy-list/><whitelist/>')
        missing = self._file('missing/system/netpolicy.xml', POLICY)
        paths = [self.policy, self.packages, second, registry, empty, missing]
        for func in (module.networkPolicySettings, module.networkPolicyNetworks, module.networkPolicyUids):
            (headers, rows, source), _ = self._run(func, paths)
            self.assertEqual(headers[-1], 'Source File')
            self.assertEqual({row[-1] for row in rows}, {part + '/system/netpolicy.xml'
                                                        for part in ('data', 'second', 'missing')})
            expected = {self.policy, second, empty, missing}
            if func is module.networkPolicyUids:
                expected.update((self.packages, registry))
                self.assertEqual({r[-1].split('/')[0]: r[2] for r in rows if r[0] == '1010100'},
                                 {'data': 'com.example.app', 'second': 'com.example.other', 'missing': ''})
            self.assertEqual(set(source.splitlines()), expected)

    def test_bad_registry_keeps_uid_policies(self):
        pathlib.Path(self.packages).write_text(PACKAGES.replace('10100', 'bad'), encoding='utf-8')
        (headers, rows, _), logged = self._run(module.networkPolicyUids)
        self.assertEqual(len(rows), 4)
        self.assertNotIn('Source File', headers)
        self.assertTrue(all(row[2:4] == ('', '') for row in rows))
        self.assertIn('ValueError', logged)

    def test_older_network_attributes_stay_available(self):
        old = '<network-policy cycleDay="1" cycleTimezone="UTC" lastSnooze="-1"/>'
        pathlib.Path(self.policy).write_text(old, encoding='utf-8')
        (_, rows, _), _ = self._run(module.networkPolicyNetworks)
        self.assertEqual(rows[0][-1], '{"cycleDay": "1", "cycleTimezone": "UTC", "lastSnooze": "-1"}')

    def test_a_policy_file_that_does_not_parse_and_no_packages_xml_are_logged(self):
        bad = self._file('other/system/netpolicy.xml', '<policy-list version="13">')
        (_, rows, source), logged = self._run(module.networkPolicySettings, [bad])
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('not read: ParseError', logged)
        (_, rows, source), logged = self._run(module.networkPolicyUids, [self.policy])
        self.assertEqual(rows[0][2:4], ('', ''))
        self.assertEqual(source, self.policy)
        self.assertIn('no readable packages.xml', logged)


if __name__ == '__main__':
    unittest.main()
