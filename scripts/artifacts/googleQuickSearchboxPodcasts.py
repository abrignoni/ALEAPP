__artifacts_v2__ = {
    "quicksearch_podcast_library": {
        "name": "Google Quick Search Box - Podcast Library Shows",
        "description": "Shows stored in the Google app's per-account podcast favorites file, each with the "
                       "episode record stored inside it, including that episode's duration.",
        "author": "@oceanite, @nabilasyalwani",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Read from files/podcasts/local_proto_storage/<account>_favorites in the Google app's data folder "
                 '(com.google.android.googlequicksearchbox). The app is closed source and no published schema for '
                 'this file was found, so the field numbers were read off the file itself with protoc --decode_raw '
                 'and are taken here directly from the protobuf wire format. The file holds one show per repeated '
                 'field 3. Show, Feed URL, Author and Website are fields 1, 4, 9 and 10 of the show. Each show on the '
                 'Magnet CTF 2022 Android image held one episode record in field 15; Episode Title, Audio URL and Episode ID are its '
                 'fields 1, 3 and 11; its field 27 held the same feed address as field 4 of the show on every show '
                 'read and is not reported. Published is its field 7 read as seconds since 1970 and '
                 'shown in UTC; field 21 of the show held the same value on every show read. Duration is field 5 of '
                 'the episode in seconds, also shown as h:mm:ss. One value was checked against public listings of '
                 'the same episode: the stored duration equalled the length one directory gives to the second, and '
                 'two others gave lengths within 0.2 percent of it, which is the size of the difference between '
                 'feeds that insert advertisements. Why the app keeps this episode with the show (for example, '
                 'whether it is the latest one) was not tested, and the row does not show that it was played or '
                 'downloaded. Fields 14 and 20 of the show hold numbers that read as milliseconds since 1970; what '
                 'the app writes them for was not tested and they are not reported. Fields 3 (a cluster identifier, '
                 'repeated in the other podcast files), 5 and 13 of the episode (image addresses), 26 (a '
                 'podcasts.google.com address), 12 (the show description) and the base64 notification keys in field '
                 '18 are not reported; neither are the small integers in fields 13, 16 and 17 of the show and 9 and '
                 '10 of the episode, whose meaning was not established. Account is the part of the file name before '
                 '_favorites. Android User is the user in the path (0 for data/data, blank when the path names none). On the Magnet CTF 2022 Android image Account and Android User held one value on every row, because that image holds one '
                 'Google account and one Android user; they are kept so that the rows of several accounts or users '
                 'can be told apart. '
                 'A file that cannot be read as protobuf is named in the run log and gives no row. The other podcast '
                 'stores of the app are described in the notes of Google Quick Search Box - Podcast Downloads and '
                 'Google Quick Search Box - Podcast Episode Queue.',
        "paths": ('*/com.google.android.googlequicksearchbox/files/podcasts/local_proto_storage/*_favorites',),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "headphones",
        "sample_data": {
            "pixel3_a11": "Android 11 | 7 rows",
            "pixel3_a12": "Android 12 | 7 rows",
            "russell_pixel6a_a13": "Android 13 | 2 rows",
        },
    },
    "quicksearch_podcast_downloads": {
        "name": "Google Quick Search Box - Podcast Downloads",
        "description": "Episode records in the Google app's podcast player download file, with the show, the "
                       "duration and the local file each names.",
        "author": "@oceanite, @nabilasyalwani",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Read from files/velour/feature_data/wernicke_player/download_info in the Google app's data folder "
                 '(com.google.android.googlequicksearchbox). The app is closed source and no published schema for '
                 'this file was found, so the field numbers were read off the file itself with protoc --decode_raw '
                 'and are taken here directly from the protobuf wire format. The file holds one record per repeated '
                 'field 1. Local File is field 6 of the record, a file: address under the app\'s Podcasts/Downloads '
                 'folder in shared storage. Record Time is field 10 read as milliseconds since 1970 and shown in UTC. '
                 'On every record read, the name of the local file began with a 13-digit number that, read the same '
                 'way, fell less than one second before Record Time. Later Record Time is field 8, read the same '
                 'way; it was later than Record Time on every record read. What the app writes either field for was '
                 'not tested. File Size is field 7: on both records read it equalled, to the byte, the '
                 'size of the file at Local File in the tested extraction, and that file\'s modification time fell '
                 'between Record Time and Later Record Time. The episode is the '
                 'message at fields 2, 7 of the record: Episode Title, Audio URL, Episode ID and Feed URL are its '
                 'fields 1, 3, 11 and 27, Published is its field 7 read as seconds since 1970, Duration is its field '
                 '5 in seconds, also shown as h:mm:ss, and Show is field 1 of its field 20. Field 9 of the record '
                 'item (fields 2, 9) held the same show title on every record read. A row shows that the file names '
                 'this local file for this episode; whether the file is still present in shared storage is a '
                 'question for the file system, and the row does not show that the episode was played. Fields 1, 3 '
                 'and 4 of the record and 1 and 13 of the item hold small integers whose meaning was not established '
                 'and are not reported; fields 2, 8 and 2, 12 are image addresses. Android User is the user in the '
                 'path (0 for data/data, blank when the path names none); the file name carries no account. On the '
                 'Magnet CTF 2022 Android image Android User held one value on every row, because that image holds one Android user; '
                 'it is kept so that the rows of several users can be told apart. The '
                 'sibling file <account>progress in the same folder is reported by Google Quick Search Box - Podcast '
                 'Playback Progress. A file that cannot '
                 'be read as protobuf is named in the run log and gives no row.',
        "paths": ('*/com.google.android.googlequicksearchbox/files/velour/feature_data/wernicke_player/download_info',),
        "output_types": "standard",
        "artifact_icon": "download",
        "sample_data": {
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 2 rows",
        },
    },
    "quicksearch_podcast_queue": {
        "name": "Google Quick Search Box - Podcast Episode Queue",
        "description": "Entries of the Google app's per-account podcast episode queue file, in stored order, with "
                       "the episode title and duration where another podcast file of the app holds that episode.",
        "author": "@oceanite, @nabilasyalwani",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Read from files/podcasts/local_proto_storage/<account>_episode-queue in the Google app's data folder "
                 '(com.google.android.googlequicksearchbox). The app is closed source and no published schema for '
                 'this file was found, so the field numbers were read off the file itself with protoc --decode_raw '
                 'and are taken here directly from the protobuf wire format. The file holds one entry per repeated '
                 'field 1, and an entry stores only the feed address (field 2), a cluster identifier (field 3) and '
                 'the episode ID (field 4). Position is the entry\'s place among the entries of its file, counted '
                 'from 1. Field 2 of the file held the number of entries on the Magnet CTF 2022 Android image; it is logged when it '
                 'differs from the entries read, and field 3 of the file is not reported. Episode Title, Duration and '
                 'Show are filled by matching the episode ID to field 11 of an episode record in another podcast '
                 'file of the same app data folder: the episode in field 15 of a show in <account>_favorites, the '
                 'episode at fields 2, 7 of a record in files/velour/feature_data/wernicke_player/download_info, or '
                 'the episode in field 4 of files/podcasts/local_proto_storage/settings, or, when none of '
                 'those holds it, a row of the EpisodeDataCache database in cache/accounts/<number> whose request '
                 'stores the episode ID at fields 2, 1, 3, with the title, duration and show read from fields 1, 5 '
                 'and 20, 1 of the episode at fields 2, 1, 2 of its response (the row Google Quick Search Box - '
                 'Cached Podcast Episodes reports). Title '
                 'Found In names the file or cache the match came from, and they are blank when no file holds the episode. The settings file is '
                 'read only for this lookup: it also stores a show in field 3, and why the app keeps that show and '
                 'episode in it was not tested. Whether the app plays the queue in the stored order was not tested, '
                 'and an entry does not show that the episode was played. Account is the part of the file name '
                 'before _episode-queue. Android User is the user in the path (0 for data/data, blank when the path '
                 'names none). On the Magnet CTF 2022 Android image Account and Android User held one value on every row, because that image holds one '
                 'Google account and one Android user; they are kept so that the rows of several accounts or users '
                 'can be told apart. A file that cannot be read as protobuf is named in the run log '
                 'and gives no row. The Google Podcasts app (com.google.android.apps.podcasts) on the Magnet CTF 2022 Android image held notification, '
                 'work-manager and configuration files and no episode or show record, and is not read.',
        "paths": ('*/com.google.android.googlequicksearchbox/files/podcasts/local_proto_storage/*',
                  '*/com.google.android.googlequicksearchbox/files/velour/feature_data/wernicke_player/download_info',
                  '*/com.google.android.googlequicksearchbox/cache/accounts/*/SqliteKeyValueCache*.db*',
                  '*/com.google.android.googlequicksearchbox/files/AccountData.pb'),
        "output_types": ['html', 'tsv', 'lava'],
        "artifact_icon": "list-numbers",
        "sample_data": {
            "pixel3_a11": "Android 11 | 0 rows",
            "pixel3_a12": "Android 12 | 0 rows",
            "russell_pixel6a_a13": "Android 13 | 1 row",
        },
    },
    "quicksearch_podcast_progress": {
        "name": "Google Quick Search Box - Podcast Playback Progress",
        "description": "Entries of the Google app's per-account podcast player progress file: an episode ID, a "
                       "position in the episode and a time, with the episode title where another podcast file of "
                       "the app holds that episode.",
        "author": "@oceanite, @nabilasyalwani",
        "creation_date": "2026-12-14",
        "last_update_date": "2026-12-15",
        "requirements": "none",
        "category": "Device Activity",
        "notes": "Read from files/velour/feature_data/wernicke_player/<account>progress in the Google app's data "
                 'folder (com.google.android.googlequicksearchbox). The app is closed source and no published schema '
                 'for this file was found, so the field numbers were read off the file itself with protoc '
                 '--decode_raw and are taken here directly from the protobuf wire format. The file holds groups in '
                 'repeated field 1, one per show: field 4 of a group is a show message whose field 1 is the show '
                 'title, and its repeated field 2 holds the entries. An entry stores the episode ID in field 1, a '
                 'whole number in field 2, a time in milliseconds since 1970 in field 5 and a 32-bit float in field '
                 '6. Entry Time is field 5 shown in UTC. Position is field 2 read as milliseconds and shown as '
                 'h:mm:ss.mmm, so no part of the stored value is dropped. Stored Fraction is field 6, rounded to 4 places. '
                 'The reading of field 2 as a position in the episode rests on one check: for the one entry whose '
                 'episode duration is held by another podcast file, field 2 divided by that duration in milliseconds '
                 'differed from Stored Fraction by less than 0.001. The other entry stored a fraction of 1 and its '
                 'episode is held by no other file read. Field 3 of an entry held 1 on the entry whose fraction was '
                 '1 and 0 on the other; with two entries its meaning was not established and it is not reported. A '
                 'row shows that the file stores this position for the episode at Entry Time. Whether the episode '
                 'was played on this device, or the position synced from another device of the account, was not '
                 'tested. Field 1 of a group (a cluster identifier, repeated in the other podcast files) and field 3 '
                 'of the file, which held a time less than one second before the latest Entry Time, are not '
                 'reported. Episode Title, Episode Duration, Show and Title Found In are looked up by episode ID the '
                 'way Google Quick Search Box - Podcast Episode Queue describes; Show falls back to the title in the '
                 'group when no file holds the episode. Account is the part of the file name before progress. '
                 'Android User is the user in the path (0 for data/data, blank when the path names none). On the '
                 'Magnet CTF 2022 Android image Account and Android User held one value on every row, because that '
                 'image holds one '
                 'Google account and one Android user; they are kept so that the rows of several accounts or users '
                 'can be told apart. A file that cannot be read as protobuf is named in the run log and gives no '
                 'row.',
        "paths": ('*/com.google.android.googlequicksearchbox/files/velour/feature_data/wernicke_player/*',
                  '*/com.google.android.googlequicksearchbox/files/podcasts/local_proto_storage/*',
                  '*/com.google.android.googlequicksearchbox/cache/accounts/*/SqliteKeyValueCache*.db*',
                  '*/com.google.android.googlequicksearchbox/files/AccountData.pb'),
        "output_types": "standard",
        "artifact_icon": "player-play",
        "sample_data": {
            "pixel3_a11": "Android 11 | 125 rows",
            "pixel3_a12": "Android 12 | 18 rows",
            "russell_pixel6a_a13": "Android 13 | 4 rows",
        },
    },
}

