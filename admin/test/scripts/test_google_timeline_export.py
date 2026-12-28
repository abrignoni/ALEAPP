"""Synthetic Google Timeline exports read by the nine googleTimelineExport artifacts.

The layout follows an export made by hand from the location settings of one Android 16
device (private sample). Every value here is made up.
"""
import datetime
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

from scripts.artifacts import googleTimelineExport as module

UTC = datetime.timezone.utc


class Context:
    def __init__(self, root, files):
        self.root = Path(root)
        self.files = list(map(str, files))

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        if not isinstance(path, str):
            raise TypeError('Source-path API requires a string')
        return str(Path(path).relative_to(self.root))


def export():
    return {
        'semanticSegments': [
            {'startTime': '2020-01-02T08:00:00.000-03:00', 'endTime': '2020-01-02T09:30:00.000-03:00',
             'startTimeTimezoneUtcOffsetMinutes': -180, 'endTimeTimezoneUtcOffsetMinutes': -180,
             'visit': {'hierarchyLevel': 0, 'probability': 0.9,
                       'topCandidate': {'placeId': 'PLACE_A', 'semanticType': 'HOME',
                                        'probability': 0.8,
                                        'placeLocation': {'latLng': '-10.5°, -20.25°'}}}},
            {'startTime': '2020-01-02T09:30:00.000-03:00', 'endTime': '2020-01-02T10:00:00.000-03:00',
             'startTimeTimezoneUtcOffsetMinutes': -180, 'endTimeTimezoneUtcOffsetMinutes': -180,
             'activity': {'start': {'latLng': '-10.5°, -20.25°'}, 'end': {'latLng': 'geo:-11,-21'},
                          'distanceMeters': 1500.5, 'probability': 0.7,
                          'topCandidate': {'type': 'WALKING', 'probability': 0.6},
                          'parking': {'location': {'latLng': '-11.0°, -21.0°'},
                                      'startTime': '2020-01-02T10:00:00.000-03:00'}}},
            {'startTime': '2020-01-02T09:00:00.000-03:00', 'endTime': '2020-01-02T11:00:00.000-03:00',
             'timelinePath': [{'point': '-10.6°, -20.3°', 'time': '2020-01-02T09:40:00.000-03:00'},
                              {'point': 'somewhere', 'time': 'yesterday'}]},
            {'startTime': '2020-01-01T00:00:00.000-03:00', 'endTime': '2020-01-05T00:00:00.000-03:00',
             'startTimeTimezoneUtcOffsetMinutes': -180, 'endTimeTimezoneUtcOffsetMinutes': -120,
             'timelineMemory': {'trip': {'distanceFromOriginKms': 300,
                                         'destinations': [{'identifier': {'placeId': 'PLACE_B'}},
                                                          {'identifier': {'placeId': 'PLACE_C'}}]}}},
            {'startTime': '2020-01-03T00:00:00.000Z', 'endTime': '2020-01-03T01:00:00.000Z',
             'somethingNew': {}},
        ],
        'rawSignals': [
            {'position': {'LatLng': '-10.7°, -20.4°', 'accuracyMeters': 20, 'altitudeMeters': 400.5,
                          'source': 'GPS', 'speedMetersPerSecond': 1.25,
                          'timestamp': '2020-01-02T12:00:00.000-03:00'}},
            {'activityRecord': {'timestamp': '2020-01-02T12:00:05.000-03:00',
                                'probableActivities': [{'type': 'STILL', 'confidence': 0.2},
                                                       {'type': 'WALKING', 'confidence': 0.75}]}},
            {'wifiScan': {'deliveryTime': '2020-01-02T12:00:10.000-03:00',
                          'devicesRecords': [{'mac': 0x001122334455, 'rawRssi': -40},
                                             {'mac': -1, 'rawRssi': -90}]}},
            {'wifiScan': {'deliveryTime': '2020-01-02T12:01:10.000-03:00'}},
        ],
        'userLocationProfile': {
            'frequentPlaces': [{'placeId': 'PLACE_A', 'placeLocation': '-10.5°, -20.25°',
                                'label': 'HOME'},
                               {'placeId': 'PLACE_D', 'placeLocation': '-12.0°, -22.0°'}],
            'frequentTrips': [{'waypointIds': ['PLACE_A', 'PLACE_D'], 'startTimeMinutes': 500,
                               'endTimeMinutes': 550, 'durationMinutes': 50,
                               'commuteDirection': 'COMMUTE_DIRECTION_HOME_TO_WORK',
                               'confidence': 0.9,
                               'modeDistribution': [{'mode': 'WALKING', 'rate': 1.0}]}],
            'persona': {'travelModeAffinities': [{'mode': 'WALKING', 'affinity': 1.0}]},
        },
    }


