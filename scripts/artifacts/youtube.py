"""Parses YouTube (com.google.android.youtube): downloaded videos, cached search results, streamed
videos, cast devices and routes, and the signed-in account.

The offline database and identity.db are SQLite databases; the offline database keeps each video's
details in a protobuf column. Search results are entries of the app's own disk cache. The streaming
cache keeps one encrypted record per video, and the key is in the app's preferences. Cast devices and
routes are in two protobuf files and the preferences. Protobuf is read with the vendored
blackboxprotobuf and a fixed typedef, so a field is read the same way on every input.
"""

__artifacts_v2__ = {
    "get_youtube_downloads": {
        "name": "YouTube Downloads",
        "description": "Parses the videos saved for offline viewing in the YouTube offline database: video id, title, "
                       "channel, duration, the times stored for the video and the size and formats of its streams.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per video of videosV2 in offline.<identity id>.db, and one for a video id that only the "
                 "streams table holds (Video Record is no). A streams row that holds no video id gets a row of its "
                 "own and is never joined to another; none was on the tested device. Title, Channel, Duration and "
                 "Share Link are read from offline_video_data_proto with a fixed typedef: fields 4, 3.75056453.3, 5 "
                 "and 8. The field numbers are not documented; they are named from what they held on the tested "
                 "device, where field 1 equalled the row's id and 3.75056453.1 the channel_id column on all 12 rows. "
                 "Channel falls back to the channelsV13 record of the channel id. The time columns are the "
                 "database's own: Video Added is video_added_timestamp, Last Playback last_playback_timestamp and "
                 "Saved (as stored) saved_timestamp, epoch milliseconds, and Stream Status Time is the latest "
                 "stream_status_timestamp of the video's streams. On the tested device Stream Status Time was 1 "
                 "second to 7.8 hours after Video Added, and Saved (as stored) was up to 151 days after it, so Saved "
                 "(as stored) is not the time the download began. Metadata Time (as stored), Streams Time (as "
                 "stored) and Last Refresh (as stored) are metadata_timestamp, streams_timestamp and "
                 "last_refresh_timestamp, epoch milliseconds, reported as stored: what the app does at those times "
                 "is not documented. On the tested device Metadata Time (as stored) was 29 seconds to 151 days after "
                 "Video Added, Streams Time (as stored) was 29 seconds to 7.8 hours after Video Added and 2 seconds "
                 "to 7.8 hours after Stream Status Time, and Last Refresh (as stored) held one value on all 12 rows, "
                 "7 to 29 days after Saved (as stored). Last Playback was set on 3 of the 12 rows. Last Playback "
                 "Position (as stored) is last_playback_position_timestamp, whose unit is not documented; it was set "
                 "on 2 rows. Stream Formats are the itag numbers of the video's streams rows, Stream Bytes the sum "
                 "of their bytes_total, and Streams Complete is yes when bytes_transferred equals bytes_total on "
                 "each of them. Streams Complete held yes, Deleted (as stored) held 0, Video Record held yes, and "
                 "Identity ID and Android User each held one value on all 12 rows. Identity ID is the part of the "
                 "file name between offline. and .db, the id YouTube Account reports. A row shows that the app "
                 "stored the video for offline use and, where Last Playback is set, recorded a playback of it; it "
                 "does not show who watched it. Not reported from videosV2: refresh_token (a text of 226 characters, "
                 "not decoded), player_response_proto (a protobuf of 39 to 224 KB per video that is not decoded; web "
                 "addresses and a text as long as the video's description were seen in it), "
                 "player_response_tracking_params, and the columns that held one value on all 12 rows (media_status, "
                 "preferred_stream_quality, offline_audio_quality, stream_transfer_condition, "
                 "offline_source_ve_type, download_attempts and last_playback_position_updated_timestamp); "
                 "watch_next_proto, video_preview_proto and audio_track_id were empty. Not reported from "
                 "offline_video_data_proto, because they describe the video and not what was done with it: thumbnail "
                 "addresses (2), a long text that reads as the video's description (9), a short count (12), an age "
                 "text (19), sentences built from those (20, 21, 23), the length in seconds (16) and two numbers "
                 "whose meaning is not documented (6 and 7); field 6 read as epoch seconds was 1 day to 8 years "
                 "before Video Added. Not reported from streams: duration_millis (within a second of field 16), "
                 "audio_only, storage_id (one value), format_stream_proto (not decoded; a web address and a media "
                 "type were seen in it), and stream_status, the three transfer timestamps, storage_format, "
                 "encryption_key_type and expired_stream, which held 0 on all 24 rows. Not reported from "
                 "channelsV13: picture addresses and a short count. Also not reported: subtitles_v5 (14 rows naming "
                 "subtitle languages); video_listsV13 (2 rows of the app's own lists, size 0); playlist_video (12 "
                 "rows repeating the video ids with no playlist id, each with a time within a tenth of a second of "
                 "Video Added); and playlistsV13, ads, adbreaks, ad_videos, drm, hashes, subscriptionsV31, "
                 "video_list_videos and final_video_list_video_ids, which were empty. The downloaded media itself is "
                 "stored encrypted in shared storage (Android/data/com.google.android.youtube/files/offline) and is "
                 "not read. The test fixture is synthetic. The counts in these notes come from one private sample, "
                 "the contributor's own test device (Android 16, com.google.android.youtube version code "
                 "1561059358), where this artifact gave 12 rows; no sample data is recorded for it.",
        "paths": ('*/com.google.android.youtube/databases/offline*.db*',),
        "output_types": "standard",
        "artifact_icon": "download",
    },
    "get_youtube_searches": {
        "name": "YouTube Searches",
        "description": "Lists the search queries whose result pages are in the YouTube response cache "
                       "(cache/volleyCache), with a time stored in each response and the cache file's modified time.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per entry of cache/volleyCache whose key starts with SEARCH_RESULTS_. The key continues "
                 "with the query and ends in a decimal fraction (for example 0.4583927104); Query is the key without "
                 "the prefix and that trailing fraction, and Cache Key is the key as stored, so a query that itself "
                 "ends in such a number can be read from it. The entry layout is not documented and was read from "
                 "the entries: the bytes 01 01 25 20, the response length, the key, a second string, four 64 bit "
                 "numbers (0 on all 20 entries), a count of header pairs (0 on all 20), one byte, then the response, "
                 "a protobuf. An entry that does not fit this layout is left out with a line in the run log. "
                 "Response Time (as stored) is field 1.27.1.5 of the response read as epoch microseconds; its "
                 "meaning is not documented. On the tested device it was 6 seconds to 113 minutes before Cache File "
                 "Modified on all 20 rows, under a minute on 10 of them, and each query was also found as text "
                 "inside its response. Cache File Modified is the modified time the input records for the entry "
                 "file. The cache does not keep every response: on the tested device its journal file named 149 "
                 "entries and 53 removals while 20 search entries remained, for 15 distinct queries over 11 weeks, "
                 "so this is not a search history. The journal names entries by the number in the file name, not by "
                 "the key, and is not read. The response itself is not reported: it is the results page the service "
                 "sent, 1.4 to 2.9 MB per entry, and says what was offered for the query, not what was opened. Field "
                 "9.4 of the response holds a second time in epoch microseconds, 0.3 to 0.8 seconds before Response "
                 "Time (as stored) on all 20 rows, which is not reported. A row shows that the app stored results "
                 "for the query; it does not show who typed it or which result was opened. Android User held 0 on "
                 "all 20 rows. The test fixture is synthetic. The counts in these notes come from one private "
                 "sample, the contributor's own test device (Android 16, com.google.android.youtube version code "
                 "1561059358), where this artifact gave 20 rows; no sample data is recorded for it.",
        "paths": ('*/com.google.android.youtube/cache/volleyCache/*.0',),
        "output_types": "standard",
        "artifact_icon": "search",
    },
    "get_youtube_streamed_videos": {
        "name": "YouTube Streamed Videos",
        "description": "Decrypts the records of the YouTube streaming cache with the key in the app's preferences and "
                       "lists each cached video: video id, record time, formats, and how much media the record lists.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per record file of the streaming cache: files/accounts/<n>/media/cache/<name>, or "
                 "files/media/cache/<name> with no account folder. A record file is a protobuf holding a 16 byte "
                 "vector (field 1), the record encrypted with AES-CBC under that vector (field 3) and the CRC-32 of "
                 "the record before encryption (field 4). The key is downloads_encryption_key in "
                 "shared_prefs/youtube.xml, 16 bytes as base64. A record is reported only when its padding is valid "
                 "and the checksum matches; otherwise the row holds only the file time and folder names and Record "
                 "Decrypted is no. The file name is the video id encrypted with the same key and "
                 "media_cache_initialization_vector of the same preferences file; a name that gives a different id "
                 "than its record is noted in the run log, and none was on the tested device. This layout is not "
                 "documented. It was worked out on the tested device and is shown there by the checksum, which "
                 "matched on all 57 records, and by the cached media: of the pieces listed by the 56 records under "
                 "accounts/2, the 1,126 checked WebM pieces, decrypted with the same key, each began at the media "
                 "time the record lists for it. In the record, field 1 is the video id, field 2 a time in epoch "
                 "milliseconds and field 3 one entry per format: its itag (1) and its segments (5), each with a time "
                 "scale (2), start (3), length (4) and size in bytes (6). Record Time (as stored) is field 2; its "
                 "meaning is not documented, and it was within 1 second of Record File Modified, the modified time "
                 "the input records for the record file, on all 57 rows. Media Listed To (seconds) is the largest "
                 "start plus length among the segments, divided by the time scale: how far into the video the listed "
                 "media reaches, not how much was played. It is blank when no segment carries times, 4 rows on the "
                 "tested device. Segments and Bytes Listed cover every listed segment. Video Link (derived) is built "
                 "from the id; the cache stores no title. A row shows that the app fetched media of the video into "
                 "this cache. Whether the app also fills the cache without playing the video is not established, so "
                 "a row does not by itself show that the video was watched, or by whom. The app removes records over "
                 "time, so this is not a watch history: the tested device held 57, 56 under accounts/2 with times "
                 "inside five days (53 on one day) and one with no account folder from about five months earlier, "
                 "whose id is also in YouTube Downloads. Record Decrypted held yes and Android User held 0 on all 57 "
                 "rows. Not reported from the record, because they only locate the cached media: a text and a number "
                 "stored with each format (2 and 3), and each segment's byte offset (5), piece number (7) and field "
                 "8. The key and the records of one app data folder are only ever used together: a record whose "
                 "folder holds no preferences file or no key is reported as not decrypted, never tried with another "
                 "folder's key. The media pieces themselves (cache/accounts/<n>/media/cache/<name>/...) are not read "
                 "or exported. The test fixture is synthetic. The counts in these notes come from one private "
                 "sample, the contributor's own test device (Android 16, com.google.android.youtube version code "
                 "1561059358), where this artifact gave 57 rows; no sample data is recorded for it.",
        "paths": (
            '*/com.google.android.youtube/shared_prefs/youtube.xml',
            '*/com.google.android.youtube/files/accounts/*/media/cache/*',
            '*/com.google.android.youtube/files/media/cache/*',
        ),
        "output_types": "standard",
        "artifact_icon": "play-circle",
    },
    "get_youtube_cast_devices": {
        "name": "YouTube Cast Devices and Routes",
        "description": "Lists the playback routes and paired screens YouTube stores for casting: route id, screen name, "
                       "the stored times and the sessions recorded for a screen.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per route id found in three stores of one app data folder: "
                 "files/mdx/shared/mdx_profile.pb, files/mdx/shared/device_management.pb and the mdx.recovery values "
                 "of shared_prefs/youtube.xml. Found In names the stores that held the id. An entry stored without "
                 "an id gets a row of its own with an empty Route ID and is never joined to another; none was on the "
                 "tested device. The two files are protobuf with no published schema and are read with a fixed "
                 "typedef. From mdx_profile.pb (field 6): the route id, Route Count (as stored) and Route Last Time "
                 "(as stored), epoch milliseconds; what the count counts is not documented. From "
                 "device_management.pb (field 1): the id, Device Name (as stored) (2.2.2), Screen Name (2.2.4), "
                 "Device Time (as stored) (2.2.6) and Sessions (as stored), each a session id with the time stored "
                 "beside it (2.3). From the preferences: Session Started, First Connected and Last Connected "
                 "(mdx.recovery.started_time_ms, first_connected_time_ms and last_connected_time, epoch "
                 "milliseconds), Last Session ID (session_nonce), Disconnect Reason (as stored), a number whose "
                 "meaning is not documented, and Screen Name (screen_name) when the file gave none. On the tested "
                 "device one id was in all three stores: the Screen Name in the file equalled the one in the "
                 "preferences, Device Time (as stored) was within a second of Session Started, and the later of its "
                 "2 sessions had the Last Session ID and a time within a second of Last Connected. The other 2 rows "
                 "were ids made of ROUTE_ and eight hexadecimal digits, found only in mdx_profile.pb with no name; "
                 "what kind of route they are is not established. A row shows that the app stored the route or "
                 "screen. The session times are the app's own record of a connection to that screen and do not show "
                 "who started it or what was played. Android User held 0 on all 3 rows. Not reported: the other "
                 "fields of mdx_profile.pb (two times and two lists of numbers), three numbers of "
                 "device_management.pb whose meaning is not documented (2.2.5, and 2.3.2.1 and 2.3.2.2 beside each "
                 "session time), mdx_tvsignin.pb (76 bytes, not decoded), and the preferences "
                 "mdx.recovery.expiration_time, ssdp_id, session_type, session_source and session_index, "
                 "mdx.lr_notification_last_request_time_ms and on_device_mdx_successful_cast_time. The test fixture "
                 "is synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, com.google.android.youtube version code 1561059358), where this artifact gave "
                 "3 rows; no sample data is recorded for it.",
        "paths": (
            '*/com.google.android.youtube/files/mdx/shared/device_management.pb',
            '*/com.google.android.youtube/files/mdx/shared/mdx_profile.pb',
            '*/com.google.android.youtube/shared_prefs/youtube.xml',
        ),
        "output_types": "standard",
        "artifact_icon": "cast",
    },
    "get_youtube_account": {
        "name": "YouTube Account",
        "description": "Parses the account YouTube is signed in with from identity.db, the account file and the app's "
                       "preferences: account name, display name, identity id and a time stored with the account.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per identity of identity.db, with its profile row. Account is the identity's account "
                 "column. Display Name is read from profile_account_name_proto (field 1.1), or profile_display_name "
                 "when that is empty, and Photo URL from profile_account_photo_thumbnails_proto (field 1.1); the "
                 "field numbers are not documented. Current Identity is yes when the id equals user_identity_id in "
                 "shared_prefs/youtube.xml, and Signed Out (as stored) is user_signed_out of that file, reported on "
                 "that row only. Account File Time (as stored) is the time stored beside the same account name in "
                 "files/account/shared/account.pb (field 6.2, seconds); its meaning is not documented. Identity ID "
                 "is the id the offline database is named with (YouTube Downloads). Display Email and Page ID were "
                 "empty on the tested device's one row. The identity columns is_persona, is_unicorn, is_griffin and "
                 "is_teenacorn held 0 on that row and are not reported; their meaning is not documented. Also not "
                 "reported: profile_thumbnail_uri, profile_mobile_banner_thumbnails_proto and channel_role_text of "
                 "the profile table, which were empty; fields 1 and 3 of account.pb and the number stored beside the "
                 "account time (6.2.2); and the other values of shared_prefs/youtube.xml, 73 on the tested device, "
                 "which are settings, policies and identifiers (country, visitor_id and offline_quality among them) "
                 "apart from those YouTube Streamed Videos and YouTube Cast Devices and Routes read. A row shows an "
                 "account the app holds an identity for; it does not show who used the device. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, com.google.android.youtube version code 1561059358), where this artifact gave "
                 "1 row; no sample data is recorded for it.",
        "paths": (
            '*/com.google.android.youtube/databases/identity.db*',
            '*/com.google.android.youtube/files/account/shared/account.pb',
            '*/com.google.android.youtube/shared_prefs/youtube.xml',
        ),
        "output_types": "standard",
        "artifact_icon": "user",
    },
}

