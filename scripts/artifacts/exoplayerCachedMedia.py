__artifacts_v2__ = {
    "exoplayerCachedMedia": {
        "name": "ExoPlayer - Rejoined Cached Media",
        "description": "Video and audio that Android apps cached through ExoPlayer: each cached item's "
                       "pieces joined in order up to the first missing one, a DASH or HLS stream's segments "
                       "joined in the order its cached manifest or playlist lists them, and a video put in one "
                       "file with its cached audio.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-26",
        "last_update_date": "2026-12-10",
        "requirements": "none",
        "category": "App Data Stores",
        "notes": (((("Read with the vendored exoprobe (scripts/vendor/exoprobe.py, "
                     "https://github.com/abrignoni/exoprobe) from the ExoPlayer SimpleCache folders the "
                     "extraction holds, whatever the app, found by their file names: pieces named "
                     "<id>.<position>.<time>.v3.exo, or the older <key>.<position>.<time>.v2.exo and "
                     ".v1.exo, which carry the key in the name. A v3 id is named by cached_content_index.exi "
                     "(its .bak copy first, as ExoPlayer's AtomicFile restores it) or by an "
                     "ExoPlayerCacheIndex<uid> table in exoplayer_internal.db matched through the cache's "
                     "<uid>.uid file (androidx/media 1.11.1, "
                     "libraries/datasource/src/main/java/androidx/media3/datasource/cache/SimpleCacheSpan.java "
                     "and CachedContentIndex.java); Key From says which. Key From can also read file names "
                     "(a v2 cache on the tested images; v1 is not exercised). When no index names the id, "
                     "Key is empty, the item is still joined, and Key From reads no index found or index "
                     "encrypted, followed by no entry for this id. No index found also covers an index file "
                     "that was found and could not be read. Index encrypted was on no reported row of the "
                     "tested images. Key (as stored) is the cache key: the key the app set for the request, "
                     "or the address fetched when it set none (CacheKeyFactory.DEFAULT, CacheKeyFactory.java "
                     "in the same release and folder). A v2 cache escapes the key in the file name with %xx, "
                     "and Key shows it unescaped. No v2 key on the tested images held an escape, so this is "
                     "not exercised. On a joined stream or a combined file, Key is the cache key of the DASH "
                     "manifest or HLS playlist that listed it (the master playlist when one is cached), and "
                     "Key From names that cache item. Pieces are joined from position 0 up to the first gap. "
                     "For a single cached item, State is complete when the joined bytes reach the length the "
                     "index recorded (exo_len), partial when they fall short with no gap, stops at a gap "
                     "when a piece is missing or would pass 2 GiB, and length not recorded when no length is "
                     "recorded and there is no gap, so whether such a file is whole is not established. For "
                     "a cache whose keys come from file names exoprobe reads no index, so no length is "
                     "recorded. No index file was found beside those caches on the tested images. For a "
                     "joined DASH or HLS stream, State is complete when every listed segment was joined and "
                     "partial otherwise. State is blank on a combined file. An item with no piece at "
                     "position 0 is not reported. A DASH or HLS stream is joined only from a cached manifest "
                     "or playlist: its initialization segment, then its segments in the listed order up to "
                     "the first one missing or incomplete; its segments are not reported again one by one. "
                     "Every HLS URI is resolved against the playlist's cache key. ExoPlayer resolves each "
                     "URI against the playlist's base address (HlsMediaChunk.java lines 115 and 145, under "
                     "libraries/exoplayer_hls/src/main/java/androidx/media3/exoplayer/hls in the same "
                     "release). The cache key equals that address only when the playlist was not redirected "
                     "and the app set no cache key of its own. Otherwise a relative URI can resolve to a "
                     "different address, and a segment that is not matched ends the join. An HLS playlist "
                     "with encrypted segments or byte ranges is not joined, and one with no initialization "
                     "segment only when its first cached segment opens as an MPEG transport stream, so a "
                     "subtitles playlist (WebVTT) is not. A DASH representation its manifest describes with "
                     "a SegmentTemplate is not joined; none of the 112 cached manifests on the ten tested "
                     "images had one. A fragmented MP4 or WebM media segment that is joined into no stream "
                     "is not reported, since it matches no signature on its own. An MPEG transport stream "
                     "item matches a signature and is reported as its own row when no joined stream took it "
                     "in (4 rows). On russell_a14 there were 29 (20 from Photos, 6 from Spotify, 3 from "
                     "Maps): Photos keyed its segments with its own cache keys, which the addresses in its "
                     "cached manifests do not match; Spotify had no cached manifest; and the 3 Maps segments "
                     "were incomplete (partial). A DASH video is also written as one file with every cached "
                     "audio stream its manifest lists. An HLS video whose initialization segment declares a "
                     "video track only is written with the cached audio renditions of the AUDIO group its "
                     "master playlist gives it, or with every cached audio-only stream of that master "
                     "playlist when it names no group; an HLS video with no initialization segment is not "
                     "combined. Each audio stream becomes one track, in the listed order, only the first "
                     "enabled when there are several. No sample is re-encoded, and that combined file takes "
                     "the place of its silent video and its audio in this table. Audio Tracks is filled only "
                     "for a combined file and gives, for each track, its language as the manifest or master "
                     "playlist writes it (or says it gives none), its declared bit rate when there is one, "
                     "and its joined and listed segment counts for a stream. No combined file on the tested "
                     "images had a language, so that part is not exercised. A whole-file video a manifest "
                     "lists is combined the same way with each whole-file audio that manifest lists, when "
                     "each was joined with no gap and does not fall short of a recorded length. A file with "
                     "no recorded length counts as usable, so such a combined file is not established to be "
                     "whole. An audio file with a gap or a shortfall is left out. A single cached item is "
                     "reported only when its first bytes match one of exoprobe's signatures: MP4 (an ftyp "
                     "box first), WebM, FLV and MPEG transport stream as video, JPEG, PNG, GIF and WebP as "
                     "image (no image was found on the tested images). An MP4 whose only track is sound is "
                     "audio; any other MP4, and every WebM, is video. There is no signature for MP3, Ogg, "
                     "AAC, FLAC or WAV, so audio in those formats is not reported. Manifests, playlists and "
                     "all other content are not reported. A signature match does not show the file plays. "
                     "Only 3 rows come from Snapchat, whose own artifact reports 800 cache entries on the "
                     "same images; on russell_a14 all 105 of its joined items matched none of those "
                     "signatures. When the joined bytes of an MP4 hold a movie header that declares "
                     "fragments and no fragment after it, What says the file is an initialization segment "
                     "and no media is offered, since the joined file holds no samples (50 rows). On 43 of "
                     "the 50 rows every piece was joined. On 7 the join stopped at a gap with pieces left "
                     "out, so the item can be the start of a larger file; State and Pieces Joined show "
                     "which. When the joined bytes of a WebM file hold a Segment with no Cluster element, "
                     "the element that carries the frames, What says it is a WebM header on its own and no "
                     "media is offered (12 rows). On 4 of them the join stopped at a gap with pieces left "
                     "out, so the item can be the start of a larger file. exoprobe walks the element headers "
                     "for this. A byte search for the Cluster ID is not used, since the same four bytes can "
                     "occur as data: on 4 of the 12 files (galaxys10_a10) they sit inside the header's "
                     "SeekHead. For an MP4, What also says when the file stops inside its last box (51 "
                     "rows). Other formats are not checked for this, and an MP4 that ends on a box boundary "
                     "with later fragments missing is not flagged. Last Touched is the latest time in the "
                     "names of the pieces joined, on the device clock: when ExoPlayer wrote a piece, or read "
                     "it again where the app's evictor asks for that and the cache keeps no file index. This "
                     "is the androidx 1.11.1 behaviour; whether the code that wrote a v2 cache (154 rows, "
                     "Instagram and Facebook) does the same is not established. A cache with a file index, "
                     "an ExoPlayerCacheFileMetadata<uid> table in exoplayer_internal.db, records those later "
                     "reads there and leaves the name alone (SimpleCache.touchSpan, line 637 of "
                     "SimpleCache.java in the same release and folder; the table is written by "
                     "CacheFileMetadataIndex.java in the same folder, on each new piece and each touch). "
                     "Last Touch Recorded is the latest time that table holds for the pieces joined, also on "
                     "the device clock, and is empty when it holds none of them. The table is the one the "
                     "cache's <uid>.uid file names; when no .uid file was found, it is the table or tables "
                     "in the same app's exoplayer_internal.db whose rows name at least one of the cache's "
                     "piece files exactly, and What says so. The database a time came from is listed in this "
                     "artifact's source paths. Where an extraction holds several copies of that database, "
                     "the copy in the cache's own package folder is used; otherwise the copies have to "
                     "agree, or no time is given. Only the pieces the join used count. On the 10 tested "
                     "images, 206 rows have a Last Touch Recorded and on 100 of them it is later than Last "
                     "Touched, by up to 17.9 days (com.apple.android.music on pixel3_a12, matched by piece "
                     "file name). Neither time establishes when the item was last viewed. "
                     "/mnt/pass_through/<n>/emulated/<user>/ is read as the same folder as "
                     "/data/media/<user>/: on the three tested images carrying both (cookbook_a11, "
                     "russell_a14, russell_pixel6a_a13), all 1,631 ExoPlayer files had the same name, size "
                     "and CRC in each; where the two differ the larger copy is read, which no pair on the "
                     "tested images exercised. Different keys can hold identical bytes (a video cached under "
                     "two addresses, for example), and each is its own row showing the same media: 32 rows "
                     "repeat a media file an earlier row shows. The joined files shown here are also kept in "
                     "the report's _ExoPlayer Rejoined folder. A joined .mp4 whose bytes open with an ftyp "
                     "box is offered as video/mp4 whatever its brand. A joined file larger than 1 GiB "
                     "(1,073,741,824 bytes) is listed with no media in its row and is found in that folder; "
                     "What says so on that row. No joined file on the tested images was larger (the largest "
                     "was 22,511,705 bytes), so this branch is not exercised on real data. Kind can hold one "
                     "value on an image whose caches hold one kind of item: it was video on every row of "
                     "cookbook_a11 and pixel3_a11. On the 10 tested images, 625 rows from 19 apps. ffmpeg "
                     "9.0.1 decoded all 44 combined files (41 DASH, 3 HLS), all 24 other joined streams, and "
                     "every other MP4 video that is neither cut nor an initialization segment without error. "
                     "It reported errors on 38 of the 47 cut MP4 videos, 20 of the 28 WebM videos offered as "
                     "media, 1 of 16 MPEG transport streams, and 26 of the 98 audio files offered as media, "
                     "22 of them xHE-AAC and the other 4 cut. Every combined file on the tested images "
                     "carried one audio track, so several audio tracks are not exercised on the tested "
                     "images. The Grok and Pinterest artifacts show their caches' pieces themselves. The "
                     "Twitter, Instagram and Reddit artifacts report the cache entries and show a file from "
                     "this table on a row exactly one playable file matches.")))),
        "paths": ('*.exo', '*/cached_content_index.exi*', '*.uid', '*/exoplayer_internal.db*'),
        "output_types": "standard",
        "artifact_icon": "film",
        "sample_data": {
            "anne_a15": "Android 15 | 40 rows",
            "cookbook_a11": "Android 11 | 14 rows",
            "galaxys10_a10": "Android 10 | 100 rows",
            "pixel3_a11": "Android 11 | 56 rows",
            "pixel3_a12": "Android 12 | 29 rows",
            "pixel7a_a14": "Android 14 | 55 rows",
            "russell_a14": "Android 14 | 136 rows",
            "russell_pixel6a_a13": "Android 13 | 97 rows",
            "samsungs20_a13": "Android 13 | 90 rows",
            "sharon_a14": "Android 14 | 8 rows",
        },
    },
}

