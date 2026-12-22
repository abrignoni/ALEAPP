__artifacts_v2__ = {
    "chromiumCacheEntries": {
        "name": "Chromium Browsers - HTTP Cache Entries",
        "description": "The URLs held in a Chromium browser's HTTP disk cache, with the time Chromium recorded for "
                       "each response (when it was received, or when the entry was last revalidated), the time the "
                       "entry was last used, the cached body when its bytes are a picture, video or audio, the "
                       "remote IP address and port stored with the response, the HTTP status, content type and "
                       "length the server returned, and the size of the cached body.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Read from the Simple Cache entry files (<16 hex digits>_0 and _1) under a browser's "
                 "cache/Cache/Cache_Data folder, or directly under cache/Cache where a browser kept them there "
                 "(Chrome on galaxys10_a10, pixel3_a11 and pixel3_a12, Edge and Opera on the two pixel3 "
                 "images, and Brave on pixel3_a12), and under cache/WebView/<profile>/HTTP Cache/Cache_Data "
                 "for DuckDuckGo, which renders pages in a WebView. On the tested images the cache/Cache "
                 "layouts, with or without Cache_Data, were used by Chrome, Samsung Internet, Brave, Edge and, "
                 "spelled cache/cache, Opera. A cache under another app's cache/WebView folder is not read "
                 "here. The three images with entries directly under cache/Cache give 7,972 entries, all with "
                 "entry version 5 and an index of version 9 listing as many entries as the folder holds; none "
                 "was skipped, one had response info that did not read, and 4 gzip bodies did not decode. "
                 "Unless a sentence names its image, the counts below are from 27 images, 22 of which held "
                 "entries, 168,155 in all. The file layout is Chromium's: a SimpleFileHeader (magic "
                 "0xfcfb6d1ba7725c30, version, key length, key hash), the key, stream 1, an EOF record, stream "
                 "0, an optional SHA-256 of the key and a second EOF record (magic 0xf4fa6f45970d41d8, flags, "
                 "CRC, stream size); the _1 file holds stream 2 behind the same header. Reference: Chromium, "
                 "net/disk_cache/simple/simple_entry_format.h at commit "
                 "5babd82a3403ae4c580afc34df4c677d70779b52. Stream 0 is the pickled HttpResponseInfo: flags, "
                 "an extra-flags word when flag bit 31 is set, request time and response time as microseconds "
                 "since 1601-01-01 UTC, an original response time when extra-flag bit 2 is set, then the raw "
                 "response headers separated by NUL. Reference: net/http/http_response_info.cc "
                 "(InitFromPickle) and net/http/http_response_headers.cc at the same commit; base/time/time.h "
                 "for the epoch. Response Time and Request Time are those two values rendered in UTC; they and "
                 "the header columns are blank on an entry whose stream 0 is empty, 37 of the 168,155 entries. "
                 "Last Used comes from the folder's index-dir/the-real-index, which lists each entry hash with "
                 "its last used time and size (net/disk_cache/simple/simple_index_file.cc and simple_index.cc, "
                 "version 9 on every tested index); it is blank when the folder has no index (19,653 entries, "
                 "all in one Chrome cache on russell_a14 whose index-dir was empty) or when the index does not "
                 "list the entry (none on these images). It is also blank when the index stores 0 for the "
                 "entry; no tested entry did. 4 entry files were skipped, each because it did not end with an "
                 "EOF record; the run log names every skipped file with its reason and gives a count per "
                 "reason. The key is credential_key/post_key/[isolation_key]url; when the third part starts "
                 "with _dk_ the URL is the text after its last space and the text before it, shown as "
                 "Isolation Key, is the _dk_ marker, any subframe or cross-site prefix Chromium added and the "
                 "network isolation key, kept together as stored (net/http/http_cache.cc, GenerateCacheKey). "
                 "URL and Isolation Key are read that way and Cache Key is the whole key as stored. HTTP "
                 "Status, Content Type, Content Length, Date and Last-Modified come from the response's stored "
                 "status line and the first header of each name, with surrounding whitespace trimmed, blank "
                 "where the header is absent. Body Bytes is the stream 1 size plus the stream 2 size when a _1 "
                 "file is present. The stream 1 size is the length between the key and the stream 1 EOF "
                 "record, the way Chromium computes it "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/net/disk_cache/simple/simple_synchronous_entry.cc#L1890-L1898), "
                 "not the size field of that record, which newer Chromium writes as 0 "
                 "(https://github.com/chromium/chromium/blob/73f28aa626142b4fa2c04ba8987d029b5b15cf0f/net/disk_cache/simple/simple_synchronous_entry.cc#L124-L126). "
                 "Earlier versions of this artifact read that field, so on 9 of the images 13,602 entries "
                 "showed too small a Body Bytes, and 5,023 of them showed no Cached Media although the body is "
                 "a picture, video or audio. Entry Version is the header's version field as stored, 5 on every "
                 "tested entry. Response Time is the response_time value Chromium pickled with the entry's "
                 "response headers. For a cached response Chromium describes request time and response time as "
                 "the last time the entry was validated "
                 "(https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/http/http_response_info.h#L163-L169); "
                 "the original response time stored beside them on some entries is not reported here. An entry "
                 "does not by itself show that a page was displayed, and the cache is not a browsing history: "
                 "an absent URL is not evidence it was never fetched. After the headers the pickle holds, each "
                 "only when its flag bit is set, the certificate chain, the certificate status, the security "
                 "bits, the SSL connection status, signed certificate timestamps and vary data, then the "
                 "address of the socket that fetched the response and its port "
                 "(https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/http/http_response_info.cc#L217-L278, "
                 "written at #L540-L541). Chromium describes that address as the remote address of the socket "
                 "which fetched the resource "
                 "(https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/http/http_response_info.h#L143-L150); "
                 "whether it was the origin server or a proxy is not established from the entry. Remote IP is "
                 "that address as stored and Remote Port its port. Vary data is stepped over in the two "
                 "layouts HttpVaryData::InitFromPickle accepts, a hash type and a digest, or a 16-byte digest "
                 "alone "
                 "(https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/http/http_vary_data.cc#L125-L188). "
                 "The choice between them is this module's own rule: a first value that is not a hash type, or "
                 "a typed read that leaves no address after it, is read as the 16-byte form. An entry with "
                 "signed certificate timestamps stored is not read past them, and its Remote IP and Remote "
                 "Port are blank; the run log counts the entries whose address was not read, with the reason. "
                 "Leaf Certificate SHA-256 is the SHA-256 of the first certificate of the stored chain, which "
                 "Chromium takes as the certificate and the rest as its intermediates "
                 "(https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/cert/x509_certificate.cc#L194-L211); "
                 "the certificate itself is not decoded here. Unused Since Prefetch is Yes when flag bit 21 is "
                 "set: Chromium describes it as an entry originally fetched for a prefetch and not used since, "
                 "and flips it when a prefetch request uses an entry that has it unset or a request that is "
                 "not a prefetch uses one that has it set "
                 "(https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/http/http_response_info.h#L124-L126, "
                 "https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/http/http_cache_transaction.cc#L1813-L1821). "
                 "Truncated is Yes when flag bit 12 is set, which Chromium describes as the request having "
                 "been cancelled before completion "
                 "(https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/http/http_response_info.cc#L74-L75); "
                 "such a body can be incomplete. Cached Media is the stream 1 body when its leading bytes are "
                 "a picture, video or audio signature the type sniffer knows, an SVG document (its root "
                 "element is svg) with Content Type image/svg+xml, or an MPEG transport stream with Content "
                 "Type video/mp2t whose packets start with the 0x47 sync byte; a Content Type alone does not "
                 "make a body media. A body stored zstd-compressed on disk (extra flag bit 4, "
                 "https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/http/http_response_info.cc#L158-L160) "
                 "is decompressed first, a branch the unit tests and the corpus runs below did not show "
                 "exercised, and a Content-Encoding of exactly gzip, deflate, br or zstd is then undone; any "
                 "other value leaves the body as stored. zstd is decoded only on Python 3.14 or later, whose "
                 "decoder can stop at a size limit. Decoding stops at 128 MiB or after 64 gzip members, and a "
                 "body that would go past either is kept as stored and counted in the run log. A body that "
                 "does not decode is kept as stored and counted in the run log, and it is shown only if it "
                 "still meets the Cached Media rule. Sparse _s files "
                 "(https://github.com/chromium/chromium/blob/b58e1c55fc891d91f5ea7566a26c6cb4064a2e1b/net/disk_cache/simple/simple_util.cc#L77-L80) "
                 "are not read here, so a body Chromium stored as ranges is not shown. On pixel7a_a14 (Chrome, "
                 "Brave, DuckDuckGo, Edge and Opera, 6,737 entries) Remote IP was filled on every entry, 6,454 "
                 "IPv4 and 283 IPv6, Remote Port was 443 on 6,731 and 80 on 6, and Leaf Certificate SHA-256 "
                 "was filled on 6,731. Cached Media was shown on 2,219 entries: 2,085 of the 2,359 with an "
                 "image Content Type (the other 274 have an empty body), 129 of the 136 video, 3 application "
                 "and 2 with no Content Type; on those 2,219 the HTTP status was 200 or 404, and where "
                 "Content-Length is stored it equals Body Bytes. 3 bodies did not decode (2 br, 1 gzip) and "
                 "were kept as stored. One entry carried Unused Since Prefetch and none Truncated. On "
                 "cookbook_a11 (Samsung Internet, 1,254 entries) Remote IP and Leaf Certificate SHA-256 were "
                 "filled on every entry, Cached Media was shown on 366; its 50 video/MP2T bodies do not start "
                 "with the 0x47 sync byte and are not shown, and one image/webp entry carried Truncated with "
                 "4,233 stored bytes against a Content-Length of 11,538; none carried Unused Since Prefetch. "
                 "On russell_a14 (Chrome, 19,653 entries) Remote IP was filled on 19,646 and Leaf Certificate "
                 "SHA-256 on 19,640; the 7 entries with no Remote IP have no response info that reads, and "
                 "their times and headers are blank too. Cached Media was shown on 6,513, 93 entries carried "
                 "Unused Since Prefetch, and one image/jpeg entry carried Truncated with 25,797 stored bytes "
                 "against a Content-Length of 34,686. The pickle holds the response's headers and no request "
                 "header in readable form, so the page that requested a resource (its Referer) is not recorded "
                 "here. On emu_a16_chrome_cache_known_20261209, Chrome 133.0.6943.137 on an Android 16 "
                 "emulator loaded two pages with four images from a server that logged each request, in two "
                 "rounds, the second starting about 83 seconds after the last request of the first (the second "
                 "round from the cache, with no request reaching the server), and one image was saved with "
                 "Download image. Its 7 entries for that server matched the log: URL, HTTP Status, Content "
                 "Type and Body Bytes on all 7; Remote IP 10.0.2.2 and Remote Port 8765, the server as the "
                 "emulator reaches it; Request Time 0.013 to 0.015 seconds before the logged time, and "
                 "Response Time within 0.013 seconds of it on 6 and 0.49 seconds after it on one page. Leaf "
                 "Certificate SHA-256 was blank on all 7, which were plain HTTP. Cached Media was shown for "
                 "the 4 images, each with the sha256 the server logged for the body it sent. On the 6 entries "
                 "the second round used, Last Used fell between the second of the action that used it and 2 "
                 "seconds later, the saved image's in the second Download image was tapped; the favicon entry "
                 "kept a first-round Last Used. Checked outside the artifact, the saved file in Download had "
                 "the same sha256 as its Cached Media body. Android User is the user in the path (0 for "
                 "data/data) and is blank for a file outside an app data folder.",
        "paths": ('*/cache/[Cc]ache/Cache_Data/*',
                  '*/cache/[Cc]ache/[0-9a-f]*_[01]',
                  '*/cache/[Cc]ache/index-dir/the-real-index',
                  '*/com.duckduckgo.mobile.android/cache/WebView/*/HTTP Cache/Cache_Data/*'),
        "output_types": "standard",
        "artifact_icon": "globe",
        "sample_data": {
            "adams_ss134dl_a03s_logical": "0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "anne_a15": "Android 15 | 22696 rows",
            "cookbook_a11": "Android 11 | 1254 rows",
            "df020_mavic_pro_android": "0 rows",
            "emu_a15_oss_v1": "Android 15 | 0 rows",
            "emu_a15_oss_v2": "Android 15 | 0 rows",
            "emu_a15_oss_v3": "Android 15 | 38 rows",
            "emu_a15_oss_v4": "Android 15 | 38 rows",
            "emu_a15_oss_v5": "Android 15 | 309 rows",
            "emu_a15_oss_v6": "Android 15 | 224 rows",
            "emu_a15_oss_v7": "Android 15 | 137 rows",
            "emu_a15_oss_v8": "Android 15 | 69 rows",
            "emu_a15_oss_v9": "Android 15 | 69 rows",
            "emu_a16_chrome_cache_known_20261209": "Android 16, Chrome 133.0.6943.137 | 25 rows",
            "falken_a326u_a13": "Android 13 | 1013 rows",
            "galaxys10_a10": "Android 10 | 847 rows",
            "hc_pixel8pro_a16": "Android 16 | 4879 rows",
            "hc_pixel8pro_a17": "Android 17 | 5047 rows",
            "hc_pixel8pro_a17_ail": "0 rows",
            "kevin_pocox7_a15": "Android 15 | 39865 rows",
            "pixel3_a11": "Android 11 | 2044 rows",
            "pixel3_a12": "Android 12 | 5081 rows",
            "pixel7a_a14": "Android 14 | 6737 rows",
            "russell_a14": "Android 14 | 19653 rows",
            "russell_pixel6a_a13": "Android 13 | 12177 rows",
            "s20fe_a13": "Android 13 | 1171 rows",
            "samsunga53_a14": "Android 14 | 1701 rows",
            "samsungs20_a13": "Android 13 | 1311 rows",
            "sharon_a13": "Android 13 | 9818 rows",
            "sharon_a14": "Android 14 | 17793 rows",
            "userb2_a13": "Android 13 | 1257 rows",
            "dragna_pixel9a_a16": "Android 16 | 6453 rows",
            "hickman_a13": "Android 13 | 7751 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 557 rows",
        },
    },
    "chromiumCacheIndexes": {
        "name": "Chromium Browsers - HTTP Cache Indexes",
        "description": "One row per Chromium browser HTTP cache, with the cache folder's last modified time as the "
                       "index recorded it when it was written, the number of entries its index lists, the size it "
                       "records and the entry files present.",
        "author": "@AlexisBrignoni, Claude",
        "creation_date": "2026-09-05",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "Browsers",
        "notes": "Read from index-dir/the-real-index in each cache folder the Entries artifact covers. The "
                 "file is a base::Pickle with a CRC header, then magic 0x656e74657220796f, version, entry "
                 "count, cache size and the reason the index was written, then one record per entry (hash, "
                 "last used time, packed size) and the cache's last modified time. Reference: Chromium, "
                 "net/disk_cache/simple/simple_index_file.h and .cc at commit "
                 "5babd82a3403ae4c580afc34df4c677d70779b52. Cache Last Modified and the counts are those "
                 "values, Index Version is the version field (9 on every tested index); Write Reason is the "
                 "stored integer, whose names are Chromium's own enum and are not interpreted here. Entry "
                 "Files Present counts the _0 files in the same folder as the index; the paths match those "
                 "files as well as the index, so the count is the same whether or not the HTTP Cache Entries "
                 "artifact is selected, and it includes an entry file that artifact skips. A cache folder with "
                 "no index gives no row. A difference from Entries Listed means the index and the entry files "
                 "in the extraction do not agree; the cause is not established. On 27 images 2 of 57 indexes "
                 "differed, and one Chrome cache, on russell_a14, had an index-dir folder with no index file "
                 "at all. The 8 indexes read directly under cache/Cache on galaxys10_a10, pixel3_a11 and "
                 "pixel3_a12 each list as many entries as their folder holds. Android User is the user in the "
                 "path (0 for data/data) and is blank for a file outside an app data folder.",
        "paths": ('*/cache/[Cc]ache/Cache_Data/*',
                  '*/cache/[Cc]ache/[0-9a-f]*_[01]',
                  '*/cache/[Cc]ache/index-dir/the-real-index',
                  '*/com.duckduckgo.mobile.android/cache/WebView/*/HTTP Cache/Cache_Data/*'),
        "output_types": "standard",
        "artifact_icon": "list",
        "sample_data": {
            "adams_ss134dl_a03s_logical": "0 rows",
            "adams_ss135dl_a13": "Android 13 | 0 rows",
            "anne_a15": "Android 15 | 2 rows",
            "cookbook_a11": "Android 11 | 2 rows",
            "df020_mavic_pro_android": "0 rows",
            "emu_a15_oss_v1": "Android 15 | 1 row",
            "emu_a15_oss_v2": "Android 15 | 1 row",
            "emu_a15_oss_v3": "Android 15 | 1 row",
            "emu_a15_oss_v4": "Android 15 | 2 rows",
            "emu_a15_oss_v5": "Android 15 | 5 rows",
            "emu_a15_oss_v6": "Android 15 | 4 rows",
            "emu_a15_oss_v7": "Android 15 | 3 rows",
            "emu_a15_oss_v8": "Android 15 | 2 rows",
            "emu_a15_oss_v9": "Android 15 | 2 rows",
            "emu_a16_chrome_cache_known_20261209": "Android 16, Chrome 133.0.6943.137 | 1 row",
            "falken_a326u_a13": "Android 13 | 2 rows",
            "galaxys10_a10": "Android 10 | 1 row",
            "hc_pixel8pro_a16": "Android 16 | 4 rows",
            "hc_pixel8pro_a17": "Android 17 | 4 rows",
            "hc_pixel8pro_a17_ail": "0 rows",
            "kevin_pocox7_a15": "Android 15 | 1 row",
            "pixel3_a11": "Android 11 | 3 rows",
            "pixel3_a12": "Android 12 | 4 rows",
            "pixel7a_a14": "Android 14 | 5 rows",
            "russell_a14": "Android 14 | 1 row",
            "russell_pixel6a_a13": "Android 13 | 3 rows",
            "s20fe_a13": "Android 13 | 2 rows",
            "samsunga53_a14": "Android 14 | 1 row",
            "samsungs20_a13": "Android 13 | 4 rows",
            "sharon_a13": "Android 13 | 2 rows",
            "sharon_a14": "Android 14 | 2 rows",
            "userb2_a13": "Android 13 | 1 row",
            "dragna_pixel9a_a16": "Android 16 | 1 row",
            "emu_a15_oss2_v2": "Android 15 | 2 rows",
            "emu_a15_oss2_v3": "Android 15 | 2 rows",
            "emu_a15_oss_v17": "Android 15 | 1 row",
            "hickman_a13": "Android 13 | 4 rows",
            "samsung_a166u_a16_known_20261117": "Android 16 | 2 rows",
        },
    },
}

