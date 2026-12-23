"""The line forms uriPermissionsDumpsys.py reads, and where a section starts and ends.

The line forms are the ones seen in saved captures from test phones; the packages and URIs here are invented.
"""
# pylint: disable=protected-access
import fnmatch
import os
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')))

from scripts.artifacts import uriPermissionsDumpsys as module  # noqa: E402  pylint: disable=wrong-import-position

URI = 'content://example.documents/tree/primary%3Aone'
STAMP = '    2026-01-02 03:04:05.678: '


def _history(*lines):
    return module._parse_section(['  Uri Permission History:'] + [STAMP + line for line in lines])[0]


def _held(uid, *grants):
    lines = [f'  * UID {uid} holds:']
    for package, user in grants:
        lines += [f'    UriPermission{{1a2b {URI} [user {user}]}}',
                  f'      targetUserId=0 sourcePkg=example.source targetPkg={package}',
                  '      mode=0x1 owned=0x0 global=0x0 persistable=0x1 persisted=0x1', '      persistedCreate=1767323045678']
    return lines


def _context(folder):
    return types.SimpleNamespace(get_relative_path=lambda path: os.path.relpath(path, folder))


def _run(first, second=None):
    """Both artifacts over dumpsys_0.txt, and with a second section also twice in that file and once in dumpsys_1.txt."""
    title = module._HEADER + ' (dumpsys activity permissions)'
    texts = [[title] + first] if second is None else [[title] + first + [title] + second, [title] + second]
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for number, lines in enumerate(texts):
            paths.append(os.path.join(folder, f'dumpsys_{number}.txt'))
            with open(paths[-1], 'w', encoding='utf-8') as handle:
                handle.write('\n'.join(lines) + '\n')
        with mock.patch.object(module, 'unique_files', return_value=paths):
            return [getattr(artifact, '__wrapped__', artifact)(_context(folder))
                    for artifact in (module.uri_permission_history_dumpsys, module.uri_permissions_live_dumpsys)]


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

    def test_binary_file_beside_a_good_capture(self):
        text = f'ACTIVITY MANAGER URI PERMISSIONS (dumpsys activity permissions)\n  Uri Permission History:\n{STAMP}-10001[1] {URI} [user 0]\n'
        with tempfile.TemporaryDirectory() as folder:
            program = os.path.join(folder, 'dumpsys')
            with open(program, 'wb') as handle:
                handle.write(b'\x7fELF\x02\x01\x01' + b'\x00' * 9 + bytes(range(256)) * 40)
            capture = os.path.join(folder, 'dumpsys_capture.txt')
            with open(capture, 'w', encoding='utf-8') as handle:
                handle.write(text)
            with mock.patch.object(module, 'unique_files', return_value=[program, capture]):
                found = module._captures(_context(folder), 'test')
        self.assertEqual([(row[0], row[1], len(row[2])) for row in found], [(capture, 'dumpsys_capture.txt', 1)])

    def test_a_uid_shared_by_two_packages_names_neither(self):
        section = _held(1000, ('example.one', 0), ('example.two', 0)) + _held(10001, ('example.app', 0), ('example.app', 0))
        self.assertEqual(module._parse_section(section)[2], {'10001': 'example.app'})

    def test_a_uri_with_a_space_is_read(self):
        spaced = 'content://example.documents/my file'
        section = [line.replace(URI, spaced) for line in _held(10001, ('example.app', 0))]
        self.assertEqual([grant['uri'] for grant in module._parse_section(section)[1]], [spaced])
        self.assertEqual([row[3] for row in _history(f'+10001<1> {spaced} [user 0]<-example.source')], [spaced])

    def test_an_unread_grant_does_not_change_the_one_before(self):
        section = _held(10001, ('example.app', 0)) + _held(10002, ('example.b', 0))
        section[6] = '    UriPermission{1a2b something else}'
        with mock.patch.object(module, 'logfunc') as log:
            live = module._parse_section(section)[1]
        self.assertEqual([grant['package'] for grant in live], ['example.app'])
        self.assertIn('1 UriPermission line(s)', log.call_args[0][0])

    def test_source_user_is_reported(self):
        section = _held(10001, ('example.app', 0), ('example.app', 10))
        section += ['  Uri Permission History:', f'{STAMP}+10001<1> {URI} [user 10]<-example.source']
        (history_headers, history, _), (live_headers, live, _) = _run(section)
        self.assertEqual([row[history_headers.index('Source User')] for row in history], ['10'])
        self.assertEqual([row[live_headers.index('Source User')] for row in live], ['0', '10'])

    def test_source_file_only_with_more_than_one_capture(self):
        section = _held(10001, ('example.app', 0)) + ['  Uri Permission History:', f'{STAMP}-10001[1] {URI} [user 0]']
        for headers, rows, _ in _run(section):
            self.assertNotIn('Source File', headers)
            self.assertEqual(len(headers), len(rows[0]))
        for headers, rows, _ in _run(section, section):
            self.assertEqual(headers[-1], 'Source File')
            self.assertEqual([row[-1] for row in rows],
                             ['dumpsys_0.txt (section 1)', 'dumpsys_0.txt (section 2)', 'dumpsys_1.txt'])

    def test_a_uri_that_cannot_be_split_keeps_its_row(self):
        bad = 'content://[broken/document/1'
        section = [line.replace(URI, bad) for line in _held(10001, ('example.app', 0))] + _held(10002, ('example.b', 0))
        headers, rows, _ = _run(section)[1]
        self.assertEqual([(row[headers.index('URI')], row[headers.index('URI Form')]) for row in rows],
                         [(bad, 'Other'), (URI, 'tree')])

    def test_paths_leave_out_the_dumpsys_program(self):
        for artifact in module.__artifacts_v2__.values():
            for path, expected in (('data/system/bin/dumpsys', False), ('/system/bin/dumpsys', False),
                                   ('extra/dumpsys_20260102.txt', True), ('case/dumpsys_activity_permissions.txt', True)):
                self.assertEqual(any(fnmatch.fnmatch(path, pattern) for pattern in artifact['paths']), expected, path)


if __name__ == '__main__':
    unittest.main()
