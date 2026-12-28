__artifacts_v2__ = {
    "youcam_perfect_images": {
        "name": "YouCam Perfect Images",
        "description": "Photos YouCam Perfect recorded, with the copy it cached where one is present",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-11",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Photos & Media",
        "sample_data": {
            "emu_a15_oss2_v3": "YouCam Perfect 6.21.1 | 7 rows",
        },
        "notes": "One row per row of the Image table in com.cyberlink.youperfect/databases/pht.sqlite. The "
                 "app writes more than one row for the same photo, so Media Store Id repeats and Record Id "
                 "is the row's own identifier.\nMedia Store Id is the FileID column. It is read here as the "
                 "_id of the platform media database; that reading rests on the measurements below, not on "
                 "the app's code. Stored Path, Media Store Size and Media Store Modified are read from the "
                 "platform media database of the same Android user, joined on that id. Three package "
                 "folders are read for that database, com.google.android.providers.media.module, "
                 "com.android.providers.media.module and com.android.providers.media. Only the first "
                 "exists on emu_a15_oss2_v3. The join was measured: all five ids held on emu_a15_oss2_v3 "
                 "matched a row in it, and the three rows carrying dimensions all name one file, whose "
                 "dimensions matched the ones the media database records for it. The ids in that database "
                 "run nearly unbroken (180 rows across a range of 190), so a match alone shows little. An "
                 "extraction without that database, or an id with no row in it, leaves those three columns "
                 "blank.\nA row whose CaptureTime, File Type, Width and Height are empty is not evidence "
                 "the photo was opened. On the tested device the app wrote such a row for each photo its "
                 "picker listed. Measured on the device emu_a15_oss2_v3 came from, after it was captured, "
                 "by opening one album of eight photos and selecting none of them: the table went from the "
                 "7 rows emu_a15_oss2_v3 holds to 15, and the eight new rows were exactly the eight photos "
                 "in that album. On emu_a15_oss2_v3 the rows with no metadata hold 0 in CaptureTime and -1 "
                 "in FileWidth, FileHeight and HistorySettingsID. Any CaptureTime of 0 or less and any "
                 "negative width, height or settings id is reported as blank.\nCaptureTime is the "
                 "CaptureTime column, read as Unix seconds and reported as UTC. The unit is taken from its "
                 "equality with the media database's date_modified, described next. On the two files "
                 "tested it equalled the modification time the media database records for the file: every "
                 "row of emu_a15_oss2_v3 that carries a value names one file and reads what the media "
                 "database records as its modification time, and a screenshot opened on the device after "
                 "emu_a15_oss2_v3 was captured gave rows reading its recorded modification time. Neither "
                 "file was shown to carry a capture time of its own, so what the column holds for a photo "
                 "that does was not established. On emu_a15_oss2_v3 one row carries these values with no "
                 "cached copy and no edit step, and two later rows for the same file carry them with both. "
                 "Which action fills them in was not established.\nCached Copy renders the file in the "
                 "app's cache/imagecache folder whose name matches the ImageCache entry for this row at "
                 "the highest Level, which on emu_a15_oss2_v3 is the full size copy rather than the small "
                 "one; where that file is not in the extraction, or its name carries no image extension, "
                 "the next Level down is tried. Cached Copy Modified is the modification time the tool "
                 "reads from the input for the rendered file, as UTC to the whole second, and is blank "
                 "when the input records no UTC time for it. For a folder or single-file input it is the "
                 "time the operating system reports for the file on the examiner's machine, which whatever "
                 "copied the file there may have set. Cached Copies counts the ImageCache entries for the "
                 "row, whether or not the file is present or rendered. The app wrote two per image on the "
                 "tested device, a full size and a small one, when the editor loaded the photo, and "
                 "leaving the editor without saving deleted them. Measured on the device after "
                 "emu_a15_oss2_v3 was captured, by opening one photo, which took ImageCache from the 4 "
                 "rows emu_a15_oss2_v3 holds to 6, then pressing back without saving, which took it to 4 "
                 "again while the Image row stayed. So a cached copy present is not evidence an edit was "
                 "saved, and a cached copy absent is not evidence a photo was never opened.\nEdit Steps "
                 "counts this row's entries in ImageDevelopHistoryStep. Those entries survived leaving the "
                 "editor unsaved in the same test. On emu_a15_oss2_v3 all three entries carried an empty "
                 "step name and the same settings text with empty parameters, so no edit operation is "
                 "named and the count is not a count of edits made. One of the three entries carries an "
                 "image id of -1, which matches no row, so it is counted against nothing and is not "
                 "reported.\nHistory Settings Id is the HistorySettingsID column. A negative value is "
                 "reported as blank and any other value as stored. What it refers to was not "
                 "established.\nRating, Orientation, PresetCommand, Temperature, RawSDKMode, ShareTo, "
                 "ThumbOrientation, OriginalColorSpace and SourceOrientation are not reported: each read a "
                 "single value across the three rows of emu_a15_oss2_v3 that carry any metadata, so "
                 "nothing distinguishes them. RefreshModifiedTime is not reported either, because it "
                 "equalled CaptureTime on every row of emu_a15_oss2_v3.\nOn emu_a15_oss2_v3 the store's "
                 "Media, Message, Friend, CLGroup, GroupAlbum, Sticker and StickerPack tables held no "
                 "rows. They are not parsed, and other images were not checked. The app's other databases "
                 "are not parsed: on emu_a15_oss2_v3 pfcommon.sqlite CACHE and interstitial_db.db src held "
                 "promotion and pricing catalogue entries, countly.sqlite held queued analytics records, "
                 "more.sqlite held template, frame, sticker and filter catalogue tables and their "
                 "localised titles, and exoplayer_internal.db held an index of cached advertisement media. "
                 "chat.db, com.google.android.datatransport.events and google_app_measurement_local.db "
                 "held no message or event rows on emu_a15_oss2_v3 and are not parsed.",
        "paths": ('*/com.cyberlink.youperfect/databases/pht.sqlite*',
                  '*/com.cyberlink.youperfect/cache/imagecache/*',
                  '*/com.google.android.providers.media.module/databases/external.db*',
                  '*/com.android.providers.media.module/databases/external.db*',
                  '*/com.android.providers.media/databases/external.db*'),
        "output_types": "standard",
        "artifact_icon": "image",
    },
    "youcam_perfect_saved_photos": {
        "name": "YouCam Perfect Saved Photos",
        "description": "Files in the DCIM/YouCam Perfect folder. One save of YouCam Perfect "
                       "6.21.1 on a test emulator wrote its output there.",
        "author": "@AlexisBrignoni, Claude, Codex",
        "creation_date": "2026-09-11",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Photos & Media",
        "sample_data": {
            "emu_a15_oss2_v3": "YouCam Perfect 6.21.1 | 0 rows",
        },
        "notes": "One row per matched file under any folder named DCIM/YouCam Perfect in the input, at any "
                 "depth. A file the extraction holds under two paths is reported once per path.\nThe app's "
                 "PhotoExport2 table did not record the one save tested. It stayed at zero rows through a "
                 "save that really did write a file, so this folder is where that save shows. Measured on "
                 "the device after emu_a15_oss2_v3 was captured, by opening a photo in the editor and "
                 "pressing Save: a 41,394 byte JPEG appeared in DCIM/YouCam Perfect while PhotoExport2 "
                 "stayed empty. emu_a15_oss2_v3 was captured before that save, holds no such folder, and "
                 "so reports no rows here.\nOn the one save tested the file name was a local wall clock "
                 "with no time zone, written as year, month, day, hour, minute, second and milliseconds "
                 "separated by hyphens. On that save the device was set to America/New_York, and the "
                 "digits in the name matched the file's own modification time in that zone. File Name is "
                 "the name of the staged copy, which is the evidence name unless the tool had to change it "
                 "to write the file (a character the examiner's file system refuses, or two names "
                 "differing only by case). Name Wall Clock is the same digits with the separators "
                 "rewritten, and no instant is asserted from it, because the zone a name was written in is "
                 "not recorded in the name.\nThe folder name and the file name shape both rest on a single "
                 "observation, one save on one app version, so a different version or a different device "
                 "may write elsewhere or name differently. A row is evidence a file is present under the "
                 "name and folder the app writes, not that the app produced this particular file.\nSaved "
                 "renders the file when its name carries an image extension the report can display, and is "
                 "blank otherwise, so a file of another kind saved into this folder is still reported by "
                 "name and size with nothing rendered. File Modified is the modification time the tool "
                 "reads from the input for the file as a UTC time, to the whole second, such as from a tar "
                 "header or a zip entry's NTFS or extended timestamp field. When the tool reads no UTC "
                 "time, File Modified is blank and Modified (no zone, as stored) shows the date and time "
                 "the input holds, with no zone conversion. That is the case for a FAT directory entry, an "
                 "exFAT directory entry (its stored UTC offset is not applied or shown here) and a zip "
                 "entry with only its DOS date and time. Both columns are blank when the input holds "
                 "neither, and a recorded time of 0 is treated as no time. For a folder or single-file "
                 "input File Modified is the time the operating system reports for that file on the "
                 "examiner's machine, including any conversion it applied, and whatever copied the file "
                 "there may have set it. The staged copy's own time is not reported.",
        "paths": ('*/DCIM/YouCam Perfect/*',),
        "output_types": "standard",
        "artifact_icon": "device-floppy",
    },
    "youcam_perfect_app_state": {
        "name": "YouCam Perfect App State",
        "description": "Four values from YouCam Perfect's settings file: first launch time, installation id, previous country code and last photo picker check time",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-11",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "Photos & Media",
        "sample_data": {
            "emu_a15_oss2_v3": "YouCam Perfect 6.21.1 | 1 rows",
        },
        "notes": "One row per settings file, "
                 "com.cyberlink.youperfect/shared_prefs/YOUPERFECT_ANDROID_SETTING.xml, that "
                 "holds at least one of the four keys below. Copies of the same file under "
                 "duplicate storage paths are read once. A copy holding none of them, and a "
                 "copy that does not parse as XML, are skipped and produce no row.\n"
                 "First Launch is APP_FIRST_LAUNCH_TIME, Unix milliseconds reported as UTC, and "
                 "it was corroborated against the platform's own install record: the value read "
                 "19 seconds after the firstInstallTime that the package manager reports for the "
                 "app on the tested device.\nInstallation Id is the InstallationId key, an "
                 "identifier stored under that key; how it is generated was not established. It "
                 "is reported as stored. Whether it is tied to an account and what the app "
                 "sends it to were not established.\n"
                 "Previous Country Code is the KEY_PREVIOUS_COUNTRY_CODE key, reported as stored. How the app "
                 "arrives at that value was not established, so it is not evidence of where the "
                 "device was.\n"
                 "Last Photo Picker Check is the LAST_PHOTO_PICKER_CHECK_TIME key, read as "
                 "Unix milliseconds and reported as UTC. The unit is not sourced; on "
                 "emu_a15_oss2_v3 that reading falls about 19 minutes after First Launch. What it counts was not established beyond its name, so a reader "
                 "should not treat it as the last time a photo was chosen.\n"
                 "The file's other keys are not reported. On emu_a15_oss2_v3 they included app, OS "
                 "and firmware version upgrade histories, a Firebase registration id, several "
                 "other millisecond times, and feature, subscription and tutorial state.",
        "paths": ('*/com.cyberlink.youperfect/shared_prefs/YOUPERFECT_ANDROID_SETTING.xml',),
        "output_types": "standard",
        "artifact_icon": "settings",
    },
}