import os
import struct

from scripts.artifacts.googleQuickSearchboxKeyValueCache import _EPISODES, _at, _rows, _seconds, _text_at
from scripts.artifacts.googleQuickSearchboxZeroPrefix import (
    _by_time, _first, _locate, _message, _ms, _read, _text, _wire_fields)
from scripts.artifacts.storagePathViews import unique_files
from scripts.ilapfuncs import artifact_processor, logfunc

_STORE = 'files/podcasts/local_proto_storage/'
_FAVORITES_SUFFIX = '_favorites'
_QUEUE_SUFFIX = '_episode-queue'
_SETTINGS = _STORE + 'settings'
_PLAYER = 'files/velour/feature_data/wernicke_player/'
_DOWNLOADS = _PLAYER + 'download_info'
_PROGRESS_SUFFIX = 'progress'

# The Google app is closed source, so the field numbers below were read off the files
# themselves with protoc --decode_raw:
#   <account>_favorites       3 show (repeated)
#   show                      1 title, 4 feed URL, 9 author, 10 website, 15 episode
#   <account>_episode-queue   1 entry (repeated), 2 entry count
#   queue entry               2 feed URL, 4 episode ID
#   settings                  4 episode
#   download_info             1 record (repeated)
#   download record           2 item, 6 local file, 7 stored size, 8 time in ms, 10 time in ms
#   download item             7 episode
#   episode                   1 title, 3 audio URL, 5 duration in seconds,
#                             7 published in seconds, 11 episode ID, 20 show, 27 feed URL
#   episode show (field 20)   1 title
#   <account>progress         1 group (repeated), 3 time in ms
#   progress group            2 entry (repeated), 4 show
#   progress entry            1 episode ID, 2 position in ms, 5 time in ms, 6 fraction (float)
_FAVORITES_FIELDS = {3}
_SHOW_FIELDS = {1, 4, 9, 10, 15}
_QUEUE_FIELDS = {1, 2}
_ENTRY_FIELDS = {2, 4}
_SETTINGS_FIELDS = {4}
_DOWNLOADS_FIELDS = {1}
_RECORD_FIELDS = {2, 6, 7, 8, 10}
_ITEM_FIELDS = {7}
_EPISODE_FIELDS = {1, 3, 5, 7, 11, 20, 27}
_EPISODE_SHOW_FIELDS = {1}
_PROGRESS_FIELDS = {1}
_GROUP_FIELDS = {2, 4}
_PROGRESS_ENTRY_FIELDS = {1, 2, 5, 6}


