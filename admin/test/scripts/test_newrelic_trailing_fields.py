"""Description text cannot take the place of the trailing state/trace fields."""
import pathlib
import sys
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts.newRelicApplicationExitInfo import parse_exit_info


class NewRelicTrailingFieldsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fixture = next((pathlib.Path(__file__).resolve().parents[1] / 'cases' /
                        'data' / 'newRelicApplicationExitInfo').glob('*.zip'))
        with zipfile.ZipFile(fixture) as archive:
            record = archive.read(archive.namelist()[0]).decode('utf-8')
        cls.prefix = record.split('description=', 1)[0] + 'description='

    def test_embedded_field_names_preserve_the_full_description(self):
        cases = [
            ('worker state=blocked', 'normal', 'null'),
            ('worker state=blocked state=waiting', 'empty', 'null'),
            ('worker trace=unavailable state=blocked', '16 bytes', '/data/anr/trace_1'),
            ('worker state=blocked trace=null then resumed', 'empty', 'null'),
            ('worker\nstate=blocked\u202ftrace=unavailable', '32 bytes', 'null'),
            ('worker state=blocked state=normal trace=null; finished', 'empty', 'null'),
            ('', 'empty', 'null'),
        ]
        for description, state, trace in cases:
            for closing in ('', ')'):
                with self.subTest(description=description, state=state, closing=closing):
                    text = self.prefix + f'{description} state={state} trace={trace}' + closing
                    parsed = parse_exit_info(text)
                    self.assertEqual(parsed[15:], (description, state, trace))

    def test_incomplete_trailing_structure_is_rejected(self):
        for tail in ('worker state=normal', 'worker trace=null',
                     'worker state=normal extra words trace=null'):
            with self.subTest(tail=tail), self.assertRaises(ValueError):
                parse_exit_info(self.prefix + tail)


if __name__ == '__main__':
    unittest.main()
