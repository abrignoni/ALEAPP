"""Builds the synthetic extractions used by the Google Timeline Export test cases
(googleTimelineExport.py).

Every value is invented: the places are random offsets from a point in Buenos Aires chosen
for the test, Place IDs carry the text SYNTH, MAC addresses are locally administered (second
bit of the first byte set) and the times are generated. Only the structure is taken from an
export made by hand on one Android 16 device (private sample): the top-level sections, the
keys and their order in each kind of entry, which keys are optional, the value formats
(times as ISO 8601 text with milliseconds and an offset, coordinates as "<lat>°, <lng>°",
MACs as integers), the enumerations seen, and the file layout (UTF-8, two-space
indentation).

These cases are built:

* ``synthetic_android16``: the export saved as Download/Rutas.json, the name the picker
  offered on that Spanish-language device. Visits, activities (with and without
  probability, some with parking), two-hour timelinePath segments without offset fields,
  trip summaries with and without offset fields and one without destinations, a visit
  whose offset minutes differ from the offset in its time text (seen on the
  private sample), positions with and without altitude and speed, activity records, Wi-Fi scans
  with and without devicesRecords, and a profile with labelled and unlabelled places,
  frequent trips and a persona. Beside it, two JSON files that are not exports:
  Download/other.json and Download/Records.json in the older Takeout layout; both must
  give no rows.
* ``synthetic_two_accounts``: two exports of one device, one per Google account, saved as
  Download/Timeline.json and Documents/Timeline (1).json. As on the real device, the second
  account's export holds rawSignals only, the device's own (those of the first export less
  its last three), and an empty userLocationProfile: its raw signals are reported once,
  under the first export, with Also In naming the second. The second file is found outside
  Download by its name.

Usage: python google_timeline_export_fixture.py <output folder>
Writes one zip per case into the folder and prints their names and sizes.
"""
import datetime
import json
from pathlib import Path
import random
import sys
import zipfile

CENTRE = (-34.6000000, -58.4000000)
ZONE = datetime.timezone(datetime.timedelta(hours=-3))
ZIP_TIME = (2026, 12, 2, 0, 0, 0)


def iso(moment):
    return moment.isoformat(timespec='milliseconds')


def lat_lng(lat, lng):
    return f'{lat:.7f}°, {lng:.7f}°'


