"""Android RAM dump reader shared by the Android Memory artifacts.

A RAM dump has no file system, so every artifact in the category reads the same .bin. The work is
split into stages (system properties, event log, logd, kernel process list, record search, SQLite pages); each stage
runs at most once per dump in a run and its tables are kept in an in-memory SQLite database that the
artifacts query. Every row carries the byte offset in the dump it was decoded from.

Stage dependencies: the kernel stage uses the event-log and logd stages' process starts to place
process start times on the wall clock, so asking for `kernel` runs those first.
"""
import datetime
import mmap
import os
import re
import sqlite3
import threading

from . import stages as _st

ORDER = ('props', 'events', 'logd', 'kernel', 'records', 'records_app', 'sqlite')
NEEDS = {'kernel': ('events', 'logd'),
         'records': ('kernel',),     # full record search (Carved App Records): every table, from the page cache
         'records_app': ('kernel',), # targeted record search: only tables that artifacts read
         'sqlite': ('kernel', 'records_app')}       # databases rebuilt from the page cache need the kernel's open files
YEARS = (2010, 2035)              # plausible timestamp range for decoded records

_cache = {}
_lock = threading.Lock()


def _log(msg):
    try:
        from scripts.ilapfuncs import logfunc
        logfunc(msg)
    except ImportError:            # used outside ALEAPP
        print(msg, flush=True)


setattr(_st, 'print', lambda *a, **k: _log(' '.join(str(x) for x in a)))     # stage progress goes to the run log


DAMAGED = 0.05                   # flipped_bits() share above which a dump is called damaged


class ReadError(RuntimeError):
    """Part of a dump could not be read, so an empty table does not mean there was nothing."""


