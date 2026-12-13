"""LevelDB stores cached in RAM: records of write-ahead logs (NNNNNN.log) and sorted tables (NNNNNN.ldb / .sst).

    log file:   32 KiB blocks of records (crc32, length, type FULL/FIRST/MIDDLE/LAST); each reassembled record is
                a write batch: sequence (8), count (4), then entries: tag 1 = put (key, value), 0 = delete (key).
    table file: data blocks (optionally Snappy-compressed) of prefix-compressed entries; the footer's index block
                points at every data block. Keys are internal keys: user key + 8 bytes (sequence << 8 | type).
A log record still in RAM may hold a value that was later overwritten or deleted. Each file is read by itself:
pages missing from RAM are skipped (a table block whose pages are missing is not read).
"""
import re
import struct

from . import page_cache
from . import pbuf

FILE = re.compile(r'^(.*)/(\d{6})\.(log|ldb|sst)$')
APP = re.compile(r'^/data/(?:data|user(?:_de)?/\d+)/([^/]+)/')
COLUMNS = ['app', 'store', 'store_note', 'file', 'kind', 'sequence', 'state', 'key', 'value', 'value_format',
           'value_size']
# known stores: (path ending, note, catalog-entry key pattern or None). Catalog entries are reference data
# downloaded to the phone, not user activity: they are counted in one summary row per file, not listed.
KNOWN = [
    ('/app_instantapps/domainFilterInfoDb', 'Google Play Instant: catalog of web domains and apps that can open as '
     'instant apps, downloaded from Google (not apps the user used); LastUpdate holds the account and sync time',
     re.compile(r'^(?:pkgMetadata:.*|[A-Za-z0-9_*-]+(?:\.[A-Za-z0-9_*-]+)+)$', re.S)),
    ('/files/fcm_queued_messages.ldb', 'push messages waiting for their app; decoded in Push Messages', None),
    ('/files/fcm_package_info.ldb', 'apps registered for push messages', None),
]
MAX_VALUE = 20000
MAGIC = 0xdb4775248b80fb57


# ---------------------------------------------------------------- snappy
def snappy(b):
    n, p = pbuf.varint(b, 0)
    out = bytearray()
    while p < len(b):
        tag = b[p]
        p += 1
        t = tag & 3
        if t == 0:
            ln = tag >> 2
            if ln >= 60:
                k = ln - 59
                ln = int.from_bytes(b[p:p + k], 'little')
                p += k
            ln += 1
            out += b[p:p + ln]
            p += ln
            continue
        if t == 1:
            ln = ((tag >> 2) & 7) + 4
            off = ((tag >> 5) << 8) | b[p]
            p += 1
        elif t == 2:
            ln = (tag >> 2) + 1
            off = int.from_bytes(b[p:p + 2], 'little')
            p += 2
        else:
            ln = (tag >> 2) + 1
            off = int.from_bytes(b[p:p + 4], 'little')
            p += 4
        if off == 0 or off > len(out):
            raise ValueError('bad snappy offset')
        for _ in range(ln):                     # copies may overlap
            out.append(out[-off])
    if len(out) != n:
        raise ValueError('snappy length')
    return bytes(out)


# ---------------------------------------------------------------- log files
def _crc_table():
    t = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = (c >> 1) ^ (0x82F63B78 if c & 1 else 0)
        t.append(c)
    return t


_CRC = _crc_table()


def crc32c(b):
    """CRC-32C (Castagnoli), the checksum LevelDB uses."""
    c = 0xFFFFFFFF
    for x in b:
        c = _CRC[(c ^ x) & 0xFF] ^ (c >> 8)
    return c ^ 0xFFFFFFFF


def _unmask(c):
    """LevelDB stores a CRC rotated right by 15 bits plus 0xa282ead8 (util/crc32c.h, Mask)."""
    c = (c - 0xA282EAD8) & 0xFFFFFFFF
    return ((c >> 17) | (c << 15)) & 0xFFFFFFFF


