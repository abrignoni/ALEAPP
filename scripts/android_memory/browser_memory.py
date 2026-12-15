"""Web searches held in the memory of browser processes (also private / incognito tabs, which write no history).

For each process of a known browser app (every user, including work and Secure Folder profiles, and the browser's
sandboxed renderer processes), the process's own anonymous memory is read through its page tables (kernel_mm).
URLs in it (UTF-8 and UTF-16) are kept when they are a search on a search engine or a site: the search terms
are decoded from the URL. Each search is listed once per browser and user, with the number of copies, the
processes it was found in and the dump offset of the first copy.

Searches typed one letter at a time (browsers fetch suggestions or results as the user types) appear as a
series of growing queries; for each query, the longest query from the same browser and user that starts with it
is given (typed_on_the_way_to), which can also be a suggestion that was offered. Kind says what the URL shows,
from the search engine's own URL parameters: a search that was run, a link on a results page, a search box
entry or suggestion, or a suggestion request (which carries the typed text). Whether a search is also in the browser's history is decided later, against the
history rows of the same browser and user (in_history).
"""
import collections
import re
import struct
from urllib.parse import parse_qsl, urlsplit

# package name -> browser name
BROWSERS = {
    'com.android.chrome': 'Chrome', 'com.chrome.beta': 'Chrome Beta', 'com.chrome.dev': 'Chrome Dev',
    'com.chrome.canary': 'Chrome Canary', 'org.chromium.chrome': 'Chromium',
    'com.brave.browser': 'Brave', 'com.brave.browser_beta': 'Brave Beta', 'com.brave.browser_nightly': 'Brave Nightly',
    'com.microsoft.emmx': 'Edge', 'com.microsoft.emmx.beta': 'Edge Beta',
    'com.sec.android.app.sbrowser': 'Samsung Internet', 'com.sec.android.app.sbrowser.beta': 'Samsung Internet Beta',
    'org.mozilla.firefox': 'Firefox', 'org.mozilla.firefox_beta': 'Firefox Beta', 'org.mozilla.fenix': 'Firefox Nightly',
    'org.mozilla.focus': 'Firefox Focus', 'org.mozilla.klar': 'Firefox Klar',
    'com.opera.browser': 'Opera', 'com.opera.mini.native': 'Opera Mini', 'com.opera.gx': 'Opera GX',
    'com.duckduckgo.mobile.android': 'DuckDuckGo', 'com.vivaldi.browser': 'Vivaldi', 'com.kiwibrowser.browser': 'Kiwi',
    'com.yandex.browser': 'Yandex', 'com.ecosia.android': 'Ecosia', 'com.UCMobile.intl': 'UC Browser',
    'mark.via.gp': 'Via', 'com.mi.globalbrowser': 'Mi Browser', 'com.cloudmosa.puffinFree': 'Puffin',
    'com.qwant.liberty': 'Qwant', 'com.startpage.app': 'Startpage', 'org.torproject.torbrowser': 'Tor Browser',
}

# (host pattern, path pattern, query parameter, kind); first match wins. Kinds of search pages are refined from
# the URL's parameters in _kind().
ENGINES = [
    (r'(^|\.)google\.[a-z.]+$', r'^/complete/search', 'q', 'suggestion request (typed text)'),
    (r'(^|\.)google\.[a-z.]+$', r'^/(search|webhp|advanced_search|maps|finance|images)?/?$', 'q', 'search page'),
    (r'(^|\.)bing\.com$', r'^/(osjson\.aspx|AS/Suggestions)', 'query', 'suggestion request (typed text)'),
    (r'(^|\.)bing\.com$', r'^/(search|images/search|videos/search|news/search)', 'q', 'search page'),
    (r'^search\.brave\.com$', r'^/api/suggest', 'q', 'suggestion request (typed text)'),
    (r'^search\.brave\.com$', r'^/(search|images|videos|news)', 'q', 'search page'),
    (r'(^|\.)duckduckgo\.com$', r'^/ac/', 'q', 'suggestion request (typed text)'),
    (r'(^|\.)duckduckgo\.com$', r'^/(html/|lite/)?$', 'q', 'search page'),
    (r'(^|\.)yahoo\.com$', r'^/search', 'p', 'search page'),
    (r'(^|\.)ecosia\.org$', r'^/search', 'q', 'search page'),
    (r'(^|\.)yandex\.[a-z.]+$', r'^/search', 'text', 'search page'),
    (r'(^|\.)baidu\.com$', r'^/s$', 'wd', 'search page'),
    (r'(^|\.)startpage\.com$', r'search', 'query', 'search page'),
    (r'(^|\.)qwant\.com$', r'^/$', 'q', 'search page'),
    (r'(^|\.)youtube\.com$', r'^/results', 'search_query', 'site search'),
    (r'(^|\.)amazon\.[a-z.]+$', r'^/s/?$', 'k', 'site search'),
    (r'(^|\.)wikipedia\.org$', r'^/w/index\.php', 'search', 'site search'),
]
ENGINES = [(re.compile(h, re.I), re.compile(p, re.I), q, kind) for h, p, q, kind in ENGINES]
GENERIC_PARAMS = ('q', 'query', 'search', 'search_query', 'searchTerm', 'keyword', 'keywords')
TEMPLATE = re.compile(r'\{searchTerms\}|%(\d+\$)?[-+ #0]*\d*(\.\d+)?[sdifxu]|\$\{|\{\{', re.I)   # placeholders in code

