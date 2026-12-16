"""Android RAM dump reader: files rebuilt from memory pages, with pages missing. All input is built here."""
import collections
import hashlib
import json
import os
import sqlite3
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

# pylint: disable=wrong-import-position
from scripts import android_memory, search_files
from scripts.android_memory import (app_search_index, artifact_parsers, browser_memory, clipboard, fcm_messages, installed_apps, instagram_pending, java_serial, kernel_log, kernel_mm,
                                    kernel_procs, leveldb, logd_records, media_carve, net_sockets, notes_records, notification_policy, page_cache, page_order, prefs_xml, record_carve, schema_match, sqlite_carve, sqlite_pages, stages,
                                    system_state, task_snapshots, usage_stats, zram)
from scripts.artifacts import androidMemory

P = 4096


def quiet(*_a, **_k):
    """No progress messages."""


def dump(files, missing=()):
    """(memory, cache): each file's 4 KiB pages one after another in memory. missing: {(path, page)} left out."""
    mem, cache = bytearray(P), {}
    for path, data in files.items():
        pages = {}
        for i in range((len(data) + P - 1) // P):
            if (path, i) in missing:
                continue
            pages[i] = len(mem)
            mem += data[i * P:(i + 1) * P].ljust(P, b'\0')
        cache[path] = (len(data), pages)
    return bytes(mem), cache


def pages_of(m, cache=None):
    """The page order of a dump whose only known pages are those of cached files."""
    order = page_order.PageOrder(m)
    page_order.file_edges(order.edges, cache or {})
    return order


def wal_database(rows=300, later=40):
    """(database file, WAL file): `rows` rows in the file, `later` more only in the WAL, each its own commit."""
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'a.db')
        con = sqlite3.connect(f, isolation_level=None)
        try:
            con.execute('PRAGMA page_size=4096')
            con.execute('PRAGMA journal_mode=WAL')
            con.execute('PRAGMA wal_autocheckpoint=0')
            con.execute('CREATE TABLE note (_id INTEGER PRIMARY KEY, title TEXT, body TEXT, a TEXT, b INTEGER, c INTEGER, '
                        'd TEXT, e INTEGER)')
            for i in range(rows):
                con.execute('INSERT INTO note (title, body, b, c) VALUES (?, ?, 5, 9)', ('t%d' % i, 'x' * 100))
            con.execute('PRAGMA wal_checkpoint(TRUNCATE)')
            for i in range(later):
                con.execute('INSERT INTO note (title, body, b, c) VALUES (?, ?, 5, 9)', ('w%d' % i, 'y' * 100))
            return Path(f).read_bytes(), Path(f + '-wal').read_bytes()
        finally:
            con.close()