def _int(value):
    return value if isinstance(value, int) else ''


def _clock(value):
    """h:mm:ss for a whole number of seconds, blank otherwise."""
    if not isinstance(value, int) or value < 0:
        return ''
    hours, rest = divmod(value, 3600)
    minutes, seconds = divmod(rest, 60)
    return f'{hours}:{minutes:02d}:{seconds:02d}'


def _clock_ms(value):
    """h:mm:ss.mmm for a whole number of milliseconds, blank otherwise."""
    if not isinstance(value, int) or value < 0:
        return ''
    seconds, milliseconds = divmod(value, 1000)
    return f'{_clock(seconds)}.{milliseconds:03d}'


def _episode(raw):
    """The fields of one episode message as a dict, {} when it is not a message."""
    if not isinstance(raw, (bytes, bytearray)):
        return {}
    fields = _wire_fields(raw, _EPISODE_FIELDS)
    show = _message(fields, 20, _EPISODE_SHOW_FIELDS)
    duration = _first(fields, 5)
    return {
        'title': _text(_first(fields, 1)),
        'audio': _text(_first(fields, 3)),
        'duration': _int(duration),
        'clock': _clock(duration),
        'published': _seconds(_first(fields, 7)),
        'id': _text(_first(fields, 11)),
        'show': _text(_first(show, 1)),
        'feed': _text(_first(fields, 27)),
    }


