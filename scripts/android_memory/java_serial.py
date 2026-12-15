"""Minimal reader for Java object serialization streams (java.io.ObjectOutputStream, magic AC ED 00 05).

Returns plain Python values: objects become dicts {'@class': name, field: value, ...} with the fields of
every class in the hierarchy (superclass first), strings become str, arrays lists, enums their constant
name. Data written by a class's own writeObject (block data) is kept as bytes under '@data'. Used for
Android system files saved this way (Samsung clipboard clips and index); nothing is ever executed.
"""
import struct

MAGIC = b'\xac\xed\x00\x05'
BASE = 0x7e0000
TC_NULL, TC_REFERENCE, TC_CLASSDESC, TC_OBJECT, TC_STRING, TC_ARRAY, TC_CLASS, TC_BLOCKDATA, \
    TC_ENDBLOCKDATA, TC_RESET, TC_BLOCKDATALONG, TC_EXCEPTION, TC_LONGSTRING, TC_PROXYCLASSDESC, TC_ENUM = range(0x70, 0x7f)
SC_WRITE_METHOD, SC_SERIALIZABLE, SC_EXTERNALIZABLE, SC_BLOCK_DATA = 0x01, 0x02, 0x04, 0x08
PRIM = {'B': ('>b', 1), 'C': ('>H', 2), 'D': ('>d', 8), 'F': ('>f', 4), 'I': ('>i', 4), 'J': ('>q', 8),
        'S': ('>h', 2), 'Z': ('>?', 1)}


def mutf8(b):
    """Java's modified UTF-8 (java.io.DataInput, "Modified UTF-8"): NUL is the two bytes C0 80, and a character
    above U+FFFF is two 3-byte surrogates. Decoded to text; bytes that are not valid are replaced."""
    try:
        s = b.replace(b'\xc0\x80', b'\x00').decode('utf-8', 'surrogatepass')
        return s.encode('utf-16-le', 'surrogatepass').decode('utf-16-le')        # joins surrogate pairs
    except UnicodeError:
        return b.replace(b'\xc0\x80', b'\x00').decode('utf-8', 'replace')


class Error(ValueError):
    pass


class _Reader:
    def __init__(self, b):
        self.b, self.p, self.handles = b, 0, []

    def take(self, n):
        if n < 0 or self.p + n > len(self.b):           # a damaged length must never move the cursor back
            raise Error('truncated at %d' % self.p)
        v = self.b[self.p:self.p + n]
        self.p += n
        return v

    def u(self, fmt):
        n = struct.calcsize(fmt)
        return struct.unpack(fmt, self.take(n))[0]

    def utf(self, long=False):
        n = self.u('>q' if long else '>H')
        return mutf8(bytes(self.take(n)))

    def new_handle(self, v):
        self.handles.append(v)
        return len(self.handles) - 1

    def content(self):
        tc = self.u('>B')
        if tc == TC_NULL:
            return None
        if tc == TC_REFERENCE:
            h = self.u('>I') - BASE
            if not 0 <= h < len(self.handles):
                raise Error('bad handle')
            return self.handles[h]
        if tc in (TC_STRING, TC_LONGSTRING):
            s = self.utf(tc == TC_LONGSTRING)
            self.new_handle(s)
            return s
        if tc in (TC_CLASSDESC, TC_PROXYCLASSDESC):
            self.p -= 1
            return self.classdesc()
        if tc == TC_CLASS:
            d = self.classdesc()
            self.new_handle(d)
            return {'@class': 'java.lang.Class', 'name': d and d['name']}
        if tc == TC_OBJECT:
            return self.obj()
        if tc == TC_ARRAY:
            d = self.classdesc()
            out = []
            h = self.new_handle(out)
            n = self.u('>i')
            if n < 0 or n > len(self.b):
                raise Error('bad array length')
            t = d['name'][1:2] if d else 'L'
            if t == 'B':                                    # a byte[] is bytes, here and wherever it is referred to again
                self.handles[h] = bytes(self.take(n))
                return self.handles[h]
            for _ in range(n):
                out.append(self.value(t))
            return out
        if tc == TC_ENUM:
            self.classdesc()
            h = self.new_handle(None)
            name = self.content()
            self.handles[h] = name
            return name
        if tc in (TC_BLOCKDATA, TC_BLOCKDATALONG):
            return bytes(self.take(self.u('>B') if tc == TC_BLOCKDATA else self.u('>I')))
        if tc == TC_RESET:
            self.handles = []
            return self.content()
        raise Error('unsupported type code 0x%02x at %d' % (tc, self.p - 1))

    def classdesc(self):
        tc = self.u('>B')
        if tc == TC_NULL:
            return None
        if tc == TC_REFERENCE:
            h = self.u('>I') - BASE
            if not 0 <= h < len(self.handles):
                raise Error('bad handle')
            return self.handles[h]
        if tc == TC_PROXYCLASSDESC:
            d = {'name': 'proxy', 'flags': SC_SERIALIZABLE, 'fields': []}
            self.new_handle(d)
            for _ in range(self.u('>i')):
                self.utf()
            self.annotations()
            d['super'] = self.classdesc()
            return d
        if tc != TC_CLASSDESC:
            raise Error('class description expected at %d' % (self.p - 1))
        d = {'name': self.utf()}
        self.take(8)                                    # serialVersionUID
        self.new_handle(d)
        d['flags'] = self.u('>B')
        fields = []
        for _ in range(self.u('>H')):
            t = chr(self.u('>B'))
            name = self.utf()
            if t in 'L[':
                self.content()                          # the field's class name
            fields.append((t, name))
        d['fields'] = fields
        self.annotations()
        d['super'] = self.classdesc()
        return d

    def annotations(self):
        out = []
        while True:
            if self.b[self.p:self.p + 1] == bytes([TC_ENDBLOCKDATA]):
                self.p += 1
                return out
            out.append(self.content())

    def value(self, t):
        if t in PRIM:
            fmt, _n = PRIM[t]
            v = self.u(fmt)
            return chr(v) if t == 'C' else v
        return self.content()

    def obj(self):
        d = self.classdesc()
        o = {'@class': d['name'] if d else None}
        self.new_handle(o)
        chain = []
        while d:
            if any(d is c for c in chain):
                raise Error('a class that is its own superclass')
            chain.append(d)
            d = d.get('super')
        for c in reversed(chain):                       # superclass data first
            if c['flags'] & SC_EXTERNALIZABLE:
                if c['flags'] & SC_BLOCK_DATA:
                    o.setdefault('@data', []).extend(self.annotations())
                    continue
                raise Error('externalizable data without block mode')
            for t, name in c['fields']:
                o[name] = self.value(t)
            if c['flags'] & SC_WRITE_METHOD:
                extra = self.annotations()
                if extra:
                    o.setdefault('@data', []).extend(extra)
        return o


def loads(b):
    """All top-level values of a serialization stream. Raises Error if b is not one."""
    if bytes(b[:4]) != MAGIC:
        raise Error('not a Java serialization stream')
    r = _Reader(bytes(b))
    r.p = 4
    out = []
    try:
        while r.p < len(r.b):
            out.append(r.content())
    except (KeyError, TypeError, AttributeError, IndexError, struct.error, RecursionError) as ex:
        raise Error('damaged stream (%s)' % type(ex).__name__) from ex     # a reference to a half-read value, for example
    return out