URL8 = re.compile(rb'https?://[A-Za-z0-9.-]{3,253}(?::\d{1,5})?[/?#][^\s"\'<>\\^`{|}\x00-\x20\x7f-\xff]{1,4000}')
URL16 = re.compile(rb'h\x00t\x00t\x00p\x00(?:s\x00)?:\x00/\x00/\x00(?:[\x21-\x7e]\x00){3,4000}')
HOST = re.compile(r'^[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,24}$')

CUT = ' (may be cut short: its URL runs up to a page that is not in RAM)'
COLUMNS = ['browser', 'package', 'user', 'engine', 'kind', 'query', 'typed_on_the_way_to', 'url', 'copies',
           'processes', 'in_history']


def parse_search(url):
    """(engine host, kind, search terms) of a search URL, or None."""
    try:
        p = urlsplit(url)
        host = (p.hostname or '').lower()
    except ValueError:
        return None
    if not HOST.match(host) or not p.query:
        return None
    params = parse_qsl(p.query, keep_blank_values=True)
    for hre, pre, name, kind in ENGINES:
        if hre.search(host) and pre.search(p.path or '/'):
            vals = [v for k, v in params if k == name]
            break
    else:
        if not re.search(r'search|/s(/|$)|/results', p.path or '', re.I) and not host.startswith('search.'):
            return None
        vals = [v for k, v in params if k in GENERIC_PARAMS]
        kind = 'site search'
    q = next((v for v in vals if v.strip()), None)
    if q is None or TEMPLATE.search(q) or len(q) > 500:
        return None
    q = ' '.join(q.split())                    # parse_qsl has decoded it once: kept as the URL recorded it
    if not q or not q.isprintable():
        return None
    return host, _kind(host, kind, dict(params)), q


def _kind(host, kind, params):
    """What a search page URL shows, from parameters the engines document or consistently use:
    Google oq= (the text typed before choosing the search) on a search that was run, ved= / sa= on links
    shown on a results page; Brave Search summary= / conversation= on a results page that was loaded."""
    if kind != 'search page':
        return kind
    if 'google.' in host:
        oq = ' '.join((params.get('oq') or '').split())
        q = ' '.join((params.get('q') or '').split())
        if ('ved' in params or 'sa' in params) and oq.lower() != q.lower():
            return 'link on a results page'               # a related search, carrying the current search's oq
        if oq:
            return 'search run (typed: %s)' % oq[:100]
        if 'ved' in params or 'sa' in params:
            return 'link on a results page'
        return 'search box entry or suggestion'
    if host == 'search.brave.com':
        if 'summary' in params or 'conversation' in params:
            return 'search run'
        return 'search box entry or suggestion'
    return 'search page'


def browser_of(cmdline):
    """(package, browser name) of a process command line, or None."""
    pkg = (cmdline or '').split(' ')[0].split(':')[0]
    if pkg.endswith('_zygote'):
        pkg = pkg[:-7]
    return (pkg, BROWSERS[pkg]) if pkg in BROWSERS else None


def _runs(mm, pgd, vma_ranges):
    """Yield (bytes, [file offset of each 4 KiB page], cut) for each run of resident pages of a process's memory. cut:
    the run stops at a page that is not in RAM, so what is at its end may go on there."""
    m = mm.m
    for s, e in vma_ranges:
        buf, offs = bytearray(), []
        for va in range(s, e, 4096):
            f = mm.u2f(pgd, va)
            if f is None or f + 4096 > len(m):
                if buf:
                    yield bytes(buf), offs, True
                buf, offs = bytearray(), []
                continue
            buf += m[f:f + 4096]
            offs.append(f)
        if buf:
            yield bytes(buf), offs, False


def _plainest(*copies):
    """Of (URL, offset, cut) copies, the shortest URL that is not cut, with its own offset, the lowest when several are
    as short. A cut one only when every copy is."""
    return min(copies, key=lambda c: (c[2], len(c[0]), c[1]))


