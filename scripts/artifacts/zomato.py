"""Parses Zomato (com.application.zomato): recent locations, Wi-Fi locations, saved addresses, home
feed cells, the active order, the account values in the app's preferences and temporary chat media.

The databases are Room databases in WAL mode; on the tested device SSIDLOCATIONDB kept its table
only in the -wal, so the paths take the sidecars and every database is opened read-only with the
log applied. A recent location's detail is a Java serialized object, read with the Java
serialization reader in primeVideo.py. Home feed cells are keyed by S2 cell ids, which are
decoded to the cell's centre here.
"""

__artifacts_v2__ = {
    "get_zomato_recent_locations": {
        "name": "Zomato Recent Locations",
        "description": "Parses the recent locations Zomato keeps in ZLocationDB (Z_RECENT_LOCATIONS): the "
                       "stored time, the titles, address text, coordinates, entity type, city and place of "
                       "each location.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per Z_RECENT_LOCATIONS row. Timestamp is the Timestamp column, epoch seconds. The "
                 "other columns come from the row's Bundle, a Java serialized "
                 "com.zomato.android.locationkit.data.ZomatoLocation object whose field names are in the "
                 "stream. Latitude and Longitude are its entityLatitude and entityLongitude; User Defined "
                 "Latitude and Longitude are its userDefined pair and Location Latitude and Longitude its "
                 "location pair. On the tested device the location pair was stored as 0, 0 on all 7 rows; that "
                 "pair is treated as a placeholder, so Location Latitude and Location Longitude held no value "
                 "on any of the 7 rows. No other coordinate is blanked at 0: a stored 0 in the entity or user "
                 "defined pair is reported as stored. Display Subtitle and Entity Subtitle were identical on all 7 rows, as "
                 "were Entity Name and Place Name. A row is a "
                 "location the app listed as recent for delivery; it does not show that the device was "
                 "there. Entity Type, Location Type and Order Location are reported as stored: on the tested "
                 "device Entity Type held subzone, Location Type one value and Order Location 1 on all 7 "
                 "rows, and City held one value on all 7 rows. Place Cell ID is an S2 cell id (see Zomato Home Feed Cells). The "
                 "object's location token is not reported. A Bundle that does not parse is logged and its "
                 "row keeps the Timestamp and Entity ID columns. 1 of the 7 rows was only in the -wal. "
                 "Other Zomato stores not parsed by this module: SavedCartDB (0 rows with the -wal applied, "
                 "1 in the main file), active_table_booking, draft_db, messages.db failed_message_entity and "
                 "mqttAndroidService.db (empty on the tested device; they would hold table bookings, review "
                 "drafts and unsent chat messages), aerobar_db (per-order cooldown timers of a UI bar), "
                 "loaderMessages.db and VernacStringsDb (loading-screen text), jumbo, clevertap, the Google "
                 "transport and measurement databases and the Facebook, AppsFlyer and Firebase preference "
                 "files (analytics and advertising SDK stores), exoplayer_internal.db and files/toro_cache "
                 "(video cache indexes), the AWS remote configuration cache and the frc_* files. The test "
                 "fixture is synthetic.",
        "paths": ('*/com.application.zomato/databases/ZLocationDB*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.application.zomato vc 1710019510 | 7 rows",
        },
    },
    "get_zomato_wifi_locations": {
        "name": "Zomato Wi-Fi Locations",
        "description": "Parses the Wi-Fi network names Zomato stores with a location in SSIDLOCATIONDB "
                       "(SSIDLocationTable): the SSID, the coordinates and the last-used time stored with "
                       "it.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per SSIDLocationTable row. SSID is as stored, quotation marks included. Latitude, "
                 "Longitude and Last Used are the latitude, longitude and last_used_at (epoch milliseconds) "
                 "of the row's ZomatoLocation JSON. The table pairs a network name with a location the app "
                 "used; how the app chose that location, and whether the device was connected to the "
                 "network at Last Used, are not documented. On the tested device the table existed only in "
                 "the -wal. The test fixture is synthetic.",
        "paths": ('*/com.application.zomato/databases/SSIDLOCATIONDB*',),
        "output_types": "all",
        "artifact_icon": "wifi",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.application.zomato vc 1710019510 | 5 rows",
        },
    },
    "get_zomato_saved_addresses": {
        "name": "Zomato Saved Addresses",
        "description": "Parses the addresses Zomato caches in its preferences (CACHED_USER_ADDRESSES in "
                       "application_settings.xml): alias, address text, coordinates, subzone names, pincode "
                       "and delivery instructions.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per entry of the CACHED_USER_ADDRESSES JSON list. No time is stored with an "
                 "address. Alias is the name the address is saved under; Alias and Display Title were identical on all "
                 "10 rows of the tested device. Distance Text is distance_text as "
                 "stored; what it is measured from is not stored. Order Location, Selected and Pinned are "
                 "reported as stored. On the tested device Order Location held 1, Selected false, Pinned "
                 "false and Entity Type one value on all 10 rows, and Pincode and Instructions held no "
                 "value. The delivery charge and minimum order fields of each entry are not reported. The "
                 "test fixture is synthetic.",
        "paths": ('*/com.application.zomato/shared_prefs/application_settings.xml',),
        "output_types": "all",
        "artifact_icon": "home",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.application.zomato vc 1710019510 | 10 rows",
        },
    },
    "get_zomato_home_feed_cells": {
        "name": "Zomato Home Feed Cells",
        "description": "Parses the map cells Zomato has cached a home feed for in HomeDataDb (HomeDataTable): "
                       "the time each cell's feed was updated, the cell id, and the centre of that cell.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "One row per HomeDataTable row. Updated is updatedAt, epoch milliseconds. Cell ID is the "
                 "cellId as stored. Latitude and Longitude are derived, not stored: the id is read as an S2 "
                 "cell id (Google's S2 geometry, quadratic projection) and the centre of the cell is "
                 "reported, with the cell's level beside it. That reading was checked on the tested device "
                 "against data, not vendor documentation: the 7 recent locations (Zomato Recent Locations) "
                 "each store a placeCellId of the same form beside their own coordinates, every one decoded "
                 "to a level 15 cell, and each centre was 111 to 390 metres from the stored coordinates; "
                 "all 30 HomeDataTable ids also decoded to level 15, and Cell Level held 15 on all 30 rows. "
                 "A level 15 cell is roughly 300 metres across, so the point shown is the middle of an area, "
                 "not a position, and a row shows that the app cached a home feed for that area at that "
                 "time, not where the device was. An id whose bits are not a well-formed S2 cell id leaves the coordinates blank; any "
                 "well-formed id decodes, so Cell Level is shown for a value at another level to stand out. "
                 "The cached feed itself (homeData, server-supplied page content) is not reported; Feed "
                 "Size is its length in characters. The test fixture is synthetic.",
        "paths": ('*/com.application.zomato/databases/HomeDataDb*',),
        "output_types": "all",
        "artifact_icon": "map",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.application.zomato vc 1710019510 | 30 rows",
        },
    },
    "get_zomato_active_order": {
        "name": "Zomato Active Order",
        "description": "Parses the order Zomato keeps for its order tracking screen in active_order "
                       "(ACTIVE_ORDER): the stored time, title, order id and the text of the stored order "
                       "card.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per ACTIVE_ORDER row. Timestamp is the Timestamp column, epoch milliseconds; what "
                 "event it times is not documented. Card Text lists, in stored order, every text value of "
                 "the snippets in the row's Data JSON (offline_items), each prefixed by its snippet type; "
                 "the snippets are the app's own screen layout, so which line is the restaurant, the "
                 "address or the status is not labelled by the data and is left to the reader. On the "
                 "tested device the main file held 2 rows and 1 with the -wal applied, so rows are removed "
                 "from this table and it is not an order history. The test fixture is synthetic.",
        "paths": ('*/com.application.zomato/databases/active_order*',),
        "output_types": "standard",
        "artifact_icon": "shopping-bag",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.application.zomato vc 1710019510 | 1 row",
        },
    },
    "get_zomato_account": {
        "name": "Zomato Account",
        "description": "Parses the account and state values Zomato keeps in its preferences "
                       "(application_settings.xml): user id, username, phone number, email, chat user, the "
                       "stored position and the stored app start, order and chat session times.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Accounts & Credentials",
        "notes": "One row per preferences file; each column is one key of the file, reported as stored. "
                 "Last App Start, Latest Order Time, Chat Last Session and Stored Timestamp are "
                 "last_app_start_time, latest_order_time_stamp, chat_last_session_timestamp and timestamp, "
                 "epoch milliseconds. Latitude, Longitude, Accuracy and Altitude are lat1, lon1, accuracy "
                 "and altitude1; the file does not say that timestamp is the time of that position, so the "
                 "two are not joined. Last Fetched Cell ID is LAST_FETCHED_CELL_ID as stored, an S2 cell id "
                 "of the kind Zomato Home Feed Cells decodes. The access, refresh, chat and FCM tokens in "
                 "the file are not reported. On the tested device Email held no value. The test fixture is "
                 "synthetic.",
        "paths": ('*/com.application.zomato/shared_prefs/application_settings.xml',),
        "output_types": "all",
        "artifact_icon": "user",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.application.zomato vc 1710019510 | 1 row",
        },
    },
    "get_zomato_chat_media": {
        "name": "Zomato Temp Chat Media",
        "description": "Lists the media files in Zomato's temporary chat media folder "
                       "(files/temp_chat_media) and shows each file.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-05",
        "last_update_date": "2026-12-05",
        "requirements": "none",
        "category": "Shopping & Marketplaces",
        "notes": "One row per file found in files/temp_chat_media. The folder name is the only stored link "
                 "to a chat: no database on the tested device referenced these files (messages.db "
                 "failed_message_entity was empty), so which chat a file belongs to, and whether it was "
                 "sent, is not established. No time is reported because none is stored with the file. On "
                 "the tested device the folder held 2 JPEG files. The test fixture is synthetic.",
        "paths": (
            '*/com.application.zomato/files/temp_chat_media/*.jp*g',
            '*/com.application.zomato/files/temp_chat_media/*.png',
            '*/com.application.zomato/files/temp_chat_media/*.webp',
            '*/com.application.zomato/files/temp_chat_media/*.mp4',
        ),
        "output_types": "standard",
        "artifact_icon": "photo",
        "sample_data": {
            "motoedge50pro_a16_ufed": "Android 16 | com.application.zomato vc 1710019510 | 2 rows",
        },
    },
}