def _favorites(data):
    """(show fields, episode dict) per show of a favorites file."""
    out = []
    for raw in _wire_fields(data, _FAVORITES_FIELDS).get(3, []):
        if not isinstance(raw, (bytes, bytearray)):
            continue
        show = _wire_fields(raw, _SHOW_FIELDS)
        episode = _episode(_first(show, 15))
        if episode and not episode['show']:
            episode['show'] = _text(_first(show, 1))
        out.append((show, episode))
    return out


def _downloads(data):
    """(record fields, episode dict) per record of download_info."""
    out = []
    for raw in _wire_fields(data, _DOWNLOADS_FIELDS).get(1, []):
        if not isinstance(raw, (bytes, bytearray)):
            continue
        record = _wire_fields(raw, _RECORD_FIELDS)
        item = _message(record, 2, _ITEM_FIELDS)
        out.append((record, _episode(_first(item, 7))))
    return out


def _queue(data):
    """(entries, stored count) of an episode-queue file; an entry is (feed URL, episode ID)."""
    fields = _wire_fields(data, _QUEUE_FIELDS)
    entries = []
    for raw in fields.get(1, []):
        if not isinstance(raw, (bytes, bytearray)):
            continue
        entry = _wire_fields(raw, _ENTRY_FIELDS)
        entries.append((_text(_first(entry, 2)), _text(_first(entry, 4))))
    return entries, _first(fields, 2)


