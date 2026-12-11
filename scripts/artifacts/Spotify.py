__artifacts_v2__ = {
    "spotify_account": {
        "name": "Spotify - Account",
        "description": "Account identifiers, the stored auth source value, the selected language "
                       "and the key_date_first_launch value, read from the app's main preferences "
                       "file.",
        "author": "@Gear-I, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-10-06",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "No email address or display name for the account was found on the extraction "
                 "this artifact was built on, which is not named here; each file under the app's "
                 "data directory there, including shared_prefs and the per-user settings folder, "
                 "was searched for both. Whether the other tested extractions were searched this "
                 "way is not recorded. Crashlytics User ID is an opaque identifier read from "
                 "'crashlytics_user_id', without proof of a canonical username; "
                 "'event-sender-event-owner' is reported beside it as Event "
                 "Owner ID, and how often the two were equal on the tested extractions was not "
                 "counted. Auth Source is the ADAPTIVE_AUTH_METADATA_AUTH_SOURCE value, reported "
                 "as stored. A preferences file holding neither identifier gives no row. Two of "
                 "the twelve tested extractions carry this preferences file with none of those "
                 "keys in it; those report no row rather than a row of blanks. 'App First Launch "
                 "Time' is the stored key_date_first_launch value, read as Unix milliseconds; it "
                 "is not an install timestamp from the OS or Play Store.",
        "paths": ('*/com.spotify.music/shared_prefs/spotify_preferences.xml',),
        "output_types": ["standard"],
        "artifact_icon": "user",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.spotify.music | 1 row",
            "cookbook_a11": "Android 11 | com.spotify.music | 1 row",
            "pixel3_a11": "Android 11 | com.spotify.music | 1 row",
            "pixel3_a12": "Android 12 | com.spotify.music | 1 row",
            "samsungs20_a13": "Android 13 | com.spotify.music | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.spotify.music | 1 row",
            "sharon_a13": "Android 13 | com.spotify.music | 0 rows, app installed and never signed in",
            "pixel7a_a14": "Android 14 | com.spotify.music | 1 row",
            "russell_a14": "Android 14 | com.spotify.music | 1 row",
            "sharon_a14": "Android 14 | com.spotify.music | 0 rows, app installed and never signed in",
            "anne_a15": "Android 15 | com.spotify.music | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.spotify.music | 1 row",
        },
    },
    "spotify_playlist_library": {
        "name": "Spotify - Playlist Library Activity",
        "description": "Entries of the per-account frecency.pb file, one row per stored snapshot, with the "
                       "time and the two counters each snapshot stores.",
        "author": "@Gear-I, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-11-26",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Source is frecency.pb, a per-account file; it is not a public format, so the "
                 "layout was worked out from the file on one tested image, which is not named "
                 "here, and not from documentation. Snapshot Time is field 4 of a snapshot, read "
                 "as Unix seconds in UTC. Playlist URI is field 1 of an entry as stored; the code "
                 "does not check that it is a playlist URI. A device with more than one Spotify "
                 "account signed in holds one of these files per account and every one of them is "
                 "read; 'Account Folder' is the name of the per-account directory a row's file "
                 "sits in, reported as stored. On that image the name is the account's canonical "
                 "username followed by '-user', so it lines up with the Crashlytics User ID column "
                 "of Spotify - Account. Each playlist can appear more than once, with a separate "
                 "row per stored snapshot; what causes a new snapshot to be written, and what the "
                 "earliest row's time marks, are not established. 'Counter A' and 'Counter B' are "
                 "reported as raw integers because their exact meaning (e.g. play count vs. skip "
                 "count vs. a weighted frecency score) could not be confirmed: on that image, one "
                 "playlist's Counter A went from 1 to 21 and Counter B from 1 to 4 across two "
                 "snapshots roughly six months apart. The large opaque integer stored alongside "
                 "each snapshot is not included: it did not decode to a timestamp or a count and "
                 "its meaning is not established. A playlist absent from this file is not evidence "
                 "that it was absent from the account. "
                 "When the extraction holds this file under more than one storage path (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes, every differing copy is read. Rows are compared on the reported columns. A row the copies share is reported once, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. On hickman_a13 this added 1 row (4 to 5).",
        "paths": ('*/com.spotify.music/files/settings/Users/*/frecency.pb',),
        "output_types": ["standard"],
        "artifact_icon": "playlist",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.spotify.music | 7 rows",
            "cookbook_a11": "Android 11 | com.spotify.music | 0 rows",
            "pixel3_a11": "Android 11 | com.spotify.music | 2 rows",
            "pixel3_a12": "Android 12 | com.spotify.music | 10 rows",
            "samsungs20_a13": "Android 13 | com.spotify.music | 2 rows",
            "russell_pixel6a_a13": "Android 13 | com.spotify.music | 13 rows",
            "sharon_a13": "Android 13 | com.spotify.music | 0 rows, app installed and never signed in",
            "pixel7a_a14": "Android 14 | com.spotify.music | 3 rows",
            "russell_a14": "Android 14 | com.spotify.music | 14 rows",
            "sharon_a14": "Android 14 | com.spotify.music | 0 rows, app installed and never signed in",
            "anne_a15": "Android 15 | com.spotify.music | 1 row",
            "kevin_pocox7_a15": "Android 15 | com.spotify.music | 21 rows",
        },
    },
    "spotify_playback_activity": {
        "name": "Spotify - Playback Activity",
        "description": "Playback-related events recovered from Spotify's local event-sender.db "
                       "log, with the event type, content URI, session id and the short decoded "
                       "string fields as stored.",
        "author": "@Gear-I, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-11-26",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Source is event-sender.db's Events table, a table of named events written by the "
                 "app; its purpose is not sourced here. Each row's 'fragments' column is a "
                 "protobuf blob decoded without a schema, so field numbers carry no names. An "
                 "event whose blob does not decode, or that holds no message field, gives no row. "
                 "This artifact reports only six event types and no other row of the table. Their "
                 "names are the app's own and their meanings are not documented: "
                 "PlaybackSegments, BoomboxPlaybackSession, CorePlaybackFinished, "
                 "Download, AudioFileSelection and TrackNotPlayed (the last seen only in an "
                 "Android Auto context on the image this was built on, which is not named here). "
                 "'Content URI' is populated only when a string field of the event message is a "
                 "whole spotify: URI of type track, playlist, album, artist, show or episode; "
                 "where a message holds more than one, the last one read is shown. 'Session ID' is "
                 "the first field of the message that is either a 16-byte value, shown as "
                 "hexadecimal, or a 32 to 44 character lowercase hexadecimal string, shown as "
                 "stored; rows sharing it can be grouped, but its meaning is not established. "
                 "'Notes' surfaces other short decoded string fields verbatim (e.g. 'offlined "
                 "file', 'android-auto', 'logout') without interpretation; some of what lands "
                 "there is an opaque identifier rather than readable status text, and those are "
                 "reported as stored. The short string an AudioFileSelection event carries for "
                 "where the audio came from took the values 'offlined file', 'cached file' and "
                 "'best matching bitrate' across the tested extractions, which are not named here; "
                 "the meaning of each of those values is not established. Purely numeric fields "
                 "(byte counts, bitrates, internal enum values) are not reported, since there is "
                 "no public schema to confirm what they mean. Where an extraction carries the "
                 "app's data directory more than once, the duplicate storage views of one file that "
                 "hold the same content are collapsed and each genuinely separate copy is read, so a second Android user's "
                 "events are reported alongside the first user's with no column separating them; "
                 "the source paths listed for the artifact name every database the rows came from. "
                 "When the extraction holds this database under more than one storage path (for example data/data, data/user/0 and data_mirror) and the copies differ in their bytes or in their -wal or -journal content, every differing copy is read. Rows are compared on the reported columns. A row the copies share is reported once, a row only one copy holds is reported as well, and a row that differs between copies appears once per version. On hickman_a13 this added 3 rows (0 to 3).",
        "paths": ('*/com.spotify.music/databases/event-sender.db*',),
        "output_types": ["standard"],
        "artifact_icon": "player-play",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.spotify.music | 3 rows",
            "cookbook_a11": "Android 11 | com.spotify.music | 0 rows",
            "pixel3_a11": "Android 11 | com.spotify.music | 0 rows",
            "pixel3_a12": "Android 12 | com.spotify.music | 3 rows",
            "samsungs20_a13": "Android 13 | com.spotify.music | 1 row",
            "russell_pixel6a_a13": "Android 13 | com.spotify.music | 3 rows",
            "sharon_a13": "Android 13 | com.spotify.music | 0 rows, app installed and never signed in",
            "pixel7a_a14": "Android 14 | com.spotify.music | 28 rows",
            "russell_a14": "Android 14 | com.spotify.music | 0 rows",
            "sharon_a14": "Android 14 | com.spotify.music | 0 rows, app installed and never signed in",
            "anne_a15": "Android 15 | com.spotify.music | 7 rows",
            "kevin_pocox7_a15": "Android 15 | com.spotify.music | 2 rows",
        },
    },
    "spotify_recently_played": {
        "name": "Spotify - Recently Played",
        "description": "Tracks recovered from Spotify's own cached response to its "
                       "'recently played' API call, each with the 'Played At' timestamp and the "
                       "playlist context carried in that response.",
        "author": "@Gear-I, Claude",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-08-25",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Source is the app's HTTP disk cache (cache/http-cache), specifically a cached "
                 "response from the recently-played/v3 endpoint; the response body is schema-less "
                 "protobuf, decoded the same way this project already decodes undocumented "
                 "protobuf elsewhere. 'Played At' is a millisecond timestamp embedded directly in "
                 "that response by Spotify's own server, not derived from any local file time. It "
                 "is a per-entry value rather than a property of the request: on one tested "
                 "extraction a single cached response carried 50 entries with 50 distinct times in "
                 "descending order, and on two others the same entries kept byte-identical times "
                 "across responses fetched weeks apart, five separate fetches on one of them. On "
                 "the Pixel 7a research image the one entry decodes to 12:54 local on 2024-07-27, "
                 "inside the 12:38 to 12:56 playback session that image's own creation log "
                 "documents. Worth knowing when reading a single-entry response: the response's "
                 "mc-etag header carries the newest entry's value, so where only one entry is "
                 "cached the two are necessarily the same number, which is not evidence that the "
                 "value is a collection-level stamp. This endpoint is requested with a limit of 50 "
                 "entries, but the cached response on the device this was first validated against "
                 "held only one - so this reflects the cached response to that request, not a full "
                 "play history. It should be read alongside Spotify - Playback Activity and "
                 "Spotify - Now Playing View, which report other local stores; neither is "
                 "established here as a record of playback.",
        "paths": ('*/com.spotify.music/cache/http-cache/*',),
        "output_types": ["standard"],
        "artifact_icon": "clock",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.spotify.music | 0 rows",
            "cookbook_a11": "Android 11 | com.spotify.music | 0 rows",
            "pixel3_a11": "Android 11 | com.spotify.music | 0 rows",
            "pixel3_a12": "Android 12 | com.spotify.music | 0 rows",
            "samsungs20_a13": "Android 13 | com.spotify.music | 6 rows",
            "russell_pixel6a_a13": "Android 13 | com.spotify.music | 15 rows",
            "sharon_a13": "Android 13 | com.spotify.music | 0 rows, app installed and never signed in",
            "pixel7a_a14": "Android 14 | com.spotify.music | 1 row",
            "russell_a14": "Android 14 | com.spotify.music | 10 rows",
            "sharon_a14": "Android 14 | com.spotify.music | 0 rows, app installed and never signed in",
            "anne_a15": "Android 15 | com.spotify.music | 2 rows",
            "kevin_pocox7_a15": "Android 15 | com.spotify.music | 50 rows",
        },
    },
    "spotify_now_playing_view": {
        "name": "Spotify - Cached Color-Lyrics Responses",
        "description": "Tracks recovered from cached responses to Spotify's lyrics API call, with "
                       "the first cached lyric line for each track and a flag for a cached "
                       "merchandise response for the same track id.",
        "author": "@Gear-I, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-10-09",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Source is the app's HTTP disk cache (cache/http-cache): the color-lyrics/v2 and "
                 "merch-npv-service/v1 endpoints; what the app requests them for is not "
                 "established here. The Spotify track ID is read directly from each cached "
                 "request's URL, not guessed at. A row is produced only for a cached color-lyrics "
                 "response. 'Merch Cache Pair Matched' reads Yes when a cached merch-npv-service "
                 "request/response pair exists for the same track id and is blank otherwise; a cached response "
                 "does not establish that merchandise was shown. 'First Lyric Line' is the first "
                 "text line found in the cached response body (also schema-less protobuf), shown "
                 "as stored. Whether it identifies the song is for the examiner to check; this "
                 "project does not maintain a track-ID-to-song-name lookup table, since one built "
                 "from a single device would not generalise to any other extraction. 'Response "
                 "Received Time' is the OkHttp-Received-Millis value stored in each cached entry's "
                 "metadata, read as Unix milliseconds. It is part of the cached data rather than a "
                 "filesystem time, so it does not change when the evidence is re-staged. It is not "
                 "a playback timestamp and does not establish that the track was on screen. Left "
                 "blank on any entry where that pseudo-header is absent, rather than falling back "
                 "to a filesystem time.",
        "paths": ('*/com.spotify.music/cache/http-cache/*',),
        "output_types": ["standard"],
        "artifact_icon": "microphone",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.spotify.music | 0 rows",
            "cookbook_a11": "Android 11 | com.spotify.music | 0 rows",
            "pixel3_a11": "Android 11 | com.spotify.music | 0 rows",
            "pixel3_a12": "Android 12 | com.spotify.music | 0 rows",
            "samsungs20_a13": "Android 13 | com.spotify.music | 2 rows",
            "russell_pixel6a_a13": "Android 13 | com.spotify.music | 0 rows",
            "sharon_a13": "Android 13 | com.spotify.music | 0 rows, app installed and never signed in",
            "pixel7a_a14": "Android 14 | com.spotify.music | 4 rows",
            "russell_a14": "Android 14 | com.spotify.music | 1 row",
            "sharon_a14": "Android 14 | com.spotify.music | 0 rows, app installed and never signed in",
            "anne_a15": "Android 15 | com.spotify.music | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.spotify.music | 2 rows",
        },
    },
    "spotify_artist_profile_views": {
        "name": "Spotify - Cached Artist Responses",
        "description": "Artists recovered from cached responses to Spotify's "
                       "artist-identity-view API call, with the artist's name and URI as the "
                       "response carries them.",
        "author": "@Gear-I, Claude, @AlexisBrignoni, Codex",
        "creation_date": "2026-08-16",
        "last_update_date": "2026-10-06",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Source is the app's HTTP disk cache (cache/http-cache), specifically cached "
                 "responses from the artist-identity-view/v2 endpoint; what the app requests it "
                 "for is not established here; the response is plain JSON and 'Artist Name' / "
                 "'Artist URI' are read directly from its own 'name' and 'artistUri' fields. "
                 "'Response Received Time' is the OkHttp-Received-Millis value stored in each "
                 "cached entry's metadata, read as Unix milliseconds. An entry whose response "
                 "holds neither a name nor an artistUri gives no row. The time is part of the "
                 "cached data rather than a filesystem time, so it does not change when the "
                 "evidence is re-staged. It does not establish that a page was opened, how long it "
                 "was viewed, or that any track by that artist was played. Left blank on any entry "
                 "where that pseudo-header is absent, rather than falling back to a filesystem "
                 "time.",
        "paths": ('*/com.spotify.music/cache/http-cache/*',),
        "output_types": ["standard"],
        "artifact_icon": "user-circle",
        "sample_data": {
            "galaxys10_a10": "Android 10 | com.spotify.music | 0 rows",
            "cookbook_a11": "Android 11 | com.spotify.music | 0 rows",
            "pixel3_a11": "Android 11 | com.spotify.music | 0 rows",
            "pixel3_a12": "Android 12 | com.spotify.music | 0 rows",
            "samsungs20_a13": "Android 13 | com.spotify.music | 0 rows",
            "russell_pixel6a_a13": "Android 13 | com.spotify.music | 0 rows",
            "sharon_a13": "Android 13 | com.spotify.music | 0 rows, app installed and never signed in",
            "pixel7a_a14": "Android 14 | com.spotify.music | 4 rows",
            "russell_a14": "Android 14 | com.spotify.music | 1 row",
            "sharon_a14": "Android 14 | com.spotify.music | 0 rows, app installed and never signed in",
            "anne_a15": "Android 15 | com.spotify.music | 0 rows",
            "kevin_pocox7_a15": "Android 15 | com.spotify.music | 0 rows",
        },
    },
    "spotify_search_history": {
        "name": "Spotify - Search History",
        "description": "Items Spotify saved to the history list of its search database (artists, "
                       "albums, tracks, playlists, profiles and other types), each with the time "
                       "the app last saved it.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-12-11",
        "last_update_date": "2026-12-11",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "Read from the history table of databases/main-search-database. In the app's "
                 "code, decompiled from the APK on kevin_pocox7_a15, the Search feature's "
                 "AddToHistory and AddToHistoryAndNavigate effects and an AddItemToRecents effect "
                 "write a row with INSERT OR REPLACE keyed on the item's URI, so an item has one "
                 "row and saving it again replaces that row and its time. A row is an item the app "
                 "saved, not text that was typed: the table holds no query text. Saved Time is the "
                 "timestamp column, which that code sets from the phone's clock "
                 "(System.currentTimeMillis) when it writes the row, read here as Unix "
                 "milliseconds. The same code deletes all but the newest rows before an insert so "
                 "the list holds at most 30 items, and has statements that delete one item by URI and "
                 "that delete every row, so items pushed out, removed or cleared are not in the "
                 "live table this artifact reads. Older app versions were not read, so these "
                 "behaviours are sourced only for the version on that image. Type is the app's own type name as "
                 "stored. Explicit and Verified are the explicit and is_verified columns as "
                 "stored. The older table layout (user_version 2, on russell_a14 and "
                 "russell_pixel6a_a13) has no artist_uris or is_verified column, so Artist URIs "
                 "and Verified are blank for those rows; Explicit held no value on any row of "
                 "either russell image. Android User held 0 on every row of the four images in "
                 "sample_data; the search pattern matched no copy under a second user on any of "
                 "them. Not reported: image_uri and video_image_uri (image addresses by column "
                 "name; video_image_uri held no value on any row), has_video, preview_id, mogef19 and "
                 "disabled, whose meanings were not sourced. Also considered: "
                 "DevicePickerSortingDatabase (DeviceLastConnection) was empty on the four images "
                 "in sample_data and is not reported; main-locations-database (recent_locations) "
                 "and messages.db are not reported.",
        "paths": ('*/com.spotify.music/databases/main-search-database*',),
        "output_types": ["standard"],
        "artifact_icon": "search",
        "sample_data": {
            "russell_pixel6a_a13": "Android 13 | com.spotify.music | 8 rows",
            "russell_a14": "Android 14 | com.spotify.music | 8 rows",
            "kevin_pocox7_a15": "Android 15 | com.spotify.music | 30 rows",
            "dragna_pixel9a_a16": "Android 16 | com.spotify.music | 0 rows, history table empty",
        },
    },
}

