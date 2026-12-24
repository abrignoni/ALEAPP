# pylint: disable=W0718
__artifacts_v2__ = {
    "get_googleMapsGmm": {
        "name": "Google Maps Directions",
        "description": "Parse Google Maps GMM directions (gmm_storage.db)",
        "author": "@AlexisBrignoni, @G33KF, Claude",
        "creation_date": "2022-12-30",
        "last_update_date": "2026-12-24",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": "A row is a directions URL whose text starts with /dir/, read from a gmm_storage_table record "
                 "as a protobuf string field: the varint just before the text is its length and the byte "
                 "before that a string field tag; the text is UTF-8 without control characters. A /dir/ that "
                 "is not such a field (one inside a longer URL, a length past the record) is reported from "
                 "/dir/ to the first control byte, decoded with replacement, and counted in the log. A record "
                 "that is a Java serialization stream holds the protobuf as block data, in blocks of 1024 "
                 "bytes each after a block header (the last one can be short); the headers are removed before "
                 "the URL is read, so a URL that crosses a block boundary reads whole. On galaxys10_a10, "
                 "pixel3_a11, pixel3_a12, pixel7a_a14, samsunga53_a14 and userb2_a13 (13 rows in sample_data) "
                 "every record holding /dir/ has that layout, and 6 of those 13 URLs cross a boundary: 2 on "
                 "pixel3_a11 and 4 on pixel7a_a14. Each URL of a record is a row, and the same URL twice in "
                 "one record is one row (no record of those images holds two); records with none are not "
                 "reported. \"https://google.com/maps\" is prepended by this parser, not stored. The waypoints "
                 "are the path segments after /dir/, up to ?, a segment starting with @ (the map view) or one "
                 "holding = (data=, am=). First Route Point Latitude and Longitude are the first waypoint and To Latitude and To "
                 "Longitude the last, each where it is a \"lat,lon\" pair, as written and not range-checked; a "
                 "waypoint written as a place name gives no position. When the last waypoint is not a pair, To "
                 "Latitude and To Longitude are the last !2d and !1d values of the URL, which may belong to "
                 "another waypoint. Type is _key_pri as stored. Whether the route was followed is not "
                 "established by this record. Android User is the user in the path (0 for data/data) and is "
                 "blank for a file outside an app data folder.",
        "paths": ('*/com.google.android.apps.maps/databases/gmm_storage.db*',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "map-pin",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.maps vc 1068243484 | 13 rows",
            "cookbook_a11": "Android 11 | 31 rows",
            "dragna_pixel9a_a16": "Android 16 | 1 row",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.maps vc 1064201040 | 2 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.maps vc 1068624404 | 0 rows",
            "hc_pixel8pro_a17": "Android 17 | 0 rows",
            "hickman_a13": "Android 13 | 4 rows",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.maps vc 1068243484 | 0 rows",
            "pixel3_a11": "Android 11 | 2 rows",
            "pixel3_a12": "Android 12 | 2 rows",
            "pixel7a_a14": "Android 14 | com.google.android.apps.maps vc 1067620099 | 4 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.maps vc 1067057900 | 6 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | com.google.android.apps.maps vc 1068326445 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.maps vc 1068347331 | 1 row",
            "sharon_a13": "Android 13 | 9 rows",
            "sharon_a14": "Android 14 | com.google.android.apps.maps vc 1067648704 | 0 rows",
            "userb2_a13": "Android 13 | com.google.android.apps.maps vc 1067804533 | 3 rows",
        },
    },
    "get_googleMapsGmm_places": {
        "name": "Google Maps Label Places",
        "description": "Parse Google Maps GMM labeled places (gmm_myplaces.db)",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2022-12-30",
        "last_update_date": "2026-12-21",
        "requirements": "none",
        "category": "Locations & Maps",
        "notes": ("Key (as stored) is the sync_item key_string column, reported as stored; what its "
                  "values mean is not established and no label is assigned from it. Label is the "
                  "text held in the row's protobuf and is blank where the protobuf holds none. "
                  "Timestamp is "
                  "the sync_item timestamp column read as Unix milliseconds; what it marks is not "
                  "established. A row whose protobuf cannot be decoded is not reported. A stored "
                  "label does not establish "
                  "that the address is the person's residence or workplace, only that the entry "
                  "carries that label.\n"
                  "Latitude and Longitude are the stored values multiplied by 0.000001 and rounded "
                  "to six decimal places, that is read as E6-scaled integers.\n"
                  "A gmm_myplaces.db whose schema SQLite cannot read is logged as not read and adds no "
                  "rows. On cookbook_a11 the schema record of the sync_corpus table is damaged, so "
                  "SQLite, opened as this module opens it, refuses every query on that file. Read "
                  "with writable_schema on, its sync_item table holds 0 rows.\n"
                  "Android User is the user in the path (0 for data/data)."),
        "paths": ('*/com.google.android.apps.maps/databases/gmm_myplaces.db*',),
        "output_types": "all",
        "artifact_icon": "map-pin",
        "sample_data": {
            "anne_a15": "Android 15 | com.google.android.apps.maps vc 1068243484 | 1 row",
            "cookbook_a11": "Android 11 | com.google.android.apps.maps vc 1065906104 | not read, schema damaged",
            "dragna_pixel9a_a16": "Android 16 | 0 rows",
            "emu_a15_oss_v17": "Android 15 | 0 rows",
            "galaxys10_a10": "Android 10 | com.google.android.apps.maps vc 1064201040 | 0 rows",
            "hc_pixel8pro_a16": "Android 16 | com.google.android.apps.maps vc 1068624404 | 1 row",
            "hc_pixel8pro_a17": "Android 17 | 1 row",
            "hickman_a13": "Android 13 | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.google.android.apps.maps vc 1068243484 | 0 rows",
            "pixel3_a11": "Android 11 | 1 row",
            "pixel3_a12": "Android 12 | 1 row",
            "pixel7a_a14": "Android 14 | com.google.android.apps.maps vc 1067620099 | 0 rows",
            "russell_a14": "Android 14 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.google.android.apps.maps vc 1067057900 | 0 rows",
            "s20fe_a13": "Android 13 | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 0 rows",
            "samsunga53_a14": "Android 14 | 0 rows",
            "samsungs20_a13": "Android 13 | com.google.android.apps.maps vc 1068347331 | 1 row",
            "sharon_a13": "Android 13 | 1 row",
            "sharon_a14": "Android 14 | com.google.android.apps.maps vc 1067648704 | 1 row",
            "userb2_a13": "Android 13 | com.google.android.apps.maps vc 1067804533 | 0 rows",
        },
    }
}

