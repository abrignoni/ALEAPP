"""JSON files of apps and of the system cached in RAM, flattened to one row per value.

Any file under an app's or the system's data folders whose pages are all in RAM and whose content parses as JSON
(with or without a .json extension) is read. Each value becomes a row with its key path (a.b[0].c). Integers that
fall between 2000 and 2040 as Unix seconds or milliseconds, under a key that names a time, also get a UTC time.
"""
import datetime
import json
import re

from . import page_cache

ROOTS = ('/data/data/', '/data/user/', '/data/user_de/', '/data/system', '/data/misc/', '/data/media/',
         '/sdcard/', '/storage/')
APP = re.compile(r'^/data/(?:data|user(?:_de)?/\d+)/([^/]+)/')
TIME_KEY = re.compile(r'(time|date|stamp|created|modified|updated|expir|epoch|last|when|(^|[_.])ts$|_at$|At$)',
                      re.I)
MAX_FILE = 4 * 1024 * 1024
MAX_VALUES = 5000                       # per file
MAX_TEXT = 2000
COLUMNS = ['app', 'path', 'key', 'value', 'value_type', 'time_utc', 'file_size', 'values_in_file']


def _time(key, v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not TIME_KEY.search(key.rsplit('.', 1)[-1]):
        return ''
    for div in (1000, 1):
        if 946684800 <= v / div <= 2208988800:
            return datetime.datetime.fromtimestamp(v / div, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')
    return ''


def _flatten(v, key, out):
    if len(out) >= MAX_VALUES:
        return
    if isinstance(v, dict):
        if not v:
            out.append((key, '{}', 'object'))
        for k, x in v.items():
            _flatten(x, '%s.%s' % (key, k) if key else str(k), out)
    elif isinstance(v, list):
        if not v:
            out.append((key, '[]', 'list'))
        for i, x in enumerate(v):
            _flatten(x, '%s[%d]' % (key, i), out)
    else:
        t = 'null' if v is None else 'bool' if isinstance(v, bool) else 'number' if isinstance(v, (int, float)) \
            else 'text'
        out.append((key, v, t))


def files(m, cache, log=print):
    rows, nfiles = [], 0
    for path in sorted(cache):
        size, pages = cache[path]
        if not path.startswith(ROOTS) or not 2 <= size <= MAX_FILE or len(pages) * 4096 < size:
            continue
        first = m[pages[0]:pages[0] + 64].lstrip() if 0 in pages else b''
        if first[:1] not in (b'{', b'['):
            continue
        try:
            doc = json.loads(page_cache.file_bytes(m, size, pages).decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            continue
        if not isinstance(doc, (dict, list)):
            continue
        nfiles += 1
        vals = []
        _flatten(doc, '', vals)
        app = APP.match(path)
        for key, v, t in vals:
            text = v if isinstance(v, str) else json.dumps(v)
            rows.append(dict(offset=pages[0], app=app.group(1) if app else 'system', path=path, key=key,
                             value=text[:MAX_TEXT] + (' ...' if len(text) > MAX_TEXT else ''), value_type=t,
                             time_utc=_time(key, v), file_size=size, values_in_file=len(vals)))
    log('    JSON files: %d complete files, %d values' % (nfiles, len(rows)))
    return rows