import hashlib
import os
import re
import struct
import zlib
from datetime import datetime, timedelta, timezone

from scripts.filetype import guess_mime, guess_extension
from scripts.ilapfuncs import artifact_processor, logfunc, check_in_embedded_media
from scripts.artifacts.storagePathViews import android_user, canonical_path, unique_files

try:
    import brotli
except ImportError:
    brotli = None
try:
    from compression import zstd as _zstd  # Python 3.14; the only zstd decoder here that bounds its output
except ImportError:
    _zstd = None

_MAX_DECODED = 128 * 1024 * 1024  # a body that decodes past this is kept as stored

_DECODE_ERRORS = tuple(
    [OSError, EOFError, ValueError, zlib.error]
    + [error for error in (getattr(brotli, 'error', None), getattr(_zstd, 'ZstdError', None),
                           getattr(_zstd, 'Error', None))
       if isinstance(error, type) and issubclass(error, BaseException)])

_INITIAL_MAGIC = 0xfcfb6d1ba7725c30
_FINAL_MAGIC = 0xf4fa6f45970d41d8
_INDEX_MAGIC = 0x656e74657220796f
_FLAG_HAS_KEY_SHA256 = 1 << 1
_EXTRA_FLAGS = 1 << 31
_ORIGINAL_RESPONSE_TIME = 1 << 2   # RESPONSE_EXTRA_INFO_HAS_ORIGINAL_RESPONSE_TIME in http_response_info.cc
_ZSTD_ON_DISK = 1 << 4             # RESPONSE_EXTRA_INFO_HAS_ZSTD_UNCOMPRESSED_BODY_SIZE
# RESPONSE_INFO_* flag bits, read in the order HttpResponseInfo::InitFromPickle reads their fields
_HAS_CERT = 1 << 8
_HAS_SECURITY_BITS = 1 << 9
_HAS_CERT_STATUS = 1 << 10
_HAS_VARY_DATA = 1 << 11
_TRUNCATED = 1 << 12
_HAS_SSL_CONNECTION_STATUS = 1 << 16
_HAS_SCTS = 1 << 20
_UNUSED_SINCE_PREFETCH = 1 << 21
_MEDIA_TYPES = ('image/', 'video/', 'audio/')
_HEADER = struct.Struct('<QIIII')   # SimpleFileHeader: magic, version, key_length, key_hash, padding
_EOF = struct.Struct('<QIIII')      # SimpleFileEOF: magic, flags, data_crc32, stream_size, padding
_CHROME_EPOCH = datetime(1601, 1, 1, tzinfo=timezone.utc)
_ENTRY_NAME = re.compile(r'^[0-9a-f]{16}_[01]$')


