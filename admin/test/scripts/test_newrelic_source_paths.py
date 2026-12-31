"""New Relic sources retain failed inputs without exposing staging paths in rows."""
import pathlib
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import newRelicApplicationExitInfo as parser
from scripts.context import Context


class NewRelicSourcePathsTest(unittest.TestCase):
    def test_aliases_are_relative_in_rows_and_absolute_in_source_manifest(self):
        fixture = next((pathlib.Path(__file__).resolve().parents[1] / 'cases' /
                        'data' / 'newRelicApplicationExitInfo').glob('*.zip'))
        with zipfile.ZipFile(fixture) as archive:
            raw = archive.read(archive.namelist()[0])
        suffix = ('com.example.newrelicdemo/cache/newrelic/'
                  'applicationExitInfo/aei-1001.dat')
        relative_paths = [prefix + suffix for prefix in (
            'data/data/', 'data/user/0/', 'data_mirror/data_ce/null/0/')]
        results = []
        with tempfile.TemporaryDirectory() as folder:
            for case in ('examiner-alice/case-one', 'examiner-bob/case-two'):
                with self.subTest(case=case):
                    root = pathlib.Path(folder) / case / 'staged'
                    paths = [root / relative for relative in relative_paths]
                    for path in paths:
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_bytes(raw)
                    files = [str(path) for path in paths]
                    if sys.platform == 'win32':
                        files = ['\\\\?\\' + path for path in files]
                        data_folder = '\\\\?\\' + str(root)
                    else:
                        data_folder = str(root)
                    with patch.object(Context, '_files_found', files), \
                            patch.object(Context, '_data_folder', data_folder), \
                            patch.object(Context, '_report_folder', None), \
                            patch.object(Context, '_seeker', None):
                        _, rows, sources = parser.newRelicApplicationExitInfo.__wrapped__(Context)
                    self.assertEqual(len(rows), 1)
                    actual = {path.replace('\\', '/') for path in rows[0][-1].split('; ')}
                    self.assertEqual(actual, set(relative_paths))
                    self.assertNotIn(folder, repr(rows))
                    self.assertNotIn('examiner-', repr(rows))
                    self.assertEqual(set(sources.splitlines()), set(files))
                    results.append(rows)
        self.assertEqual(results[0], results[1])

    def test_failed_inputs_stay_in_manifest_but_not_in_rows(self):
        fixture = next((pathlib.Path(__file__).resolve().parents[1] / 'cases' /
                        'data' / 'newRelicApplicationExitInfo').glob('*.zip'))
        with zipfile.ZipFile(fixture) as archive:
            valid = archive.read(archive.namelist()[0])
        for include_valid in (False, True):
            with self.subTest(include_valid=include_valid), tempfile.TemporaryDirectory() as folder:
                root = pathlib.Path(folder)
                cache = root / 'data/data/com.example.newrelicdemo/cache/newrelic/applicationExitInfo'
                cache.mkdir(parents=True)
                malformed = cache / 'aei-malformed.dat'
                invalid_utf8 = cache / 'aei-invalid-utf8.dat'
                unreadable = cache / 'aei-unreadable.dat'
                malformed.write_bytes(b'not an ApplicationExitInfo record')
                invalid_utf8.write_bytes(b'\xff\xfe\xff')
                unreadable.write_bytes(valid)
                matched = [malformed, invalid_utf8, unreadable]
                good = cache / 'aei-good.dat'
                if include_valid:
                    good.write_bytes(valid)
                    matched.append(good)
                # Files that fail the filename check must not enter the manifest.
                ignored = [cache / 'other.dat', cache / 'aei-ignore.txt']
                files = [str(path) for path in reversed(matched + ignored)]
                read_bytes = pathlib.Path.read_bytes

                def read_with_permission_error(path):
                    if path == unreadable:
                        raise PermissionError('test input cannot be read')
                    return read_bytes(path)

                with patch.object(Context, '_files_found', files), \
                        patch.object(Context, '_data_folder', str(root)), \
                        patch.object(Context, '_report_folder', None), \
                        patch.object(Context, '_seeker', None), \
                        patch.object(pathlib.Path, 'read_bytes', read_with_permission_error), \
                        patch.object(parser, 'logfunc') as logger:
                    headers, rows, sources = parser.newRelicApplicationExitInfo.__wrapped__(Context)
                self.assertEqual(sources, '\n'.join(sorted(str(path) for path in matched)))
                self.assertEqual(logger.call_count, 3)
                self.assertEqual(len(rows), int(include_valid))
                self.assertEqual(len(headers), 19)
                if include_valid:
                    actual = rows[0][-1].replace('\\', '/')
                    self.assertEqual(actual, good.relative_to(root).as_posix())


if __name__ == '__main__':
    unittest.main()
