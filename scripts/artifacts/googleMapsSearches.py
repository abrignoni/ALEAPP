# pylint: disable=W0718
__artifacts_v2__ = {
    "get_googleMapsSearches": {
        "name": "Google Maps Searches",
        "description": "Entries decoded from Google Maps' new_recent_history_cache_search.cs and new_car_recent_history_cache_search.cs: protobuf field 2 read as Unix microseconds, the text of field 4.1 (Place) and of field 5.1 (Search Text), the values of fields 4.5.3 and 4.5.4, or of 4.6.1.3 and 4.6.1.2 when 4.5 is absent, as stored, and field 11 as a URL. No source for the field meanings is cited. The files show the app held these entries; what the timestamp marks is not established.",
        "author": "@abrignoni, Claude",
        "creation_date": "2023-10-15",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Cache File names the file a row is from. The car file is read as the search history of "
                 "Google Maps on a car screen from its name only; no source for that is cited. "
                 "On the images in sample_data every entry held field 4 or field 5, never both, so "
                 "each row has a value in Place or in Search Text. Search Text is field 5.1; the name "
                 "follows the file name and no source for it is cited. Field 5 also holds field 5.2 "
                 "and, on some entries, field 5.4; neither is shown. The unit of the timestamp is the "
                 "reading of this module, shown as UTC. No source says what point Latitude and "
                 "Longitude mark, and nothing shows it is the position of the device. Android User is read from the path of the file. "
                 "Copies of one file under different storage paths are read once when they are the "
                 "same; when they differ, every copy is read and a row they share is reported once.",
        "paths": ('*/com.google.android.apps.maps/files/new_recent_history_cache_search.cs',
                  '*/com.google.android.apps.maps/files/new_car_recent_history_cache_search.cs'),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.maps vc 1068243484 | 7 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.maps vc 1064201040 | 10 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.maps vc 1067620099 | 6 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.maps vc 1068347331 | 1 row",
            "sharon_a14": "Android 14 | com.google.android.apps.maps vc 1067648704 | 8 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.maps vc 1067057900 | 7 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.maps vc 1067804533 | 3 rows",
            "cookbook_a11": "Android 11 | com.google.android.apps.maps | 4 rows",
            "falken_a326u_a13": "Android 13 | com.google.android.apps.maps | 9 rows",
            "pixel3_a11": "Android 11 | com.google.android.apps.maps | 8 rows",
            "russell_a14": "Android 14 | com.google.android.apps.maps | 9 rows",
            "sharon_a13": "Android 13 | com.google.android.apps.maps | 8 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.maps | 9 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.maps | 10 rows",
            "hickman_a13": "Android 13 | com.google.android.apps.maps | 8 rows",
        },
    }
}

import datetime
import os

from scripts.ilapfuncs import decode_protobuf

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files