import base64
import binascii
import copy
import datetime
import os
import re
import struct
import xml.etree.ElementTree as ET
import zlib

from Crypto.Cipher import AES
from google.protobuf.message import DecodeError

from scripts.artifacts.storagePathViews import app_folders, store_user, unique_files
from scripts.ilapfuncs import (artifact_processor, decode_protobuf, does_table_exist_in_db,
                               get_sqlite_db_records, is_sqlite_sidecar, logfunc, null_absent_columns)

PACKAGE = 'com.google.android.youtube'
PREFS = 'youtube.xml'

_DECODE_ERRORS = (ValueError, KeyError, TypeError, IndexError, struct.error, DecodeError)
_BYTES = {'type': 'bytes'}
_INT = {'type': 'int'}
_FIXED32 = {'type': 'fixed32'}


def _message(fields):
    return {'type': 'message', 'message_typedef': fields}


# offline_video_data_proto. The field numbers are not documented; they are named from what they held.
_VIDEO = {
    '1': _BYTES,   # video id, equal to the row's id
    '3': _message({'75056453': _message({'1': _BYTES, '3': _BYTES})}),   # channel id, channel name
    '4': _BYTES,   # title
    '5': _BYTES,   # duration as text
    '8': _BYTES,   # share link
    '16': _INT,    # duration in seconds
}
_CHANNEL = {'75056453': _message({'1': _BYTES, '3': _BYTES})}
# A cached response: the time is read from 1.27.1.5; the large fields are kept as bytes and not walked.
_RESPONSE = {
    '1': _message({'6': _BYTES, '27': _message({'1': _message({'5': _INT})})}),
    '2': _INT, '4': _BYTES, '9': _BYTES, '13': _BYTES, '19': _INT, '777': _BYTES,
}
# A streaming cache record as stored, and the record inside its field 3 once decrypted.
_CACHE_FILE = {'1': _BYTES, '3': _BYTES, '4': _FIXED32}
_CACHE_RECORD = {
    '1': _BYTES,
    '2': _INT,
    '3': _message({'1': _INT, '2': _BYTES, '3': _INT,
                   '5': _message({'2': _INT, '3': _INT, '4': _INT, '5': _INT, '6': _INT, '7': _INT, '8': _INT})}),
}
_DEVICES = {'1': _message({
    '1': _BYTES,
    '2': _message({
        '1': _BYTES,
        '2': _message({'2': _BYTES, '4': _BYTES, '5': _INT, '6': _INT}),
        '3': _message({'1': _BYTES, '2': _message({'1': _INT, '2': _INT, '3': _INT})}),
    }),
})}
_ROUTES = {'1': _INT, '2': _INT, '3': _INT, '4': _INT, '5': _INT,
           '6': _message({'1': _BYTES, '2': _INT, '3': _INT})}