import hashlib
import os
import re
from datetime import datetime, timezone
from pathlib import Path

from scripts.ilapfuncs import artifact_processor, check_in_embedded_media, logfunc
from scripts.artifacts.storagePathViews import unique_files
from scripts.vendor import exoprobe

OUT_FOLDER = '_ExoPlayer Rejoined'
MEDIA_KINDS = ('video', 'audio', 'image')
# A joined file is handed to the report as bytes, so one larger than this is reported
# without inline media rather than read into memory.
MAX_MEDIA_BYTES = 1024 ** 3
# The report's own matcher leaves out MP4 brands such as iso5 (DASH); .mp4 is forced
# only on bytes that open with an ftyp box (media_ref checks).
_FORCE_TYPE = {'.m4a': 'audio/mp4', '.ts': 'video/mp2t', '.mp4': 'video/mp4'}

# (report output folder, cache folder) -> records, so a cache is rejoined once per run
# however many artifacts read it
_REJOINED = {}


# /mnt/pass_through/<viewer>/emulated/<user>/ is another view of /data/media/<user>/: on the
# tested images with a second Android user, both carried the same names (2,313 and 4,372
# files) and all but one or two the same size and CRC.
_PASS_THROUGH = re.compile(r'(^|/)mnt/pass_through/\d+/emulated/(\d+)/')


