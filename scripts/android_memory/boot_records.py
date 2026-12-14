"""Boot and shutdown records from an Android RAM dump.

A RAM dump holds the boot it was taken in. What it can say about power cycles:
  * system properties (decoded prop_info records): the reason for the last restart, the time the
    current boot completed, whether a shutdown or reboot had been requested;
  * text left in memory: an app's record of when an earlier boot completed, the reset reason the
    bootloader passed on the kernel command line, and boot-info log lines.
Text matches are reported as such: they are text found in memory, not decoded records, and each
row carries its dump offset so it can be checked by hand.
"""
import datetime
import re

from . import parscan

UTC = datetime.timezone.utc
COLUMNS = ['time_utc', 'item', 'value', 'meaning', 'evidence', 'hits', 'other_offsets']

# property name -> (item, how the value is read)
PROPS = {
    'ro.boot.bootreason': ('last restart reason (from the bootloader)', None),
    'sys.boot.reason': ('last restart reason (as Android recorded it)', None),
    'sys.boot.reason.last': ('last restart reason (as Android recorded it)', None),
    'persist.sys.boot.reason': ('restart reason kept across reboots', None),
    'ro.runtime.firstboot': ('current boot: Android runtime started', 'ms'),
    'sys.boot_completed': ('current boot: Android finished starting', 'flag'),
    'sys.shutdown.requested': ('shutdown or reboot requested in this boot', 'shutdown'),
    'persist.sys.shutdown_received': ('shutdown broadcast received', None),
    'ro.boottime.resetreason': ('reset-reason service started (ns after boot)', None),
}

# text patterns: (item, pattern, meaning of group 1)
TEXT = [
    ('an app recorded a boot completing',
     re.compile(rb'boot_completed_time[^0-9]{1,24}?(1[0-9]{12})(?![0-9])'), 'ms'),
    ('reset reason on the kernel command line',
     re.compile(rb'((?:sec_debug|sec_reset)\.reset_reason=[0-9]{1,3})(?![0-9])'), None),
    ('boot-info log line',
     re.compile(rb'Last boot reason: ([!-~]{1,80})'), None),
]


def iso_ms(ms):
    return datetime.datetime.fromtimestamp(ms / 1000, UTC).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]


def _text(m, a, b, t_min, t_max):
    """Worker: (index, value, offset, end) for text matches starting in [a, b)."""
    out = []
    for i, (_item, rx, kind) in enumerate(TEXT):
        for x in rx.finditer(m, max(0, a - 256), min(len(m), b + 256)):
            if x.start() >= b:
                break
            if x.start() < a:
                continue
            v = x.group(1).decode('latin-1')
            if kind == 'ms' and not (t_min <= int(v) // 1000 < t_max):
                continue
            out.append((i, v, x.start(), x.end()))
    return out


def build(m, props, path=None, t_min=0, t_max=1 << 32, order=None):
    """props: the system_properties rows. Returns rows with COLUMNS plus offset."""
    rows = []
    for r in props:
        if r['source'] != 'prop_info' or r['name'] not in PROPS:
            continue
        item, kind = PROPS[r['name']]
        v, t, meaning = r['value'], None, ''
        if kind == 'ms' and v.isdigit() and t_min <= int(v) // 1000 < t_max:
            t = iso_ms(int(v))
            meaning = 'milliseconds since 1970'
        elif kind == 'flag':
            meaning = 'boot completed' if v == '1' else ''
        elif kind == 'shutdown' and v[:1] in '01':
            meaning = ('reboot' if v[0] == '1' else 'power off') + (', reason ' + v[1:] if v[1:] else '')
        rows.append(dict(offset=r['offset'], time_utc=t, item=item, value='%s = %s' % (r['name'], v),
                         meaning=meaning, evidence='system property %s' % r['name'], hits=1, other_offsets=''))
    found = {}
    hits = parscan.scan(path, m, _text, (t_min, t_max))
    if order is not None:
        hits = order.sift(hits, lambda h: (h[2], h[3]), lambda h: h[:2], 'boot or shutdown text', 'Boot and Shutdown Records',
                          lambda h: TEXT[h[0]][0])
    for i, v, off, _end in sorted(hits, key=lambda h: (h[0], h[2])):
        key = (i, v)
        if key in found:
            found[key]['hits'] += 1
            if found[key]['hits'] <= 20:
                found[key]['_more'].append(off)
            continue
        item, _rx, kind = TEXT[i]
        found[key] = dict(offset=off, time_utc=iso_ms(int(v)) if kind == 'ms' else None, item=item, value=v,
                          meaning='milliseconds since 1970' if kind == 'ms' else '',
                          evidence='text found in memory (not a decoded record)', hits=1, _more=[])
    for r in found.values():
        r['other_offsets'] = ' '.join('0x%X' % o for o in r.pop('_more'))
        rows.append(r)
    rows.sort(key=lambda r: (r['time_utc'] is None, r['time_utc'] or '', r['item']))
    return rows