def _float(value):
    """A 32-bit field read as a little-endian float, rounded to 4 places; blank otherwise."""
    if not isinstance(value, (bytes, bytearray)) or len(value) != 4:
        return ''
    return round(struct.unpack('<f', value)[0], 4)


def _progress(data):
    """One dict per entry of a progress file."""
    out = []
    for raw in _wire_fields(data, _PROGRESS_FIELDS).get(1, []):
        if not isinstance(raw, (bytes, bytearray)):
            continue
        group = _wire_fields(raw, _GROUP_FIELDS)
        show = _text(_first(_message(group, 4, _EPISODE_SHOW_FIELDS), 1))
        for entry_raw in group.get(2, []):
            if not isinstance(entry_raw, (bytes, bytearray)):
                continue
            entry = _wire_fields(entry_raw, _PROGRESS_ENTRY_FIELDS)
            position = _first(entry, 2)
            out.append({
                'id': _text(_first(entry, 1)),
                'clock': _clock_ms(position),
                'time': _ms(_first(entry, 5)),
                'fraction': _float(_first(entry, 6)),
                'show': show,
            })
    return out


def _settings_episode(data):
    return _episode(_first(_wire_fields(data, _SETTINGS_FIELDS), 4))


def _files(context):
    """One dict per podcast file of the Google app, with its kind and parsed content.

    kind is favorites, queue, settings, downloads or progress. A file that cannot be read as
    protobuf is logged and left out."""
    found = []
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        located = _locate(context, file_found)
        if located is None:
            continue
        container, user, tail = located
        account = ''
        if tail == _DOWNLOADS:
            kind, parse = 'downloads', _downloads
        elif tail == _SETTINGS:
            kind, parse = 'settings', _settings_episode
        elif tail.startswith(_STORE) and tail.endswith(_FAVORITES_SUFFIX):
            kind, parse = 'favorites', _favorites
            account = tail[len(_STORE):-len(_FAVORITES_SUFFIX)]
        elif (tail.startswith(_PLAYER) and tail.endswith(_PROGRESS_SUFFIX)
              and len(tail) > len(_PLAYER) + len(_PROGRESS_SUFFIX)):
            kind, parse = 'progress', _progress
            account = tail[len(_PLAYER):-len(_PROGRESS_SUFFIX)]
        elif tail.startswith(_STORE) and tail.endswith(_QUEUE_SUFFIX):
            kind, parse = 'queue', _queue
            account = tail[len(_STORE):-len(_QUEUE_SUFFIX)]
        else:
            continue
        if '/' in account:
            continue
        data = _read(file_found)
        if data is None:
            continue
        try:
            content = parse(data)
        except (IndexError, ValueError) as error:
            logfunc(f'Could not read the podcast file {file_found} as protobuf: {error}')
            continue
        found.append({
            'path': file_found,
            'tail': tail,
            'kind': kind,
            'container': container,
            'user': user,
            'account': account,
            'content': content,
        })
    return found


