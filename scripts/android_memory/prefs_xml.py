"""App settings (Android SharedPreferences) from files cached in RAM.

Every Android app keeps its settings in XML files under <app data>/shared_prefs/. The format is
fixed by Android itself:
    <map>
        <string name="...">text</string>
        <int name="..." value="..." />   <long .../>   <float .../>   <boolean .../>
        <set name="..."><string>...</string>...</set>
    </map>
Android 12+ may write the same content as binary XML ("ABX"), which is decoded here too.
Files come from the page cache (open files and cached closed files). A file with missing pages is
read as far as it parses; such rows are marked incomplete.
Long and int values that fall in a plausible date range as Unix seconds or milliseconds get a
UTC reading in value_as_time_utc - a reading, not proof that the value is a time.
"""
import datetime
import re
import struct
import xml.etree.ElementTree as ET

from . import page_cache
from .java_serial import mutf8

COLUMNS = ['app', 'file', 'name', 'type', 'value', 'value_as_time_utc', 'file_complete', 'path']
_PKG = re.compile(r'^/data/(?:data|user/\d+|user_de/\d+)/([^/]+)/')
T_LO, T_HI = 1262304000, 2051222400            # 2010-01-01 .. 2035-01-01


def _as_time(v):
    try:
        n = int(v)
    except (TypeError, ValueError):
        return ''
    if not 0 < n <= T_HI * 1000:                   # also keeps a number of hundreds of digits out of the division
        return ''
    for div in (1, 1000):
        if T_LO <= n / div <= T_HI and (div == 1000 or n < 1e10):
            t = datetime.datetime.fromtimestamp(n / div, datetime.timezone.utc)
            return t.strftime('%Y-%m-%d %H:%M:%S') + ('.%03d' % (n % 1000) if div == 1000 else '')
    return ''


def _rows_from_tree(root):
    for e in root:
        name = e.get('name')
        if e.tag == 'set':
            yield name, 'set', '\n'.join((c.text or '') for c in e)
        elif e.tag == 'string':
            yield name, 'string', e.text or ''
        else:
            yield name, e.tag, e.get('value')


# ------------------------------------------------------------------ binary XML (ABX)
# BinaryXmlSerializer: token = command (low 4 bits) | type << 4, types numbered from 1
_ABX_TYPES = {1: 'null', 2: 'string', 3: 'interned', 4: 'bytes_hex', 5: 'bytes_b64', 6: 'int', 7: 'int_hex',
              8: 'long', 9: 'long_hex', 10: 'float', 11: 'double', 12: 'true', 13: 'false'}


def _abx(b):
    """Decode Android binary XML: (ElementTree root, elements still open when the bytes ended or stopped
    making sense). Nothing is open after a whole file."""
    if b[:4] != b'ABX\x00':
        return None, []
    o, pool, stack, root = 4, [], [], None

    def take(n):
        nonlocal o
        if o + n > len(b):
            raise IndexError('cut short')
        o += n
        return b[o - n:o]

    def s16():                                               # written as Java's modified UTF-8 (FastDataOutput.writeUTF)
        return mutf8(take(struct.unpack('>H', take(2))[0]))

    def interned():
        i = struct.unpack('>H', take(2))[0]                 # unsigned; 0xFFFF marks a new string (FastDataInput.readInternedUTF)
        if i == 0xFFFF:
            v = s16()
            pool.append(v)
            return v
        if i >= len(pool):
            raise IndexError('string %d not in the pool' % i)
        return pool[i]

    try:
        while o < len(b):
            tok = b[o]
            o += 1
            cmd, typ = tok & 0x0F, tok >> 4
            if cmd == 15:                                    # attribute
                name = interned()
                if typ == 2:
                    val = s16()
                elif typ == 3:
                    val = interned()
                elif typ in (4, 5):
                    val = take(struct.unpack('>H', take(2))[0]).hex()
                elif typ == 6:
                    val, o = str(struct.unpack_from('>i', b, o)[0]), o + 4
                elif typ == 7:
                    val, o = '%x' % struct.unpack_from('>I', b, o)[0], o + 4
                elif typ == 8:
                    val, o = str(struct.unpack_from('>q', b, o)[0]), o + 8
                elif typ == 9:
                    val, o = '%x' % struct.unpack_from('>Q', b, o)[0], o + 8
                elif typ == 10:
                    val, o = repr(struct.unpack_from('>f', b, o)[0]), o + 4
                elif typ == 11:
                    val, o = repr(struct.unpack_from('>d', b, o)[0]), o + 8
                elif typ in (12, 13):
                    val = 'true' if typ == 12 else 'false'
                elif typ == 1:
                    val = None
                else:
                    break
                if stack:
                    stack[-1].set(name, val)
            elif cmd == 2:                                   # start tag
                e = ET.Element(interned())
                if stack:
                    stack[-1].append(e)
                elif root is None:
                    root = e
                stack.append(e)
            elif cmd == 3:                                   # end tag
                interned()
                if stack:
                    stack.pop()
            elif cmd in (4, 5, 6, 7, 8, 9, 10):              # text, cdata, entity, ignorable ws, pi, comment, doctype
                v = s16() if typ == 2 else ''
                if cmd == 4 and stack:
                    stack[-1].text = (stack[-1].text or '') + v
            elif cmd in (0, 1):                              # start / end document
                continue
            else:
                break
    except (struct.error, IndexError):           # the bytes end inside a token
        pass
    return root, stack


