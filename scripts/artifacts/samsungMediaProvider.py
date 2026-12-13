__artifacts_v2__ = {
    "samsungMediaFiles": {
        "name": "Samsung Media Provider - Files",
        "description": "Files listed in the Samsung media provider's files table (media.db): "
                       "file path and name, taken, added and modified times, coordinates "
                       "and packed address, the captured URL and captured app values, the "
                       "Is Favorite, Is Hide, Is Trashed and Deleted values as stored, and "
                       "the database each row came from.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-09-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "The Address column is the packed multi-part string as stored (parts "
                 "separated by '|'). Reference: Cellebrite Location Booklet 2025. Every "
                 "media.db the declared path matches is read, except that where one "
                 "user's database appears under more than one of the data/data, data/user "
                 "and data_mirror/data_ce storage paths, only one copy is read. A database "
                 "present only under data_mirror/data_ce is read as well; no tested image "
                 "carries one, and that case was exercised on a constructed tree. On "
                 "cookbook_a11 and samsungs20_a13 a second media.db sits under user/150, "
                 "and each image's system/users/150.xml records user 150 as a managed "
                 "profile named Secure Folder. Latitude and Longitude are left blank when "
                 "either is NULL or both are 0. The Source DB Path column names the "
                 "database each row came from, and the report's located-at line lists "
                 "every database read, including any that returned no rows. Is Hide and "
                 "Deleted held no value on any row of the ten tested images, and Is "
                 "Favorite and Is Trashed held only 0 or no value, so the tested images do "
                 "not show what any other value in those columns records.",
        "paths": ('*/com.samsung.android.providers.media/databases/media.db*',),
        "output_types": "all",
        "artifact_icon": "image",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | com.samsung.android.providers.media | 94 rows",
            "anne_a15": "Android 15 | com.samsung.android.providers.media | 223 rows",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.media | 17 rows",
            "falken_a326u_a13": "Android 13 | com.samsung.android.providers.media | 30 rows",
            "galaxys10_a10": "Android 10 | com.samsung.android.providers.media | 32 rows",
            "s20fe_a13": "Android 13 | com.samsung.android.providers.media | 9 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.media | 2 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.media | 16 rows",
            "sharon_a13": "Android 13 | com.samsung.android.providers.media | 336 rows",
            "sharon_a14": "Android 14 | com.samsung.android.providers.media | 1439 rows",
        },
    },
    "samsungMediaLocations": {
        "name": "Samsung Media Provider - Locations",
        "description": "Entries in the Samsung media provider's location table (media.db): "
                       "coordinates with country, locality, street and address text, and "
                       "the database each row came from.",
        "author": "@abrignoni",
        "creation_date": "2026-07-30",
        "last_update_date": "2026-09-12",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Reference: Cellebrite Location Booklet 2025. Every media.db the declared "
                 "path matches is read, except that where one user's database appears "
                 "under more than one of the data/data, data/user and data_mirror/data_ce "
                 "storage paths, only one copy is read. A database present only under "
                 "data_mirror/data_ce is read as well; no tested image carries one, and "
                 "that case was exercised on a constructed tree. On cookbook_a11 and "
                 "samsungs20_a13 a second media.db sits under user/150, and each image's "
                 "system/users/150.xml records user 150 as a managed profile named "
                 "Secure Folder. Latitude and Longitude are left blank when either is NULL or "
                 "both are 0. The Source DB Path column names the database each row came from, "
                 "and the report's located-at line lists every database read, including any "
                 "that returned no rows.",
        "paths": ('*/com.samsung.android.providers.media/databases/media.db*',),
        "output_types": ['html', 'tsv', 'lava', 'kml'],
        "artifact_icon": "map-pin",
        "sample_data": {
            "adams_ss135dl_a13": "Android 13 | com.samsung.android.providers.media | 119 rows",
            "anne_a15": "Android 15 | com.samsung.android.providers.media | 91 rows",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.media | 2 rows",
            "falken_a326u_a13": "Android 13 | com.samsung.android.providers.media | 22 rows",
            "galaxys10_a10": "Android 10 | com.samsung.android.providers.media | 15 rows",
            "s20fe_a13": "Android 13 | com.samsung.android.providers.media | 0 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.media | 0 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.media | 0 rows",
            "sharon_a13": "Android 13 | com.samsung.android.providers.media | 48 rows",
            "sharon_a14": "Android 14 | com.samsung.android.providers.media | 116 rows",
        },
    },
    "samsungMediaSceneOcrText": {
        "name": "Samsung Media Provider - Scene OCR Text",
        "description": "Text stored in the ocr_tags column of the scene table in the Samsung "
                       "media provider's media.db, joined to the file each row is recorded "
                       "against.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Rows are the scene rows whose ocr_tags value is not empty. Recognised Text "
                 "is ocr_tags with each 0x1F character shown as ' | '; apart from that the "
                 "text is as stored. The column is named ocr_tags. What wrote the text is "
                 "not established from code. Text like this can be partial or wrong. Scene "
                 "Type is scene.scene_type as stored. On anne_a15 all 52 rows with ocr_tags "
                 "had scene_type 3 and no scene_name, and no row with another scene_type had "
                 "ocr_tags. What the scene_type values mean is not established from code. On "
                 "anne_a15 the 52 ocr_tags values were identical, row for row on "
                 "sec_media_id, to the image_ocr_tag values of cmh.db's ocr_tag table (read "
                 "by the CMH Image OCR Text artifact); 42 of the 52 held 0x1F. On anne_a15 "
                 "Scene Type (as stored) was 3 on every row, and Source DB Path held one "
                 "value on every row, as the image has one media.db. On the Android 14 "
                 "images sharon_a14 and samsunga53_a14 the artifact returned no rows because "
                 "scene has no ocr_tags column there; the CMH Image OCR Text artifact "
                 "reports 1,007 rows and 1 row on them. Sec Media ID is scene.sec_media_id, "
                 "joined to files._id in the same database; every ocr_tags row on anne_a15 "
                 "found its files row. A scene row with no matching files row is still "
                 "reported, with the file columns empty. Date Taken and Date Added are the "
                 "linked file's datetaken and date_added, not the time the text was "
                 "recorded; scene has no time column read here. Their unit is chosen from "
                 "the size of each value, which is not sourced from code, and fractions of a "
                 "second are dropped. Every media.db the declared path matches is read, with "
                 "the same copy selection as the Samsung Media Provider - Files artifact. "
                 "Media is the file the linked files row's _data path names, attached only "
                 "when the acquisition holds that exact shared-storage path (under the "
                 "data/media, userdata/media or storage/emulated folder of the Android user "
                 "the path names, beside the media.db); the file name alone is never "
                 "matched, and differing copies are not attached. It is the file as "
                 "acquired. An empty Media cell does not show that the file is absent: only "
                 "those folders are searched, a recorded path outside them (such as one on "
                 "an SD card) is not looked up, and the cell is also empty when the copies "
                 "differ or the file could not be read.",
        "paths": ('*/com.samsung.android.providers.media/databases/media.db*',),
        "output_types": "standard",
        "artifact_icon": "file-text",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.providers.media | 52 rows",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.media | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.samsung.android.providers.media | 0 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.media | 0 rows",
            "sharon_a14": "Android 14 | com.samsung.android.providers.media | 0 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.media | 0 rows",
        },
    },
    "samsungMediaSceneLabels": {
        "name": "Samsung Media Provider - Scene Labels",
        "description": "Labels in the scene_name column of the scene table in the Samsung "
                       "media provider's media.db, joined to the file each row is recorded "
                       "against.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Rows are the scene rows whose scene_name value is not empty. Scene Name, "
                 "Parent Name, Is Subscene, Scene Score, Scene Type and QR/Barcode Info "
                 "(scene_qr_barcode_info) are the scene columns of those names as stored; a "
                 "column the database does not have is left empty. None of the scene columns "
                 "read here names what produced a label. A label records what was stored "
                 "against the file; it is not a statement that the subject was present. The "
                 "scale of Scene Score and the meaning of the Scene Type values are not "
                 "established. On anne_a15 the 2,766 scene_type 1 rows held 219 distinct "
                 "labels and all but 4 carried a score. The 91 scene_type 2 rows held 7 "
                 "distinct labels and no score. The 4 scene_type 4 rows held one label and "
                 "no score. On anne_a15 most of these labels are also in cmh.db's tag_map "
                 "table (read by the CMH Scene Tags artifact). A file and label pair can "
                 "repeat: the 2,861 rows hold 2,308 distinct pairs. Of those, 2,217 were in "
                 "both databases, and the other 91, all with scene_type 2 or 4, were only in "
                 "media.db. On sharon_a14 all 442 distinct pairs were in both. On anne_a15 "
                 "Source DB Path held one value on every row, as the image has one media.db. "
                 "Sec Media ID is scene.sec_media_id, joined to files._id in the same "
                 "database; every labelled row on anne_a15 found its files row. A scene row "
                 "with no matching files row is still reported, with the file columns empty. "
                 "Date Taken and Date Added are the linked file's datetaken and date_added, "
                 "not the time the label was recorded. Their unit is chosen from the size of "
                 "each value, which is not sourced from code, and fractions of a second are "
                 "dropped. On anne_a15 Date Added matched CMH Scene Tags on all 216 files "
                 "both artifacts list, and Date Taken matched it to the second on the 212 of "
                 "them that have one in media.db. Every media.db the declared path matches "
                 "is read, with the same copy selection as the Samsung Media Provider - "
                 "Files artifact. Media is the file the linked files row's _data path names, "
                 "attached only when the acquisition holds that exact shared-storage path "
                 "(under the data/media, userdata/media or storage/emulated folder of the "
                 "Android user the path names, beside the media.db); the file name alone is "
                 "never matched, and differing copies are not attached. It is the file as "
                 "acquired. An empty Media cell does not show that the file is absent: only "
                 "those folders are searched, a recorded path outside them (such as one on "
                 "an SD card) is not looked up, and the cell is also empty when the copies "
                 "differ or the file could not be read.",
        "paths": ('*/com.samsung.android.providers.media/databases/media.db*',),
        "output_types": "standard",
        "artifact_icon": "tag",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.providers.media | 2861 rows",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.media | 13 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.samsung.android.providers.media | 150 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.media | 24 rows",
            "sharon_a14": "Android 14 | com.samsung.android.providers.media | 497 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.media | 1 row",
        },
    },
    "samsungMediaSceneQrBarcode": {
        "name": "Samsung Media Provider - Scene QR and Barcode Content",
        "description": "Values in the scene_qr_barcode_info column of the scene table in the "
                       "Samsung media provider's media.db, joined to the file each row is "
                       "recorded against.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Rows are the scene rows whose scene_qr_barcode_info value is not empty. "
                 "The value is reported exactly as stored and is not decoded, resolved or "
                 "requested; a stored URL is text in the database and does not show that "
                 "anyone opened it. None of the scene columns read here names what produced "
                 "the value. The same value can appear on more than one row, one per label "
                 "stored against the file: on anne_a15 each of the 2 values was on 2 rows, "
                 "under two different labels, and the 2 values were identical, file for file "
                 "on sec_media_id, to the scene_qr_barcode_info values of cmh.db's tag_map "
                 "table (read by the CMH QR and Barcode Content artifact). Scene Name and "
                 "Scene Type are as stored. On anne_a15 Scene Type (as stored) was 1, MIME "
                 "Type was image/jpeg and Source DB Path held one value on every row. Sec "
                 "Media ID is scene.sec_media_id, joined to files._id in the same database; "
                 "a row with no matching files row is still reported, with the file columns "
                 "empty. Date Taken and Date Added are the linked file's datetaken and "
                 "date_added, not the time the value was recorded. Their unit is chosen from "
                 "the size of each value, which is not sourced from code, and fractions of a "
                 "second are dropped. Every media.db the declared path matches is read, with "
                 "the same copy selection as the Samsung Media Provider - Files artifact. "
                 "Media is the file the linked files row's _data path names, attached only "
                 "when the acquisition holds that exact shared-storage path (under the "
                 "data/media, userdata/media or storage/emulated folder of the Android user "
                 "the path names, beside the media.db); the file name alone is never "
                 "matched, and differing copies are not attached. It is the file as "
                 "acquired. An empty Media cell does not show that the file is absent: only "
                 "those folders are searched, a recorded path outside them (such as one on "
                 "an SD card) is not looked up, and the cell is also empty when the copies "
                 "differ or the file could not be read.",
        "paths": ('*/com.samsung.android.providers.media/databases/media.db*',),
        "output_types": "standard",
        "artifact_icon": "maximize",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.providers.media | 4 rows",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.media | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.samsung.android.providers.media | 0 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.media | 0 rows",
            "sharon_a14": "Android 14 | com.samsung.android.providers.media | 0 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.media | 0 rows",
        },
    },
    "samsungMediaUserTags": {
        "name": "Samsung Media Provider - User Tags",
        "description": "Tags in the usertag table of the Samsung media provider's media.db, "
                       "joined to the file each tag is recorded against.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-12",
        "last_update_date": "2026-12-13",
        "requirements": "none",
        "category": "Photos & Media",
        "notes": "Rows come from the usertag table. Tag is usertag.tag as stored. Tag "
                 "Timestamp is usertag.timestamp read as Unix milliseconds and reported as "
                 "UTC. In one controlled test on a One UI 9 device, the value read this way "
                 "fell two seconds after a screenshot taken just before the tag was applied; "
                 "the unit is not sourced from code. Sec Media ID is usertag.sec_media_id, "
                 "joined to files._id, the join the usertag_view in anne_a15's media.db "
                 "makes. A tag with no matching files row is still reported, with the file "
                 "columns empty. Date Taken and Date Added are the linked file's datetaken "
                 "and date_added; on anne_a15 Date Taken was empty on the one row, because "
                 "the tagged file's datetaken holds no value in media.db. The two file dates' unit is "
                 "chosen from the size of each value, which is not sourced from code, and "
                 "fractions of a second are dropped. On anne_a15 the one usertag row held "
                 "the same file id, tag and timestamp as the one usertag row of cmh.db (read "
                 "by the CMH User Tags artifact). This artifact does not report how a row "
                 "was created. The usertag columns server_id, dirty and sync_generation are "
                 "not reported and their meaning is not established. Every media.db the "
                 "declared path matches is read, with the same copy selection as the Samsung "
                 "Media Provider - Files artifact. Media is the file the linked files row's "
                 "_data path names, attached only when the acquisition holds that exact "
                 "shared-storage path (under the data/media, userdata/media or "
                 "storage/emulated folder of the Android user the path names, beside the "
                 "media.db); the file name alone is never matched, and differing copies are "
                 "not attached. It is the file as acquired. An empty Media cell does not "
                 "show that the file is absent: only those folders are searched, a recorded "
                 "path outside them (such as one on an SD card) is not looked up, and the "
                 "cell is also empty when the copies differ or the file could not be read.",
        "paths": ('*/com.samsung.android.providers.media/databases/media.db*',),
        "output_types": "standard",
        "artifact_icon": "user-check",
        "sample_data": {
            "anne_a15": "Android 15 | com.samsung.android.providers.media | 1 row",
            "cookbook_a11": "Android 11 | com.samsung.android.providers.media | 0 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | com.samsung.android.providers.media | 0 rows",
            "samsungs20_a13": "Android 13 | com.samsung.android.providers.media | 0 rows",
            "sharon_a14": "Android 14 | com.samsung.android.providers.media | 0 rows",
            "samsunga53_a14": "Android 14 | com.samsung.android.providers.media | 0 rows",
        },
    },
}