def _chrome_time(micros):
    try:
        return _CHROME_EPOCH + timedelta(microseconds=int(micros)) if micros else ''
    except (TypeError, ValueError, OverflowError):
        return ''


class _Pickle:
    """Sequential reader over a base::Pickle payload: fields start on 4-byte boundaries."""

    def __init__(self, data, offset):
        self.data = data
        self.offset = offset

    def read(self, fmt):
        size = struct.calcsize(fmt)
        if self.offset + size > len(self.data):
            raise ValueError('pickle ended early')
        value = struct.unpack_from('<' + fmt, self.data, self.offset)[0]
        self.offset = (self.offset + size + 3) & ~3
        return value

    def raw(self, size):
        if size < 0 or self.offset + size > len(self.data):
            raise ValueError('pickle ended early')
        value = self.data[self.offset:self.offset + size]
        self.offset = (self.offset + size + 3) & ~3
        return value

    def string(self):
        length = self.read('i')
        if length < 0 or self.offset + length > len(self.data):
            raise ValueError('pickle string overruns the payload')
        value = self.data[self.offset:self.offset + length]
        self.offset = (self.offset + length + 3) & ~3
        return value


def _package_of(path):
    """The package segment before /cache/ in a staged path, as stored."""
    parts = path.replace('\\', '/').split('/')
    for i, part in enumerate(parts):
        if part == 'cache' and i > 0:
            return parts[i - 1]
    return ''