class Dump:
    def __init__(self, path):
        self.path = path
        self.fh = open(path, 'rb')                      # read-only; the dump is never written
        self.m = mmap.mmap(self.fh.fileno(), 0, access=mmap.ACCESS_READ)
        self.db = sqlite3.connect(':memory:', check_same_thread=False)
        self.abspath = os.path.abspath(path)            # worker processes open the dump themselves
        self.page_cache = {}                            # path -> (size, pages), filled by this dump's kernel stage
        self.done = set()
        self.failed = {}                                # stage -> why it stopped
        self.carved = []                                # records found by the record search, if it ran
        self._order = self._media = None
        from .kernel_procs import flipped_bits
        share = flipped_bits(self.m)
        self.damage = '' if share is None or share < DAMAGED else (
            '%.0f%% of the kernel addresses sampled in the dump have a wrong bit, so its memory is damaged' % (100 * share))
        if self.damage:
            _log('Android Memory: %s: %s. Text and numbers read from it can be wrong.' % (os.path.basename(path), self.damage))

    @property
    def order(self):
        """Which pages of the dump are known to follow each other (page_order), and what crossed the other edges."""
        if self._order is None:
            from . import page_order
            self._order = page_order.PageOrder(self.m).read(log=_log)
        return self._order

    def _say_apart(self, n):
        if n:
            _log('    %d items cross an unproven page edge: left out of their artifacts, listed in Unproven Page Joins' % n)

    def media(self):
        """(pictures and videos that are one piece, those that cross an unproven page edge)."""
        if self._media is None:
            from . import media_carve
            self._media = media_carve.candidates(self.m, self.abspath, self.order)
            self._say_apart(len({h[5] for h in self._media[1]}))
        return self._media

    def _run(self, stage):
        m, db = self.m, self.db
        # the stages read these module values: point them at this dump (another dump may be open in the same run)
        _st.DUMP_PATH, _st.PAGE_CACHE = self.abspath, self.page_cache
        _log('Android Memory: %s stage on %s' % (stage, self.path))
        if stage == 'props':
            # only decoded property records: text that merely looks like name=value is not reported
            props = self.order.sift([r for r in _st.scan_props(m) if r['source'] == 'prop_info'], lambda r: r['_span'],
                                    lambda r: (r['name'], r['value']), 'system property', 'System Properties',
                                    lambda r: '%s = %s' % (r['name'], r['value']))
            seen = {}                                   # one row per name and value, with the number of records
            for r in props:
                seen.setdefault((r['name'], r['value']), dict(r, copies=0))['copies'] += 1
            _st.write_table(db, None, 'system_properties', list(seen.values()), ['name', 'value', 'copies'])
            from . import boot_records
            _st.write_table(db, None, 'boot_shutdown',
                            boot_records.build(m, props, self.abspath, _st.T_MIN, _st.T_MAX, self.order), boot_records.COLUMNS)
        elif stage == 'events':
            tags = _st.load_event_tags(m, self.order)
            ev = self.order.sift(_st.scan_events(m, tags, ('am_',)), lambda r: r['_span'], lambda r: r['offset'],
                                 'event', 'Activity Manager Events',
                                 lambda r: '%s %s: %s' % (r.get('time_utc') or 'no time', r['event'], r['values']))
            ev.sort(key=lambda r: (r.get('_sort') is None, r.get('_sort') or 0, r['offset']))
            _st.write_table(db, None, 'events', ev,
                            ['time_utc', 'event', 'tag', 'header', 'writer_pid', 'writer_tid', 'writer_uid',
                             'f_user', 'f_pid', 'f_uid', 'f_process', 'f_package', 'f_type', 'f_component',
                             'f_task_id', 'f_reason', 'fields', 'values'])
        elif stage == 'logd':
            _st.run_logd_stage(m, db, None, YEARS, self.order)
        elif stage == 'kernel':
            _st.run_kernel_stage(m, db, None, self.order)
        elif stage in ('records', 'records_app'):
            # records: every table (only for Carved App Records, which runs before the other database artifacts);
            # records_app: only the tables some artifact reads, run before every database artifact
            from . import artifact_parsers, record_carve
            if stage == 'records_app' and 'records' in self.done and 'records' not in self.failed:
                self.done.add(stage)
                return
            only = None if stage == 'records' else {t for spec in artifact_parsers.ARTIFACTS for t in spec['tables']}
            self.carved, crow = (record_carve.from_cache(m, self.page_cache, self.order, self.path, log=_log, only=only)
                                 if self.page_cache else ([], []))
            _st.write_table(db, None, 'carved_records', crow, record_carve.CARVED_COLUMNS)
            if 'sqlite' in self.done:
                _log('Android Memory: record search ran after the database artifacts; its records are listed only '
                     'in Carved App Records')
        elif stage == 'sqlite':
            from . import artifact_parsers, notes_records, page_cache, schema_match, sqlite_carve
            rows, split = self._page_rows(sqlite_carve)
            schemas = schema_match.collect_schemas(rows)
            schema_match.text_schemas(m, schemas, log=_log, order=self.order)
            notes = notes_records.scan(m, schemas, progress=_log, order=self.order)
            _st.write_table(db, None, 'samsung_notes', notes, notes_records.COLUMNS)
            if self.page_cache:
                rows = page_cache.add_wal_rows(rows, m, self.page_cache, log=_log)
            labelled = list(schema_match.label_rows(rows, schemas))
            if self.page_cache:
                rebuilt, summary = page_cache.read_databases(m, self.page_cache, log=_log)
                _st.write_table(db, None, 'cached_db_tables', summary,
                                ['path', 'table', 'rows', 'pages_read', 'pages_missing', 'pages_from_wal'])
                labelled = rebuilt + self.carved + labelled   # rebuilt rows first: a carved copy of one counts as a copy
            parsed = artifact_parsers.parse(labelled)
            _st.write_table(db, None, 'samsung_notes', notes_records.not_in(notes, parsed.get('samsung_notes_db', [])),
                            notes_records.COLUMNS)
            self._split_rows(split, schemas, parsed)
            parsed = artifact_parsers.resolve(parsed)
            page_cache.mark_cut(parsed.values(), labelled)
            for name in dict.fromkeys(s['name'] for s in artifact_parsers.ARTIFACTS):
                _st.write_table(db, None, name, parsed.get(name, []), artifact_parsers.field_names(name))
            for name, cols in artifact_parsers.EXTRA_TABLES.items():
                _st.write_table(db, None, name, parsed.get(name, []), cols)
        db.commit()
        self.done.add(stage)

    def _page_rows(self, sqlite_carve):
        """(rows of SQLite pages found in memory, {first byte: (row, end)} of those that cross an unproven page edge:
        a 4 KiB database page is one page of memory, a larger one or one in a write-ahead log is not)."""
        rows, split = [], {}
        for r in sqlite_carve.carve(self.m):
            if r['values'] is not None and (r['page_offset'] % 4096 or r['page_size'] > 4096):
                end = sqlite_carve.cell_end(self.m, r['offset'])
                # from the page header, which holds the pointer to the cell, to the cell's end
                if self.order.gaps(min(r['page_offset'], r['offset']), end):
                    split[r['offset']] = (r, end)
                    continue
            rows.append(r)
        return rows, split

    def _split_rows(self, split, schemas, parsed):
        """Keep apart the rows of split that an artifact would have shown and that were not also found whole in the same
        database, in one that is not known, or (when the row's own is not known) in a single database."""
        from . import artifact_parsers, page_cache, schema_match

        def same(row):
            return tuple((k, str(v)) for k, v in row.items() if k not in ('offset', 'source', 'copies', 'other_offsets',
                                                                         'other_possible_tables', 'rowid', '_places'))
        rows = [r for r, _end in split.values()]
        page_cache.name_carved(rows, self.page_cache)
        for name, found in artifact_parsers.parse(list(schema_match.label_rows(rows, schemas))).items():
            have = {}
            for r in parsed.get(name, ()):
                have.setdefault(same(r), set()).add(artifact_parsers.known_db(r['source']))
            for r in found:
                home, homes = artifact_parsers.known_db(r['source']), have.get(same(r), ())
                if not (home in homes or None in homes or home is None and len(homes) == 1):
                    cell, end = split[r['offset']]          # edges counted from the page header, the cell shown
                    self.order.add((r['offset'], end), 'app record', name.replace('_', ' '),
                                   'fits table %s; %s' % (r['source_table'], r['source']), home=home, link_from=cell['page_offset'])

    def close(self):
        from .kernel_procs import forget
        from . import zram
        forget()
        zram.forget()                                   # the pages it read back from this dump
        self.db.close()
        self.m.close()
        self.fh.close()

    def need(self, *wanted):
        todo = set()
        stack = list(wanted)
        while stack:
            s = stack.pop()
            if s not in todo:
                todo.add(s)
                stack.extend(NEEDS.get(s, ()))
        for s in ORDER:
            if s in todo and s not in self.done:
                _st.T_MIN = int(datetime.datetime(YEARS[0], 1, 1, tzinfo=datetime.timezone.utc).timestamp())
                _st.T_MAX = int(datetime.datetime(YEARS[1] + 1, 1, 1, tzinfo=datetime.timezone.utc).timestamp())
                before = len(self.order.joins)
                try:
                    self._run(s)
                    self._say_apart(len(self.order.joins) - before)
                except Exception as ex:  # pylint: disable=broad-exception-caught
                    # for example the kernel's process list was not found: the stages after it read what does
                    # not need it, and this stage is not tried again for every artifact
                    _log('Android Memory: the %s stage stopped (%s: %s); what it had not read yet is not reported'
                         % (s, type(ex).__name__, ex))
                    self.db.commit()
                    self.failed[s] = '%s: %s%s' % (type(ex).__name__, ex, '; ' + self.damage if self.damage else '')
                    self.done.add(s)
        return self

    def check(self, *wanted, table=None):
        """Raise ReadError when a stage in wanted, or one it needs, stopped, or when the reader of table failed. For
        an artifact left with no rows: the run then records an error for it, not a completed read of nothing."""
        stack, seen = list(wanted), set()
        while stack:
            s = stack.pop()
            if s in self.failed:
                raise ReadError('the %s stage of the RAM dump stopped (%s)' % (s, self.failed[s]))
            if s not in seen:
                seen.add(s)
                stack.extend(NEEDS.get(s, ()))
        for name, why in self.rows('failed_readers', ['name', 'reason']):
            if name == table:
                raise ReadError('%s could not be read from the RAM dump (%s)' % (name, why))

    def rows(self, table, cols, order=None):
        """Rows of a stage table as lists, in the order of cols. Empty if the table was not written."""
        if not self.db.execute("SELECT 1 FROM sqlite_master WHERE name=?", (table,)).fetchone():
            return []
        sql = 'SELECT %s FROM "%s"' % (', '.join('"%s"' % c for c in cols), table)
        if order:
            sql += ' ORDER BY ' + order
        return [list(r) for r in self.db.execute(sql)]


