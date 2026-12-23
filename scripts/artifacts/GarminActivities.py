__artifacts_v2__ = {
    "get_garmin_activities": {
        "name": "GarminActivities",
        "description": "One row per activity, unioning the Garmin Connect cache-database "
                       "(activity_details and activity_summaries) and gcm_cache.db (json_activities "
                       "ACTIVITY_DETAILS), keyed on Activity ID within each Android user.",
        "author": "Fabian Nunes {fabiannunes12@gmail.com}, Kevin Pagano (@stark4n6), Claude",
        "creation_date": "2023-02-24",
        "last_update_date": "2026-12-23",
        "requirements": "Python 3.7 or higher",
        "category": "Health & Fitness",
        "notes": "Replaces the former Cache DB Activities and GCM Cache Activities lists, which "
                 "reported activities from the two stores separately. The cache-database is the "
                 "base; gcm_cache.db fills a blank field and adds any activity the cache-database "
                 "does not hold (on pixel3_a12 the cache-database activity tables are empty and all "
                 "rows come from gcm_cache.db). Source Store names the store(s) a row was built "
                 "from. On the activities present in both stores the mapped fields agreed except "
                 "for rounding in the stored numbers, the GMT time format, and Owner ID, which the "
                 "two stores record differently (see below). Start Timestamp is read from "
                 "startTimeGMT in either store and shown in UTC. Last Updated is the summary "
                 "lastUpdate when a summary JSON exists, the activity_details lastUpdated otherwise, "
                 "read as Unix milliseconds and shown in UTC; the module does not map a Last Updated "
                 "value from gcm_cache.db, so it is blank for a gcm-only row. On the tested images "
                 "Last Updated held one value per image, and is blank on pixel3_a12, which has no "
                 "summary rows. Owner ID held one value on each tested image: the cache-database "
                 "stores it as a numeric ownerId and gcm_cache.db as the account display name, so a "
                 "gcm-only row shows that instead, and on pixel3_a11 the stored ownerId was -1. The "
                 "GPS track is in the Garmin - Activity Track list. Every Android user's databases "
                 "are read and Android User names the user.",
        "paths": ('*/com.garmin.android.apps.connectmobile/databases/cache-database*',
                  '*/com.garmin.android.apps.connectmobile/databases/gcm_cache.db*'),
        "output_types": "standard",
        "artifact_icon": "activity",
        "sample_data": {
            "hickman_a13": "Android 13 | com.garmin.android.apps.connectmobile vc 6998 | 20 rows",
            "pixel3_a11": "Android 11 | com.garmin.android.apps.connectmobile vc 5598 | 3 rows",
            "pixel3_a12": "Android 12 | com.garmin.android.apps.connectmobile vc 6255 | 6 rows",
            "pixel7a_a14": "Android 14 | com.garmin.android.apps.connectmobile vc 8806 | 0 rows",
        },
    }
}

import datetime
import json
import sqlite3

from scripts.artifacts.storagePathViews import user_files
from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly

# Fields carried on each activity record, in output order.
_FIELDS = ('start', 'last_updated', 'name', 'type', 'location', 'distance', 'duration',
           'moving_duration', 'elev_gain', 'elev_loss', 'avg_speed', 'max_speed', 'avg_hr',
           'max_hr', 'avg_cadence', 'max_cadence', 'steps', 'calories', 'vo2max', 'start_lat',
           'start_lon', 'end_lat', 'end_lon', 'owner')

_CACHE_SQL = '''
    SELECT * FROM (
        SELECT activity_details.activityId, abd.json, lastUpdated, lastUpdate, activityName,
               activity_details.startTimeGMT, activityTypeKey, distance, duration, movingDuration,
               elevationGain, elevationLoss, averageSpeed, maxSpeed, startLatitude, startLongitude,
               ownerId, calories, averageHR, maxHR, averageRunningCadenceInStepsPerMinute,
               maxRunningCadenceInStepsPerMinute, steps, v02MaxValue
        FROM activity_details
        LEFT JOIN activity_summaries abd ON activity_details.activityId = abd.activityId
        UNION
        SELECT activity_summaries.activityId, json, lastUpdated, lastUpdate, activityName,
               acd.startTimeGMT, activityTypeKey, distance, duration, movingDuration,
               elevationGain, elevationLoss, averageSpeed, maxSpeed, startLatitude, startLongitude,
               ownerId, calories, averageHR, maxHR, averageRunningCadenceInStepsPerMinute,
               maxRunningCadenceInStepsPerMinute, steps, v02MaxValue
        FROM activity_summaries
        LEFT JOIN activity_details acd ON activity_summaries.activityId = acd.activityId
    ) AS t
    GROUP BY activityId
    '''


