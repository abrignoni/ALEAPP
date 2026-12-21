"""The Build artifact reports the first value of each label and sets the version used by version checks."""
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import build as parser, artGlobals
from scripts.ilapfuncs import OutputParameters

KEYS = ['ro.product.vendor.manufacturer','ro.product.system.manufacturer',
        'ro.product.vendor.brand','ro.product.system.brand','ro.product.vendor.model',
        'ro.product.system.model','ro.product.vendor.device','ro.product.system.device',
        'ro.vendor.build.version.release','ro.build.version.release',
        'ro.vendor.build.version.sdk','ro.build.version.sdk','ro.system.build.version.release']


def fixture(root):
    vendor=root/'vendor/build.prop';system=root/'system/build.prop'
    vendor.parent.mkdir(parents=True);system.parent.mkdir(parents=True)
    records=[b'# comment\r\n']+[key.encode()+b'=value'+str(i).encode()+b'\r\n' for i,key in enumerate(KEYS)]
    records += [b'ro.product.vendor.brand=\n',b'ro.product.vendor.model=invalid\xff\r',
                b'ro.product.vendor.device=one=two\n',b'ro.build.version.sdk=inside\x0bvalue\n',b'unknown=omit\n']
    vendor.write_bytes(b''.join(records));system.write_bytes(b'ro.build.version.release=system\nro.build.version.release=system\n')
    return vendor,system


def context(root,paths):
    return SimpleNamespace(get_files_found=lambda:[str(p) for p in paths],get_relative_path=lambda p:str(pathlib.Path(p).relative_to(root)))


class BuildPropertiesTest(unittest.TestCase):
    def test_actual_legacy_device_file_and_version(self):
        with tempfile.TemporaryDirectory() as directory:
            root=pathlib.Path(directory);vendor,system=fixture(root);output=root/'device.html';output.write_text('prefix\n');oldpath=getattr(OutputParameters,'screen_output_file_path_devinfo',None);oldversion=artGlobals.versionf
            OutputParameters.screen_output_file_path_devinfo=str(output)
            try:
                for initial in [0,'already-known']:
                    artGlobals.versionf=initial;output.write_text('prefix\n')
                    with patch.object(parser,'logfunc') as log:
                        _,rows,source=parser.get_build.__wrapped__(context(root,[system,vendor]))
                    expected=[('Manufacturer','value0'),('Brand','value2'),('Model','value4'),('Device','value6'),('Build Version Release (vendor file first)','value8'),('Build Version SDK (vendor file first)','value10'),('Version Release','value12')]
                    self.assertEqual(rows,expected);self.assertEqual(source,str(vendor));self.assertEqual(artGlobals.versionf,'system' if initial==0 else initial)
                    calls=[c.args[0] for c in log.call_args_list];self.assertEqual(calls[0],'Build version release per build.prop (vendor file first): value8')
                    self.assertEqual(calls[1:],['Android version for version checks, per system/build.prop: system'] if initial==0 else [])
                    self.assertEqual(output.read_bytes().count(b'<br>'),7)
            finally:
                if oldpath is None:del OutputParameters.screen_output_file_path_devinfo
                else:OutputParameters.screen_output_file_path_devinfo=oldpath
                artGlobals.versionf=oldversion

    def test_version_check_value_comes_from_the_system_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root=pathlib.Path(directory);vendor=root/'vendor/build.prop';system=root/'system/build.prop'
            vendor.parent.mkdir(parents=True);system.parent.mkdir(parents=True);oldversion=artGlobals.versionf
            vendor.write_text('ro.vendor.build.version.release=12\nro.system.build.version.release=11\n')
            try:
                cases=[('ro.build.version.release=14\nro.system.build.version.release=15\n','15'),
                       ('ro.build.version.release=14\n','14'),('ro.build.version.release=\nro.system.build.version.release=\n',0),('',0)]
                for text,expected in cases:
                    system.write_text(text);artGlobals.versionf=0
                    with patch.object(parser,'logfunc') as log,patch.object(parser,'logdevinfo'):
                        parser.get_build.__wrapped__(context(root,[system,vendor]))
                    self.assertEqual(artGlobals.versionf,expected)
                    self.assertIn('Android version for version checks',log.call_args_list[-1].args[0])
                artGlobals.versionf=0
                with patch.object(parser,'logfunc'),patch.object(parser,'logdevinfo'):
                    parser.get_build.__wrapped__(context(root,[vendor]))
                self.assertEqual(artGlobals.versionf,0)
            finally:artGlobals.versionf=oldversion


if __name__=='__main__':
    unittest.main()