import datetime
import itertools
import re
import sqlite3
import urllib.parse

from scripts.ilapfuncs import decode_protobuf

from scripts.ilapfuncs import artifact_processor, logfunc, open_sqlite_db_readonly
from scripts.artifacts.storagePathViews import android_user, unique_files

_PAIR = re.compile(r'\s*(-?\d{1,3}(?:\.\d+)?)\s*,\s*(-?\d{1,3}(?:\.\d+)?)\s*')
_FULL_BLOCK = re.compile(rb'\x7a\x00\x00\x04\x00')  # TC_BLOCKDATALONG with a 1024-byte length


def _unblock(data):
    """The record with the Java block-data headers of its payload removed. A record that is a
    Java serialization stream (it starts with ACED0005) holds its payload as block data: blocks
    of 1024 bytes, each after 0x7A and a four-byte length (0x77 and a one-byte length for a short
    one), up to 0x78, the end of block data. A string that crosses a block boundary has a header
    inside it. Every header of the run is removed: a run that does not end at 0x78 keeps the bytes
    after it as they are."""
    match = _FULL_BLOCK.search(data) if data.startswith(b'\xac\xed\x00\x05') else None
    if match is None:
        return data
    parts, pos = [data[:match.start()]], match.start()
    while pos < len(data) and data[pos] in (0x77, 0x7a):
        size = 2 if data[pos] == 0x77 else 5
        length = int.from_bytes(data[pos + 1:pos + size], 'big')
        parts.append(data[pos + size:pos + size + length])
        pos += size + length
    return b''.join(parts) + data[pos:]


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _run(source_path, sql):
    if not source_path:
        return []
    db = open_sqlite_db_readonly(source_path)
    cursor = db.cursor()
    try:
        cursor.execute(sql)
        rows = cursor.fetchall()
    except sqlite3.Error:
        rows = []
    db.close()
    return rows


def _has_table(source_path, table):
    """True when the database lists the table. Raises sqlite3.DatabaseError when SQLite cannot
    read the schema, so that a damaged file is not reported as one without the table."""
    db = open_sqlite_db_readonly(source_path)
    if db is None:
        raise sqlite3.DatabaseError('the file could not be opened')
    try:
        return bool(db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?",
                               (table,)).fetchall())
    finally:
        db.close()


def _url_at(data, idx):
    """The protobuf string field whose text starts at idx ("/dir/..."): the varint just before
    it is its length and the byte(s) before that a tag of wire type 2. None when there is no
    such tag, the length runs past the record, or the text is not UTF-8 without control
    characters."""
    j = idx - 1
    if j < 1 or data[j] & 0x80:
        return None
    while j > 1 and data[j - 1] & 0x80 and idx - j < 3:
        j -= 1
    tag_end = data[j - 1]  # the tag's last byte; a two-byte tag's first byte carries the wire type
    if tag_end & 0x07 != 2 and not (j >= 2 and data[j - 2] & 0x80 and data[j - 2] & 0x07 == 2):
        return None
    length = 0
    for k, b in enumerate(data[j:idx]):
        length |= (b & 0x7f) << (7 * k)
    raw = data[idx:idx + length]
    if length < 6 or len(raw) != length or any(b < 0x20 or b == 0x7f for b in raw):
        return None
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        return None