import filecmp
import os
import re
from datetime import datetime, timezone

from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records, \
    convert_unix_ts_to_utc, does_table_exist_in_db, open_sqlite_db_readonly, \
    check_in_media, logfunc
from scripts.artifacts.storagePathViews import canonical_path, unique_files


def _media_dbs(context):
    '''Every distinct media.db the seeker staged, without the -wal/-shm sidecars.

    unique_files collapses the storage-view copies of one user's database (data/data,
    data/user/<id>, data_mirror/data_ce/<volume>/<id>) and keeps different users apart,
    because canonical_path keeps the Android user id in its key.'''
    return [file_found for file_found in unique_files(context)
            if file_found.endswith('media.db')]


def _ts(value):
    if not value:
        return ''
    return convert_unix_ts_to_utc(value)


def _ms_ts(value):
    '''A value stored as Unix milliseconds, as UTC.'''
    if not value:
        return ''
    try:
        return datetime.fromtimestamp(int(value) / 1000, timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


_SHARED_STORAGE = re.compile(r'/(?:storage/emulated|data/media)/(\d+)/(.+)')


def _media_preview(context, recorded_path, source_db, cache):
    '''The media reference for the file a files row's _data names, or '' when the
    acquisition does not hold exactly that file.

    Only a shared-storage path (/storage/emulated/<user>/... or /data/media/<user>/...) is
    looked up, under the data/media, userdata/media and storage/emulated views of that user
    beside the media.db that names it. The whole evidence path is compared: other folders
    repeat a shared-storage path inside them, such as data/sec/photoeditor/<user>/storage/
    emulated/<user>/... on cookbook_a11, where the file held there differs from the recorded
    one. Byte-identical copies under two views count once; differing copies are not attached.'''
    # canonical_path puts a NUL after the folder that holds the Android data tree.
    root, found_root, _rest = canonical_path(source_db)[0].partition('\x00')
    root = root.lstrip('/') if found_root else ''
    key = (root, recorded_path)
    if key in cache:
        return cache[key]
    cache[key] = ''
    if not isinstance(recorded_path, str):
        return ''
    shared = _SHARED_STORAGE.fullmatch(recorded_path)
    if not shared or any(part in ('', '.', '..') for part in shared[2].split('/')):
        return ''
    user, tail = shared.groups()
    seeker = context.get_seeker()
    found = []
    for layout in ('data/media', 'userdata/media', 'storage/emulated'):
        wanted = f'{root}{layout}/{user}/{tail}'
        escaped = ''.join(f'[{char}]' if char in '[*?' else char for char in wanted)
        for staged in seeker.search(f'*/{escaped}'):
            staged = str(staged)
            info = seeker.file_infos.get(staged)
            if info and info.source_path.lstrip('/') == wanted and os.path.isfile(staged):
                found.append(staged)
    if not found:
        return ''
    try:
        if any(not filecmp.cmp(found[0], other, shallow=False) for other in found[1:]):
            return ''
        cache[key] = check_in_media(found[0], os.path.basename(recorded_path)) or ''
    except OSError as error:
        logfunc(f'Samsung Media Provider - could not attach a file: {error}')
    return cache[key]


def _with_preview(context, out, cache):
    '''Insert the media reference before the row's Path, Mime Type and Source DB Path.'''
    return out[:-3] + (_media_preview(context, out[-3], out[-1], cache),) + out[-3:]


def _coord_pair(latitude, longitude):
    '''Blank the unset coordinate pair (NULL, or 0/0).'''
    if latitude is None or longitude is None:
        return '', ''
    if latitude == 0 and longitude == 0:
        return '', ''
    return latitude, longitude


@artifact_processor
def samsungMediaFiles(context):
    data_list = []
    source_paths = []

    for file_found in _media_dbs(context):
        source_paths.append(file_found)
        source_db = context.get_relative_path(file_found)
        db_records = get_sqlite_db_records(file_found, '''
            SELECT datetaken, date_added, date_modified, _display_name, _data, mime_type,
                   _size, latitude, longitude, addr, bucket_display_name,
                   owner_package_name, captured_url, captured_app, is_favorite, is_hide,
                   is_trashed, deleted
            FROM files
            ORDER BY datetaken DESC
        ''')

        for row in db_records:
            latitude, longitude = _coord_pair(row[7], row[8])
            data_list.append((
                _ts(row[0]),
                _ts(row[1]),
                _ts(row[2]),
                row[3],
                row[4],
                row[5],
                row[6],
                latitude,
                longitude,
                row[9],
                row[10],
                row[11],
                row[12],
                row[13],
                row[14],
                row[15],
                row[16],
                row[17],
                source_db,
            ))

    data_headers = (
        ('Date Taken', 'datetime'),
        ('Date Added', 'datetime'),
        ('Date Modified', 'datetime'),
        'Display Name',
        'Path',
        'MIME Type',
        'Size',
        'Latitude',
        'Longitude',
        'Address',
        'Bucket',
        'Owner Package',
        'Captured URL',
        'Captured App',
        'Is Favorite',
        'Is Hide',
        'Is Trashed',
        'Deleted',
        'Source DB Path',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def samsungMediaLocations(context):
    data_list = []
    source_paths = []

    for file_found in _media_dbs(context):
        source_paths.append(file_found)
        source_db = context.get_relative_path(file_found)
        db_records = get_sqlite_db_records(file_found, '''
            SELECT latitude, longitude, address_text, country_name, country_code,
                   admin_area, sub_admin_area, locality, sub_locality, street_name,
                   street_number, postal_code
            FROM location
            ORDER BY _id
        ''')

        for row in db_records:
            latitude, longitude = _coord_pair(row[0], row[1])
            data_list.append((latitude, longitude) + tuple(row[2:]) + (source_db,))

    data_headers = (
        'Latitude',
        'Longitude',
        'Address Text',
        'Country',
        'Country Code',
        'Admin Area',
        'Sub Admin Area',
        'Locality',
        'Sub Locality',
        'Street Name',
        'Street Number',
        'Postal Code',
        'Source DB Path',
    )
    return data_headers, data_list, '\n'.join(source_paths)


# The stored OCR value separates its pieces with 0x1F.
_OCR_SEPARATOR = '\x1f'


def _table_columns(file_found, table):
    '''The column names of a table, or an empty set when they cannot be read.'''
    db = open_sqlite_db_readonly(file_found)
    if db is None:
        return set()
    try:
        return {row[1] for row in db.execute(f'PRAGMA table_info("{table}")')}
    finally:
        db.close()


def _scene_rows(file_found, scene_columns, where_column):
    '''Scene rows with a non-empty where_column, joined to files on files._id.

    A scene column the database lacks is selected as NULL, so one query fits every
    schema that has the column being filtered on.'''
    if not does_table_exist_in_db(file_found, 'scene'):
        return []
    present = _table_columns(file_found, 'scene')
    if where_column not in present or 'sec_media_id' not in present:
        return []
    selected = ', '.join(f'S.{name}' if name in present else 'NULL' for name in scene_columns)
    return get_sqlite_db_records(file_found, f'''
        SELECT F.datetaken, F.date_added, {selected}, S.sec_media_id,
               F._display_name, F._data, F.mime_type
        FROM scene S
        LEFT JOIN files F ON F._id = S.sec_media_id
        WHERE S.{where_column} IS NOT NULL AND S.{where_column} != ''
        ORDER BY F.datetaken DESC, S.sec_media_id
    ''')


@artifact_processor
def samsungMediaSceneOcrText(context):
    data_list = []
    source_paths = []
    previews = {}

    for file_found in _media_dbs(context):
        source_paths.append(file_found)
        source_db = context.get_relative_path(file_found)
        for row in _scene_rows(file_found, ('ocr_tags', 'scene_type'), 'ocr_tags'):
            text = str(row[2]).replace(_OCR_SEPARATOR, ' | ')
            data_list.append(_with_preview(
                context, (_ts(row[0]), _ts(row[1]), text) + tuple(row[3:]) + (source_db,), previews))

    data_headers = (
        ('Date Taken', 'datetime'),
        ('Date Added', 'datetime'),
        'Recognised Text',
        'Scene Type (as stored)',
        'Sec Media ID',
        'Display Name',
        ('Media', 'media'),
        'Path',
        'MIME Type',
        'Source DB Path',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def samsungMediaSceneLabels(context):
    data_list = []
    source_paths = []
    previews = {}
    scene_columns = ('scene_name', 'parent_name', 'is_subscene', 'scene_score', 'scene_type',
                     'scene_qr_barcode_info')

    for file_found in _media_dbs(context):
        source_paths.append(file_found)
        source_db = context.get_relative_path(file_found)
        for row in _scene_rows(file_found, scene_columns, 'scene_name'):
            data_list.append(_with_preview(
                context, (_ts(row[0]), _ts(row[1])) + tuple(row[2:]) + (source_db,), previews))

    data_headers = (
        ('Date Taken', 'datetime'),
        ('Date Added', 'datetime'),
        'Scene Name',
        'Parent Name',
        'Is Subscene (as stored)',
        'Scene Score (as stored)',
        'Scene Type (as stored)',
        'QR/Barcode Info (as stored)',
        'Sec Media ID',
        'Display Name',
        ('Media', 'media'),
        'Path',
        'MIME Type',
        'Source DB Path',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def samsungMediaSceneQrBarcode(context):
    data_list = []
    source_paths = []
    previews = {}
    scene_columns = ('scene_qr_barcode_info', 'scene_name', 'scene_type')

    for file_found in _media_dbs(context):
        source_paths.append(file_found)
        source_db = context.get_relative_path(file_found)
        for row in _scene_rows(file_found, scene_columns, 'scene_qr_barcode_info'):
            data_list.append(_with_preview(
                context, (_ts(row[0]), _ts(row[1])) + tuple(row[2:]) + (source_db,), previews))

    data_headers = (
        ('Date Taken', 'datetime'),
        ('Date Added', 'datetime'),
        'QR/Barcode Info (as stored)',
        'Scene Name',
        'Scene Type (as stored)',
        'Sec Media ID',
        'Display Name',
        ('Media', 'media'),
        'Path',
        'MIME Type',
        'Source DB Path',
    )
    return data_headers, data_list, '\n'.join(source_paths)


@artifact_processor
def samsungMediaUserTags(context):
    data_list = []
    source_paths = []
    previews = {}

    for file_found in _media_dbs(context):
        source_paths.append(file_found)
        source_db = context.get_relative_path(file_found)
        if not does_table_exist_in_db(file_found, 'usertag'):
            continue
        present = _table_columns(file_found, 'usertag')
        if 'sec_media_id' not in present or 'tag' not in present:
            continue
        time_expr = 'U.timestamp' if 'timestamp' in present else 'NULL'
        db_records = get_sqlite_db_records(file_found, f'''
            SELECT {time_expr}, U.tag, U.sec_media_id, F.datetaken, F.date_added,
                   F._display_name, F._data, F.mime_type
            FROM usertag U
            LEFT JOIN files F ON F._id = U.sec_media_id
            ORDER BY {time_expr}, U.sec_media_id
        ''')
        for row in db_records:
            data_list.append(_with_preview(
                context, (_ms_ts(row[0]), row[1], row[2], _ts(row[3]), _ts(row[4]))
                + tuple(row[5:]) + (source_db,), previews))

    data_headers = (
        ('Tag Timestamp', 'datetime'),
        'Tag',
        'Sec Media ID',
        ('Date Taken', 'datetime'),
        ('Date Added', 'datetime'),
        'Display Name',
        ('Media', 'media'),
        'Path',
        'MIME Type',
        'Source DB Path',
    )
    return data_headers, data_list, '\n'.join(source_paths)
