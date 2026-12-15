"""Which memory pages of a RAM dump are known to follow each other.

A phone keeps memory in 4 KiB pages. Two pages side by side in the dump can belong to unrelated files or apps, so a
record, log entry or picture that runs from one page into the next is one piece only when something says the second
page follows the first:
  a file's page cache    both are consecutive pages of the same cached file;
  a process's memory     neither belongs to a known file, and the page tables of a process map them one after the
                         other inside one memory area (kernels before 6.1, where the areas can be walked).
What crosses any other page edge is kept apart from the artifacts (Memory - Unproven Page Joins). When the kernel's
process list is not found nothing can be shown to follow, so nothing that crosses a page edge is kept.
"""
import bisect
import hashlib
import re
import struct

from . import inode_cache, kernel_mm, kernel_procs, page_cache

PAGE = 4096
UNPROVEN, PROVEN, DIFFERENT = 0, 1, 2
WHY = {UNPROVEN: 'nothing shows that the pages belong together', DIFFERENT: 'the pages belong to different files or places'}
COLUMNS = ['kind', 'artifact', 'edge_hex', 'reason', 'edges', 'size', 'before', 'after', 'details', 'copies', 'saved_as']
TEXT_MAX = 1000
_UNPRINTABLE = re.compile(r'[^\x20-\x7e -퟿-￼\U00010000-\U0010ffff]+')


def file_edges(edges, cache):
    """Mark the edges after the pages of cached files. Returns the pages that belong to a known file."""
    at = {}
    for path, (_size, pages) in cache.items():
        for i, fo in pages.items():
            at[fo >> 12] = (path, i)
    for n, (path, i) in at.items():
        after = at.get(n + 1)
        if after is not None and n < len(edges):
            edges[n] = PROVEN if after == (path, i + 1) else DIFFERENT
    return at


def _areas(m, vmas):
    """(starts, ends) of a process's memory areas in address order; an area ends where the next one starts at the latest."""
    spans = sorted({struct.unpack_from('<QQ', m, v) for v in vmas})
    starts = [a for a, _b in spans]
    return starts, [min([b] + starts[i + 1:i + 2]) for i, (_a, b) in enumerate(spans)]


def process_edges(edges, owned, mm):
    """Mark the edges between pages that a process has one after the other in one memory area."""
    k, m, done = mm.k, mm.m, set()
    for c in mm.tasks:
        x = mm.mm_of(c)
        if x is None or x in done:
            continue
        done.add(x)
        pgd = k.v2f(k.q(x, mm.PGD))
        starts, ends = _areas(m, mm._vmas_of(x))                  # pylint: disable=protected-access
        if pgd is None or not starts:
            continue

        def one_area(a, b, starts=starts, ends=ends):
            """True when the pages at a and b, a before b, are both inside the same known area."""
            i = bisect.bisect_right(starts, a) - 1
            return i >= 0 and b + PAGE <= ends[i]
        last = [None, None]                                      # address and page of the page before
        for va, fo, size in mm.mapped(pgd):
            n = fo >> 12
            if last[0] == va and last[1] == n and n - 1 not in owned and n not in owned and one_area(va - PAGE, va):
                edges[n - 1] = PROVEN
            for j in range(n, min(n + (size >> 12) - 1, len(edges))):    # the pages inside one large block
                a = va + (j - n) * PAGE
                if j not in owned and j + 1 not in owned and one_area(a, a + PAGE):
                    edges[j] = PROVEN
            last = [va + size, n + (size >> 12)]
    return len(done)


