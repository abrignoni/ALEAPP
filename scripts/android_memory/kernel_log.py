"""Kernel log (dmesg) lines kept in Samsung's kernel log buffer.

Samsung kernels keep the kernel log as text, one line per record, in a fixed format:
    <level>[ uptime.usecs] [cpu:process:pid] message\\n
(level 0-7; uptime in seconds since that boot; the process that was running when the line was
written). The buffer survives a warm restart, so lines from earlier boots can still be in RAM.

Lines are read in that exact format, and a line is kept only when it is part of a run: lines that
follow each other with no gap, as they do in the buffer. A run whose first line is at uptime 0 is the
start of a boot; runs are reported with their dump offset so lines from different boots can be told
apart. A run is cut where it goes on in a memory page that is not shown to follow (page_order), so a reported run
can be shorter, and a line that lies on such an edge is kept apart. The same line found again (another copy of the
buffer) is counted, not repeated.
Other vendors keep binary printk records instead; those are not read here.
"""
import re

from . import parscan

LINE = re.compile(rb'<([0-7])>\[ *(\d{1,6})\.(\d{6})\] +\[ *(\d{1,2}): *([^\]\n]{1,24}?): *(\d{1,7})\] *'
                  rb'([^\n\x00]{0,2048})\n')
MIN_RUN = 8
LEVEL = {0: 'emergency', 1: 'alert', 2: 'critical', 3: 'error', 4: 'warning', 5: 'notice', 6: 'info', 7: 'debug'}
COLUMNS = ['run_offset_hex', 'run_lines', 'uptime_s', 'level', 'cpu', 'process', 'pid', 'message', 'copies']


def _lines(m, a, b):
    """Worker: (start, end, fields) for every line in format whose start lies in [a, b)."""
    out = []
    for x in LINE.finditer(m, a, min(len(m), b + 4096)):
        if x.start() >= b:
            break
        out.append((x.start(), x.end(), x.groups()))
    return out


def _cut(run, order):
    """The parts of a run that lie on memory pages shown to follow each other; a line on an unproven edge is in none."""
    part = []
    for h in run:
        alone = order.gaps(h[0], h[1])
        if part and (alone or order.gaps(h[0] - 1, h[0] + 1)):
            yield part
            part = []
        if not alone:
            part.append(h)
    if part:
        yield part


def read(m, path=None, log=print, order=None):
    hits = sorted(parscan.scan(path, m, _lines))
    runs, cur = [], []
    for h in hits:
        if cur and h[0] != cur[-1][1]:
            runs.append(cur)
            cur = []
        cur.append(h)
    if cur:
        runs.append(cur)
    runs = [r for r in runs if len(r) >= MIN_RUN]
    parts = runs
    if order is not None:
        whole = order.sift([h for r in runs for h in r], lambda h: h[:2], lambda h: h[2][1:], 'kernel log line',
                           'Kernel Log (dmesg)')
        parts = [p for r in runs for p in _cut(r, order)]
        found = {h[0] for p in parts for h in p}
        parts += [[h] for h in whole if h[0] not in found]      # copies, on an edge, of lines found whole
    lines = sorted(((p[0][0], len(p)) + h for p in parts for h in p), key=lambda x: x[2])
    rows, seen = [], {}
    if lines:
        for start, length, o, _end, (lv, sec, usec, cpu, comm, pid, msg) in lines:
            key = (sec, usec, cpu, comm, pid, msg)
            r = seen.get(key)
            if r is not None:
                r['_offs'].add(o)                          # copies = distinct places in the dump
                r['copies'] = len(r['_offs'])
                continue
            r = dict(offset=o, run_offset_hex='0x%X' % start, run_lines=length,
                     uptime_s=float('%s.%s' % (int(sec), usec.decode())), level=LEVEL[int(lv)],
                     cpu=int(cpu), process=comm.decode('latin-1').strip(), pid=int(pid),
                     message=msg.decode('utf-8', 'replace').rstrip(), copies=1, _offs={o})
            seen[key] = r
            rows.append(r)
    boots = sum(1 for run in runs if int(run[0][2][1]) == 0)
    log('    kernel log: %d lines in %d runs (%d starting at boot), %d distinct'
        % (sum(len(r) for r in runs), len(runs), boots, len(rows)))
    for r in rows:
        r.pop('_offs', None)
    return rows