def _text_at(data, idx):
    """The text from idx to the first control byte, for a /dir/ that is not a string field of its own
    (one inside a longer URL), decoded as UTF-8 with replacement."""
    end = idx
    while end < len(data) and data[end] >= 0x20 and data[end] != 0x7f:
        end += 1
    return data[idx:end].decode('utf-8', 'replace')


def _pair(segment):
    m = _PAIR.fullmatch(urllib.parse.unquote_plus(segment))
    return (m.group(1), m.group(2)) if m else None


def _positions(url):
    """(start lat, lon, destination lat, lon) from the waypoints after /dir/."""
    path = url.split('/dir/', 1)[1].split('?', 1)[0]
    segments = list(itertools.takewhile(lambda s: not s.startswith('@') and '=' not in s, path.split('/')))
    while segments and segments[-1] == '':
        segments.pop()
    start = _pair(segments[0]) if segments else None
    end = _pair(segments[-1]) if len(segments) > 1 else None
    if end is None:
        lon = re.findall(r'!1d(-?[\d.]+)', url)
        lat = re.findall(r'!2d(-?[\d.]+)', url)
        if lon and lat:
            end = (lat[-1], lon[-1])
    return (start or ('', '')) + (end or ('', ''))


@artifact_processor
def get_googleMapsGmm(context):
    files_found = unique_files(context)
    source_paths = []
    data_list = []
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('gmm_storage.db'):
            continue
        source_paths.append(file_found)
        source = context.get_relative_path(file_found)
        inside = 0
        for rowid, data, keypri in _run(file_found, 'SELECT rowid, _data, _key_pri FROM gmm_storage_table'):
            if isinstance(data, str):
                data = data.encode()
            if not isinstance(data, bytes):
                continue
            data = _unblock(data)
            end = 0
            seen = set()
            for match in re.finditer(rb'/dir/', data):
                if match.start() < end:
                    continue  # inside the URL read just before
                directions = _url_at(data, match.start())
                if directions is None:
                    inside += 1
                    directions = _text_at(data, match.start())
                end = match.start() + len(directions.encode())
                if directions in seen:
                    continue
                seen.add(directions)
                fromlat, fromlon, tolat, tolon = _positions(directions)
                data_list.append(('https://google.com/maps' + directions, fromlat, fromlon, tolat, tolon,
                                  rowid, keypri, android_user(source)))
        if inside:
            logfunc(f'Google Maps Directions: {inside} /dir/ string(s) in {source} are not a string field of '
                    'their own; each is reported from /dir/ to the first control byte')

    data_headers = ('Directions URL', 'First Route Point Latitude', 'First Route Point Longitude', 'To Latitude', 'To Longitude',
                    'Row ID', 'Type', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def get_googleMapsGmm_places(context):
    files_found = unique_files(context)
    source_paths = []
    data_list = []
    for file_found in files_found:
        file_found = str(file_found)
        if not file_found.endswith('gmm_myplaces.db'):
            continue
        source_paths.append(file_found)
        source = context.get_relative_path(file_found)
        # Older gmm_myplaces.db generations have no sync_item table
        # (community report, PR #633).
        try:
            has_sync_item = _has_table(file_found, 'sync_item')
        except sqlite3.DatabaseError as ex:
            # A damaged schema record stops SQLite reading any table of the file, which is not
            # the same finding as a file without the table (cookbook_a11).
            logfunc(f'Google Maps Label Places: {source} was not read, because SQLite could not read '
                    f'its schema: {ex}')
            continue
        if not has_sync_item:
            logfunc(f'Google Maps Label Places: {source} holds no sync_item table; this gmm_myplaces.db '
                    'generation is not covered')
            continue
        rows = _run(file_found, '''
            SELECT rowid, key_string, round(latitude*.000001, 6), round(longitude*.000001, 6),
            sync_item, timestamp
            FROM sync_item
        ''')
        for row in rows:
            try:
                pb = decode_protobuf(row[4], 'None')
                label = pb[0].get('6', {}).get('7', b'').decode('utf-8')
                address = pb[0].get('6', {}).get('2', b'').decode('utf-8')
                url = pb[0].get('6', {}).get('6', b'').decode('utf-8')
            except Exception:
                continue
            data_list.append((_ms_to_utc(row[5]), row[1], label, row[2], row[3], address, url,
                              android_user(source)))

    data_headers = (('Timestamp', 'datetime'), 'Key (as stored)', 'Label', 'Latitude', 'Longitude',
                    'Address', 'URL', 'Android User')
    return data_headers, data_list, '\n'.join(source_paths)