def _read_entry(path):
    """(entry, '') for a _0 file, or (None, reason) with a log line when it cannot be read as an entry.

    entry holds the header version, the key, the stream 1 size and the stream 0 bytes.
    """
    try:
        with open(path, 'rb') as handle:
            data = handle.read()
    except OSError as error:
        logfunc(f'Chromium HTTP cache: could not read {os.path.basename(path)}: {error}')
        return None, 'could not be read'
    if len(data) < _HEADER.size + _EOF.size * 2:
        logfunc(f'Chromium HTTP cache: {os.path.basename(path)} is {len(data)} bytes, shorter than a '
                f'Simple Cache header and two EOF records')
        return None, 'shorter than a header and two EOF records'
    magic, version, key_length, _key_hash, _pad = _HEADER.unpack_from(data, 0)
    if magic != _INITIAL_MAGIC or key_length > len(data) - _HEADER.size:
        logfunc(f'Chromium HTTP cache: {os.path.basename(path)} does not start with a Simple Cache header')
        return None, 'no Simple Cache header'
    key = data[_HEADER.size:_HEADER.size + key_length].decode('utf-8', errors='replace')
    eof0_at = len(data) - _EOF.size
    magic0, flags0, _crc0, size0, _pad0 = _EOF.unpack_from(data, eof0_at)
    if magic0 != _FINAL_MAGIC:
        logfunc(f'Chromium HTTP cache: {os.path.basename(path)} has no stream 0 EOF record')
        return None, 'no stream 0 EOF record'
    sha = 32 if flags0 & _FLAG_HAS_KEY_SHA256 else 0
    stream0_at = eof0_at - sha - size0
    eof1_at = stream0_at - _EOF.size
    if eof1_at < _HEADER.size + key_length:
        logfunc(f'Chromium HTTP cache: {os.path.basename(path)} stream sizes overrun the file')
        return None, 'stream sizes overrun the file'
    magic1, _flags1, _crc1, _size1, _pad1 = _EOF.unpack_from(data, eof1_at)
    if magic1 != _FINAL_MAGIC:
        logfunc(f'Chromium HTTP cache: {os.path.basename(path)} has no stream 1 EOF record')
        return None, 'no stream 1 EOF record'
    # The size of stream 1 is what lies between the key and its EOF record: that record's own
    # stream_size is 0 in entries from newer Chromium, which uses the field for stream 0 only.
    body_at = _HEADER.size + key_length
    return {'version': version, 'key': key, 'stream0': data[stream0_at:stream0_at + size0],
            'stream1_size': eof1_at - body_at, 'body': data[body_at:eof1_at]}, ''