def _cache_files(context):
    """(evidence path, staged path) for every ExoPlayer cache file this artifact found. A
    pass-through file whose /data/media counterpart was also found is read once, under the
    /data/media name, from whichever copy is larger."""
    found = {}
    for file_found in unique_files(context):
        file_found = str(file_found)
        if os.path.isdir(file_found) or not exoprobe.is_cache_name(file_found):
            continue
        found[context.get_relative_path(file_found).replace('\\', '/')] = file_found
    pairs = {}
    for logical, real in found.items():
        folded = _PASS_THROUGH.sub(r'\1data/media/\2/', logical)
        if folded == logical or folded not in found:
            pairs.setdefault(logical, real)
            continue
        pairs[folded] = max((real, found[folded]), key=_size)
    return list(pairs.items())


def _size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return -1


def rejoined_records(context):
    """exoprobe's records for every cache among this artifact's files, each with ``path``
    (the joined file), ``anchor`` (the staged first piece it starts with) and
    ``sources`` (the index files it was named by)."""
    pairs = _cache_files(context)
    real = dict(pairs)
    dbs = [r for logical, r in pairs if exoprobe.basename(logical) == exoprobe.DB_NAME]
    out_base = Path(context.get_report_folder()).parents[1] / OUT_FOLDER
    records = []
    for cache in exoprobe.group_caches(pairs):
        key = (str(out_base), cache.root)
        if key not in _REJOINED:
            tag = hashlib.sha1(cache.root.encode('utf-8', 'surrogatepass')).hexdigest()[:10]
            folder = out_base / tag
            recs = exoprobe.rejoin(cache, folder)
            index = [r for logical, r in cache.index_files if cache.index_from == exoprobe.basename(logical)]
            if cache.index_from.startswith(exoprobe.DB_NAME):
                app = exoprobe.app_folder(cache.root)
                index += [d for d in dbs if exoprobe.app_folder(context.get_relative_path(d)) == app]
            # the database copy a Last Touch Recorded time came from
            index += [real[t] for t in getattr(cache, 'touch_dbs', []) if t in real and real[t] not in index]
            for rec in recs:
                if rec.get('file'):
                    rec['path'] = folder / rec['file']
                starts = [p for p in cache.items.get(rec['item'], []) if p.position == 0]
                if starts:
                    rec['anchor'] = real.get(max(starts, key=lambda p: p.timestamp).tag)
                rec['sources'] = index
            # only the media the report shows is kept; the rest (manifests, playlists,
            # content no signature names, and the streams a combined file already
            # carries) is deleted again, so the folder holds what the table points to
            keep = {r['path'] for r in shown(recs)}
            for rec in recs:
                if rec.get('path') and rec['path'] not in keep:
                    try:
                        rec['path'].unlink()
                    except OSError:
                        pass
            _REJOINED[key] = recs
        records += _REJOINED[key]
    return records