def _ms_to_utc(value):
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, TypeError, OverflowError, OSError):
        return ''


def _norm_gmt(value):
    """cache 'YYYY-MM-DD HH:MM:SS' or gcm ISO 'YYYY-MM-DDTHH:MM:SS.0' -> aware UTC datetime."""
    if not value:
        return ''
    text = str(value)[:19].replace('T', ' ')
    try:
        return datetime.datetime.strptime(text, '%Y-%m-%d %H:%M:%S').replace(
            tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError):
        return ''


def _g(obj, *path):
    for key in path:
        if not isinstance(obj, dict):
            return None
        obj = obj.get(key)
    return obj


def _cache_rec(row):
    """Build an activity record from a cache-database union row."""
    if row[1] is not None:
        d = json.loads(row[1])
        return {
            'start': _norm_gmt(d.get('startTimeGMT')),
            'last_updated': _ms_to_utc(row[3]),
            'name': d.get('activityName'),
            'type': _g(d, 'activityType', 'typeKey'),
            'location': d.get('locationName'),
            'distance': d.get('distance'),
            'duration': d.get('duration'),
            'moving_duration': d.get('movingDuration'),
            'elev_gain': d.get('elevationGain'),
            'elev_loss': d.get('elevationLoss'),
            'avg_speed': d.get('averageSpeed'),
            'max_speed': d.get('maxSpeed'),
            'avg_hr': d.get('averageHR'),
            'max_hr': d.get('maxHR'),
            'avg_cadence': d.get('averageRunningCadenceInStepsPerMinute'),
            'max_cadence': d.get('maxRunningCadenceInStepsPerMinute'),
            'steps': d.get('steps'),
            'calories': d.get('calories'),
            'vo2max': d.get('vO2MaxValue'),
            'start_lat': d.get('startLatitude'),
            'start_lon': d.get('startLongitude'),
            'end_lat': d.get('endLatitude'),
            'end_lon': d.get('endLongitude'),
            'owner': d.get('ownerId'),
        }
    return {
        'start': _norm_gmt(row[5]),
        'last_updated': _ms_to_utc(row[2]),
        'name': row[4],
        'type': row[6],
        'location': '',
        'distance': row[7],
        'duration': row[8],
        'moving_duration': row[9],
        'elev_gain': row[10],
        'elev_loss': row[11],
        'avg_speed': row[12],
        'max_speed': row[13],
        'start_lat': row[14],
        'start_lon': row[15],
        'end_lat': '',
        'end_lon': '',
        'owner': row[16],
        'calories': row[17],
        'avg_hr': row[18],
        'max_hr': row[19],
        'avg_cadence': row[20],
        'max_cadence': row[21],
        'steps': row[22],
        'vo2max': row[23],
    }


def _gcm_rec(d):
    """Build an activity record from a gcm_cache.db ACTIVITY_DETAILS payload."""
    s = d.get('summaryDTO') or {}
    return {
        'start': _norm_gmt(s.get('startTimeGMT')),
        'last_updated': '',
        'name': d.get('activityName'),
        'type': _g(d, 'activityTypeDTO', 'typeKey'),
        'location': d.get('locationName'),
        'distance': s.get('distance'),
        'duration': s.get('duration'),
        'moving_duration': s.get('movingDuration'),
        'elev_gain': s.get('elevationGain'),
        'elev_loss': s.get('elevationLoss'),
        'avg_speed': s.get('averageSpeed'),
        'max_speed': s.get('maxSpeed'),
        'avg_hr': s.get('averageHR'),
        'max_hr': s.get('maxHR'),
        'avg_cadence': s.get('averageRunCadence'),
        'max_cadence': s.get('maxRunCadence'),
        'steps': s.get('steps'),
        'calories': s.get('calories'),
        'vo2max': s.get('vO2MaxValue'),
        'start_lat': s.get('startLatitude'),
        'start_lon': s.get('startLongitude'),
        'end_lat': s.get('endLatitude'),
        'end_lon': s.get('endLongitude'),
        'owner': _g(d, 'metadataDTO', 'userInfoDto', 'displayname'),
    }