def _vary_data(pickle):
    """Step over stored vary data as HttpVaryData::InitFromPickle does.

    Newer writers store a hash type (0 MD5, 1 SHA-256) and the digest; older ones stored a
    16-byte MD5 digest alone. A first int that is not a hash type, or a typed read that leaves
    no socket address after it, is read as the older layout.
    """
    start = pickle.offset
    try:
        hash_type = pickle.read('i')
        if hash_type in (0, 1):
            pickle.raw(16 if hash_type == 0 else 32)
            probe = _Pickle(pickle.data, pickle.offset)
            probe.string()
            probe.read('H')
            return
    except ValueError:
        pass
    pickle.offset = start
    pickle.raw(16)


def _response_info(stream0):
    """The fields of a pickled HttpResponseInfo this artifact reports.

    Times and headers are blank when the pickle does not read. The remote address and the
    certificate hash are blank, with a reason, when a field before them cannot be stepped over.
    """
    info = {'request_time': '', 'response_time': '', 'headers': [], 'flags': 0, 'extra': 0,
            'ip': '', 'port': '', 'cert_sha256': '', 'tail_skip': ''}
    try:
        pickle = _Pickle(stream0, 0)
        pickle.read('I')  # payload size
        flags = pickle.read('i')
        extra = pickle.read('i') if flags & _EXTRA_FLAGS else 0
        request_time = pickle.read('q')
        response_time = pickle.read('q')
        if extra & _ORIGINAL_RESPONSE_TIME:
            pickle.read('q')
        headers = pickle.string().decode('utf-8', errors='replace').split('\x00')
    except (ValueError, struct.error):
        info['tail_skip'] = 'response info did not read'
        return info
    info.update(request_time=_chrome_time(request_time), response_time=_chrome_time(response_time),
                headers=[h for h in headers if h], flags=flags & 0xffffffff, extra=extra)
    try:
        if flags & _HAS_CERT:
            count = pickle.read('i')
            if count < 0:
                raise ValueError('negative certificate count')
            chain = [pickle.string() for _ in range(count)]
            if chain:
                info['cert_sha256'] = hashlib.sha256(chain[0]).hexdigest()
        if flags & _HAS_CERT_STATUS:
            pickle.read('I')
        if flags & _HAS_SECURITY_BITS:
            pickle.read('i')
        if flags & _HAS_SSL_CONNECTION_STATUS:
            pickle.read('i')
        if flags & _HAS_SCTS:
            info['tail_skip'] = 'signed certificate timestamps stored, not read'
            return info
        if flags & _HAS_VARY_DATA:
            _vary_data(pickle)
        info['ip'] = pickle.string().decode('ascii', errors='replace')
        info['port'] = pickle.read('H')
    except (ValueError, struct.error):
        info['ip'], info['port'] = '', ''
        info['tail_skip'] = 'fields after the headers did not read'
    return info


