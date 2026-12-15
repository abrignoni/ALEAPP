"""Google on-device search index (App Indexing), from files cached in RAM.

Google Play services keeps a search index of content that apps hand to it (Firebase App Indexing / "icing"):
    <gms data>/files/AppDataSearch/<index>/cur/ds.docs     the indexed documents, one after another
Each document is a protobuf header (field 2: the item's URI, field 4: its section names, field 6: the time it was
indexed, ms) followed by a zlib-compressed body. The body is a schema.org "Thing":
    1 type (Message, Person, EmailMessage, MusicRecording ...), 2 URI, 3 property (repeated):
        1 name, 4 text value (repeated), 5 nested Thing (repeated)
Property names are schema.org names (name, text, sender, recipient, email, telephone, isPartOf, keywords ...),
so the reader is the same for every app. The app is the URI's authority (content://<authority>/...).
"""
import collections
import datetime
import re
import zlib

from . import page_cache

DOCS = re.compile(r'/com\.google\.android\.gms/files/AppDataSearch/[^/]+/(?:[^/]+/)?ds\.docs$')
URI = re.compile(rb'\x12([\x01-\x7f]|[\x80-\xff][\x01-\x7f])((?:content|android-app|https?|[a-z][a-z0-9+.\-]{1,30})://[\x21-\x7e]{3,})')
COLUMNS = ['indexed_utc', 'app', 'type', 'name', 'text', 'sender', 'recipient', 'conversation', 'phone', 'email',
           'keywords', 'other_properties', 'uri', 'user', 'copies', 'index_file']


def _varint(b, i):
    v = s = 0
    while i < len(b):
        c = b[i]; i += 1
        v |= (c & 0x7f) << s; s += 7
        if c < 0x80:
            return v, i
        if s > 63:
            break
    raise ValueError('bad varint')


def _fields(b):
    """(number, wire type, value) of a protobuf message; stops quietly at the first byte that is not a field."""
    i = 0
    while i < len(b):
        try:
            key, i = _varint(b, i)
            num, wt = key >> 3, key & 7
            if num == 0:
                return
            if wt == 0:
                v, i = _varint(b, i)
            elif wt == 2:
                n, i = _varint(b, i)
                if i + n > len(b):
                    return
                v, i = b[i:i + n], i + n
            elif wt == 1:
                v, i = b[i:i + 8], i + 8
            elif wt == 5:
                v, i = b[i:i + 4], i + 4
            else:
                return
        except ValueError:
            return
        yield num, wt, v


def _text(v):
    try:
        t = bytes(v).decode('utf-8')
    except UnicodeDecodeError:
        return None
    return t if t.isprintable() or '\n' in t else None


def thing(b, prefix='', depth=0):
    """(type, uri, [(property path, value)]) of a schema.org Thing."""
    typ = uri = None
    props = []
    for num, wt, v in _fields(b):
        if wt != 2:
            continue
        if num == 1 and typ is None:
            typ = _text(v)
        elif num == 2 and uri is None:
            uri = _text(v)
        elif num == 3:
            name, values = None, []
            for pn, pw, pv in _fields(v):
                if pw != 2:
                    continue
                if pn == 1 and name is None:
                    name = _text(pv)
                elif pn == 4:
                    t = _text(pv)
                    if t:
                        values.append(('', t))
                elif pn == 5 and depth < 4:
                    ntype, _, nprops = thing(pv, '', depth + 1)
                    values += [('.' + k, x) for k, x in nprops] or ([('', ntype)] if ntype else [])
            if name:
                props += [(prefix + name + k, x) for k, x in values]
    return typ, uri, props