MIN_SIZE = 512 << 20             # a RAM dump of a phone is at least this large
# the kernel's banner, or the name of its first task: one dump tested holds the second and not the first
KERNEL_MARK = re.compile(rb'Linux version \d+\.\d+\.\d+|swapper/0\0')
_checked = {}


def looks_like_ram(path):
    """True for a file large enough that holds a mark of a running Linux kernel. A file that is not read is
    logged, with the reason, once."""
    if path in _checked:
        return _checked[path]
    ok, why = False, 'smaller than 512 MiB'
    try:
        if os.path.getsize(path) >= MIN_SIZE:
            with open(path, 'rb') as fh, mmap.mmap(fh.fileno(), 0, access=mmap.ACCESS_READ) as m:
                ok = KERNEL_MARK.search(m) is not None
                why = 'no mark of a Linux kernel in it'
    except (OSError, ValueError) as ex:
        why = str(ex)
    if not ok:
        _log('Android Memory: %s is not read as a RAM dump (%s)' % (os.path.basename(path), why))
    _checked[path] = ok
    return ok


def get(path, *stages):
    """The Dump for path with the given stages run (each runs once per path per process)."""
    with _lock:
        d = _cache.get(path)
        if d is None:
            for old in list(_cache):         # one dump is kept open at a time
                _cache.pop(old).close()
            d = _cache[path] = Dump(path)
        return d.need(*stages)