class Wal(unittest.TestCase):
    DB = '/data/data/com.example.app/databases/a.db'

    def test_whole_wal_is_applied(self):
        main, wal = wal_database()
        m, cache = dump({self.DB: main, self.DB + '-wal': wal})
        rows, _ = page_cache.read_databases(m, cache, quiet)
        self.assertEqual(340, len(rows))

    def test_row_deleted_later_in_the_log_is_carved(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'a.db')
            con = sqlite3.connect(f, isolation_level=None)
            try:
                for q in ('PRAGMA page_size=4096', 'PRAGMA journal_mode=WAL', 'PRAGMA wal_autocheckpoint=0',
                          'PRAGMA secure_delete=ON', 'CREATE TABLE note (_id INTEGER PRIMARY KEY, title TEXT, body TEXT)',
                          'PRAGMA wal_checkpoint(TRUNCATE)', "INSERT INTO note (title, body) VALUES ('gone', 'x')",
                          "INSERT INTO note (title, body) VALUES ('kept', 'y')", "DELETE FROM note WHERE title = 'gone'"):
                    con.execute(q)
                files = {self.DB: Path(f).read_bytes(), self.DB + '-wal': Path(f + '-wal').read_bytes()}
            finally:
                con.close()
        m, cache = dump(files)
        rows, _ = page_cache.read_databases(m, cache, quiet)
        self.assertEqual(['kept'], [r[0]['values'][1] for r in rows])
        old = [r for r in page_cache.wal_rows(m, cache, quiet) if r['values'][1] == 'gone']
        self.assertTrue(old)
        self.assertEqual({'carved WAL frame (page replaced later in the log) of ' + self.DB}, {r['source'] for r in old})
        self.assertEqual(self.DB, artifact_parsers._db(old[0]['source']))  # pylint: disable=protected-access

    def test_record_from_the_log_keeps_what_the_log_says(self):
        main, wal = wal_database(rows=5, later=3)
        for missing in (set(), {(self.DB, 1)}):               # frames applied, or not for want of a page of the file
            m, cache = dump({self.DB: main, self.DB + '-wal': wal}, missing)
            found = list(sqlite_carve.carve(m))
            logged = {r['offset']: r['source'] for r in page_cache.wal_rows(m, cache, quiet)}
            self.assertTrue(logged and set(logged) & {r['offset'] for r in found})
            rows = page_cache.add_wal_rows(found, m, cache, quiet)
            self.assertEqual(len(rows), len({r['offset'] for r in rows}))
            self.assertEqual(logged, {r['offset']: r['source'] for r in rows if r['offset'] in logged})

    def test_older_frames_of_a_database_not_whole_in_ram_are_marked(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'a.db')
            con = sqlite3.connect(f, isolation_level=None)
            try:
                for q in ('PRAGMA page_size=4096', 'PRAGMA journal_mode=WAL', 'PRAGMA wal_autocheckpoint=0',
                          'PRAGMA secure_delete=ON', 'CREATE TABLE note (_id INTEGER PRIMARY KEY, title TEXT, body TEXT)',
                          'CREATE TABLE pad (x)', "INSERT INTO pad VALUES (zeroblob(9000))",
                          'PRAGMA wal_checkpoint(TRUNCATE)', "INSERT INTO note (title, body) VALUES ('gone', 'x')",
                          "INSERT INTO note (title, body) VALUES ('kept', 'y')", "DELETE FROM note WHERE title = 'gone'"):
                    con.execute(q)
                files = {self.DB: Path(f).read_bytes(), self.DB + '-wal': Path(f + '-wal').read_bytes()}
            finally:
                con.close()
        m, cache = dump(files, {(self.DB, len(files[self.DB]) // P - 1)})       # its last page not in RAM
        old = [r for r in page_cache.wal_rows(m, cache, quiet) if r['values'][1] == 'gone']
        self.assertTrue(old)
        self.assertEqual({'carved WAL frame (page replaced later in the log) of ' + self.DB}, {r['source'] for r in old})

    def test_log_shorter_than_its_header_is_skipped(self):
        main, wal = wal_database(rows=5)
        for size in (4, 8, 20, 31):
            m, cache = dump({self.DB: main, self.DB + '-wal': wal[:size]})
            self.assertEqual([], page_cache.wal_rows(m, cache, quiet))
            self.assertEqual(5, len(page_cache.read_databases(m, cache, quiet)[0]))

    def test_wal_with_a_missing_page_is_not_applied(self):
        main, wal = wal_database()
        m, cache = dump({self.DB: main, self.DB + '-wal': wal}, {(self.DB + '-wal', 20)})
        rows, _ = page_cache.read_databases(m, cache, quiet)
        self.assertEqual(300, len(rows))                       # every row of the file, and no older page over it
        carved = page_cache.wal_rows(m, cache, quiet)
        self.assertTrue(any(r['values'] and r['values'][1] == 'w0' for r in carved))
        _data, info = page_cache.merged_database(m, cache, self.DB)
        self.assertTrue(info['wal_cut'])
        self.assertEqual(0, info['pages_from_wal'])

    def test_page_of_zeros_in_ram_is_not_counted_as_missing(self):
        main, _ = wal_database(rows=300)
        main = main[:2 * P] + bytes(P) + main[3 * P:]
        for missing, want in ((set(), ''), ({(self.DB, 2)}, '3'), ({(self.DB, 3)}, '4')):
            m, cache = dump({self.DB: main}, missing)
            info = page_cache.merged_database(m, cache, self.DB)[1]
            self.assertEqual((len(missing), want), (info['pages_missing'], info['missing_pages']))

    def test_saved_copy_says_why_the_wal_was_not_applied(self):
        main, wal = wal_database()
        for missing, want in ((set(), 'yes'), ({(self.DB + '-wal', 20)}, 'no: part of the WAL was not in RAM')):
            m, cache = dump({self.DB: main, self.DB + '-wal': wal}, missing)
            with tempfile.TemporaryDirectory() as d:
                row = page_cache.save_databases(m, cache, os.path.join(d, 'a # b'), log=quiet)[0]
            self.assertEqual((want, 'ok'), (row['wal_applied'], row['sqlite_check']))

    def test_frames_after_the_end_of_the_log_are_not_a_gap(self):
        main, wal = wal_database()
        stale = wal + b'\x01' * (2 * (P + 24))                # left over from an earlier, longer log
        frames, size, cut = sqlite_pages.wal_frames(stale, P, set(range(len(stale) // P + 1)))
        self.assertFalse(cut)
        self.assertEqual(len(sqlite_pages.wal_frames(wal, P)[0]), len(frames))
        self.assertTrue(size and main)

    def test_carved_wal_record_needs_every_page_it_spans(self):
        main, wal = wal_database(rows=5, later=40)
        path = self.DB + '-wal'
        whole, cache = dump({self.DB: main, path: wal})
        for gone in range(1, len(wal) // P):
            m, cut = dump({self.DB: main, path: wal}, {(path, gone)})
            for r in page_cache.wal_rows(m, cut, quiet):
                self.assertNotIn('\0', str(r['values']))
        self.assertTrue(whole and cache)


def abx(entries):
    """Android binary XML of a settings file: <map><string name="...">text</string>...</map>."""
    out, names = bytearray(b'ABX\x00\x10'), []

    def text(s):
        return struct.pack('>H', len(s)) + s.encode()

    def interned(s):
        if s in names:
            return struct.pack('>h', names.index(s))
        names.append(s)
        return struct.pack('>h', -1) + text(s)
    out += b'\x32' + interned('map')
    for k, v in entries:
        out += b'\x32' + interned('string') + b'\x2f' + interned('name') + text(k) + b'\x24' + text(v) + \
            b'\x33' + interned('string')
    return bytes(out + b'\x33' + interned('map') + b'\x11')


class Xml(unittest.TestCase):
    PATH = '/data/data/com.example.app/shared_prefs/a.xml'
    ENTRIES = [('key%d' % i, 'value %d ' % i * 8) for i in range(120)]

    def check(self, data):
        m, cache = dump({self.PATH: data})
        rows = prefs_xml.settings(m, cache, log=quiet)
        self.assertEqual(self.ENTRIES, [(r['name'], r['value']) for r in rows])
        self.assertEqual({1}, {r['file_complete'] for r in rows})
        self.assertEqual({P}, {r['offset'] for r in rows})      # where the file is, not its inode
        self.assertGreater(len(data), 2 * P)
        m, cache = dump({self.PATH: data}, {(self.PATH, 1)})
        rows = prefs_xml.settings(m, cache, log=quiet)
        got = [(r['name'], r['value']) for r in rows]
        self.assertTrue(got)
        self.assertEqual(self.ENTRIES[:len(got)], got)         # whole entries before the gap, unchanged
        self.assertEqual({0}, {r['file_complete'] for r in rows})

    def test_binary_xml(self):
        self.check(abx(self.ENTRIES))

    def test_binary_xml_text_is_java_s_utf_8(self):
        java = b'a\xed\xa0\xbd\xed\xb8\x80b\xc0\x80c\xc3\xa9'                 # U+1F600 as two surrogates, NUL as two bytes
        data = abx([('k', 'x' * len(java))]).replace(b'x' * len(java), java)
        m, cache = dump({self.PATH: data})
        self.assertEqual(['a\U0001F600b\0c\xe9'], [r['value'] for r in prefs_xml.settings(m, cache, log=quiet)])

    def test_text_xml(self):
        self.check(('<map>%s</map>' % ''.join('<string name="%s">%s</string>\n' % e for e in self.ENTRIES)).encode())

    def test_set_cut_by_the_gap_is_left_out_whole(self):
        head = ''.join('<string name="k%d">%s</string>\n' % (i, 'v' * 60) for i in range(40))
        items = ''.join('<string>%s</string>' % ('m%03d' % i * 10) for i in range(200))
        data = ('<map>%s<set name="s">%s</set></map>' % (head, items)).encode()
        self.assertLess(len(head), P)
        m, cache = dump({self.PATH: data}, {(self.PATH, 1)})
        names = [r['name'] for r in prefs_xml.settings(m, cache, log=quiet)]
        self.assertIn('k0', names)
        self.assertNotIn('s', names)

    def test_gap_in_other_xml_keeps_the_whole_records_before_it(self):
        path = '/data/system/notification_policy.xml'
        pkgs = ''.join('<package name="com.example.app%03d" importance="3">%s</package>\n' % (i, '<channel id="c" />' * 3)
                       for i in range(120))
        data = ('<notification-policy><ranking>%s</ranking></notification-policy>' % pkgs).encode()
        m, cache = dump({path: data}, {(path, 1)})
        root = prefs_xml.parse_cached(m, *cache[path])
        got = [e.get('name') for e in root.iter('package')]
        self.assertTrue(got)
        self.assertEqual(['com.example.app%03d' % i for i in range(len(got))], got)

    def test_attribute_cut_by_the_gap_drops_its_element(self):
        root, still_open = prefs_xml._abx(abx([('a', 'b'), ('c', 'd')])[:-12])  # pylint: disable=protected-access
        self.assertEqual('map', root.tag)
        self.assertTrue(still_open)


class Apps(unittest.TestCase):
    def test_packages_list_line_across_a_gap_is_skipped(self):
        line = 'com.example.app%03d %d 0 /data/user/0/com.example.app%03d default:targetSdkVersion=30 none 0 1 1 @null\n'
        data = ''.join(line % (i, 10000 + i, i) for i in range(150)).encode()
        path = '/data/system/packages.list'
        m, cache = dump({path: data}, {(path, 1)})
        rows = installed_apps.apps(m, cache, quiet)
        self.assertTrue(0 < len(rows) < 150)
        for r in rows:
            self.assertEqual(10000 + int(r['package'][-3:]), r['uid'])
            self.assertTrue(r['data_dir'].endswith(r['package']))
            self.assertIn('pages missing', r['source'])


    def test_packages_xml_alone_lists_its_apps(self):
        path = '/data/system/packages.xml'
        m, cache = dump({path: b'<packages><package name="com.example.a" userId="10123" version="7"/></packages>'})
        rows = installed_apps.apps(m, cache, quiet)
        self.assertEqual([('com.example.a', 10123, '7', P)], [(r['package'], r['uid'], r['version'], r['offset']) for r in rows])

    def test_bluetooth_section_cut_by_a_gap_is_left_out_and_a_differing_backup_kept_apart(self):
        conf = '/data/misc/bluedroid/bt_config.conf'
        pad = ''.join('[aa:bb:cc:dd:ee:%02x]\nName = pad %d\nPadding = %s\n\n' % (i, i, 'p' * 300) for i in range(12))
        text = pad + '[11:22:33:44:55:66]\nName = %s\nLinkKey = 00\nFill = ' + 'f' * 5000 + '\n\n'
        data = (text % 'new').encode()
        cut = (len(pad) + 40) // P + 1                   # a page inside the last section, after its name
        m, cache = dump({conf: data, conf[:-4] + 'bak': (text % 'old').encode()}, {(conf, cut)})
        rows = [r for r in system_state.bluetooth(m, cache, quiet) if r['address'] == '11:22:33:44:55:66']
        self.assertEqual([('old', 'bt_config.bak')], [(r['name'], r['in_files']) for r in rows])

    def test_schema_text_ends_at_its_own_column_list(self):
        sql = "CREATE TABLE a (id INTEGER PRIMARY KEY, b TEXT DEFAULT '(x', c INT CHECK (c > 0))\x0f\x07CREATE TABLE z (q, r)"
        self.assertEqual(['id', 'b', 'c'], [c[0] for c in schema_match.parse_create(schema_match.one_statement(sql))[1]])  # pylint: disable=unsubscriptable-object

    def test_packages_backup_is_read_before_packages_xml(self):
        xml = b'<packages><package name="com.example.a" userId="10123" version="%d"/></packages>'
        m, cache = dump({'/data/system/packages.xml': xml % 7, '/data/system/packages-backup.xml': xml % 6})
        self.assertEqual(['6'], [r['version'] for r in installed_apps.apps(m, cache, quiet)])

    def test_data_folder_is_the_one_of_the_row_s_user(self):
        listed = ''.join('%s 10123 0 %s default:targetSdkVersion=30 none 0 1 1 @null\n' % x for x in (
            ('com.example.a', '/data/user/0/com.example.a'), ('com.example.b', '/data/user_de/0/com.example.b'),
            ('com.example.c', '/data/data/com.example.c'), ('com.example.d', '/data/system'),
            ('com.example.e', '/mnt/expand/11-22/user/0/com.example.e')))
        state = b'<package-restrictions>' + b''.join(b'<pkg name="com.example.%c"/>' % c for c in b'abcde') + b'</package-restrictions>'
        m, cache = dump({'/data/system/packages.list': listed.encode(), '/data/system/users/0/package-restrictions.xml': state,
                         '/data/system/users/150/package-restrictions.xml': state})
        got = {(r['user'], r['package'][-1]): r['data_dir'] for r in installed_apps.apps(m, cache, quiet)}
        self.assertEqual([x.split(' ')[3] for x in listed.splitlines()], [got[0, c] for c in 'abcde'])
        self.assertEqual(['/data/user/150/com.example.a', '/data/user_de/150/com.example.b', '/data/user/150/com.example.c', '',
                          '/mnt/expand/11-22/user/150/com.example.e'], [got[150, c] for c in 'abcde'])

    def test_task_with_only_a_snapshot_record_keeps_its_offset(self):
        m, cache = dump({'/data/system_ce/0/snapshots/7.proto': proto((1, 1))})
        self.assertEqual([P], [r['offset'] for r in task_snapshots.tasks(m, cache, quiet)])


class Values(unittest.TestCase):
    def test_leaf_page_of_256_records_is_read(self):
        cells, ptrs, at = b'', [], P
        for i in range(256):
            cell = bytes([3, i & 0x7f, 2, 1, 5])             # payload length, rowid, header (its length, a 1-byte integer), value
            at -= len(cell)
            ptrs.append(at)
            cells = cell + cells
        page = struct.pack('>BHHHB', 0x0D, 0, 256, at, 0) + struct.pack('>256H', *ptrs)
        page = page.ljust(at, b'\0') + cells
        self.assertEqual(256, len(list(sqlite_carve.carve(b'\0' * P + page))))

    def test_page_size_is_the_one_the_records_end_at(self):
        for ps in (1024, 2048, 4096, 8192, 16384):
            with self.subTest(ps), tempfile.TemporaryDirectory() as d:
                f = os.path.join(d, 'a.db')
                con = sqlite3.connect(f)
                con.execute('PRAGMA page_size=%d' % ps)
                con.execute('CREATE TABLE t (a INTEGER, b TEXT)')
                con.executemany('INSERT INTO t VALUES (?, ?)', ((i, 'x' * 60) for i in range(1000)))
                con.commit()
                con.close()
                got = [r['values'][0] for r in sqlite_carve.carve(Path(f).read_bytes()) if r['ncols'] == 2]
                self.assertEqual(list(range(1000)), got)

    def test_binary_value_of_a_loose_page_keeps_its_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'a.db')
            con = sqlite3.connect(f)
            con.execute('PRAGMA page_size=4096')
            con.execute('CREATE TABLE t (pk TEXT, data BLOB)')
            con.execute('INSERT INTO t VALUES (?, ?)', ('a', b'\x08\x01'))
            con.commit()
            con.close()
            page = Path(f).read_bytes()[P:2 * P]
        text, blob = next(sqlite_carve.carve(b'\0' * P + page))['values']
        self.assertEqual(('a', '<blob 2 bytes>', b'\x08\x01'), (text, blob, getattr(blob, 'raw', None)))

    def test_table_with_text_and_numbers_sqlite_refuses(self):
        con = sqlite3.connect(':memory:')
        stages.write_table(con, None, 't', [dict(offset=1, a='x\ud800y', b=1 << 70)], ['a', 'b'])
        self.assertEqual([('x\\ud800y', str(1 << 70))], con.execute('SELECT a, b FROM t').fetchall())
        con.close()

    def test_failing_reader_leaves_an_empty_table(self):
        def broken():
            raise KeyError('x')
        con = sqlite3.connect(':memory:')
        with mock.patch.object(stages, 'print', quiet, create=True):
            stages.read_table(con, None, 't', broken, ['a'])
        self.assertEqual(0, con.execute('SELECT count(*) FROM t').fetchone()[0])
        con.close()

    def test_ipv6_addresses(self):
        for text, want in (('2001:4860:4860::8888', True), ('64:ff9b::808:808', True), ('64:ff9b::', False),
                           ('::', False), ('ffff:ffc0::1', False)):
            raw = net_sockets.ipaddress.IPv6Address(text).packed
            self.assertEqual(want, net_sockets._plausible_v6(raw), text)  # pylint: disable=protected-access

    def test_video_header_is_read_from_its_own_box_only(self):
        box = lambda kind, data: struct.pack('>I', 8 + len(data)) + kind + data
        head = struct.pack('>IIIII', 0, 2082844800 + 1000, 0, 10, 50) + bytes(80)
        ftyp = box(b'ftyp', b'isomisom')
        for moov, after, want in ((box(b'udta', b'mvhd' * 9) + box(b'mvhd', head), b'', (5.0, 1000)),
                                  (box(b'udta', b'mvhd' + head), b'', (None, None)), (box(b'mvhd', b''), head, (None, None))):
            m = ftyp + box(b'moov', moov) + box(b'mdat', after + bytes(40))
            info = media_carve.mp4(m, 0, len(m))[2]
            self.assertEqual(want, (info.get('duration_s'), info.get('created_epoch')))

    def test_video_box_larger_than_the_dump(self):
        def box(kind, body, size=None):
            return struct.pack('>I4s', size or len(body) + 8, kind) + body
        head = box(b'ftyp', b'isom' + b'\0' * 12) + box(b'moov', b'\0' * 64)
        good = head + box(b'mdat', b'\1' * 500)
        stop, status, _ = media_carve.mp4(good + b'\0' * 64, 0, len(good) + 64)
        self.assertEqual(len(good), stop)
        self.assertNotIn('cut short', status)
        for size in (1 << 30, 0):
            body = struct.pack('>I4s', size, b'mdat') + b'\1' * 5000
            stop, status, _ = media_carve.mp4(head + body, 0, len(head + body))
            self.assertEqual(len(head), stop)
            self.assertIn('cut short', status)


class DamagedMemory(unittest.TestCase):
    def test_table_block_with_a_wrong_bit_is_not_read(self):
        entry = bytes([0, 9, 3]) + b'k' + struct.pack('<Q', 7 << 8 | 1) + b'val'
        raw = entry + struct.pack('<II', 0, 1)
        crc = leveldb.crc32c(raw + b'\0')
        crc = (((crc >> 15) | (crc << 17)) + 0xA282EAD8) & 0xFFFFFFFF
        block = raw + b'\0' + struct.pack('<I', crc)
        have = lambda _a, _b: True  # pylint: disable=unnecessary-lambda-assignment
        self.assertEqual(raw, leveldb._block(block, 0, len(raw), have))  # pylint: disable=protected-access
        bad = bytearray(block)
        bad[13] ^= 1
        self.assertIsNone(leveldb._block(bytes(bad), 0, len(raw), have))  # pylint: disable=protected-access

    def test_share_of_kernel_addresses_with_a_wrong_bit(self):
        good = 0xFFFFFF8012345678
        decayed = [good ^ (1 << 40 + i % 24) for i in range(240)]
        self.assertEqual(0, kernel_procs.flipped_bits(struct.pack('<512Q', *[good] * 512) * 4, step=1))
        page = struct.pack('<512Q', *[good] * 240, *decayed, *[0] * 32)
        self.assertEqual(0.5, kernel_procs.flipped_bits(page * 4, step=1))
        # valid addresses of a kernel that keeps some objects where one of the bits is always clear
        page = struct.pack('<512Q', *[good, 0xFFFFFE8012345678] * 256)
        self.assertEqual(0, kernel_procs.flipped_bits(page * 4, step=1))
        self.assertIsNone(kernel_procs.flipped_bits(bytes(P) * 4, step=1))

    def test_a_damaged_dump_says_so_in_the_log_and_the_error(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(android_memory, '_log') as log, \
                mock.patch.object(kernel_procs, 'flipped_bits', return_value=0.44):
            f = os.path.join(d, 'x.bin')
            Path(f).write_bytes(b'\0' * P)
            one = android_memory.Dump(f)
            try:
                with mock.patch.object(one, '_run', side_effect=RuntimeError('no list')):
                    one.need('props')
                self.assertIn('44% of the kernel addresses', log.call_args_list[0].args[0])
                self.assertIn('memory is damaged', one.failed['props'])
            finally:
                one.close()


class FullSearchStopped(unittest.TestCase):
    def test_app_search_still_runs_after_the_full_search_stopped(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(android_memory, '_log'):
            f = os.path.join(d, 'x.bin')
            Path(f).write_bytes(b'\0' * P)
            one = android_memory.Dump(f)
            try:
                one.page_cache = {'x': (0, {})}
                one.done |= {'records'}
                with mock.patch.object(record_carve, 'from_cache', return_value=(['row'], [])) as search:
                    one._run('records_app')  # pylint: disable=protected-access
                    self.assertEqual(0, search.call_count)
                    one.done.discard('records_app')
                    one.failed['records'] = 'MemoryError: '
                    one._run('records_app')  # pylint: disable=protected-access
                self.assertEqual((1, ['row']), (search.call_count, one.carved))
            finally:
                one.close()


class PushAndPolicy(unittest.TestCase):
    def test_manual_rule_reports_its_stored_state(self):
        xml = ('<notification-policy><zen user="0"><manual enabled="%s" zen="1" /></zen></notification-policy>')
        for stored, shown in (('true', 'yes'), ('false', 'no')):
            m, cache = dump({notification_policy.PATHS[0]: (xml % stored).encode()})
            rows = [r for r in notification_policy.access(m, cache, log=quiet) if 'manual' in r['setting']]
            self.assertEqual([('Do Not Disturb manual rule', shown)], [(r['setting'], r['enabled']) for r in rows])

    def test_same_push_in_two_profiles_is_two_rows(self):
        def field(n, v):
            return bytes([n << 3 | 2, len(v)]) + v
        val = field(1, b'1') + field(2, field(5, b'com.example') + field(9, b'id-1'))
        found = [('p', s, '000003.log', 'log', o, 1, 'put', b'k', val)
                 for s, o in (('/data/user/0/g', 1), ('/data/user/0/g', 2), ('/data/user/150/g', 3))]
        with mock.patch.object(leveldb, 'entries', lambda *_a: found):
            rows = fcm_messages.messages(b'', {}, log=quiet)
        self.assertEqual([2, 1], [r['copies'] for r in rows])


class Records(unittest.TestCase):
    def test_whole_database_with_the_same_table_is_named(self):
        main, _ = wal_database(rows=300)
        a, b = '/data/data/com.example.a/databases/a.db', '/data/data/com.example.b/databases/b.db'
        m, cache = dump({a: main, b: main}, {(a, 3)})
        by_sql, _info, skip = record_carve.tables_from_cache(m, cache)
        self.assertEqual([[(a, 'note'), (b, 'note')]], list(by_sql.values()))
        self.assertTrue(all(skip[o >> 12] for o in cache[b][1].values()))

    def test_record_found_in_another_file_is_not_credited(self):
        main, _ = wal_database(rows=300)
        a, other = '/data/data/com.example.a/databases/a.db', '/data/data/com.example.c/databases/c.db-wal'
        # page 2 is the table's first page of records: page 1 only points to it, and holds no records once
        # SQLite wipes freed space (secure_delete, on by default in some builds)
        m, cache = dump({a: main, other: main[3 * P:]}, {(a, i) for i in range(3, len(main) // P)})
        with mock.patch.object(record_carve.parscan, 'scan', lambda _p, mem, fn, args: fn(mem, 0, len(mem), *args)):
            labelled, in_file = record_carve.from_cache(m, cache, pages_of(m, cache), log=quiet)
            size, pages = cache.pop(other)
            loose, anywhere = record_carve.from_cache(m, cache, pages_of(m, cache), log=quiet)
            cache[a + '-wal'] = (size, pages)
            own, _rows = record_carve.from_cache(m, cache, pages_of(m, cache), log=quiet)
        inside = {o >> 12 for o in cache[a][1].values()}
        self.assertTrue(labelled)
        self.assertTrue(all(r[0]['offset'] >> 12 in inside for r in labelled))
        self.assertGreater(len(loose), len(labelled))
        self.assertEqual(len(loose), len(own))
        self.assertEqual({'a page of this database'}, {r['found_in'] for r in in_file})
        self.assertIn('memory whose file is not known', {r['found_in'] for r in anywhere})

    def test_places_found_by_table_layout_count_as_copies(self):
        spec = dict(name='notes', db='a.db', tables=('note',), need=('title',), fields=[('title', 'title', None)])
        r = dict(offset=P, rowid=None, ncols=2, values=[None, 't'], also_at=[3 * P, 5 * P],
                 source='record carved from RAM (in a page of its file, table layout of /data/data/a/databases/a.db)')
        with mock.patch.object(artifact_parsers, 'ARTIFACTS', [spec]):
            out = artifact_parsers.parse([(r, 'note', ['_id', 'title'], [], [True, False], [('note', ['_id', 'title'], [True, False])])])
        self.assertEqual([(3, '0x%X, 0x%X' % (3 * P, 5 * P))], [(x['copies'], x['other_offsets']) for x in out['notes']])

    def test_damaged_input_is_refused(self):
        m = b'\x03\x01' * 3000
        self.assertRaises(ValueError, stages.decode_payload, m, 0, len(m))
        e = dict(offset=0, sec=1, nsec=0, uid=0, pid=1, tid=1, seq=1)
        for body, want in ((b'\x04tag cut here', (None, logd_records.NO_NUL)), (b'\x04tag\0msg\0', ('msg', 'ok'))):
            r = logd_records.decode_serialized(dict(e, body=body))
            self.assertEqual(('tag cut here' if want[0] is None else 'tag',) + want, (r['tag'], r['message'], r['status']))
        for cut in (b'\x09\x01\x02', b'\x0d\x01'):
            self.assertRaises(ValueError, usage_stats.fields, cut)

    def test_one_place_read_two_ways_is_one_copy(self):
        main, _ = wal_database(rows=2)
        db = '/data/data/com.example.a/databases/a.db'
        m, cache = dump({db: main})
        page = [r for r in sqlite_carve.carve(m) if r['ncols'] == 8]
        rebuilt = [r for r, *_x in page_cache.read_databases(m, cache, quiet)[0]]
        self.assertEqual([r['offset'] + r['lead'] for r in page], [r['offset'] + r['lead'] for r in rebuilt])
        spec = dict(name='notes', db='a.db', tables=('note',), need=('title',), fields=[('title', 'title', None)])
        cols = ['_id', 'title', 'body', 'a', 'b', 'c', 'd', 'e']
        at = page[0]['offset'] + page[0]['lead']
        found = [dict(page[0], offset=o, lead=0, rowid=None) for o in (at, at + 5 * P)]
        with mock.patch.object(artifact_parsers, 'ARTIFACTS', [spec]):
            for rows in (rebuilt[:1] + found + page[:1], found + page[:1]):
                src = 'rebuilt file ' + db
                out = artifact_parsers.parse([(dict(r, source=src), 'note', cols, [], [False] * 8, [('note', cols, [False] * 8)]) for r in rows])
                self.assertEqual([2], [r['copies'] for r in out['notes']])
                self.assertEqual('0x%X' % (at + 5 * P), out['notes'][0]['other_offsets'])

    def test_note_read_from_its_database_is_listed_once(self):
        found = [dict(offset=5, copies=1, _offs={5}), dict(offset=5, copies=3, _offs={5, 9, 12}), dict(offset=7, copies=1, _offs={7})]
        self.assertEqual([(9, 2), (7, 1)], [(r['offset'], r['copies']) for r in notes_records.not_in(found, [{'_places': {5}}])])
        self.assertEqual(3, len(notes_records.not_in(found, [])))

    def test_text_kept_as_a_blob_is_found(self):
        db, other = '/data/data/com.example.a/databases/a.db', '/data/data/com.example.c/databases/c.db'
        for table, loose_wanted in (('sdoc', True), ('note', False)):
            with tempfile.TemporaryDirectory() as d:
                con = sqlite3.connect(os.path.join(d, 'a.db'), isolation_level=None)
                try:
                    con.execute('PRAGMA page_size=4096')
                    con.execute('CREATE TABLE %s (_id INTEGER PRIMARY KEY, title TEXT, body BLOB, a TEXT, b INTEGER, c INTEGER, '
                                'd TEXT, e INTEGER)' % table)
                    for i in range(300):
                        con.execute('INSERT INTO %s (title, body, b, c) VALUES (?, ?, 5, 9)' % table, ('title %d' % i, b'plain words ' * 8))
                finally:
                    con.close()
                main = Path(d, 'a.db').read_bytes()
            m, cache = dump({db: main, other: main[3 * P:]}, {(db, i) for i in range(3, len(main) // P)})
            del cache[other]                                     # pages of no known file
            with mock.patch.object(record_carve.parscan, 'scan', lambda _p, mem, fn, args: fn(mem, 0, len(mem), *args)):
                rows, _carved = record_carve.from_cache(m, cache, pages_of(m, cache), log=quiet)
            own = {o >> 12 for o in cache[db][1].values()}
            self.assertTrue([r for r in rows if r[0]['offset'] >> 12 in own], table)
            self.assertEqual(loose_wanted, any(r[0]['offset'] >> 12 not in own for r in rows), table)

    def test_same_record_in_two_databases_is_two_records(self):
        rec = lambda o, home: [o, ['x'], {o}, home]  # pylint: disable=unnecessary-lambda-assignment
        found = {('t', 's', 'a'): rec(5, 'a'), ('t', 's', None): rec(2, None),
                 ('t', 'u', 'a'): rec(7, 'a'), ('t', 'u', 'b'): rec(8, 'b'), ('t', 'u', None): rec(3, None)}
        record_carve._join_loose_copies(found)  # pylint: disable=protected-access
        self.assertEqual({('t', 's', 'a'), ('t', 'u', 'a'), ('t', 'u', 'b'), ('t', 'u', None)}, set(found))
        self.assertEqual([5, ['x'], {2, 5}, 'a'], found[('t', 's', 'a')])

    def test_record_on_an_unproven_edge_counts_only_for_its_own_file(self):
        a, b = '/data/user/0/com.example.a/databases/a.db', '/data/user/150/com.example.a/databases/a.db'
        by = {'q': [(a, 'note'), (b, 'note')]}
        for pages, copies, joins in (({a: 0, b: P}, 1, [b]), ({a: 0}, 2, [])):     # the one on the edge: of b, of no known file
            m = bytearray(4 * P)
            found = [(('q',), 100, 120, ['x'], b's', False), (('q',), 2 * P - 10, 2 * P + 10, ['x'], b's', False)]
            cache = {p: (P, {0: fo}) for p, fo in pages.items()}
            order = page_order.PageOrder(m)
            with mock.patch.object(record_carve.parscan, 'scan', return_value=found), \
                    mock.patch.object(record_carve, 'tables_from_cache', return_value=(by, {'q': [('t', 'text', False, False)]}, b'\0' * 4)):
                _labelled, rows = record_carve.from_cache(m, cache, order, log=quiet)
            self.assertEqual([(a, copies)], [(r['database'], r['copies']) for r in rows])
            self.assertEqual(['record carved from RAM (in a page of its file, table layout of %s)' % a], [x[0]['source'] for x in _labelled])
            self.assertEqual('/data/data/com.example.a/databases/a.db', artifact_parsers._db(_labelled[0][0]['source']))  # pylint: disable=protected-access
            self.assertEqual(['fits table note of ' + p for p in joins], [r['details'] for r in order.joins.values()])

    def test_record_of_no_known_file_says_so(self):
        a, m = '/data/user/0/com.example.a/databases/a.db', bytearray(2 * P)
        with mock.patch.object(record_carve.parscan, 'scan', return_value=[(('q',), 100, 120, ['x'], b's', False)]), \
                mock.patch.object(record_carve, 'tables_from_cache',
                                  return_value=({'q': [(a, 'note')]}, {'q': [('t', 'text', False, False)]}, b'\0' * 2)):
            labelled, _rows = record_carve.from_cache(m, {a: (P, {0: P})}, page_order.PageOrder(m), log=quiet)
        self.assertEqual(['record carved from RAM (its file is not known, table layout of %s)' % a], [x[0]['source'] for x in labelled])

    def test_record_only_in_a_log_is_not_shown_as_current_and_a_loose_one_keeps_every_fit(self):
        a, b = '/data/user/0/com.example.a/databases/a.db', '/data/user/0/com.example.b/databases/b.db'
        tables = ({'q': [(a, 'note')], 'r': [(b, 'memo')]}, {k: [('t', 'text', False, False)] for k in 'qr'}, b'\0' * 3)
        for cache, want, fits in (({a + '-wal': (P, {0: P})}, 'in a page of its write-ahead log, not shown to be the current '
                                   'version, table layout of %s' % a, 1),
                                  ({a: (P, {0: P})}, 'its file is not known, table layout of %s' % a, 2)):
            m = bytearray(3 * P)
            at = P + 100 if fits == 1 else 2 * P + 100  # in a page of the log, or in memory of no known file
            with mock.patch.object(record_carve.parscan, 'scan', return_value=[(('q', 'r'), at, at + 20, ['x'], b's', False)]), \
                    mock.patch.object(record_carve, 'tables_from_cache', return_value=tables):
                labelled, _rows = record_carve.from_cache(m, cache, page_order.PageOrder(m), log=quiet)
            self.assertEqual(['record carved from RAM (%s)' % want], [x[0]['source'] for x in labelled])
            self.assertEqual(fits, len(labelled[0][5]))

    def test_record_in_a_log_and_in_loose_memory_keeps_the_log_label(self):
        a = '/data/user/0/com.example.a/databases/a.db'
        tables = ({'q': [(a, 'note')]}, {'q': [('t', 'text', False, False)]}, b'\0' * 3)
        hits = [(('q',), at, at + 20, ['x'], b's', False) for at in (P + 100, 2 * P + 100)]
        m = bytearray(3 * P)
        with mock.patch.object(record_carve.parscan, 'scan', return_value=hits), \
                mock.patch.object(record_carve, 'tables_from_cache', return_value=tables):
            labelled, _rows = record_carve.from_cache(m, {a + '-wal': (P, {0: P})}, page_order.PageOrder(m), log=quiet)
        self.assertEqual({'record carved from RAM (in a page of its write-ahead log, not shown to be the current version, '
                          'table layout of %s)' % a}, {x[0]['source'] for x in labelled})

    def test_same_row_carved_from_two_profiles_names_both(self):
        main, _ = wal_database(rows=300)
        a, b = '/data/user/0/com.example.a/databases/a.db', '/data/user/150/com.example.a/databases/a.db'
        m, cache = dump({a: main, b: main}, {(p, i) for p in (a, b) for i in range(3, len(main) // P)})
        with mock.patch.object(record_carve.parscan, 'scan', lambda _p, mem, fn, args: fn(mem, 0, len(mem), *args)):
            _labelled, rows = record_carve.from_cache(m, cache, pages_of(m, cache), log=quiet)
        by = {p: sorted(r['columns'] for r in rows if r['database'] == p) for p in (a, b)}
        self.assertTrue(by[a])
        self.assertEqual(by[a], by[b])

    def test_record_across_an_edge_is_read_from_the_next_page_of_its_file(self):
        main, wal = wal_database(rows=300, later=40)
        a = '/data/user/0/com.example.a/databases/a.db'
        gone = {(a, i) for i in range(1, len(main) // P)}                  # only its first page: the WAL is all that is read
        m, cache = dump({a: main, a + '-wal': wal}, gone)
        log_pages = cache[a + '-wal'][1]
        mem = bytearray(m[:min(log_pages.values())])                      # the log's pages again, last first, junk between
        shuffled = {}
        for i in sorted(log_pages, reverse=True):
            mem += b"\x01" * P                                            # not text, so nothing decodes into it
            shuffled[i] = len(mem)
            mem += m[log_pages[i]:log_pages[i] + P]
        moved = {a: cache[a], a + '-wal': (cache[a + '-wal'][0], shuffled)}
        got = {}
        for name, mm, cc in (('in order', m, cache), ('moved', bytes(mem), moved)):
            with mock.patch.object(record_carve.parscan, 'scan', lambda _p, x, fn, args: fn(x, 0, len(x), *args)):
                order = pages_of(mm, cc)
                labelled, rows = record_carve.from_cache(mm, cc, order, log=quiet)
            got[name] = (sorted((r['columns'], r['copies']) for r in rows), [x[0]['source'] for x in labelled],
                         [j for j in order.joins.values() if j['artifact'] == 'Carved App Records'])
            for x in labelled:                                             # Offset is a copy that is whole where it is
                r = record_carve.decode(mm, x[0]['offset'], x[0]['ncols'], len(mm))
                self.assertEqual([str(v) for v in x[0]['values']], [str(v) for v in r[0]] if r else None)
        self.assertGreater(len(got['in order'][0]), 30)
        self.assertEqual(got['in order'][0], got['moved'][0])                 # same records, same number of copies
        self.assertEqual([], got['moved'][2])                                 # none left as an unproven join
        # every record here also has a whole copy in another frame of the log, so none is labelled as read across
        self.assertFalse(any('read on into' in s for x in got.values() for s in x[1]))

    def test_only_a_log_or_a_database_of_large_pages_is_read_across_an_edge(self):
        main, wal = wal_database(rows=20, later=2)
        lay = record_carve._db_layout  # pylint: disable=protected-access
        self.assertIsNone(lay(main, 'a.db', {0: 0}))                          # 4 KB pages: a record never crosses one
        self.assertEqual((56, 4120, 4096), lay(wal, 'a.db-wal', {0: 0}))
        self.assertIsNone(lay(wal, 'a.db-wal', {1: 0}))                        # its header is not in RAM
        big = bytearray(main[:100])
        big[16:18] = (8192).to_bytes(2, 'big')
        self.assertEqual((0, 8192, 8192), lay(bytes(big), 'a.db', {0: 0}))
        inside = record_carve._inside_one  # pylint: disable=protected-access
        self.assertTrue(inside((56, 4120, 4096), 4000, 4150))                 # across the file's 4 KB edge, in one frame
        self.assertFalse(inside((56, 4120, 4096), 4100, 4160))                # across the end of a frame's page
        self.assertFalse(inside((0, 8192, 8192), 8000, 8300))

    def across_cases(self, page_size, at, vals, loose_copy=False, filler=b'\x01'):
        """from_cache over a write-ahead log of page_size whose 4 KB pages lie apart in the dump, with one record at
        file offset `at`; loose_copy puts the same bytes across an unproven edge in memory of no known file."""
        a = '/data/user/0/com.example.a/databases/a.db'
        def varint(n):
            out = [n & 0x7f]
            while n > 0x7f:
                n >>= 7
                out.insert(0, 0x80 | (n & 0x7f))
            return bytes(out)
        types = b''.join(varint(13 + 2 * len(v)) for v in vals) + b'\x01'                   # and a 1-byte integer
        rec = varint(1 + len(types)) + types + b''.join(vals) + b'\x07'
        npages = (at + len(rec)) // P + 1
        log = bytearray(npages * P)
        log[:12] = b'\x37\x7f\x06\x82' + (3007000).to_bytes(4, 'big') + page_size.to_bytes(4, 'big')
        log[at:at + len(rec)] = rec
        m, pages = bytearray(P), {}
        for i in range(npages):                                            # each page of the log, then a page of filler
            pages[i] = len(m)
            m += log[i * P:(i + 1) * P] + filler * P
        if loose_copy:
            m += b'\x01' * (P - 20) + rec + b'\x01' * (P - len(rec) + 20)
        tables = ({'q': [(a, 'note')]}, {'q': [(c, 'text', False, False) for c in 'xyz'] + [('n', 'integer', False, False)]},
                  b'\0' * (len(m) // P))
        with mock.patch.object(record_carve.parscan, 'scan', lambda _p, x, fn, args: fn(x, 0, len(x), *args)), \
                mock.patch.object(record_carve, 'tables_from_cache', return_value=tables):
            return a, pages, record_carve.from_cache(bytes(m), {a + '-wal': (npages * P, pages)}, page_order.PageOrder(bytes(m)), log=quiet)

    def test_record_found_only_across_an_edge_says_so(self):
        vals = [b'first words', b'second words', b'third words']
        for loose in (False, True):                                       # a copy across an unproven edge is not a whole one
            a, pages, (labelled, rows) = self.across_cases(P, P - 20, vals, loose)
            self.assertEqual([['first words', 'second words', 'third words', 7]], [x[0]['values'] for x in labelled])
            self.assertEqual(['record carved from RAM (in a page of its write-ahead log, not shown to be the current version, read on '
                              'into the next page of that file, table layout of %s)' % a], [x[0]['source'] for x in labelled])
            self.assertEqual([(pages[0] + P - 20, 2 if loose else 1)], [(r['offset'], r['copies']) for r in rows])

    def test_record_in_a_small_page_frame_is_read_on_into_the_next_page(self):
        vals = [b'first words', b'second words', b'third words']
        _a, pages, (labelled, rows) = self.across_cases(1024, 4096 - 20, vals, filler=b'\xff')   # fourth frame: 3200 to 4224
        self.assertEqual(1, len(labelled))
        self.assertEqual([pages[0] + 4096 - 20], [r['offset'] for r in rows])

    def test_record_in_a_large_page_is_read_on_over_three_pages_of_its_file(self):
        vals = [b'words ' * 300, b'more words ' * 150, b'last words ' * 150]               # about 5,100 bytes
        _a, pages, (labelled, rows) = self.across_cases(16384, 4000, vals, filler=b'\xff')   # not text: no read in dump order
        self.assertEqual(1, len(labelled))
        self.assertEqual([pages[0] + 4000], [r['offset'] for r in rows])

    def carve_one(self, sql, rows, others=()):
        """Rows found in a database with one page of records in RAM; others: (path, CREATE TABLE) of databases
        with only their first page in RAM."""
        files, gone = {}, set()
        with tempfile.TemporaryDirectory() as d:
            for i, (path, create) in enumerate([('/data/data/com.example.z/databases/z.db', sql), *others]):
                f = os.path.join(d, '%d.db' % i)
                con = sqlite3.connect(f)
                con.execute('PRAGMA page_size=4096')
                con.execute(create)
                if not i:
                    con.executemany('INSERT INTO %s VALUES (%s)' % (create.split()[2], ','.join('?' * len(rows[0]))), rows)
                con.commit()
                con.close()
                data = Path(f).read_bytes()
                files[path] = data.ljust(4 * P, b'\0')
                gone |= {(path, 3)} if not i else {(path, 1), (path, 2), (path, 3)}
        m, cache = dump(files, gone)
        with mock.patch.object(record_carve.parscan, 'scan', lambda _p, mem, fn, args: fn(mem, 0, len(mem), *args)):
            return record_carve.from_cache(m, cache, pages_of(m, cache), log=quiet)[1]

    def test_record_fitting_two_layouts_goes_to_the_table_of_its_file(self):
        cols = '(_id INTEGER PRIMARY KEY, title TEXT, body TEXT, a INTEGER, b INTEGER, c INTEGER, d INTEGER, e INTEGER)'
        rows = [(i + 1, 'title %d' % i, 'body of it', 500, 900, 5, 6, 7) for i in range(5)]
        got = self.carve_one('CREATE TABLE zzz ' + cols, rows,
                             [('/data/data/com.example.a/databases/a.db', 'CREATE TABLE message ' + cols)])
        self.assertEqual({('/data/data/com.example.z/databases/z.db', 'zzz')}, {(r['database'], r['table']) for r in got})
        self.assertEqual(5, len(got))

    def test_row_with_part_of_it_missing_says_so(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'a.db')
            con = sqlite3.connect(f)
            con.execute('PRAGMA page_size=4096')
            con.execute('CREATE TABLE t (_id INTEGER PRIMARY KEY, body TEXT, seen INTEGER)')
            con.executemany('INSERT INTO t VALUES (?, ?, 5)', [(1, 'x' * 12000), (2, 'short')])
            con.commit()
            con.close()
            data = Path(f).read_bytes()
        path = '/data/data/com.example/databases/a.db'
        m, cache = dump({path: data}, {(path, len(data) // P - 1)})
        labelled, _summary = page_cache.read_databases(m, cache, log=quiet)
        rows = [dict(offset=x[0]['offset'], source=x[0]['source'], rowid=x[0]['rowid'], seen=x[0]['values'][2]) for x in labelled]
        page_cache.mark_cut([rows], labelled)
        self.assertEqual([(1, None, True), (2, 5, False)],
                         [(r['rowid'], r['seen'], r['source'].endswith(page_cache.CUT)) for r in rows])

    def test_zero_filled_value_is_read_whole(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'a.db')
            con = sqlite3.connect(f)
            con.execute('PRAGMA page_size=4096')
            con.execute('CREATE TABLE t (_id INTEGER PRIMARY KEY, body BLOB)')
            con.execute('INSERT INTO t VALUES (1, ?)', (bytes(12000),))
            con.commit()
            con.close()
            data = Path(f).read_bytes()
        have = {i: i * P for i in range(len(data) // P)}
        row = lambda m: next(iter(sqlite_pages.table_rows(sqlite_pages.Pages(data, main_map=m), 2)[0]))  # pylint: disable=unnecessary-lambda-assignment
        self.assertEqual((12000, True), (len(row(have)[1][1].raw), row(have)[2]))
        del have[max(have)]
        self.assertFalse(row(have)[2])

    def test_table_definition_longer_than_a_page_is_left_out(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'a.db')
            con = sqlite3.connect(f)
            con.execute('PRAGMA page_size=4096')
            con.execute('CREATE TABLE a (b TEXT)')
            con.execute('CREATE TABLE wide (%s)' % ', '.join('column_number_%d TEXT' % i for i in range(400)))
            con.commit()
            con.close()
            rows = record_carve.schema_rows(Path(f).read_bytes())
        self.assertNotIn(None, rows)
        self.assertIn('a', [r[1] for r in rows if r])

    def test_header_across_two_slices_is_found_once(self):
        record = bytes([6, 1, 1, 1, 33, 33, 5, 6, 7]) + b'some wordsother text'
        for at in range(P - 12, P + 4):
            m = (b'\xff' * at + record).ljust(2 * P, b'\xff')
            tables = [(5, rb'\x06\x01\x01\x01!!', [('t', '.*')])]
            whole = record_carve._group_scan(m, 0, 2 * P, tables)  # pylint: disable=protected-access
            halves = [h for s in (0, P) for h in record_carve._group_scan(m, s, s + P, tables)]  # pylint: disable=protected-access
            self.assertEqual(whole, halves)
            self.assertEqual([at], [h[1] for h in whole])

    def test_records_that_differ_only_in_a_blob_stay_apart(self):
        rows = [(i + 1, 'the same title', bytes([0, i]) * 20, 500, 900, 5, 6, 7) for i in range(5)]
        got = self.carve_one('CREATE TABLE note (_id INTEGER PRIMARY KEY, title TEXT, body BLOB, a INTEGER, b INTEGER, c INTEGER, d INTEGER, e INTEGER)', rows)
        self.assertEqual(5, len(got))

    def test_page_of_another_database_does_not_fill_an_artifact(self):
        cols = ['_id', 'name', 'type']
        alias = [True, False, False]

        def parsed(source, kind='com.example'):
            row = dict(offset=P, rowid=1, ncols=3, values=[None, 'someone', kind], source=source)
            return artifact_parsers.parse([(row, 'accounts', cols, [], alias, [('accounts', cols, alias)])])
        self.assertIn('android_accounts', parsed('carved SQLite page of /data/system_ce/0/accounts_ce.db-wal'))
        self.assertIn('android_accounts', parsed('rebuilt file /data/<inode 0x1>'))
        self.assertNotIn('android_accounts', parsed('carved SQLite page of /data/data/com.example.b/databases/prefs'))
        self.assertNotIn('android_accounts', parsed('carved SQLite page', kind='1.0'))

    def test_every_table_names_its_database(self):
        self.assertEqual([], [s['name'] for s in artifact_parsers.ARTIFACTS if not s.get('db')])


def proto(*fields):
    """A protobuf message from (number, int | str | bytes) pairs."""
    def varint(v):
        out = b''
        while v > 0x7f:
            out, v = out + bytes([v & 0x7f | 0x80]), v >> 7
        return out + bytes([v])
    out = b''
    for n, v in fields:
        if isinstance(v, int):
            out += varint(n << 3) + varint(v)
        else:
            v = v.encode() if isinstance(v, str) else v
            out += varint(n << 3 | 2) + varint(len(v)) + v
    return out


class VaultImports(unittest.TestCase):
    def test_media_row_is_of_the_same_user_and_volume(self):
        prov = '/data/%s/com.google.android.providers.media.module/databases/%s'
        media = [(5, '/storage/emulated/0/a.jpg', 'image/jpeg', 1, 0, 0, 'rebuilt file ' + prov % ('data', 'external.db')),
                 (6, '/storage/emulated/150/b.jpg', 'image/jpeg', 1, 0, 0, 'rebuilt file ' + prov % ('user/150', 'external.db')),
                 (7, '/system/media/c.ogg', 'audio/ogg', 1, 0, 0, 'rebuilt file ' + prov % ('data', 'internal.db')),
                 (8, '/storage/emulated/0/d.jpg', 'image/jpeg', 1, 0, 0, 'carved SQLite page')]
        links = ','.join('content://media/%s/images/media/%d' % x for x in (('external', 5), ('external', 6), ('external', 7), ('external', 8)))
        prefs = [('0x1000', 'com.enchantedcloud.photovault', 'lastSuccessfullyImportedFileList', links,
                  '/data/data/com.enchantedcloud.photovault/shared_prefs/APP_PREFERENCES.xml')]
        store = mock.Mock()
        store.rows.side_effect = lambda table, *_a: media if table == 'media_files' else prefs
        ctx = mock.Mock()
        ctx.get_files_found.return_value = ['/x/ram.bin']
        func = androidMemory.androidMemoryPhotoVaultImports.__wrapped__.__wrapped__
        with mock.patch.object(android_memory, 'get', lambda *_a: store), mock.patch.object(android_memory, 'looks_like_ram', lambda _f: True):
            headers, rows, _src = func(ctx)
        path = headers.index('Original Path')
        self.assertEqual(['/storage/emulated/0/a.jpg', '', '', ''], [r[path] for r in rows])


class RebuiltFiles(unittest.TestCase):
    def test_saved_copy_goes_only_to_the_file_it_was_made_from(self):
        path = '/data/data/com.example.app/files/a.txt'
        cache = {path: (10, {0: 0x5000})}
        store = mock.Mock(m=b'')
        store.rows.return_value = [('0x100', path, 10, 1, 1, 0, 1, 'open file', '0x5000'),
                                   ('0x200', path, 12, 1, 1, 0, 1, 'open file', '0x9000')]
        func = androidMemory.androidMemoryRebuiltFiles.__wrapped__
        with mock.patch.object(androidMemory, '_rebuilt', lambda _c: (store, cache, 'src')), \
                mock.patch.object(androidMemory, '_rebuilt_folder', lambda _c: '/x'), \
                mock.patch.object(page_cache, 'save_files', lambda *_a: {path: ('files/a.txt', 'ab' * 32)}):
            _headers, rows, _src = func(None)
        self.assertEqual([('files/a.txt', 'ab' * 32), ('', '')], [tuple(r[-2:]) for r in rows])


class BrowserHistory(unittest.TestCase):
    def test_in_history_needs_the_same_site(self):
        history = [('https://www.google.com/search?q=pizza+near+me', '/data/data/com.android.chrome/app_chrome/Default/History')]
        rows = [dict(package='com.android.chrome', user=0, engine=e, query='pizza near me') for e in
                ('www.google.com', 'm.google.com', 'www.youtube.com')]
        browser_memory.mark_history(rows, history)
        self.assertEqual(['yes', 'yes', 'not in the rows read'], [r['in_history'] for r in rows])


class Joins(unittest.TestCase):
    """Rows of one table completed from another of the same database."""

    @staticmethod
    def parsed(*rows):
        """rows: (database path, table, columns, rowid, values)."""
        labelled = []
        for n, (db, table, cols, rowid, values) in enumerate(rows):
            alias = [False] * len(cols)
            row = dict(offset=P * (n + 1), rowid=rowid, ncols=len(cols), values=values, source='rebuilt file ' + db)
            labelled.append((row, table, cols, [], alias, [(table, cols, alias)]))
        out = artifact_parsers.parse(labelled)
        artifact_parsers.resolve(out)
        return out

    def rows(self, *rows):
        """rows: (table, source, rowid, {column: value})."""
        labelled = []
        for n, (table, source, rowid, v) in enumerate(rows):
            alias = [False] * len(v)
            labelled.append((dict(offset=P * (n + 1), rowid=rowid, ncols=len(v), values=list(v.values()), source=source),
                             table, list(v), [], alias, [(table, list(v), alias)]))
        return artifact_parsers.resolve(artifact_parsers.parse(labelled))

    def test_remote_photo_gets_its_media_key_from_either_column(self):
        db = 'rebuilt file /data/data/com.google.android.apps.photos/databases/gphotos0.db'
        for col in ('remote_media_key', 'media_key'):
            out = self.rows(('remote_media', db, 1, {'dedup_key': 'd', 'remote_url': 'u', col: 'k', 'utc_timestamp': 1600000000000}))
            self.assertEqual(['k'], [r['media_key'] for r in out['google_photos_remote']])

    def test_a_visit_in_the_log_gets_its_link_from_the_same_database_only(self):
        when = 13344473600000000
        url = lambda src, u: ('urls', src, 7, dict(url=u, last_visit_time=when, title='t'))
        a, b = ('/data/data/com.android.chrome/app_chrome/%s/History' % x for x in ('Default', 'Profile 1'))
        seen = ('visits', 'carved WAL frame of %s-wal' % a, 1, dict(url=7, visit_time=when))
        for found, want in (([url('rebuilt file ' + a, 'https://a/')], 'https://a/'), ([url('rebuilt file ' + b, 'https://b/')], None),
                            ([url('rebuilt file ' + a, 'https://a/'), url('carved WAL frame of %s-wal' % a, 'https://old/')], 'https://a/'),
                            ([url('carved WAL frame of %s-wal' % a, 'https://%s/' % x) for x in 'xy'], None)):
            self.assertEqual([want], [v['url'] for v in self.rows(*found, seen)['browser_visits']])

    def test_sms_text_is_of_the_same_user(self):
        t = 1700000000000
        sms = [('sms', 'rebuilt file /data/user_de/%d/com.android.providers.telephony/databases/mmssms.db' % u, 5,
                dict(address='1', date=t, body='user %d' % u)) for u in (0, 10)]
        row = dict(conversation_id=1, message_type=1, message_box_type=1, created_timestamp=t, message_uri='content://sms/5')
        row.update({src: 'content://sms/5' for s in artifact_parsers.ARTIFACTS if s['name'] == 'samsung_messages'
                    for out, src, _c in s['fields'] if out == 'stored_as'})
        for where, want in (('/data/user/10', 'user 10'), ('/data/data', 'user 0'), (None, None)):
            src = 'rebuilt file %s/com.samsung.android.messaging/databases/message_content.db' % where if where else 'carved SQLite page'
            self.assertEqual([want], [m['text'] for m in self.rows(*sms, ('messages', src, 1, row))['samsung_messages']])

    def test_sms_of_one_user_is_not_given_to_a_message_whose_user_is_not_known(self):
        t = 1700000000000
        sms = ('sms', 'rebuilt file /data/user_de/10/com.android.providers.telephony/databases/mmssms.db', 5,
               dict(address='1', date=t, body='user 10'))
        row = dict(conversation_id=1, message_type=1, message_box_type=1, created_timestamp=t, message_uri='content://sms/5')
        row.update({src: 'content://sms/5' for s in artifact_parsers.ARTIFACTS if s['name'] == 'samsung_messages'
                    for out, src, _c in s['fields'] if out == 'stored_as'})
        self.assertEqual([None], [m['text'] for m in self.rows(sms, ('messages', 'carved SQLite page', 1, row))['samsung_messages']])

    def test_link_preview_on_a_loose_page_is_not_joined_by_row_id(self):
        msg = dict(chat_row_id=1, from_me=0, timestamp=1700000000000, text_data='hi')
        prev = dict(message_row_id=3, url='https://example.org/', page_title='p')
        for src, want in (('rebuilt file /data/data/com.whatsapp/databases/msgstore.db', 'hi'), ('carved SQLite page', None)):
            out = self.rows(('message', src, 3, msg), ('message_text', src, 1, prev))
            self.assertEqual([want], [x['message'] for x in out['whatsapp_link_previews']])

    def test_rows_of_loose_pages_are_not_joined_by_row_id(self):
        acc = dict(name='someone', type='com.example', last_password_entry_time_millis_epoch=0)
        tok = dict(accounts_id=1, type='com.example.app:sha1:scope', authtoken='t')
        known = 'rebuilt file /data/system_ce/0/accounts_ce.db'
        for a_src, t_src, want in ((known, known, 'someone'), ('carved SQLite page', 'carved SQLite page', None),
                                   (known, 'carved SQLite page', None), ('carved SQLite page', known, None)):
            out = self.rows(('accounts', a_src, 1, acc), ('authtokens', t_src, 1, tok))
            self.assertEqual([want], [t['account'] for t in out['account_authtokens']])

    def test_message_parts_join_only_in_the_same_known_database_and_conversation(self):
        db = 'rebuilt file /data/data/com.samsung.android.messaging/databases/message_content.db'
        msg = dict(conversation_id=1, message_type=1, message_box_type=1, created_timestamp=1700000000000)
        part = lambda conv: dict(conversation_id=conv, message_id=3, content_type='text/plain', webpreview_url=None, text='hi')
        for m_src, p_src, conv, want in ((db, db, 1, ['hi']), ('carved SQLite page', 'carved SQLite page', 1, [None, 'hi']),
                                         (db, db, 2, [None, 'hi'])):
            out = self.rows(('messages', m_src, 3, msg), ('parts', p_src, 1, part(conv)))
            self.assertEqual(want, sorted((m['text'] for m in out['samsung_messages']), key=str))

    def test_a_row_whose_file_is_not_known_does_not_merge_two_users_rows(self):
        acc = dict(name='someone', type='com.example', last_password_entry_time_millis_epoch=0)
        out = self.rows(('accounts', 'carved SQLite page', 1, acc),
                        *(('accounts', 'rebuilt file /data/system_ce/%d/accounts_ce.db' % u, 1, acc) for u in (0, 10)))
        self.assertEqual([2, 1], [r['copies'] for r in out['android_accounts']])

    def test_two_versions_of_a_part_are_not_joined_into_one_message(self):
        db = '/data/data/com.samsung.android.messaging/databases/message_content.db'
        msg = dict(conversation_id=1, message_type=1, message_box_type=1, created_timestamp=1700000000000)
        part = lambda text: dict(conversation_id=1, message_id=3, content_type='text/plain', webpreview_url=None, text=text)
        wal = 'carved WAL frame of %s-wal' % db
        out = self.rows(('messages', 'rebuilt file ' + db, 3, msg), ('messages', wal, 3, dict(msg, message_box_type=2)),
                        ('parts', wal, 1, part('old')), ('parts', 'rebuilt file ' + db, 1, part('new')))
        self.assertEqual(['new', 'new', 'old'], sorted(m['text'] for m in out['samsung_messages']))
        self.assertEqual(['another version of part 1 of message 3'],
                         [m['stored_as'] for m in out['samsung_messages'] if m['text'] == 'old'])

    def test_a_contact_gets_one_version_of_each_number(self):
        db = '/data/data/com.google.android.gms/databases/icing_contacts.db'
        c = dict(contact_id=4, lookup_key='k', display_name='n', phone_numbers=None, score=1)
        ph = lambda n: dict(contact_id=4, data_id=1, label='mobile', type=2, score=1, phone=n)
        out = self.rows(('contacts', 'rebuilt file ' + db, 1, c), ('phones', 'carved WAL frame (page replaced later in the log) of ' + db, 7, ph('333')),
                        ('phones', 'rebuilt file ' + db, 7, ph('222')))
        self.assertEqual('222 (mobile)', out['google_contact_index'][0]['phone_numbers'])

    def test_one_version_per_row_keeps_rows_of_two_tables_and_a_reused_row_id(self):
        db = 'rebuilt file /data/data/com.google.android.gms/databases/icing_contacts.db'
        c = lambda cid: ('contacts', db, cid, dict(contact_id=cid, lookup_key='k', display_name='n', phone_numbers=None, score=1))
        out = self.rows(c(4), c(5), ('phones', db, 1, dict(contact_id=4, data_id=1, label=None, type=2, score=1, phone='222')),
                        ('emails', db, 1, dict(contact_id=4, data_id=2, label=None, type=1, score=1, email='a@b.c')),
                        ('phones', 'carved WAL frame (page replaced later in the log) of ' + db[13:], 1,
                         dict(contact_id=5, data_id=1, label=None, type=2, score=1, phone='333')))
        got = {x['contact_id']: (x['phone_numbers'], x['emails']) for x in out['google_contact_index']}
        self.assertEqual({4: ('222', 'a@b.c'), 5: ('333', None)}, got)

    def test_message_on_a_loose_page_gets_no_chat_from_a_known_database(self):
        db = 'rebuilt file /data/data/com.whatsapp/databases/msgstore.db'
        chat = dict(jid_row_id=2, subject='s', created_timestamp=1700000000000)
        jid = dict(user='1', server='s.whatsapp.net', raw_string='1@s.whatsapp.net')
        msg = dict(chat_row_id=1, from_me=0, timestamp=1700000000000, text_data='hi')
        for src, want in ((db, 's'), ('carved SQLite page', None)):
            out = self.rows(('chat', db, 1, chat), ('jid', db, 2, jid), ('message', src, 9, msg))
            self.assertEqual([want], [m['chat_subject'] for m in out['whatsapp_messages']])

    def test_record_whose_file_is_not_known_is_not_joined_as_its_layout_database(self):
        db = 'rebuilt file /data/data/com.whatsapp/databases/msgstore.db'
        chat = dict(jid_row_id=2, subject='s', created_timestamp=1700000000000)
        jid = dict(user='1', server='s.whatsapp.net', raw_string='1@s.whatsapp.net')
        msg = dict(chat_row_id=1, from_me=0, timestamp=1700000000000, text_data='hi')
        layout = 'record carved from RAM (%s, table layout of /data/data/com.whatsapp/databases/msgstore.db)'
        for where, want in (('in a page of its file', 's'), ('its file is not known', None)):
            out = self.rows(('chat', db, 1, chat), ('jid', db, 2, jid), ('message', layout % where, 9, msg))
            self.assertEqual([want], [m['chat_subject'] for m in out['whatsapp_messages']])

    def test_contact_keeps_the_numbers_its_details_lack(self):
        db = 'rebuilt file /data/data/com.google.android.gms/databases/icing_contacts.db'
        c = dict(contact_id=4, lookup_key='k', display_name='n', phone_numbers='111', score=1)
        out = self.rows(('contacts', db, 1, c), ('phones', db, 1, dict(contact_id=4, data_id=1, label='mobile', type=2, score=1, phone='222')))
        got = out['google_contact_index'][0]['phone_numbers']
        self.assertIn('222 (mobile)', got)
        self.assertIn(artifact_parsers.icing_list('111'), got)

    def test_telegram_chat_is_of_the_same_account(self):
        db = 'rebuilt file /data/data/org.telegram.messenger/files/%sfile_to_path.db'
        doc = ('paths', db % '', 1, dict(document_id=1, dc_id=2, type=3, path='/storage/emulated/0/x.jpg'))
        chat = dict(path='/storage/emulated/0/x.jpg', dialog_id=9, message_id=4, message_type=0)
        for folder, want in (('', [(1, 9)]), ('account1/', [(1, None), (None, 9)])):
            out = self.rows(doc, ('paths_by_dialog_id', db % folder, 1, chat))['telegram_file_paths']
            self.assertEqual(want, [(r['document_id'], r['dialog_id']) for r in out])

    def test_message_without_a_sender_and_times_less_than_a_second_apart_are_kept(self):
        row = dict(conversation_id=1, sender_id=None, sent_timestamp=0, received_timestamp=1700000000100, message_protocol=0, self_id=1)
        src = 'carved SQLite page of /data/data/com.google.android.apps.messaging/databases/bugle_db'
        out = self.rows(*[('messages', src, None, dict(row, received_timestamp=1700000000100 + n)) for n in (0, 0, 5)])
        self.assertEqual([2, 1], [r['copies'] for r in out['google_messages']])
        self.assertEqual(['2023-11-14 22:13:20.100', '2023-11-14 22:13:20.105'], [r['time_utc'] for r in out['google_messages']])
        self.assertEqual(('2023-11-14 22:13:20.123', '2023-11-14 22:13:20'),
                         (artifact_parsers.webkit(13344473600123000), artifact_parsers.sec(1700000000)))

    def test_profile_name_is_kept_when_another_user_has_the_same_id(self):
        rid = artifact_parsers.PROFILE_MIN_ID
        db = 'rebuilt file /data/%s/com.samsung.android.providers.contacts/databases/profile_sa.db'
        blank = dict.fromkeys(('offset', 'copies', 'other_offsets', 'data2', 'data3'))
        row = lambda where, **more: dict(blank, source=db % where, **more)
        parsed = {'contacts': [row(w, rowid=rid, display_name=n) for w, n in (('data', 'a'), ('user/10', 'b'))],
                  'contact_data': [row('data', raw_contact_id=rid, mimetype_id=5, data1='1')]}
        artifact_parsers.resolve(parsed)
        self.assertEqual([('a', '1'), ('b', 'b')], [(r['name'], r['value']) for r in parsed['device_owner_profile']])

    def test_vault_is_the_albums(self):
        src = 'rebuilt file /data/data/com.enchantedcloud.photovault/databases/ppv.db'
        for uid, own, want in (('x', None, 'decoy vault'), ('x', 'albums', 'decoy vault'), ('y', 'albums', 'main vault'), ('y', None, None)):
            parsed = {'vault_albums': [dict(source=src, uid='x', name='n', bucket_id='albums_decoy')],
                      'vault_media': [dict(source=src, album_id=uid, bucket_id=own)]}
            artifact_parsers.resolve(parsed)
            self.assertEqual(want, parsed['vault_media'][0]['vault_kind'])

    def test_note_text_in_a_blob_is_read(self):
        note = dict(UUID='u', title='t', filePath='/data/data/com.samsung.android.app.notes/x', createdAt=1700000000000)
        src = 'rebuilt file /data/data/com.samsung.android.app.notes/databases/sdoc.db'
        for raw in ('some text'.encode(), 'some text'.encode('utf-16-le')):
            out = self.rows(('sdoc', src, 1, dict(note, strippedContent=sqlite_carve.Blob(raw, True))))
            self.assertEqual(['some text'], [r['text'] for r in out['samsung_notes_db']])

    def test_a_key_written_apart_from_the_columns_is_the_rowid(self):
        for sql, want in (('`id` INTEGER NOT NULL, `n` TEXT, PRIMARY KEY(`id`)', True), ('id INT, n TEXT, PRIMARY KEY(id)', False),
                          ('id INTEGER, n TEXT, PRIMARY KEY(id, n)', False), ('id INTEGER, n TEXT, CONSTRAINT k PRIMARY KEY ("ID" DESC)', True)):
            sql = 'CREATE TABLE t (%s)' % sql
            con = sqlite3.connect(':memory:')                  # what SQLite itself does
            con.execute(sql)
            con.execute("INSERT INTO t VALUES (7, 'a')")
            self.assertEqual(want, con.execute('SELECT rowid FROM t').fetchone()[0] == 7)
            con.close()
            self.assertEqual([want, False], [c[2] for c in schema_match.parse_create(sql)[1]])  # pylint: disable=unsubscriptable-object
            self.assertEqual([want, False], [c[2] for c in record_carve.columns(sql)])

    def test_install_request_data_is_decoded(self):
        blob = sqlite_carve.Blob(proto((1, 1700000005000), (2, proto((2, 'com.example.app'), (6, 'me@example.com'),
                                                                     (7, 'Example App'), (20, 1700000000000)))), True)
        cols = ['pk', 'data', 'state', 'reason']
        db = '/data/data/com.android.vending/databases/install_queue.db'
        whole, cut = self.parsed((db, 'install_requests', cols, 1, ['com.example.app', blob, 2, 'single_install']),
                                 (db, 'install_requests', cols, 2, ['com.example.b', '<blob 9 bytes>', 2, 'auto_update'])
                                 )['play_store_install_requests']
        self.assertEqual(('Example App', 'me@example.com'), (whole['title'], whole['account']))
        self.assertTrue(whole['time_1_utc'].startswith('2023-11-14 22:13:25'))
        self.assertTrue(whole['time_2_utc'].startswith('2023-11-14 22:13:20'))
        self.assertEqual([None] * 4, [cut[c] for c in ('title', 'account', 'time_1_utc', 'time_2_utc')])

    def test_event_names_its_own_databases_calendar(self):
        dbs = ['/data/user/%d/com.android.providers.calendar/databases/calendar.db' % n for n in (0, 10)]
        ev = ['title', 'dtstart', 'calendar_id']
        cal = ['name', 'account_name', 'account_type', 'ownerAccount', 'calendar_displayName']
        rows = [(d, 'Calendars', cal, 1, [n, n + '@example.com', 'LOCAL', n, n]) for d, n in zip(dbs, ('one', 'two'))]
        rows += [(d, 'Events', ev, 5, ['lunch', 1700000000000, c]) for d, c in ((dbs[0], 1), (dbs[1], 1), (dbs[1], 9))]
        self.assertEqual([('one', 'one@example.com'), ('two', 'two@example.com'), (None, None)],
                         [(e['calendar'], e['calendar_account']) for e in self.parsed(*rows)['calendar_events']])

    def test_one_file_under_two_names_is_one_database(self):
        cols = ['title', 'dtstart', 'calendar_id']
        rows = [(d + '/com.android.providers.calendar/databases/calendar.db', 'Events', cols, 5, ['lunch', 1700000000000, 1])
                for d in ('/data/data', '/data/user/0', '/data/user/10')]
        self.assertEqual([2, 1], [e['copies'] for e in self.parsed(*rows)['calendar_events']])

    def test_whatsapp_edit_time_is_on_its_message(self):
        db = '/data/data/com.whatsapp/databases/msgstore.db'
        msg = ['chat_row_id', 'from_me', 'timestamp', 'text_data', 'status']
        edit = ['message_row_id', 'original_key_id', 'edited_timestamp', 'sender_timestamp']
        rows = self.parsed((db, 'message', msg, 7, [1, 0, 1700000000000, 'hello', 0]),
                           (db, 'message', msg, 8, [1, 0, 1700000001000, 'other', 0]),
                           (db, 'message_edit_info', edit, 7, [7, 'A' * 20, 1700000060000, 1700000000000]),
                           (db, 'message_edit_info', edit, 9, [9, 'B' * 20, 1700000120000, 1700000000000]),
                           )['whatsapp_messages']
        got = {r['rowid']: (r['text'], (r['edited_utc'] or '')[:19]) for r in rows}
        self.assertEqual({7: ('hello', '2023-11-14 22:14:20'), 8: ('other', ''), 9: (None, '2023-11-14 22:15:20')}, got)

    def test_routines_log_gives_one_row_per_restart(self):
        db = '/data/data/com.samsung.android.app.routines/databases/routine.db'
        cols = ['name', 'timestamp']
        boot, t = 'x [ACTION_BOOT_COMPLETED] y', 1700000000000
        out = self.parsed(*[(db, 'routine_history', cols, i, [text, when]) for i, (text, when) in enumerate(
            [(boot, t), ('other entry', t + 10), (boot, t + 900), (boot, t + 86400000)])])
        self.assertEqual([2, 1], [r['hits'] for r in out['boot_history']])
        self.assertEqual('0x3000', out['boot_history'][0]['other_offsets'])


class InstagramPending(unittest.TestCase):
    PATH = '/data/data/com.instagram.android/files/123_pending_media.json'

    def test_entries_and_missing_page(self):
        entry = {'mediaType': 'PHOTO', 'lastUserInteractionTime': 1700000000000, 'time_created': 1699999999000,
                 'originalImageMediaPath': '/storage/emulated/0/DCIM/a.jpg', 'latitude': 0.0, 'longitude': 0.0,
                 'serverStatus': 'UPLOADED', 'is_draft': False, 'other': 'x' * P}
        data = json.dumps([entry, dict(entry, is_draft=True, latitude=1.5, longitude=-2.5)]).encode()
        rows = instagram_pending.uploads(*dump({self.PATH: data}), log=quiet)
        self.assertEqual([('no', None, None), ('yes', 1.5, -2.5)],
                         [(r['draft'], r['latitude'], r['longitude']) for r in rows])
        self.assertEqual(('2023-11-14 22:13:20.000', '123'), (rows[0]['last_interaction_utc'], rows[0]['account_id']))
        said = []
        self.assertEqual([], instagram_pending.uploads(*dump({self.PATH: data}, {(self.PATH, 1)}), log=said.append))
        self.assertIn('not read', said[0])


class RemovableStorage(unittest.TestCase):
    def test_only_cards_and_drives(self):
        for path in ('/storage/1A2B-3C4D', '/mnt/media_rw/1A2B-3C4D', '/mnt/runtime/write/1A2B-3C4D', '/mnt/expand/uuid'):
            self.assertTrue(kernel_mm.REMOVABLE.match(path), path)
        for path in ('/storage/emulated', '/storage/emulated/0', '/storage/self/primary', '/mnt/runtime/default/emulated',
                     '/data', '/mnt/vendor/efs'):
            self.assertFalse(kernel_mm.REMOVABLE.match(path), path)


class Artifacts(unittest.TestCase):
    def test_every_artifact_has_a_stage_and_a_function(self):
        names = set(androidMemory.__artifacts_v2__)
        self.assertEqual(names, set(androidMemory._STAGE))  # pylint: disable=protected-access
        self.assertEqual(names, {n for n in dir(androidMemory) if n.startswith('androidMemory')})

    def test_coordinates_that_mean_no_location_are_blank(self):
        lat = artifact_parsers.coord(90)
        self.assertEqual([None, None, None, None, 45.5], [lat(v) for v in (0, -1, -312, None, 45.5)])


class Clipboard(unittest.TestCase):
    def test_missing_page_is_marked(self):
        path = '/data/semclipboard/1/clip'
        m, cache = dump({path: b'x' * (3 * P)}, {(path, 1)})
        item = {'@class': 'com.samsung.android.content.clipboard.data.SemTextClipData',
                'mText': 'a' * 10 + '\0' * P + 'b' * 10, 'mTimestamp': 1600000000000}
        with mock.patch.object(clipboard.java_serial, 'loads', return_value=[item]):
            row = clipboard.items(m, cache, quiet)[0]
        self.assertTrue(row['content'].startswith('a' * 10 + ' (cut'))
        self.assertNotIn('\0', row['content'] + row['other_fields'])

    def test_an_empty_whole_history_list_says_no_and_a_part_of_one_says_unknown(self):
        old = '/data/clipboard'
        item = {'@class': 'SemTextClipData', 'mText': 'a', 'mTimestamp': 1600000000000}
        for missing, want in ((set(), 'no'), ({(old + '/clips.info', 1)}, 'unknown (history list not in RAM)')):
            m, cache = dump({old + '/clips.info': b'L' * (2 * P), old + '/1/clip': b'C'}, missing)
            loads = lambda b: [] if b[:1] == b'L' else [item]
            with mock.patch.object(clipboard.java_serial, 'loads', loads):
                self.assertEqual([want], [r['in_history'] for r in clipboard.items(m, cache, quiet)])

    def test_not_in_history_needs_the_list_of_the_same_folder(self):
        old, new = '/data/clipboard', '/data/semclipboard'
        files = {old + '/clips.info': b'L', old + '/1/clip': b'C', old + '/2/clip': b'C', new + '/3/clip': b'C'}
        m, cache = dump(files)
        item = {'@class': 'SemTextClipData', 'mText': 'a', 'mTimestamp': 1600000000000}
        loads = lambda b: [{'mDir': {'path': old + '/1'}}] if b[:1] == b'L' else [item]
        with mock.patch.object(clipboard.java_serial, 'loads', loads):
            rows = {r['clip_file']: r['in_history'] for r in clipboard.items(m, cache, quiet)}
        self.assertEqual({old + '/1/clip': 'yes', old + '/2/clip': 'no', new + '/3/clip': 'unknown (history list not in RAM)'}, rows)


    def test_a_byte_array_referred_to_again_is_the_same_bytes(self):
        arr = bytes([java_serial.TC_ARRAY, java_serial.TC_CLASSDESC]) + struct.pack('>H', 2) + b'[B' + b'\0' * 8 + \
            bytes([java_serial.SC_SERIALIZABLE]) + b'\0\0' + bytes([java_serial.TC_ENDBLOCKDATA, java_serial.TC_NULL]) + \
            struct.pack('>i', 2) + b'hi'
        ref = bytes([java_serial.TC_REFERENCE]) + struct.pack('>I', java_serial.BASE + 1)       # handle 0 is the class
        self.assertEqual([b'hi', b'hi'], java_serial.loads(java_serial.MAGIC + arr + ref))

    def test_negative_length_is_refused(self):
        with self.assertRaises(java_serial.Error):
            java_serial.loads(java_serial.MAGIC + bytes([java_serial.TC_LONGSTRING]) + struct.pack('>q', -9))

    def test_abx_string_index_is_unsigned(self):
        names = ['n%d' % i for i in range(32769)]
        new = lambda n: struct.pack('>H', 0xFFFF) + struct.pack('>H', len(n)) + n.encode()
        b = bytearray(b'ABX\x00\x10\x32') + new(names[0])                 # the root, then one child per new string
        for i, n in enumerate(names[1:], 1):
            b += b'\x32' + new(n) + b'\x33' + struct.pack('>H', i)
        b += b'\x32' + struct.pack('>H', 32768) + b'\x33' + struct.pack('>H', 32768) + b'\x33' + struct.pack('>H', 0)
        root, _open = prefs_xml._abx(bytes(b))               # pylint: disable=protected-access
        self.assertEqual('n32768', list(root.iter())[-1].tag)

    def test_damaged_stream_is_refused(self):
        def stream(parent):
            return (java_serial.MAGIC + bytes([java_serial.TC_OBJECT, java_serial.TC_CLASSDESC]) + struct.pack('>H', 1) + b'A'
                    + b'\0' * 8 + bytes([java_serial.SC_SERIALIZABLE]) + b'\0\0' + bytes([java_serial.TC_ENDBLOCKDATA]) + parent)
        self.assertEqual([{'@class': 'A'}], java_serial.loads(stream(bytes([java_serial.TC_NULL]))))
        itself = bytes([java_serial.TC_REFERENCE]) + struct.pack('>I', java_serial.BASE)
        with self.assertRaises(java_serial.Error):
            java_serial.loads(stream(itself))
        with self.assertRaises(java_serial.Error):
            java_serial.loads(java_serial.MAGIC + bytes([java_serial.TC_ARRAY, java_serial.TC_STRING]) + b'\0\1A')


class Log(unittest.TestCase):
    def test_entry_cut_off_by_the_end_of_the_dump_is_not_read(self):
        def entry(n):
            return logd_records.SER.pack(1000, 5, 5, n, 1700000000, 0, 8) + b'\x04tag\0abc'
        whole = b''.join(entry(n) for n in (1, 2, 3, 4))
        self.assertEqual(4, len(list(logd_records.find_serialized(b'\0' * 32 + whole))))
        self.assertEqual(3, len(list(logd_records.find_serialized(b'\0' * 32 + whole[:-2]))))

    def test_pid_is_compared_only_with_what_was_read(self):
        # pylint: disable=protected-access
        self.assertEqual('not running at acquisition', stages._pid_check(None, 10))

    def test_boot_time_comes_from_the_log_when_no_event_is_of_a_running_process(self):
        # pylint: disable=protected-access
        con = sqlite3.connect(':memory:')
        running = {7: dict(real_start_since_boot_s=5.0, uid=10003)}
        gone, here = [(0, '2024-01-01 00:00:09.000', 'am_proc_start', pid, 10003, 'a') for pid in (9, 7)]
        self.assertEqual([], stages._boot_anchors(con, [gone], running)[0])
        con.execute('CREATE TABLE logd (offset, time_utc, tag, message)')
        con.execute("INSERT INTO logd VALUES (1, '2024-01-01 00:00:08.000', 'ActivityManager', 'Start proc 7:a/u0a3 for x')")
        self.assertEqual(([1704067203.0], 'logd "Start proc" lines'), stages._boot_anchors(con, [gone], running))
        self.assertEqual(([1704067204.0], 'am_proc_start events'), stages._boot_anchors(con, [gone, here], running))
        con.close()

    def test_process_of_an_entry_is_checked(self):
        # pylint: disable=protected-access
        self.assertEqual('running, uid not read', stages._pid_check({'uid': None}, 10))
        self.assertEqual('running, same uid', stages._pid_check({'uid': 10}, 10))
        self.assertEqual('running, different uid (PID reused)', stages._pid_check({'uid': 11}, 10))


class Swap(unittest.TestCase):
    """A process with four pages at 0x1000: two in RAM, one swapped out, one in RAM."""
    # pylint: disable=protected-access
    VA = 0x1000

    def setUp(self):
        mem = bytearray(8 * P)                                 # pages 1-3: the three levels of tables, 4-6: data
        for table, entry in ((1, 2), (2, 3)):
            struct.pack_into('<Q', mem, table * P, entry * P | 3)
        for i, e in enumerate((4 * P | 3, 5 * P | 3, 7 << 8, 6 * P | 3)):
            struct.pack_into('<Q', mem, 3 * P + 8 * (1 + i), e)
        self.mem = mem
        k = mock.Mock(m=mem, base=0, **{'v2f.side_effect': lambda va: va if va < len(mem) else None,
                                        'q.return_value': P})
        self.mm = mm = object.__new__(kernel_mm.MM)
        mm.k, mm.m, mm.phys, mm.levels, mm.PGD, mm.MM, mm.tasks = k, mem, 0, 3, 0, 0, [0]

    def args(self, start, end):
        with mock.patch.object(self.mm, '_argblock', return_value=(0,) * 7 + (start, end, end, end), create=True):
            return self.mm.arguments(0)

    def test_pages_swapped_out_are_counted(self):
        self.assertEqual((1, 3, 1), self.mm.swapped_pages())
        self.assertEqual([False, False, True, False, False],
                         [kernel_mm.swapped_out(self.mem, P, self.VA + i * P, 3, self.mm._p2f) for i in range(5)])

    def test_command_line_that_runs_into_a_missing_page_says_so(self):
        self.mem[6 * P - 8:6 * P] = b'app --va'
        self.assertEqual(('app --va', True), self.args(self.VA + 2 * P - 8, self.VA + 2 * P))
        self.assertEqual(('app --va', False), self.args(self.VA + 2 * P - 8, self.VA + 2 * P + 4))
        self.assertEqual((None, False), self.args(self.VA + 2 * P, self.VA + 2 * P + 4))

    def test_log_message_says_it_was_swapped_out(self):
        us = logd_records.UserSpace(self.mm.k, P, 0, 3)
        e = dict(offset=0, sec=1, nsec=0, uid=0, pid=1, tid=1, log_id=0, dropped=0, length=20)
        self.assertEqual(['message swapped out, not read', 'message page not in dump'],
                         [logd_records.decode(us, dict(e, ptr=p))['status'] for p in (self.VA + 2 * P - 8, self.VA + 4 * P)])

    def test_search_that_runs_into_a_missing_page_says_so(self):
        url = b'https://www.google.com/search?q=some+words'
        self.mem[6 * P - len(url):6 * P] = url
        ends = [(len(b), cut) for b, _o, cut in browser_memory._runs(self.mm, P, [(self.VA, self.VA + 4 * P)])]
        self.assertEqual([(2 * P, True), (P, False)], ends)
        k = self.mm.k
        k.COMM, k.processes.return_value = 0, [dict(task_struct=0, pid=1, tgid=1, uid=10001, comm='c')]
        self.mm.ok, self.mm.VFILE, self.mm.VFLAGS = True, 8, None
        struct.pack_into('<QQ', self.mem, 0, self.VA, self.VA + 4 * P)
        k.q.side_effect = lambda _a, off: 0 if off == 8 else P
        for at, want in ((6 * P - len(url), True), (7 * P - 200, False)):
            self.mem[4 * P:7 * P] = bytes(3 * P)
            self.mem[at:at + len(url)] = url
            with mock.patch.object(self.mm, '_vmas_of', return_value=[0]), \
                    mock.patch.object(self.mm, 'cmdline', return_value='com.android.chrome'):
                rows = browser_memory.scan(k, self.mm, log=quiet)
            self.assertEqual([('some words', want)], [(r['query'], r['kind'].endswith(browser_memory.CUT)) for r in rows])

    def test_command_line_swapped_out_is_read_from_zram(self):
        page = bytearray(P)
        page[:12] = b'more --args\0'
        self.mm.swap = lambda pte: (bytes(page), 'read from zram') if pte == 7 << 8 else (None, 'other')
        self.mem[6 * P - 8:6 * P] = b'app --va'
        zr = []
        with mock.patch.object(self.mm, '_argblock', return_value=(0,) * 7 + (self.VA + 2 * P - 8, self.VA + 2 * P + 12,) * 1
                               + (self.VA + 2 * P + 12, self.VA + 2 * P + 12), create=True):
            self.assertEqual(('app --vamore --args', True), self.mm.arguments(0, zram=zr))
        self.assertEqual([True], zr)

    def test_log_message_swapped_out_is_read_from_zram(self):
        page = bytearray(P)
        page[:12] = b'\x04Tag\0hello\0\0'
        us = logd_records.UserSpace(self.mm.k, P, 0, 3)
        us.swap = lambda pte: (bytes(page), 'read from zram')
        e = dict(offset=0, sec=1, nsec=0, uid=0, pid=1, tid=1, log_id=0, dropped=0, length=12, ptr=self.VA + 2 * P)
        r = logd_records.decode(us, e)
        self.assertEqual(('Tag', 'hello', 'ok, message read from zram', None), (r['tag'], r['message'], r['status'], r['message_offset']))
        us.swap = lambda pte: (None, 'zram block did not decompress')
        self.assertEqual('message swapped out, not read', logd_records.decode(us, e)['status'])


class Zram(unittest.TestCase):
    # pylint: disable=protected-access
    RLE = bytes([17, 1, 21]) + b'abcd' + bytes([0x1c, 0xfc, 0xff, 255, 0x18, 0xfc, 0xff, 255, 0x11, 0, 0])

    def test_lzo_streams_of_both_versions_decode(self):
        self.assertEqual(b'abcd' + bytes(4092), zram.lzo1x_decompress(self.RLE))
        self.assertEqual(b'abcdabcd', zram.lzo1x_decompress(bytes([21]) + b'abcd' + bytes([0x6c, 0, 0x11, 0, 0])))
        for bad in (self.RLE[:-3], bytes([17, 2]) + self.RLE[2:]):
            with self.assertRaises(zram.DecompressError):
                zram.lzo1x_decompress(bad)

    def test_lzo_stream_with_bytes_after_its_end_is_refused(self):
        with self.assertRaises(zram.DecompressError):
            zram.lzo1x_decompress(self.RLE + b'x')

    def test_zstd_frame_is_bounded_by_its_block_headers(self):
        def frame(*blocks, tail=b''):
            out = b'\x28\xb5\x2f\xfd' + bytes([0x20, 0])       # one segment, a 1-byte content size left unset
            for n, (kind, size, body) in enumerate(blocks):
                out += ((size << 3) | (kind << 1) | (n == len(blocks) - 1)).to_bytes(3, 'little') + body
            return out + tail
        self.assertTrue(zram.zstd_bounded(frame((0, 4, b'abcd'), (1, 4092, b'\0'))))
        self.assertFalse(zram.zstd_bounded(frame((1, 5000, b'\0'))))                 # an RLE block of more than a page
        self.assertFalse(zram.zstd_bounded(frame((2, 1, b'x'), (2, 1, b'x'))))      # two compressed blocks
        self.assertFalse(zram.zstd_bounded(frame((0, 4, b'abcd'), tail=b'x')))      # bytes after the frame
        self.assertFalse(zram.zstd_bounded(b'not a zstd frame'))

    def test_zstd_decoders_refuse_a_cut_frame_and_bytes_after_it(self):
        page = b'\x28\xb5\x2f\xfd\x00\x10'                   # no content size, a 4 KiB window
        page += ((4 << 3) | (0 << 1)).to_bytes(3, 'little') + b'abcd' + ((4092 << 3) | (1 << 1) | 1).to_bytes(3, 'little') + b'\0'
        decoders = {'first decoder found': {}, 'zstd package only': {'compression': None, 'compression.zstd': None}}
        for decoder, hidden in decoders.items():
            with self.subTest(decoder), mock.patch.dict(sys.modules, hidden):
                try:
                    self.assertEqual(b'abcd' + bytes(4092), zram.decompress('zstd', page))
                except zram.DecompressError as ex:
                    if 'no zstd decoder' in str(ex):
                        self.skipTest(f'{decoder}: no decoder here')
                    raise
                for bad in (page[:-1], page + b'x'):
                    with self.assertRaises(zram.DecompressError):
                        zram.decompress('zstd', bad)

    def device(self, header):
        """A zram table at 0x1000 whose slot 7 holds a handle at 0x3000 for a block at 0x40 of the page at 0x4000."""
        mem = bytearray(5 * P)
        struct.pack_into('<QQ', mem, P + 7 * 16, 0x3000, len(self.RLE))
        struct.pack_into('<Q', mem, 3 * P, ((4 << 27) | 2) << 1)
        struct.pack_into('<Q', mem, 4 * P + 0x40, header)
        mem[4 * P + 0x48:4 * P + 0x48 + len(self.RLE)] = self.RLE
        z = object.__new__(zram.Zram)
        z.k = mock.Mock(m=mem, base=0, **{'v2f.side_effect': lambda va: va if va < len(mem) else None})
        z.m, z.N, z.phys, z.kpgd, z.table, z.compressor, z.why = mem, len(mem), 0, 0, P, 'lzo-rle', None
        z.stride, z.shift, z.ibits, z.cache, z.counts = 16, 24, 27, {}, collections.Counter()
        z._walk = lambda _pgd, va: va
        return z

    def test_swapped_page_is_read_only_from_a_block_that_carries_its_handle(self):
        self.assertEqual((b'abcd' + bytes(4092), 'read from zram'), self.device(0x3001).page(7 << 8))
        self.assertEqual((None, 'zram block not found at its handle'), self.device(0x5001).page(7 << 8))
        self.assertEqual((None, 'swapped out to another swap area'), self.device(0x3001).page(7 << 8 | 1 << 2))
        self.assertEqual((None, 'zram slot holds one repeated value or is free'), self.device(0x3001).page(8 << 8))

    def test_flags_of_an_entry_at_the_end_of_a_table_page_are_read_from_the_next_page(self):
        z = self.device(0x3001)
        mem = bytearray(7 * P)                                    # the table's third page is at 0x6000, not after its second
        mem[:5 * P] = z.m
        mem[P + 7 * 16:P + 7 * 16 + 16] = bytes(16)
        z.stride, slot = 24, 341                                  # slot 341 starts 8 bytes before the end of a table page
        struct.pack_into('<Q', mem, 3 * P - 8, 0x3000)
        struct.pack_into('<Q', mem, 6 * P, len(self.RLE))         # its flags; the page after it in the dump holds other data
        z.m, z.N = mem, len(mem)
        z.k.m = mem
        z._walk = lambda _pgd, va: va + 3 * P if va >= 3 * P else va
        self.assertEqual((b'abcd' + bytes(4092), 'read from zram'), z.page(slot << 8))


class RebuiltFileWriting(unittest.TestCase):
    def test_written_file_matches_the_rebuilt_bytes_with_holes_for_missing_pages(self):
        m = b''.join(bytes([n + 1]) * P for n in range(4))        # 4 pages of dump, each of its own byte
        for size, pages in ((3 * P + 100, {0: P, 2: 3 * P}),       # ends in a short page not in RAM
                            (2 * P + 7, {1: 0, 2: 2 * P}),         # starts with a hole, short last page in RAM
                            (P, {})):                              # nothing in RAM
            want = b''.join(m[pages[i]:pages[i] + P] if i in pages else bytes(P) for i in range(4))[:size]
            with tempfile.TemporaryDirectory() as folder:
                path = os.path.join(folder, 'f')
                with open(path, 'wb') as fh:
                    digest = page_cache.write_rebuilt(fh, m, size, pages)
                with open(path, 'rb') as fh:
                    self.assertEqual(want, fh.read())
            self.assertEqual(hashlib.sha256(want).hexdigest(), digest)
            self.assertEqual(want, b''.join(page_cache.file_bytes(m, size, pages, chunks=True)))


    @staticmethod
    def volume_keeps_sparse_files(folder):
        """True when the volume holding folder can keep sparse files (NTFS, ReFS; not FAT or exFAT)."""
        import ctypes                          # pylint: disable=import-outside-toplevel
        from ctypes import wintypes            # pylint: disable=import-outside-toplevel
        flags = wintypes.DWORD()
        root = os.path.splitdrive(os.path.abspath(folder))[0] + '\\'
        ok = ctypes.WinDLL('kernel32').GetVolumeInformationW(root, None, 0, None, None, ctypes.byref(flags), None, 0)
        return bool(ok) and bool(flags.value & 0x40)              # FILE_SUPPORTS_SPARSE_FILES

    @unittest.skipUnless(os.name == 'nt', 'NTFS needs a file marked sparse; other systems make a hole from a seek')
    def test_missing_pages_take_no_disk_on_windows(self):
        import ctypes                          # pylint: disable=import-outside-toplevel
        from ctypes import wintypes            # pylint: disable=import-outside-toplevel
        size = 256 * P
        m = bytes([1]) * P
        with tempfile.TemporaryDirectory() as folder:
            sparse = self.volume_keeps_sparse_files(folder)
            path = os.path.join(folder, 'f')
            with open(path, 'wb') as fh:
                page_cache.write_rebuilt(fh, m, size, {0: 0})
            kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
            kernel32.GetCompressedFileSizeW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(wintypes.DWORD)]
            kernel32.GetCompressedFileSizeW.restype = wintypes.DWORD
            high = wintypes.DWORD()
            on_disk = kernel32.GetCompressedFileSizeW(path, ctypes.byref(high)) + (high.value << 32)
            with open(path, 'rb') as fh:
                self.assertEqual(m + bytes(size - P), fh.read())     # the same bytes whether or not it is sparse
        if not sparse:
            self.skipTest('the temporary folder is on a volume that keeps no sparse files')
        self.assertLess(on_disk, size // 4)

    def test_files_are_marked_sparse_where_the_volume_allows_it(self):
        with tempfile.TemporaryDirectory() as folder:
            expected = os.name == 'nt' and self.volume_keeps_sparse_files(folder)
            with open(os.path.join(folder, 'f'), 'wb') as fh:
                self.assertEqual(expected, page_cache.mark_sparse(fh))


class DamagedPages(unittest.TestCase):
    def test_record_past_the_end_of_its_page_is_not_whole(self):
        pages = mock.Mock(page_size=P)
        self.assertEqual((b'ab', True), sqlite_pages._payload(pages, b'\0' * 10 + b'ab', 10, 2))      # pylint: disable=protected-access
        self.assertEqual((b'ab', False), sqlite_pages._payload(pages, b'\0' * 10 + b'ab', 10, 5))     # pylint: disable=protected-access

    def test_record_whose_sizes_do_not_add_up_is_not_whole(self):
        for head, want in ((b'\x03\x0f\x0f', True), (b'\x03\x0f\x13', False), (b'\x03\x0f\x00', False)):   # a 1, b 1 / 3 / 0 bytes
            self.assertEqual(want, sqlite_pages._record(head + b'ab', 5)[1])       # pylint: disable=protected-access


class PageOrder(unittest.TestCase):
    """What crosses a page edge is one piece only when the pages are shown to follow each other."""

    def sift(self, order, spans, key=None):
        m = order.m
        return order.sift(spans, lambda s: s, key or (lambda s: m[s[0]:s[1]]), 'thing', 'Things', lambda s: 'at %d' % s[0])

    def test_edges_of_cached_files(self):
        a, b = b'a' * (3 * P), b'b' * P
        m, cache = dump({'/a': a, '/b': b}, {('/a', 1)})          # pages 1, 2: pages 0 and 2 of /a; 3: /b
        self.assertEqual([0, 2, 2, 0], list(pages_of(m, cache).edges))
        m, cache = dump({'/a': a, '/b': b})
        order = pages_of(m, cache)
        self.assertEqual([0, 1, 1, 2, 0], list(order.edges))
        self.assertEqual([P, 4 * P], order.gaps(P - 1, 4 * P + 1))
        self.assertEqual([], order.gaps(P, 4 * P))                # ends with its last page: no edge is crossed

    def test_edges_of_a_process_stop_at_the_start_of_a_memory_area(self):
        order = page_order.PageOrder(bytearray(14 * P))
        mm = mock.Mock(tasks=[0, 0], m=order.m, **{
            'mm_of.return_value': 1, '_vmas_of.return_value': [0, 16],
            'mapped.return_value': [(0x10000, 4 * P, P), (0x11000, 5 * P, P), (0x12000, 6 * P, P), (0x13000, 7 * P, P),
                                    (0x15000, 8 * P, P), (0x16000, 10 * P, P),
                                    (0x18000, 11 * P, P), (0x19000, 12 * P, P)]})
        # the two areas start at pages 4 and 6; pages 11 and 12 are in no area that could be read
        struct.pack_into('<4Q', order.m, 0, 0x10000, 0x18000, 0x12000, 0x17000)
        self.assertEqual(1, page_order.process_edges(order.edges, {8}, mm))
        self.assertEqual([4, 6], [n for n, e in enumerate(order.edges) if e])
        mm._vmas_of.return_value = []                             # pylint: disable=protected-access
        empty = page_order.PageOrder(order.m)
        page_order.process_edges(empty.edges, set(), mm)
        self.assertFalse(any(empty.edges))

    def test_without_a_process_list_nothing_is_proven(self):
        said = []
        order = page_order.PageOrder(b'\0' * (4 * P)).read(log=said.append)
        self.assertFalse(any(order.edges))
        self.assertIn('not found', said[0])

    def test_what_was_proven_before_the_search_stopped_is_said(self):
        said, order = [], page_order.PageOrder(b'\0' * (4 * P))
        order.edges[1] = page_order.PROVEN
        with mock.patch.object(page_order.kernel_procs, 'calibrated', side_effect=ValueError('x')):
            order.read(log=said.append)
        self.assertEqual(['    page order: stopped (x); only the 1 page edges proven before that are used'], said)

    def test_what_crosses_an_edge_is_kept_apart_with_both_sides(self):
        mem = bytearray(4 * P)
        mem[P - 5:P + 5] = b'left\0right'
        order = page_order.PageOrder(bytes(mem))
        self.assertEqual([(10, 20)], self.sift(order, [(10, 20), (P - 5, P + 5)]))
        row = next(iter(order.joins.values()))
        self.assertEqual(('left', 'right', '0x1000', 1, 1, 'at %d' % (P - 5)),
                         tuple(row[c] for c in ('before', 'after', 'edge_hex', 'edges', 'copies', 'details')))

    def test_a_copy_found_whole_takes_the_one_on_the_edge_with_it(self):
        mem = bytearray(4 * P)
        for at in (100, P - 4, 2 * P - 4):
            mem[at:at + 8] = b'same one'
        order = page_order.PageOrder(bytes(mem))
        spans = [(100, 108), (P - 4, P + 4), (2 * P - 4, 2 * P + 4)]
        self.assertEqual(spans, self.sift(order, spans))
        self.assertEqual({}, order.joins)
        self.assertEqual([], self.sift(order, spans[1:]))
        self.assertEqual([2], [r['copies'] for r in order.joins.values()])

    def test_png_is_one_piece_when_a_chunk_holds_the_edge(self):
        def chunk(kind, data):
            return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
        ihdr = chunk(b'IHDR', struct.pack('>IIBBBBB', 5, 5, 8, 0, 0, 0, 0))
        image = b'\x89PNG\r\n\x1a\n' + ihdr + chunk(b'IDAT', bytes(range(256)) * 8) + chunk(b'IEND', b'')
        second = P - 8 - len(ihdr)                                # a chunk starts right on the edge
        for at, whole in ((P - 500, True), (second, False), (second - 2, False), (second - 4, False), (second - 5, True),
                          (P - 8 - len(ihdr) - 8 - 2048, True), (P - 8 - len(ihdr) - 8 - 2048 - 1, False)):
            mem = bytearray(4 * P)
            mem[at:at + len(image)] = image
            m = bytes(mem)
            with mock.patch.object(media_carve.parscan, 'scan', lambda _p, mm, fn: fn(mm, 0, len(mm))):
                good, apart = media_carve.candidates(m, None, page_order.PageOrder(m))
            self.assertEqual((int(whole), int(not whole)), (len(good), len(apart)))

    def test_kernel_log_run_is_cut_at_an_unproven_edge(self):
        line = b'<6>[    1.%06d]  [0:  init:    1] message %s\n'
        mem, at, n = bytearray(4 * P), P - 600, 0
        while at < P + 600:
            s = line % (n, b'x' * 20)
            mem[at:at + len(s)] = s
            at, n = at + len(s), n + 1
        m = bytes(mem)
        with mock.patch.object(kernel_log.parscan, 'scan', lambda _p, mm, fn: fn(mm, 0, len(mm))):
            whole = kernel_log.read(m, log=quiet)
            order = page_order.PageOrder(m)
            rows = kernel_log.read(m, log=quiet, order=order)
        self.assertEqual((n, {n}), (len(whole), {r['run_lines'] for r in whole}))
        self.assertEqual((n - 1, 1), (len(rows), len(order.joins)))
        self.assertEqual(2, len({r['run_offset_hex'] for r in rows}))
        self.assertEqual(n - 1, sum(r['run_lines'] for r in {r['run_offset_hex']: r for r in rows}.values()))

    def test_log_entry_chained_only_across_an_edge_is_marked(self):
        size = 30 + 8
        entry = lambda i: logd_records.SER.pack(1000, 5, 5, i, 1700000000, 0, 8) + b'\x04tag\0abc'  # pylint: disable=unnecessary-lambda-assignment
        for before, weak in ((1, [True, False, False, False]), (2, [True, True, False, False, False])):
            mem = bytearray(3 * P)
            for i in range(before + 3):
                mem[P + (i - before) * size:P + (i + 1 - before) * size] = entry(i + 1)
            m = bytes(mem)
            got = list(logd_records.find_serialized(m, order=page_order.PageOrder(m)))
            self.assertEqual(weak, [e['weak'] for e in got])
            self.assertFalse(any(e['weak'] for e in logd_records.find_serialized(m)))

    def test_unproven_joins_stay_out_of_the_timeline(self):
        self.assertEqual(['html', 'tsv', 'lava'], androidMemory.__artifacts_v2__['androidMemoryUnprovenPageJoins']['output_types'])

    def test_table_definition_across_an_edge_is_not_used(self):
        sql = b'CREATE TABLE note (_id INTEGER PRIMARY KEY, title TEXT, body TEXT)\0'
        for at, want in ((100, 1), (P - 20, 0)):
            mem = bytearray(2 * P)
            mem[at:at + len(sql)] = sql
            found = {}
            schema_match.text_schemas(bytes(mem), found, log=quiet, order=page_order.PageOrder(bytes(mem)))
            self.assertEqual(want, len(found.get('note', [])))

    def test_table_definition_before_an_edge_is_used_when_other_text_crosses_it(self):
        sql = b'CREATE TABLE note (_id INTEGER PRIMARY KEY, title TEXT, body TEXT) ' + b'x' * 40 + b' (other)\0'
        mem = bytearray(2 * P)
        mem[P - 80:P - 80 + len(sql)] = sql                 # the statement ends before the edge, the text after it does not
        found = {}
        schema_match.text_schemas(bytes(mem), found, log=quiet, order=page_order.PageOrder(bytes(mem)))
        self.assertEqual(1, len(found.get('note', [])))

    def test_table_definition_followed_by_bytes_that_are_not_text_is_used(self):
        sql = b'CREATE TABLE note (_id INTEGER PRIMARY KEY, title TEXT, body TEXT)\xff\xfe\0'
        mem = bytearray(2 * P)
        mem[100:100 + len(sql)] = sql
        found = {}
        schema_match.text_schemas(bytes(mem), found, log=quiet, order=page_order.PageOrder(bytes(mem)))
        self.assertEqual(1, len(found.get('note', [])))

    def test_a_value_cut_by_the_end_of_the_dump_is_refused(self):
        for t, raw in ((7, b'\0' * 5), (6, b'\0' * 3), (17, b'a')):        # REAL, 8-byte integer, 2-character text
            with self.assertRaises(ValueError):
                sqlite_carve.decode_col(t, raw)
        self.assertEqual(1.5, sqlite_carve.decode_col(7, struct.pack('>d', 1.5)))

    def test_row_across_an_edge_inside_a_large_database_page_is_kept_apart(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'a.db')
            con = sqlite3.connect(f)
            con.execute('PRAGMA page_size=8192')
            con.execute('CREATE TABLE t (_id INTEGER PRIMARY KEY, body TEXT)')
            con.executemany('INSERT INTO t VALUES (?, ?)', [(i, 'row %d ' % i + 'x' * 700) for i in range(8)])
            con.commit()
            con.close()
            data = Path(f).read_bytes()
        one = object.__new__(android_memory.Dump)
        one.m, one._order = data, page_order.PageOrder(data)      # pylint: disable=protected-access
        rows, split = one._page_rows(sqlite_carve)                # pylint: disable=protected-access
        # kept apart: the row across the edge, and each row whose cell lies past the edge after its page header
        self.assertEqual((2, 7), (sum(r['ncols'] == 2 for r in rows), len(split)))
        self.assertTrue(any(row['offset'] < 3 * P < end for row, end in split.values()))
        self.assertTrue(all(any(e for e in (row['page_offset'] < k * P <= row['offset'] or row['offset'] < k * P < end
                                            for k in range(1, len(data) // P))) for row, end in split.values()))

    def test_text_of_a_row_is_shown_around_the_edge_inside_it(self):
        m = bytes(b'h' * P + b'a' * P + b'b' * P)
        order = page_order.PageOrder(m)
        row = order.add((P + 100, 2 * P + 50), 'app record', 'x', link_from=10)
        self.assertEqual((P + 100, 2, 'a' * 1000, 'b' * 50), (row['offset'], row['edges'], row['before'], row['after']))

    def test_row_across_an_edge_is_dropped_only_for_a_copy_of_its_own_database(self):
        a, b = 'rebuilt file /data/user/0/x/a.db', 'rebuilt file /data/user/150/x/a.db'
        for mine, whole, kept in ((b, [a], 1), (b, [a, b], 0), (b, [a, 'carved'], 0), ('carved', [a], 0), ('carved', [a, b], 1)):
            one = object.__new__(android_memory.Dump)
            one.m = bytes(2 * P)
            one._order, one.page_cache = page_order.PageOrder(one.m), {}     # pylint: disable=protected-access
            row = dict(offset=P - 9, source_table='t', body='x')
            with mock.patch('scripts.android_memory.artifact_parsers.parse', return_value={'notes': [dict(row, source=mine)]}), \
                    mock.patch('scripts.android_memory.schema_match.label_rows', return_value=[]):
                one._split_rows({P - 9: (dict(offset=P - 9, page_offset=P - 9), P + 9)}, None,   # pylint: disable=protected-access
                                {'notes': [dict(row, source=s) for s in whole]})
            self.assertEqual(kept, len(one.order.joins), (mine, whole))

    def test_cell_past_the_edge_from_its_header_is_listed_from_the_header(self):
        one = object.__new__(android_memory.Dump)
        one.m = bytes(2 * P)
        one._order, one.page_cache = page_order.PageOrder(one.m), {}     # pylint: disable=protected-access
        row = dict(offset=P + 100, source_table='t', body='x', source='carved')
        with mock.patch('scripts.android_memory.artifact_parsers.parse', return_value={'notes': [row]}), \
                mock.patch('scripts.android_memory.schema_match.label_rows', return_value=[]):
            one._split_rows({P + 100: (dict(offset=P + 100, page_offset=0), P + 200)}, None, {'notes': []})  # pylint: disable=protected-access
        self.assertEqual([(P + 100, 100, '', 1)], [(j['offset'], j['size'], j['before'], j['edges']) for j in one.order.joins.values()])


class Damaged(unittest.TestCase):
    def test_page_whose_cells_do_not_fit_is_left_out(self):
        main, _ = wal_database(rows=300)
        pages = [bytearray(main[i:i + P]) for i in range(0, len(main), P)]
        leaf = next(i for i, p in enumerate(pages) if i and p[0] == 0x0D)
        whole = sqlite_pages.read_database(main)[0][0][3]
        struct.pack_into('>H', pages[leaf], 3, 60000)             # a cell count that runs past the page
        rows, stats = sqlite_pages.read_database(b''.join(pages))[0][0][3:]
        self.assertEqual(1, stats['pages_missing'])
        self.assertTrue(0 < len(rows) < len(whole))


class Notes(unittest.TestCase):
    def test_path_after_an_empty_column(self):
        path = b'/data/user/0/com.samsung.android.app.notes/SDocData/1600000000000.sdocx'
        uuid = b'01234567-89ab-cdef-0123-456789abcdef'
        size = 13 + 2 * len(path)
        types = bytes([0, 13 + 2 * len(uuid), 0, 0x80 | size >> 7, size & 127])
        record = bytes([len(types) + 2]) + types + b'\x0f' + uuid + path + b'x'      # text where a time belongs
        m = b'\xff' * 64 + record + b'\xff' * 64
        cols = [('_id', 'INTEGER', True), ('UUID', 'TEXT', False), ('title', 'TEXT', False), ('filePath', 'TEXT', False),
                ('recycle_bin_time_moved', 'INTEGER', False)]
        rows = notes_records.scan(m, {'sdoc': [dict(table='sdoc', cols=cols)]}, progress=quiet)
        self.assertEqual([uuid.decode()], [r['note_uuid'] for r in rows])


class PageCache(unittest.TestCase):
    def test_open_file_with_a_lost_mapping_has_no_pages(self):
        k = object.__new__(kernel_procs.Kernel)
        k.PC = dict(TAG=2, SLOTS=40)
        with mock.patch.object(kernel_procs.Kernel, 'deref', return_value=None):
            head = k._tree_head(0, 216, 8)  # pylint: disable=protected-access
        self.assertEqual([], k._tree(head))  # pylint: disable=protected-access


class Stages(unittest.TestCase):
    # pylint: disable=protected-access
    def test_stage_that_fails_runs_once_and_the_rest_go_on(self):
        ran = []

        def run(self, stage):
            ran.append(stage)
            if stage == 'kernel':
                raise RuntimeError('no task list')
            self.done.add(stage)
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'x.bin')
            Path(f).write_bytes(b'\0' * P)
            with mock.patch.object(android_memory.Dump, '_run', run), mock.patch.object(android_memory, '_log'):
                one = android_memory.Dump(f)
                try:
                    one.need('sqlite')
                    one.need('kernel')
                finally:
                    one.m.close()
                    one.fh.close()
                    one.db.close()
        self.assertEqual(['events', 'logd', 'kernel', 'records_app', 'sqlite'], ran)

    def test_an_empty_table_after_a_failed_stage_is_an_error(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'x.bin')
            Path(f).write_bytes(b'\0' * P)
            one = android_memory.Dump(f)
            try:
                one.check('sqlite', table='calls')                  # nothing failed: an empty table is empty
                one.failed['kernel'] = 'RuntimeError: no task list'
                one.check('props', 'events', 'logd')
                with self.assertRaisesRegex(android_memory.ReadError, 'kernel stage'):
                    one.check('sqlite', table='calls')
                one.failed.clear()

                def broken():
                    raise ValueError('bad file')
                with mock.patch.object(stages, 'print', create=True):
                    stages.read_table(one.db, None, 'wifi', broken, ['ssid'])
                one.check('kernel', table='calls')
                with self.assertRaisesRegex(android_memory.ReadError, 'bad file'):
                    one.check('kernel', table='wifi')
            finally:
                one.close()

    def test_one_dump_is_kept_open(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(android_memory._cache, clear=True):
            files = [os.path.join(d, n) for n in ('a.bin', 'b.bin')]
            for f in files:
                Path(f).write_bytes(b'\0' * P)
            first, second = (android_memory.get(f) for f in files)
            self.assertTrue(first.fh.closed)
            self.assertIs(second, android_memory.get(files[1]))
            second.close()

    def test_timeline_rows_start_with_their_time(self):
        table = ('Offset', 'Name', ('Seen', 'datetime'), ('Left', 'datetime')), [['0x1', 'n', 's', 'l']], 'src'
        self.assertEqual(((('Seen', 'datetime'), 'Offset', 'Name', ('Left', 'datetime')), [['s', '0x1', 'n', 'l']], 'src'),
                         androidMemory._time_first(lambda _c: table)(None))
        source = Path(androidMemory.__file__).read_text(encoding='utf-8')
        for func, info in androidMemory.__artifacts_v2__.items():
            dated = '@_time_first\ndef %s(' % func in source
            self.assertEqual(dated, info['output_types'] in ('standard', 'all'), func)

    def test_full_record_search_is_the_first_to_read_the_databases(self):
        def wants(func):
            s = androidMemory._STAGE.get(func, ())
            return s if isinstance(s, tuple) else (s,)
        readers = [f for f in androidMemory.__artifacts_v2__ if 'sqlite' in wants(f)]
        self.assertEqual('androidMemoryCarvedRecords', readers[0])


class Meanings(unittest.TestCase):
    """Values that held two meanings, or a meaning the dump does not give."""

    # pylint: disable=protected-access
    def test_standby_value_is_bucket_and_reason(self):
        self.assertEqual(dict(standby_bucket=10, standby_reason=0x300), usage_stats._standby(10 << 16 | 0x300))
        self.assertEqual(dict(standby_bucket='', standby_reason=''), usage_stats._standby(None))

    def test_the_mask_of_an_app_is_not_the_mask_of_a_channel(self):
        self.assertEqual('importance, bubbles', notification_policy._locked('3', notification_policy.APP_LOCKED))
        self.assertEqual('priority, lock screen visibility', notification_policy._locked('3'))

    def test_a_table_named_by_uid_needs_its_own_database(self):
        spec = next(s for s in artifact_parsers.ARTIFACTS if s.get('table_patterns') and s['name'] == 'samsung_app_battery')
        cols = list(spec['need'])
        cands = [('10123', cols, [False] * len(cols))]
        self.assertEqual(1, len(list(artifact_parsers._matches(cands, len(cols), 'rebuilt file /data/x.db'))))
        self.assertEqual([], list(artifact_parsers._matches(
            cands, len(cols), 'record carved from RAM (table layout of /data/x.db)')))

    def test_time_with_an_offset_is_converted(self):
        self.assertEqual('2025-01-01T10:00:00+00:00', androidMemory._time('2025-01-01T12:00:00+02:00').isoformat())
        self.assertEqual('2025-01-01T12:00:00+00:00', androidMemory._time('2025-01-01 12:00:00').isoformat())

    def test_google_message_without_its_ids_has_no_direction(self):
        rows = [dict(sender_id=a, self_id=b, source='x', conversation_id=None, stored_as=None, rowid=1, message_id=1)
                for a, b in ((1, 1), (2, 1), (None, 1), (2, None))]
        parsed = {'google_messages': rows}
        artifact_parsers.resolve(parsed)
        self.assertEqual(['sent', 'received', None, None], [r['direction'] for r in parsed['google_messages']])

    def test_note_moved_to_the_recycle_bin(self):
        base = dict(source='x', text='a', content=None)
        parsed = {'samsung_notes_db': [dict(base, folder_uuid=f, moved_to_trash_utc=t)
                                       for f, t in (('u', None), ('trash:///', None), ('u', '2025-01-01 00:00:00'))]}
        artifact_parsers.resolve(parsed)
        self.assertEqual(['no', 'yes', 'yes'], [r['in_trash'] for r in parsed['samsung_notes_db']])

    def test_a_reader_of_several_tables_that_fails_marks_each(self):
        con = sqlite3.connect(':memory:')
        with mock.patch.object(stages, 'print', quiet, create=True):
            stages._reader_failed(con, 'usage stats', ValueError('x'), 'usage_stats_apps', 'usage_stats_events')
        self.assertEqual([('usage_stats_apps',), ('usage_stats_events',)],
                         con.execute('SELECT name FROM failed_readers ORDER BY name').fetchall())
        con.close()

    def test_a_socket_has_no_path(self):
        rows = [['0x0', 1, 'a', 3, '/', 'sockfs', ''], ['0x0', 1, 'a', 4, '/', 'ext4', '']]
        with mock.patch.object(androidMemory, '_rows', return_value=(rows, 'x.bin')):
            out = androidMemory.androidMemoryOpenFiles.__wrapped__(None)[1]
        self.assertEqual(['', '/'], [r[4] for r in out])


class Input(unittest.TestCase):
    def test_only_a_single_file_input_is_read(self):
        patterns = {p for a in androidMemory.__artifacts_v2__.values() for p in a['paths']}
        self.assertEqual(1, len(patterns))
        pattern = patterns.pop()
        with tempfile.TemporaryDirectory() as d:
            src = os.path.join(d, 'src', 'data', 'data', 'com.example.app', 'files')
            os.makedirs(src)
            f = os.path.join(src, 'memory.bin')
            Path(f).write_bytes(b'x')
            z = os.path.join(d, 'a.zip')
            with zipfile.ZipFile(z, 'w') as zf:
                zf.write(f, 'data/data/com.example.app/files/memory.bin')
            for n in 'abc':
                os.makedirs(os.path.join(d, n))
            zipped = search_files.FileSeekerZip(z, os.path.join(d, 'b'))
            try:
                self.assertEqual([], list(zipped.search(pattern)))
            finally:
                zipped.cleanup()
            self.assertEqual([], list(search_files.FileSeekerDir(
                os.path.join(d, 'src'), os.path.join(d, 'a')).search(pattern)))
            self.assertEqual(1, len(list(search_files.FileSeekerFile(f, os.path.join(d, 'c')).search(pattern))))

    def test_small_file_is_refused_with_a_message(self):
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, 'x.bin')
            Path(f).write_bytes(b'Linux version 5.10.1')
            with mock.patch.object(android_memory, '_log') as log:
                self.assertFalse(android_memory.looks_like_ram(f))
                self.assertFalse(android_memory.looks_like_ram(f))
            self.assertEqual(1, log.call_count)

    def test_category_is_listed(self):
        listed = json.loads((REPO / 'admin/data/artifact_categories.json').read_text(encoding='utf-8'))['categories']
        self.assertEqual(set(), {a['category'] for a in androidMemory.__artifacts_v2__.values()} - set(listed))


class Readers(unittest.TestCase):
    def test_number_of_hundreds_of_digits_is_not_a_time(self):
        for value, want in (('9' * 400, ''), ('-5', ''), ('0', ''), ('1700000000', '2023-11-14 22:13:20'),
                            ('1700000000123', '2023-11-14 22:13:20.123')):
            self.assertEqual(want, prefs_xml._as_time(value))  # pylint: disable=protected-access

    def test_permissions_are_empty_when_the_flags_are_not_found(self):
        self.assertEqual(['r-xp', 'rw-s', '---p'],
                         [kernel_mm._permissions(f) for f in (5, 11, 0)])  # pylint: disable=protected-access

    def test_document_cut_short_is_left_out(self):
        uri = 'content://com.example.notes/note/1'
        # a schema.org Thing: 1 type, 2 uri, 3 property (1 name, 4 text)
        body = zlib.compress(proto((1, 'Note'), (2, uri), (3, proto((1, 'text'), (4, 'hello'))),
                                   (3, proto((1, 'name'), (4, os.urandom(300).hex())))))
        path = '/data/data/com.google.android.gms/files/AppDataSearch/main/cur/ds.docs'
        self.assertTrue(app_search_index.DOCS.search(path))
        self.assertFalse(app_search_index.DOCS.search(path.replace('com.google.android.gms', 'com.example')))
        head = b'\0' * 8 + b'\x12' + bytes([len(uri)]) + uri.encode()
        for data, want in ((head + body, 1), (head + body[:-40], 0)):
            m, cache = dump({path: data})
            self.assertEqual(want, len(app_search_index.scan(m, cache, log=quiet)))

    def test_a_document_whose_body_is_missing_does_not_take_the_next_ones(self):
        path = '/data/data/com.google.android.gms/files/AppDataSearch/main/cur/ds.docs'
        first, second = 'content://com.example.notes/note/1', 'content://com.example.mail/msg/2'
        body = zlib.compress(proto((1, 'Note'), (3, proto((1, 'text'), (4, 'hello')))))  # a body with no uri of its own
        head = lambda uri: b'\0' * 8 + b'\x12' + bytes([len(uri)]) + uri.encode()
        m, cache = dump({path: head(first) + b'\0' * 64 + head(second) + body})
        self.assertEqual(['com.example.mail'], [r['app'] for r in app_search_index.scan(m, cache, log=quiet)])

    def test_search_offset_is_where_its_url_is(self):
        long, short = ('https://example.com/search?q=a&x=1', 10, False), ('https://example.com/search?q=a', 99, False)
        for pair in ((long, short), (short, long)):
            self.assertEqual(short, browser_memory._plainest(*pair))  # pylint: disable=protected-access
        self.assertEqual((short[0], 7, False), browser_memory._plainest(short, (short[0], 7, False)))  # pylint: disable=protected-access
        self.assertEqual(long, browser_memory._plainest((short[0], 7, True), long))      # pylint: disable=protected-access


if __name__ == '__main__':
    unittest.main()
