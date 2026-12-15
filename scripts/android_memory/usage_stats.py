"""App use from Android's usage statistics and per-app graphics statistics cached in RAM.

    /data/system/usagestats/<user>/<interval>/<begin ms>        Android 9 and older: XML
    /data/system_ce/<user>/usagestats/<interval>/<begin ms>     Android 10-11: protobuf with a string pool;
                                                                Android 12+: protobuf with package tokens,
                                                                resolved through .../usagestats/mappings
    Every time in these files is stored as an offset from the interval's begin time (the file name).
    /data/system/graphicsstats/<day ms>/<package>/<version>/total   one file per app drawn on screen that day:
                                                                package, version, stats start and end,
                                                                frames rendered and janky frames.
"""
import datetime
import re
import xml.etree.ElementTree as ET

from . import page_cache

USAGE = re.compile(r'^/data/system(?:_ce)?/(?:usagestats/(\d+)|(\d+)/usagestats)/(daily|weekly|monthly|yearly)/(\d+)$')
MAPPINGS = re.compile(r'^/data/system_ce/(\d+)/usagestats/mappings$')
GRAPHICS = re.compile(r'^/data/system/graphicsstats/(\d+)/([^/]+)/(\d+)/total$')
EVENT_TYPES = {1: 'activity resumed', 2: 'activity paused', 3: 'end of day', 4: 'continue previous day',
               5: 'configuration change', 6: 'system interaction', 7: 'user interaction', 8: 'shortcut invocation',
               9: 'chooser action', 10: 'notification seen', 11: 'standby bucket changed',
               12: 'notification interruption', 13: 'slice pinned priv', 14: 'slice pinned', 15: 'screen interactive',
               16: 'screen non-interactive', 17: 'keyguard shown', 18: 'keyguard hidden',
               19: 'foreground service start', 20: 'foreground service stop', 21: 'continuing foreground service',
               22: 'rollover foreground service', 23: 'activity stopped', 24: 'activity destroyed',
               25: 'flush to disk', 26: 'device shutdown', 27: 'device startup', 28: 'user unlocked',
               29: 'user stopped', 30: 'locus id set', 31: 'app component used'}
APP_COLUMNS = ['user', 'interval', 'interval_begin_utc', 'package', 'last_time_active_utc', 'time_active_s',
               'app_launch_count', 'last_time_visible_utc', 'time_visible_s', 'last_time_service_used_utc',
               'time_service_used_s', 'format', 'source']
EVENT_COLUMNS = ['user', 'interval', 'time_utc', 'event', 'package', 'class', 'task_root_package', 'standby_bucket',
                 'standby_reason', 'source']
GRAPHICS_COLUMNS = ['day_utc', 'package', 'version', 'stats_start_utc', 'stats_end_utc', 'frames', 'janky_frames',
                    'source']


def _utc(ms):
    try:
        return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S') \
            if ms and ms > 0 else ''
    except (OverflowError, OSError, ValueError, TypeError):
        return ''


def _varint(b, p):
    v = s = 0
    while p < len(b):
        c = b[p]
        p += 1
        v |= (c & 0x7f) << s
        if c < 0x80:
            return v, p
        s += 7
        if s > 70:
            break
    raise ValueError('bad varint')


def _signed(v):
    return v - (1 << 64) if v >= 1 << 63 else v


def fields(b):
    """Protobuf fields as a list of (number, value): varints as ints, length-delimited as bytes."""
    out, p = [], 0
    while p < len(b):
        key, p = _varint(b, p)
        num, wt = key >> 3, key & 7
        if num == 0:
            raise ValueError('field 0')
        if wt == 0:
            v, p = _varint(b, p)
        elif wt == 2:
            n, p = _varint(b, p)
            if p + n > len(b):
                raise ValueError('truncated')
            v, p = bytes(b[p:p + n]), p + n
        elif wt in (1, 5) and p + (8 if wt == 1 else 4) > len(b):
            raise ValueError('truncated')
        elif wt == 1:
            v, p = int.from_bytes(b[p:p + 8], 'little'), p + 8
        elif wt == 5:
            v, p = int.from_bytes(b[p:p + 4], 'little'), p + 4
        else:
            raise ValueError('wire type %d' % wt)
        out.append((num, v))
    return out