import os
import re
import xml.etree.ElementTree as ET

from datetime import datetime, timedelta, timezone
from scripts.ilapfuncs import artifact_processor, check_in_media, convert_unix_ts_to_utc, \
    get_sqlite_db_records, logfunc
from scripts.artifacts.storagePathViews import canonical_path, unique_files

PHT_DB = 'databases/pht.sqlite'
MEDIA_DB = 'databases/external.db'
SETTINGS = 'shared_prefs/YOUPERFECT_ANDROID_SETTING.xml'
CACHE_DIR = '/cache/imagecache/'
SAVED_DIR = '/DCIM/YouCam Perfect/'
# year-month-day-hour-minute-second-milliseconds, observed once on one save.
SAVED_NAME = re.compile(r'^(\d{4})-(\d{2})-(\d{2})-(\d{2})-(\d{2})-(\d{2})-(\d{3})\.', re.I)
IMAGE_TYPES = {'jpg': 'image/jpeg', 'jpeg': 'image/jpeg', 'png': 'image/png',
               'webp': 'image/webp', 'heic': 'image/heic', 'gif': 'image/gif',
               'bmp': 'image/bmp'}


def _files(context):
    """Matched files with the duplicate storage views of one file collapsed, directories out.

    An Android extraction carries the app's private directory under data/data, data/user/0
    and data_mirror, so reading the seeker's own list would open pht.sqlite three times and
    report every image three times. A pattern ending in * can also match a directory, which
    open() would raise on.
    """
    out = []
    for found in unique_files(context):
        if not os.path.isdir(found):
            out.append(found)
    return out


