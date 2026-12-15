"""Firebase Cloud Messaging (push) messages queued by Google Play services, from its LevelDB store in RAM.

    /data/data/com.google.android.gms/files/fcm_queued_messages.ldb/   LevelDB; key = message id; value = protobuf:
        1  time the message was queued on the device (ms)
        2  the message: 3 sender id, 4 instance token, 5 app package, 6 collapse key, 7 data (key, value) pairs,
           9 message id, 17 time to live (s), 18 time sent (ms)
Data pairs are what the app's server sent (often a notification's title and text, a sender, or a JSON payload).
A message seen in several files or log records is shown once with Copies.
"""
import json
import re

from . import leveldb
from . import pbuf

STORE = re.compile(r'/fcm_queued_messages\.ldb/')
TEXT_KEYS = ('title', 'body', 'message', 'text', 'alert', 'subtitle', 'gcm.notification.title',
             'gcm.notification.body', 'sender_username', 'sender', 'ab_cnotif_header', 'ab_cnotif_body',
             'local_message', 'notification', 'msg', 'content', 'from_name', 'name')
COLUMNS = ['queued_utc', 'sent_utc', 'app', 'text', 'data', 'collapse_key', 'message_id', 'sender_id', 'ttl_s',
           'copies', 'store_file']


def _utc(ms):
    import datetime
    try:
        return datetime.datetime.fromtimestamp(ms / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S') \
            if isinstance(ms, int) and 946684800000 < ms < 2208988800000 else ''
    except (OverflowError, OSError, ValueError):
        return ''


def _json_text(v):
    """Display text inside a JSON value (title / body / message ...), if any."""
    try:
        j = json.loads(v)
    except ValueError:
        return []
    out = []

    def walk(o, depth=0):
        if depth > 6:
            return
        if isinstance(o, dict):
            for k, x in o.items():
                if isinstance(x, str) and k.lower() in TEXT_KEYS and x.strip():
                    out.append('%s: %s' % (k, x))
                else:
                    walk(x, depth + 1)
        elif isinstance(o, list):
            for x in o:
                walk(x, depth + 1)
    walk(j)
    return out


def messages(m, cache, log=print):
    found = {}
    for _path, store, fname, _kind, off, _seq, _state, key, val in leveldb.entries(m, cache, STORE.search):
        if not val:
            continue
        try:
            tree = pbuf.decode(bytes(val))
        except Exception:                                  # noqa: BLE001  not a message  # pylint: disable=broad-exception-caught
            continue
        top = dict((n, v) for n, v in tree if not isinstance(v, list))
        msg = next((v for n, v in tree if n == 2 and isinstance(v, list)), None)
        if msg is None:
            continue
        f = {}
        data = []
        for n, v in msg:
            if n == 7 and isinstance(v, list):
                d = dict((a, b) for a, b in v if not isinstance(b, list))
                data.append((str(d.get(1, '')), str(d.get(2, ''))))
            elif not isinstance(v, list):
                f.setdefault(n, v)
        if not f.get(5):
            continue
        text = []
        for k, v in data:
            if k.lower() in TEXT_KEYS and v.strip():
                text.extend(_json_text(v) if v[:1] in '{[' else ['%s: %s' % (k, v)])
            elif v[:1] in '{[':
                text.extend(_json_text(v))
        sender = next((v for k, v in data if k == 'google.c.sender.id'), f.get(3, ''))
        mid = f.get(9) or (bytes(key).decode('utf-8', 'replace') if key else '')
        k = (store, f.get(5), mid, top.get(1))
        if k in found:
            found[k]['_offs'].add(off)                 # copies = distinct places in the dump
            found[k]['copies'] = len(found[k]['_offs'])
            continue
        found[k] = dict(offset=off, queued_utc=_utc(top.get(1)), sent_utc=_utc(f.get(18)), app=f.get(5),
                        text='\n'.join(text)[:4000],
                        data='\n'.join('%s = %s' % kv for kv in data if kv[0] != 'google.c.sender.id')[:20000],
                        collapse_key=f.get(6, ''), message_id=mid, sender_id=sender, ttl_s=f.get(17, ''),
                        copies=1, _offs={off}, store_file='%s/%s' % (store, fname))
    rows = sorted(found.values(), key=lambda r: r['queued_utc'] or r['sent_utc'])
    for r in rows:
        r.pop('_offs', None)
    log('    FCM push messages: %d' % len(rows))
    return rows