import gzip
import json
import re
import sqlite3
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from scripts.artifacts.storagePathViews import union_view_rows, unique_files, user_files
from scripts.blackboxprotobuf import decode_message
from scripts.ilapfuncs import (artifact_processor, get_sqlite_db_records, logfunc,
                               open_sqlite_db_readonly)

_URI_RE = re.compile(r'^spotify:(track|playlist|album|artist|show|episode):[A-Za-z0-9]+$')
_HEX_ID_RE = re.compile(r'^[0-9a-f]{32,44}$')
_INVALID_XML_CHARS = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')

_PLAYBACK_EVENT_NAMES = (
    "PlaybackSegments", "BoomboxPlaybackSession", "CorePlaybackFinished",
    "Download", "AudioFileSelection", "TrackNotPlayed",
)

_RECENTLY_PLAYED_RE = re.compile(r'/recently-played/v3/')
_LYRICS_TRACK_RE = re.compile(r'/color-lyrics/v2/track/([A-Za-z0-9]+)')
_MERCH_TRACK_RE = re.compile(r'/merch-npv-service/v1/merch/track/([A-Za-z0-9]+)')
_ARTIST_VIEW_RE = re.compile(r'/artist-identity-view/v2/profile/spotify:artist:')
_ACCOUNT_DIR_RE = re.compile(r'/files/settings/Users/([^/]+)/frecency\.pb$')
_OKHTTP_RECEIVED_MILLIS_RE = re.compile(
    r'^OkHttp-Received-Millis:\s*(\d+)\s*$', re.MULTILINE | re.IGNORECASE,
)