def _tenant(context, path):
    """The storage class and Android user of the container a file sits in, else ''.

    Used so a value read from one container is only ever joined to files from the same
    container, which keeps a second Android user's data out of the first user's rows.
    """
    key, _ = canonical_path(context.get_relative_path(path))
    parts = str(key).split('\x00')
    return parts[1] if len(parts) == 3 else ''


def _seconds(value):
    """Unix seconds to UTC. Blank for absent, unparsable and non-positive values."""
    if value in (None, ''):
        return ''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return convert_unix_ts_to_utc(value)
    except (OverflowError, OSError, ValueError):
        return ''


def _ms(value):
    """Unix milliseconds to UTC. Blank for absent, unparsable and non-positive values."""
    if value in (None, ''):
        return ''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return ''
    if value <= 0:
        return ''
    try:
        return convert_unix_ts_to_utc(value / 1000)
    except (OverflowError, OSError, ValueError):
        return ''


def _positive(value):
    """The store writes -1 where it holds no value. Report those as blank."""
    if value in (None, ''):
        return ''
    try:
        value = int(value)
    except (TypeError, ValueError):
        return value
    return value if value >= 0 else ''


def _render(path):
    """A media reference for an image file, or blank when the extension is not an image."""
    name = os.path.basename(str(path))
    extension = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
    if extension not in IMAGE_TYPES:
        return ''
    return check_in_media(path, name, force_type=IMAGE_TYPES[extension],
                          force_extension=extension) or ''