_ACCOUNT_FILE = {'1': _BYTES, '3': _INT, '6': _message({'1': _BYTES, '2': _message({'1': _INT, '2': _INT})})}
_NAME = {'1': _message({'1': _BYTES})}
_PHOTO = {'1': _message({'1': _BYTES, '2': _INT, '3': _INT})}


def _decode(blob, typedef, what):
    """The fields of a protobuf message read with ``typedef``, or {} when it does not decode.

    The typedef is copied for every call, because the decoder adds the types it guesses for unlisted
    fields to the typedef it is given, and a guess made on one message must not be applied to the next.
    """
    if not isinstance(blob, (bytes, bytearray)) or not blob:
        return {}
    try:
        values, _ = decode_protobuf(bytes(blob), copy.deepcopy(typedef))
    except _DECODE_ERRORS as error:
        logfunc(f'YouTube: could not decode {what}: {type(error).__name__} {error}')
        return {}
    return values if isinstance(values, dict) else {}


def _all(values, *path):
    """Every value at a field path; a repeated field gives one value per occurrence.

    The decoder names a field ``<number>-<n>`` when what it holds does not fit the typedef given for
    it, so those names are read as the field too.
    """
    current = [values]
    for key in path:
        following = []
        for item in current:
            if not isinstance(item, dict):
                continue
            for name, found in item.items():
                if name == key or (name.startswith(key + '-') and name[len(key) + 1:].isdecimal()):
                    following.extend(found if isinstance(found, list) else [found])
        current = following
    return current


