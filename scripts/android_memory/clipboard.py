"""Samsung clipboard history, from files cached in RAM.

Samsung keeps each clipboard item in its own folder as a serialized Java object:
    /data/clipboard/<id>/clip          (Android 9 and earlier; /data/semclipboard/<id>/clip later)
    /data/clipboard/clips.info         the history list, newest first (java.util.ArrayList of items)
An item's class names its kind (SemTextClipData, SemImageClipData, SemHtmlClipData, SemUriClipData...);
every item carries the time it was copied (mTimestamp, ms), the copying app's uid (mCallerUid), a clip ID
and a protected flag. An image item names its image file, which is listed with whether it was in RAM.
Items whose clip file was in RAM but which are not in the history list were removed from the history.
"""
import datetime
import re

from . import java_serial
from . import page_cache

CLIP = re.compile(r'^/data/(sem)?clipboard/([^/]+)/clip$')
INDEX = re.compile(r'^/data/(sem)?clipboard/clips\.info$')
META = {'@class', '@data', 'mCallerUid', 'mIsProtected', 'mTimestamp', 'mType', 'mClipData', 'mClipId', 'mLabel',
        'mInitBaseValueCheck', 'mInitBaseValue', 'mExtraDataPath', 'mExtraParcelFdData', 'mExtraParcelFd'}
COLUMNS = ['history_position', 'copied_utc', 'kind', 'content', 'image_path', 'image_in_ram', 'caller_uid',
           'protected', 'clip_id', 'label', 'in_history', 'other_fields', 'clip_file']


def _ms(v):
    try:
        return datetime.datetime.fromtimestamp(int(v) / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def _kind(cls):
    name = (cls or '').rsplit('.', 1)[-1]
    x = re.match(r'Sem(\w+?)ClipData$', name)
    return x.group(1).lower() if x else name


def _paths(v, out):
    """Item folders named in the history list, in list order."""
    if isinstance(v, dict):
        d = v.get('mDir')
        if isinstance(d, dict) and isinstance(d.get('path'), str):
            out.append(d['path'])
        for x in v.get('@data', []) if isinstance(v.get('@data'), list) else []:
            _paths(x, out)
    elif isinstance(v, list):
        for x in v:
            _paths(x, out)
    return out


def _cut(v):
    if isinstance(v, str) and '\0' in v:
        return v.split('\0', 1)[0] + ' (cut: a page of this item was not in RAM)'
    return v


def items(m, cache, log=print):
    order, listed = {}, set()                           # listed: the clipboard folders whose history list was read
    for path, (size, pages) in cache.items():
        if INDEX.match(path) and pages:
            try:
                for i, d in enumerate(_paths(java_serial.loads(page_cache.file_bytes(m, size, pages)), []), 1):
                    order.setdefault(d, i)
            except java_serial.Error:
                continue
            if len(pages) == (size + 4095) // 4096:     # a whole list, empty or not, can say an item is not in it
                listed.add(path.rsplit('/', 1)[0])
    rows = []
    for path, (size, pages) in sorted(cache.items()):
        if not CLIP.match(path) or 0 not in pages:
            continue
        try:
            objs = java_serial.loads(page_cache.file_bytes(m, size, pages))
        except java_serial.Error as ex:
            log('    clipboard: %s not decoded: %s' % (path, ex))
            continue
        o = next((x for x in objs if isinstance(x, dict)), None)
        if o is None:
            continue
        folder = path.rsplit('/', 1)[0]
        img = o.get('mImagePath') if isinstance(o.get('mImagePath'), str) else ''
        other = {k: v for k, v in o.items() if k not in META and k != 'mImagePath' and v not in (None, '', [], {})}
        texts = [v for k, v in other.items() if isinstance(v, str)]
        content = img or (texts[0] if texts else '')
        rest = {k: v for k, v in other.items() if v is not content}
        if len(pages) < (size + 4095) // 4096:                       # a missing page reads as zeros
            content, rest = _cut(content), {k: _cut(v) for k, v in rest.items()}
        rows.append(dict(offset=pages[0], history_position=order.get(folder), copied_utc=_ms(o.get('mTimestamp')),
                         kind=_kind(o.get('@class')), content=content, image_path=img,
                         image_in_ram=(('%d of %d pages' % (len(cache[img][1]), (cache[img][0] + 4095) // 4096))
                                       if img in cache else 'no') if img else '',
                         caller_uid=o.get('mCallerUid'), protected=o.get('mIsProtected'), clip_id=o.get('mClipId'),
                         label=o.get('mLabel') if isinstance(o.get('mLabel'), str) else '',
                         in_history='yes' if folder in order else ('no' if folder.rsplit('/', 1)[0] in listed else
                                                                   'unknown (history list not in RAM)'),
                         other_fields=str(rest)[:2000] if other else '',
                         clip_file=path))
    rows.sort(key=lambda r: (r['history_position'] is None, r['history_position'] or 0, r['copied_utc']))
    log('    clipboard: %d items (%d in the history list)' % (len(rows), sum(1 for r in rows if r['in_history'] == 'yes')))
    return rows
