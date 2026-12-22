"""Google Maps search, navigated and directions files, phone and car, with every value made up."""
import pathlib
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import blackboxprotobuf  # pylint: disable=wrong-import-position
from scripts.artifacts import (  # pylint: disable=wrong-import-position
    googleInitiatedNav, googleLastTrip, googleMapsSearches)

PHONE = 'data/data/com.google.android.apps.maps/files/'
SECOND = 'data/user/10/com.google.android.apps.maps/files/'
PLACE = {'2': 1700000000000000, '4': {'1': b'Made up place', '5': {'3': 1.5, '4': 2.5}}}
TEXT = {'2': 1700000001000000, '5': {'1': b'made up words', '2': b'made up words', '4': b'more'}}


class GoogleMapsHistory(unittest.TestCase):
    """The three artifacts over files in a temporary folder."""

    def run_on(self, artifact, files):
        """Rows as dictionaries, from {relative path: message bytes}."""
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            for name, body in files.items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes(bytes(8) + bytes(body))
            context = SimpleNamespace(
                get_files_found=lambda: [str(root / name) for name in files],
                get_relative_path=lambda path: pathlib.Path(path).relative_to(root).as_posix())
            headers, rows, sources = artifact.__wrapped__(context)
        self.assertEqual(len(sources.split('\n')), len(files))
        names = [header if isinstance(header, str) else header[0] for header in headers]
        return [dict(zip(names, row)) for row in rows]

    @staticmethod
    def history(*entries):
        """The message of a history file."""
        return blackboxprotobuf.encode_message({'1': list(entries)}, googleMapsSearches.TYPEDEF)

    def test_a_typed_search_and_a_place(self):
        rows = self.run_on(googleMapsSearches.get_googleMapsSearches, {
            PHONE + 'new_recent_history_cache_search.cs': self.history(PLACE, TEXT),
            PHONE + 'new_car_recent_history_cache_search.cs': self.history(PLACE)})
        self.assertEqual([(row['Place'], row['Search Text'], row['Latitude'], row['URL'], row['Cache File'])
                          for row in rows],
                         [('Made up place', '', 1.5, '', 'new_recent_history_cache_search.cs'),
                          ('', 'made up words', '', '', 'new_recent_history_cache_search.cs'),
                          ('Made up place', '', 1.5, '', 'new_car_recent_history_cache_search.cs')])

    def test_navigated_entries_of_two_users(self):
        rows = self.run_on(googleInitiatedNav.get_googleInitiatedNav, {
            PHONE + 'new_car_recent_history_cache_navigated.cs': self.history(PLACE),
            SECOND + 'new_recent_history_cache_navigated.cs': self.history(PLACE)})
        self.assertEqual([(row['Field 4.1 Text'], row['Latitude'], row['Longitude'], row['Cache File'],
                           row['Android User']) for row in rows],
                         [('Made up place', 1.5, 2.5, 'new_car_recent_history_cache_navigated.cs', '0'),
                          ('Made up place', 1.5, 2.5, 'new_recent_history_cache_navigated.cs', '10')])

    def test_two_differing_copies_of_a_file_give_every_row_once(self):
        other = {'2': 1700000002000000, '4': {'1': b'Only in one copy', '5': {'3': 1.5, '4': 2.5}}}
        second = 'data/user/0/com.google.android.apps.maps/files/'
        for artifact, name in (
                (googleMapsSearches.get_googleMapsSearches, 'new_recent_history_cache_search.cs'),
                (googleInitiatedNav.get_googleInitiatedNav, 'new_recent_history_cache_navigated.cs')):
            with self.subTest(name=name):
                rows = self.run_on(artifact, {PHONE + name: self.history(PLACE),
                                              second + name: self.history(PLACE, other)})
                self.assertEqual(len(rows), 2)

    def test_directions_with_the_real_decoder(self):
        def place(name, latitude):
            return {'1': {'1': {'1': name, '3': {'3': latitude, '4': 2.5}}}}
        def message(fields):
            return {'type': 'message', 'message_typedef': fields, 'name': ''}
        text, number, double = ({'type': kind, 'name': ''} for kind in ('bytes', 'int', 'double'))
        info = message({'1': text, '3': message({'3': double, '4': double})})
        route = message({'1': message({'1': message({'1': info})}), '12': text})
        typedef = {'2': message({'1': message({'1': route})}), '4': number, '5': message({'1': number})}
        body = blackboxprotobuf.encode_message(
            {'2': {'1': {'1': {'1': [place(b'First', 1.5), place(b'Last', 3.5)], '12': b'data'}}},
             '4': 1700000009000, '5': {'1': 1700000000000}}, typedef)
        rows = self.run_on(googleLastTrip.get_googleLastTrip, {PHONE + 'saved_directions.data.cs': body})
        self.assertEqual([(row['Directionality'], row['Place'], row['Latitude'], row['Data']) for row in rows],
                         [('Start', 'First', 1.5, 'data'), ('End', 'Last', 3.5, '')])

    def test_an_entry_that_cannot_be_read_is_logged_and_skipped(self):
        for module, artifact, name in (
                (googleMapsSearches, googleMapsSearches.get_googleMapsSearches, 'new_recent_history_cache_search.cs'),
                (googleInitiatedNav, googleInitiatedNav.get_googleInitiatedNav, 'new_recent_history_cache_navigated.cs')):
            with self.subTest(name=name), mock.patch.object(module, 'logfunc') as log:
                rows = self.run_on(artifact, {PHONE + name: self.history(PLACE, {'9': 1}, PLACE)})
                self.assertEqual((len(rows), log.call_count), (2, 1))

    def test_both_directions_files_are_read(self):
        def place(name):
            return {'1': {'1': {'1': name, '3': {'3': 1.5, '4': 2.5}}}}
        route = {'1': {'1': place(b'First'), '1-1': place(b'Last'), '12': b'data'}}
        decoded = {'2': {'1': route, '3': 1, '4': {'2': 1}}, '4': 1700000009000, '5': {'1': 1700000000000}}
        with mock.patch.object(googleLastTrip, 'decode_protobuf', return_value=(decoded, None)), \
                mock.patch.object(googleLastTrip, 'logfunc') as log:
            rows = self.run_on(googleLastTrip.get_googleLastTrip, {
                PHONE + 'saved_directions.data.cs': b'',
                PHONE + 'directions_as_changed_in_navigation.data.cs': b''})
        log.assert_not_called()
        self.assertEqual([(row['Directionality'], row['Place'], row['Cache File']) for row in rows],
                         [('Start', 'First', 'saved_directions.data.cs'),
                          ('End', 'Last', 'saved_directions.data.cs'),
                          ('Start', 'First', 'directions_as_changed_in_navigation.data.cs'),
                          ('End', 'Last', 'directions_as_changed_in_navigation.data.cs')])


if __name__ == '__main__':
    unittest.main()