import datetime
import json
import math
import os
import struct
import xml.etree.ElementTree as ET

from scripts.artifacts.primeVideo import _java_loads, _JavaObject
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import (artifact_processor, check_in_media, does_table_exist_in_db,
                               get_sqlite_db_records, logfunc, null_absent_columns)

_JAVA_ERRORS = (ValueError, TypeError, IndexError, KeyError, AttributeError, EOFError, RecursionError,
                struct.error)


def _records(db_path, query):
    """The rows of ``query``; a column this copy of the database lacks is read as NULL."""
    return get_sqlite_db_records(db_path, null_absent_columns(db_path, query))


def _files(context, name):
    """The kept storage view of every found file named ``name`` (sidecars left out)."""
    return [str(path) for path in unique_files(context) if os.path.basename(str(path)) == name]


def _utc(value, unit=1000):
    """A UTC datetime from an epoch value in milliseconds (or seconds with unit=1), or ''."""
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    try:
        return datetime.datetime.fromtimestamp(value / unit, datetime.timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _json(text):
    """The JSON value stored in ``text``, or None when it is empty or not JSON."""
    if not text or not isinstance(text, str):
        return None
    try:
        return json.loads(text)
    except ValueError:
        return None


def _value(value):
    if value is None:
        return ''
    if isinstance(value, bool):
        return str(value).lower()
    return value


def _number(value):
    """A float from a stored coordinate, or None for nothing or a value that is not a number."""
    if isinstance(value, bool):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _coordinate(value):
    """A coordinate for a report cell, as stored: '' only when there is no number."""
    number = _number(value)
    return '' if number is None else number


def _placeholder_pair(latitude, longitude):
    """(latitude, longitude) for report cells, both '' when the stored pair is the 0, 0 placeholder."""
    lat, lon = _number(latitude), _number(longitude)
    if lat == 0 and lon == 0:
        return '', ''
    return ('' if lat is None else lat), ('' if lon is None else lon)


# Hilbert curve tables of the S2 cell id: for each orientation, the (i, j) quadrant of each position,
# and the change of orientation each position makes (S2 geometry, s2coords: kPosToIJ, kPosToOrientation).
_S2_POS_TO_IJ = ((0, 1, 3, 2), (0, 2, 3, 1), (3, 2, 0, 1), (3, 1, 0, 2))
_S2_POS_TO_ORIENTATION = (1, 0, 0, 3)


def s2_cell_centre(cell_id):
    """(latitude, longitude, level) of the centre of an S2 cell id, or None when it is not one.

    An S2 cell id is 3 face bits, then two bits per level along a Hilbert curve, then a 1 bit and
    zeros. The centre is taken through S2's quadratic projection.
    """
    if isinstance(cell_id, str) and cell_id.strip().isdigit():
        cell_id = int(cell_id)
    if isinstance(cell_id, bool) or not isinstance(cell_id, int) or cell_id <= 0 or cell_id >= 1 << 64:
        return None
    face = cell_id >> 61
    trailing = (cell_id & -cell_id).bit_length() - 1
    if face > 5 or trailing % 2 or trailing > 60:
        return None
    level = 30 - trailing // 2
    i = j = 0
    orientation = face & 1
    for step in range(level):
        digit = (cell_id >> (59 - 2 * step)) & 3
        quadrant = _S2_POS_TO_IJ[orientation][digit]
        i = (i << 1) | (quadrant >> 1)
        j = (j << 1) | (quadrant & 1)
        orientation ^= _S2_POS_TO_ORIENTATION[digit]
    half = 0.5 / (1 << level)
    s, t = i / (1 << level) + half, j / (1 << level) + half

    def to_uv(x):
        return (4 * x * x - 1) / 3 if x >= 0.5 else (1 - 4 * (1 - x) * (1 - x)) / 3

    u, v = to_uv(s), to_uv(t)
    x, y, z = ((1, u, v), (-u, 1, v), (-u, -v, 1), (-1, -v, -u), (v, -1, -u), (v, u, -1))[face]
    return math.degrees(math.atan2(z, math.hypot(x, y))), math.degrees(math.atan2(y, x)), level


def _java(value):
    """A plain value from a parsed Java field: the value of a boxed number, text from bytes."""
    if isinstance(value, _JavaObject):
        return _java(value.fields.get('value')) if 'value' in value.fields else None
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return value


def _field(obj, *names):
    """The plain value at a path of field names inside a parsed Java object, or None."""
    for name in names[:-1]:
        obj = obj.fields.get(name) if isinstance(obj, _JavaObject) else None
    return _java(obj.fields.get(names[-1])) if isinstance(obj, _JavaObject) else None


@artifact_processor
def get_zomato_recent_locations(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'ZLocationDB'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'Z_RECENT_LOCATIONS'):
            logfunc(f'Zomato: no Z_RECENT_LOCATIONS in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for when, entity_id, row_type, bundle, row_id in _records(db_path, '''
                SELECT Timestamp, EntityId, EntityType, Bundle, id FROM Z_RECENT_LOCATIONS ORDER BY Timestamp'''):
            location = None
            if isinstance(bundle, bytes) and bundle:
                try:
                    location = _java_loads(bundle)
                except _JAVA_ERRORS as error:
                    logfunc(f'Zomato: Bundle of recent location {row_id} in {source} did not parse: {error}')

            def get(*names, location=location):
                return _value(_field(location, *names))

            data_list.append((
                _utc(when, 1), get('displayTitle'), get('displaySubtitle'), get('entityTitle'),
                get('entitySubtitle'), get('entityName'), _coordinate(_field(location, 'entityLatitude')),
                _coordinate(_field(location, 'entityLongitude')),
                _coordinate(_field(location, 'userDefinedLatitude')),
                _coordinate(_field(location, 'userDefinedLongitude')),
                *_placeholder_pair(_field(location, 'locationLatitude'),
                                   _field(location, 'locationLongitude')),
                get('entityType') or _value(row_type), get('locationType'), get('isOrderLocation'),
                get('addressId'), get('city', 'name'), get('place', 'placeName'), get('place', 'placeType'),
                get('place', 'placeId'), get('place', 'placeCellId'), _value(entity_id), source,
            ))

    data_headers = (
        ('Timestamp', 'datetime'), 'Display Title', 'Display Subtitle', 'Entity Title', 'Entity Subtitle',
        'Entity Name', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        ('User Defined Latitude', 'latitude'), ('User Defined Longitude', 'longitude'),
        ('Location Latitude', 'latitude'), ('Location Longitude', 'longitude'),
        'Entity Type (as stored)', 'Location Type (as stored)', 'Order Location (as stored)',
        'Address ID', 'City', 'Place Name', 'Place Type', 'Place ID', 'Place Cell ID', 'Entity ID',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_zomato_wifi_locations(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'SSIDLOCATIONDB'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'SSIDLocationTable'):
            logfunc(f'Zomato: no SSIDLocationTable in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for ssid, text in _records(db_path, 'SELECT ssid, ZomatoLocation FROM SSIDLocationTable'):
            place = _json(text)
            place = place if isinstance(place, dict) else {}
            data_list.append((
                _utc(place.get('last_used_at')), _value(ssid), _value(_number(place.get('latitude'))),
                _value(_number(place.get('longitude'))), source,
            ))
    data_list.sort(key=lambda row: str(row[0]))

    data_headers = (
        ('Last Used', 'datetime'), 'SSID (as stored)', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


def _preferences(path):
    """{name: text value} of a shared preferences XML file, or None when it does not parse."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as error:
        logfunc(f'Zomato: could not read {path}: {error}')
        return None
    values = {}
    for element in root:
        name = element.get('name')
        if name is not None:
            values[name] = element.get('value') if element.get('value') is not None else (element.text or '')
    return values


@artifact_processor
def get_zomato_saved_addresses(context):
    data_list = []
    sources = []
    for path in _files(context, 'application_settings.xml'):
        sources.append(path)
        values = _preferences(path)
        addresses = _json((values or {}).get('CACHED_USER_ADDRESSES'))
        if not isinstance(addresses, list):
            continue
        source = context.get_relative_path(path)
        for entry in addresses:
            if not isinstance(entry, dict):
                continue
            data_list.append((
                _value(entry.get('alias')), _value(entry.get('address')), _value(entry.get('display_title')),
                _value(entry.get('display_subtitle')), _value(_number(entry.get('address_latitude'))),
                _value(_number(entry.get('address_longitude'))), _value(entry.get('delivery_subzone_name')),
                _value(entry.get('subzone_name')), _value(entry.get('pincode')),
                _value(entry.get('instructions')), _value(entry.get('distance_text')),
                _value(entry.get('is_order_location')), _value(entry.get('isSelected')),
                _value(entry.get('is_pinned')), _value(entry.get('id')), _value(entry.get('entity_id')),
                _value(entry.get('entity_type')), source,
            ))

    data_headers = (
        'Alias', 'Address', 'Display Title', 'Display Subtitle', ('Latitude', 'latitude'),
        ('Longitude', 'longitude'), 'Delivery Subzone', 'Subzone', 'Pincode', 'Instructions',
        'Distance Text (as stored)', 'Order Location (as stored)', 'Selected (as stored)',
        'Pinned (as stored)', 'Address ID', 'Entity ID', 'Entity Type (as stored)', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_zomato_home_feed_cells(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'HomeDataDb'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'HomeDataTable'):
            logfunc(f'Zomato: no HomeDataTable in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for updated, cell_id, size in _records(db_path, '''
                SELECT updatedAt, cellId, length(homeData) FROM HomeDataTable ORDER BY updatedAt'''):
            centre = s2_cell_centre(cell_id)
            if centre is None:
                logfunc(f'Zomato: cellId {cell_id} in {source} is not an S2 cell id')
            latitude, longitude, level = centre if centre else ('', '', '')
            data_list.append((_utc(updated), _value(cell_id), latitude, longitude, level, _value(size), source))

    data_headers = (
        ('Updated', 'datetime'), 'Cell ID', ('Latitude', 'latitude'), ('Longitude', 'longitude'),
        'Cell Level', ('Feed Size', 'number'), 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


def _texts(node, found):
    """Append every value stored under a key named text inside ``node``, in stored order."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == 'text' and isinstance(value, str):
                if value:
                    found.append(value)
            else:
                _texts(value, found)
    elif isinstance(node, list):
        for value in node:
            _texts(value, found)


@artifact_processor
def get_zomato_active_order(context):
    data_list = []
    sources = []
    for db_path in _files(context, 'active_order'):
        sources.append(db_path)
        if not does_table_exist_in_db(db_path, 'ACTIVE_ORDER'):
            logfunc(f'Zomato: no ACTIVE_ORDER in {db_path}')
            continue
        source = context.get_relative_path(db_path)
        for when, title, order_id, data, image in _records(db_path, '''
                SELECT Timestamp, Title, OrderId, Data, ImageURL FROM ACTIVE_ORDER ORDER BY Timestamp'''):
            card = _json(data)
            card = card if isinstance(card, dict) else {}
            lines = []
            items = card.get('offline_items')
            for item in items if isinstance(items, list) else []:
                if not isinstance(item, dict):
                    continue
                found = []
                _texts(item.get('data'), found)
                if found:
                    lines.append(f"{_value(item.get('type'))}: {' | '.join(found)}")
            data_list.append((
                _utc(when), _value(title), _value(order_id), '\n'.join(lines), _value(card.get('crystal_type')),
                _value(image), source,
            ))

    data_headers = (
        ('Timestamp', 'datetime'), 'Title', 'Order ID', 'Card Text', 'Crystal Type (as stored)', 'Image URL',
        'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_zomato_account(context):
    data_list = []
    sources = []
    for path in _files(context, 'application_settings.xml'):
        sources.append(path)
        values = _preferences(path)
        if values is None:
            continue

        def get(key, values=values):
            return _value(values.get(key))

        data_list.append((
            _utc(values.get('last_app_start_time')), _utc(values.get('latest_order_time_stamp')),
            _utc(values.get('chat_last_session_timestamp')), _utc(values.get('timestamp')), get('uid'),
            get('username'), get('phone_number'), get('app_start_countryISDCode'), get('email'),
            get('chat_sdk_user_id'), get('chat_sdk_user_name'), _coordinate(values.get('lat1')),
            _coordinate(values.get('lon1')), get('accuracy'), get('altitude1'), get('LAST_FETCHED_CELL_ID'),
            get('app_runs'), get('get_app_launch_count'), get('cart_items_count'),
            get('cached_zomato_city_id'), get('ad_id'), get('version'), context.get_relative_path(path),
        ))

    data_headers = (
        ('Last App Start', 'datetime'), ('Latest Order Time', 'datetime'), ('Chat Last Session', 'datetime'),
        ('Stored Timestamp', 'datetime'), 'User ID', 'Username', 'Phone Number', 'ISD Code', 'Email',
        'Chat User ID', 'Chat User Name', ('Latitude', 'latitude'), ('Longitude', 'longitude'), 'Accuracy',
        'Altitude', 'Last Fetched Cell ID', 'App Runs', 'App Launch Count', 'Cart Items Count', 'City ID',
        'Advertising ID', 'Version (as stored)', 'Source File',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_zomato_chat_media(context):
    data_list = []
    sources = []
    for path in unique_files(context):
        sources.append(path)
        path = str(path)
        name = os.path.basename(path)
        media = check_in_media(path, name=name)
        if media is None:
            logfunc(f'Zomato: could not check in {name}')
        data_list.append((name, media, context.get_relative_path(path)))

    data_headers = ('File Name', ('Media', 'media'), 'Source File')
    return data_headers, data_list, '\n'.join(sources)
