"""The line forms uriPermissionsDumpsys.py reads, and where a section starts and ends.

The line forms are the ones seen in saved captures from test phones; the packages and URIs here are invented.
"""
# pylint: disable=protected-access
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import uriPermissionsDumpsys as module  # noqa: E402  pylint: disable=wrong-import-position

URI = 'content://example.documents/tree/primary%3Aone'
STAMP = '    2026-01-02 03:04:05.678: '


def _history(*lines):
    return module._parse_section(['  Uri Permission History:'] + [STAMP + line for line in lines])[0]


class UriPermissionsDumpsysTest(unittest.TestCase):

    def test_add_line_with_and_without_prefix(self):
        rows = _history(f'+10001<1> {URI} [user 0]<-example.source', f'+10001<2> {URI} [user 0] [prefix]<-example.source')
        self.assertEqual([(row[1], row[4], row[5]) for row in rows],
                         [('+', False, 'example.source'), ('+', True, 'example.source')])

    def test_every_remove_form(self):
        rows = _history(f'-10001[1] {URI} [user 0]', f'-10001"1" {URI} [user 0]', f'-10001{{1}} {URI} [user 0]',
                        f'-10001[0] {URI} [user 0] [prefix]')
        self.assertEqual([(row[1], row[4]) for row in rows], [('-', False), ('-', False), ('-', False), ('-', True)])

    def test_unread_form_is_logged(self):
        with mock.patch.object(module, 'logfunc') as log:
            self.assertEqual(_history(f'-10001(1) {URI} [user 0]'), [])
        self.assertIn('1 history line(s)', log.call_args[0][0])

    def test_section_ends_at_next_unindented_line(self):
        text = ('OTHER SERVICE\n  filler\nACTIVITY MANAGER URI PERMISSIONS (dumpsys activity permissions)\n'
                f'  Uri Permission History:\n{STAMP}-10001[1] {URI} [user 0]\n\nNEXT SERVICE\n{STAMP}-10002[1] {URI} [user 0]\n')
        for encoding in ('utf-8', 'utf-8-sig', 'utf-16'):
            with tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, 'dumpsys.txt')
                with open(path, 'w', encoding=encoding) as handle:
                    handle.write(text)
                sections = list(module._sections(path))
            self.assertEqual(len(sections), 1)
            self.assertEqual([row[2] for row in module._parse_section(sections[0])[0]], ['10001'])


if __name__ == '__main__':
    unittest.main()
