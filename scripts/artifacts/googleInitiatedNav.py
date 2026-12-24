# pylint: disable=W0718
__artifacts_v2__ = {
    "get_googleInitiatedNav": {
        "name": "Google Maps - Navigation Cache Entries",
        "description": "Entries decoded from Google Maps' new_recent_history_cache_navigated.cs and new_car_recent_history_cache_navigated.cs: protobuf field 2 read as Unix microseconds, the text of field 4.1 and the coordinate values of field 4.5. No source for the field meanings is cited. What the timestamp marks, and whether navigation was started, is not established.",
        "author": "@AlexisBrignoni, Codex, Claude",
        "creation_date": "2023-10-16",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "Field 4.1 Text is field 4.1 of each field 1 entry, decoded as UTF-8 by this module. Navigation in the artifact name comes from the word navigated in the file name new_recent_history_cache_navigated.cs; it does not establish that navigation was started. Cache File names the file a row is from. The car file is read as the history of Google Maps on a car screen from its name only; no source for that is cited. Latitude and Longitude are the values of fields 4.5.3 and 4.5.4, the pair Google Maps Searches reads for its places. No source says what point they mark, and nothing shows it is the position of the device. Android User is read from the path of the file. Timestamp is field 2 read as Unix microseconds and shown as UTC, a reading for which no source is cited; the field meanings and the event the timestamp marks remain unestablished. Input is decoded after skipping its first 8 bytes. Copies of one file under different storage paths are read once when they are the same; when they differ, every copy is read and a row they share is reported once. The report-level source lists every selected file, including one that contributes no row. A file that does not decode, and an entry without field 2 or field 4.1, is skipped and logged. Original artifact contribution: @abrignoni.",
        "paths": ('*/new_recent_history_cache_navigated.cs',
                  '*/com.google.android.apps.maps/files/new_car_recent_history_cache_navigated.cs'),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.maps vc 1068243484 | 11 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.maps vc 1067057900 | 7 rows",
            "pixel3_a12": "Android 12 | com.google.android.apps.maps | 6 rows",
            "russell_a14": "Android 14 | com.google.android.apps.maps | 7 rows",
            "dragna_pixel9a_a16": "Android 16 | com.google.android.apps.maps | 2 rows",
            "hickman_a13": "Android 13 | com.google.android.apps.maps | 5 rows",
        },
    }
}

import datetime
import os

from scripts.ilapfuncs import decode_protobuf

from scripts.ilapfuncs import artifact_processor, logfunc
from scripts.artifacts.googleMapsSearches import TYPEDEF
from scripts.artifacts.storagePathViews import android_user, union_view_rows, unique_files


def _us_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


@artifact_processor
def get_googleInitiatedNav(context):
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
            logfunc(f'Google Maps - Navigation Cache Entries: {origin[0]} could not be read: {type(ex).__name__}')
            continue
        if not isinstance(values, dict):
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
                point = item['4'].get('5', {})
                copy_rows.append((_us_to_utc(item['2']), item['4']['1'].decode(errors='replace'),
                                  point.get('3', ''), point.get('4', '')) + origin)
            except (KeyError, TypeError, AttributeError) as ex:
                logfunc(f'Google Maps - Navigation Cache Entries: an entry of {origin[0]} was skipped: {ex!r}')
                continue

    data_headers = (('Timestamp', 'datetime'), 'Field 4.1 Text', 'Latitude', 'Longitude', 'Cache File',
                    'Android User')
    return data_headers, union_view_rows(context, file_rows.items()), '\n'.join(source_paths)
