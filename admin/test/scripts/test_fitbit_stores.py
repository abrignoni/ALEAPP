"""Fitbit: the start of an exercise, and records held in both the older and the newer databases.
All values here are made up."""
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import fitbit

FOLDER = 'data/data/com.fitbit.FitbitMobile/databases/'
# 1 March 2024 10:00:00 in New York (UTC-5)
START = 1709305200000
# 10:00:00 on 1 January 1970 in New York, as the app stores a time of day
CLOCK = 15 * 3600 * 1000
LINK = 'https://example.com/date/2024-03-01/2024-03-01/1sec/time/10:00:00/10:20:00.json'


def table(name, columns, rows):
    marks = ','.join('?' * len(columns.split(',')))
    return [(f'CREATE TABLE {name} ({columns})', ())] + [(f'INSERT INTO {name} VALUES ({marks})', row) for row in rows]


def run(function, stores):
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder)
        files = []
        for relative, statements in stores.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            db = sqlite3.connect(path)
            for sql, values in statements:
                db.execute(sql, values)
            db.commit()
            db.close()
            files.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
        headers, rows, _source = function.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


PROFILE = table('PROFILE', 'TIME_ZONE', [('America/New_York',)])
LOG = ('SERVER_ID INTEGER, LOG_DATE INTEGER, TIME_CREATED INTEGER, START_TIME INTEGER, HEART_RATE_LINK TEXT, '
       'DETAILS_ID TEXT, CALORIES INTEGER, CALORIES_ON_SERVER INTEGER, DISTANCE REAL, DISTANCE_UNIT TEXT, '
       'DURATION INTEGER')


def log(*rows):
    return table('ACTIVITY_LOG_ENTRY', LOG, rows)


class ActivityStart(unittest.TestCase):
    def start(self, log_date, clock=CLOCK, link=LINK, profile=True, created=5):
        stores = {FOLDER + 'activity_db': log((1, log_date, created, clock, link, None, -1, 120, 2.5, 'Kilometer', 1200))}
        if profile:
            stores[FOLDER + 'fitbit-db'] = PROFILE
        row, = run(fitbit.get_fitbit_activity, stores)
        moment = row['Start Time']
        return (int(moment.timestamp() * 1000) if moment else ''), row['Start Time Source'], row

    def test_a_log_date_that_is_the_start_is_used(self):
        moment, source, row = self.start(START)
        self.assertEqual((moment, source), (START, 'Log date'))
        self.assertEqual(row['Calories'], 120)

    def test_a_log_date_that_is_the_save_time_is_not(self):
        self.assertEqual(self.start(START + 7 * 3600000 + 123456)[:2], (START, 'Stored local date and time'))

    def test_the_same_clock_time_in_another_zone_keeps_the_log_date(self):
        self.assertEqual(self.start(START + 3 * 3600000)[:2], (START + 3 * 3600000, 'Log date'))

    def test_no_link_and_another_clock_time_gives_no_start(self):
        self.assertEqual(self.start(START + 123456, link=None)[:2], ('', 'Not established'))

    def test_no_link_and_the_same_clock_time_keeps_the_log_date(self):
        self.assertEqual(self.start(START, link=None)[:2], (START, 'Log date'))

    def test_no_zone_keeps_a_log_date_earlier_than_the_record(self):
        self.assertEqual(self.start(START, profile=False, created=START + 1300000)[:2], (START, 'Log date, not checked'))

    def test_no_zone_and_a_log_date_at_the_save_time_gives_no_start(self):
        self.assertEqual(self.start(START, profile=False, created=START + 1000)[:2], ('', 'Not established'))