class _TooLarge(Exception):
    """A body decoded past _MAX_DECODED."""


_MAX_GZIP_MEMBERS = 64


def _bounded_zlib(body, wbits):
    """Every gzip member, or the one zlib or raw deflate stream, with the output capped at _MAX_DECODED.

    At most _MAX_GZIP_MEMBERS members are read; a body with more is kept as stored.
    """
    out = bytearray()
    data = memoryview(body)
    for _ in range(_MAX_GZIP_MEMBERS):
        decoder = zlib.decompressobj(wbits)
        out += decoder.decompress(data, _MAX_DECODED - len(out) + 1)
        if len(out) > _MAX_DECODED or decoder.unconsumed_tail:
            raise _TooLarge()
        if not decoder.eof:
            raise ValueError('stream ended early')
        data = data[len(data) - len(decoder.unused_data):]
        # only gzip carries further members; trailing zero padding after the last one is not data
        if wbits <= zlib.MAX_WBITS or not bytes(data).strip(b'\x00'):
            return bytes(out)
    raise ValueError('too many gzip members')


def _bounded_brotli(body):
    decoder = brotli.Decompressor()
    out = decoder.process(body, output_buffer_limit=_MAX_DECODED)
    if len(out) >= _MAX_DECODED and not decoder.is_finished():
        raise _TooLarge()
    if not decoder.is_finished():
        raise ValueError('brotli stream ended early')
    return out


def _bounded_zstd(body):
    decoder = _zstd.ZstdDecompressor()
    out = decoder.decompress(body, max_length=_MAX_DECODED)
    if not decoder.eof:
        if len(out) >= _MAX_DECODED:
            raise _TooLarge()
        raise ValueError('zstd frame ended early')
    return out


def _decoded_body(body, extra, headers):
    """The body with on-disk zstd and its Content-Encoding undone; as stored where that fails.

    Every decoder stops at _MAX_DECODED, so a small body that expands without limit is kept as
    stored instead of filling memory.
    """
    if extra & _ZSTD_ON_DISK:
        if _zstd is None:
            return body, 'stored zstd-compressed; no zstd decoder (Python 3.14 needed)'
        try:
            body = _bounded_zstd(body)
        except _TooLarge:
            return body, 'on-disk zstd decodes past the size limit'
        except _DECODE_ERRORS as error:  # pylint: disable=catching-non-exception
            return body, f'on-disk zstd did not decode: {type(error).__name__}'
    encoding = _header_value(headers, 'content-encoding').lower()
    try:
        if encoding == 'gzip':
            return _bounded_zlib(body, 16 + zlib.MAX_WBITS), ''
        if encoding == 'deflate':
            try:
                return _bounded_zlib(body, zlib.MAX_WBITS), ''
            except zlib.error:
                return _bounded_zlib(body, -zlib.MAX_WBITS), ''
        if encoding == 'br':
            if brotli is None:
                return body, 'br encoded; no brotli module'
            return _bounded_brotli(body), ''
        if encoding == 'zstd':
            if _zstd is None:
                return body, 'zstd encoded; no zstd decoder (Python 3.14 needed)'
            return _bounded_zstd(body), ''
    except _TooLarge:
        return body, f'{encoding} decodes past the size limit'
    except _DECODE_ERRORS as error:  # pylint: disable=catching-non-exception
        return body, f'{encoding} did not decode: {type(error).__name__}'
    return body, ''


def _header_value(headers, name):
    for line in headers[1:]:
        key, sep, value = line.partition(':')
        if sep and key.strip().lower() == name:
            return value.strip()
    return ''