def _media_store(context, files):
    """(tenant, media id) -> platform media row, read from any staged external.db."""
    out = {}
    query = '''SELECT _id, _data, _size, date_modified, width, height
               FROM files WHERE _id IS NOT NULL'''
    for found in files:
        path = str(found).replace('\\', '/')
        if not path.endswith(MEDIA_DB):
            continue
        tenant = _tenant(context, found)
        for row in get_sqlite_db_records(found, query):
            out[(tenant, str(row[0]))] = row
    return out


def _cache_files(context, files):
    """(tenant, file name) -> staged path, for the copies the app cached in its own folder."""
    out = {}
    for found in files:
        path = str(found).replace('\\', '/')
        if CACHE_DIR in path:
            out[(_tenant(context, found), os.path.basename(path))] = found
    return out


def _cached_copies(db_path):
    """image id -> [(level, recorded path)] from the store's own cache table."""
    out = {}
    for image_id, level, data_path in get_sqlite_db_records(
            db_path, 'SELECT ImageID, Level, DataPath FROM ImageCache'):
        out.setdefault(image_id, []).append((level or 0, data_path or ''))
    for entries in out.values():
        entries.sort(key=lambda entry: entry[0], reverse=True)
    return out


def _edit_steps(db_path):
    """image id -> how many develop-history entries the store holds for it."""
    out = {}
    for (image_id,) in get_sqlite_db_records(
            db_path, 'SELECT ImageID FROM ImageDevelopHistoryStep'):
        out[image_id] = out.get(image_id, 0) + 1
    return out


def _utc(seconds):
    """Unix seconds as a UTC datetime in whole seconds, '' for none or a value datetime cannot hold."""
    if seconds is None:
        return ''
    try:
        return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds // 1)
    except (OverflowError, ValueError):
        return ''


def _usable(value):
    """Whether a recorded time is a nonzero, finite number."""
    return isinstance(value, (int, float)) and value != 0 and value == value and abs(value) != float('inf')


def _file_times(seeker, path):
    """(UTC seconds, reading with no zone) the input records for a staged file.

    The staged copy's own time is not used: for a FAT, exFAT or DOS-only zip reading it is
    that reading placed in the examiner's time zone.
    """
    infos = getattr(seeker, 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare)
                 if name in infos), None)
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if _usable(modified):
        return modified, ''
    # a reading with no zone comes before the older field, which is never read as its UTC time
    reading = getattr(times, 'modified_no_zone', None)
    if reading:
        return None, reading
    modified = getattr(info, 'modification_date', None)
    if _usable(modified):
        return modified, ''
    return None, ''


