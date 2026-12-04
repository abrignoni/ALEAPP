"""networkPolicy reads data/system/netpolicy.xml and names its uids from packages.xml.

The files take the elements and attributes of the public images' netpolicy.xml, with invented values. The
cases are the path patterns (with a decoy), the policy-list settings with an element the source does not
name and the whitelist and subscription-plan elements reported there, a network policy with -1 values and an
unknown attribute, uid-policy and app-policy rows named by a package, a shared user or nothing (a uid of a
second Android user), an unknown policy bit, a file listed twice (read once), and a policy file that does not
parse (logged by error type, left out of the source paths) and a missing packages.xml (logged).
"""
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import networkPolicy as module

POLICY = ("<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n"
          '<policy-list version="13" restrictBackground="false">'
          '<network-policy networkTemplate="10" subscriberId="001010000000001" subscriberIdMatchRule="0" '
          'templateMetered="-1" cycleStart="2023-11-01T00:00Z[UTC]" cyclePeriod="P1M" warningBytes="-1" '
          'limitBytes="-1" lastWarningSnooze="-1" lastLimitSnooze="-1" metered="true" inferred="true" '
          'extraAttr="z" />'
          '<uid-policy uid="10100" policy="4" /><uid-policy uid="1000" policy="6" />'
          '<uid-policy uid="1010100" policy="4" /><app-policy appId="10200" policy="1" />'
          '<subscription-plan subId="1" ownerPackage="com.example.carrier" />'
          '<mystery a="1" /></policy-list>'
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
            self.assertEqual(module.__artifacts_v2__[name]['output_types'], ['html', 'tsv', 'lava'])

    def test_settings_rows_with_the_elements_the_source_does_not_name(self):
        (headers, rows, source), _ = self._run(module.networkPolicySettings)
        self.assertEqual(headers, ('Element', 'Attribute', 'Value (as stored)'))
        self.assertEqual(rows, [('policy-list', 'version', '13'),
                                ('policy-list', 'restrictBackground', 'false'),
                                ('policy-list/subscription-plan', 'subId', '1'),
                                ('policy-list/subscription-plan', 'ownerPackage', 'com.example.carrier'),
                                ('policy-list/mystery', 'a', '1'),
                                ('whitelist', '', ''),
                                ('whitelist/revoked-restrict-background', 'uid', '10100')])
        self.assertEqual(source, self.policy)

    def test_network_policy_row(self):
        (_, rows, _), _ = self._run(module.networkPolicyNetworks)
        self.assertEqual(rows, [('10', 'CARRIER', '001010000000001', '0 (EXACT)', '', '-1',
                                 '2023-11-01T00:00Z[UTC]', '', 'P1M', '', '', '-1 (WARNING_DISABLED)',
                                 '-1 (LIMIT_DISABLED)', '', '-1 (SNOOZE_NEVER)', '-1 (SNOOZE_NEVER)', 'true', 'true',
                                 '', '{"extraAttr": "z"}')])

    def test_app_policies_named_from_packages_xml(self):
        (_, rows, source), _ = self._run(module.networkPolicyUids)
        self.assertEqual(rows, [
            ('uid-policy', '10100', 'com.example.app', 'package', '4', 'POLICY_ALLOW_METERED_BACKGROUND', ''),
            ('uid-policy', '1000', 'android.uid.system', 'shared-user', '6',
             'POLICY_ALLOW_METERED_BACKGROUND, unknown(0x2)', ''),
            ('uid-policy', '1010100', '', '', '4', 'POLICY_ALLOW_METERED_BACKGROUND', ''),
            ('app-policy', '10200', '', '', '1', 'POLICY_REJECT_METERED_BACKGROUND', '')])
        self.assertEqual(source, f'{self.policy}\n{self.packages}')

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
