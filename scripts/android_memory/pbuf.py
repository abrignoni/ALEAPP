"""Schema-less protobuf decoding: a message's fields as a readable tree, without its .proto definition.

Length-delimited fields are shown as text when they are printable UTF-8, as a nested message when they parse as
one in full, else as hex. Field numbers stand in for names (as protoc --decode_raw does)."""
import struct

MAX_DEPTH = 12


def varint(b, p):
    v = s = 0
    while True:
        if p >= len(b) or s > 63:
            raise ValueError('bad varint')
        c = b[p]
        p += 1
        v |= (c & 0x7f) << s
        if c < 0x80:
            return v, p
        s += 7


def fields(b):
    """[(field number, wire type, value)] of a whole message, or raise ValueError."""
    out, p, n = [], 0, len(b)
    while p < n:
        key, p = varint(b, p)
        num, wt = key >> 3, key & 7
        if num == 0 or num > 536870911:
            raise ValueError('bad field number')
        if wt == 0:
            v, p = varint(b, p)
        elif wt == 1:
            if p + 8 > n:
                raise ValueError('truncated')
            v, p = b[p:p + 8], p + 8
        elif wt == 2:
            ln, p = varint(b, p)
            if p + ln > n:
                raise ValueError('truncated')
            v, p = b[p:p + ln], p + ln
        elif wt == 5:
            if p + 4 > n:
                raise ValueError('truncated')
            v, p = b[p:p + 4], p + 4
        else:
            raise ValueError('wire type %d' % wt)
        out.append((num, wt, v))
    return out


def text(b):
    """b as text if it is printable UTF-8 (tabs and newlines allowed), else None."""
    if not b:
        return ''
    try:
        s = bytes(b).decode('utf-8')
    except UnicodeDecodeError:
        return None
    bad = sum(1 for c in s if c < ' ' and c not in '\t\r\n' or c == '\x7f')
    return s if bad == 0 else None


def is_message(b):
    if len(b) < 2:
        return False
    try:
        return bool(fields(b))
    except ValueError:
        return False


def _fixed(b, wt):
    if wt == 1:
        i = struct.unpack('<q', b)[0]
        d = struct.unpack('<d', b)[0]
    else:
        i = struct.unpack('<i', b)[0]
        d = struct.unpack('<f', b)[0]
    return '%d' % i if abs(d) < 1e-30 or abs(d) > 1e15 or d != d else '%g' % d


def decode(b, depth=0):
    """[(number, value)] where value is int, str, '0x..' hex or a nested list. Raises ValueError if b is not a
    message."""
    out = []
    for num, wt, v in fields(b):
        if wt == 0:
            out.append((num, v))
        elif wt in (1, 5):
            out.append((num, _fixed(v, wt)))
        else:
            t = text(v)
            if t is not None and (len(v) < 2 or not _better_as_message(v, t)):
                out.append((num, t))
            elif depth < MAX_DEPTH and is_message(v):
                out.append((num, decode(v, depth + 1)))
            elif t is not None:
                out.append((num, t))
            else:
                out.append((num, '0x' + bytes(v[:64]).hex() + ('...' if len(v) > 64 else '')))
    return out


def _better_as_message(v, t):
    """Printable bytes that also parse as a message: keep as text unless it is mostly not letters."""
    if not is_message(v):
        return False
    letters = sum(c.isalnum() or c in ' .,:/-_@' for c in t)
    return letters < 0.8 * len(t)


def render(tree, indent=''):
    lines = []
    for num, v in tree:
        if isinstance(v, list):
            lines.append('%s%d {' % (indent, num))
            lines.extend(render(v, indent + '  '))
            lines.append(indent + '}')
        elif isinstance(v, str) and not v.startswith('0x') and not v.lstrip('-').replace('.', '', 1).isdigit():
            lines.append('%s%d: "%s"' % (indent, num, v.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')))
        else:
            lines.append('%s%d: %s' % (indent, num, v))
    return lines


def to_text(b, limit=20000):
    """Readable text of a protobuf message, or None if b is not one."""
    try:
        tree = decode(bytes(b))
    except (ValueError, struct.error):
        return None
    s = '\n'.join(render(tree))
    return s[:limit] + ('\n...' if len(s) > limit else '')


def strings(tree):
    """All text values of a decoded tree, in order."""
    for _n, v in tree:
        if isinstance(v, list):
            yield from strings(v)
        elif isinstance(v, str) and not v.startswith('0x') and not v.lstrip('-').replace('.', '', 1).isdigit():
            yield v