class BothGenerations(unittest.TestCase):
    def test_an_exercise_in_both_is_listed_once_with_the_newer_start(self):
        newer = table('exercise', 'id INTEGER, startTime INTEGER, activityName TEXT, averageHeartRate INTEGER',
                      [(1, START, 'Run', 101), (2, START, 'Walk', 90)]) \
            + table('exercise_details', 'logId INTEGER, steps INTEGER', [(2, 900)])
        rows = run(fitbit.get_fitbit_activity, {
            FOLDER + 'activity_db': log((1, START + 99999, 5, CLOCK, LINK, None, 80, 120, 2.5, 'Kilometer', 1200)),
            FOLDER + 'activity_database': newer, FOLDER + 'fitbit-db': PROFILE})
        self.assertEqual([(r['Log ID'], r['Start Time Source'], r['Calories'], r['Steps'], r['Avg Heart Rate'])
                          for r in rows],
                         [('1', 'Newer database', 80, '', 101), ('2', 'Newer database', '', 900, 90)])

    def test_a_gps_point_in_both_is_listed_once_in_metres(self):
        rows = run(fitbit.get_fitbit_exercise, {
            FOLDER + 'activity_db': log((1, START, 5, CLOCK, LINK, 'uuid', 80, 120, 2.5, 'Kilometer', 1200)),
            FOLDER + 'exercise_db': table(
                'EXERCISE_EVENT', 'TIME, LABEL, LATITUDE, LONGITUDE, ACCURACY, ALTITUDE, SPEED, SESSION_ID',
                [(START + 500, 'location', 1.0, 2.0, 10.0, 100.0, 5.0, 'uuid')]),
            FOLDER + 'activity_database': table(
                'exercise_track_point', 'time, latitude, longitude, accuracy, elevation, speed, logId',
                [(START, 1.0, 2.0, 0.003, 0.1, 5.0, 1), (START + 1000, 1.0, 2.0, 0.003, 0.1, 5.0, 1)])})
        self.assertEqual([(r['Session ID'], r['Accuracy (meters)'], r['Altitude (meters)']) for r in rows],
                         [('uuid', 3.05, 100.0), ('uuid', 3.0, 100.0)])

    def test_a_sleep_record_in_both_is_listed_once(self):
        rows = run(fitbit.get_fitbit_sleep_summary, {
            FOLDER + 'sleep': table('SLEEP_LOG', 'LOG_ID, START_TIME, DURATION', [(1, START, 60000), (2, START, 60000)]),
            FOLDER + 'sleep-database': table(
                'sleep_log', 'logId, startTime, endTime, durationAsleep',
                [(1, '2024-03-01T10:00:00-05:00[America/New_York]', '2024-03-01T11:00:00-05:00[America/New_York]', 90)])})
        self.assertEqual([(r['Log ID'], int(r['Start Time'].timestamp() * 1000), r['Minutes Asleep']) for r in rows],
                         [('1', START, 1.5), ('2', START, '')])

    def test_storage_views_are_one_and_a_second_user_is_kept(self):
        device = table('core_device', 'lastSyncTime, deviceName, deviceType', [(START, 'Watch', b'TRACKER')])
        rows = run(fitbit.get_fitbit_device, {
            FOLDER + 'device_database': device,
            FOLDER.replace('data/data', 'data/user/0') + 'device_database': device,
            FOLDER.replace('data/data', 'data/user/10') + 'device_database': device})
        self.assertEqual([(r['Android User'], r['Device Type']) for r in rows], [('0', 'TRACKER'), ('10', 'TRACKER')])

    def test_a_rollback_snapshot_belongs_to_its_user(self):
        rows = run(fitbit.get_fitbit_device, {
            'data/misc_ce/10/rollback/123/com.fitbit.FitbitMobile/databases/device_database':
                table('core_device', 'lastSyncTime, deviceName', [(START, 'Watch')])})
        self.assertEqual([r['Android User'] for r in rows], ['10'])

    def test_a_snapshot_row_uses_the_zone_of_its_own_profile(self):
        old = 'data/misc_ce/0/rollback/123/com.fitbit.FitbitMobile/databases/'
        saved = START + 7 * 3600000 + 123456
        row = (saved, saved, CLOCK, LINK, None, 80, 120, 2.5, 'Kilometer', 1200)
        rows = run(fitbit.get_fitbit_activity, {
            old + 'activity_db': log((1, *row)), old + 'fitbit-db': PROFILE,
            FOLDER + 'activity_db': log((2, *row)),
            FOLDER + 'fitbit-db': table('PROFILE', 'TIME_ZONE', [('America/Los_Angeles',)])})
        self.assertEqual({r['Log ID']: int(r['Start Time'].timestamp() * 1000) for r in rows},
                         {'1': START, '2': START + 3 * 3600000})

    def test_a_live_daily_total_is_kept_over_an_older_copy(self):
        old = 'data/misc_ce/0/rollback/123/com.fitbit.FitbitMobile/databases/'
        rows = run(fitbit.get_fitbit_daily_totals, {
            old + 'activity_database': table('StepsPerDay', 'date, value', [(19783, 200)]),
            FOLDER + 'activity_database': table('StepsPerDay', 'date, value', [(19783, 500)])})
        self.assertEqual([r['Steps'] for r in rows], [500])

    def test_an_empty_live_value_is_filled_from_another_copy(self):
        old = 'data/misc_ce/0/rollback/123/com.fitbit.FitbitMobile/databases/'
        rows = run(fitbit.get_fitbit_daily_totals, {
            old + 'activity_database': table('StepsPerDay', 'date, value', [(19783, 500), (19784, None)]),
            FOLDER + 'activity_database': table('StepsPerDay', 'date, value', [(19783, None), (19784, 7)])})
        self.assertEqual([r['Steps'] for r in rows], [500, 7])

    def test_the_live_session_link_is_kept_over_an_older_copy(self):
        old = 'data/misc_ce/0/rollback/123/com.fitbit.FitbitMobile/databases/'
        link = 'SERVER_ID, DETAILS_ID'
        point = table('exercise_track_point', 'time, latitude, longitude, accuracy, elevation, speed, logId',
                      [(START, 1.5, 2.5, 0.01, 0.02, 3.0, 7)])
        row, = run(fitbit.get_fitbit_exercise, {
            old + 'activity_db': table('ACTIVITY_LOG_ENTRY', link, [(7, 'old')]),
            FOLDER + 'activity_db': table('ACTIVITY_LOG_ENTRY', link, [(7, 'live')]),
            FOLDER + 'activity_database': point})
        self.assertEqual(row['Session ID'], 'live')