def _split_key(key):
    """(url, isolation key) from credential_key/post_key/[isolation_key]url."""
    parts = key.split('/', 2)
    rest = parts[2] if len(parts) == 3 else key
    if rest.startswith('_dk_') and ' ' in rest:
        isolation, _, url = rest.rpartition(' ')
        return url, isolation
    return rest, ''


def _stream2_size(path_1):
    """Bytes of stream 2 in a _1 file: the file minus its header, key and EOF record."""
    try:
        with open(path_1, 'rb') as handle:
            head = handle.read(_HEADER.size)
        size = os.path.getsize(path_1)
    except OSError:
        return 0
    if len(head) < _HEADER.size:
        return 0
    magic, _version, key_length, _key_hash, _pad = _HEADER.unpack_from(head, 0)
    if magic != _INITIAL_MAGIC:
        return 0
    return max(0, size - _HEADER.size - key_length - _EOF.size)


def _read_index(path):
    """Metadata and {hash: (last used, size)} of a the-real-index file; None with a log line when unreadable."""
    try:
        with open(path, 'rb') as handle:
            data = handle.read()
    except OSError as error:
        logfunc(f'Chromium HTTP cache: could not read the index {path}: {error}')
        return None
    try:
        pickle = _Pickle(data, 8)  # PickleHeader: payload size, crc
        magic = pickle.read('Q')
        version = pickle.read('I')
        count = pickle.read('Q')
        cache_size = pickle.read('Q')
        reason = pickle.read('I')
        if magic != _INDEX_MAGIC:
            logfunc(f'Chromium HTTP cache: {path} does not carry the Simple Cache index magic')
            return None
        entries = {}
        for _ in range(count):
            entry_hash = pickle.read('Q')
            last_used = pickle.read('q')
            packed = pickle.read('Q')
            entries[f'{entry_hash:016x}'] = (_chrome_time(last_used), (packed >> 8) << 8)
        last_modified = _chrome_time(pickle.read('q'))
    except (ValueError, struct.error) as error:
        logfunc(f'Chromium HTTP cache: the index {path} did not parse: {error}')
        return None
    return {'version': version, 'count': count, 'cache_size': cache_size, 'reason': reason,
            'last_modified': last_modified, 'entries': entries}


def _cache_dirs(context, files):
    """{Cache_Data folder: {'index': path or None, 'entries': {hash: {'0': path, '1': path}}}}.

    Folders are keyed by their storage-view canonical path, so an index and its entries staged
    from two spellings of one folder (data/data, data/user/0, data_mirror) pair up.
    """
    dirs = {}
    by_key = {}
    for file_found in files:
        file_found = str(file_found)
        if os.path.isdir(file_found):
            continue
        base = os.path.basename(file_found)
        parent = os.path.dirname(file_found)
        if base == 'the-real-index' and os.path.basename(parent) == 'index-dir':
            folder = os.path.dirname(parent)
        elif _ENTRY_NAME.match(base):
            folder = parent
        else:
            continue
        key = canonical_path(context.get_relative_path(folder))[0]
        folder = by_key.setdefault(key, folder)
        entry = dirs.setdefault(folder, {'index': None, 'entries': {}})
        if base == 'the-real-index':
            entry['index'] = file_found
        else:
            entry['entries'].setdefault(base[:16], {})[base[-1]] = file_found
    return dirs


_EXTENSIONS = {'image/svg+xml': 'svg', 'video/mp2t': 'ts'}
_PROLOG_ENDS = ((b'<?', b'?>'), (b'<!--', b'-->'))


def _doctype_end(data, i):
    """Offset of the ">" closing a doctype, skipping quoted strings and an internal subset."""
    quote = None
    subset = False
    while i < len(data):
        c = data[i:i + 1]
        if not quote:
            skipped = False
            for start, end in _PROLOG_ENDS:  # comments and instructions inside an internal subset
                if data.startswith(start, i):
                    close = data.find(end, i + len(start))
                    if close < 0:
                        return -1
                    i = close + len(end)
                    skipped = True
                    break
            if skipped:
                continue
        if quote:
            if c == quote:
                quote = None
        elif c in (b'"', b"'"):
            quote = c
        elif c == b'[':
            subset = True
        elif c == b']':
            subset = False
        elif c == b'>' and not subset:
            return i
        i += 1
    return -1


def _is_svg_document(body):
    """Whether the body's root element is <svg>.

    Steps over a byte order mark, whitespace, XML declarations and processing instructions,
    comments and a doctype, each by finding its end once, so the scan is linear in the body.
    """
    data = body[:65536]
    i = 3 if data.startswith(b'\xef\xbb\xbf') else 0
    while True:
        while i < len(data) and data[i] in b' \t\r\n':
            i += 1
        for start, end in _PROLOG_ENDS:
            if data.startswith(start, i):
                close = data.find(end, i + len(start))
                if close < 0:
                    return False
                i = close + len(end)
                break
        else:
            if data[i:i + 9].upper() == b'<!DOCTYPE':
                close = _doctype_end(data, i + 9)
                if close < 0:
                    return False
                i = close + 1
                continue
            return data[i:i + 4].lower() == b'<svg' and data[i + 4:i + 5] in (b' ', b'\t', b'\r', b'\n', b'>', b'/')


