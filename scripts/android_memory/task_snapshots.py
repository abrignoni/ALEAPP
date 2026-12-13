"""Recent-app screenshots (task snapshots) and recent task records, from files cached in RAM.

Android saves a screenshot of each recent task for the app switcher:
    /data/system_ce/<user>/snapshots/<task id>.jpg            full size
    /data/system_ce/<user>/snapshots/<task id>_reduced.jpg    reduced size
    /data/system_ce/<user>/snapshots/<task id>.proto          TaskSnapshotProto (orientation, insets,
                                                              windowing mode, top activity on Android 10+)
and a record of each recent task:
    /data/system_ce/<user>/recent_tasks/<task id>_task.xml    task id, activity, user, uid, last used
(text XML, or Android binary XML on Android 12+).
Files come from the page cache (open files and cached closed files); a screenshot is listed with how
many of its pages were in RAM. The app of a task is taken from its task record, from the snapshot's
top activity, or from Activity Manager events carrying the same task id (matched later, by the artifact).
"""
import datetime
import hashlib
import re

from . import page_cache
from . import prefs_xml

SNAP = re.compile(r'^/data/system_ce/(\d+)/snapshots/(\d+)(_reduced)?\.(jpg|png|proto)$')
TASK = re.compile(r'^/data/system_ce/(\d+)/recent_tasks/(\d+)_task\.xml$')
COLUMNS = ['user', 'task_id', 'app', 'activity', 'last_used_utc', 'image', 'image_kind', 'width', 'height',
           'image_pages', 'image_pages_in_ram', 'image_sha256', 'orientation', 'windowing_mode',
           'is_real_snapshot', 'effective_uid', 'calling_package', 'image_path']
PROTO_FIELDS = {1: 'orientation', 2: 'inset_left', 3: 'inset_top', 4: 'inset_right', 5: 'inset_bottom',
                6: 'is_real_snapshot', 7: 'windowing_mode', 8: 'system_ui_visibility', 9: 'is_translucent',
                10: 'top_activity_component', 11: 'scale', 12: 'id'}
ORIENTATION = {1: 'portrait', 2: 'landscape'}


def _proto(b):
    """Flat protobuf fields {number: value} (varints, strings, 32-bit floats)."""
    out, p = {}, 0
    try:
        while p < len(b):
            key, p = _varint(b, p)
            num, wt = key >> 3, key & 7
            if wt == 0:
                v, p = _varint(b, p)
            elif wt == 2:
                n, p = _varint(b, p)
                v = b[p:p + n].decode('utf-8', 'replace')
                p += n
            elif wt == 5:
                import struct
                v = round(struct.unpack_from('<f', b, p)[0], 4)
                p += 4
            elif wt == 1:
                p += 8
                continue
            else:
                break
            out[num] = v
    except IndexError:
        pass
    return out


def _varint(b, p):
    v = s = 0
    while True:
        c = b[p]
        p += 1
        v |= (c & 0x7f) << s
        s += 7
        if c < 0x80:
            return v, p


def _size(b):
    """(width, height) of a JPEG or PNG from its header, or (None, None)."""
    import struct
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    p = 2
    while p + 9 < len(b) and b[:2] == b'\xff\xd8':
        if b[p] != 0xff:
            break
        mk, ln = b[p + 1], struct.unpack('>H', b[p + 2:p + 4])[0]
        if mk in (0xc0, 0xc1, 0xc2):
            h, w = struct.unpack('>HH', b[p + 5:p + 9])
            return w, h
        p += 2 + ln
    return None, None


def _ms(v):
    try:
        return datetime.datetime.fromtimestamp(int(v) / 1000, datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
    except (TypeError, ValueError, OverflowError, OSError):
        return ''


def tasks(m, cache, log=print):
    """Rows: one per screenshot file, plus one per task that has a record or metadata but no screenshot."""
    meta, meta_off, rec, imgs = {}, {}, {}, []
    for path, (size, pages) in cache.items():
        x = SNAP.match(path)
        if x:
            user, tid, reduced, ext = x.groups()
            key = (int(user), int(tid))
            if ext == 'proto':
                meta[key] = _proto(page_cache.file_bytes(m, size, pages))
                meta_off[key] = pages[min(pages)] if pages else None
            else:
                imgs.append((key, 'reduced' if reduced else 'full', path, size, pages))
            continue
        x = TASK.match(path)
        if x:
            root = prefs_xml._parse(page_cache.file_bytes(m, size, pages))  # pylint: disable=protected-access
            if root is not None and root.tag == 'task':
                rec[(int(x.group(1)), int(x.group(2)))] = (dict(root.attrib), pages[min(pages)])
    rows = []

    def base(key):
        r, _off = rec.get(key, ({}, None))
        p = meta.get(key, {})
        act = r.get('real_activity') or p.get(10) or ''
        return dict(user=key[0], task_id=key[1], app=act.split('/')[0] if act else '', activity=act,
                    last_used_utc=_ms(r.get('last_time_moved')) if r.get('last_time_moved') else '',
                    orientation=ORIENTATION.get(p.get(1), p.get(1, '')), windowing_mode=p.get(7, ''),
                    is_real_snapshot=p.get(6, ''), effective_uid=r.get('effective_uid', ''),
                    calling_package=r.get('calling_package', ''))
    seen = set()
    for key, kind, path, size, pages in sorted(imgs):
        b = page_cache.file_bytes(m, size, pages)
        n = (size + 4095) // 4096
        w, h = _size(b)
        row = base(key)
        row.update(offset=pages[min(pages)], image=path.rsplit('/', 1)[-1], image_kind=kind, width=w, height=h,
                   image_pages=n, image_pages_in_ram=len(pages), image_sha256=hashlib.sha256(b).hexdigest(),
                   image_path=path)
        rows.append(row)
        seen.add(key)
    for key in sorted((set(meta) | set(rec)) - seen):
        row = base(key)
        off = rec[key][1] if key in rec else meta_off.get(key)    # the task record, else the snapshot .proto
        row.update(offset=off or 0, image='', image_kind='no screenshot in RAM', width=None, height=None,
                   image_pages=None, image_pages_in_ram=None, image_sha256='', image_path='')
        rows.append(row)
    log('    task snapshots: %d screenshots, %d tasks with records or metadata' % (len(imgs), len(set(meta) | set(rec))))
    return rows
