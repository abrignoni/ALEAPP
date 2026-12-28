__artifacts_v2__ = {
    "here_wego_recent_searches": {
        "name": "HERE WeGo Recent Searches",
        "description": "Recent searches HERE WeGo kept, with the timestamp stored on each",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-10-04",
        "requirements": "none",
        "category": "Locations & Maps",
        "sample_data": {
            "emu_a15_oss_v14": "HERE WeGo 4.21.100 | 2 rows",
        },
        "notes": "One row per entry of the recentSearchResults value in "
                 "com.here.app.maps/shared_prefs/FlutterSharedPreferences.xml. The app is built "
                 "with Flutter, so that file holds its settings and the value is a Flutter string "
                 "list: a base64 marker, an exclamation mark, then a JSON array whose members are "
                 "themselves JSON objects. The field names below are the ones the app itself "
                 "writes into that JSON. "
                 "Timestamp (as stored) is the entry's own timestamp field, reported as the text "
                 "the file holds. On the tested device both values had the form of a date and a "
                 "time to the microsecond with no zone or offset. Which clock the app writes it "
                 "from is not established for other devices or app versions, so the column "
                 "asserts no zone and is not typed as a date and time. On the one tested device "
                 "it was not UTC: the two stored values matched the device's local clock at the "
                 "moment each search was made, and the device was four hours behind UTC. "
                 "Search Term is the title field, which for a typed search is the text submitted. "
                 "Type read freeText on both rows of the tested device, where both searches were "
                 "typed rather than chosen from a suggestion. Place ID, Address, Category, "
                 "Latitude, Longitude, Place Category ID and Href were null on every row of the "
                 "tested device, where both entries were free text; they are kept as columns "
                 "because the JSON carries them, and whether the app fills them for an entry "
                 "that names a resolved place was not exercised. The list is a recent-searches "
                 "list. Whether it is capped, and at what, was not established: the tested "
                 "device held two entries, which cannot reach a cap. Either way an absent term "
                 "is not evidence it was never searched for.",
        "paths": ('*/com.here.app.maps/shared_prefs/FlutterSharedPreferences.xml',),
        "output_types": "standard",
        "artifact_icon": "search",
    },
    "here_wego_saved_places": {
        "name": "HERE WeGo Saved Places",
        "description": "Place entries in the HERE WeGo collection.place.box.hive store, with their coordinates",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-09-05",
        "requirements": "none",
        "category": "Locations & Maps",
        "sample_data": {
            "emu_a15_oss_v14": "HERE WeGo 4.21.100 | 2 rows",
        },
        "notes": "One row per entry in com.here.app.maps/app_flutter/collection.place.box.hive, "
                 "a Hive box, which is the store the app's Flutter code uses for saved places. "
                 "The box is a sequence of frames, each ending in its own CRC32 over the rest of "
                 "the frame; every frame read here is checked against that CRC and a frame that "
                 "fails it stops the read, so a row is only produced from a frame the format's "
                 "own checksum accepts. "
                 "Saved is the entry's timestamp field, Unix milliseconds, reported as UTC. "
                 "Latitude and Longitude come from the entry's own coordinate object, so a saved "
                 "place is a coordinate an examiner can map, and KML output is produced. "
                 "Collection is resolved through collection.box.hive beside it. A collection there "
                 "carries its places as a list, and each place in that list repeats the entry id "
                 "the place box files the full record under, so the list is the join and it is "
                 "one the store itself records. Collection is blank when no collection lists that "
                 "entry id. A collection holding no places produces no row here, because this "
                 "artifact reports places. "
                 "The field names are not in the file. Hive writes a registered class as numbered "
                 "fields, and the names live in the app's compiled Dart, so each column here is "
                 "named from what the value was on data created for this purpose: a place saved "
                 "under a collection named for the test, whose title, address, coordinate, "
                 "category and category id were all known before the file was read. Fields that "
                 "held no value on the tested device are not reported. "
                 "A key can appear in more than one frame of the box; the Hive format's append "
                 "behaviour is not sourced here. The current state is the last frame for a key, "
                 "which is what is reported. A key whose last frame holds no value gives no row, "
                 "and its earlier frames are not reported. Hive writes a deleted entry as a frame "
                 "with the key and no value; which Hive release the app ships was not "
                 "established. Earlier Writes counts the superseded frames that "
                 "remain in the file for that key. "
                 "Entry Key is the key the box stores the entry under. Rows are box entries, not "
                 "distinct places: on the tested device one saved place was present under two "
                 "different entry keys with identical content, so a place can be counted twice. "
                 "Reference for the frame with a key and no value: hive v2.2.3, "
                 "BinaryWriterImpl.writeFrame, "
                 "https://github.com/isar/hive/blob/v2.2.3/hive/lib/src/binary/binary_writer_impl.dart#L271-L300",
        "paths": ('*/com.here.app.maps/app_flutter/collection.place.box.hive',
                  '*/com.here.app.maps/app_flutter/collection.box.hive'),
        "output_types": "all",
        "artifact_icon": "star",
    },
    "here_wego_map_positions": {
        "name": "HERE WeGo Map Positions",
        "description": "The last_location and last_map_view_center values HERE WeGo recorded",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-09-05",
        "requirements": "none",
        "category": "Locations & Maps",
        "sample_data": {
            "emu_a15_oss_v14": "HERE WeGo 4.21.100 | 2 rows",
        },
        "notes": "Up to two rows, read from the last_location and last_map_view_center values in "
                 "com.here.app.maps/shared_prefs/FlutterSharedPreferences.xml. "
                 "Last Location is a bare latitude and longitude pair stored under the key "
                 "last_location; what position it records was not sourced. Last Map View Center "
                 "is the JSON object stored under the key last_map_view_center: a pos value read "
                 "as latitude and longitude, a distance and a zoom level, reported as stored. The "
                 "two values "
                 "are stored under different keys. The meaning of each is taken from its key name "
                 "only. A map view centre "
                 "can be panned anywhere without the device going there, so the second is not a "
                 "device position. "
                 "On the tested device they differed, the two values sitting about 2.7 kilometres "
                 "apart. "
                 "Neither value carries a timestamp, so neither can be placed in time from this "
                 "file. KML output is produced for both.",
        "paths": ('*/com.here.app.maps/shared_prefs/FlutterSharedPreferences.xml',),
        "output_types": ['html', 'tsv', 'lava', 'kml'],
        "artifact_icon": "map-pin",
    },
    "here_wego_settings": {
        "name": "HERE WeGo Settings",
        "description": "HERE WeGo preferences from FlutterSharedPreferences.xml",
        "author": "@AlexisBrignoni, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-09-05",
        "requirements": "none",
        "category": "Locations & Maps",
        "sample_data": {
            "emu_a15_oss_v14": "HERE WeGo 4.21.100 | 28 rows",
        },
        "notes": "One row per key in "
                 "com.here.app.maps/shared_prefs/FlutterSharedPreferences.xml, with the flutter. "
                 "prefix the Flutter plugin adds stripped from the reported name. Type is the XML "
                 "element the value was stored as. "
                 "Setting names are the app's own. The meanings of "
                 "is_terms_and_privacy_accepted, is_ftu_complete and prefs_app_version are not "
                 "sourced beyond their names. first_session_monthly_date carries a timestamp "
                 "that ends in Z, the ISO 8601 mark for UTC; it was not compared with a known "
                 "time. The search timestamps in the Recent "
                 "Searches artifact carry no zone. recentSearchResults, last_location and "
                 "last_map_view_center "
                 "are reported by the other three artifacts in this module and are skipped here, "
                 "so that a long encoded value does not sit in this table. Every other key is "
                 "reported as stored, including keys this module does not interpret, because an "
                 "unrecognised key is still a stored "
                 "setting.",
        "paths": ('*/com.here.app.maps/shared_prefs/FlutterSharedPreferences.xml',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "settings",
    },
}

import json
import os
import xml.etree.ElementTree as ET

from scripts.ilapfuncs import artifact_processor, convert_unix_ts_to_utc, logfunc
from scripts.artifacts.storagePathViews import unique_files
from scripts.artifacts.hiveReader import hive_entries

PREFS_SUFFIX = 'shared_prefs/FlutterSharedPreferences.xml'
PLACE_BOX = 'app_flutter/collection.place.box.hive'
COLLECTION_BOX = 'app_flutter/collection.box.hive'

# Flutter's shared_preferences plugin prefixes a string list with this marker.
LIST_MARKER = 'VGhpcyBpcyB0aGUgcHJlZml4IGZvciBhIGxpc3Qu!'

# Reported by the other artifacts in this module rather than in the settings table.
SETTINGS_SKIP = ('recentSearchResults', 'last_location', 'last_map_view_center')


# Field numbers of a saved place, named from data created for the purpose. Hive stores a
# registered class as numbered fields and keeps the names in the app's compiled Dart.
PLACE_TIME, PLACE_ENTRY_ID, PLACE_TITLE = 1, 3, 4
PLACE_ADDRESS, PLACE_COORD, PLACE_ID, PLACE_AREA = 5, 6, 7, 8
PLACE_CATEGORY, PLACE_CATEGORY_ID = 9, 10
COORD_LAT, COORD_LON = 0, 1
COLLECTION_NAME, COLLECTION_ID, COLLECTION_PLACES = 3, 4, 5


def _prefs_files(context):
    return [str(f).replace('\\', '/') for f in unique_files(context)
            if str(f).replace('\\', '/').endswith(PREFS_SUFFIX)]


def _box_files(context, suffix):
    return [str(f).replace('\\', '/') for f in unique_files(context)
            if str(f).replace('\\', '/').endswith(suffix)]


def _prefs(path):
    """{name without the flutter. prefix: (element tag, value)} from one preferences file."""
    out = {}
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as ex:
        logfunc(f'HERE WeGo: could not read {os.path.basename(path)}: {ex}')
        return out
    for entry in root:
        name = entry.get('name')
        if not name:
            continue
        value = entry.get('value')
        if value is None:
            value = (entry.text or '').strip()
        out[name[8:] if name.startswith('flutter.') else name] = (entry.tag, value)
    return out


def _ms(value):
    if not value:
        return ''
    try:
        value = int(value)
        if value <= 0:
            return ''
        return convert_unix_ts_to_utc(value // 1000)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _collection_names(context):
    """{place entry id: collection name}, the link the store itself records.

    A collection carries its places as a list of place objects, and each of those repeats
    the entry id the place box stores the full record under, so the list is the join.
    """
    names = {}
    for path in _box_files(context, COLLECTION_BOX):
        live, _ = hive_entries(path)
        for value in live.values():
            if not isinstance(value, dict):
                continue
            name = value.get(COLLECTION_NAME) or ''
            for place in (value.get(COLLECTION_PLACES) or []):
                if isinstance(place, dict) and place.get(PLACE_ENTRY_ID):
                    names[place[PLACE_ENTRY_ID]] = name
    return names


@artifact_processor
def here_wego_recent_searches(context):
    data_list = []
    sources = []
    for path in _prefs_files(context):
        raw = _prefs(path).get('recentSearchResults', ('', ''))[1]
        if not raw or LIST_MARKER not in raw:
            continue
        try:
            entries = json.loads(raw.split('!', 1)[1])
        except (ValueError, IndexError) as ex:
            logfunc(f'HERE WeGo: could not read the recent search list: {ex}')
            continue
        found = False
        for entry in entries:
            try:
                item = json.loads(entry) if isinstance(entry, str) else entry
            except ValueError:
                continue
            if not isinstance(item, dict):
                continue
            data_list.append((
                item.get('timestamp') or '', item.get('title') or '',
                item.get('type') or '', item.get('placeId') or '',
                item.get('address') or '', item.get('category') or '',
                item.get('lat') if item.get('lat') is not None else '',
                item.get('lon') if item.get('lon') is not None else '',
                item.get('placeCategoryId') or '', item.get('href') or '',
                context.get_relative_path(path)))
            found = True
        if found and path not in sources:
            sources.append(path)

    data_headers = ('Timestamp (as stored)', 'Search Term', 'Type', 'Place ID',
                    'Address', 'Category', 'Latitude', 'Longitude',
                    'Place Category ID', 'Href', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def here_wego_saved_places(context):
    collections = _collection_names(context)
    data_list = []
    sources = []
    for path in _box_files(context, PLACE_BOX):
        live, earlier = hive_entries(path)
        found = False
        for key, value in live.items():
            if not isinstance(value, dict):
                continue
            coord = value.get(PLACE_COORD)
            latitude = coord.get(COORD_LAT, '') if isinstance(coord, dict) else ''
            longitude = coord.get(COORD_LON, '') if isinstance(coord, dict) else ''
            area = value.get(PLACE_AREA)
            area_text = ''
            if isinstance(area, dict):
                area_text = ', '.join(str(area[k]) for k in sorted(area) if area[k])
            entry_id = value.get(PLACE_ENTRY_ID) or ''
            data_list.append((
                _ms(value.get(PLACE_TIME)), value.get(PLACE_TITLE) or '',
                value.get(PLACE_ADDRESS) or '', latitude, longitude,
                value.get(PLACE_CATEGORY) or '', value.get(PLACE_CATEGORY_ID) or '',
                collections.get(entry_id, ''), entry_id,
                area_text, value.get(PLACE_ID) or '',
                earlier.get(key, 0), key,
                context.get_relative_path(path)))
            found = True
        if found and path not in sources:
            sources.append(path)

    data_headers = (('Saved', 'datetime'), 'Title', 'Address',
                    'Latitude', 'Longitude',
                    'Category', 'Category ID', 'Collection', 'Place Entry ID',
                    'Area', 'Place ID', 'Earlier Writes', 'Entry Key', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def here_wego_map_positions(context):
    data_list = []
    sources = []
    for path in _prefs_files(context):
        values = _prefs(path)
        relative = context.get_relative_path(path)
        found = False
        raw = values.get('last_location', ('', ''))[1]
        if raw and ',' in raw:
            latitude, _, longitude = raw.partition(',')
            data_list.append(('Last Location', latitude.strip(), longitude.strip(),
                              '', '', relative))
            found = True
        raw = values.get('last_map_view_center', ('', ''))[1]
        if raw:
            try:
                centre = json.loads(raw)
            except ValueError:
                centre = {}
            position = str(centre.get('pos', ''))
            latitude, _, longitude = position.partition(',')
            data_list.append(('Last Map View Center', latitude.strip(), longitude.strip(),
                              centre.get('distance', ''), centre.get('zoomLevel', ''),
                              relative))
            found = True
        if found and path not in sources:
            sources.append(path)

    data_headers = ('Position', 'Latitude', 'Longitude',
                    'Distance (as stored)', 'Zoom Level (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def here_wego_settings(context):
    data_list = []
    sources = []
    for path in _prefs_files(context):
        values = _prefs(path)
        found = False
        for name in sorted(values):
            if name in SETTINGS_SKIP:
                continue
            tag, value = values[name]
            data_list.append((name, value, tag, context.get_relative_path(path)))
            found = True
        if found and path not in sources:
            sources.append(path)

    data_headers = ('Setting', 'Value', 'Type', 'Source File')
    return data_headers, data_list, '\n'.join(sources)