def _one(values, *path):
    found = _all(values, *path)
    return found[0] if found else None


def _text(value):
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode('utf-8', 'replace')
    return value if isinstance(value, str) else ''


def _integer(value):
    """A stored whole number, or None for anything else (a boolean is not a number here)."""
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _utc(value, per_second=1000):
    """A UTC datetime from an epoch value (milliseconds unless ``per_second`` says otherwise), or ''."""
    if isinstance(value, str) and value.strip().lstrip('-').isdecimal():
        value = int(value)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        return ''
    try:
        return datetime.datetime.fromtimestamp(value / per_second, datetime.timezone.utc)
    except (OverflowError, OSError, ValueError):
        return ''


def _key(value):
    """An id as text for comparing and joining, or None when it is empty or missing."""
    if value is None or isinstance(value, bool):
        return None
    text = _text(value) if isinstance(value, (bytes, bytearray, str)) else str(value)
    return text or None


def _relative(context, path):
    return str(context.get_relative_path(path)).replace('\\', '/')


def _app_folder(context, path):
    """The app data folder a file is in, the same for every storage view of it."""
    return app_folders('/' + _relative(context, path).lstrip('/'), PACKAGE)[0]


def _files(context):
    """The found files with their duplicate storage views collapsed, in a fixed order."""
    return sorted(str(path) for path in unique_files(context))