def _known(context, files, kind):
    """({container: {episode ID: (episode dict, where found)}}, EpisodeDataCache paths).

    Episode records of the podcast files of each app data folder, the first file kind
    found winning, then EpisodeDataCache rows for episode IDs no podcast file holds. The
    cache is read only when a file of `kind` is present."""
    known = {}
    for found in files:
        if found['kind'] == 'favorites':
            episodes = [episode for _show, episode in found['content']]
        elif found['kind'] == 'downloads':
            episodes = [episode for _record, episode in found['content']]
        elif found['kind'] == 'settings':
            episodes = [found['content']]
        else:
            continue
        by_id = known.setdefault(found['container'], {})
        for episode in episodes:
            if episode and episode['id'] and episode['id'] not in by_id:
                by_id[episode['id']] = (episode, found['tail'])

    cache_paths = []
    if any(found['kind'] == kind for found in files):
        cache_rows, cache_paths = _rows(context, lambda name: name == _EPISODES)
        for row in cache_rows:
            episode_id = _text_at(row['request'], (2, 1, 3))
            by_id = known.setdefault(row['container'], {})
            if not episode_id or episode_id in by_id:
                continue
            cached = _at(row['response'], (2, 1, 2))
            duration = _at(cached, (5,))
            by_id[episode_id] = ({
                'title': _text_at(cached, (1,)),
                'duration': _int(duration),
                'clock': _clock(duration),
                'show': _text_at(cached, (20, 1)),
            }, f"cache/accounts/{row['folder']}/{_EPISODES}")
    return known, cache_paths


def _lookup_paths(files, lookup_sources, cache_paths):
    """Paths of the files a lookup took a title from."""
    paths = [found['path'] for found in files
             if (found['container'], found['tail']) in lookup_sources]
    if any(tail.startswith('cache/') for _container, tail in lookup_sources):
        paths.extend(cache_paths)
    return paths