def _indexed_time(data, z):
    """The varint field 6 (tag 0x30) that ends right before the compressed body: the time indexed, in ms."""
    for k in range(3, 12):
        if z - k >= 0 and data[z - k] == 0x30:
            try:
                v, end = _varint(data, z - k + 1)
            except ValueError:
                continue
            if end == z and 946684800000 < v < 4102444800000:
                return datetime.datetime.fromtimestamp(v / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
    return None


def _join(props, *names):
    vals = [v for k, v in props if k in names]
    return '; '.join(dict.fromkeys(vals)) or None


def _person(props, root):
    """sender / recipient: name and address of each person under root."""
    people = collections.OrderedDict()
    for k, v in props:
        if k.startswith(root + '.') and k.rsplit('.', 1)[-1] in ('name', 'email', 'telephone', 'participant_id', 'id'):
            people.setdefault(k.rsplit('.', 1)[-1], []).append(v)
    if not people:
        return _join(props, root)
    names, addr = people.get('name', []), people.get('email', []) + people.get('telephone', [])
    ids = people.get('participant_id', [])
    if names or addr:
        return '; '.join(dict.fromkeys(names + ['<%s>' % a for a in addr]))
    return 'participant %s' % ', '.join(dict.fromkeys(ids)) if ids else None


MAIN = {'name', 'text', 'keywords', 'telephone', 'email', 'contactPoint.telephone', 'contactPoint.email', 'conversation_id'}


def _header(u):
    """(match, uri length, uri bytes) of a document header, the uri bytes None when the length or the bytes do not fit."""
    ln = u.group(1)
    length = ln[0] if len(ln) == 1 else (ln[0] & 0x7f) | (ln[1] << 7)
    uri_b = u.string[u.start(2):u.start(2) + length]
    return u, length, uri_b if len(uri_b) == length and re.fullmatch(rb'[\x21-\x7e]+', uri_b) else None


def scan(m, cache, log=print):
    rows = {}
    for path in sorted(p for p in cache if DOCS.search(p)):
        size, pages = cache[path]
        data = bytes(page_cache.file_bytes(m, size, pages) or b'')
        user = re.match(r'/data/(?:user/(\d+)|data)/', path)
        user = int(user.group(1) or 0) if user else None
        n = cut = 0
        found = [(u, length, uri_b) for u, length, uri_b in map(_header, URI.finditer(data)) if uri_b]
        for i, (u, length, uri_b) in enumerate(found):
            # the body follows its own header: never past the next document's header, whose body is not this one's
            end = u.start(2) + length + 4000
            if i + 1 < len(found):
                end = min(end, found[i + 1][0].start())
            z = data.find(b'x\x9c', u.start(2) + length, end)
            if z < 0:
                continue
            try:
                stream = zlib.decompressobj()
                body = stream.decompress(data[z:z + (1 << 20)])
            except zlib.error:
                continue
            if not stream.eof:                            # the end, with its checksum, is missing: not the whole document
                cut += 1
                continue
            typ, buri, props = thing(body)
            if not typ or not props:
                continue
            uri = buri or uri_b.decode('ascii')
            app = re.match(r'[a-z][a-z0-9+.\-]*://([^/]+)', uri)
            other = [(k, v) for k, v in props if k not in MAIN and not k.startswith(('sender', 'recipient', 'isPartOf'))]
            row = dict(offset=page_cache_offset(pages, z), indexed_utc=_indexed_time(data, z),
                       app=app.group(1) if app else None, type=typ, name=_join(props, 'name'), text=_join(props, 'text'),
                       sender=_person(props, 'sender'), recipient=_person(props, 'recipient'),
                       conversation=_join(props, 'isPartOf.name', 'isPartOf.id', 'conversation_id'),
                       phone=_join(props, 'telephone', 'contactPoint.telephone'),
                       email=_join(props, 'email', 'contactPoint.email'), keywords=_join(props, 'keywords'),
                       other_properties='; '.join('%s: %s' % (k, v[:200]) for k, v in other) or None,
                       uri=uri, user=user, index_file=path)
            key = tuple(row[c] for c in COLUMNS if c not in ('copies', 'index_file'))
            if key in rows:
                rows[key]['_offs'].add(row['offset'])     # copies = distinct places in the dump
            else:
                row['_offs'] = {row['offset']}
                rows[key] = row
                n += 1
        log('    search index %s: %d documents%s' % (path, n, ', %d cut short and left out' % cut if cut else ''))
    for r in rows.values():
        r['copies'] = len(r.pop('_offs'))
    return list(rows.values())


def page_cache_offset(pages, pos):
    """Dump offset of byte pos of a cached file (pages: {page index: dump offset}), or the file position."""
    if isinstance(pages, dict):
        off = pages.get(pos // 4096)
        if off is not None:
            return off + pos % 4096
    return pos
