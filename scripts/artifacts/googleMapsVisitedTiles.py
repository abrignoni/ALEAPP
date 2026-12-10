__artifacts_v2__ = {
    "googleMapsVisitedTiles": {
        "name": "Google Maps Location and Place Tiles",
        "description": (
            'Map tiles (zoom 12 on the images checked: about 9.8 km wide at the equator, narrower'
            ' at higher latitudes) that Google Maps recorded per account ID in its offline maps '
            "database, with the time it last marked each tile from a location (the phone's "
            'location or a point on a guided navigation route) and the time it last marked it '
            'from a place (for example a search result that was tapped).'),
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-10",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": (
            "Read from the visited_tiles table of offline.db in Google Maps' "
            'files/offlinedatabase folder. Nothing public documenting this table was found; what '
            'follows was read from the Google Maps app (version code 1068243484, the APK on '
            'kevin_pocox7_a15), decompiled, and from the SQL in its native library libgmm-jni.so,'
            ' and was not tested with known data. The other images may carry other versions of '
            "the app; the CREATE TABLE text was the same on every copy checked. The table's "
            'primary key is account, storage ID and tile, so there is one row per account, '
            'storage ID and tile. Its two inserts replace the time when the tile is already '
            'present, so Location Time and Interaction Time are the latest such write, not the '
            'first. One insert sets location_timestamp and the other interaction_timestamp. The '
            'app passes coordinates to the offline maps code with one of two type values. Type 1 '
            "is sent from three places: with every point of the guided route's line when the "
            "navigation route listener fires, with the location controller's current location "
            '(one point, under a condition not traced), and when an offline maps update starts, '
            'with the location carried in the update request. Type 2 is sent with a place '
            "(Placemark) from the app's place events, whose senders include a tap on a result in "
            'the search result list, and the search code for a first result under conditions not '
            'traced. That type 1 fills Location Time and type 2 fills Interaction Time is an '
            'inference from the column names. It was not traced in the native code. So a tile can'
            ' be marked from a route the phone was guided along without the phone entering it, '
            'and Location Time is not the last time the phone was in the tile: on 14 of the 26 '
            'tiles of russell_a14, russell_pixel6a_a13 and kevin_pocox7_a15, Google location '
            'history had a point in the tile more than an hour after Location Time. The app also '
            'has statements that set either time to a supplied value on rows where it is below a '
            'supplied value, and that delete tiles a supplied quadtree does not contain, tiles '
            'with neither time, and all tiles of an account and storage ID. When it runs them was'
            ' not established, so a stored time may not be the time of the event that marked the '
            'tile. Both times are read as milliseconds since 1970 UTC, from their size and from '
            'agreement with location history times on three images; the unit was not found in the'
            " app's code. They are shown to the second. Tile Coordinate (as stored) is the stored"
            ' 64-bit value. Its low byte held 12 on every row of the images checked, read here as'
            " the zoom level, and the top 24 bits are read as the tile's X and Y interleaved (X "
            'in the even bits) in Web Mercator tile numbering. That reading was checked against '
            'Google location history: points within 15 minutes of Location Time fell inside 10 of'
            ' 12 tiles on russell_a14, 1 of 6 on russell_pixel6a_a13 and 5 of 8 on '
            'kevin_pocox7_a15, and inside none when the tiles were shifted three columns. It was '
            'not checked on sharon_a14 or pixel3_a12, which have no location history. A value '
            'with another zoom, or with bits set outside those fields, is left undecoded, with '
            'Tile X, Tile Y, the centre and the edges blank; this did not occur on the images '
            'checked. Tile Centre Latitude and Tile Centre Longitude are the middle of the tile '
            'and Tile Edges its north, south, west and east edges in degrees; the point that '
            'marked the tile can be anywhere in it. Account ID (as stored) is account_id as the '
            'app wrote it (a 21-digit number on the images checked); which account it names was '
            'not established from the app. Account ID (as stored) held one value on every row of '
            'each image. Interaction Time was set on 8 of the 33 rows of the images checked. On '
            'sharon_a14 none of the 5 rows had an Interaction Time, so Interaction Time was empty'
            ' there, and the 5 tiles sit side by side in one row of tiles with one shared '
            'Location Time: Location Time, Tile Centre Latitude and Tile Y each held one value on'
            ' every row. Android User is the user whose storage holds the database. Android User '
            'held 0 on every row of the images checked; russell_a14 and russell_pixel6a_a13 also '
            'had a copy for user 10 with an empty table. The storage_id column was an empty '
            'string on every row of the images checked and is not reported. Identical copies of '
            'one database under different storage paths are read once. Copies that differ are '
            'each read, and a row they share is reported once.'),
        "paths": ('*/com.google.android.apps.maps/files/offlinedatabase/offline.db*',),
        "output_types": "standard",
        "artifact_icon": "map",
        "sample_data": {
            "anne_a15": "Android 15 | 0 rows (table empty)",
            "cookbook_a11": "Android 11 | 0 rows (table empty)",
            "galaxys10_a10": "Android 10 | 0 rows (table empty)",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.maps vc 1068243484 | 8 rows",
            "pixel3_a11": "Android 11 | 0 rows (table empty)",
            "pixel3_a12": "Android 12 | 2 rows",
            "pixel7a_a14": "Android 14 | 0 rows (table empty)",
            "russell_a14": "Android 14 | 12 rows",
            "russell_pixel6a_a13": "Android 13 | 6 rows",
            "samsunga53_a14": "Android 14 | 0 rows (no file matched)",
            "samsungs20_a13": "Android 13 | 0 rows (table empty)",
            "sharon_a13": "Android 13 | 0 rows (table empty)",
            "sharon_a14": "Android 14 | 5 rows",
            "userb2_a13": "Android 13 | 0 rows (table empty)",
        },
    }
}