def _text(b):
    """The same for text XML."""
    parser, root, stack = ET.XMLPullParser(('start', 'end')), None, []
    try:
        parser.feed(b)
        parser.close()
    except ET.ParseError:
        pass
    events = parser.read_events()
    while True:
        try:
            kind, e = next(events)
        except (StopIteration, ET.ParseError):
            return root, stack
        if kind == 'start':
            root = e if root is None else root
            stack.append(e)
        elif stack:
            stack.pop()


def parse_cached(m, size, pages):
    """The XML root of a file cached in RAM, or None. A file with a page missing is read up to the first gap,
    and the element the gap cuts is left out, since its values may be incomplete; in a settings file (root map), the
    whole setting it cuts, a set with its members. In other XML, an element cut after whole child records keeps them. What follows the gap is not
    read: binary XML names its strings by position, so it cannot be picked up again."""
    n = (size + 4095) // 4096
    first = next((i for i in range(n) if i not in pages), None)
    b = page_cache.file_bytes(m, size if first is None else min(size, first * 4096), pages)
    if b[:4] == b'ABX\x00':
        root, still_open = _abx(b)
    else:
        root, still_open = _text(b.split(b'\0', 1)[0])
    if not still_open:
        return root
    if len(still_open) == 1:                     # only the root is open: what it holds so far is whole
        return root if len(root) else None
    if root.tag == 'map':                        # a settings file: the whole setting the gap cuts (a set with its members)
        still_open[0].remove(still_open[1])
    elif not len(still_open[-1]):                # other XML: the element the gap cuts, unless it is a container whose
        still_open[-2].remove(still_open[-1])    # records so far are whole, which stay
    return root


def settings(m, cache, log=print):
    rows, files, failed = [], 0, 0
    for path, (size, pages) in sorted(cache.items()):
        if '/shared_prefs/' not in path or not path.endswith(('.xml', '.xml.bak')):
            continue
        root = parse_cached(m, size, pages)
        if root is None or root.tag != 'map':
            failed += 1
            continue
        files += 1
        complete = int(len(pages) == (size + 4095) // 4096)
        pkg = _PKG.match(path)
        off = pages[min(pages)]
        for name, typ, val in _rows_from_tree(root):
            rows.append(dict(offset=off, app=pkg.group(1) if pkg else '', file=path.rsplit('/', 1)[-1],
                             name=name, type=typ, value=val,
                             value_as_time_utc=_as_time(val) if typ in ('long', 'int', 'string') else '',
                             file_complete=complete, path=path))
    log('    app settings: %d values from %d settings files (%d could not be read)' % (len(rows), files, failed))
    return rows