def _named(context, name):
    return [path for path in _files(context) if os.path.basename(path) == name]


def _preferences(path):
    """{name: text value} of a shared preferences XML file, or None when it does not parse."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as error:
        logfunc(f'YouTube: could not read {os.path.basename(path)}: {error}')
        return None
    values = {}
    for element in root:
        name = element.get('name')
        if name is not None:
            values[name] = element.get('value') if element.get('value') is not None else (element.text or '')
    return values


def _preferences_by_folder(context):
    """{app data folder: (path, values)} for every youtube.xml found."""
    found = {}
    for path in _named(context, PREFS):
        values = _preferences(path)
        if values is not None:
            found[_app_folder(context, path)] = (path, values)
    return found


def _read(path):
    try:
        with open(path, 'rb') as handle:
            return handle.read()
    except OSError as error:
        logfunc(f'YouTube: could not read {os.path.basename(path)}: {error}')
        return None


def _usable(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0 and value != float('inf')


def _modified(context, path):
    """The modified time the input records for a staged file, as factory_reset.py reads it, or ''.

    The staged copy's own time is not used. A reading with no time zone is left out, because it
    cannot be placed in UTC.
    """
    infos = getattr(context.get_seeker(), 'file_infos', None) or {}
    windows = str(path).replace('/', '\\')
    bare = windows.removeprefix('\\\\?\\')
    info = next((infos[name] for name in (str(path), windows, bare, '\\\\?\\' + bare) if name in infos), None)
    times = getattr(info, 'times', None)
    modified = getattr(times, 'modified', None)
    if _usable(modified):
        return _utc(modified, 1)
    if getattr(times, 'modified_no_zone', None):
        return ''
    modified = getattr(info, 'modification_date', None)
    return _utc(modified, 1) if _usable(modified) else ''


def _records(db_path, query):
    """The rows of ``query``; a column this copy of the database lacks is read as NULL."""
    return get_sqlite_db_records(db_path, null_absent_columns(db_path, query))


_OFFLINE_DB = re.compile(r'^offline(?:\.(.+))?\.db$')


def _streams(db_path):
    """({video id: [stream row, ...]}, [stream row with no video id, ...]) of the streams table, in itag order.

    Rows that hold no video id are kept apart, one by one: nothing says they belong together.
    """
    by_video = {}
    unnamed = []
    if not does_table_exist_in_db(db_path, 'streams'):
        return by_video, unnamed
    for video, *row in _records(db_path, '''
            SELECT video_id, itag, bytes_total, bytes_transferred, stream_status_timestamp
            FROM streams ORDER BY video_id, itag'''):
        if _key(video) is None:
            unnamed.append(row)
        else:
            by_video.setdefault(_key(video), []).append(row)
    return by_video, unnamed


def _channel_names(db_path):
    names = {}
    if not does_table_exist_in_db(db_path, 'channelsV13'):
        return names
    for channel, blob in _records(db_path, 'SELECT id, offline_channel_data_proto FROM channelsV13'):
        if _key(channel) is not None:
            names[_key(channel)] = _text(_one(_decode(blob, _CHANNEL, 'a channel record'), '75056453', '3'))
    return names


def _stream_columns(rows):
    """(latest status time, itags, total bytes, complete) for the stream rows of one video.

    A stream row is (itag, bytes_total, bytes_transferred, stream_status_timestamp).
    """
    if not rows:
        return '', '', '', ''
    stamps = [stamp for stamp in (_integer(row[3]) for row in rows) if stamp]
    totals = [_integer(row[1]) for row in rows]
    done = [_integer(row[2]) for row in rows]
    complete = ''
    if all(total is not None for total in totals) and all(count is not None for count in done):
        complete = 'yes' if all(total > 0 and total == count for total, count in zip(totals, done)) else 'no'
    return (_utc(max(stamps)) if stamps else '',
            ', '.join(str(row[0]) for row in rows if row[0] is not None),
            sum(total for total in totals if total is not None) if any(total is not None for total in totals) else '',
            complete)


@artifact_processor
def get_youtube_downloads(context):
    data_list = []
    sources = []
    for path in _files(context):
        name = _OFFLINE_DB.match(os.path.basename(path))
        if name is None or is_sqlite_sidecar(path):
            continue
        sources.append(path)
        identity = name.group(1) or ''
        user = store_user(_relative(context, path))
        streams, unnamed = _streams(path)
        channels = _channel_names(path)
        seen = set()
        if does_table_exist_in_db(path, 'videosV2'):
            for (video, blob, channel_id, added, played, saved, metadata, streams_time, refreshed, position,
                 deleted) in _records(path, '''
                    SELECT id, offline_video_data_proto, channel_id, video_added_timestamp, last_playback_timestamp,
                           saved_timestamp, metadata_timestamp, streams_timestamp, last_refresh_timestamp,
                           last_playback_position_timestamp, deleted
                    FROM videosV2 ORDER BY video_added_timestamp, id'''):
                video = _key(video)
                if video is not None:
                    seen.add(video)
                values = _decode(blob, _VIDEO, 'a video record')
                channel_id = _key(channel_id) or _key(_one(values, '3', '75056453', '1'))
                channel = _text(_one(values, '3', '75056453', '3')) or channels.get(channel_id, '')
                status_time, *stream_columns = _stream_columns(streams.get(video, []))
                data_list.append((
                    _utc(added), _utc(played), _utc(saved), status_time, _utc(metadata), _utc(streams_time),
                    _utc(refreshed),
                    video or '', _text(_one(values, '4')), channel, channel_id or '', _text(_one(values, '5')),
                    _text(_one(values, '8')), *stream_columns,
                    _integer(position) or '', '' if deleted is None else deleted, 'yes', identity, user,
                ))
        else:
            logfunc(f'YouTube: no videosV2 table in {os.path.basename(path)}')
        alone = [(video, streams[video]) for video in sorted(streams) if video not in seen]
        for video, rows in alone + [('', [row]) for row in unnamed]:
            columns = _stream_columns(rows)
            data_list.append(('', '', '', columns[0], '', '', '', video, '', '', '', '', '', *columns[1:], '', '', 'no',
                              identity, user))

    data_headers = (
        ('Video Added', 'datetime'), ('Last Playback', 'datetime'), ('Saved (as stored)', 'datetime'),
        ('Stream Status Time', 'datetime'), ('Metadata Time (as stored)', 'datetime'),
        ('Streams Time (as stored)', 'datetime'), ('Last Refresh (as stored)', 'datetime'), 'Video ID', 'Title',
        'Channel', 'Channel ID', 'Duration', 'Share Link', 'Stream Formats (itag)', ('Stream Bytes', 'number'),
        'Streams Complete', 'Last Playback Position (as stored)', 'Deleted (as stored)', 'Video Record',
        'Identity ID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_ENTRY_MAGIC = b'\x01\x01\x25\x20'
_SEARCH_KEY = 'SEARCH_RESULTS_'
_KEY_SUFFIX = re.compile(r'0\.\d+(?:E-\d+)?$')


def _cache_entry(data):
    """(key, body) of an entry of the response cache, or None when it is not laid out as expected.

    The layout was read from the entries themselves: 4 bytes 01 01 25 20, the body length as a 32 bit
    little endian number, the key and a second string each as a 64 bit length and UTF-8 bytes, four 64
    bit numbers, a 32 bit count of header pairs (each two such strings), one byte, then the body.
    """
    def text(position):
        (length,) = struct.unpack_from('<q', data, position)
        end = position + 8 + length
        if length < 0 or end > len(data):
            raise ValueError('string runs past the end of the entry')
        return data[position + 8:end].decode('utf-8', 'replace'), end

    if data[:4] != _ENTRY_MAGIC:
        return None
    try:
        (length,) = struct.unpack_from('<I', data, 4)
        key, position = text(8)
        _, position = text(position)
        position += 32
        (pairs,) = struct.unpack_from('<i', data, position)
        position += 4
        if not 0 <= pairs <= 1000:
            return None
        for _ in range(pairs * 2):
            _, position = text(position)
    except (struct.error, ValueError):
        return None
    body = data[position + 1:]
    if len(body) != length:
        return None
    return key, body


@artifact_processor
def get_youtube_searches(context):
    data_list = []
    sources = []
    for path in _files(context):
        data = _read(path)
        if data is None:
            continue
        entry = _cache_entry(data)
        if entry is None:
            logfunc(f'YouTube: {os.path.basename(path)} is not a response cache entry in the layout '
                    'this artifact reads')
            continue
        key, body = entry
        if not key.startswith(_SEARCH_KEY):
            continue
        sources.append(path)
        stored = key[len(_SEARCH_KEY):]
        values = _decode(body, _RESPONSE, f'the response in {os.path.basename(path)}')
        data_list.append((
            _utc(_integer(_one(values, '1', '27', '1', '5')), 1000000), _modified(context, path),
            _KEY_SUFFIX.sub('', stored), key, os.path.basename(path), len(body),
            store_user(_relative(context, path)),
        ))
    data_list.sort(key=lambda row: (str(row[0]), row[4]))

    data_headers = (
        ('Response Time (as stored)', 'datetime'), ('Cache File Modified', 'datetime'), 'Query', 'Cache Key',
        'Cache File', ('Response Bytes', 'number'), 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_CACHE_PATH = re.compile(r'/com\.google\.android\.youtube/files/(?:accounts/([^/]+)/)?media/cache/([^/]+)$')


def _stored_bytes(text):
    """The bytes of a base64 preference value, or None when it is not base64."""
    try:
        return base64.b64decode(text.strip(), validate=True)
    except (binascii.Error, ValueError, AttributeError):
        return None


def _unpad(data):
    """``data`` without its PKCS#7 padding, or None when the padding is not valid."""
    if not data or len(data) % 16:
        return None
    count = data[-1]
    if not 1 <= count <= 16 or data[-count:] != bytes([count]) * count:
        return None
    return data[:-count]