def _parse_xml(file_found):
    """Parse an Android shared_prefs XML file, recovering from stray control
    characters rather than failing outright; returns an empty element if it is
    unparseable even after that recovery.
    """
    try:
        return ET.parse(file_found).getroot()
    except ET.ParseError:
        try:
            with open(file_found, encoding='utf-8', errors='replace') as f:
                cleaned = _INVALID_XML_CHARS.sub('', f.read())
            return ET.fromstring(cleaned)
        except ET.ParseError as ex:
            logfunc(f'Spotify: could not parse {file_found}: {ex}')
            return ET.Element('empty')


def _xml_value(root, name):
    node = root.find(f".//*[@name='{name}']")
    if node is None:
        return None
    return node.get('value', node.text)


def _epoch_ms_to_utc(value):
    try:
        return datetime.fromtimestamp(int(value) / 1000, tz=timezone.utc)
    except (TypeError, ValueError, OverflowError):
        return None


def _epoch_s_to_utc(value):
    try:
        return datetime.fromtimestamp(int(value), tz=timezone.utc)
    except (TypeError, ValueError, OverflowError):
        return None


def _decode_bytes(value):
    """blackboxprotobuf returns strings as raw bytes; decode to text when the
    result is clean UTF-8 and printable, otherwise leave it out rather than
    show binary/garbled output.
    """
    if not isinstance(value, bytes):
        return value
    try:
        text = value.decode('utf-8')
    except UnicodeDecodeError:
        return None
    return text if text.isprintable() else None


