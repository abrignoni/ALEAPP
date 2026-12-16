"""New Relic report rows must not expose the examiner's staging folders."""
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


if __name__ == '__main__':
    unittest.main()