def _cbc(key, vector, data):
    """AES-CBC decryption with the padding removed, or None when anything about it does not fit."""
    if not isinstance(vector, (bytes, bytearray)) or len(vector) != 16 or not data or len(data) % 16:
        return None
    try:
        return _unpad(AES.new(key, AES.MODE_CBC, bytes(vector)).decrypt(bytes(data)))
    except ValueError:
        return None


def _folder_id(key, vector, name):
    """The video id a cache folder name decrypts to, or ''."""
    try:
        raw = base64.urlsafe_b64decode(name + '=' * (-len(name) % 4))
    except (binascii.Error, ValueError):
        return ''
    plain = _cbc(key, vector, raw) if vector else None
    return plain.decode('utf-8', 'replace') if plain else ''


def _cache_record(key, raw):
    """The decrypted record of a streaming cache file, or None.

    The file is a protobuf: field 1 a 16 byte vector, field 3 the record encrypted with AES-CBC under
    that vector, field 4 the CRC-32 of the record before encryption, which is checked here.
    """
    outer = _decode(raw, _CACHE_FILE, 'a streaming cache file')
    plain = _cbc(key, _one(outer, '1'), _one(outer, '3'))
    if plain is None or zlib.crc32(plain) != _integer(_one(outer, '4')):
        return None
    return _decode(plain, _CACHE_RECORD, 'a streaming cache record')