def _as_list(node):
    if isinstance(node, list):
        return node
    if node is None:
        return []
    return [node]


def _find_named_field(values, name):
    """event-sender.db's decoded fragments store each top-level field as
    {'1': <field name bytes>, '2' or '2-1': <field value>} inside a list under
    key '1'. Walk that list for the entry whose name matches.
    """
    for item in _as_list(values.get('1')):
        if isinstance(item, dict) and item.get('1') == name.encode():
            return item
    return None


def _event_context_time(values):
    item = _find_named_field(values, 'context_time')
    if not item:
        return None
    inner = item.get('2-1')
    if not isinstance(inner, dict):
        return None
    return _epoch_ms_to_utc(inner.get('1'))


def _event_message(values):
    item = _find_named_field(values, 'message')
    if not item:
        return None
    message = item.get('2')
    return message if isinstance(message, dict) else None


def _summarize_message(message):
    """Pull only the evidence directly confirmed against this device's real
    data out of a decoded event message: a Spotify content URI, the
    session-correlation hash, and any other short human-readable status
    strings. Everything else in these messages is an unlabelled numeric
    telemetry value with no public schema, so it is left out.
    """
    uri = ''
    session_id = ''
    notes = []
    for value in message.values():
        if isinstance(value, bytes) and len(value) == 16 and not session_id:
            # Spotify's client encodes the same session-correlation ID as a
            # raw 16-byte value in some event types (e.g. PlaybackSegments,
            # BoomboxPlaybackSession) and as its hex-string form in others
            # (e.g. CorePlaybackFinished); normalising both to hex text is
            # what lets rows from different event types that share one
            # playback session be tied together below.
            session_id = value.hex()
            continue
        text = _decode_bytes(value)
        if not isinstance(text, str) or not text:
            continue
        if _URI_RE.match(text):
            uri = text
        elif _HEX_ID_RE.match(text) and not session_id:
            session_id = text
        elif text.isprintable() and len(text) < 40:
            notes.append(text)
    return uri, session_id, ', '.join(dict.fromkeys(notes))


