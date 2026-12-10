__artifacts_v2__ = {
    "googleMapsVisitedTiles": {
        "name": "Google Maps Visited Tiles",
        "description": (
            'Map tiles (about 10 km across at the zoom level stored) that Google Maps recorded '
            "for each signed-in account, with the last time the phone's location was in the tile "
            "and the last time a place in the tile was shown or chosen in search, from the app's "
            'offline maps database.'),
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
            ' and was not tested with known data. The app keeps one row per account and tile: its'
            ' two writes are inserts that, for a tile already present, replace the time, so '
            'Location Time and Interaction Time are the latest such write, not the first. One '
            'write sets location_timestamp and the other interaction_timestamp. The app passes '
            'coordinates to the offline maps code with one of two type values: type 1 from the '
            'Maps location controller (GmmLocationControllerImpl) with device location fixes, and'
            ' when an offline maps update starts with the current fix; type 2 with a place '
            "(Placemark) from the app's place events, whose senders include search results being "
            'shown and a tap on a result in the search result list. That type 1 fills Location '
            'Time and type 2 fills Interaction Time follows from the column names and these call '
            'paths and was not traced in the native code. The app also has statements that set '
            'either time to a supplied value on rows where it is lower, and that delete tiles '
            'outside a region and tiles with neither time; when it runs them was not established,'
            ' so a stored time can differ from the moment of the visit. Both times are '
            'milliseconds since 1970, shown to the second. Tile Coordinate (as stored) is the '
            'stored 64-bit value: its low byte held 12 on every row of the images checked, read '
            "here as the zoom level, and the top 24 bits hold the tile's X and Y interleaved (X "
            'in the even bits), the standard Web Mercator tile numbering. That reading was '
            'checked against Google location history on the same images: points from it fell '
            'inside 11 of 12 tiles on russell_a14, 6 of 6 on russell_pixel6a_a13 and 8 of 8 on '
            'kevin_pocox7_a15. A value with another zoom is left undecoded, with Tile X, Tile Y, '
            'the centre and the edges blank. Tile Centre Latitude and Tile Centre Longitude are '
            'the middle of the tile and Tile Edges its north, south, west and east edges in '
            'degrees; the phone or the place can be anywhere in the tile. Account ID (as stored) '
            'is account_id as the app wrote it (a 21-digit number on the images checked); which '
            'account it names was not established from the app. Account ID (as stored) held one '
            'value on every row of each image. Interaction Time was set on 8 of the 33 rows of '
            'the images checked, and on none of the 5 rows of sharon_a14, where Interaction Time '
            'was empty, Location Time held one value on every row, and Tile Centre Latitude and '
            'Tile Y held one value on every row (five tiles side by side, written at one time). '
            'Android User is the user whose storage holds the database. Android User held 0 on '
            'every row of the images checked (pixel3_a12 also had an empty copy for user 10). The'
            ' storage_id column was an empty string on every row and is not reported. Copies of '
            'one database under different storage paths are read once.'),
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
        if not does_table_exist_in_db(db, 'visited_tiles'):
            logfunc(f'Google Maps visited tiles: no visited_tiles table in {context.get_relative_path(db)}')
            continue
        sources.append(str(db))
        user = android_user(context.get_relative_path(str(db)))
        rows = []
        for location, interaction, coordinate, account in get_sqlite_db_records(db, _QUERY):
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
