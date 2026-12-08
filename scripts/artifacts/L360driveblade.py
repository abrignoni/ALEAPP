# pylint: disable=W0613
__artifacts_v2__ = {
    'Life360_Drives': {
        'name': 'Life360 Drives',
        'description': 'Parses Life360 Drives from DriveBladeDB. Start Time, End Time and Updated At are read as Unix milliseconds; no source for that unit is recorded here. Distance and Duration are reported as stored.',
        'author': 'Heather Charpentier',
        'creation_date': '2026-06-10',
        'last_update_date': '2026-12-07',
        'requirements': 'none',
        'category': 'Locations & Maps',
        'notes': 'The stored speed columns are reported as stored. The MPH columns multiply them by '
                 '2.23694, which assumes the stored value is in metres per second; the database does '
                 'not record the unit.',
        'paths': ('*/com.life360.android.safetymapd/databases/DriveBladeDB*',),
        'output_types': 'standard',
        'artifact_icon': 'map-pin',
        'sample_data': {
            'hc_pixel8pro_a16': 'Android 16 | com.life360.android.safetymapd vc 2897710 | 9 rows',
        }
    },
    'Life360_DriveEvents': {
        'name': 'Life360 Drive Events (DriveBladeDB)',
        'description': 'Parses Life360 Drive Events (DriveBladeDB)',
        'author': 'Heather Charpentier',
        'creation_date': '2026-06-10',
        'last_update_date': '2026-08-01',
        'requirements': 'none',
        'category': 'Locations & Maps',
        'notes': 'Speed is reported as stored. The MPH column multiplies it by 2.23694, which assumes '
                 'the stored value is in metres per second; the database does not record the unit.',
        'paths': ('*/com.life360.android.safetymapd/databases/DriveBladeDB*',),
        'output_types': ['html', 'tsv', 'lava', 'kml'],
        'artifact_icon': 'map-pin',
        'sample_data': {
            'hc_pixel8pro_a16': 'Android 16 | com.life360.android.safetymapd vc 2897710 | 14 rows',
        }
    },
    'Life360_DriveWaypoints': {
        'name': 'Life360 Drive Waypoints',
        'description': 'Parses Life360 Drive Waypoints',
        'author': 'Heather Charpentier',
        'creation_date': '2026-06-10',
        'last_update_date': '2026-08-01',
        'requirements': 'none',
        'category': 'Locations & Maps',
        'notes': 'Speed is reported as stored. The MPH column multiplies it by 2.23694, which assumes '
                 'the stored value is in metres per second; the database does not record the unit.',
        'paths': ('*/com.life360.android.safetymapd/databases/DriveBladeDB*',),
        'output_types': ['html', 'tsv', 'lava', 'kml'],
        'artifact_icon': 'map-pin',
        'sample_data': {
            'hc_pixel8pro_a16': 'Android 16 | com.life360.android.safetymapd vc 2897710 | 815 rows',
        }
    }
}

import datetime
import sqlite3

from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _find(context, suffix):
    for file_found in context.get_files_found():
        file_found = str(file_found)
        if file_found.endswith(suffix):
            return file_found
    return ''


def _q(cursor, sql):
    try:
        cursor.execute(sql)
        return cursor.fetchall()
    except sqlite3.Error:
        return []


@artifact_processor
def Life360_Drives(context):
    source = _find(context, 'DriveBladeDB')
    data_list = []

    if source:
        db = open_sqlite_db_readonly(source)
        cursor = db.cursor()

        for row in _q(cursor, '''
            SELECT
                driveId,
                userId,
                startTime,
                endTime,
                topSpeed,
                topSpeed * 2.23694,
                averageSpeed,
                averageSpeed * 2.23694,
                distance,
                duration,
                speedingCount,
                hardBrakingCount,
                rapidAccelerationCount,
                distractedCount,
                crashCount,
                score,
                updatedAt
            FROM Drives
            ORDER BY startTime
        '''):
            data_list.append((
                _ms_to_utc(row[2]),
                row[0], row[1],
                _ms_to_utc(row[3]),
                row[4], row[5], row[6], row[7],
                row[8], row[9],
                row[10], row[11], row[12], row[13], row[14],
                row[15], _ms_to_utc(row[16])
            ))
        db.close()

    data_headers = (
        ('Start Time', 'datetime'),
        'Drive ID', 'User ID',
        ('End Time', 'datetime'),
        'Top Speed (as stored)', 'Top Speed MPH (assumes m/s)',
        'Average Speed (as stored)', 'Average Speed MPH (assumes m/s)',
        'Distance', 'Duration',
        'Speeding Events', 'Hard Braking Events',
        'Rapid Acceleration Events', 'Distracted Events', 'Crash Events',
        'Score', ('Updated At', 'datetime')
    )
    return data_headers, data_list, source


@artifact_processor
def Life360_DriveEvents(context):
    source = _find(context, 'DriveBladeDB')
    data_list = []

    if source:
        db = open_sqlite_db_readonly(source)
        cursor = db.cursor()

        for row in _q(cursor, '''
            SELECT
                DriveEvents.eventId,
                DriveEvents.driveId,
                Drives.userId,
                DriveEvents.eventTime,
                DriveEvents.eventType,
                DriveEvents.lat,
                DriveEvents.lon,
                DriveEvents.speed,
                DriveEvents.speed * 2.23694,
                DriveEvents.accuracy
            FROM DriveEvents
            LEFT JOIN Drives ON Drives.driveId = DriveEvents.driveId
            ORDER BY DriveEvents.eventTime
        '''):
            data_list.append((
                row[0], row[1], row[2],
                _ms_to_utc(row[3]),
                row[4], row[5], row[6],
                row[7], row[8], row[9]
            ))
        db.close()

    data_headers = (
        'Event ID', 'Drive ID', 'User ID',
        ('Event Time', 'datetime'),
        'Event Type', 'Latitude', 'Longitude',
        'Speed (as stored)', 'Speed MPH (assumes m/s)', 'Accuracy'
    )
    return data_headers, data_list, source


@artifact_processor
def Life360_DriveWaypoints(context):
    source = _find(context, 'DriveBladeDB')
    data_list = []

    if source:
        db = open_sqlite_db_readonly(source)
        cursor = db.cursor()

        for row in _q(cursor, '''
            SELECT
                DriveWaypoints.driveId,
                Drives.userId,
                DriveWaypoints.timestamp,
                DriveWaypoints.lat,
                DriveWaypoints.lon,
                DriveWaypoints.speed,
                DriveWaypoints.speed * 2.23694,
                DriveWaypoints.accuracy
            FROM DriveWaypoints
            LEFT JOIN Drives ON Drives.driveId = DriveWaypoints.driveId
            ORDER BY DriveWaypoints.timestamp
        '''):
            data_list.append((
                row[0], row[1],
                _ms_to_utc(row[2]),
                row[3], row[4],
                row[5], row[6], row[7]
            ))
        db.close()

    data_headers = (
        'Drive ID', 'User ID',
        ('Timestamp', 'datetime'),
        'Latitude', 'Longitude',
        'Speed (as stored)', 'Speed MPH (assumes m/s)', 'Accuracy'
    )
    return data_headers, data_list, source