def _find_all(files_found, suffix):
    """Every matched file whose name ends with `suffix`, not just the first.

    One extraction can hold genuinely separate copies of an app's data: a second
    Android user under data/user/<n>, and, for the per-account settings folder,
    one file per Spotify account signed in on the device. Duplicate spellings of
    a single file are collapsed by unique_files() before this is called, so what
    is left here is separate evidence and every one of them is read. Where an
    artifact asks unique_files() to keep differing copies, a copy of one file
    under another spelling that reads differently is here too, and its rows go
    through union_view_rows() so the rows the copies share are reported once.
    """
    return [str(f) for f in files_found if str(f).endswith(suffix)]


def _account_folder(context, path):
    """The per-account directory name a settings file sits in, as stored.

    Read from the evidence-relative path so the report's own extraction folder
    cannot be mistaken for part of the evidence path. Returns '' when the file is
    not under a Users/<account>/ directory.
    """
    relative = str(context.get_relative_path(str(path))).replace('\\', '/')
    match = _ACCOUNT_DIR_RE.search(relative)
    return match.group(1) if match else ''


def _http_cache_pairs(files_found):
    """Android's OkHttp-style disk cache stores each cached exchange as two
    files sharing a base name: '<hash>.0' (the request line, status line and
    headers, as plain text) and '<hash>.1' (the response body, usually
    gzip-compressed). Group them so each pair can be read together.
    """
    pairs = {}
    for file_found in files_found:
        file_found = str(file_found)
        if file_found.endswith('.0'):
            pairs.setdefault(file_found[:-2], {})['request'] = file_found
        elif file_found.endswith('.1'):
            pairs.setdefault(file_found[:-2], {})['response'] = file_found
    return pairs