def log_records(b, with_pos=False):
    """Reassembled log records; with_pos: (file position of the record's first fragment, record).
    A fragment is used only when its checksum (a masked CRC-32C of its type byte and data, leveldb
    doc/log_format.md) matches, so a fragment over a page missing from RAM (zero-filled) is not read
    and the record it belongs to is dropped."""
    out, cur, p, start = [], None, 0, 0
    while p + 7 <= len(b):
        block_left = 32768 - p % 32768
        if block_left < 7:
            p += block_left
            continue
        ln, typ = struct.unpack_from('<HB', b, p + 4)
        if typ == 0 and ln == 0:                # zero padding / unwritten
            p += block_left
            cur = None
            continue
        if typ not in (1, 2, 3, 4) or ln > block_left - 7:
            p += block_left
            cur = None
            continue
        data = b[p + 7:p + 7 + ln]
        if _unmask(struct.unpack_from('<I', b, p)[0]) != crc32c(b[p + 6:p + 7 + ln]):
            p += 7 + ln
            cur = None                          # a damaged or missing fragment: its record is not complete
            continue
        if typ in (1, 2):
            start = p
        p += 7 + ln
        if typ == 1:
            out.append((start, data))
            cur = None
        elif typ == 2:
            cur = bytearray(data)
        elif cur is not None:
            cur += data
            if typ == 4:
                out.append((start, bytes(cur)))
                cur = None
    return out if with_pos else [r for _p, r in out]


def batch_entries(rec):
    """(sequence, 'put'|'delete', key, value) of a write batch."""
    if len(rec) < 12:
        return
    seq, count = struct.unpack_from('<QI', rec, 0)
    p = 12
    for i in range(count):
        if p >= len(rec):
            return
        tag = rec[p]
        p += 1
        kl, p = pbuf.varint(rec, p)
        if p + kl > len(rec):
            return                              # a length past the end of the record: stop here
        key = rec[p:p + kl]
        p += kl
        if tag == 1:
            vl, p = pbuf.varint(rec, p)
            if p + vl > len(rec):
                return
            val = rec[p:p + vl]
            p += vl
            yield seq + i, 'put', key, val
        elif tag == 0:
            yield seq + i, 'delete', key, None
        else:
            return


# ---------------------------------------------------------------- table files
def _block(b, off, size, have):
    if not have(off, off + size + 5):
        return None
    raw = b[off:off + size]
    kind = b[off + size]
    if kind == 1:
        raw = snappy(raw)
    elif kind != 0:
        raise ValueError('compression %d' % kind)
    return raw


def block_entries(raw):
    if len(raw) < 4:
        return
    nres = struct.unpack_from('<I', raw, len(raw) - 4)[0]
    end = len(raw) - 4 - 4 * nres
    p, key = 0, b''
    while 0 <= p < end:
        shared, p = pbuf.varint(raw, p)
        nshared, p = pbuf.varint(raw, p)
        vlen, p = pbuf.varint(raw, p)
        key = key[:shared] + raw[p:p + nshared]
        p += nshared
        yield key, raw[p:p + vlen]
        p += vlen


def table_entries(b, have, with_pos=False):
    """(sequence, 'put'|'delete', key, value) of a table file. have(a, z): bytes a..z are in RAM.
    with_pos: each tuple starts with the file position of the block holding the entry."""
    if len(b) < 48 or not have(len(b) - 48, len(b)) or struct.unpack_from('<Q', b, len(b) - 8)[0] != MAGIC:
        return
    foot = b[len(b) - 48:]
    _mo, p = pbuf.varint(foot, 0)
    _ms, p = pbuf.varint(foot, p)
    io, p = pbuf.varint(foot, p)
    isz, p = pbuf.varint(foot, p)
    index = _block(b, io, isz, have)
    if index is None:
        return
    for _k, handle in block_entries(index):
        off, q = pbuf.varint(handle, 0)
        size, q = pbuf.varint(handle, q)
        try:
            raw = _block(b, off, size, have)
        except ValueError:
            continue
        if raw is None:
            continue
        for ikey, val in block_entries(raw):
            if len(ikey) < 8:
                continue
            tag = struct.unpack_from('<Q', ikey, len(ikey) - 8)[0]
            e = (tag >> 8, 'put' if tag & 0xff == 1 else 'delete', ikey[:-8], val if tag & 0xff == 1 else None)
            yield (off,) + e if with_pos else e