class PageOrder:
    def __init__(self, m):
        self.m = m
        self.edges = bytearray((len(m) + PAGE - 1) // PAGE)      # edge n is the one between pages n and n + 1
        self.joins = {}

    def read(self, log=print):
        """Work the order out from the kernel's own structures. Without them every edge stays unproven."""
        quiet = lambda *_a, **_k: None  # pylint: disable=unnecessary-lambda-assignment
        try:
            k = kernel_procs.calibrated(self.m, log=quiet)
            files = [dict(struct_file=fo, path=path, fs_type=fs) for p in k.processes()
                     for _fd, fo, path, fs in k.open_files(p['offset'])]
            cache = page_cache.rebuild(k, files, log=quiet)[1]
            if cache:
                for p, v in inode_cache.cached_files(k, files, log=quiet)[0].items():
                    if p not in cache or len(v[1]) > len(cache[p][1]):
                        cache[p] = v
            owned = file_edges(self.edges, cache)
            mm = kernel_mm.MM(k, log=quiet)
            n = process_edges(self.edges, owned, mm) if mm.ok else 0
            log('    page order: %d page edges proven by cached files and the memory of %d processes'
                % (self.edges.count(PROVEN), n))
        except Exception as ex:                                  # noqa: BLE001  never stop the run  # pylint: disable=broad-exception-caught
            n = self.edges.count(PROVEN)                         # what was proven before it stopped stays proven
            log('    page order: %s (%s); %s' % (('stopped', ex, 'only the %d page edges proven before that are used' % n) if n else
                                                 ('not found', ex, 'nothing that crosses a page edge is kept')))
        return self

    def gaps(self, start, end):
        """Offsets of the page edges in start..end that are not proven."""
        return [(n + 1) * PAGE for n in range(start // PAGE, (end - 1) // PAGE) if self.edges[n] != PROVEN]

    def sift(self, hits, span, key, kind, artifact, details=lambda h: '', whole=lambda h, gaps: False):
        """The hits that are one piece, then the other copies of those same hits; the rest go to the joins.
        span(hit): its first byte and the one past its last. key(hit): equal for copies of the same thing. whole(hit,
        gaps): True when the hit itself shows it is one piece in spite of its unproven edges."""
        good, rest = [], []
        for h in hits:
            gaps = self.gaps(*span(h))
            (rest if gaps and not whole(h, gaps) else good).append(h)
        have = {key(h) for h in good} if rest else ()
        for h in rest:
            if key(h) in have:
                good.append(h)                                   # the same thing was found whole: one more copy of it
            else:
                self.add(span(h), kind, artifact, details(h))
        return good

    def add(self, span, kind, artifact, details='', text=True, saved_as='', home=None, link_from=None):
        """Keep something that crosses an unproven page edge, once per content and home, the file its first page belongs
        to. text: show the text on both sides. link_from: where what the item depends on starts, when that is before the
        item (a SQLite cell's page header): edges are counted from there, the item's own bytes are shown and kept."""
        start, end = span
        gaps = self.gaps(start if link_from is None else min(link_from, start), end)
        raw = self.m[start:end]
        key = (kind, artifact, home, hashlib.sha256(raw).digest())
        row = self.joins.get(key)
        if row is None:
            first = gaps[0]
            cut = next((g for g in gaps if g > start), start)       # the text is shown around the first edge inside the item
            after = next((g for g in gaps if g > cut), end)
            reason = DIFFERENT if any(self.edges[g // PAGE - 1] == DIFFERENT for g in gaps) else UNPROVEN
            row = self.joins[key] = dict(offset=start, kind=kind, artifact=artifact, edge_hex='0x%X' % first,
                                         reason=WHY[reason], edges=len(gaps), size=end - start,
                                         before=_shown(self.m[start:cut][-TEXT_MAX:]) if text else '',
                                         after=_shown(self.m[cut:after][:TEXT_MAX]) if text else '',
                                         details=details, saved_as=saved_as, _offs=set())
        row['_offs'].add(start)
        row['copies'] = len(row['_offs'])
        return row


def _shown(raw):
    """Bytes as text, with each run of anything that is not text shown as one dot."""
    return _UNPRINTABLE.sub('.', bytes(raw).decode('utf-8', 'replace')).strip('.')