def _read_text(path):
    try:
        with open(path, 'rb') as f:
            return f.read().decode('utf-8', 'replace')
    except OSError as ex:
        logfunc(f"Spotify: could not read {path}: {ex}")
        return ''


def _gunzip_file(path):
    try:
        with open(path, 'rb') as f:
            raw = f.read()
    except OSError as ex:
        logfunc(f"Spotify: could not read {path}: {ex}")
        return b''
    try:
        return gzip.decompress(raw)
    except OSError:
        return raw


def _okhttp_received_time(request_path):
    """OkHttp's disk cache writes each cached exchange's '<hash>.0' metadata
    file with two pseudo-headers of its own, alongside the real HTTP headers:
    OkHttp-Sent-Millis and OkHttp-Received-Millis, epoch-millisecond times the
    client itself recorded for when it sent the request and received the
    response. Unlike the response file's filesystem modification time, these
    are baked into the cached entry's own text and do not change when the
    evidence is re-staged or copied, which is what makes this usable for a
    fixed, regression-tested CI fixture. Returns None when the pseudo-header
    is not present in this entry, rather than falling back to a filesystem
    time.
    """
    match = _OKHTTP_RECEIVED_MILLIS_RE.search(_read_text(request_path))
    if not match:
        return None
    return _epoch_ms_to_utc(match.group(1))


def _lyrics_first_line(body, response_path):
    try:
        values, _typedef = decode_message(body)
    except Exception as ex:  # pylint: disable=broad-exception-caught
        logfunc(f"Spotify: could not decode the cached lyrics response "
                f"{response_path}: {ex}")
        return ''
    container = values.get('1')
    if isinstance(container, list):
        container = container[0] if container else None
    if not isinstance(container, dict):
        return ''
    for line in _as_list(container.get('2')):
        if not isinstance(line, dict):
            continue
        text = _decode_bytes(line.get('2'))
        if text:
            return text
    return ''