class OtherLists(unittest.TestCase):
    def test_a_notification_that_is_not_json_is_kept(self):
        rows = run(fitbit.get_fitbit_watch_notifications, {FOLDER + 'device_notification.db': table(
            'notification', 'id, app_id, data',
            [(1, 'app', json.dumps({'timestamp': START, 'title': 'T', 'message': 'M'})), (2, 'app', '{')])})
        self.assertEqual([(r['Title'], r['Message']) for r in rows], [('T', 'M'), ('', '{')])

    def test_daily_totals_join_both_stores_on_the_date(self):
        midnight = START - 10 * 3600000
        rows = run(fitbit.get_fitbit_daily_totals, {
            FOLDER + 'activity_database': table('StepsPerDay', 'date, value', [(19783, 500)]),
            FOLDER + 'fitbit-db': PROFILE + table(
                'GOAL', 'START_DATE, GOAL_TYPE, RESULT, TARGET',
                [(midnight, 'STEPS_GOAL', 400.0, 10000.0), (midnight, 'FLOORS_GOAL', 3.0, 10.0),
                 (midnight + 86400000, 'STEPS_GOAL', 0.0, 10000.0)])})
        self.assertEqual([(r['Date'], r['Steps'], r['Floors'], r['Step Goal']) for r in rows],
                         [('2024-03-01', 500, 3.0, 10000.0)])


if __name__ == '__main__':
    unittest.main()