def _media_columns(record):
    """(itags, segments, seconds the listed media reaches, bytes listed) of a decrypted record."""
    itags = []
    segments = 0
    reach = None
    size = 0
    for stream in _all(record, '3'):
        itag = _integer(_one(stream, '1'))
        if itag is not None and str(itag) not in itags:
            itags.append(str(itag))
        for segment in _all(stream, '5'):
            segments += 1
            size += _integer(_one(segment, '6')) or 0
            scale, start, length = (_integer(_one(segment, number)) for number in ('2', '3', '4'))
            if scale and scale > 0 and start is not None and length is not None:
                end = (start + length) / scale
                reach = end if reach is None else max(reach, end)
    return ', '.join(itags), segments, '' if reach is None else round(reach, 3), size


@artifact_processor
def get_youtube_streamed_videos(context):
    data_list = []
    sources = []
    preferences = _preferences_by_folder(context)
    for path in _files(context):
        place = _CACHE_PATH.search('/' + _relative(context, path).lstrip('/'))
        if place is None:
            continue
        sources.append(path)
        account, name = place.groups()
        user = store_user(_relative(context, path))
        prefs_path, values = preferences.get(_app_folder(context, path), (None, {}))
        if prefs_path and prefs_path not in sources:
            sources.append(prefs_path)
        key = _stored_bytes(values.get('downloads_encryption_key', ''))
        vector = _stored_bytes(values.get('media_cache_initialization_vector', ''))
        raw = _read(path)
        record = _cache_record(key, raw) if raw is not None and key is not None and len(key) in (16, 24, 32) else None
        if not record:
            logfunc(f'YouTube: the streaming cache record {name} was not decrypted')
            data_list.append(('', _modified(context, path), '', '', '', '', '', '', 'no', account or '', name, user))
            continue
        video = _text(_one(record, '1'))
        named = _folder_id(key, vector, name)
        if named and named != video:
            logfunc(f'YouTube: the streaming cache folder {name} names a different id than its record')
        itags, segments, reach, size = _media_columns(record)
        data_list.append((
            _utc(_integer(_one(record, '2'))), _modified(context, path), video,
            f'https://www.youtube.com/watch?v={video}' if re.fullmatch(r'[\w-]{11}', video) else '',
            itags, segments, reach, size, 'yes', account or '', name, user,
        ))
    data_list.sort(key=lambda row: (str(row[0]), row[10]))

    data_headers = (
        ('Record Time (as stored)', 'datetime'), ('Record File Modified', 'datetime'), 'Video ID',
        'Video Link (derived)', 'Formats (itag)', ('Segments', 'number'), ('Media Listed To (seconds)', 'number'),
        ('Bytes Listed', 'number'), 'Record Decrypted', 'Account Folder', 'Cache Folder', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_RECOVERY = ('mdx.recovery.started_time_ms', 'mdx.recovery.first_connected_time_ms',
             'mdx.recovery.last_connected_time', 'mdx.recovery.session_nonce', 'mdx.recovery.screen_name')


def _route(routes, unnamed, route_id):
    """The entry collecting what the stores hold for a route id.

    An entry stored without an id gets a row of its own: entries that lack an id are never joined.
    """
    if route_id is None:
        unnamed.append({'stores': []})
        return unnamed[-1]
    return routes.setdefault(route_id, {'stores': []})


def _sessions(device):
    """The sessions stored for a device, each as its id and its time in UTC."""
    listed = []
    for session in _all(device, '2', '3'):
        stamp = _utc(_integer(_one(session, '2', '3')))
        when = stamp.strftime('%Y-%m-%d %H:%M:%S') if stamp else ''
        listed.append(' '.join(part for part in (_text(_one(session, '1')), when) if part))
    return '; '.join(listed)


@artifact_processor
def get_youtube_cast_devices(context):
    folders = {}
    sources = []
    for path in _named(context, 'device_management.pb') + _named(context, 'mdx_profile.pb') + _named(context, PREFS):
        folders.setdefault(_app_folder(context, path), {})[os.path.basename(path)] = path

    data_list = []
    for folder in sorted(folders):
        found = folders[folder]
        routes = {}
        unnamed = []
        path = found.get('mdx_profile.pb')
        raw = _read(path) if path else None
        if raw is not None:
            for entry in _all(_decode(raw, _ROUTES, 'mdx_profile.pb'), '6'):
                item = _route(routes, unnamed, _key(_one(entry, '1')))
                item.update(count=_integer(_one(entry, '2')), last=_integer(_one(entry, '3')))
                item['stores'].append('mdx_profile.pb')
        path = found.get('device_management.pb')
        raw = _read(path) if path else None
        if raw is not None:
            for device in _all(_decode(raw, _DEVICES, 'device_management.pb'), '1'):
                item = _route(routes, unnamed, _key(_one(device, '1')) or _key(_one(device, '2', '1')))
                item.update(name=_text(_one(device, '2', '2', '2')), screen=_text(_one(device, '2', '2', '4')),
                            device_time=_integer(_one(device, '2', '2', '6')), sessions=_sessions(device))
                item['stores'].append('device_management.pb')
        path = found.get(PREFS)
        values = _preferences(path) if path else None
        route_id = _key((values or {}).get('mdx.recovery.route_id'))
        if route_id is not None or any((values or {}).get(name) for name in _RECOVERY):
            item = _route(routes, unnamed, route_id)
            item.update(prefs=values)
            item['stores'].append(PREFS)
            if not item.get('screen'):
                item['screen'] = values.get('mdx.recovery.screen_name', '')
        if not routes and not unnamed:
            continue
        sources.extend(found[name] for name in sorted(found))
        user = store_user(_relative(context, sorted(found.values())[0]))
        for route_id, item in [(name, routes[name]) for name in sorted(routes)] + [('', item) for item in unnamed]:
            values = item.get('prefs') or {}
            count = item.get('count')
            data_list.append((
                _utc(item.get('last')), _utc(values.get('mdx.recovery.started_time_ms')),
                _utc(values.get('mdx.recovery.first_connected_time_ms')),
                _utc(values.get('mdx.recovery.last_connected_time')), _utc(item.get('device_time')),
                route_id, item.get('screen', ''), item.get('name', ''), '' if count is None else count,
                item.get('sessions', ''), values.get('mdx.recovery.session_nonce', ''),
                values.get('mdx.recovery.disconnect_reason', ''), ', '.join(item['stores']), user,
            ))

    data_headers = (
        ('Route Last Time (as stored)', 'datetime'), ('Session Started', 'datetime'),
        ('First Connected', 'datetime'), ('Last Connected', 'datetime'), ('Device Time (as stored)', 'datetime'),
        'Route ID', 'Screen Name', 'Device Name (as stored)', ('Route Count (as stored)', 'number'),
        'Sessions (as stored)', 'Last Session ID', 'Disconnect Reason (as stored)', 'Found In', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


def _account_times(path):
    """{account name: time} from the account file, whose field 6 holds a name and seconds with nanoseconds."""
    times = {}
    raw = _read(path)
    if raw is None:
        return times
    for entry in _all(_decode(raw, _ACCOUNT_FILE, 'account.pb'), '6'):
        name = _key(_one(entry, '1'))
        if name is not None:
            times[name] = _utc(_integer(_one(entry, '2', '1')), 1)
    return times


@artifact_processor
def get_youtube_account(context):
    data_list = []
    sources = []
    account_files = {_app_folder(context, path): path for path in _named(context, 'account.pb')}
    preference_files = {_app_folder(context, path): path for path in _named(context, PREFS)}
    for path in _named(context, 'identity.db'):
        sources.append(path)
        if not does_table_exist_in_db(path, 'identity'):
            logfunc(f'YouTube: no identity table in {_relative(context, path)}')
            continue
        folder = _app_folder(context, path)
        times = {}
        if folder in account_files:
            sources.append(account_files[folder])
            times = _account_times(account_files[folder])
        values = {}
        if folder in preference_files:
            sources.append(preference_files[folder])
            values = _preferences(preference_files[folder]) or {}
        profiles = {}
        if does_table_exist_in_db(path, 'profile'):
            for profile_id, *profile in _records(path, '''
                    SELECT id, profile_display_name, profile_display_email, profile_account_name_proto,
                           profile_account_photo_thumbnails_proto FROM profile'''):
                if _key(profile_id) is not None:
                    profiles[_key(profile_id)] = profile
        user = store_user(_relative(context, path))
        for identity, account, page, datasync, delegation_type, delegation_context in _records(path, '''
                SELECT id, account, page_id, datasync_id, delegation_type, delegation_context
                FROM identity ORDER BY id'''):
            identity = _key(identity)
            profile = profiles.get(identity) if identity is not None else None
            display = email = photo = ''
            if profile is not None:
                display_name, display_email, name_proto, photo_proto = profile
                display = _text(_one(_decode(name_proto, _NAME, 'an account name'), '1', '1')) or (display_name or '')
                email = display_email or ''
                photo = _text(_one(_decode(photo_proto, _PHOTO, 'an account photo'), '1', '1'))
            current = identity is not None and identity == _key(values.get('user_identity_id'))
            data_list.append((
                times.get(_key(account), ''), account or '', display, email, identity or '', page or '',
                datasync or '', delegation_type or '', delegation_context or '', photo,
                'yes' if current else 'no', values.get('user_signed_out', '') if current else '', user,
            ))

    data_headers = (
        ('Account File Time (as stored)', 'datetime'), 'Account', 'Display Name', 'Display Email', 'Identity ID',
        'Page ID', 'Datasync ID', 'Delegation Type (as stored)', 'Delegation Context (as stored)', 'Photo URL',
        'Current Identity', 'Signed Out (as stored)', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)