def _msg(b):
    d = {}
    for n, v in fields(b):
        d.setdefault(n, []).append(v)
    return d


def _one(d, n, default=None):
    v = d.get(n)
    return v[0] if v else default


def _str(v):
    return v.decode('utf-8', 'replace') if isinstance(v, bytes) else (v or '')


def _mappings(m, cache):
    """user -> {package token: [package name, other strings...]} (Android 12+)."""
    out = {}
    for path in cache:
        x = MAPPINGS.match(path)
        if not x:
            continue
        size, pages = cache[path]
        if len(pages) * 4096 < size:
            continue
        try:
            tokens = {}
            for n, v in fields(page_cache.file_bytes(m, size, pages)):
                if n == 2:
                    e = _msg(v)
                    tokens[_one(e, 1, 0)] = [_str(s) for s in e.get(2, [])]
            out[int(x.group(1))] = tokens
        except ValueError:
            pass
    return out


def _standby(v):
    """The stored value is bucket << 16 | reason (AOSP android-13.0.0_r1 UsageEvents.Event.mBucketAndReason)."""
    if v is None:
        return dict(standby_bucket='', standby_reason='')
    return dict(standby_bucket=v >> 16 & 0xFFFF, standby_reason=v & 0xFFFF)


def _token(tokens, pkg, sub=0):
    s = tokens.get(pkg) or []
    if not s:
        if not pkg:
            return ''
        return '<token %d>' % pkg if sub == 0 else '<token %d, %d>' % (pkg, sub)
    if sub == 0:
        return s[0]
    return s[sub - 1] if 0 < sub <= len(s) else ''


def _proto_stats(b, begin, tokens):
    """(apps, events, format) of an Android 10+ protobuf interval file."""
    d = _msg(b)
    pool = []
    if isinstance(_one(d, 2), bytes):                       # Android 10-11: string pool (12+: major version)
        pool = [_str(s) for s in _msg(d[2][0]).get(2, [])]
    # the file's own fields give its format: Android 10-11 keep a string pool in field 2, Android 12+ a number
    # there (seen on Android 13 files). Without the mappings file, 12+ names stay as their token numbers.
    v2 = not pool and (tokens is not None or isinstance(_one(d, 2), int))
    tokens = tokens or {}

    def name(e, str_field, idx_field):
        if v2:
            return _token(tokens, _one(e, 1, 0))
        if str_field in e:
            return _str(e[str_field][0])
        i = _one(e, idx_field, 0)
        return pool[i - 1] if 0 < i <= len(pool) else ''

    def t(v):
        return begin + _signed(v) if v is not None and begin + _signed(v) > 0 else None

    apps, events = [], []
    for raw in d.get(20, []):
        e = _msg(raw)
        apps.append(dict(package=name(e, 1, 2), last_active=t(_one(e, 3)), active=_one(e, 4),
                         launches=_one(e, 6), last_visible=t(_one(e, 10)), visible=_one(e, 11),
                         last_service=t(_one(e, 8)), service=_one(e, 9)))
    for raw in d.get(22, []):
        e = _msg(raw)
        if v2:
            pkg = _token(tokens, _one(e, 1, 0))
            cls = _token(tokens, _one(e, 1, 0), _one(e, 2, 0)) if _one(e, 2) else ''
            root = _token(tokens, _one(e, 11, 0)) if _one(e, 11) else ''
            events.append(dict(time=t(_one(e, 3)), type=_one(e, 5), package=pkg, cls=cls, root=root,
                               bucket=_one(e, 8)))
        else:
            ci = _one(e, 4, 0)
            cls = _str(e[3][0]) if 3 in e else (pool[ci - 1] if 0 < ci <= len(pool) else '')
            ri = _one(e, 15, 0)
            events.append(dict(time=t(_one(e, 5)), type=_one(e, 7), package=name(e, 1, 2), cls=cls,
                               root=pool[ri - 1] if 0 < ri <= len(pool) else '', bucket=_one(e, 11)))
    return apps, events, 'protobuf (Android 12+)' if v2 else 'protobuf (Android 10-11)'