TYPEDEF = {'1': {'type': 'message', 'message_typedef': {'2': {'type': 'int', 'name': ''}, '4': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'bytes', 'name': ''}, '3': {'type': 'bytes', 'name': ''}, '4': {'type': 'bytes', 'name': ''}, '5': {'type': 'message', 'message_typedef': {'3': {'type': 'double', 'name': ''}, '4': {'type': 'double', 'name': ''}}, 'name': ''}, '10': {'type': 'int', 'name': ''}, '11': {'type': 'bytes', 'name': ''}, '12': {'type': 'int', 'name': ''}, '13': {'type': 'int', 'name': ''}, '14': {'type': 'int', 'name': ''}, '17': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '3': {'type': 'bytes', 'name': ''}, '4': {'type': 'message', 'message_typedef': {'3': {'type': 'fixed64', 'name': ''}, '4': {'type': 'fixed64', 'name': ''}}, 'name': ''}, '5': {'type': 'bytes', 'name': ''}, '6': {'type': 'bytes', 'name': ''}, '8': {'type': 'fixed32', 'name': ''}, '9': {'type': 'int', 'name': ''}, '10': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'bytes', 'name': ''}}, 'name': ''}, '11': {'type': 'int', 'name': ''}, '13': {'type': 'message', 'message_typedef': {'4': {'type': 'bytes', 'name': ''}, '5': {'type': 'message', 'message_typedef': {'3': {'type': 'int', 'name': ''}, '4': {'type': 'int', 'name': ''}, '5': {'type': 'int', 'name': ''}, '6': {'type': 'int', 'name': ''}}, 'name': ''}}, 'name': ''}, '14': {'type': 'bytes', 'name': ''}, '16': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {}, 'name': ''}}, 'name': ''}, '21': {'type': 'bytes', 'name': ''}, '24': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '4': {'type': 'bytes', 'name': ''}, '5': {'type': 'bytes', 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}}, 'name': ''}, '6': {'type': 'message', 'message_typedef': {'1': {'type': 'message', 'message_typedef': {'1': {'type': 'double', 'name': ''}, '2': {'type': 'double', 'name': ''}, '3': {'type': 'double', 'name': ''}}, 'name': ''}, '3': {'type': 'message', 'message_typedef': {'1': {'type': 'int', 'name': ''}, '2': {'type': 'int', 'name': ''}}, 'name': ''}, '4': {'type': 'fixed32', 'name': ''}}, 'name': ''}, '16': {'type': 'int', 'name': ''}}, 'name': ''}, '5': {'type': 'message', 'message_typedef': {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'bytes', 'name': ''}, '4': {'type': 'bytes', 'name': ''}}, 'name': ''}, '9': {'type': 'int', 'name': ''}, '1': {'type': 'bytes', 'name': ''}, '11': {'type': 'bytes', 'name': ''}}, 'name': ''}, '2': {'type': 'bytes', 'name': ''}}


def _us_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _extract_search(item):
    timeofsearch = item['2']
    place = item.get('4', '')
    latitude = ''
    longitude = ''
    if place != '':
        if item['4'].get('5', '') != '':
            latitude = item['4']['5']['3']
            longitude = item['4']['5']['4']
        elif item['4'].get('6', '') != '':
            latitude = item['4']['6']['1']['3']
            longitude = item['4']['6']['1']['2']
    place = place if isinstance(place, str) else place['1'].decode(errors='replace')
    search_text = item.get('5', {}).get('1', b'').decode(errors='replace')
    url = item.get('11', b'').decode(errors='replace')
    return (_us_to_utc(timeofsearch), place, search_text, latitude, longitude, url)


@artifact_processor
def get_googleMapsSearches(context):
    files_found = unique_files(context, keep_differing_views=True)
    file_rows = {}
    source_paths = []
    for file_found in files_found:
        file_found = str(file_found)
        source_paths.append(file_found)
        copy_rows = file_rows[file_found] = []
        origin = (os.path.basename(file_found), android_user(context.get_relative_path(file_found)))
        try:
            with open(file_found, 'rb') as f:
                data = f.read()
            values, _ = decode_protobuf(data[8:], TYPEDEF)
        except Exception as ex:
            logfunc(f'Google Maps Searches: {origin[0]} could not be read: {type(ex).__name__}')
            continue
        entry = values.get('1')
        if isinstance(entry, list):
            items = entry
        elif isinstance(entry, dict):
            items = [entry]
        else:
            items = []
        for item in items:
            try:
                copy_rows.append(_extract_search(item) + origin)
            except (KeyError, TypeError, AttributeError) as ex:
                logfunc(f'Google Maps Searches: an entry of {origin[0]} was skipped: {ex!r}')
                continue

    data_headers = (('Timestamp', 'datetime'), 'Place', 'Search Text', 'Latitude', 'Longitude', 'URL',
                    'Cache File', 'Android User')
    return data_headers, union_view_rows(context, file_rows.items()), '\n'.join(source_paths)
