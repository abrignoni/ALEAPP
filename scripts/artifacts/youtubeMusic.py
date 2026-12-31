"""YouTube Music (com.google.android.apps.youtube.music): downloads, playlists, queue and cached records.

The app keeps what it downloads in an SQLite database named after the signed in identity, and what it
shows on screen (the queue, the recently played tiles, the search screen) in protobuf files with no
published schema. Each artifact below names the fields it reads and says which meanings are taken
from the data and not from documentation.
"""

__artifacts_v2__ = {
    "get_youtube_music_downloads": {
        "name": "YouTube Music Downloads",
        "description": "Parses the tracks saved for offline listening in the YouTube Music offline database: video "
                       "id, title, artist, album, the times stored for the track, the downloaded playlists that list "
                       "it and the size and formats of its streams.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per video of videosV2 in offline.<identity id>.db, and one for a video id that only the "
                 "streams table holds (Video Record is no). A streams row that holds no video id gets a row of its "
                 "own and is never joined to another; none was on the tested device. Title, Artist, Album and "
                 "Channel are read from offline_video_data_proto with a fixed typedef: fields 14.112520939.1, .3, .9 "
                 "and .6. Title falls back to field 4, and Channel to field 3.75056453.3 and then to the channelsV13 "
                 "record of the channel id. Duration is field 5 and Share Link field 8. The field numbers are not "
                 "documented; they are named from what they held on the tested device, where field 1 equalled the "
                 "row's id on all 512 rows, 14.112520939.1 and .3 were set on all 512 and field 4 on 298. Album was "
                 "set on 282 rows; on the others the field is empty or absent. Channel ID is the channel_id column, "
                 "set on 459 rows. The time columns are the database's own: Video Added is video_added_timestamp, "
                 "Last Playback last_playback_timestamp and Saved (as stored) saved_timestamp, epoch milliseconds, "
                 "and Stream Status Time is the latest stream_status_timestamp of the video's streams. On the tested "
                 "device Stream Status Time was 10 seconds to 53 hours after Video Added, and Saved (as stored) was "
                 "9 hours to 179 days after it, so Saved (as stored) is not the time the download began. Metadata "
                 "Time (as stored), Streams Time (as stored) and Last Refresh (as stored) are metadata_timestamp, "
                 "streams_timestamp and last_refresh_timestamp, epoch milliseconds, reported as stored: what the app "
                 "does at those times is not documented. On the tested device Metadata Time (as stored) was 9 hours "
                 "to 170 days after Video Added, Streams Time (as stored) was 11 seconds to 53 hours after Video "
                 "Added and under a second to 35 hours after Stream Status Time, and Last Refresh (as stored) held "
                 "66 distinct values, never before Saved (as stored), equal to it on 32 rows and up to 36 days after "
                 "it. Last Playback was set on 334 of the 512 rows and was never before Video Added. Downloaded "
                 "Playlists names the rows of playlistsV13 that playlist_video links the video to, by title, or by "
                 "id when the title is not read; it was set on 394 rows. Listed Without Playlist (as stored) is yes "
                 "when playlist_video also holds a row for the video with no playlist id, 186 rows, 68 of them also "
                 "in a playlist; what such a row means is not documented. Every one of the 512 rows was in a "
                 "playlist or listed without one. Stream Formats are the itag numbers of the video's streams rows "
                 "(251 on 511 rows, 243 and 251 on one, 140 on one), Stream Bytes the sum of their bytes_total, and "
                 "Streams Complete is yes when bytes_transferred equals bytes_total on each of them. Streams "
                 "Complete held yes on all 513 rows, Deleted (as stored) held 0 on the 512 it is set on, and "
                 "Identity ID and Android User each held one value on all 513 rows. Identity ID is the part of the "
                 "file name between offline. and .db, the id YouTube Music Account reports. A row shows that the app "
                 "stored the track for offline use and, where Last Playback is set, recorded a playback of it; it "
                 "does not show who listened. Not reported from videosV2: refresh_token (a text of 162 to 226 "
                 "characters, not decoded), player_response_proto (a protobuf of 3 to 56 KB per track, not decoded), "
                 "player_response_tracking_params, stream_transfer_condition (0 on 191 rows and 4 on 321; its "
                 "meaning is not documented), and the columns that held one value on all 512 rows (media_status, "
                 "preferred_stream_quality, offline_audio_quality, offline_source_ve_type, download_attempts, and "
                 "last_playback_position_timestamp and last_playback_position_updated_timestamp, both 0). Not "
                 "reported from offline_video_data_proto, because they describe the track and not what was done with "
                 "it: thumbnail addresses (2), a short count (12) and a sentence built from it (20), the length in "
                 "seconds (16), two numbers whose meaning is not documented (6 and 7; field 6 read as epoch seconds "
                 "was 8 days to 12 years before Video Added), field 10 (16 bytes or fewer, not decoded), and in "
                 "14.112520939 a second title (2), a further text set on 11 rows (4) and numbers (8, 10, 11 and 12). "
                 "Not reported from streams: duration_millis (within 1.1 seconds of field 16), audio_only, "
                 "storage_id (one value), format_stream_proto (not decoded), and stream_status, the three transfer "
                 "timestamps, storage_format, encryption_key_type and expired_stream, which held 0 on all 514 rows. "
                 "Not reported from playlist_video: index_in_playlist, the track's place in a playlist (0 up to one "
                 "less than the playlist's size in each of the 9 playlists), and saved_timestamp, which on the 506 "
                 "rows with a playlist was within a tenth of a second of that playlist's Saved (as stored) in "
                 "YouTube Music Downloaded Playlists, and on the 186 rows without one was from 69 seconds before to "
                 "55 days after Video Added. Also not reported: subtitles_v5 (14 rows naming subtitle languages); "
                 "and ads, adbreaks, ad_videos, drm, hashes, subscriptionsV31, video_listsV13, video_list_videos and "
                 "final_video_list_video_ids, which were empty. The downloaded media itself is stored encrypted "
                 "outside the database and is not read. The test fixture is synthetic. The counts in these notes "
                 "come from one private sample, the contributor's own test device (Android 16, "
                 "com.google.android.apps.youtube.music version code 91052240), where this artifact gave 513 rows; "
                 "no sample data is recorded for it.",
        "paths": ('*/com.google.android.apps.youtube.music/databases/offline*.db*',),
        "output_types": "standard",
        "artifact_icon": "download",
    },
    "get_youtube_music_playlists": {
        "name": "YouTube Music Downloaded Playlists",
        "description": "Parses the playlists saved for offline listening in the YouTube Music offline database: "
                       "playlist id, title, the times stored for the playlist and how many tracks it lists.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per playlist of playlistsV13 in offline.<identity id>.db. Title, Description and Share "
                 "Link are read from offline_playlist_data_proto with a fixed typedef: fields 5, 14 and 6. The field "
                 "numbers are not documented; they are named from what they held on the tested device, where field 1 "
                 "equalled the row's id on all 9 rows. Description was set on 3 rows. Playlist Added is "
                 "playlist_added_timestamp_millis and Saved (as stored) saved_timestamp, epoch milliseconds; Saved "
                 "(as stored) was up to 112 days after Playlist Added, so it is not the time the playlist was first "
                 "saved. Size is the size column and Videos Listed counts the playlist's rows in playlist_video that "
                 "hold a video id; Size and Videos Listed were equal on all 9 rows. Request Source (as stored) is "
                 "playlist_offline_request_source, a number whose meaning is not documented; it held 1 on 3 rows and "
                 "2 on 6. Channel ID is the channel_id column, set on 1 row. Identity ID and Android User each held "
                 "one value on all 9 rows. A row shows that the app stored the playlist for offline use; the "
                 "playlist's tracks are in YouTube Music Downloads, whose Downloaded Playlists column names it. It "
                 "does not show who created or saved the playlist: a playlist can be one the service generates. Not "
                 "reported from offline_playlist_data_proto: thumbnail addresses (2), field 8 (not decoded), the "
                 "numbers in 9 and 10, and two numbers that read as times in epoch seconds and whose meaning is not "
                 "documented: 13.1, which was under a second to 196 seconds before Saved (as stored) on all 9 rows, "
                 "and field 7, which was 1 to 27 seconds before it on 6 rows, 38 and 41 days before it on 2 and 0 on "
                 "1. Not reported from the table: placeholder, preferred_stream_quality and "
                 "playlist_client_last_invalidation_timestamp (0 on all 9 rows), offline_source_ve_type and "
                 "offline_audio_quality (one value each on all 9 rows) and player_response_tracking_params. The test "
                 "fixture is synthetic. The counts in these notes come from one private sample, the contributor's "
                 "own test device (Android 16, com.google.android.apps.youtube.music version code 91052240), where "
                 "this artifact gave 9 rows; no sample data is recorded for it.",
        "paths": ('*/com.google.android.apps.youtube.music/databases/offline*.db*',),
        "output_types": "standard",
        "artifact_icon": "list",
    },
    "get_youtube_music_recently_played": {
        "name": "YouTube Music Recently Played Items",
        "description": "Parses the items YouTube Music keeps for its recently played widget: title, subtitle, the "
                       "video, playlist or page each item opens and the time stored with it.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per item of files/widgetpersistencemodule/shared/recentlyplayeditems.pb, a protobuf file "
                 "with no published schema, read with a fixed typedef. The name of the file is the only statement "
                 "that these are recently played items; no field says so. Position is the item's place in the file, "
                 "from 1. Title and Subtitle are fields 1 and 2 of the item as stored. Field 4 says what the item "
                 "opens: Video ID and Playlist ID (4.48687757.1 and .2) or Browse ID (4.52666186.1), the id of a "
                 "page such as an album or playlist. On the tested device 7 of the 11 items had a Browse ID and 4 a "
                 "Video ID, 3 of those with a Playlist ID. Item Time (as stored) is field 4.2.4.1 read as epoch "
                 "microseconds. Its meaning is not documented and it is not shown to be the time of a playback: on "
                 "the tested device it fell with Position on all 11 rows, covered 56 days, and on the first item was "
                 "within a second of File Modified, the modified time the input records for the file. File Modified, "
                 "Identity ID (field 1.1 of the file) and Android User each held one value on all 11 rows. A row "
                 "shows that the app kept the item for its recently played widget; it does not show who played it or "
                 "how often. Thumbnail addresses (field 3) are not reported, nor are field 6 of the item and the "
                 "numbers stored beside the time in 4.2, whose meaning is not documented. The test fixture is "
                 "synthetic. The counts in these notes come from one private sample, the contributor's own test "
                 "device (Android 16, com.google.android.apps.youtube.music version code 91052240), where this "
                 "artifact gave 11 rows; no sample data is recorded for it.",
        "paths": ('*/com.google.android.apps.youtube.music/files/widgetpersistencemodule/shared/'
                  'recentlyplayeditems.pb',),
        "output_types": "standard",
        "artifact_icon": "clock",
    },
    "get_youtube_music_queue": {
        "name": "YouTube Music Queue",
        "description": "Parses the play queue YouTube Music saved: the entries in order with title, byline, "
                       "duration, video id and playlist id, and the time and index stored with the queue.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per entry of files/queuemodule/shared/videolists.pb, the play queue the app saved, with "
                 "the time and index of files/queuemodule/shared/queue.pb in the same folder. Both are protobuf "
                 "files with no published schema, read with a fixed typedef. Position is the entry's place in its "
                 "list, from 0, and List numbers the lists of the file; the tested device had one list, so List held "
                 "1 on all 25 rows. Title, Byline and Duration are the entry's display texts (fields 1, 2 and 4, "
                 "each a list of text runs joined as stored; the Byline ends with the duration). Video ID and "
                 "Playlist ID are fields 7.48687757.1 and .2; Playlist ID held one value on all 25 rows. An entry is "
                 "stored in one of two forms, directly in field 1 or under 2.1.51779701, and both are read (2 and 23 "
                 "entries); an entry in neither form gives a row with only its Position and a line in the run log. "
                 "Queue Time (as stored) is field 1.2.1 of queue.pb, epoch milliseconds, the same on all 25 rows; "
                 "whether it is when the queue was built or last saved is not documented. At Stored Index is yes on "
                 "the entry whose Position equals field 1.2.2 of queue.pb. A list is paired with the queue state "
                 "that carries the same identity id; a list with no identity id is paired with none, and its Queue "
                 "Time (as stored) and At Stored Index stay blank. That this index marks the track being played is "
                 "not documented; on the tested device the entry it selects had the title and the byline of YouTube "
                 "Music Last Track. Identity ID (field 1.1) and Android User each held one value on all 25 rows. A "
                 "row shows that the track was in the saved queue; except for the entry at the stored index, it does "
                 "not show that the track was played. Not reported: fields 1.2.7 and 1.2.3 of queue.pb (numbers with "
                 "no documented meaning), the other fields of queue.pb, the second form an entry can carry beside "
                 "the first (2.2), an entry's thumbnail addresses and its other fields, which are not decoded, and "
                 "continuations.pb and queue_eml_responses.pb of the same folder, which are not decoded. The test "
                 "fixture is synthetic. The counts in these notes come from one private sample, the contributor's "
                 "own test device (Android 16, com.google.android.apps.youtube.music version code 91052240), where "
                 "this artifact gave 25 rows; no sample data is recorded for it.",
        "paths": ('*/com.google.android.apps.youtube.music/files/queuemodule/shared/videolists.pb',
                  '*/com.google.android.apps.youtube.music/files/queuemodule/shared/queue.pb'),
        "output_types": "standard",
        "artifact_icon": "music",
    },
    "get_youtube_music_last_track": {
        "name": "YouTube Music Last Track",
        "description": "Parses the track YouTube Music stored for its player controls: title, byline and the time "
                       "stored with it.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per identity of files/persistencemodule/shared/playercontrolsmodel.pb, a protobuf file "
                 "with no published schema that holds what the player controls last showed. Title is field 1.2.2, "
                 "Byline 1.2.3 and Stored Time (as stored) 1.2.1 read as epoch milliseconds; its meaning is not "
                 "documented. On the tested device it was within a second of File Modified, the modified time the "
                 "input records for the file, and 159 seconds after Queue Time (as stored) of YouTube Music Queue. "
                 "Length (as stored) is field 1.2.5, a number with no documented unit; read as milliseconds it was "
                 "one second less than the Duration shown for the same track in the queue. Field 1.2.4 held the same "
                 "text as the title and is not reported, nor are the thumbnail addresses (1.2.6). A row shows the "
                 "track the app last stored for its player controls; it does not show how long it played or who "
                 "played it. The test fixture is synthetic. The counts in these notes come from one private sample, "
                 "the contributor's own test device (Android 16, com.google.android.apps.youtube.music version code "
                 "91052240), where this artifact gave 1 row; no sample data is recorded for it.",
        "paths": ('*/com.google.android.apps.youtube.music/files/persistencemodule/shared/playercontrolsmodel.pb',),
        "output_types": "standard",
        "artifact_icon": "play",
    },
    "get_youtube_music_search_screen": {
        "name": "YouTube Music Search Screen Items",
        "description": "Parses the items YouTube Music cached for its search screen before anything is typed, "
                       "under the heading the app gives them: title, subtitle and the video or page each opens.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per item of cache/zeroprefixresponse.pbdata, the response the app cached for its search "
                 "screen before anything is typed. It is a protobuf file with no published schema, read with a fixed "
                 "typedef. Shelf is the heading the response gives the group of items (field "
                 "2.49399797.1.161206564.1), as the app would show it; on the tested device the one heading named "
                 "recent searches. Position is the item's place under its heading, from 1. Title and Subtitle are "
                 "the item's display texts (fields 3 and 4, text runs joined as stored). Video ID and Playlist ID "
                 "(5.48687757.1 and .2) or Browse ID (5.48687626.2) say what the item opens; both items on the "
                 "tested device opened a video, so Playlist ID and Browse ID were empty on both rows. Response Time "
                 "(as stored) is field 5.2.4.1 of the item read as epoch microseconds; its meaning is not "
                 "documented, and it was the same on both rows and within a second of File Modified, the modified "
                 "time the input records for the file. The file holds no typed query, so this is not a search "
                 "history: a row shows that the service listed the item on the search screen under that heading. On "
                 "the tested device one of the two titles was also the title of YouTube Music Last Track. An item of "
                 "a kind other than 161205744 is counted in the run log and not reported, and the second group of "
                 "the response (91303872) is not read. The item's other fields (1, 2, 7, 11, 18 and 19) and the "
                 "heading's other fields are not decoded. The test fixture is synthetic. The counts in these notes "
                 "come from one private sample, the contributor's own test device (Android 16, "
                 "com.google.android.apps.youtube.music version code 91052240), where this artifact gave 2 rows; no "
                 "sample data is recorded for it.",
        "paths": ('*/com.google.android.apps.youtube.music/cache/zeroprefixresponse.pbdata',),
        "output_types": "standard",
        "artifact_icon": "search",
    },
    "get_youtube_music_streamed_tracks": {
        "name": "YouTube Music Streamed Tracks",
        "description": "Parses the records of the YouTube Music streaming cache, decrypted with the key in the "
                       "app's own preferences: video id, the time stored in the record, the formats cached and how "
                       "much media the record lists.",
        "author": "@ganeshbs17, Claude",
        "creation_date": "2026-12-29",
        "last_update_date": "2026-12-30",
        "requirements": "none",
        "category": "Music, Video & News",
        "notes": "One row per record file of the streaming cache, files/media/cache/<name>. A record file is a "
                 "protobuf holding a 16 byte vector (field 1), the record encrypted with AES-CBC under that vector "
                 "(field 3) and the CRC-32 of the record before encryption (field 4). The key is "
                 "downloads_encryption_key in shared_prefs/youtube.xml, 16 bytes as base64. A record is reported "
                 "only when its padding is valid and the checksum matches; otherwise the row holds only the file "
                 "time and folder name and Record Decrypted is no. The file name is the video id encrypted with the "
                 "same key and media_cache_initialization_vector of the same preferences file; a name that gives a "
                 "different id than its record is noted in the run log, and none was on the tested device. This "
                 "layout is not documented. It was worked out on the tested device and is shown there by the "
                 "checksum, which matched on all 12 records. In the record, field 1 is the video id, field 2 a time "
                 "in epoch milliseconds and field 3 one entry per format: its itag (1) and its segments (5), each "
                 "with a time scale (2), start (3), length (4) and size in bytes (6). Record Time (as stored) is "
                 "field 2; its meaning is not documented, and it was within 1 second of Record File Modified, the "
                 "modified time the input records for the record file, on all 12 rows. Media Listed To (seconds) is "
                 "the largest start plus length among the segments, divided by the time scale: how far into the "
                 "track the listed media reaches, not how much was played. Segments and Bytes Listed cover every "
                 "listed segment. Video Link (derived) is built from the id; the cache stores no title. A row shows "
                 "that the app fetched media of the track into this cache. Whether the app also fills the cache "
                 "without playing the track is not established, so a row does not by itself show that the track was "
                 "played, or by whom. The app removes records over time, so this is not a listening history: the "
                 "tested device held 12, from two days four days apart. 3 of the 12 ids are also in YouTube Music "
                 "Downloads and 6 in YouTube Music Queue. Formats (itag) held 774, Record Decrypted held yes and "
                 "Android User held 0 on all 12 rows. Not reported from the record, because they only locate the "
                 "cached media: a text and a number stored with each format (2 and 3), and each segment's byte "
                 "offset (5), piece number (7) and field 8. The key and the records of one app data folder are only "
                 "ever used together: a record whose folder holds no preferences file or no key is reported as not "
                 "decrypted, never tried with another folder's key. The media pieces themselves are not read or "
                 "exported. The test fixture is synthetic. The counts in these notes come from one private sample, "
                 "the contributor's own test device (Android 16, com.google.android.apps.youtube.music version code "
                 "91052240), where this artifact gave 12 rows; no sample data is recorded for it.",
        "paths": ('*/com.google.android.apps.youtube.music/shared_prefs/youtube.xml',
                  '*/com.google.android.apps.youtube.music/files/media/cache/*'),
        "output_types": "standard",
        "artifact_icon": "play-circle",
    },
    "get_youtube_music_account": {
        "name": "YouTube Music Account",
        "description": "Parses the identities YouTube Music holds: account name, display name, identity id and "
                       "which identity is the current one.",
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
                 "is the id the offline database is named with (YouTube Music Downloads). Display Email and Page ID "
                 "were empty on the tested device's one row. The identity columns is_persona, is_unicorn, is_griffin "
                 "and is_teenacorn held 0 on that row and are not reported; their meaning is not documented. Also "
                 "not reported: profile_thumbnail_uri, profile_mobile_banner_thumbnails_proto and channel_role_text "
                 "of the profile table, which were empty; fields 1 and 3 of account.pb and the number stored beside "
                 "the account time (6.2.2); and the other values of shared_prefs/youtube.xml, 49 on the tested "
                 "device, which are settings, policies and identifiers (visitor_id and the audio bitrate settings "
                 "among them) apart from the two YouTube Music Streamed Tracks reads. A row shows an account the app "
                 "holds an identity for; it does not show who used the device. The test fixture is synthetic. The "
                 "counts in these notes come from one private sample, the contributor's own test device (Android 16, "
                 "com.google.android.apps.youtube.music version code 91052240), where this artifact gave 1 row; no "
                 "sample data is recorded for it.",
        "paths": ('*/com.google.android.apps.youtube.music/databases/identity.db*',
                  '*/com.google.android.apps.youtube.music/files/account/shared/account.pb',
                  '*/com.google.android.apps.youtube.music/shared_prefs/youtube.xml'),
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

PACKAGE = 'com.google.android.apps.youtube.music'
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
    '4': _BYTES,   # title, absent on part of the rows
    '5': _BYTES,   # duration as text
    '8': _BYTES,   # share link
    '14': _message({'112520939': _message({
        '1': _BYTES,   # track title
        '2': _BYTES,
        '3': _BYTES,   # artist
        '4': _BYTES,
        '6': _BYTES,   # channel name
        '7': _BYTES,
        '8': _INT,
        '9': _BYTES,   # album
        '10': _INT,
        '11': _INT,
        '12': _INT,
    })}),
    '16': _INT,    # duration in seconds
}
_CHANNEL = {'75056453': _message({'1': _BYTES, '3': _BYTES})}
_PLAYLIST = {
    '1': _BYTES,   # playlist id, equal to the row's id
    '2': _BYTES,
    '3': _BYTES,
    '5': _BYTES,   # title
    '6': _BYTES,   # share link
    '7': _INT,
    '8': _BYTES,
    '9': _INT,
    '10': _INT,
    '13': _BYTES,
    '14': _message({'1': _message({'1': _BYTES})}),   # description
}
# A streaming cache record as stored, and the record inside its field 3 once decrypted.
_CACHE_FILE = {'1': _BYTES, '3': _BYTES, '4': _FIXED32}
_CACHE_RECORD = {
    '1': _BYTES,
    '2': _INT,
    '3': _message({'1': _INT, '2': _BYTES, '3': _INT,
                   '5': _message({'2': _INT, '3': _INT, '4': _INT, '5': _INT, '6': _INT, '7': _INT, '8': _INT})}),
}
_ACCOUNT_FILE = {'1': _BYTES, '3': _INT, '6': _message({'1': _BYTES, '2': _message({'1': _INT, '2': _INT})})}
_NAME = {'1': _message({'1': _BYTES})}
_PHOTO = {'1': _message({'1': _BYTES, '2': _INT, '3': _INT})}
# Text as the app stores it for display: a list of runs, each with its text in field 1.
_RUNS = _message({'1': _message({'1': _BYTES, '5': _BYTES}), '3': _BYTES})
# What an item opens: a video (48687757: id, playlist id) or a page (52666186 or 48687626: browse id).
# Field 2 holds a time in microseconds at 4.1; the other fields are kept as bytes and not walked.
_WATCH = _message({'1': _BYTES, '2': _BYTES, '3': _INT, '5': _BYTES, '9': _BYTES, '13': _BYTES, '26': _BYTES,
                   '28': _BYTES, '79857908': _BYTES, '96593618': _BYTES, '136656028': _BYTES})
_OPENS = _message({
    '2': _message({'1': _INT, '2': _INT, '3': _INT, '4': _message({'1': _INT, '2': _FIXED32, '3': _FIXED32}),
                   '6': _BYTES, '9': _INT, '19': _BYTES, '25': _BYTES}),
    '48687757': _WATCH,
    '52666186': _message({'1': _BYTES, '4': _BYTES, '7': _BYTES, '96593618': _BYTES}),
    '48687626': _message({'2': _BYTES, '4': _BYTES}),
})
_RECENT = {'1': _message({'1': _BYTES, '2': _message({'1': _message({
    '1': _BYTES, '2': _BYTES, '3': _BYTES, '4': _OPENS, '6': _INT})})})}
# One queue entry as the app draws it: title, byline, length and what it plays.
_ENTRY = _message({
    '1': _RUNS, '2': _RUNS, '3': _BYTES, '4': _RUNS, '5': _BYTES, '6': _INT, '7': _OPENS, '10': _BYTES,
    '12': _BYTES, '15': _BYTES, '19': _BYTES, '26': _BYTES, '36': _INT, '37': _BYTES, '40': _BYTES, '45': _BYTES,
    '46': _BYTES,
})
_LISTS = {'1': _message({'1': _BYTES, '2': _message({'1': _message({
    '1': _ENTRY,
    '2': _message({'1': _message({'51779701': _ENTRY}), '2': _BYTES, '3': _BYTES}),
})})})}
_QUEUE = {'1': _message({'1': _BYTES, '2': _message({
    '1': _INT, '2': _INT, '3': _INT, '4': _INT, '7': _INT, '9': _BYTES, '10': _BYTES, '11': _BYTES, '12': _BYTES,
    '15': _BYTES, '16': _BYTES, '17': _BYTES, '18': _BYTES, '19': _BYTES, '24': _BYTES})}), '2': _INT}
_PLAYER = {'1': _message({'1': _BYTES, '2': _message({
    '1': _INT, '2': _BYTES, '3': _BYTES, '4': _BYTES, '5': _INT, '6': _BYTES})})}
_SUGGESTIONS = {
    '1': _BYTES,
    '2': _message({'49399797': _message({'1': _message({
        '161206564': _message({
            '1': _message({'161403301': _message({'2': _RUNS, '3': _BYTES, '12': _BYTES})}),
            '2': _message({'161205744': _message({
                '1': _BYTES, '2': _INT, '3': _RUNS, '4': _RUNS,
                '5': _OPENS, '7': _BYTES, '11': _BYTES, '18': _BYTES, '19': _BYTES})}),
            '4': _BYTES, '8': _INT, '9': _INT,
        }),
        '91303872': _BYTES,
    }), '4': _BYTES})}),
    '4': _BYTES,
    '777': _BYTES,
}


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
        logfunc(f'YouTube Music: could not decode {what}: {type(error).__name__} {error}')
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
        logfunc(f'YouTube Music: could not read {os.path.basename(path)}: {error}')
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
        logfunc(f'YouTube Music: could not read {os.path.basename(path)}: {error}')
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


def _run_text(container):
    """The runs of a text container joined into one string."""
    return ''.join(_text(run) for run in _all(container, '1', '1'))


def _playlists(db_path):
    """({playlist id: title}, {video id: [playlist id, ...]}, {video id without a playlist}) of one database."""
    titles = {}
    members = {}
    alone = set()
    if does_table_exist_in_db(db_path, 'playlistsV13'):
        for playlist, blob in _records(db_path, 'SELECT id, offline_playlist_data_proto FROM playlistsV13'):
            if _key(playlist) is not None:
                titles[_key(playlist)] = _text(_one(_decode(blob, _PLAYLIST, 'a playlist record'), '5'))
    if does_table_exist_in_db(db_path, 'playlist_video'):
        for playlist, video in _records(db_path, '''
                SELECT playlist_id, video_id FROM playlist_video ORDER BY playlist_id, index_in_playlist'''):
            video = _key(video)
            if video is None:
                continue
            if _key(playlist) is None:
                alone.add(video)
            elif _key(playlist) not in members.setdefault(video, []):
                members[video].append(_key(playlist))
    return titles, members, alone


@artifact_processor
def get_youtube_music_downloads(context):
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
        titles, members, alone = _playlists(path)
        seen = set()
        if does_table_exist_in_db(path, 'videosV2'):
            for (video, blob, channel_id, added, played, saved, metadata, streams_time, refreshed,
                 deleted) in _records(path, '''
                    SELECT id, offline_video_data_proto, channel_id, video_added_timestamp, last_playback_timestamp,
                           saved_timestamp, metadata_timestamp, streams_timestamp, last_refresh_timestamp, deleted
                    FROM videosV2 ORDER BY video_added_timestamp, id'''):
                video = _key(video)
                if video is not None:
                    seen.add(video)
                values = _decode(blob, _VIDEO, 'a video record')
                track = _one(values, '14', '112520939') or {}
                channel_id = _key(channel_id) or _key(_one(values, '3', '75056453', '1'))
                channel = (_text(_one(track, '6')) or _text(_one(values, '3', '75056453', '3'))
                           or channels.get(channel_id, ''))
                status_time, *stream_columns = _stream_columns(streams.get(video, []))
                data_list.append((
                    _utc(added), _utc(played), _utc(saved), status_time, _utc(metadata), _utc(streams_time),
                    _utc(refreshed), video or '',
                    _text(_one(track, '1')) or _text(_one(values, '4')), _text(_one(track, '3')),
                    _text(_one(track, '9')), channel, channel_id or '', _text(_one(values, '5')),
                    _text(_one(values, '8')),
                    '; '.join(titles.get(playlist) or playlist for playlist in members.get(video, [])),
                    ('yes' if video in alone else 'no') if video is not None else '',
                    *stream_columns, '' if deleted is None else deleted, 'yes', identity, user,
                ))
        else:
            logfunc(f'YouTube Music: no videosV2 table in {os.path.basename(path)}')
        loose = [(video, streams[video]) for video in sorted(streams) if video not in seen]
        for video, rows in loose + [('', [row]) for row in unnamed]:
            columns = _stream_columns(rows)
            data_list.append(('', '', '', columns[0], '', '', '', video, '', '', '', '', '', '', '', '', '',
                              *columns[1:], '', 'no', identity, user))

    data_headers = (
        ('Video Added', 'datetime'), ('Last Playback', 'datetime'), ('Saved (as stored)', 'datetime'),
        ('Stream Status Time', 'datetime'), ('Metadata Time (as stored)', 'datetime'),
        ('Streams Time (as stored)', 'datetime'), ('Last Refresh (as stored)', 'datetime'), 'Video ID', 'Title',
        'Artist', 'Album', 'Channel', 'Channel ID', 'Duration', 'Share Link', 'Downloaded Playlists', 'Listed Without Playlist (as stored)',
        'Stream Formats (itag)', ('Stream Bytes', 'number'), 'Streams Complete', 'Deleted (as stored)',
        'Video Record', 'Identity ID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_youtube_music_playlists(context):
    data_list = []
    sources = []
    for path in _files(context):
        name = _OFFLINE_DB.match(os.path.basename(path))
        if name is None or is_sqlite_sidecar(path):
            continue
        sources.append(path)
        if not does_table_exist_in_db(path, 'playlistsV13'):
            logfunc(f'YouTube Music: no playlistsV13 table in {os.path.basename(path)}')
            continue
        identity = name.group(1) or ''
        user = store_user(_relative(context, path))
        listed = {}
        if does_table_exist_in_db(path, 'playlist_video'):
            for playlist, count in _records(path, '''
                    SELECT playlist_id, COUNT(*) FROM playlist_video
                    WHERE video_id IS NOT NULL AND video_id <> '' GROUP BY playlist_id'''):
                if _key(playlist) is not None:
                    listed[_key(playlist)] = count
        for playlist, blob, added, saved, size, source, channel in _records(path, '''
                SELECT id, offline_playlist_data_proto, playlist_added_timestamp_millis, saved_timestamp, size,
                       playlist_offline_request_source, channel_id
                FROM playlistsV13 ORDER BY playlist_added_timestamp_millis, id'''):
            playlist = _key(playlist)
            values = _decode(blob, _PLAYLIST, 'a playlist record')
            data_list.append((
                _utc(added), _utc(saved), playlist or '', _text(_one(values, '5')),
                _run_text(_one(values, '14') or {}), _text(_one(values, '6')),
                '' if _integer(size) is None else size, listed.get(playlist, 0) if playlist is not None else '',
                '' if source is None else source, channel or '', identity, user,
            ))

    data_headers = (
        ('Playlist Added', 'datetime'), ('Saved (as stored)', 'datetime'), 'Playlist ID', 'Title', 'Description',
        'Share Link', ('Size', 'number'), ('Videos Listed', 'number'), 'Request Source (as stored)', 'Channel ID',
        'Identity ID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


def _opens(target):
    """(time in microseconds, video id, playlist id, browse id) of what an item opens."""
    browse = _text(_one(target, '52666186', '1')) or _text(_one(target, '48687626', '2'))
    return (_integer(_one(target, '2', '4', '1')), _text(_one(target, '48687757', '1')),
            _text(_one(target, '48687757', '2')), browse)


@artifact_processor
def get_youtube_music_recently_played(context):
    data_list = []
    sources = []
    for path in _named(context, 'recentlyplayeditems.pb'):
        sources.append(path)
        raw = _read(path)
        if raw is None:
            continue
        user = store_user(_relative(context, path))
        modified = _modified(context, path)
        for store in _all(_decode(raw, _RECENT, 'recentlyplayeditems.pb'), '1'):
            identity = _text(_one(store, '1'))
            for position, item in enumerate(_all(store, '2', '1'), 1):
                stamp, video, playlist, browse = _opens(_one(item, '4') or {})
                data_list.append((
                    _utc(stamp, 1000000), modified, position, _text(_one(item, '1')), _text(_one(item, '2')),
                    video, playlist, browse, identity, user,
                ))

    data_headers = (
        ('Item Time (as stored)', 'datetime'), ('File Modified', 'datetime'), ('Position', 'number'), 'Title',
        'Subtitle', 'Video ID', 'Playlist ID', 'Browse ID', 'Identity ID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_youtube_music_queue(context):
    data_list = []
    sources = []
    queues = {_app_folder(context, path): path for path in _named(context, 'queue.pb')}
    for path in _named(context, 'videolists.pb'):
        sources.append(path)
        raw = _read(path)
        if raw is None:
            continue
        user = store_user(_relative(context, path))
        states = {}
        queue_path = queues.get(_app_folder(context, path))
        queue_raw = _read(queue_path) if queue_path else None
        if queue_raw is not None:
            sources.append(queue_path)
            for store in _all(_decode(queue_raw, _QUEUE, 'queue.pb'), '1'):
                if _key(_one(store, '1')) is not None:
                    states[_key(_one(store, '1'))] = _one(store, '2') or {}
        for store in _all(_decode(raw, _LISTS, 'videolists.pb'), '1'):
            identity = _text(_one(store, '1'))
            # A list and a queue state are paired by identity id only; two that both lack one are not.
            state = states.get(_key(_one(store, '1')), {}) if _key(_one(store, '1')) is not None else {}
            saved = _utc(_integer(_one(state, '1')))
            index = _integer(_one(state, '2'))
            for number, video_list in enumerate(_all(store, '2'), 1):
                for position, entry in enumerate(_all(video_list, '1')):
                    shown = _one(entry, '2', '1', '51779701') or _one(entry, '1')
                    if not isinstance(shown, dict):
                        logfunc(f'YouTube Music: queue entry {position} is not in a form this artifact reads')
                        shown = {}
                    _, video, playlist, _ = _opens(_one(shown, '7') or {})
                    at_index = ''
                    if index is not None and number == 1:
                        at_index = 'yes' if position == index else 'no'
                    data_list.append((
                        saved, position, at_index, _run_text(_one(shown, '1') or {}),
                        _run_text(_one(shown, '2') or {}), _run_text(_one(shown, '4') or {}),
                        video or _text(_one(shown, '10')), playlist, number, identity, user,
                    ))

    data_headers = (
        ('Queue Time (as stored)', 'datetime'), ('Position', 'number'), 'At Stored Index', 'Title', 'Byline',
        'Duration', 'Video ID', 'Playlist ID', ('List', 'number'), 'Identity ID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_youtube_music_last_track(context):
    data_list = []
    sources = []
    for path in _named(context, 'playercontrolsmodel.pb'):
        sources.append(path)
        raw = _read(path)
        if raw is None:
            continue
        user = store_user(_relative(context, path))
        modified = _modified(context, path)
        for store in _all(_decode(raw, _PLAYER, 'playercontrolsmodel.pb'), '1'):
            state = _one(store, '2')
            if not isinstance(state, dict):
                continue
            length = _integer(_one(state, '5'))
            data_list.append((
                _utc(_integer(_one(state, '1'))), modified, _text(_one(state, '2')), _text(_one(state, '3')),
                '' if length is None else length, _text(_one(store, '1')), user,
            ))

    data_headers = (
        ('Stored Time (as stored)', 'datetime'), ('File Modified', 'datetime'), 'Title', 'Byline',
        ('Length (as stored)', 'number'), 'Identity ID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_youtube_music_search_screen(context):
    data_list = []
    sources = []
    for path in _named(context, 'zeroprefixresponse.pbdata'):
        sources.append(path)
        raw = _read(path)
        if raw is None:
            continue
        user = store_user(_relative(context, path))
        modified = _modified(context, path)
        skipped = 0
        for section in _all(_decode(raw, _SUGGESTIONS, 'zeroprefixresponse.pbdata'), '2', '49399797', '1'):
            for shelf in _all(section, '161206564'):
                heading = _run_text(_one(shelf, '1', '161403301', '2') or {})
                for position, holder in enumerate(_all(shelf, '2'), 1):
                    item = _one(holder, '161205744')
                    if not isinstance(item, dict):
                        skipped += 1
                        continue
                    stamp, video, playlist, browse = _opens(_one(item, '5') or {})
                    data_list.append((
                        _utc(stamp, 1000000), modified, heading, position, _run_text(_one(item, '3') or {}),
                        _run_text(_one(item, '4') or {}), video, playlist, browse, user,
                    ))
        if skipped:
            logfunc(f'YouTube Music: {skipped} item(s) of the search screen are of a kind this artifact does not read')

    data_headers = (
        ('Response Time (as stored)', 'datetime'), ('File Modified', 'datetime'), 'Shelf', ('Position', 'number'),
        'Title', 'Subtitle', 'Video ID', 'Playlist ID', 'Browse ID', 'Android User',
    )
    return data_headers, data_list, '\n'.join(sources)


_CACHE_PATH = re.compile(r'/com\.google\.android\.apps\.youtube\.music/files/media/cache/([^/]+)$')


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
def get_youtube_music_streamed_tracks(context):
    data_list = []
    sources = []
    preferences = _preferences_by_folder(context)
    for path in _files(context):
        place = _CACHE_PATH.search('/' + _relative(context, path).lstrip('/'))
        if place is None:
            continue
        sources.append(path)
        name = place.group(1)
        user = store_user(_relative(context, path))
        prefs_path, values = preferences.get(_app_folder(context, path), (None, {}))
        if prefs_path and prefs_path not in sources:
            sources.append(prefs_path)
        key = _stored_bytes(values.get('downloads_encryption_key', ''))
        vector = _stored_bytes(values.get('media_cache_initialization_vector', ''))
        raw = _read(path)
        record = _cache_record(key, raw) if raw is not None and key is not None and len(key) in (16, 24, 32) else None
        if not record:
            logfunc(f'YouTube Music: the streaming cache record {name} was not decrypted')
            data_list.append(('', _modified(context, path), '', '', '', '', '', '', 'no', name, user))
            continue
        video = _text(_one(record, '1'))
        named = _folder_id(key, vector, name)
        if named and named != video:
            logfunc(f'YouTube Music: the streaming cache folder {name} names a different id than its record')
        itags, segments, reach, size = _media_columns(record)
        data_list.append((
            _utc(_integer(_one(record, '2'))), _modified(context, path), video,
            f'https://music.youtube.com/watch?v={video}' if re.fullmatch(r'[\w-]{11}', video) else '',
            itags, segments, reach, size, 'yes', name, user,
        ))
    data_list.sort(key=lambda row: (str(row[0]), row[9]))

    data_headers = (
        ('Record Time (as stored)', 'datetime'), ('Record File Modified', 'datetime'), 'Video ID',
        'Video Link (derived)', 'Formats (itag)', ('Segments', 'number'), ('Media Listed To (seconds)', 'number'),
        ('Bytes Listed', 'number'), 'Record Decrypted', 'Cache Folder', 'Android User',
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
def get_youtube_music_account(context):
    data_list = []
    sources = []
    account_files = {_app_folder(context, path): path for path in _named(context, 'account.pb')}
    preference_files = {_app_folder(context, path): path for path in _named(context, PREFS)}
    for path in _named(context, 'identity.db'):
        sources.append(path)
        if not does_table_exist_in_db(path, 'identity'):
            logfunc(f'YouTube Music: no identity table in {_relative(context, path)}')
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