# ---------------------------------------------------------------- display
def show(v):
    """(text, format) of a key or value."""
    if v is None:
        return '', ''
    v = bytes(v)
    t = pbuf.text(v)
    if t is not None:
        return t, 'text'
    if v[:1] == b'\x00' and len(v) % 2 == 1:                       # Chromium local storage: UTF-16
        try:
            t = v[1:].decode('utf-16-le')
            if all(c >= ' ' or c in '\t\r\n' for c in t):
                return t, 'text (UTF-16)'
        except UnicodeDecodeError:
            pass
    if v[:1] == b'\x01' and pbuf.text(v[1:]) is not None:          # Chromium local storage: Latin-1
        return v[1:].decode('latin-1'), 'text'
    s = pbuf.to_text(v) if len(v) > 1 else None
    if s is not None:
        return s, 'protobuf'
    # mixed key: printable parts joined, bytes shown as \xNN
    if sum(32 <= c < 127 for c in v) >= 0.7 * len(v):
        return ''.join(chr(c) if 32 <= c < 127 else '\\x%02x' % c for c in v), 'text with bytes'
    return '0x' + v[:256].hex() + ('...' if len(v) > 256 else ''), 'hex'


def entries(m, cache, match=None):
    """(path, store, file name, kind, offset, sequence, state, key, value) of every LevelDB file in RAM."""
    for path in sorted(cache):
        x = FILE.match(path)
        if not x or not path.startswith('/data/') or (match and not match(path)):
            continue
        size, pages = cache[path]
        if not pages or size == 0:
            continue
        b = page_cache.file_bytes(m, size, pages)

        def have(a, z, pages=pages):
            return all(i in pages for i in range(a // 4096, (max(z, a + 1) - 1) // 4096 + 1))
        kind = 'log' if x.group(3) == 'log' else 'table'
        try:
            if kind == 'log':
                ents = [(pos,) + e for pos, r in log_records(b, True) for e in batch_entries(r)]
            else:
                ents = list(table_entries(b, have, True))
        except (ValueError, IndexError, struct.error):
            continue
        first = pages.get(0, min(pages.values()))
        for pos, seq, state, key, val in ents:
            # the dump offset of the log record (write batch) or table block holding the entry
            pg = pages.get(pos // 4096)
            off = pg + pos % 4096 if pg is not None else first
            yield path, x.group(1), x.group(2) + '.' + x.group(3), kind, off, seq, state, key, val


def _known(store):
    for end, note, catalog in KNOWN:
        if store.endswith(end):
            return note, catalog
    return '', None


def stores(m, cache, log=print):
    rows, files, skipped = [], set(), {}
    for path, store, fname, kind, off, seq, state, key, val in entries(m, cache):
        files.add(path)
        app = APP.match(path)
        note, catalog = _known(store)
        k, _ = show(key)
        if catalog is not None and catalog.match(k):
            sk = (store, fname)
            n = skipped.setdefault(sk, dict(offset=off, app=app.group(1) if app else 'system', store=store,
                                            store_note=note, file=fname, kind=kind, n=0, puts=0))
            n['n'] += 1
            n['puts'] += state == 'put'
            continue
        v, fmt = show(val)
        rows.append(dict(offset=off, app=app.group(1) if app else 'system', store=store, store_note=note,
                         file=fname, kind=kind, sequence=seq, state=state, key=k[:2000], value=v[:MAX_VALUE],
                         value_format=fmt, value_size=len(val) if val is not None else ''))
    for (store, fname), n in sorted(skipped.items()):
        rows.append(dict(offset=n['offset'], app=n['app'], store=store, store_note=n['store_note'], file=fname,
                         kind=n['kind'], state='summary',
                         key='(%d catalog entries not listed: %d puts, %d deletes)'
                             % (n['n'], n['puts'], n['n'] - n['puts'])))
    log('    LevelDB: %d records from %d files of %d stores (%d catalog entries summarized)'
        % (len(rows), len(files), len({r['store'] for r in rows}), sum(n['n'] for n in skipped.values())))
    return rows