@artifact_processor
def get_garmin_activities(context):
    logfunc("Processing data for Garmin Activities")
    # Keyed on (Android user, Activity ID): one activity per user, so a cache and a gcm copy
    # of the same activity in one user merge, while the same activity under two Android users
    # stays two rows and no user's values land on another's.
    by_id = {}
    stores = {}
    sources = []

    # cache-database is the authoritative base.
    for source_path, user in user_files(context, 'cache-database'):
        db = open_sqlite_db_readonly(source_path)
        if db is None:
            logfunc(f'Garmin Activities: could not open {context.get_relative_path(source_path)}')
            continue
        sources.append(source_path)
        rows = []
        try:
            cursor = db.cursor()
            present = {r[0] for r in cursor.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'")}
            if 'activity_details' not in present and 'activity_summaries' not in present:
                logfunc(f'Garmin Activities: {context.get_relative_path(source_path)} holds no '
                        f'activity_details or activity_summaries table, so nothing was read from it.')
            else:
                cursor.execute(_CACHE_SQL)
                rows = cursor.fetchall()
        except sqlite3.DatabaseError as ex:
            logfunc(f'Garmin Activities: could not query '
                    f'{context.get_relative_path(source_path)}, so no rows were read: {ex}')
        finally:
            db.close()
        for row in rows:
            key = (user, str(row[0]))
            by_id[key] = _cache_rec(row)
            stores[key] = {'cache-database'}

    # gcm_cache.db fills blanks and adds activities the cache-database lacks.
    for source_path, user in user_files(context, 'gcm_cache.db'):
        db = open_sqlite_db_readonly(source_path)
        if db is None:
            logfunc(f'Garmin Activities: could not open {context.get_relative_path(source_path)}')
            continue
        sources.append(source_path)
        try:
            cursor = db.cursor()
            cursor.execute("SELECT cached_val FROM json_activities WHERE data_type = 'ACTIVITY_DETAILS'")
            payloads = cursor.fetchall()
        except sqlite3.DatabaseError as ex:
            logfunc(f'Garmin Activities: could not query '
                    f'{context.get_relative_path(source_path)}, so no rows were read: {ex}')
            db.close()
            continue
        db.close()
        for (cached_val,) in payloads:
            try:
                d = json.loads(cached_val)
            except (ValueError, TypeError):
                continue
            key = (user, str(d.get('activityId')))
            rec = _gcm_rec(d)
            if key in by_id:
                for field, value in rec.items():
                    if by_id[key].get(field) in (None, '') and value not in (None, ''):
                        by_id[key][field] = value
                stores[key].add('gcm_cache.db')
            else:
                by_id[key] = rec
                stores[key] = {'gcm_cache.db'}

    logfunc(f"Found {len(by_id)} Garmin Activities")

    data_list = []
    for (user, aid), rec in by_id.items():
        values = ['' if rec.get(field) is None else rec.get(field) for field in _FIELDS]
        (start, last_updated, name, atype, location, distance, duration, moving_duration,
         elev_gain, elev_loss, avg_speed, max_speed, avg_hr, max_hr, avg_cadence, max_cadence,
         steps, calories, vo2max, start_lat, start_lon, end_lat, end_lon, owner) = values
        source_store = '/'.join(sorted(stores[(user, aid)]))
        data_list.append((start, last_updated, aid, name, atype, location, distance, duration,
                          moving_duration, elev_gain, elev_loss, avg_speed, max_speed, avg_hr,
                          max_hr, avg_cadence, max_cadence, steps, calories, vo2max, start_lat,
                          start_lon, end_lat, end_lon, owner, user, source_store))

    data_headers = (('Start Timestamp (GMT)', 'datetime'), ('Last Updated', 'datetime'),
                    'Activity ID', 'Activity Name', 'Activity Type', 'Location Name',
                    'Distance (Meters)', 'Duration (Seconds)', 'Moving Duration (Seconds)',
                    'Elevation Gain', 'Elevation Loss', 'Average Speed', 'Max Speed',
                    'Average Heart Rate', 'Max Heart Rate', 'Average Running Cadence',
                    'Max Running Cadence', 'Steps', 'Calories', 'VO2 Max', 'Start Latitude',
                    'Start Longitude', 'End Latitude', 'End Longitude', 'Owner ID', 'Android User',
                    'Source Store')
    return data_headers, data_list, '\n'.join(sources)