def scan(k, mm, log=print):
    """Rows (COLUMNS + offset) of searches found in the memory of browser processes."""
    if not getattr(mm, 'ok', False) or mm.VFILE is None:
        log('    browser memory: process memory not readable')
        return []
    procs = {r['task_struct'] + k.COMM: r for r in k.processes()}
    found = {}
    nproc, npages, seen_mm = 0, 0, set()
    for c in mm.tasks:
        r = procs.get(c)
        if r is None or r['pid'] != r['tgid']:
            continue
        cl = mm.cmdline(c) or r['comm']
        b = browser_of(cl)
        if b is None:
            continue
        mmf = mm.mm_of(c)
        if mmf is None or mmf in seen_mm:
            continue
        seen_mm.add(mmf)
        pgd = k.v2f(k.q(mmf, mm.PGD))
        if pgd is None:
            continue
        ranges = []
        for v in mm._vmas_of(mmf):  # pylint: disable=protected-access
            s, e = struct.unpack_from('<QQ', mm.m, v)
            if k.q(v, mm.VFILE):                                   # file-backed: code and data files, not page state
                continue
            if mm.VFLAGS is not None and not k.q(v, mm.VFLAGS) & 1:
                continue
            ranges.append((s, e))
        nproc += 1
        user = r['uid'] // 100000 if isinstance(r['uid'], int) else ''     # '' when the process's UID was not found
        pname = '%s (%d)' % (cl.split(' ')[0], r['pid'])
        for buf, offs, cut in _runs(mm, pgd, ranges):
            npages += len(offs)
            hits = [(x.start(), x.end(), x.group(0).decode('latin-1')) for x in URL8.finditer(buf)]
            hits += [(x.start(), x.end(), x.group(0).decode('utf-16-le')) for x in URL16.finditer(buf)]
            for o, end, url in hits:
                s = parse_search(url)
                if s is None:
                    continue
                key = (b[0], user, s[0], s[2], s[1])
                rec = found.get(key)
                fo = offs[o >> 12] + (o & 0xfff)
                copy = (url[:1000], fo, cut and end >= len(buf) - 1)
                if rec is None:
                    found[key] = rec = dict(offset=fo, browser=b[1], package=b[0], user=user, engine=s[0], kind=s[1],
                                            query=s[2], url=copy[0], copies=0, processes=set(), in_history=None,
                                            _offs=set(), _cut=copy[2])
                rec['_offs'].add(fo)                               # copies = distinct places in the dump
                rec['copies'] = len(rec['_offs'])
                rec['processes'].add(pname)
                rec['url'], rec['offset'], rec['_cut'] = _plainest((rec['url'], rec['offset'], rec['_cut']), copy)
    rows = list(found.values())
    for r in rows:
        r.pop('_offs', None)
        if r.pop('_cut'):
            r['kind'] += CUT
    # a query that the same user typed further in the same browser: a step on the way to the longer one
    by = collections.defaultdict(list)
    for r in rows:
        by[(r['package'], r['user'])].append(r)
    for lst in by.values():
        qs = sorted({r['query'] for r in lst}, key=len)
        for r in lst:
            longer = [q for q in qs if len(q) > len(r['query']) and q.lower().startswith(r['query'].lower())]
            r['typed_on_the_way_to'] = max(longer, key=len) if longer else None
    for r in rows:
        r['processes'] = ', '.join(sorted(r['processes']))
    rows.sort(key=lambda r: (r['package'], str(r['user']), r['typed_on_the_way_to'] is not None, r['query'].lower()))
    log('    browser memory: %d searches in %d browser processes (%d pages read)' % (len(rows), nproc, npages))
    return rows


def mark_history(rows, history):
    """Set in_history ('yes' / 'not in the rows read' / '' when no history of that browser and user was read) on each
    row: yes when that history holds a search on the same site for the same words. Only part of a history may be in RAM,
    so a search missing from the rows read is not shown to be missing from the history.
    history: iterable of (url, source) of browser history rows; source names the database path."""
    seen = collections.defaultdict(set)
    have = set()
    for url, source in history:
        m = re.search(r'/data/(?:data|user/(\d+))/([^/]+)/', str(source or ''))
        if not m:
            continue
        key = (m.group(2), int(m.group(1) or 0))
        have.add(key)
        s = parse_search(url or '')
        if s:
            seen[key].add((_site(s[0]), s[2].lower()))
    for r in rows:
        key = (r['package'], r['user'])
        r['in_history'] = ('yes' if (_site(r['engine']), r['query'].lower()) in seen[key] else 'not in the rows read') if key in have else ''
    return rows


def _site(host):
    """A search's site: the host without a leading www. or m., so the mobile and desktop pages of one site match."""
    return re.sub(r'^(?:www|m)\.', '', (host or '').lower())