class Builder:
    def __init__(self, seed, start, days):
        self.rng = random.Random(seed)
        self.start = start
        self.days = days
        self.places = [self._place(index) for index in range(6)]

    def _place(self, index):
        lat = CENTRE[0] + self.rng.uniform(-0.05, 0.05)
        lng = CENTRE[1] + self.rng.uniform(-0.05, 0.05)
        token = ''.join(self.rng.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-')
                        for _ in range(17))
        return {'id': f'ChIJSYNTH{index}{token}', 'lat': lat, 'lng': lng}

    def _near(self, place, spread=0.0004):
        return (place['lat'] + self.rng.uniform(-spread, spread),
                place['lng'] + self.rng.uniform(-spread, spread))

    def _visit(self, begin, end, place, semantic):
        visit = {'hierarchyLevel': 0, 'probability': round(self.rng.uniform(0.6, 0.95), 2),
                 'topCandidate': {'placeId': place['id'], 'semanticType': semantic,
                                  'probability': self.rng.uniform(0.3, 0.99),
                                  'placeLocation': {'latLng': lat_lng(place['lat'], place['lng'])}}}
        return {'startTime': iso(begin), 'endTime': iso(end),
                'startTimeTimezoneUtcOffsetMinutes': -180, 'endTimeTimezoneUtcOffsetMinutes': -180,
                'visit': visit}

    def _activity(self, begin, end, origin, target, index):
        kind = ('IN_PASSENGER_VEHICLE', 'WALKING', 'IN_BUS', 'MOTORCYCLING',
                'UNKNOWN_ACTIVITY_TYPE')[index % 5]
        activity = {'start': {'latLng': lat_lng(*self._near(origin))},
                    'end': {'latLng': lat_lng(*self._near(target))},
                    'distanceMeters': self.rng.uniform(150, 9000)}
        if index % 3:
            activity['probability'] = self.rng.uniform(0.4, 0.99)
        activity['topCandidate'] = {'type': kind, 'probability': self.rng.uniform(0.0, 0.99)}
        if index % 4 == 1:
            activity['parking'] = {'location': {'latLng': lat_lng(*self._near(target))},
                                   'startTime': iso(end)}
        return {'startTime': iso(begin), 'endTime': iso(end),
                'startTimeTimezoneUtcOffsetMinutes': -180, 'endTimeTimezoneUtcOffsetMinutes': -180,
                'activity': activity}

    def _path(self, begin, place):
        points = []
        for minute in sorted(self.rng.sample(range(0, 120), self.rng.randint(1, 5))):
            points.append({'point': lat_lng(*self._near(place, 0.003)),
                           'time': iso(begin + datetime.timedelta(minutes=minute))})
        return {'startTime': iso(begin), 'endTime': iso(begin + datetime.timedelta(hours=2)),
                'timelinePath': points}

    def segments(self):
        home, work = self.places[0], self.places[1]
        out = []
        index = 0
        for day in range(self.days):
            base = self.start + datetime.timedelta(days=day)
            leave = base + datetime.timedelta(hours=8, minutes=self.rng.randint(0, 40))
            arrive = leave + datetime.timedelta(minutes=self.rng.randint(20, 50))
            back = base + datetime.timedelta(hours=17, minutes=self.rng.randint(0, 50))
            home_again = back + datetime.timedelta(minutes=self.rng.randint(20, 50))
            errand = self.places[2 + day % 4]
            out.append(self._path(base + datetime.timedelta(hours=6), home))
            out.append(self._visit(base, leave, home, 'INFERRED_HOME' if day % 2 else 'HOME'))
            out.append(self._activity(leave, arrive, home, work, index))
            out.append(self._path(base + datetime.timedelta(hours=8), work))
            out.append(self._visit(arrive, back, work, 'INFERRED_WORK'))
            out.append(self._activity(back, home_again, work, errand, index + 1))
            out.append(self._visit(home_again, home_again + datetime.timedelta(minutes=40),
                                   errand, ('UNKNOWN', 'SEARCHED_ADDRESS', 'ALIASED_LOCATION')[day % 3]))
            index += 2
        # A segment whose offset minutes differ from the offset in its text.
        odd = out[1]
        odd['startTimeTimezoneUtcOffsetMinutes'] = -120
        odd['endTimeTimezoneUtcOffsetMinutes'] = -120
        out[4]['visit']['isTimelessVisit'] = False
        first = self.start
        last = self.start + datetime.timedelta(days=self.days)
        out.append({'startTime': iso(first), 'endTime': iso(last),
                    'startTimeTimezoneUtcOffsetMinutes': -180,
                    'endTimeTimezoneUtcOffsetMinutes': -180,
                    'timelineMemory': {'trip': {'distanceFromOriginKms': 12, 'destinations': [
                        {'identifier': {'placeId': self.places[2]['id']}},
                        {'identifier': {'placeId': self.places[3]['id']}}]}}})
        out.append({'startTime': iso(first), 'endTime': iso(first + datetime.timedelta(days=1)),
                    'timelineMemory': {'trip': {'distanceFromOriginKms': 4, 'destinations': [
                        {'identifier': {'placeId': self.places[4]['id']}}]}}})
        out.append({'startTime': iso(first), 'endTime': iso(first + datetime.timedelta(hours=5)),
                    'startTimeTimezoneUtcOffsetMinutes': -180,
                    'endTimeTimezoneUtcOffsetMinutes': -180,
                    'timelineMemory': {'trip': {'distanceFromOriginKms': 0}}})
        out.sort(key=lambda segment: segment['startTime'])
        return out

    def raw_signals(self):
        out = []
        moment = self.start + datetime.timedelta(days=self.days - 1, hours=9)
        sources = ('WIFI', 'WIFI_ONLY', 'GPS', 'CELL', 'UNKNOWN')
        activities = ('STILL', 'IN_ROAD_VEHICLE', 'IN_VEHICLE', 'ON_FOOT', 'WALKING', 'UNKNOWN',
                      'TILTING')
        for index in range(30):
            moment += datetime.timedelta(seconds=self.rng.randint(30, 900))
            source = sources[index % 5]
            lat, lng = self._near(self.places[index % 3], 0.002)
            position = {'LatLng': lat_lng(lat, lng),
                        'accuracyMeters': self.rng.choice((5, 13, 20, 300, 1200))}
            if source != 'WIFI_ONLY':
                position['altitudeMeters'] = self.rng.uniform(5, 40)
            position['source'] = source
            position['timestamp'] = iso(moment)
            if source != 'WIFI_ONLY':
                position['speedMetersPerSecond'] = self.rng.choice((0.0, 0.4, 1.3, 9.5))
            out.append({'position': position})
            if index % 2 == 0:
                names = self.rng.sample(activities, self.rng.randint(1, 4))
                weights = [self.rng.random() for _ in names]
                total = sum(weights)
                out.append({'activityRecord': {'probableActivities': [
                    {'type': name, 'confidence': round(weight / total, 6)}
                    for name, weight in zip(names, weights)],
                    'timestamp': iso(moment - datetime.timedelta(seconds=40))}})
            if index % 3 != 2:
                scan = {'deliveryTime': iso(moment)}
                if index % 4:
                    scan['devicesRecords'] = [
                        {'mac': 0x020000000000 | self.rng.getrandbits(40),
                         'rawRssi': self.rng.randint(-95, -35)}
                        for _ in range(self.rng.randint(1, 6))]
                out.append({'wifiScan': scan})
        return out

    def profile(self):
        home, work = self.places[0], self.places[1]
        places = []
        for index, place in enumerate(self.places):
            entry = {'placeId': place['id'], 'placeLocation': lat_lng(place['lat'], place['lng'])}
            if index < 2:
                entry['label'] = ('HOME', 'WORK')[index]
            places.append(entry)
        trips = []
        for day in range(3):
            start = day * 1440 + 500 + self.rng.randint(0, 40)
            duration = self.rng.randint(35, 55)
            trips.append({'waypointIds': [home['id'], work['id']],
                          'modeDistribution': [{'mode': 'IN_PASSENGER_VEHICLE', 'rate': 0.75},
                                               {'mode': 'WALKING', 'rate': 0.25}],
                          'startTimeMinutes': start, 'endTimeMinutes': start + duration,
                          'durationMinutes': duration, 'confidence': self.rng.uniform(0.5, 0.95),
                          'commuteDirection': 'COMMUTE_DIRECTION_HOME_TO_WORK'})
        trips.append({'waypointIds': [work['id'], self.places[3]['id'], home['id']],
                      'modeDistribution': [{'mode': 'IN_BUS', 'rate': 1.0}],
                      'startTimeMinutes': 2400, 'endTimeMinutes': 2460, 'durationMinutes': 60,
                      'confidence': 0.6, 'commuteDirection': 'COMMUTE_DIRECTION_WORK_TO_HOME'})
        return {'frequentPlaces': places, 'frequentTrips': trips,
                'persona': {'travelModeAffinities': [
                    {'mode': 'IN_PASSENGER_VEHICLE', 'affinity': 0.7},
                    {'mode': 'WALKING', 'affinity': 0.3}]}}

    def export(self):
        return {'semanticSegments': self.segments(), 'rawSignals': self.raw_signals(),
                'userLocationProfile': self.profile()}


