"""Source File appears only when the identifying columns cannot tell the files apart."""
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts.appIdleStats import app_idle_stats  # pylint: disable=wrong-import-position
from scripts.artifacts.appOpsAccesses import appops_accesses  # pylint: disable=wrong-import-position
from scripts.artifacts.appOpsModes import appops_modes  # pylint: disable=wrong-import-position

IDLE = '<usagehistory version="1"><package name="com.example" appLimitBucket="10" /></usagehistory>'
ACCESSES = ('<app-ops v="1"><pkg n="com.example"><uid n="10123"><op n="26">'
            '<st n="1" t="1700000000000" /></op></uid></pkg></app-ops>')
MODES = '<app-ops v="1"><uid n="10123"><op n="26" m="1" /></uid></app-ops>'


def write(root, relative, text):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    return path


def context(root, paths):
    return SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                           get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))


class SourceFileOnlyWhenNeededTest(unittest.TestCase):
    def run_quietly(self, function, ctx, module):
        with patch(f'scripts.artifacts.{module}.logfunc'):
            return function.__wrapped__(ctx)

    def test_app_idle_stats(self):
        with tempfile.TemporaryDirectory() as root:
            user0 = write(root, 'a/system/users/0/app_idle_stats.xml', IDLE)
            user10 = write(root, 'a/system/users/10/app_idle_stats.xml', IDLE)
            headers, rows, _ = self.run_quietly(app_idle_stats, context(root, [user0, user10]),
                                                'appIdleStats')
            # One file per user: User ID tells them apart.
            self.assertNotIn('Source File', headers)
            self.assertEqual(sorted(row[1] for row in rows), ['0', '10'])
            copy = write(root, 'b/system/users/0/app_idle_stats.xml', IDLE)
            headers, rows, _ = self.run_quietly(app_idle_stats, context(root, [user0, copy]),
                                                'appIdleStats')
            # Two copies of one user's file: only the path tells them apart.
            self.assertEqual(headers[-1], 'Source File')
            self.assertEqual(len({row[-1] for row in rows}), 2)

    def test_appops_accesses(self):
        with tempfile.TemporaryDirectory() as root:
            one = write(root, 'a/system/appops_accesses.xml', ACCESSES)
            headers, rows, _ = self.run_quietly(appops_accesses, context(root, [one]), 'appOpsAccesses')
            self.assertNotIn('Source File', headers)
            self.assertEqual(len(rows[0]), len(headers))
            two = write(root, 'b/system/appops_accesses.xml', ACCESSES)
            headers, rows, _ = self.run_quietly(appops_accesses, context(root, [one, two]),
                                                'appOpsAccesses')
            self.assertEqual(headers[-1], 'Source File')
            self.assertEqual(len({row[-1] for row in rows}), 2)

    def test_appops_modes(self):
        with tempfile.TemporaryDirectory() as root:
            one = write(root, 'a/system/appops.xml', MODES)
            headers, rows, _ = self.run_quietly(appops_modes, context(root, [one]), 'appOpsModes')
            self.assertNotIn('Source File', headers)
            self.assertEqual(len(rows[0]), len(headers))
            two = write(root, 'b/system/appops.xml', MODES)
            headers, rows, _ = self.run_quietly(appops_modes, context(root, [one, two]), 'appOpsModes')
            # Identical copies give one row naming both files.
            self.assertEqual(headers[-1], 'Source File')
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][-1].count('appops.xml'), 2)


if __name__ == '__main__':
    unittest.main()