def shown(records):
    """The written media records, leaving out a stream or file that went into a combined
    file, since the combined file carries it."""
    inside = set()
    for rec in records:
        if rec['status'] == 'written' and rec.get('combined'):
            folder = rec['path'].parent
            inside.add(folder / rec['combined']['video'])
            inside.update(folder / t['file'] for t in rec['combined']['audio_tracks'])
    return [r for r in records if r['status'] == 'written' and r.get('kind') in MEDIA_KINDS
            and r['path'] not in inside]


def _layout(rec):
    if 'layout' not in rec:
        rec['layout'] = exoprobe.mp4_layout(rec['path']) if rec.get('path') else None
    return rec['layout']


def _webm_header_only(rec):
    """A WebM file whose Segment holds no Cluster, so no frames: a header cached alone."""
    if 'webm' not in rec:
        path = rec.get('path')
        rec['webm'] = exoprobe.webm_layout(path) if path and Path(path).suffix == '.webm' else None
    return bool(rec['webm'] and not rec['webm']['cluster'])


def _init_only(rec):
    layout = _layout(rec)
    return bool(layout and layout['moov'] and layout['mvex'] and not layout['moof']) \
        or _webm_header_only(rec)


def shows_media(rec):
    """True when media_ref would offer this record inline: a joined file that is not an
    initialization segment on its own."""
    return bool(rec.get('path') and rec.get('anchor')) and not _init_only(rec)


def _over_limit(rec):
    """True when the joined file is larger than MAX_MEDIA_BYTES, so media_ref leaves it out."""
    try:
        return os.path.getsize(rec['path']) > MAX_MEDIA_BYTES
    except (KeyError, TypeError, OSError):
        return False