def _media_type(content_type, body):
    """The MIME type to check the body in as media, or '' when its bytes are not a picture, video or audio.

    The bytes decide: a signature the type sniffer knows, an SVG document labelled image/svg+xml, or
    an MPEG transport stream labelled video/mp2t whose packets start with the 0x47 sync byte. A
    Content Type alone is not enough.
    """
    if not body:
        return ''
    sniffed = guess_mime(body)
    if sniffed and sniffed.startswith(_MEDIA_TYPES):
        return sniffed
    declared = content_type.split(';', 1)[0].strip().lower()
    if declared == 'image/svg+xml' and _is_svg_document(body):
        return declared
    if declared == 'video/mp2t' and body[0] == 0x47 and (len(body) <= 188 or body[188] == 0x47):
        return declared
    return ''


@artifact_processor
def chromiumCacheEntries(context):
    data_headers = (
        ('Response Time', 'datetime'),
        ('Request Time', 'datetime'),
        ('Last Used', 'datetime'),
        'Package',
        'URL',
        ('Cached Media', 'media'),
        'Remote IP (as stored)',
        'Remote Port',
        'HTTP Status',
        'Content Type',
        'Content Length',
        'Date (as stored)',
        'Last-Modified (as stored)',
        'Unused Since Prefetch',
        'Truncated',
        'Body Bytes',
        'Isolation Key (as stored)',
        'Leaf Certificate SHA-256',
        'Entry Version',
        'Entry Hash',
        'Cache Key (as stored)',
        'Android User',
    )
    data_list = []
    sources = []
    skipped = {}
    tail_skips = {}
    body_notes = {}
    for folder, contents in sorted(_cache_dirs(context, unique_files(context)).items()):
        index = _read_index(contents['index']) if contents['index'] else None
        index_entries = index['entries'] if index else {}
        package = _package_of(folder)
        for entry_hash, files in sorted(contents['entries'].items()):
            if '0' not in files:
                continue
            entry, reason = _read_entry(files['0'])
            if entry is None:
                skipped[reason] = skipped.get(reason, 0) + 1
                continue
            info = _response_info(entry['stream0'])
            if info['tail_skip']:
                tail_skips[info['tail_skip']] = tail_skips.get(info['tail_skip'], 0) + 1
            headers = info['headers']
            content_type = _header_value(headers, 'content-type')
            url, isolation = _split_key(entry['key'])
            last_used = index_entries.get(entry_hash, ('', 0))[0]
            body_size = entry['stream1_size'] + (_stream2_size(files['1']) if '1' in files else 0)
            media = ''
            if entry['body']:
                body, note = _decoded_body(entry['body'], info['extra'], headers)
                if note:
                    body_notes[note] = body_notes.get(note, 0) + 1
                mime = _media_type(content_type, body)
                if mime:
                    ext = _EXTENSIONS.get(mime) or guess_extension(body) or mime.split('/', 1)[1]
                    media = check_in_embedded_media(files['0'], body, f'{entry_hash}.{ext}',
                                                    force_type=mime, force_extension=ext) or ''
            flags = info['flags']
            data_list.append((
                info['response_time'], info['request_time'], last_used, package, url, media,
                info['ip'], info['port'],
                headers[0] if headers else '',
                content_type, _header_value(headers, 'content-length'),
                _header_value(headers, 'date'), _header_value(headers, 'last-modified'),
                'Yes' if flags & _UNUSED_SINCE_PREFETCH else '',
                'Yes' if flags & _TRUNCATED else '',
                body_size, isolation, info['cert_sha256'], entry['version'], entry_hash, entry['key'],
                android_user(context.get_relative_path(files['0'])),
            ))
            sources.append(files['0'])
    if skipped:
        reasons = '; '.join(f'{count} {reason}' for reason, count in sorted(skipped.items()))
        logfunc(f'Chromium HTTP cache: {sum(skipped.values())} entry files were skipped ({reasons})')
    if tail_skips:
        reasons = '; '.join(f'{count} {reason}' for reason, count in sorted(tail_skips.items()))
        logfunc(f'Chromium HTTP cache: remote address left blank on {sum(tail_skips.values())} entries ({reasons})')
    if body_notes:
        reasons = '; '.join(f'{count} {reason}' for reason, count in sorted(body_notes.items()))
        logfunc(f'Chromium HTTP cache: bodies kept as stored ({reasons})')
    return data_headers, data_list, '\n'.join(context.get_relative_path(p) for p in sources)


@artifact_processor
def chromiumCacheIndexes(context):
    data_headers = (
        ('Cache Last Modified', 'datetime'),
        'Package',
        'Entries Listed',
        'Entry Files Present',
        'Cache Size (bytes)',
        'Index Version',
        'Write Reason (as stored)',
        'Android User',
    )
    data_list = []
    sources = []
    for folder, contents in sorted(_cache_dirs(context, unique_files(context)).items()):
        if not contents['index']:
            continue
        index = _read_index(contents['index'])
        if index is None:
            continue
        # this artifact's own paths match the entry files too, so the count does not depend on
        # what another artifact staged in the same run
        present = sum(1 for files in contents['entries'].values() if '0' in files)
        data_list.append((
            index['last_modified'], _package_of(folder), index['count'], present, index['cache_size'],
            index['version'], index['reason'], android_user(context.get_relative_path(contents['index'])),
        ))
        sources.append(contents['index'])
    return data_headers, data_list, '\n'.join(context.get_relative_path(p) for p in sources)