@artifact_processor
def youcam_perfect_images(context):
    files = _files(context)
    media_store = _media_store(context, files)
    cache_files = _cache_files(context, files)
    data_list = []
    sources = []
    query = '''SELECT _id, CaptureTime, FileID, FileType, FileWidth, FileHeight,
                      HistorySettingsID
               FROM Image ORDER BY _id'''
    for db_path in files:
        if not str(db_path).replace('\\', '/').endswith(PHT_DB):
            continue
        tenant = _tenant(context, db_path)
        cached = _cached_copies(db_path)
        steps = _edit_steps(db_path)
        records = get_sqlite_db_records(db_path, query)
        rows = 0
        for row_id, capture, media_id, file_type, width, height, history_id in records:
            media_key = (tenant, str(media_id) if media_id is not None else '')
            store_row = media_store.get(media_key)
            entries = cached.get(row_id, [])
            rendered = ''
            cached_modified = ''
            for _, data_path in entries:
                staged = cache_files.get(
                    (tenant, os.path.basename(str(data_path).replace('\\', '/'))))
                rendered = _render(staged) if staged else ''
                if rendered:
                    cached_modified = _utc(_file_times(context.get_seeker(), staged)[0])
                    break
            data_list.append((
                _seconds(capture),
                _seconds(store_row[3]) if store_row else '',
                cached_modified, rendered,
                media_id if media_id is not None else '',
                store_row[1] if store_row else '',
                store_row[2] if store_row else '',
                file_type or '', _positive(width), _positive(height),
                len(entries), steps.get(row_id, 0), row_id,
                _positive(history_id), context.get_relative_path(db_path)))
            rows += 1
        if rows and db_path not in sources:
            sources.append(db_path)

    data_headers = (
        ('CaptureTime', 'datetime'), ('Media Store Modified', 'datetime'),
        ('Cached Copy Modified', 'datetime'), ('Cached Copy', 'media'), 'Media Store Id',
        'Stored Path', 'Media Store Size', 'File Type', 'Width', 'Height', 'Cached Copies', 'Edit Steps', 'Record Id',
        'History Settings Id', 'Source File')
    return data_headers, data_list, '\n'.join(str(path) for path in sources)


@artifact_processor
def youcam_perfect_saved_photos(context):
    data_list = []
    sources = []
    for found in _files(context):
        path = str(found).replace('\\', '/')
        if SAVED_DIR not in path:
            continue
        name = os.path.basename(path)
        match = SAVED_NAME.match(name)
        stamp = ('{}-{}-{} {}:{}:{}.{}'.format(*match.groups()) if match else '')
        try:
            size = os.path.getsize(found)
        except OSError as error:
            logfunc(f'YouCam Perfect: could not read {name}: {error}')
            size = ''
        modified, no_zone = _file_times(context.get_seeker(), found)
        data_list.append((stamp, _utc(modified), no_zone,
                          _render(found), name, size,
                          context.get_relative_path(found)))
        sources.append(found)

    data_headers = (
        'Name Wall Clock (from file name, no zone)', ('File Modified', 'datetime'), 'Modified (no zone, as stored)',
        ('Saved', 'media'), 'File Name', 'Size (bytes)', 'Source File')
    return data_headers, data_list, '\n'.join(str(path) for path in sources)


@artifact_processor
def youcam_perfect_app_state(context):
    wanted = ('APP_FIRST_LAUNCH_TIME', 'InstallationId', 'KEY_PREVIOUS_COUNTRY_CODE',
              'LAST_PHOTO_PICKER_CHECK_TIME')
    data_list = []
    sources = []
    for found in _files(context):
        if not str(found).replace('\\', '/').endswith(SETTINGS):
            continue
        values = {}
        try:
            for element in ET.parse(found).getroot():
                name = element.get('name')
                if name in wanted:
                    values[name] = element.get('value', element.text or '')
        except (ET.ParseError, OSError) as error:
            logfunc(f'YouCam Perfect: could not read the settings file: {error}')
            continue
        if not values:
            continue
        data_list.append((
            _ms(values.get('APP_FIRST_LAUNCH_TIME')),
            _ms(values.get('LAST_PHOTO_PICKER_CHECK_TIME')),
            values.get('InstallationId', ''),
            values.get('KEY_PREVIOUS_COUNTRY_CODE', ''),
            context.get_relative_path(found)))
        sources.append(found)

    data_headers = (
        ('First Launch', 'datetime'), ('Last Photo Picker Check', 'datetime'),
        'Installation Id', 'Previous Country Code (as stored)', 'Source File')
    return data_headers, data_list, '\n'.join(str(path) for path in sources)
