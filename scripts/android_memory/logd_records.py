"""logd log entries from an Android RAM dump.

logd (Android 7-9) keeps one packed LogBufferElement per entry in its heap:
    u32 uid, u32 pid, u32 tid, u32 sec, u32 nsec, u64 msg_ptr, u16 msg_len, u8 log_id, u8 dropped
The element is in kernel-visible RAM and is found by structure. The message text sits at msg_ptr, a
logd user-space address, which is translated through logd's own page tables (task -> mm -> pgd).
Text buffers (main 0, radio 1, system 3, crash 4) hold: priority byte, tag NUL, message NUL.
The events buffer (2) holds binary event records; their tag number is reported.
"""
import re, struct

from . import kernel_mm, parscan

LOG_IDS = {0: 'main', 1: 'radio', 2: 'events', 3: 'system', 4: 'crash', 5: 'stats', 6: 'security', 7: 'kernel'}
PRIO = {2: 'V', 3: 'D', 4: 'I', 5: 'W', 6: 'E', 7: 'F'}
PHYS_BASES = (0x80000000, 0x40000000, 0x0, 0x880000000)
MAX_UID = 1000 * 100000          # Android uid = user * 100000 + app id; users 0-999 (any profile, Secure Folder)


def _sec_regex(y0, y1):
    import datetime
    lo = int(datetime.datetime(y0, 1, 1, tzinfo=datetime.timezone.utc).timestamp()) >> 24
    hi = int(datetime.datetime(y1 + 1, 1, 1, tzinfo=datetime.timezone.utc).timestamp()) >> 24
    # zero-width (lookahead) so that every position is tried: a consuming match would step over a real
    # entry that starts inside the bytes of a chance match
    return re.compile(rb'(?=[\x00-\xff]{3}[' + re.escape(bytes([lo])) + b'-' + re.escape(bytes([hi])) +
                      rb'][\x00-\xff]{3}[\x00-\x3b])', re.S), (lo << 24, (hi + 1) << 24)


def _elements(m, start, end, years):
    """Worker: Android 7-10 LogBufferElement candidates whose sec field lies in [start, end)."""
    rx, (t0, t1) = _sec_regex(*years)
    out = []
    for x in rx.finditer(m, start, min(len(m), end + 8)):
        o = x.start()
        if o >= end or o % 4 or o < 12:
            continue
        sec, nsec = struct.unpack_from('<II', m, o)
        if not (t0 <= sec < t1 and nsec < 10 ** 9):
            continue
        uid, pid, tid = struct.unpack_from('<III', m, o - 12)
        if not (uid < MAX_UID and 0 < pid < 4194304 and 0 < tid < 4194304):
            continue
        if o + 20 > len(m):
            continue
        p, ln, lid, dropped = struct.unpack_from('<QHBB', m, o + 8)
        if not (0x1000 <= p < 1 << 48) or lid > 7 or dropped > 1 or not (dropped or 0 < ln <= 5 * 4096):
            continue
        out.append(dict(offset=o - 12, uid=uid, pid=pid, tid=tid, sec=sec, nsec=nsec, ptr=p, length=ln,
                        log_id=lid, dropped=dropped))
    return out


def find_elements(m, years=(2010, 2035), path=None):
    """Android 7-10 LogBufferElement candidates; scanned in parallel when the dump path is given."""
    yield from parscan.scan(path, m, _elements, (years,))


class UserSpace:
    """Translate one process's user addresses with its arm64 page tables (4 KB pages, 3 or 4 levels)."""
    swap = None                          # gives back a swapped-out page from zram (zram.Zram.page), when set
    from_zram = False                    # the last read() took a page from zram

    def __init__(self, k, pgd_f, phys, levels):
        self.k, self.m, self.pgd, self.phys, self.levels = k, k.m, pgd_f, phys, levels

    def pa2f(self, pa):
        if pa < self.phys:
            return None
        return self.k.v2f(self.k.base + pa - self.phys)

    def v2f(self, va):
        t = self.pgd
        shifts = (39, 30, 21, 12)[4 - self.levels:]
        for s in shifts:
            e, = struct.unpack_from('<Q', self.m, t + ((va >> s) & 511) * 8)
            if not e & 1:
                return None
            if s == 12 or not e & 2:                    # page, or block at level 1/2
                size = 1 << s
                return self.pa2f((e & 0x0000fffffffff000 & ~(size - 1)) | (va & (size - 1)))
            t = self.pa2f(e & 0x0000fffffffff000)
            if t is None:
                return None
        return None

    def swapped(self, va, n):
        """True when a page of va..va+n was swapped out."""
        return any(kernel_mm.swapped_out(self.m, self.pgd, a, self.levels, self.pa2f)
                   for a in range(va & ~4095, va + max(n, 1), 4096))

    def read(self, va, n):
        out = b''
        self.from_zram = False
        while n > 0:
            take = min(n, 4096 - (va & 4095))
            fo = self.v2f(va)
            if fo is not None:
                out += self.m[fo:fo + take]
            else:
                pte = kernel_mm.leaf_entry(self.m, self.pgd, va, self.levels, self.pa2f) if self.swap is not None else None
                page = self.swap(pte)[0] if pte is not None and kernel_mm.swap_entry(pte) else None
                if page is None:
                    return None
                out += page[va & 4095:(va & 4095) + take]
                self.from_zram = True
            va += take; n -= take
        return out