def dump(document):
    return json.dumps(document, indent=2, ensure_ascii=False).encode('utf-8')


def write_zip(path, members):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, data in members:
            info = zipfile.ZipInfo(name, ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)


def build(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    start = datetime.datetime(2025, 3, 10, tzinfo=ZONE)
    first_account = Builder(2, start, 2).export()
    # The second account of the same device, with no history of its own: rawSignals only (the
    # device's, as in the first account's export, less a few), an empty profile.
    second_account = {'rawSignals': first_account['rawSignals'][:-3],
                      'userLocationProfile': {}}
    cases = {
        'google_timeline_export_synthetic_android16.zip': [
            ('TIMELINE_SYNTH_A16/sdcard/Download/Rutas.json',
             dump(Builder(1, start, 5).export())),
            ('TIMELINE_SYNTH_A16/sdcard/Download/other.json',
             dump({'items': [{'name': 'not a Timeline export'}]})),
            ('TIMELINE_SYNTH_A16/sdcard/Download/Records.json',
             dump({'locations': [{'latitudeE7': -346000000, 'longitudeE7': -584000000,
                                  'timestamp': '2025-03-10T12:00:00Z'}]})),
        ],
        'google_timeline_export_synthetic_two_accounts.zip': [
            ('TIMELINE_SYNTH_TWO/sdcard/Download/Timeline.json', dump(first_account)),
            ('TIMELINE_SYNTH_TWO/sdcard/Documents/Timeline (1).json', dump(second_account)),
        ],
    }
    for name, members in cases.items():
        write_zip(folder / name, members)
        print(name, (folder / name).stat().st_size)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    build(sys.argv[1])
