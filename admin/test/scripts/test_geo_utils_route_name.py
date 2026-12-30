"""A route whose name holds half of an emoji is still written as a KML file. The points are made up."""
import pathlib
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.geo_utils import build_track_kml  # pylint: disable=wrong-import-position


class RouteName(unittest.TestCase):
    """The name of the line in the KML file."""

    def test_half_and_whole_emoji(self):
        for name, shown in (('Run \ud83c', r'Run \ud83c'), ('Run \ud83c\udfa7', 'Run \U0001f3a7'), ('Run', 'Run')):
            with self.subTest(shown):
                kml = build_track_kml([(1.5, 2.5), (3.5, 4.5)], name=name).decode('utf-8')
                self.assertIn(f'<name>{shown}</name>', kml)


if __name__ == '__main__':
    unittest.main()
