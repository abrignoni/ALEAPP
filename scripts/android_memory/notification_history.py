"""Android 11+ notification history from /data/system_ce/<user>/notification_history/history/<ms> files in RAM.

Each file is a NotificationHistoryProto (frameworks/base/core/proto/android/server/notificationhistory.proto):
    1 string pool (2: strings, referenced from 1)    2 major version
    3 notification: 1 package / 2 package index, 3 channel name / 4 index, 5 channel id / 6 index, 7 uid,
                    8 user id, 9 posted time (ms), 10 title, 11 text, 12 icon, 13 conversation id / 14 index
The file name is the time the file was started (ms). Only files whose pages are all in RAM are read; history
is kept only while the user has Notification history turned on."""
import datetime
import re

from . import page_cache
from . import pbuf

PATH = re.compile(r'^/data/system_ce/(\d+)/notification_history/history/(\d+)$')
COLUMNS = ['posted_utc', 'app', 'title', 'text', 'channel_name', 'channel_id', 'conversation_id', 'uid', 'user',
           'file_started_utc', 'source']


def _utc(ms):
    try:
        return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S') \
            if isinstance(ms, int) and ms > 0 else ''
    except (OverflowError, OSError, ValueError):
        return ''


def _s(v):
    return bytes(v).decode('utf-8', 'replace') if isinstance(v, (bytes, bytearray, memoryview)) else v


def parse(b):
    """Notification dicts of one history file (raises ValueError if it is not one)."""
    pool, notes = [], []
    for n, wt, v in pbuf.fields(b):
        if n == 1 and wt == 2:
            pool = [_s(x) for k, t, x in pbuf.fields(v) if k == 2 and t == 2]
        elif n == 3 and wt == 2:
            notes.append({k: (_s(x) if t == 2 else x) for k, t, x in pbuf.fields(v) if k != 12})

    def text(d, s, i):
        if d.get(s):
            return d[s]
        j = d.get(i)
        return pool[j - 1] if isinstance(j, int) and 0 < j <= len(pool) else ''
    return [dict(app=text(d, 1, 2), channel_name=text(d, 3, 4), channel_id=text(d, 5, 6), uid=d.get(7, ''),
                 user=d.get(8, ''), posted_utc=_utc(d.get(9)), title=d.get(10, ''), text=d.get(11, ''),
                 conversation_id=text(d, 13, 14)) for d in notes]


def history(m, cache, log=print):
    rows, files = [], 0
    for path in sorted(cache):
        x = PATH.match(path)
        if not x:
            continue
        size, pages = cache[path]
        if 0 not in pages or len(pages) * 4096 < size:
            continue
        try:
            notes = parse(page_cache.file_bytes(m, size, pages))
        except (ValueError, IndexError):
            continue
        files += 1
        for r in notes:
            r.update(offset=pages[0], file_started_utc=_utc(int(x.group(2))), source=path)
            rows.append(r)
    rows.sort(key=lambda r: r['posted_utc'])
    log('    notification history: %d notifications from %d files' % (len(rows), files))
    return rows