def media_ref(rec):
    """The joined file checked in as media, attributed to the piece it starts with. An
    initialization segment on its own holds no samples, so it is not offered as media."""
    path = rec.get('path')
    if not path or not rec.get('anchor') or _init_only(rec):
        return ''
    try:
        if os.path.getsize(path) > MAX_MEDIA_BYTES:
            logfunc(f'ExoPlayer: {rec["file"]} is larger than {MAX_MEDIA_BYTES:,} bytes and is not shown inline')
            return ''
        data = Path(path).read_bytes()
    except OSError as error:
        logfunc(f'ExoPlayer: could not read {rec.get("file")}: {error}')
        return ''
    force = _FORCE_TYPE.get(Path(path).suffix)
    if force == 'video/mp4' and data[4:8] != b'ftyp':
        force = None                       # the name says MP4 but the bytes do not
    return check_in_embedded_media(rec['anchor'], data, f"{Path(path).parent.name}_{rec['file']}",
                                   force_type=force) or ''


def _utc(ms):
    try:
        return datetime.fromtimestamp(int(ms) / 1000, timezone.utc)
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _what(rec):
    return _shape(rec) + _cut(rec) + _not_shown(rec) + _touch_by_name(rec)


def _touch_by_name(rec):
    if rec.get('last_touch_recorded_ms') is not None and 'matched by piece file name' in (rec.get('touch_from') or ''):
        return ', touch time matched to the file index by piece file name (no .uid file)'
    return ''


def _not_shown(rec):
    if rec.get('anchor') and not _init_only(rec) and _over_limit(rec):
        return (f', larger than {MAX_MEDIA_BYTES:,} bytes: not shown in this row, '
                f'kept in the report\'s {OUT_FOLDER} folder')
    return ''


def _cut(rec):
    layout = _layout(rec)
    return ', the file stops inside its last box' if layout and layout['cut'] else ''


def _shape(rec):
    if _webm_header_only(rec):
        return 'a WebM header on its own: it describes the stream and holds no Cluster, so no frames'
    if _init_only(rec):
        return 'an initialization segment on its own: it describes the track and holds no samples'
    if rec.get('combined'):
        fmt = 'HLS' if rec.get('key_from', '').startswith('HLS') else 'DASH'
        return f"{fmt} video with {len(rec['combined']['audio_tracks'])} audio track(s)"
    if rec.get('stream'):
        d = rec['stream']
        return f"{d['format']} {rec['kind']} stream, {d['segments_joined']} of {d['segments_listed']} listed segments"
    if rec.get('manifest_key'):
        return 'cached item, a whole stream a DASH manifest lists'
    return 'cached item'


def _tracks(rec):
    out = []
    for n, t in enumerate((rec.get('combined') or {}).get('audio_tracks', []), 1):
        bits = [f"language {t['lang']} (as the manifest gives it)" if t.get('lang') else 'no language in the manifest']
        if str(t.get('bandwidth') or '').isdigit():
            bits.append(f"{int(t['bandwidth']):,} bit/s")
        if t.get('segments'):
            bits.append(f"segments {t['segments']}")
        out.append(f"{n}: " + ', '.join(bits))
    return '; '.join(out)


@artifact_processor
def exoplayerCachedMedia(context):
    data_headers = (
        ('Last Touched', 'datetime'),
        ('Last Touch Recorded', 'datetime'),
        ('Media', 'media'),
        'App',
        'Kind',
        'What',
        'State',
        'Bytes',
        'Length Recorded',
        'Pieces Joined',
        'Audio Tracks',
        'Key (as stored)',
        'Key From',
        'Cache Folder',
    )
    data_list = []
    sources = []
    records = rejoined_records(context)
    for rec in shown(records):
        pieces = f"{rec['pieces_joined']} of {rec['pieces_total']}" if 'pieces_joined' in rec else ''
        data_list.append((
            _utc(rec.get('last_touched_ms')),
            _utc(rec.get('last_touch_recorded_ms')),
            media_ref(rec),
            rec.get('app_folder') or '',
            rec['kind'],
            _what(rec),
            rec.get('state', ''),
            rec.get('bytes', ''),
            rec.get('length_recorded', '') if rec.get('length_recorded') is not None else '',
            pieces,
            _tracks(rec),
            rec.get('key') or '',
            rec.get('key_from') or '',
            rec.get('cache_folder') or '',
        ))
        for p in [*rec.get('sources', []), rec.get('anchor')]:
            if p and p not in sources:
                sources.append(p)
    data_list.sort(key=lambda row: str(row[0]))
    written = sum(r['status'] == 'written' for r in records)
    logfunc(f'ExoPlayer: {len(records)} cache record(s), {written} file(s) written, {len(data_list)} shown')
    return data_headers, data_list, '\n'.join(context.get_relative_path(p) for p in sources)
