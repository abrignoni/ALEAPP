"""persistentPropertiesAll on the committed persistentProp case zips (synthetic stores, invented values).

The cases are the path pattern, every named record in file order, a store cut inside a record,
a file that cannot be read (cause logged, staged path not), files that give no rows (not a store, text lines, empty) and two files (Source File column).
"""
import fnmatch
import pathlib
import tempfile
import unittest
import zipfile
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import persistentProp

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
CASES = REPO_ROOT / 'admin/test/cases/data/persistentProp'
MEMBER = 'Dump/data/property/persistent_properties'
PATTERN = persistentProp.__artifacts_v2__['persistentPropertiesAll']['paths'][0]


class PersistentPropertiesAllTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def extract(self, case):
        """The store of one case zip, extracted under a folder named by the case."""
        with zipfile.ZipFile(CASES / f'testdata.persistentProp.get_persistentProp.{case}.zip') as archive:
            archive.extract(MEMBER, self.root / case)
        return str(self.root / case / MEMBER)

    def run_artifact(self, *cases):
        paths = [self.extract(case) for case in cases]
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(persistentProp, 'logfunc') as log:
            result = persistentProp.persistentPropertiesAll.__wrapped__(context)
        return result, [call.args[0] for call in log.call_args_list]

    def test_the_path_pattern(self):
        self.assertTrue(fnmatch.fnmatch(MEMBER, PATTERN))
        self.assertFalse(fnmatch.fnmatch('Dump/data/property/persistent_properties.tmp', PATTERN))

    def test_every_named_record_in_file_order(self):
        (headers, rows, source), _ = self.run_artifact('casesynthetic_factory_reset')
        self.assertEqual(headers, ('Property', 'Value', 'Record Order'))
        self.assertEqual([row[0] for row in rows],
                         ['persist.sys.timezone', 'persist.sys.boot.reason.history', 'persist.sys.boot.reason',
                          'persist.sys.setupwizard', 'persist.sys.setupwizard.user_setup_complete',
                          'persist.sys.device_provisioned', 'persist.sys.setupwizard.sep_ver'])
        self.assertEqual(rows[0], ('persist.sys.timezone', 'Europe/Paris', 1))
        self.assertEqual([row[2] for row in rows], list(range(1, 8)))
        self.assertEqual(source, f'casesynthetic_factory_reset/{MEMBER}')

    def test_a_store_cut_inside_a_record_gives_the_records_before_the_cut(self):
        (_, rows, _), messages = self.run_artifact('casesynthetic_truncated')
        self.assertEqual(len(rows), 6)
        self.assertTrue(any('reading stopped after 6 records' in message for message in messages))

    def test_a_read_error_logs_its_cause_without_the_staged_path(self):
        path = self.extract('casesynthetic_factory_reset')
        context = SimpleNamespace(get_files_found=lambda: [path],
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        error = OSError(5, 'Input/output error', path)
        with mock.patch.object(persistentProp, 'open', create=True, side_effect=error),                 mock.patch.object(persistentProp, 'logfunc') as log:
            _, rows, source = persistentProp.persistentPropertiesAll.__wrapped__(context)
        (message,) = [call.args[0] for call in log.call_args_list]
        self.assertEqual((rows, source), ([], ''))
        self.assertIn('OSError (errno 5: Input/output error)', message)
        self.assertNotIn(str(self.root), message)

    def test_files_that_give_no_rows_are_not_listed(self):
        for case in ('casesynthetic_not_a_store', 'casesynthetic_text_lines', 'casesynthetic_empty_store'):
            (headers, rows, source), _ = self.run_artifact(case)
            self.assertEqual((headers, rows, source), (('Property', 'Value', 'Record Order'), [], ''), case)

    def test_two_files_add_the_source_file_column(self):
        (headers, rows, source), _ = self.run_artifact('casesynthetic_factory_reset', 'casesynthetic_not_a_store',
                                                       'casesynthetic_no_factory_reset')
        first, second = f'casesynthetic_factory_reset/{MEMBER}', f'casesynthetic_no_factory_reset/{MEMBER}'
        self.assertEqual(headers[-1], 'Source File')
        self.assertEqual(source, f'{first}\n{second}')
        self.assertEqual([row[-1] for row in rows], [first] * 7 + [second] * 3)
        self.assertEqual(rows[7][2], 1)


if __name__ == '__main__':
    unittest.main()