def columns(headers, rows, *names):
    """The named columns of each row, None for a column that is not there."""
    plain = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [tuple(dict(zip(plain, row)).get(name) for name in names) for row in rows]


def at(*parts):
    return datetime.datetime(*parts, tzinfo=UTC)


class GoogleTimelineExportTest(unittest.TestCase):
    def setUp(self):
        module._cache.clear()  # pylint: disable=protected-access
        module._logged.clear()  # pylint: disable=protected-access
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.download = self.root / 'sdcard' / 'Download'
        self.download.mkdir(parents=True)
        self.logs = []
        patcher = mock.patch.object(module, 'logfunc', self.logs.append)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.addCleanup(self.folder.cleanup)

    def write(self, name, content):
        path = self.download / name
        path.write_text(content if isinstance(content, str) else json.dumps(content, ensure_ascii=False),
                        encoding='utf-8')
        return path

    def run_artifact(self, name, *paths):
        func = getattr(module, name).__wrapped__
        return func(Context(self.root, paths))

    def test_visits(self):
        path = self.write('Timeline.json', export())
        headers, rows, source = self.run_artifact('googleTimelineExportVisits', path)
        self.assertEqual(source, str(path))
        self.assertEqual(len(rows), 1)
        row = dict(zip([h[0] if isinstance(h, tuple) else h for h in headers], rows[0]))
        self.assertEqual(row['Start Time'], at(2020, 1, 2, 11, 0))
        self.assertEqual(row['End Time'], at(2020, 1, 2, 12, 30))
        self.assertEqual(row['Start Time (as recorded)'], '2020-01-02T08:00:00.000-03:00')
        self.assertEqual(row['Start UTC Offset Minutes'], -180)
        self.assertEqual((row['Latitude'], row['Longitude']), (-10.5, -20.25))
        self.assertEqual((row['Semantic Type'], row['Place ID']), ('HOME', 'PLACE_A'))
        self.assertEqual((row['Place Probability'], row['Visit Probability']), (0.8, 0.9))
        self.assertEqual(row['Timeless Visit'], '')
        self.assertNotIn('Source File', row)
        self.assertTrue(any('1 semanticSegments' in line and 'not reported' in line
                            for line in self.logs), self.logs)

    def test_activities_read_geo_prefix_and_parking(self):
        path = self.write('Rutas.json', export())
        headers, rows, _ = self.run_artifact('googleTimelineExportActivities', path)
        self.assertEqual(len(rows), 1)
        row = dict(zip([h[0] if isinstance(h, tuple) else h for h in headers], rows[0]))
        self.assertEqual(row['Activity Type'], 'WALKING')
        self.assertEqual(row['Distance (m)'], 1500.5)
        self.assertEqual((row['Start Latitude'], row['Start Longitude']), (-10.5, -20.25))
        self.assertEqual((row['End Latitude'], row['End Longitude']), (-11.0, -21.0))
        self.assertEqual((row['Type Probability'], row['Activity Probability']), (0.6, 0.7))
        self.assertEqual(row['Parking Start Time'], at(2020, 1, 2, 13, 0))
        self.assertEqual((row['Parking Latitude'], row['Parking Longitude']), (-11.0, -21.0))

    def test_path_points_keep_unreadable_values_as_rows(self):
        path = self.write('Timeline.json', export())
        headers, rows, _ = self.run_artifact('googleTimelineExportPathPoints', path)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][:7], (at(2020, 1, 2, 12, 40), at(2020, 1, 2, 12, 0),
                                       at(2020, 1, 2, 14, 0), '2020-01-02T09:40:00.000-03:00',
                                       -10.6, -20.3, 0))
        self.assertEqual((rows[1][0], *rows[1][3:7]), ('', 'yesterday', '', '', 1))
        self.assertTrue(any('1 time value(s)' in line for line in self.logs), self.logs)
        self.assertTrue(any('1 coordinate value(s)' in line for line in self.logs), self.logs)
        self.assertEqual(headers[4], ('Latitude', 'latitude'))

    def test_trips(self):
        path = self.write('Timeline.json', export())
        _, rows, _ = self.run_artifact('googleTimelineExportTrips', path)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][4:6], (-180, -120))
        self.assertEqual(rows[0][6:9], (300, 2, 'PLACE_B, PLACE_C'))

    def test_raw_signals(self):
        path = self.write('Timeline.json', export())
        _, positions, _ = self.run_artifact('googleTimelineExportRawPositions', path)
        self.assertEqual(positions, [(at(2020, 1, 2, 15, 0), -10.7, -20.4,
                                      '2020-01-02T12:00:00.000-03:00', 20, 400.5, 1.25, 'GPS')])
        _, activity, _ = self.run_artifact('googleTimelineExportRawActivity', path)
        self.assertEqual(activity[0][2:5], ('WALKING', 0.75, 'STILL 0.2, WALKING 0.75'))
        _, wifi, _ = self.run_artifact('googleTimelineExportRawWifi', path)
        self.assertEqual(len(wifi), 2)
        self.assertEqual(wifi[0][2:4], (2, '00:11:22:33:44:55 -40, -1 (as stored) -90'))
        self.assertEqual(wifi[1][2:4], (0, ''))

    def test_profile(self):
        path = self.write('Timeline.json', export())
        _, places, _ = self.run_artifact('googleTimelineExportFrequentPlaces', path)
        self.assertEqual([row[:4] for row in places],
                         [('PLACE_A', 'HOME', -10.5, -20.25), ('PLACE_D', '', -12.0, -22.0)])
        _, trips, _ = self.run_artifact('googleTimelineExportFrequentTrips', path)
        self.assertEqual(trips[0][:7], ('PLACE_A, PLACE_D', 500, 550, 50,
                                        'COMMUTE_DIRECTION_HOME_TO_WORK', 'WALKING 1.0', 0.9))

    def test_other_json_files_are_not_read(self):
        other = self.write('notes.json', {'semantic': 1, 'items': []})
        listing = self.write('list.json', '[{"semanticSegments": []}]')
        broken = self.write('broken.json', '{"semanticSegments": [')
        for name in ('googleTimelineExportVisits', 'googleTimelineExportFrequentPlaces'):
            _, rows, source = self.run_artifact(name, other, listing, broken)
            self.assertEqual((rows, source), ([], ''))
        self.assertTrue(any('could not parse broken.json' in line for line in self.logs), self.logs)

    def test_two_exports_are_each_reported(self):
        first = self.write('Timeline.json', export())
        second_doc = export()
        second_doc['userLocationProfile']['frequentPlaces'] = [
            {'placeId': 'PLACE_E', 'placeLocation': '1.0°, 2.0°'}]
        second = self.write('Rutas.json', second_doc)
        mirror = self.root / 'data' / 'media' / '0' / 'Download'
        mirror.mkdir(parents=True)
        copy = mirror / 'Timeline.json'
        copy.write_bytes(first.read_bytes())
        decoy = self.write('decoy.json', {'frequentPlaces': [{'placeId': 'PLACE_X'}]})
        _, rows, source = self.run_artifact('googleTimelineExportFrequentPlaces',
                                            first, copy, second, decoy)
        self.assertEqual(source, f'{first}\n{copy}\n{second}')
        self.assertEqual([(row[0], Path(row[-1]).name) for row in rows],
                         [('PLACE_A', 'Timeline.json'), ('PLACE_D', 'Timeline.json'),
                          ('PLACE_E', 'Rutas.json')])
        self.assertTrue(any('byte-identical' in line for line in self.logs), self.logs)

    def test_raw_signals_of_a_second_account_are_reported_once(self):
        # As on a real device: the second account's export holds only the device's
        # rawSignals, all of which the first account's export holds too.
        first_doc = export()
        repeated = dict(first_doc['rawSignals'][0])
        first_doc['rawSignals'].append(repeated)
        first = self.write('Timeline.json', first_doc)
        second = self.write('Rutas.json', {'rawSignals': first_doc['rawSignals'][:2],
                                           'userLocationProfile': {}})
        names = (str(Path('sdcard/Download/Timeline.json')),
                 str(Path('sdcard/Download/Rutas.json')))
        headers, positions, source = self.run_artifact('googleTimelineExportRawPositions',
                                                       first, second)
        self.assertEqual(source, f'{first}\n{second}')
        # Held twice by the first export and once by the second: two rows, one naming the second.
        wanted = ('Source File', 'Also In')
        self.assertEqual(columns(headers, positions, *wanted), [(None, names[1]), (None, '')])
        headers, activity, _ = self.run_artifact('googleTimelineExportRawActivity', first, second)
        self.assertEqual(columns(headers, activity, *wanted), [(None, names[1])])
        headers, wifi, _ = self.run_artifact('googleTimelineExportRawWifi', first, second)
        self.assertEqual(columns(headers, wifi, *wanted), [(None, None), (None, None)])
        self.assertTrue(any('repeated a signal of an earlier export' in line
                            for line in self.logs), self.logs)
        for name in ('googleTimelineExportVisits', 'googleTimelineExportFrequentPlaces'):
            self.logs.clear()
            headers, rows, _ = self.run_artifact(name, first, second)
            self.assertEqual(set(columns(headers, rows, *wanted)), {(None, None)})
            self.assertTrue(any(line.endswith(f'every row comes from {names[0]}')
                                for line in self.logs), self.logs)

    def test_repeated_signals_do_not_depend_on_the_file_order(self):
        signal = export()['rawSignals'][0]
        once = self.write('Rutas.json', {'rawSignals': [signal]})
        twice = self.write('Timeline.json', {'rawSignals': [signal, signal]})
        names = {path: str(path.relative_to(self.root)) for path in (once, twice)}
        for first, second in ((once, twice), (twice, once)):
            headers, rows, _ = self.run_artifact('googleTimelineExportRawPositions', first, second)
            self.assertEqual(columns(headers, rows, 'Also In'), [(names[second],), ('',)])
            self.assertEqual(columns(headers, rows, 'Source File'),
                             [(names[once],), (names[twice],)] if first == once else [(None,)] * 2)

    def test_section_names_below_the_top_level_are_not_an_export(self):
        path = self.write('backup.json', {'backup': {'rawSignals': [], 'semanticSegments': []}})
        for name in module.__artifacts_v2__:
            _, rows, source = self.run_artifact(name, path)
            self.assertEqual((rows, source), ([], ''))

    def test_the_same_export_held_by_two_android_users(self):
        doc = export()
        paths = []
        for folder in ('sdcard', 'data/media/0', 'storage/emulated/10'):
            path = self.root / folder / 'Download' / 'Timeline.json'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(doc), encoding='utf-8')
            paths.append(path)
        owner, second_user = (str(paths[i].relative_to(self.root)) for i in (0, 2))
        headers, visits, source = self.run_artifact('googleTimelineExportVisits', *paths)
        self.assertEqual(columns(headers, visits, 'Source File'), [(owner,), (second_user,)])
        self.assertEqual(source, '\n'.join(map(str, paths)))
        headers, positions, _ = self.run_artifact('googleTimelineExportRawPositions', *paths)
        self.assertEqual(columns(headers, positions, 'Source File', 'Also In'),
                         [(None, second_user)])

    def test_entries_of_another_type_are_logged_not_reported(self):
        times = {'startTime': '2020-01-01T00:00:00.000Z', 'endTime': '2020-01-02T00:00:00.000Z'}
        for bad in (None, 'text', 1, []):
            trip = {'destinations': [bad, {'identifier': {'placeId': 'PLACE_B'}}]}
            path = self.write('Timeline.json', {
                'semanticSegments': [
                    {**times, 'visit': bad}, {**times, 'activity': bad},
                    {**times, 'timelinePath': bad or {}}, {**times, 'timelineMemory': bad},
                    {**times, 'timelinePath': [bad, {'point': 'unreadable'}]},
                    {**times, 'timelineMemory': {'trip': trip}}, bad],
                'rawSignals': [{'position': bad}, {'activityRecord': bad}, {'wifiScan': bad}, bad,
                               {'wifiScan': {'devicesRecords': [bad, {'mac': 1, 'rawRssi': -5}]}}],
                'userLocationProfile': {'frequentPlaces': [bad], 'frequentTrips': [bad]}})
            rows = {}
            for name in module.__artifacts_v2__:
                self.logs.clear()
                rows[name.replace('googleTimelineExport', '')] = self.run_artifact(name, path)[1]
                self.assertTrue(any('expected form' in line for line in self.logs), (name, bad))
            self.assertEqual({name: len(found) for name, found in rows.items() if found},
                             {'PathPoints': 1, 'Trips': 1, 'RawWifi': 1}, bad)
            self.assertEqual(rows['PathPoints'][0][4:7], ('', '', 1))  # index as in the file
            self.assertEqual(rows['Trips'][0][7:9], (1, 'PLACE_B'))
            self.assertEqual(rows['RawWifi'][0][2], 1)

    def test_a_section_that_is_not_a_list_is_logged(self):
        path = self.write('Timeline.json', {'semanticSegments': {}, 'rawSignals': 'text',
                                            'userLocationProfile': {'frequentPlaces': {},
                                                                    'frequentTrips': 1}})
        for name in module.__artifacts_v2__:
            self.logs.clear()
            self.assertEqual(self.run_artifact(name, path)[1], [])
            self.assertTrue(any('expected form' in line for line in self.logs), name)

    def test_a_count_is_empty_when_its_list_is_not_a_list(self):
        for value, expected in ((None, 0), ([], 0), ({}, ''), ('text', '')):
            path = self.write('Timeline.json', {
                'semanticSegments': [{'timelineMemory': {'trip': {'destinations': value}}}],
                'rawSignals': [{'wifiScan': {'devicesRecords': value}}]})
            _, wifi, _ = self.run_artifact('googleTimelineExportRawWifi', path)
            _, trips, _ = self.run_artifact('googleTimelineExportTrips', path)
            self.assertEqual((wifi[0][2], trips[0][7]), (expected, expected), value)

    def test_an_unreadable_file_is_logged_and_tried_again(self):
        path = self.write('Timeline.json', export())
        for target in ('os.stat', 'open'):
            self.logs.clear()
            module._cache.clear()  # pylint: disable=protected-access
            module._logged.clear()  # pylint: disable=protected-access
            where = module.os if target == 'os.stat' else module
            with mock.patch.object(where, target.rsplit('.', maxsplit=1)[-1],
                                   side_effect=PermissionError(13, 'denied'),
                                   create=target == 'open'):
                for name in ('googleTimelineExportVisits', 'googleTimelineExportRawWifi'):
                    self.assertEqual(self.run_artifact(name, path)[1], [])
            self.assertEqual(sum('could not read Timeline.json' in line for line in self.logs), 1)
            self.assertEqual(len(self.run_artifact('googleTimelineExportVisits', path)[1]), 1)

    def test_source_columns_are_added_only_when_they_tell_rows_apart(self):
        first = self.write('Timeline.json', export())
        other = export()
        other['rawSignals'] = [{'position': {'LatLng': '1.0°, 2.0°'}}]
        second = self.write('Rutas.json', other)
        for name in module.__artifacts_v2__:
            for paths in ((first,), (first, second)):
                headers, rows, _ = self.run_artifact(name, *paths)
                self.assertTrue(all(len(row) == len(headers) for row in rows), name)
                # Only the first export holds activity records and Wi-Fi scans.
                differs = len(paths) == 2 and name[20:] not in ('RawActivity', 'RawWifi')
                self.assertEqual('Source File' in headers, differs, name)
                self.assertNotIn('Also In', headers)

    def test_profile_values_of_another_type_are_logged(self):
        for profile, waypoints in ((['x'], None), ({'frequentTrips': [
                {'waypointIds': ['PLACE_A', None, {}, 'PLACE_B']}]}, 'PLACE_A, PLACE_B')):
            self.logs.clear()
            path = self.write('Timeline.json', {'userLocationProfile': profile})
            _, rows, _ = self.run_artifact('googleTimelineExportFrequentTrips', path)
            self.assertEqual([row[0] for row in rows], [waypoints] if waypoints else [])
            self.assertTrue(any('expected form' in line for line in self.logs), self.logs)

    def test_an_unknown_raw_signal_is_logged(self):
        path = self.write('Timeline.json', {'rawSignals': [{'somethingNew': {}}, None]})
        self.run_artifact('googleTimelineExportRawPositions', path)
        self.assertTrue(any('2 rawSignals' in line for line in self.logs), self.logs)

    def test_memory_without_a_trip_is_logged_not_reported(self):
        times = {'startTime': '2020-01-01T00:00:00.000Z', 'endTime': '2020-01-02T00:00:00.000Z'}
        path = self.write('Timeline.json', {'semanticSegments': [
            {**times, 'timelineMemory': memory}
            for memory in ({}, {'trip': None}, None, {'trip': {'distanceFromOriginKms': 5}})]})
        _, rows, _ = self.run_artifact('googleTimelineExportTrips', path)
        self.assertEqual([row[6:9] for row in rows], [(5, 0, '')])
        self.assertTrue(any('3 entr(y/ies)' in line for line in self.logs), self.logs)

    def test_cache_follows_a_file_changed_to_the_same_size(self):
        path = self.write('Timeline.json', {'rawSignals': [], 'userLocationProfile': {
            'frequentPlaces': [{'placeId': 'PLACE_A'}]}})
        size, modified = path.stat().st_size, path.stat().st_mtime_ns
        self.run_artifact('googleTimelineExportFrequentPlaces', path)
        path.write_text(path.read_text(encoding='utf-8').replace('PLACE_A', 'PLACE_B'),
                        encoding='utf-8')
        os.utime(path, ns=(modified + 10**9, modified + 10**9))
        self.assertEqual(path.stat().st_size, size)
        _, rows, _ = self.run_artifact('googleTimelineExportFrequentPlaces', path)
        self.assertEqual([row[0] for row in rows], ['PLACE_B'])

    def test_cache_follows_a_changed_file(self):
        path = self.write('Timeline.json', export())
        _, rows, _ = self.run_artifact('googleTimelineExportFrequentPlaces', path)
        self.assertEqual(len(rows), 2)
        changed = export()
        changed['userLocationProfile']['frequentPlaces'].append(
            {'placeId': 'PLACE_F', 'placeLocation': '3.0°, 4.0°', 'label': 'WORK'})
        self.write('Timeline.json', changed)
        _, rows, _ = self.run_artifact('googleTimelineExportFrequentPlaces', path)
        self.assertEqual(len(rows), 3)

    def test_each_file_is_parsed_once_for_all_artifacts(self):
        paths = [self.write('Timeline.json', export()), self.write('a_notes.json', {'items': []}),
                 self.write('Rutas.json', {'rawSignals': []}),
                 self.write('broken.json', '{"semanticSegments": [')]
        with mock.patch.object(module.json, 'load', wraps=json.load) as load:
            for name in module.__artifacts_v2__:
                self.run_artifact(name, *paths)
        self.assertEqual(load.call_count, 3)  # a_notes.json is not opened as an export
        self.assertEqual(sum('could not parse' in line for line in self.logs), 1)

    def test_unusual_times_and_coordinates(self):
        # Not seen in the checked export: a time that leaves the calendar in UTC keeps the other
        # rows, and small coordinates may be written with an exponent.
        doc = export()
        doc['semanticSegments'][2]['timelinePath'] = [
            {'point': '1.0E-4°, -2.5e-05°', 'time': '2020-01-02T09:40:00.000-03:00'},
            {'point': '91.0°, 0.0°', 'time': '9999-12-31T23:00:00.000-03:00'},
            {'point': '1.0°, 2.0°', 'time': '2020-01-02T09:40:00.000'}]
        path = self.write('Timeline.json', doc)
        _, rows, _ = self.run_artifact('googleTimelineExportPathPoints', path)
        self.assertEqual([(row[0], row[4], row[5]) for row in rows],
                         [(at(2020, 1, 2, 12, 40), 0.0001, -0.000025), ('', '', ''),
                          ('', 1.0, 2.0)])

    def test_byte_order_mark_and_empty_sections(self):
        path = self.write('Timeline.json', '﻿{"semanticSegments": [], "rawSignals": []}')
        for name in ('googleTimelineExportVisits', 'googleTimelineExportRawWifi',
                     'googleTimelineExportFrequentTrips'):
            _, rows, source = self.run_artifact(name, path)
            self.assertEqual((rows, source), ([], str(path)))


if __name__ == '__main__':
    unittest.main()