@artifact_processor
def quicksearch_podcast_library(context):
    data_headers = (
        ('Published', 'datetime'),
        'Show',
        'Author',
        'Episode Title',
        'Duration (seconds)',
        'Duration',
        'Episode ID',
        'Feed URL',
        'Audio URL',
        'Website',
        'Account',
        'Android User',
    )
    data_list, sources = [], []
    for found in _files(context):
        if found['kind'] != 'favorites':
            continue
        if found['content']:
            sources.append(found['path'])
        for show, episode in found['content']:
            data_list.append((
                episode.get('published', ''),
                _text(_first(show, 1)),
                _text(_first(show, 9)),
                episode.get('title', ''),
                episode.get('duration', ''),
                episode.get('clock', ''),
                episode.get('id', ''),
                _text(_first(show, 4)),
                episode.get('audio', ''),
                _text(_first(show, 10)),
                found['account'],
                found['user'],
            ))
    data_list.sort(key=_by_time)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def quicksearch_podcast_downloads(context):
    data_headers = (
        ('Record Time', 'datetime'),
        ('Later Record Time', 'datetime'),
        ('Published', 'datetime'),
        'Show',
        'Episode Title',
        'Duration (seconds)',
        'Duration',
        'Local File',
        'File Size',
        'Episode ID',
        'Feed URL',
        'Audio URL',
        'Android User',
    )
    data_list, sources = [], []
    for found in _files(context):
        if found['kind'] != 'downloads':
            continue
        if found['content']:
            sources.append(found['path'])
        for record, episode in found['content']:
            data_list.append((
                _ms(_first(record, 10)),
                _ms(_first(record, 8)),
                episode.get('published', ''),
                episode.get('show', ''),
                episode.get('title', ''),
                episode.get('duration', ''),
                episode.get('clock', ''),
                _text(_first(record, 6)),
                _int(_first(record, 7)),
                episode.get('id', ''),
                episode.get('feed', ''),
                episode.get('audio', ''),
                found['user'],
            ))
    data_list.sort(key=_by_time)
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def quicksearch_podcast_queue(context):
    data_headers = (
        'Position',
        'Episode Title',
        'Duration (seconds)',
        'Duration',
        'Show',
        'Episode ID',
        'Feed URL',
        'Title Found In',
        'Account',
        'Android User',
    )
    files = _files(context)
    known, cache_paths = _known(context, files, 'queue')

    data_list, sources, lookup_sources = [], [], set()
    for found in files:
        if found['kind'] != 'queue':
            continue
        entries, stored_count = found['content']
        if isinstance(stored_count, int) and stored_count != len(entries):
            logfunc(f"Podcast episode queue {found['path']}: field 2 holds {stored_count}, "
                    f'{len(entries)} entries were read.')
        if entries:
            sources.append(found['path'])
        by_id = known.get(found['container'], {})
        for position, (feed, episode_id) in enumerate(entries, start=1):
            episode, tail = by_id.get(episode_id, ({}, ''))
            if tail:
                lookup_sources.add((found['container'], tail))
            data_list.append((
                position,
                episode.get('title', ''),
                episode.get('duration', ''),
                episode.get('clock', ''),
                episode.get('show', ''),
                episode_id,
                feed,
                tail,
                found['account'],
                found['user'],
            ))
    sources.extend(_lookup_paths(files, lookup_sources, cache_paths))
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def quicksearch_podcast_progress(context):
    data_headers = (
        ('Entry Time', 'datetime'),
        'Episode Title',
        'Show',
        'Position',
        'Episode Duration',
        'Stored Fraction',
        'Episode ID',
        'Title Found In',
        'Account',
        'Android User',
    )
    files = _files(context)
    known, cache_paths = _known(context, files, 'progress')
    data_list, sources, lookup_sources = [], [], set()
    for found in files:
        if found['kind'] != 'progress':
            continue
        if found['content']:
            sources.append(found['path'])
        by_id = known.get(found['container'], {})
        for entry in found['content']:
            episode, tail = by_id.get(entry['id'], ({}, ''))
            if tail:
                lookup_sources.add((found['container'], tail))
            data_list.append((
                entry['time'],
                episode.get('title', ''),
                episode.get('show', '') or entry['show'],
                entry['clock'],
                episode.get('clock', ''),
                entry['fraction'],
                entry['id'],
                tail,
                found['account'],
                found['user'],
            ))
    sources.extend(_lookup_paths(files, lookup_sources, cache_paths))
    data_list.sort(key=_by_time)
    return data_headers, data_list, '\n'.join(sources)