import math
import sqlite3

from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files
from scripts.ilapfuncs import (artifact_processor, convert_unix_ts_to_utc, does_table_exist_in_db,
                               get_sqlite_db_records, is_sqlite_sidecar, logfunc)

_QUERY = '''
SELECT location_timestamp, interaction_timestamp, tile_coordinate, account_id
FROM visited_tiles
ORDER BY location_timestamp, interaction_timestamp, tile_coordinate
'''

# The only zoom level seen in a stored value; the bit layout was checked at this zoom only.
_DECODED_ZOOM = 12


def _time(value):
    return convert_unix_ts_to_utc(value) if isinstance(value, int) and value > 0 else ''


def _lat(y, n):
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))


def decode_tile(value):
    """(zoom, x, y) from a stored tile_coordinate, or None when it cannot be decoded.

    The low byte holds the zoom. The top 2 x zoom bits hold x and y interleaved, x in the
    even bits and y in the odd bits, counted from the lowest of those bits.
    """
    if not isinstance(value, int):
        return None
    value &= (1 << 64) - 1
    zoom = value & 0xFF
    if zoom != _DECODED_ZOOM:
        return None
    shift = 64 - 2 * zoom
    if value & ((1 << shift) - 1) & ~0xFF:
        return None
    packed = value >> shift
    x = y = 0
    for bit in range(zoom):
        x |= ((packed >> (2 * bit)) & 1) << bit
        y |= ((packed >> (2 * bit + 1)) & 1) << bit
    return zoom, x, y


def tile_geometry(zoom, x, y):
    """Centre latitude and longitude and the (north, south, west, east) edges of a Web Mercator tile."""
    n = 2 ** zoom
    west, east = x / n * 360 - 180, (x + 1) / n * 360 - 180
    north, south = _lat(y, n), _lat(y + 1, n)
    centre_lat = _lat(y + 0.5, n)
    return (round(centre_lat, 6), round((west + east) / 2, 6),
            f'{north:.6f}, {south:.6f}, {west:.6f}, {east:.6f}')


def _stores(context):
    for path in unique_files(context, keep_differing_views=True):
        if str(path).replace('\\', '/').rsplit('/', 1)[-1] == 'offline.db' and not is_sqlite_sidecar(path):
            yield path


@artifact_processor
def googleMapsVisitedTiles(context):
    per_copy, sources = [], []
    for db in _stores(context):
        try:
            if not does_table_exist_in_db(db, 'visited_tiles'):
                logfunc(f'Google Maps visited tiles: no visited_tiles table in {context.get_relative_path(db)}')
                continue
            records = list(get_sqlite_db_records(db, _QUERY))
        except sqlite3.DatabaseError as error:
            logfunc(f'Google Maps visited tiles: could not read {context.get_relative_path(db)}: {error}')
            continue
        sources.append(str(db))
        user = android_user(context.get_relative_path(str(db)))
        rows = []
        for location, interaction, coordinate, account in records:
            tile = decode_tile(coordinate)
            if tile:
                lat, lon, bounds = tile_geometry(*tile)
                _, x, y = tile
            else:
                lat = lon = bounds = x = y = ''
            rows.append((_time(location), _time(interaction), lat, lon, bounds, x, y,
                         '' if coordinate is None else str(coordinate), '' if account is None else account,
                         user))
        per_copy.append((db, rows))
    data_list = union_view_rows(context, per_copy)
    headers = (('Location Time', 'datetime'), ('Interaction Time', 'datetime'),
               ('Tile Centre Latitude', 'latitude'), ('Tile Centre Longitude', 'longitude'),
               'Tile Edges (N, S, W, E)', ('Tile X', 'number'),
               ('Tile Y', 'number'), 'Tile Coordinate (as stored)', 'Account ID (as stored)',
               'Android User')
    return headers, data_list, '\n'.join(sources)