# a text entry is priority, tag, NUL, message, NUL; with no NUL after the tag the entry may be cut
NO_NUL = 'no NUL after the tag (the entry may be cut)'
ZRAM = ', message read from zram'           # added to the status of a message whose page was swapped out


def _looks_text(b):
    if not b or b[0] not in PRIO:
        return False
    tag = b[1:].split(b'\0', 1)[0]
    return 0 < len(tag) < 64 and all(32 <= c < 127 for c in tag)


def calibrate(k, procs, sample, log=print):
    """Find task->mm, mm->pgd, physical RAM base and table depth that make logd's messages readable."""
    logds = [p for p in procs if p['comm'] == 'logd']
    text = [e for e in sample if e['log_id'] in (0, 1, 3, 4) and not e['dropped']]
    text = text[::max(1, len(text) // 40)][:40]           # spread over the whole dump: old copies don't decode
    if not logds or not text:
        return None
    best = None
    for p in logds:
        c = p['offset']
        for mm_off in range(-1200, 0, 8):
            mmf = k.v2f(k.q(c, mm_off))
            if mmf is None:
                continue
            for pgd_off in range(0, 200, 8):
                pg = k.q(mmf, pgd_off)
                if pg & 0xfff:
                    continue
                pgf = k.v2f(pg)
                if pgf is None:
                    continue
                for phys in PHYS_BASES:
                    for levels in (3, 4):
                        us = UserSpace(k, pgf, phys, levels)
                        n = sum(1 for e in text if _looks_text(us.read(e['ptr'], min(e['length'], 80))))
                        if n >= max(4, len(text) // 8) and (best is None or n > best[0]):  # pylint: disable=unsubscriptable-object
                            best = (n, mm_off, pgd_off, phys, levels, p)
    if not best:
        return None
    n, mm_off, pgd_off, phys, levels, p = best
    log('    logd PID %d: mm at comm%+d, pgd at mm+%d, RAM physical base 0x%X, %d-level page tables'
        % (p['pid'], mm_off, pgd_off, phys, levels))
    pgf = k.v2f(k.q(k.v2f(k.q(p['offset'], mm_off)), pgd_off))
    return UserSpace(k, pgf, phys, levels)


def decode(us, e):
    r = dict(offset=e['offset'], sec=e['sec'], nsec=e['nsec'], uid=e['uid'], pid=e['pid'], tid=e['tid'],
             buffer=LOG_IDS.get(e['log_id'], str(e['log_id'])), priority=None, tag=None, message=None,
             message_offset=None, status=None)
    if e['dropped']:
        r['status'] = 'dropped by logd (%d entries removed, chatty)' % e['length']
        return r
    fo = us.v2f(e['ptr'])
    body = us.read(e['ptr'], e['length'])
    if body is None:
        r['status'] = ('message swapped out, not read' if us.swapped(e['ptr'], e['length'])
                       else 'message page not in dump')
        return r
    zr = ZRAM if us.from_zram else ''
    r['message_offset'] = None if zr else fo           # a page read from zram has no place in the dump
    if e['log_id'] == 2 or e['log_id'] == 6:
        if len(body) >= 4:
            r['tag'] = 'event %d' % struct.unpack_from('<I', body, 0)[0]
            r['message'] = body[4:].hex()
        r['status'] = 'binary event (only am_ events are decoded)' + zr
        return r
    if not _looks_text(body):
        r['status'] = 'message did not decode (page reused?)'
        return r
    r['priority'] = PRIO[body[0]]
    tag, nul, msg = body[1:].partition(b'\0')
    r['tag'] = tag.decode('utf-8', 'replace')
    r['message'] = msg.rstrip(b'\0').decode('utf-8', 'replace') if nul else None
    r['status'] = ('ok' if nul else NO_NUL) + zr
    return r


# ---------------------------------------------------------------- Android 11+ (SerializedLogBuffer)
# packed SerializedLogEntry, 30 bytes: u32 uid, u32 pid, u32 tid, u64 sequence, u32 sec, u32 nsec, u16 msg_len
# The message follows the header inline, and entries are packed back to back in 256 KB chunks. Chunks that
# are full get zstd-compressed by logd; only uncompressed chunks are read here.
SER = struct.Struct('<IIIQIIH')
MIN_RUN = 3


def _ser_at(m, o, t0, t1):
    if o + 30 > len(m):
        return None
    uid, pid, tid, seq, sec, nsec, ln = SER.unpack_from(m, o)
    if not (uid < MAX_UID and 0 < pid < 4194304 and 0 < tid < 4194304 and 0 < seq < 1 << 48
            and t0 <= sec < t1 and nsec < 10 ** 9 and 1 <= ln <= 5 * 4096 and o + 30 + ln <= len(m)):
        return None
    return dict(offset=o, uid=uid, pid=pid, tid=tid, seq=seq, sec=sec, nsec=nsec, length=ln)


def _serialized(m, start, end, years):
    """Worker: offsets of Android 11+ entries (anchor in [start, end)) that are followed by a next entry."""
    rx, (t0, t1) = _sec_regex(*years)
    out = []
    for x in rx.finditer(m, max(0, start), min(len(m), end + 8)):
        if x.start() >= end:
            break
        o = x.start() - 20
        if o < 0:
            continue
        e = _ser_at(m, o, t0, t1)
        if not e:
            continue
        nxt = _ser_at(m, o + 30 + e['length'], t0, t1)
        if nxt and 0 < nxt['seq'] - e['seq'] < 1000:      # a real entry is followed by the next one
            out.append(o)
    return out


def find_serialized(m, years=(2010, 2035), path=None, order=None):
    """Yield chained Android 11+ log entries with their message bytes. Candidates are found in parallel
    when the dump path is given; runs are then walked forward here. order (page_order): an entry whose chain is long
    enough only by going on across an unproven page edge is marked 'weak'."""
    _rx, (t0, t1) = _sec_regex(*years)
    done = set()
    for o in sorted(parscan.scan(path, m, _serialized, (years,))):
        if o in done:
            continue
        cur, prev_seq, run = _ser_at(m, o, t0, t1), None, []
        while cur and cur['offset'] not in done:
            if prev_seq is not None and not (0 < cur['seq'] - prev_seq < 1000):
                break
            done.add(cur['offset'])
            cur['body'] = m[cur['offset'] + 30:cur['offset'] + 30 + cur['length']]
            run.append(cur)
            prev_seq = cur['seq']
            cur = _ser_at(m, cur['offset'] + 30 + cur['length'], t0, t1)
        if len(run) >= MIN_RUN:                            # short runs are chance matches
            part = []
            for e in run:
                part.append(e)
                after = e['offset'] + 30 + e['length']
                if e is run[-1] or (order is not None and order.gaps(e['offset'], after + 1)):
                    for x in part:
                        x['weak'] = len(part) < MIN_RUN
                    part = []
            yield from run


def decode_serialized(e):
    b = e['body']
    r = dict(offset=e['offset'], sec=e['sec'], nsec=e['nsec'], uid=e['uid'], pid=e['pid'], tid=e['tid'],
             sequence=e['seq'], priority=None, tag=None, message=None, message_offset=e['offset'] + 30)
    if _looks_text(b):
        tag, nul, msg = b[1:].partition(b'\0')
        r.update(buffer='text', priority=PRIO[b[0]], tag=tag.decode('utf-8', 'replace'),
                 message=msg.rstrip(b'\0').decode('utf-8', 'replace') if nul else None, status='ok' if nul else NO_NUL)
    elif len(b) >= 5 and b[4] <= 4:
        r.update(buffer='events', tag='event %d' % struct.unpack_from('<I', b)[0], message=b[4:].hex(),
                 status='binary event (only am_ events are decoded)')
    else:
        r.update(buffer='?', status='message did not decode')
    return r