@artifact_processor
def spotify_account(context):
    data_headers = (
        ("App First Launch Time", "datetime"), "Crashlytics User ID",
        "Event Owner ID", "Auth Source", "Language", "Installation ID",
    )

    files_found = [str(f) for f in unique_files(context)]

    data_list = []
    source_paths = set()
    for prefs_path in _find_all(files_found, 'spotify_preferences.xml'):
        root = _parse_xml(prefs_path)
        username = _xml_value(root, 'crashlytics_user_id') or ''
        event_owner = _xml_value(root, 'event-sender-event-owner') or ''
        if not username and not event_owner:
            continue
        source_paths.add(prefs_path)
        data_list.append((
            _epoch_ms_to_utc(_xml_value(root, 'key_date_first_launch')),
            username,
            event_owner,
            _xml_value(root, 'ADAPTIVE_AUTH_METADATA_AUTH_SOURCE') or '',
            _xml_value(root, 'user-selected-language') or '',
            _xml_value(root, 'installation_id') or '',
        ))

    logfunc(f"Spotify Account: {len(data_list)} account(s) recovered from "
            f"{len(source_paths)} preferences file(s).")
    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def spotify_playlist_library(context):
    data_headers = (
        ("Snapshot Time", "datetime"), "Account Folder", "Playlist URI",
        "Counter A (raw)", "Counter B (raw)",
    )

    files_found = [str(f) for f in unique_files(context, keep_differing_views=True)]

    file_rows = []
    source_paths = set()
    for frecency_path in _find_all(files_found, 'frecency.pb'):
        with open(frecency_path, 'rb') as f:
            raw = f.read()
        try:
            values, _typedef = decode_message(raw)
        except Exception as ex:  # pylint: disable=broad-exception-caught
            logfunc(f"Spotify: could not decode {frecency_path}: {ex}")
            continue
        source_paths.add(frecency_path)
        account = _account_folder(context, frecency_path)
        data_list = []
        file_rows.append((frecency_path, data_list))
        for entry in _as_list(values.get('1')):
            if not isinstance(entry, dict):
                continue
            playlist_uri = _decode_bytes(entry.get('1')) or ''
            for snapshot in _as_list(entry.get('2')):
                if not isinstance(snapshot, dict):
                    continue
                data_list.append((
                    _epoch_s_to_utc(snapshot.get('4')), account, playlist_uri,
                    snapshot.get('2'), snapshot.get('3'),
                ))

    data_list = union_view_rows(context, file_rows)
    data_list.sort(key=lambda row: (row[0] is None, row[0]))
    logfunc(f"Spotify Playlist Library Activity: {len(data_list)} snapshot(s) "
            f"recovered from {len(source_paths)} frecency.pb file(s).")
    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def spotify_playback_activity(context):
    data_headers = (
        ("Event Time", "datetime"), "Event Type", "Content URI", "Session ID", "Notes",
    )

    files_found = [str(f) for f in unique_files(context, keep_differing_views=True)]

    # get_sqlite_db_records() takes a plain query string with no bound-parameter
    # support, so the whitelist is inlined directly; it is a fixed internal
    # tuple, never user input, so this is safe.
    name_list = ', '.join(f"'{name}'" for name in _PLAYBACK_EVENT_NAMES)

    file_rows = []
    source_paths = set()
    for db_path in _find_all(files_found, 'event-sender.db'):
        data_list = []
        file_rows.append((db_path, data_list))
        try:
            rows = list(get_sqlite_db_records(
                db_path,
                f"SELECT eventName, fragments FROM Events "
                f"WHERE eventName IN ({name_list}) ORDER BY id",
            ))
        except sqlite3.Error as ex:
            logfunc(f"Spotify: could not read {context.get_relative_path(db_path)}: {ex}")
            continue
        source_paths.add(db_path)
        for event_name, fragments in rows:
            try:
                values, _typedef = decode_message(fragments)
            except Exception as ex:  # pylint: disable=broad-exception-caught
                logfunc(f"Spotify: could not decode a {event_name} event: {ex}")
                continue
            event_time = _event_context_time(values)
            message = _event_message(values)
            if message is None:
                continue
            uri, session_id, notes = _summarize_message(message)
            data_list.append((event_time, event_name, uri, session_id, notes))

    data_list = union_view_rows(context, file_rows)
    data_list.sort(key=lambda row: (row[0] is None, row[0]))
    logfunc(f"Spotify Playback Activity: {len(data_list)} event(s) recovered "
            f"from {len(source_paths)} event-sender.db file(s).")
    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def spotify_recently_played(context):
    data_headers = (
        ("Played At", "datetime"), "Track URI", "Playlist Context URI",
    )

    files_found = [str(f) for f in unique_files(context)]
    pairs = _http_cache_pairs(files_found)

    data_list = []
    source_paths = set()
    for paths in pairs.values():
        request_path = paths.get('request')
        response_path = paths.get('response')
        if not request_path or not response_path:
            continue
        if not _RECENTLY_PLAYED_RE.search(_read_text(request_path)):
            continue
        source_paths.add(request_path)
        body = _gunzip_file(response_path)
        try:
            values, _typedef = decode_message(body)
        except Exception as ex:  # pylint: disable=broad-exception-caught
            logfunc(f"Spotify: could not decode a recently-played response: {ex}")
            continue
        for entry in _as_list(values.get('1')):
            if not isinstance(entry, dict):
                continue
            track_uri = _decode_bytes(entry.get('3')) or ''
            if not track_uri:
                continue
            playlist_uri = _decode_bytes(entry.get('1')) or ''
            played_at = _epoch_ms_to_utc(entry.get('2'))
            data_list.append((played_at, track_uri, playlist_uri))

    data_list.sort(key=lambda row: (row[0] is None, row[0]))
    logfunc(f"Spotify Recently Played: {len(data_list)} "
            f"entr{'y' if len(data_list) == 1 else 'ies'} recovered.")
    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def spotify_now_playing_view(context):
    data_headers = (
        ("Response Received Time", "datetime"),
        "Track ID", "First Lyric Line", "Merch Cache Pair Matched",
    )

    files_found = [str(f) for f in unique_files(context)]
    pairs = _http_cache_pairs(files_found)

    merch_requests = {}
    lyrics_entries = []
    for paths in pairs.values():
        request_path = paths.get('request')
        response_path = paths.get('response')
        if not request_path or not response_path:
            continue
        url = _read_text(request_path)
        merch_match = _MERCH_TRACK_RE.search(url)
        if merch_match:
            merch_requests[merch_match.group(1)] = request_path
            continue
        lyrics_match = _LYRICS_TRACK_RE.search(url)
        if lyrics_match:
            lyrics_entries.append((lyrics_match.group(1), response_path, request_path))

    data_list = []
    source_paths = set()
    for track_id, response_path, request_path in lyrics_entries:
        source_paths.add(request_path)
        merch_request = merch_requests.get(track_id)
        if merch_request:
            source_paths.add(merch_request)
        data_list.append((
            track_id,
            _lyrics_first_line(_gunzip_file(response_path), response_path),
            "Yes" if merch_request else "",
            _okhttp_received_time(request_path),
        ))

    data_list.sort(key=lambda row: (row[3] is None, row[3]))
    data_list = [(row[3], row[0], row[1], row[2]) for row in data_list]
    logfunc(f"Spotify Cached Color-Lyrics Responses: {len(data_list)} track(s) recovered "
            f"from cached lyrics/merch responses.")
    return data_headers, data_list, '\n'.join(sorted(source_paths))


