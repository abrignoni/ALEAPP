"""Android RAM dump parser stages used by the Android Memory artifacts.

Nothing here is tied to one device or case: formats are recognised by their structure,
and the event-tag list is read from the dump itself (built-in AOSP list as a fallback).

Every row carries `offset` (decimal) and `offset_hex`: the byte position in the dump,
so it can be checked in a hex viewer (go to offset).
"""
import collections, csv, datetime, os, re, struct

from . import inode_cache, kernel_log, kernel_procs, logd_records, net_sockets, page_cache, prefs_xml, parscan, task_snapshots, clipboard, installed_apps, usage_stats, instagram_pending, fcm_messages, kernel_mm, dentry_names, notification_history, notification_policy, system_state, app_search_index, browser_memory, zram

UTC = datetime.timezone.utc
DUMP_PATH = None                                    # the dump file, for scans run in parallel processes
PAGE_CACHE = {}                                     # path -> (size, pages), set by the kernel stage
T_MIN = T_MAX = 0                                   # set from --years in main()


def iso(sec, nsec=0):
    return datetime.datetime.fromtimestamp(sec, UTC).strftime('%Y-%m-%d %H:%M:%S') + '.%03d' % (nsec // 1_000_000)


def printable(b):
    return all(32 <= c < 127 for c in b)


# ================================================================ system properties
# bionic prop_info (Android 8+):  u32 serial | char value[92] | char name[] \0
# The top byte of `serial` is the value's length, which makes a strong structural check.
PROP_NAME = re.compile(rb'[a-z][a-z0-9_\-]{0,40}(?:\.[A-Za-z0-9_\-]{1,60}){1,12}\x00')
# "name=value" lines (kernel log, build.prop / default.prop copies). Standard Android namespaces only.
PROP_TEXT = re.compile(rb'((?:ro|persist|sys|gsm|vendor|init|dalvik|net|wifi|ril|security|telephony)'
                       rb'\.[A-Za-z0-9_.\-]{2,90})=([\x20-\x7e]{1,92}?)(?=[\n\x00\r])')


def _slice_start(m, a, seps=b'\x00\n'):
    """A start at or before a where no match of a separator-free pattern can straddle: just after the
    last separator byte before a. Matches of PROP_NAME, PROP_TEXT and TAGLINE never contain one."""
    if a == 0:
        return 0
    best = max(m.rfind(bytes([c]), max(0, a - 4096), a) for c in seps)
    return best + 1 if best >= 0 else max(0, a - 4096)


def _props(m, a, b):
    """Worker: property rows whose match starts in [a, b)."""
    rows = []
    s0 = _slice_start(m, a)
    for x in PROP_NAME.finditer(m, s0, min(len(m), b + 4096)):
        h = x.start()
        if h >= b:
            break
        if h < a or h % 4 or h < 96:
            continue
        serial = struct.unpack_from('<I', m, h - 96)[0]
        vlen = serial >> 24
        raw = m[h - 92:h]
        val = raw[:vlen]
        if vlen == 0 or vlen > 91 or raw[vlen] != 0 or not printable(val):
            continue
        if raw[vlen:].count(0) != 92 - vlen:            # bionic zero-fills the rest of the value field
            continue
        rows.append(dict(source='prop_info', name=x.group(0)[:-1].decode(), value=val.decode(),
                         offset=h - 96, _span=(h - 96, x.end())))
    for x in PROP_TEXT.finditer(m, s0, min(len(m), b + 4096)):
        if x.start() >= b:
            break
        if x.start() >= a:
            rows.append(dict(source='text', name=x.group(1).decode(), value=x.group(2).decode(),
                             offset=x.start()))
    return rows


def scan_props(m):
    rows = parscan.scan(DUMP_PATH, m, _props)
    # one pass in the old code listed prop_info records before text lines; keep that order
    return [r for r in rows if r['source'] == 'prop_info'] + [r for r in rows if r['source'] == 'text']


# ================================================================ event-log tags
TAGLINE = re.compile(rb'(?<=\n)(\d{4,6}) ([a-z][a-z0-9_]{2,60})(?: \(([^\n]{0,400})\))?(?=\n)')

# Fallback if the dump holds no copy of /system/etc/event-log-tags (AOSP, common AM tags).
AOSP_TAGS = {
    30001: ('am_finish_activity', ['User', 'Token', 'Task ID', 'Component Name', 'Reason']),
    30004: ('am_create_task', ['User', 'Task ID']),
    30005: ('am_create_activity', ['User', 'Token', 'Task ID', 'Component Name', 'Action', 'MIME Type', 'URI', 'Flags']),
    30006: ('am_restart_activity', ['User', 'Token', 'Task ID', 'Component Name']),
    30007: ('am_resume_activity', ['User', 'Token', 'Task ID', 'Component Name']),
    30010: ('am_proc_bound', ['User', 'PID', 'Process Name']),
    30011: ('am_proc_died', ['User', 'PID', 'Process Name']),
    30013: ('am_pause_activity', ['User', 'Token', 'Component Name']),
    30014: ('am_proc_start', ['User', 'PID', 'UID', 'Process Name', 'Type', 'Component']),
    30023: ('am_kill', ['User', 'PID', 'Process Name', 'OomAdj', 'Reason']),
    30021: ('am_on_paused_called', ['User', 'Component Name', 'Reason']),
    30022: ('am_on_resume_called', ['User', 'Component Name', 'Reason']),
}


def _taglines(m, a, b):
    """Worker: (offset, number, name, fields, end) for tag-list lines starting in [a, b)."""
    out = []
    for x in TAGLINE.finditer(m, _slice_start(m, a, b'\n'), min(len(m), b + 4096)):
        if x.start() >= b:
            break
        if x.start() >= a:
            fields = tuple(re.findall(r'\(([^|)]+)\|', '(' + (x.group(3) or b'').decode('latin1')))
            out.append((x.start(), int(x.group(1)), x.group(2).decode(), fields, x.end()))
    return out


def load_event_tags(m, order=None):
    """Read event-log-tags text found in memory; majority vote per tag number. order: lines that cross an unproven
    page edge are left out."""
    votes = collections.defaultdict(collections.Counter)
    first = {}
    for off, num, name, fields, end in parscan.scan(DUMP_PATH, m, _taglines):
        if order is not None and order.gaps(off, end):
            continue
        votes[num][(name, fields)] += 1
        first.setdefault((num, name, fields), off)
    tags = {}
    for num, c in votes.items():
        (name, fields), n = c.most_common(1)[0]
        tags[num] = dict(name=name, fields=list(fields), source='dump', seen=n,
                         offset=first[(num, name, fields)])
    for num, (name, fields) in AOSP_TAGS.items():
        tags.setdefault(num, dict(name=name, fields=fields, source='builtin', seen=0, offset=0))
    return tags


def decode_payload(m, p, end):
    """Decode one binary event value at p. Returns (value, new_p) or raises ValueError."""
    t = m[p]
    p += 1
    if t == 0:                                   # int32
        return struct.unpack_from('<i', m, p)[0], p + 4
    if t == 1:                                   # int64
        return struct.unpack_from('<q', m, p)[0], p + 8
    if t == 4:                                   # float
        return round(struct.unpack_from('<f', m, p)[0], 4), p + 4
    if t == 2:                                   # string
        n = struct.unpack_from('<I', m, p)[0]
        if n > 1024 or p + 4 + n > end:
            raise ValueError
        s = m[p + 4:p + 4 + n]
        if not printable(s):
            raise ValueError
        return s.decode(), p + 4 + n
    if t == 3:                                   # list
        n = m[p]
        p += 1
        if not 1 <= n <= 16:
            raise ValueError
        out = []
        for _ in range(n):
            if p >= end or m[p] == 3:            # a list inside a list is not an event value
                raise ValueError
            v, p = decode_payload(m, p, end)
            if isinstance(v, list):
                raise ValueError
            out.append(v)
        return out, p
    raise ValueError


def ok_time(sec, nsec):
    return T_MIN < sec < T_MAX and nsec < 1_000_000_000


HEADER_SIZE = {'logger_entry_v4': 28, 'logger_entry_v3': 24, 'compact': 20}


def find_header(m, h):
    """Look for a record header in front of the event payload at h.

    logger_entry v4: u16 len | u16 hdr_size=28 | i32 pid | u32 tid | u32 sec | u32 nsec | u32 lid | u32 uid
    logger_entry v3: same without uid, hdr_size=24
    compact:         u32 id  | u32 sec | u32 nsec | u32 lid | u32 uid     (seen in kernel-side copies)
    Returns dict of header fields or None.
    """
    EVENT_LOGS = (2, 5, 6)                                    # events, stats, security
    if h >= 28:
        _ln, hs, pid, tid, sec, nsec, lid, uid = struct.unpack_from('<HHiIIIII', m, h - 28)
        if hs == 28 and ok_time(sec, nsec) and lid in EVENT_LOGS and 0 < pid < 4194304:
            return dict(header='logger_entry_v4', pid=pid, tid=tid, uid=uid, sec=sec, nsec=nsec)
    if h >= 24:
        _ln, hs, pid, tid, sec, nsec, lid = struct.unpack_from('<HHiIIII', m, h - 24)
        if hs == 24 and ok_time(sec, nsec) and lid in EVENT_LOGS and 0 < pid < 4194304:
            return dict(header='logger_entry_v3', pid=pid, tid=tid, uid=None, sec=sec, nsec=nsec)
    if h >= 20:
        xid, sec, nsec, lid, uid = struct.unpack_from('<IIIII', m, h - 20)
        if ok_time(sec, nsec) and lid in EVENT_LOGS and uid < 0x7fffffff and 0 < xid < 4194304:
            return dict(header='compact', pid=None, tid=xid, uid=uid, sec=sec, nsec=nsec)
    return None


NAMED = {'pid': 'f_pid', 'uid': 'f_uid', 'process_name': 'f_process', 'process': 'f_process',
         'component': 'f_component', 'component_name': 'f_component', 'reason': 'f_reason',
         'type': 'f_type', 'user': 'f_user', 'task_id': 'f_task_id', 'package': 'f_package',
         'package_name': 'f_package'}


def _events(m, a, b, wanted, t_min, t_max):
    """Worker: event rows whose tag starts in [a, b). The time range is passed in because a new process
    does not have the T_MIN / T_MAX that main() set."""
    global T_MIN, T_MAX  # pylint: disable=global-statement
    T_MIN, T_MAX = t_min, t_max
    alt = b'|'.join(re.escape(struct.pack('<I', n)) for n in wanted)
    # A pattern that starts with the tag bytes lets the engine jump between candidates; each search
    # restarts one byte after the last hit, so a record starting inside a chance match is not stepped over.
    rx = re.compile(b'(?:' + alt + rb')(?:\x03[\x01-\x10][\x00-\x04]|[\x00-\x02\x04])')
    rows = []
    end, pos = min(len(m), b + 8), a
    while True:
        x = rx.search(m, pos, end)
        if x is None:
            break
        h = x.start()
        pos = h + 1
        if h >= b:
            break
        tag = struct.unpack_from('<I', m, h)[0]
        try:
            val, endp = decode_payload(m, h + 4, h + 4 + 4096)
        except (ValueError, struct.error, IndexError):
            continue
        if not isinstance(val, list):
            val = [val]
        t = wanted[tag]
        fields = t['fields']
        if t['source'] == 'dump' and fields and len(fields) != len(val):
            continue
        hd = find_header(m, h)
        if not hd and not any(isinstance(v, str) for v in val) and len(val) < 3:
            continue           # a short, numbers-only record with no record header is too weak to trust
        row = dict(offset=h, _span=(h - HEADER_SIZE[hd['header']] if hd else h, endp), tag=tag, event=t['name'], header='none',
                   fields=' | '.join(fields), values=' | '.join(map(str, val)))
        if hd:
            row.update(time_utc=iso(hd['sec'], hd['nsec']), writer_pid=hd['pid'], writer_tid=hd['tid'],
                       writer_uid=hd['uid'], header=hd['header'], _sort=hd['sec'] * 10**9 + hd['nsec'])
        for i, f in enumerate(fields[:len(val)]):
            col = NAMED.get(f.strip().lower().replace(' ', '_'))
            if col and col not in row:
                row[col] = val[i]
        rows.append(row)
    return rows


def scan_events(m, tags, prefixes=None):
    wanted = {n: t for n, t in tags.items() if not prefixes or t['name'].startswith(prefixes)}
    if not wanted:
        return []
    return parscan.scan(DUMP_PATH, m, _events, (wanted, T_MIN, T_MAX))


# ================================================================ carved SQLite rows
PHONE_RX = re.compile(r'(?<![\w@])\+?\(?\d{1,3}\)?[ \-]?\(?\d{3}\)?[ \-]?\d{3}[ \-]?\d{4}(?![\w])|\d{6,15}@s\.whatsapp\.net')
NCOLS_STORED = 40


def enrich_carved(r):
    """Add generic helper columns: decoded timestamps, phone-like values, a text preview."""
    vals = r['values'] or []
    times, phones, texts = [], [], []
    for v in vals:
        if isinstance(v, int) and not isinstance(v, bool):
            for div, unit in ((1000, 'ms'), (1, 's')):
                if T_MIN < v / div < T_MAX and (unit == 'ms' or v < 10**10):
                    times.append(iso(v // div, (v % div) * 10**6 if div == 1000 else 0))
                    break
        elif isinstance(v, str):
            if PHONE_RX.fullmatch(v.strip()) or v.startswith('tel:'):
                phones.append(v)
            elif len(v) >= 3 and not v.startswith('<blob'):
                texts.append(v)
    r['times_utc'] = ' | '.join(times)
    r['phones'] = ' | '.join(phones)
    r['text'] = ' | '.join(t[:200] for t in texts)[:1000]
    for i in range(NCOLS_STORED):
        r['c%d' % i] = vals[i] if i < len(vals) else None
    r['overflow'] = int(r['overflow'])
    return r


# ================================================================ kernel processes and open files
def _boot_times(anchors, bypid):
    """Wall-clock time minus time since boot, for each process start in anchors whose process is still running."""
    deltas = []
    for _off, t, _ev, pid, uid, _name in anchors:
        p = bypid.get(pid)
        if t and p and p['real_start_since_boot_s'] and p['uid'] == uid:
            wall = datetime.datetime.strptime(t, '%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=UTC).timestamp()
            deltas.append(wall - p['real_start_since_boot_s'])
    return deltas


def _boot_anchors(db, starts, bypid):
    """(estimates of the boot time, where they are from). Boot time = the wall-clock time a process started minus its start
    time since boot: from timed am_proc_start events or, when none is of a process still running, from logd
    "Start proc <pid>:<name>/<uid>" lines."""
    deltas = _boot_times(starts, bypid)
    if deltas or not db.execute("SELECT 1 FROM sqlite_master WHERE name='logd'").fetchone():
        return deltas, 'am_proc_start events'
    anchors = []
    for off, t, msg in db.execute("SELECT offset, time_utc, message FROM logd WHERE tag='ActivityManager' "
                                  "AND message LIKE 'Start proc %'"):
        x = re.match(r'Start proc (\d+):([^/ ]+)/(u(\d+)a(\d+)|\d+)', msg or '')
        if x:
            uid = (int(x.group(4)) * 100000 + 10000 + int(x.group(5))) if x.group(4) else int(x.group(3))
            anchors.append((off, t, 'logd', int(x.group(1)), uid, x.group(2)))
    return _boot_times(anchors, bypid), 'logd "Start proc" lines'


def run_kernel_stage(m, db, outdir, order=None):
    k = kernel_procs.calibrated(m, log=lambda s: print(s, flush=True))
    procs = k.processes()

    # Activity Manager events (if the events stage ran) give full process names and wall-clock anchors
    am = []
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='events'").fetchone():
        am = db.execute("SELECT offset, time_utc, event, f_pid, f_uid, f_process FROM events "
                        "WHERE event = 'am_proc_start' AND f_pid IS NOT NULL").fetchall()
    starts = am

    deltas, anchor_src = _boot_anchors(db, starts, {p['pid']: p for p in procs})
    boot = sorted(deltas)[len(deltas) // 2] if deltas else None
    if boot:
        print('    boot time (from %d process starts in %s): %s UTC, spread %.3f s'
              % (len(deltas), anchor_src, iso(int(boot), int((boot % 1) * 1e9)), max(deltas) - min(deltas)), flush=True)

    full_name = {}
    for _off, _t, _ev, pid, uid, name in starts:
        full_name[(pid, uid)] = name
    for p in procs:
        p['start_utc'] = (iso(int(boot + p['real_start_since_boot_s']),
                              int(((boot + p['real_start_since_boot_s']) % 1) * 1e9))
                          if boot is not None and p['real_start_since_boot_s'] is not None else None)
        p['full_name_from_am_proc_start'] = full_name.get((p['pid'], p['uid']))
        p['am_proc_start_seen'] = int((p['pid'], p['uid']) in full_name)

    # open files, and the same struct file shared between processes (both directions)
    files, holders = [], collections.defaultdict(list)
    for p in procs:
        n = 0
        for fd, fo, path, fstype in k.open_files(p['offset']):
            files.append(dict(offset=fo if fo is not None else p['offset'], pid=p['pid'], comm=p['comm'],
                              fd=fd, path=path, fs_type=fstype, struct_file=fo, process_offset=p['offset']))
            if fo is not None:
                holders[fo].append(p['pid'])
            n += 1
        p['open_fd_count'] = n
    for f in files:
        others = sorted(set(holders.get(f['struct_file'], ())) - {f['pid']})
        f['also_open_in_pids'] = ' '.join(map(str, others[:50]))
        f['process_offset_hex'] = '0x%X' % f['process_offset']

    write_table(db, outdir, 'processes', procs,
                ['pid', 'ppid', 'uid', 'comm', 'full_name_from_am_proc_start', 'parent_comm', 'start_utc',
                 'start_since_boot_s', 'real_start_since_boot_s', 'open_fd_count', 'am_proc_start_seen',
                 'tgid', 'task_struct'])
    write_table(db, outdir, 'open_files', files,
                ['pid', 'comm', 'fd', 'path', 'fs_type', 'also_open_in_pids', 'process_offset_hex', 'struct_file'])
    mm = None
    try:                                                     # command lines, mapped files, removable storage
        mm = kernel_mm.MM(k, log=lambda s: print(s, flush=True))
        if mm.ok:
            gone, live, n = mm.swapped_pages()
            print('    process memory: %d of %d page entries of %d processes are of pages swapped out of RAM%s'
                  % (gone, gone + live, n, '. Command lines and logd messages on such pages are read from zram when it is found'
                     if gone else ''), flush=True)
            if gone:
                mm.swap = zram.lazy(k, mm.phys, mm.levels, log=lambda s: print(s, flush=True), path=DUMP_PATH)
        cmd, maps, storage = mm.collect()
        zram.report('pages of command lines', log=lambda s: print(s, flush=True))
    except Exception as ex:                                  # noqa: BLE001  never stop the stage  # pylint: disable=broad-exception-caught
        _reader_failed(db, 'process memory', ex, 'process_command_lines', 'process_mapped_files', 'removable_storage',
                       'browser_memory_searches')
        cmd, maps, storage = [], [], []
    try:                                                     # searches in the memory of browser processes
        searches = browser_memory.scan(k, mm, log=lambda s: print(s, flush=True)) if mm is not None else []
    except Exception as ex:                                  # noqa: BLE001  never stop the stage  # pylint: disable=broad-exception-caught
        _reader_failed(db, 'browser memory', ex, 'browser_memory_searches')
        searches = []
    write_table(db, outdir, 'browser_memory_searches', searches, browser_memory.COLUMNS)
    write_table(db, outdir, 'process_command_lines', cmd, kernel_mm.CMD_COLUMNS)
    write_table(db, outdir, 'process_mapped_files', maps, kernel_mm.MAP_COLUMNS)
    write_table(db, outdir, 'removable_storage', storage, kernel_mm.MOUNT_COLUMNS)
    # kernel log lines (Samsung text buffer), from this boot and earlier ones still in RAM
    read_table(db, outdir, 'kernel_log', lambda: kernel_log.read(k.m, DUMP_PATH, log=lambda s: print(s, flush=True), order=order),
                kernel_log.COLUMNS)
    # network connections: the sockets among the open files
    uids = {p['pid']: p.get('uid') for p in procs}
    for f in files:
        f.setdefault('uid', uids.get(f['pid']))
    read_table(db, outdir, 'network_connections', lambda: net_sockets.connections(k, files, log=lambda s: print(s, flush=True)),
                net_sockets.COLUMNS)
    # file contents from the page cache (rebuilt files; the sqlite stage reads the databases among them)
    cached, cache = page_cache.rebuild(k, files, outdir, log=lambda s: print(s, flush=True))
    # files no process had open but the kernel still caches (found through each file system's inode list)
    more, where = inode_cache.cached_files(k, files, log=lambda s: print(s, flush=True)) if cache else ({}, {})
    added = {p: v for p, v in more.items() if p not in cache or len(v[1]) > len(cache[p][1])}
    saved = page_cache.save_files(k.m, added, outdir) if outdir and added else {}
    cached = [r for r in cached if r['path'] not in added]
    for p, (size, pages) in sorted(added.items()):
        n = (size + 4095) // 4096
        rel, digest = saved.get(p, ('', ''))
        cached.append(dict(offset=where[p], path=p, size=size, pages=n, pages_in_ram=len(pages),
                           holes=n - len(pages), complete=int(len(pages) == n), saved_as=rel, sha256=digest,
                           found_via='cached inode', first_page_offset_hex='0x%X' % pages[min(pages)]))
    cache.update(added)
    PAGE_CACHE.clear()
    PAGE_CACHE.update(cache)
    write_table(db, outdir, 'cached_files', cached,
                ['path', 'size', 'pages', 'pages_in_ram', 'holes', 'complete', 'found_via', 'saved_as', 'sha256',
                 'first_page_offset_hex'])
    try:                                                     # every cached name, with and without a file
        L = inode_cache.calibrate(k, files, log=lambda s: None) if getattr(k, 'PC', None) else None
        dnames = dentry_names.names(k, files, L, cache, log=lambda s: print(s, flush=True))
    except Exception as ex:                                  # noqa: BLE001  never stop the stage  # pylint: disable=broad-exception-caught
        _reader_failed(db, 'name cache', ex, 'cached_names')
        dnames = []
    write_table(db, outdir, 'cached_names', dnames, dentry_names.COLUMNS)
    read_table(db, outdir, 'app_settings', lambda: prefs_xml.settings(k.m, cache, log=lambda s: print(s, flush=True)),
                prefs_xml.COLUMNS)
    read_table(db, outdir, 'task_snapshots', lambda: task_snapshots.tasks(k.m, cache, log=lambda s: print(s, flush=True)),
                task_snapshots.COLUMNS)
    read_table(db, outdir, 'clipboard', lambda: clipboard.items(k.m, cache, log=lambda s: print(s, flush=True)),
                clipboard.COLUMNS)
    read_table(db, outdir, 'app_search_index', lambda: app_search_index.scan(k.m, cache, log=lambda s: print(s, flush=True)),
                app_search_index.COLUMNS)
    read_table(db, outdir, 'installed_apps', lambda: installed_apps.apps(k.m, cache, log=lambda s: print(s, flush=True)),
                installed_apps.COLUMNS)
    read_table(db, outdir, 'device_users', lambda: installed_apps.users(k.m, cache, log=lambda s: print(s, flush=True)),
                installed_apps.USER_COLUMNS)
    try:
        ua, ue = usage_stats.usage(k.m, cache, log=lambda s: print(s, flush=True))
    except Exception as ex:                                  # noqa: BLE001  never stop the stage  # pylint: disable=broad-exception-caught
        _reader_failed(db, 'usage stats', ex, 'usage_stats_apps', 'usage_stats_events')
        ua, ue = [], []
    write_table(db, outdir, 'usage_stats_apps', ua, usage_stats.APP_COLUMNS)
    write_table(db, outdir, 'usage_stats_events', ue, usage_stats.EVENT_COLUMNS)
    read_table(db, outdir, 'graphics_stats', lambda: usage_stats.graphics(k.m, cache, log=lambda s: print(s, flush=True)),
                usage_stats.GRAPHICS_COLUMNS)
    read_table(db, outdir, 'instagram_pending',
                lambda: instagram_pending.uploads(k.m, cache, log=lambda s: print(s, flush=True)), instagram_pending.COLUMNS)
    read_table(db, outdir, 'fcm_messages', lambda: fcm_messages.messages(k.m, cache, log=lambda s: print(s, flush=True)),
                fcm_messages.COLUMNS)
    read_table(db, outdir, 'notification_history',
                lambda: notification_history.history(k.m, cache, log=lambda s: print(s, flush=True)), notification_history.COLUMNS)
    read_table(db, outdir, 'notification_channels',
                lambda: notification_policy.channels(k.m, cache, log=lambda s: print(s, flush=True)),
                notification_policy.CHANNEL_COLUMNS)
    read_table(db, outdir, 'notification_access',
                lambda: notification_policy.access(k.m, cache, log=lambda s: print(s, flush=True)),
                notification_policy.ACCESS_COLUMNS)
    read_table(db, outdir, 'app_ops', lambda: system_state.app_ops(k.m, cache, log=lambda s: print(s, flush=True)),
                system_state.APPOPS_COLUMNS)
    read_table(db, outdir, 'app_op_events', lambda: system_state.app_op_events(k.m, cache, log=lambda s: print(s, flush=True)),
                system_state.OPEVENT_COLUMNS)
    read_table(db, outdir, 'runtime_permissions', lambda: system_state.permissions(k.m, cache, log=lambda s: print(s, flush=True)),
                system_state.PERMISSION_COLUMNS)
    read_table(db, outdir, 'bluetooth_devices', lambda: system_state.bluetooth(k.m, cache, log=lambda s: print(s, flush=True)),
                system_state.BT_COLUMNS)
    read_table(db, outdir, 'android_settings', lambda: system_state.settings(k.m, cache, log=lambda s: print(s, flush=True)),
                system_state.SETTING_COLUMNS)
    read_table(db, outdir, 'scheduled_jobs', lambda: system_state.jobs(k.m, cache, log=lambda s: print(s, flush=True)),
                system_state.JOB_COLUMNS)
    read_table(db, outdir, 'device_admins', lambda: system_state.device_admins(k.m, cache, log=lambda s: print(s, flush=True)),
                system_state.ADMIN_COLUMNS)
    read_table(db, outdir, 'wifi_config', lambda: system_state.wifi(k.m, cache, log=lambda s: print(s, flush=True)),
                system_state.WIFI_COLUMNS)
    if outdir and cache:
        write_table(db, outdir, 'rebuilt_databases', page_cache.save_databases(
            k.m, cache, outdir, log=lambda s: print(s, flush=True)), page_cache.DATABASE_COLUMNS)
    # device timeline: when the kernel booted and the newest process start (lower bound for acquisition)
    timeline = []
    if boot is not None:
        timeline.append(dict(offset=k.init, time_utc=iso(int(boot), int((boot % 1) * 1e9)), item='device booted',
                             source='kernel start times of %d processes matched to %s '
                                    '(spread %.3f s); offset = init (PID 1) task' % (len(deltas), anchor_src, max(deltas) - min(deltas))))
        newest = max((p for p in procs if p['start_utc']), key=lambda p: p['real_start_since_boot_s'])
        timeline.append(dict(offset=newest['offset'], time_utc=newest['start_utc'],
                             item='newest process start (dump taken after this)',
                             source='PID %s %s, %.1f s after boot' % (newest['pid'], newest['comm'],
                                                                       newest['real_start_since_boot_s'])))
    write_table(db, outdir, 'device_timeline', timeline, ['time_utc', 'item', 'source'])

    def neg(v):                                              # offsets stored as distances before comm
        return -v if v is not None else 'unknown'
    write_table(db, outdir, 'kernel_layout',
                [dict(offset=0, item=kk, value=str(v)) for kk, v in
                 [('memory layout', k.banks), ('linear base', hex(k.base)), ('kernel image offset', hex(k.img or 0)),
                  ('comm offset in task_struct', k.COMM), ('pid', neg(k.PID)), ('tasks', neg(k.TASKS)),
                  ('real_parent', neg(k.PARENT)), ('cred', neg(k.CRED)), ('uid in cred', k.UID),
                  ('start_time', neg(k.START)), ('files', k.FILES), ('fdt in files_struct', k.FDT),
                  ('dentry in file', k.DENTRY), ('name in dentry', k.DNAME), ('mount layout', '%s (back-pointer +%s, return +%s)' % (k.mount_layout, k.BP, k.MVFS)),
                  ('boot time UTC', iso(int(boot)) if boot else None)]],
                ['item', 'value'])


# ================================================================ logd text log
def _pid_check(p, uid):
    """How a log entry's PID compares with p, the process the kernel lists under it (None: no such process)."""
    if p is None:
        return 'not running at acquisition'
    if not isinstance(p.get('uid'), int):
        return 'running, uid not read'
    return 'running, same uid' if p['uid'] == uid else 'running, different uid (PID reused)'


def run_logd_stage(m, db, outdir, years, order=None):
    k, procs = None, []
    try:
        k = kernel_procs.calibrated(m, log=lambda s: None)
        procs = k.processes()
    except Exception as ex:                                  # noqa: BLE001  # pylint: disable=broad-exception-caught
        print('    kernel calibration failed (%s): only Android 11+ inline log entries can be read' % ex, flush=True)
        k = None
    decoded = []
    print('    Android 11+ log chunks (entries with inline text) ...', flush=True)
    ser, weak = [], 0
    for e in logd_records.find_serialized(m, years, DUMP_PATH, order):
        span = (e['offset'], e['offset'] + 30 + e['length'])
        if e['weak'] and not order.gaps(*span):
            weak += 1                                        # not on an edge, but only a chain across one vouches for it
            continue
        ser.append(dict(logd_records.decode_serialized(e), _span=span))
    print('    %d chained entries%s' % (len(ser), '; %d left out, chained only across an unproven page edge' % weak if weak else ''),
          flush=True)
    for r in ser:
        r['format'] = 'Android 11+ chunk'
        decoded.append(r)
    if k is not None and len(ser) < 1000:
        print('    Android 7-10 log records ...', flush=True)
        elems = list(logd_records.find_elements(m, years, DUMP_PATH))
        print('    %d candidate entries' % len(elems), flush=True)
        us = logd_records.calibrate(k, procs, elems, log=lambda s: print(s, flush=True))
        if us is None:
            print('    could not read logd memory (layout not recognised; see LIMITATIONS.md)', flush=True)
        else:
            us.swap = zram.lazy(k, us.phys, us.levels, log=lambda s: print(s, flush=True), path=DUMP_PATH)
            for e in elems:
                r = logd_records.decode(us, e)
                r['format'] = 'Android 7-10 record'
                r['_span'] = (e['offset'], e['offset'] + 32)     # its message was read through logd's page tables
                decoded.append(r)
            zram.report('pages of log messages', log=lambda s: print(s, flush=True))
    # A record whose text could not be read has only its header to go on, and a header-shaped run of
    # bytes occurs by chance. logd holds one ring of recent entries, so keep such a record only when its
    # time lies within an hour of the records whose text did decode.
    ok_t = [r['sec'] for r in decoded if (r.get('status') or '').startswith('ok') and r.get('sec')]
    if ok_t:
        lo, hi = min(ok_t) - 3600, max(ok_t) + 3600
        before = len(decoded)
        decoded = [r for r in decoded if (r.get('status') or '').startswith('ok') or lo <= (r.get('sec') or 0) <= hi]
        if before - len(decoded):
            print('    %d unreadable records outside the readable records\' time span set aside'
                  % (before - len(decoded)), flush=True)
    if not decoded:
        print('    no logd entries found', flush=True)
        return
    byproc = {p['pid']: p for p in procs}
    # Android users (uid // 100000) that have a process in the dump; without a process list, users 0 and 1
    users = {p['uid'] // 100000 for p in procs if isinstance(p.get('uid'), int)} | {0} if procs else {0, 1}
    usable, set_aside = [], 0
    for r in decoded:
        if r['status'] in ('message did not decode (page reused?)', 'message did not decode'):
            continue                                         # most likely a false match on the header pattern
        if not r['status'].startswith('ok') and isinstance(r.get('uid'), int) and r['uid'] // 100000 not in users:
            set_aside += 1                                   # no text, and a uid of no Android user seen: a chance match
            continue
        usable.append(r)

    def same(r):
        return r['sec'], r['nsec'], r['pid'], r['tid'], r['tag'], r['message']
    if order is not None:
        usable = order.sift(usable, lambda r: r['_span'], same, 'log entry', 'Logcat (logd) Entries', lambda r: (
            '%s UTC, PID %s, %s' % (iso(r['sec'], r['nsec']), r['pid'], r['status'])))
    rows, seen = [], {}
    for r in usable:
        key = same(r)
        if key in seen:
            seen[key]['_offs'].add(r['offset'])           # copies = distinct places in the dump
            continue
        r['_offs'] = {r['offset']}
        seen[key] = r
        r['time_utc'] = iso(r['sec'], r['nsec'])
        p = byproc.get(r['pid'])
        r['process_now'] = p['comm'] if p else None
        r['pid_check'] = _pid_check(p, r['uid']) if procs else 'not checked (no process list)'
        r['message_offset_hex'] = '0x%X' % r['message_offset'] if r['message_offset'] is not None else None
        rows.append(r)
    if set_aside:
        print('    %d unreadable records with a UID of no Android user seen in the dump set aside' % set_aside, flush=True)
    for r in rows:
        r['copies'] = len(r.pop('_offs'))
    rows.sort(key=lambda r: (r['sec'], r['nsec'], r['offset']))
    write_table(db, outdir, 'logd', rows,
                ['time_utc', 'buffer', 'priority', 'tag', 'message', 'pid', 'tid', 'uid', 'process_now',
                 'pid_check', 'status', 'copies', 'format', 'message_offset_hex'])


# ================================================================ output
def _storable(v):
    """v as SQLite can store it: text with a lone surrogate (broken JSON or UTF-16) keeps it as a \\udXXX
    escape, and an integer wider than 64 bits becomes text."""
    if isinstance(v, str):
        try:
            v.encode('utf-8')
        except UnicodeEncodeError:
            return v.encode('utf-8', 'backslashreplace').decode('utf-8')
    elif isinstance(v, int) and not -(1 << 63) <= v < 1 << 63:
        return str(v)
    return v


def _reader_failed(db, what, ex, *tables):
    """Log a reader that failed and keep the tables it leaves empty in failed_readers, so their artifacts report an
    error instead of no rows."""
    reason = '%s: %s' % (type(ex).__name__, ex)
    print('    %s: failed, nothing is reported from it (%s)' % (what, reason), flush=True)
    db.execute('CREATE TABLE IF NOT EXISTS failed_readers (name, reason)')
    db.executemany('INSERT INTO failed_readers VALUES (?, ?)', [(t, reason) for t in tables])


def read_table(db, outdir, name, reader, cols):
    """write_table over reader(); a reader that fails is logged, kept in failed_readers and leaves its own table
    empty, so one damaged file does not stop the tables after it."""
    try:
        rows = reader()
    except Exception as ex:                                  # noqa: BLE001  # pylint: disable=broad-exception-caught
        _reader_failed(db, name, ex, name)
        rows = []
    write_table(db, outdir, name, rows, cols)


def write_table(db, outdir, name, rows, cols):
    for r in rows:
        r['offset_hex'] = '0x%X' % r['offset']
    cols = ['offset', 'offset_hex'] + [c for c in cols if c not in ('offset', 'offset_hex')]
    kind = db.execute('SELECT type FROM sqlite_master WHERE name=?', (name,)).fetchone()
    if kind:
        db.execute('DROP %s "%s"' % (kind[0].upper(), name))
    db.execute('CREATE TABLE %s (%s)' % (name, ', '.join('"%s"' % c for c in cols)))
    db.executemany('INSERT INTO %s VALUES (%s)' % (name, ','.join('?' * len(cols))),
                   [[_storable(r.get(c)) for c in cols] for r in rows])
    if not outdir:                                     # tables kept in the database only (library use)
        return
    with open(os.path.join(outdir, name + '.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        w.writerows([[r.get(c) for c in cols] for r in rows])
    print('  %-22s %8d rows' % (name, len(rows)))