def _xml_stats(b, begin):
    root = ET.fromstring(b.rstrip(b'\0'))

    def t(v):
        return begin + int(v) if v not in (None, '') and begin + int(v) > 0 else None

    def n(v):
        return int(v) if v not in (None, '') else None
    apps, events = [], []
    for e in root.iter('package'):
        a = e.attrib
        apps.append(dict(package=a.get('package', ''), last_active=t(a.get('lastTimeActive')),
                         active=n(a.get('timeActive')), launches=n(a.get('appLaunchCount')),
                         last_visible=t(a.get('lastTimeVisible')), visible=n(a.get('timeVisible')),
                         last_service=t(a.get('lastTimeServiceUsed')), service=n(a.get('timeServiceUsed'))))
    for e in root.iter('event'):
        a = e.attrib
        events.append(dict(time=t(a.get('time')), type=n(a.get('type')), package=a.get('package', ''),
                           cls=a.get('class', ''), root='', bucket=n(a.get('standbyBucket'))))
    return apps, events, 'XML (Android 9 and older)'


def usage(m, cache, log=print):
    """(app rows, event rows)."""
    maps = _mappings(m, cache)
    app_rows, ev_rows, files, partial = [], [], 0, 0
    for path in sorted(cache):
        x = USAGE.match(path)
        if not x:
            continue
        user = int(x.group(1) or x.group(2))
        interval, begin = x.group(3), int(x.group(4))
        size, pages = cache[path]
        if len(pages) * 4096 < size or 0 not in pages:
            partial += 1
            continue
        b = page_cache.file_bytes(m, size, pages)
        try:
            if b.lstrip()[:1] == b'<':
                apps, events, fmt = _xml_stats(b, begin)
            else:
                apps, events, fmt = _proto_stats(b, begin, maps.get(user))
        except (ValueError, ET.ParseError, IndexError):
            partial += 1
            continue
        files += 1
        off = pages[0]

        def secs(v):
            return round(abs(v) / 1000, 1) if v else ''
        for a in apps:
            if not (a['active'] or a['launches'] or a['visible'] or a['service']):
                continue                                    # listed but not used in this interval
            app_rows.append(dict(offset=off, user=user, interval=interval, interval_begin_utc=_utc(begin),
                                 package=a['package'], last_time_active_utc=_utc(a['last_active']),
                                 time_active_s=secs(a['active']), app_launch_count=a['launches'] or '',
                                 last_time_visible_utc=_utc(a['last_visible']), time_visible_s=secs(a['visible']),
                                 last_time_service_used_utc=_utc(a['last_service']),
                                 time_service_used_s=secs(a['service']), format=fmt, source=path))
        for e in events:
            ev_rows.append(dict(offset=off, user=user, interval=interval, time_utc=_utc(e['time']),
                                event=EVENT_TYPES.get(e['type'], e['type']), package=e['package'], **{
                                    'class': e['cls']}, task_root_package=e['root'],
                                source=path, **_standby(e['bucket'])))
    log('    usage stats: %d interval files read (%d not complete in RAM), %d app entries, %d events'
        % (files, partial, len(app_rows), len(ev_rows)))
    return app_rows, ev_rows


def graphics(m, cache, log=print):
    rows = []
    for path in sorted(cache):
        x = GRAPHICS.match(path)
        if not x:
            continue
        size, pages = cache[path]
        if 0 not in pages or len(pages) * 4096 < size:
            continue
        b = page_cache.file_bytes(m, size, pages)
        try:
            d = _msg(b[4:])                                 # 4-byte file version, then GraphicsStatsProto
            summary = _msg(_one(d, 5, b''))
        except ValueError:
            continue
        rows.append(dict(offset=pages[0], day_utc=_utc(int(x.group(1)))[:10], package=_str(_one(d, 1)) or x.group(2),
                         version=_one(d, 2, x.group(3)), stats_start_utc=_utc(_one(d, 3)),
                         stats_end_utc=_utc(_one(d, 4)), frames=_one(summary, 1, ''),
                         janky_frames=_one(summary, 2, ''), source=path))
    log('    graphics stats: %d app-days' % len(rows))
    return rows