@artifact_processor
def spotify_artist_profile_views(context):
    data_headers = (
        ("Response Received Time", "datetime"), "Artist Name", "Artist URI",
    )

    files_found = [str(f) for f in unique_files(context)]
    pairs = _http_cache_pairs(files_found)

    data_list = []
    source_paths = set()
    for paths in pairs.values():
        request_path = paths.get('request')
        response_path = paths.get('response')
        if not request_path or not response_path:
            continue
        if not _ARTIST_VIEW_RE.search(_read_text(request_path)):
            continue
        body = _gunzip_file(response_path)
        try:
            data = json.loads(body)
        except (ValueError, UnicodeDecodeError) as ex:
            logfunc(f"Spotify: could not parse an artist-identity-view response: {ex}")
            continue
        name = data.get('name', '') or ''
        artist_uri = data.get('artistUri', '') or ''
        if not name and not artist_uri:
            continue
        source_paths.add(request_path)
        data_list.append((name, artist_uri, _okhttp_received_time(request_path)))

    data_list.sort(key=lambda row: (row[2] is None, row[2]))
    data_list = [(row[2], row[0], row[1]) for row in data_list]
    logfunc(f"Spotify Cached Artist Responses: {len(data_list)} response(s) recovered "
            f"from cached artist-identity-view responses.")
    return data_headers, data_list, '\n'.join(sorted(source_paths))

_SEARCH_HISTORY_COLUMNS = (
    'timestamp', 'title', 'subtitle', 'type', 'uri', 'artist_uris', 'explicit', 'is_verified',
)


@artifact_processor
def spotify_search_history(context):
    data_headers = (
        ("Saved Time", "datetime"), "Title", "Subtitle", "Type", "Spotify URI", "Artist URIs",
        "Explicit", "Verified", "Android User",
    )

    file_rows = []
    source_paths = set()
    for db_path, user in user_files(context, 'main-search-database', keep_differing_views=True):
        data_list = []
        file_rows.append((db_path, data_list))
        db = open_sqlite_db_readonly(db_path)
        if db is None:
            logfunc(f"Spotify: could not open {context.get_relative_path(db_path)}")
            continue
        try:
            present = {row[1] for row in db.execute("PRAGMA table_info(history)")}
            if 'uri' not in present or 'timestamp' not in present:
                logfunc(f"Spotify: no history table in {context.get_relative_path(db_path)}")
                continue
            # Columns the older layout lacks are selected as NULL; names come from a fixed tuple.
            select = ', '.join(c if c in present else 'NULL' for c in _SEARCH_HISTORY_COLUMNS)
            rows = db.execute(f"SELECT {select} FROM history ORDER BY timestamp DESC").fetchall()
        except sqlite3.Error as ex:
            logfunc(f"Spotify: could not read {context.get_relative_path(db_path)}: {ex}")
            continue
        finally:
            db.close()
        source_paths.add(db_path)
        for ts, title, subtitle, kind, uri, artist_uris, explicit, verified in rows:
            data_list.append((_epoch_ms_to_utc(ts), title, subtitle, kind, uri, artist_uris,
                              explicit, verified, user))

    data_list = union_view_rows(context, file_rows)
    oldest = datetime.min.replace(tzinfo=timezone.utc)
    data_list.sort(key=lambda row: (row[0] is not None, row[0] or oldest), reverse=True)
    logfunc(f"Spotify Search History: {len(data_list)} item(s) from "
            f"{len(source_paths)} main-search-database file(s).")
    return data_headers, data_list, '\n'.join(sorted(source_paths))
