"""Telethon - Sessions and Telethon - Entities on synthetic session files.

Every database is built by telethon_sessions_fixture.py from Telethon's own CREATE TABLE
text; every value is invented. The privacy tests search every row and every log line for
the dummy authorisation keys and access hashes in the forms a leak could take.
"""
import base64
import hashlib
import io
import os
import shutil
import sqlite3
import struct
import sys
import tempfile
import unittest
import warnings
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scripts.artifacts import telethonSessions  # pylint: disable=wrong-import-position
from scripts import search_files  # pylint: disable=wrong-import-position
from scripts.search_files import FileSeekerDir, FileSeekerZip  # pylint: disable=wrong-import-position
import telethon_sessions_fixture as fixture  # pylint: disable=wrong-import-position

SESSION_HEADERS = ('Update State Date', 'Session Name', 'DC ID', 'Server Address', 'Port', 'Auth Key Status',
                   'Temp Auth Key Status', 'Takeout ID', 'Schema Version', 'Entities Cached', 'Source File')
ENTITY_HEADERS = ('Cached At', 'Entity ID', 'Entity Kind', 'Entity Name', 'Username', 'Entity Phone',
                  'Session Name', 'Source File')
TELEGRAM_FILES = fixture.TELEGRAM_FILES
EXPECTED_PATHS = ('*.session', '*.session-wal', '*.session-shm', '*.session-journal',
                  '*/Telegram/Telegram Files/*.zip', '*/Telegram/Telegram Documents/*.zip')


def _sqlite_rolled_back_ids(db, journal):
    """(id, name) of each entity SQLite itself sees after rolling journal back, on a writable scratch copy."""
    work = tempfile.mkdtemp(prefix='telethon_oracle_')
    try:
        path = os.path.join(work, 'oracle.session')
        with open(path, 'wb') as handle:
            handle.write(db)
        with open(path + '-journal', 'wb') as handle:
            handle.write(journal)
        con = sqlite3.connect(path)
        try:
            return sorted(con.execute('SELECT id, name FROM entities').fetchall())
        finally:
            con.close()
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _secret_forms():
    """Every spelling of a dummy credential that would show it leaked."""
    forms = set()
    for key in (fixture.AUTH_KEY, fixture.TMP_AUTH_KEY):
        part = key[:16]
        forms.update({part.hex(), part.hex().upper(), repr(part)[2:-1], base64.b64encode(key)[:16].decode(),
                      part.decode('latin-1')})
    for value in (fixture.ACCESS_HASH, fixture.OTHER_HASH):
        forms.update({str(value), hex(value), str(abs(value))})
    return forms


class TelethonTestBase(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='telethon_test_')
        self.files = []
        self.logs = []
        patcher = mock.patch.object(telethonSessions, 'logfunc', self.logs.append)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def path(self, relative):
        full = os.path.join(self.root, relative)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        return full

    def add(self, relative, data=None):
        full = self.path(relative)
        if data is not None:
            with open(full, 'wb') as handle:
                handle.write(data)
        self.files.append(full)
        return full

    def add_session(self, relative, version=8, **kwargs):
        full = self.path(relative)
        fixture.make_session(full, version, **kwargs)
        self.files.append(full)
        return full

    def add_zip(self, relative, members):
        return self.add(relative, fixture.build_zip(members))

    def run_artifact(self, name):
        context = SimpleNamespace(
            get_files_found=lambda: list(self.files),
            get_relative_path=lambda p: os.path.relpath(str(p), self.root).replace(os.sep, '/'))
        return getattr(telethonSessions, name).__wrapped__(context)

    def sessions(self):
        headers, rows, source = self.run_artifact('get_telethon_sessions')
        self.assertEqual(tuple(h[0] if isinstance(h, tuple) else h for h in headers), SESSION_HEADERS)
        return [dict(zip(SESSION_HEADERS, row)) for row in rows], source

    def entities(self):
        headers, rows, source = self.run_artifact('get_telethon_entities')
        self.assertEqual(tuple(h[0] if isinstance(h, tuple) else h for h in headers), ENTITY_HEADERS)
        return [dict(zip(ENTITY_HEADERS, row)) for row in rows], source

    def assert_no_secrets(self, *texts):
        haystack = '\n'.join(texts)
        for form in _secret_forms():
            self.assertNotIn(form, haystack)


class SchemaTests(TelethonTestBase):
    def test_schema_8_session(self):
        self.add_session('data/data/com.termux/files/home/15550100001.session', 8,
                         sessions=[fixture.default_session(8, takeout_id=5550199999)])
        rows, _ = self.sessions()
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['Session Name'], '15550100001')
        self.assertEqual((row['DC ID'], row['Server Address'], row['Port']), (2, '192.0.2.2', 443))
        self.assertEqual(row['Auth Key Status'], 'present (256 bytes)')
        self.assertEqual(row['Temp Auth Key Status'], 'present (256 bytes)')
        self.assertEqual(row['Takeout ID'], 5550199999)
        self.assertEqual(row['Schema Version'], 8)
        self.assertEqual(row['Entities Cached'], 4)
        self.assertEqual(row['Source File'], 'data/data/com.termux/files/home/15550100001.session')

    def test_update_state_date_is_the_id_0_row_not_a_channel_row(self):
        self.add_session('a/x.session', 8)
        row = self.sessions()[0][0]
        self.assertEqual(row['Update State Date'],
                         datetime.fromtimestamp(fixture.UPDATE_DATE, tz=timezone.utc))

    def test_update_state_date_blank_without_an_id_0_row(self):
        self.add_session('a/x.session', 8, update_date=None)
        self.assertEqual(self.sessions()[0][0]['Update State Date'], '')

    def test_schema_7_latest_release_has_entity_date_but_no_temp_key(self):
        self.add_session('a/rel.session', 7, entities=(fixture.USER,))
        row = self.sessions()[0][0]
        self.assertEqual((row['Temp Auth Key Status'], row['Schema Version']), ('column absent', 7))
        entity = self.entities()[0][0]
        self.assertEqual(entity['Cached At'], datetime.fromtimestamp(fixture.USER[5], tz=timezone.utc))

    def test_schema_6_has_no_temp_key_or_entity_date(self):
        self.add_session('a/old.session', 6, entities=(fixture.USER[:5],),
                         sessions=[fixture.default_session(6, takeout_id=77)])
        row = self.sessions()[0][0]
        self.assertEqual(row['Temp Auth Key Status'], 'column absent')
        self.assertEqual(row['Takeout ID'], 77)
        self.assertEqual(row['Schema Version'], 6)
        entity = self.entities()[0][0]
        self.assertEqual(entity['Cached At'], '')
        self.assertEqual(entity['Entity ID'], fixture.USER[0])

    def test_schema_4_has_no_takeout_id(self):
        self.add_session('a/older.session', 4, entities=(fixture.USER[:5],),
                         sessions=[fixture.default_session(4, dc_id=1)])
        row = self.sessions()[0][0]
        self.assertEqual((row['Takeout ID'], row['Temp Auth Key Status'], row['Schema Version']),
                         ('', 'column absent', 4))
        self.assertEqual(row['Auth Key Status'], 'present (256 bytes)')

    def test_key_states(self):
        self.add_session('a/one.session', 8, sessions=[fixture.default_session(8, tmp_key=b'')])
        self.add_session('a/two.session', 8, sessions=[fixture.default_session(8, tmp_key=None)])
        rows = {row['Session Name']: row for row in self.sessions()[0]}
        self.assertEqual(rows['one']['Temp Auth Key Status'], 'empty (0 bytes)')
        self.assertEqual(rows['two']['Temp Auth Key Status'], 'NULL')

    def test_entity_kinds_follow_resolve_id(self):
        self.add_session('a/x.session', 8, entities=(fixture.USER, fixture.GROUP, fixture.CHANNEL,
                                                    fixture.SELF_MARKER,
                                                    (-1000000000000, 1, None, None, 'Edge', 1)))
        kinds = {row['Entity ID']: row['Entity Kind'] for row in self.entities()[0]}
        self.assertEqual(kinds, {fixture.USER[0]: 'user', fixture.GROUP[0]: 'group',
                                 fixture.CHANNEL[0]: 'channel', 0: 'own account marker',
                                 -1000000000000: 'group'})

    def test_entity_values_and_cached_at(self):
        self.add_session('a/x.session', 8, entities=(fixture.USER,))
        row = self.entities()[0][0]
        self.assertEqual((row['Entity Name'], row['Username'], row['Entity Phone']),
                         ('Test User One', 'test_user_one', '15550100001'))
        self.assertEqual(row['Cached At'], datetime.fromtimestamp(fixture.USER[5], tz=timezone.utc))

    def test_empty_tables(self):
        self.add_session('a/empty.session', 8, entities=(), sessions=[], update_date=None,
                         channel_state_date=None)
        rows, source = self.sessions()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Auth Key Status'], 'no row in sessions table')
        self.assertEqual(rows[0]['Entities Cached'], 0)
        self.assertTrue(source.endswith('empty.session'))
        self.assertEqual(self.entities()[0], [])

    def test_missing_columns_read_as_blank(self):
        full = self.path('a/odd.session')
        con = sqlite3.connect(full)
        con.execute('CREATE TABLE sessions (dc_id integer primary key, server_address text)')
        con.execute('CREATE TABLE entities (id integer primary key, hash integer not null)')
        con.execute("INSERT INTO sessions VALUES (3, '192.0.2.3')")
        con.execute('INSERT INTO entities VALUES (5550100001, 99)')
        con.commit()
        con.close()
        self.files.append(full)
        row = self.sessions()[0][0]
        self.assertEqual((row['DC ID'], row['Port'], row['Auth Key Status'], row['Schema Version']),
                         (3, '', 'column absent', ''))
        entity = self.entities()[0][0]
        self.assertEqual((entity['Entity Name'], entity['Username'], entity['Entity Phone']), ('', '', ''))

    def test_not_telethon(self):
        fixture.unrelated_sqlite(self.path('a/browser.session'))
        self.files.append(self.path('a/browser.session'))
        self.add('a/random.session', bytes(range(256)) * 8)
        rows, source = self.sessions()
        self.assertEqual(rows, [])
        # Both were examined, so the report says where it looked even with no rows.
        self.assertEqual(source.split('\n'), sorted([self.path('a/browser.session'), self.path('a/random.session')]))


class FileHandlingTests(TelethonTestBase):
    def test_storage_views_read_once(self):
        data = fixture.session_bytes(8)
        self.add('data/data/com.termux/files/home/x.session', data)
        self.add('data/user/0/com.termux/files/home/x.session', data)
        rows, _ = self.sessions()
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(self.entities()[0]), 4)

    def test_same_entity_in_two_sessions_keeps_each_session(self):
        self.add_session('a/first.session', 8, entities=(fixture.USER,))
        self.add_session('b/second.session', 8, entities=(fixture.USER,))
        rows = self.entities()[0]
        self.assertEqual(sorted((r['Session Name'], r['Source File']) for r in rows),
                         [('first', 'a/first.session'), ('second', 'b/second.session')])

    def test_wal_file_read_with_its_sidecar(self):
        full = self.path('a/wal.session')
        fixture.make_wal_session(full)
        self.files.extend([full, full + '-wal'])
        ids = sorted(r['Entity ID'] for r in self.entities()[0])
        self.assertEqual(ids, [fixture.USER[0], fixture.USER_TWO[0]])

    def test_truncated_and_malformed_sqlite(self):
        good = fixture.session_bytes(8)
        self.add('a/cut.session', good[:1500])
        self.add('a/header_only.session', good[:100])
        rows, _ = self.sessions()
        self.assertEqual(rows, [])
        self.assertTrue(any('could not read' in line for line in self.logs), self.logs)

    def test_rows_follow_path_order(self):
        self.add_session('b/z.session', 8)
        self.add_session('a/y.session', 8)
        self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['y', 'z'])


class ZipTests(TelethonTestBase):
    def zip_path(self, name='bundle.zip'):
        return f'{TELEGRAM_FILES}/{name}'

    def test_zip_member_read_in_memory_only(self):
        self.add_zip(self.zip_path(), [('15550100009.session', fixture.session_bytes(8)),
                                       ('tdata/15550100009.session', fixture.session_bytes(6)),
                                       ('readme.txt', b'x')])
        before = {os.path.join(d, f) for d, _, fs in os.walk(self.root) for f in fs}
        tmp_before = set(os.listdir(tempfile.gettempdir()))
        real_connect = sqlite3.connect
        opened = []

        def connect(database, *args, **kwargs):
            opened.append(database)
            return real_connect(database, *args, **kwargs)

        with mock.patch.object(telethonSessions.sqlite3, 'connect', connect), \
                mock.patch.object(telethonSessions, 'open_sqlite_db_readonly',
                                  side_effect=AssertionError('zip member opened from disk')):
            rows, source = self.sessions()
        self.assertEqual(set(opened), {':memory:'})
        after = {os.path.join(d, f) for d, _, fs in os.walk(self.root) for f in fs}
        self.assertEqual(before, after)
        self.assertEqual(set(os.listdir(tempfile.gettempdir())) - tmp_before, set())
        self.assertEqual([r['Source File'] for r in rows],
                         [f'{self.zip_path()}!/15550100009.session',
                          f'{self.zip_path()}!/tdata/15550100009.session'])
        self.assertEqual(source, os.path.join(self.root, self.zip_path()))

    def test_zip_wal_matches_sqlite_reading_the_same_files(self):
        db, wal = fixture.wal_session_bytes()
        self.add_zip(self.zip_path(), [('w.session', db), ('w.session-wal', wal)])
        zipped = sorted(r['Entity ID'] for r in self.entities()[0])
        work = self.path('check/w.session')
        with open(work, 'wb') as handle:
            handle.write(db)
        with open(work + '-wal', 'wb') as handle:
            handle.write(wal)
        con = sqlite3.connect(f'file:{work}?mode=ro', uri=True)
        expected = sorted(r[0] for r in con.execute('SELECT id FROM entities'))
        con.close()
        self.assertEqual(zipped, expected)
        self.assertIn(fixture.USER_TWO[0], zipped)

    def test_wal_frames_after_a_bad_checksum_are_not_applied(self):
        db, wal = fixture.wal_session_bytes()
        page_size = struct.unpack('>I', wal[8:12])[0]
        frame = 24 + page_size
        damaged = bytearray(wal)
        damaged[32 + 24 + 100] ^= 0xFF  # inside the first frame's page
        image, applied = telethonSessions.apply_wal(db, bytes(damaged))
        self.assertEqual((image, applied), (db, 0))
        # A trailing frame that never committed is left out; the committed ones still apply.
        uncommitted = wal + wal[32:32 + frame]
        _, applied = telethonSessions.apply_wal(db, uncommitted)
        self.assertEqual(applied, (len(wal) - 32) // frame)

    def test_member_over_the_limit_by_metadata(self):
        self.add_zip(self.zip_path(), [('big.session', fixture.session_bytes(8))])
        with mock.patch.object(telethonSessions, 'MAX_MEMBER_BYTES', 1024):
            rows, _ = self.sessions()
        self.assertEqual(rows, [])
        self.assertTrue(any('over the 1024 byte limit' in line for line in self.logs), self.logs)

    def test_member_over_the_limit_by_bounded_read(self):
        data = fixture.session_bytes(8)
        self.add_zip(self.zip_path(), [('small.session', data)])
        real_open = zipfile.ZipFile.open

        def lying_open(archive, info, *args, **kwargs):
            handle = real_open(archive, info, *args, **kwargs)
            handle.close()
            return io.BytesIO(data * 4)

        with mock.patch.object(telethonSessions, 'MAX_MEMBER_BYTES', len(data) + 10), \
                mock.patch.object(zipfile.ZipFile, 'open', lying_open):
            rows, _ = self.sessions()
        self.assertEqual(rows, [])
        self.assertTrue(any('holds more than' in line for line in self.logs), self.logs)

    def _stored_zip(self, data):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_STORED) as archive:
            archive.writestr('x.session', data)
        return bytearray(buffer.getvalue())

    def test_unsupported_compression(self):
        raw = self._stored_zip(fixture.session_bytes(8))
        central = raw.rfind(b'PK\x01\x02')
        struct.pack_into('<H', raw, 8, 99)          # local header: method
        struct.pack_into('<H', raw, central + 10, 99)  # central directory: method
        self.add(self.zip_path(), bytes(raw))
        rows, _ = self.sessions()
        self.assertEqual(rows, [])
        self.assertTrue(any('NotImplementedError' in line for line in self.logs), self.logs)

    def test_encrypted_member(self):
        raw = self._stored_zip(fixture.session_bytes(8))
        central = raw.rfind(b'PK\x01\x02')
        struct.pack_into('<H', raw, 6, 1)
        struct.pack_into('<H', raw, central + 8, 1)
        self.add(self.zip_path(), bytes(raw))
        rows, _ = self.sessions()
        self.assertEqual(rows, [])
        self.assertTrue(any('RuntimeError' in line for line in self.logs), self.logs)

    def test_bad_crc(self):
        data = fixture.session_bytes(8)
        raw = self._stored_zip(data)
        start = raw.find(data[:64])
        raw[start + 2000] ^= 0xFF
        self.add(self.zip_path(), bytes(raw))
        rows, _ = self.sessions()
        self.assertEqual(rows, [])
        self.assertTrue(any('BadZipFile' in line for line in self.logs), self.logs)

    def test_corrupt_and_truncated_archives(self):
        self.add(self.zip_path('noise.zip'), b'PK\x03\x04' + bytes(60))
        whole = fixture.build_zip([('x.session', fixture.session_bytes(8))])
        self.add(self.zip_path('cut.zip'), whole[:len(whole) // 2])
        self.add_session('a/fine.session', 8)
        rows, _ = self.sessions()
        self.assertEqual([r['Session Name'] for r in rows], ['fine'])
        self.assertEqual(sum('could not be opened as a zip' in line for line in self.logs), 2, self.logs)

    def test_zip_under_telegram_documents_is_read(self):
        zip_path = f'{fixture.TELEGRAM_DOCUMENTS}/kit.zip'
        self.add_zip(zip_path, [('15550100007/15550100007.session', fixture.session_bytes(7)),
                                ('15550100007/tdata/15550100007.session', fixture.session_bytes(7))])
        rows, source = self.sessions()
        self.assertEqual([(r['Session Name'], r['Source File']) for r in rows],
                         [('15550100007', f'{zip_path}!/15550100007/15550100007.session'),
                          ('15550100007', f'{zip_path}!/15550100007/tdata/15550100007.session')])
        self.assertEqual(source, os.path.join(self.root, zip_path))
        self.assertEqual({r['Source File'] for r in self.entities()[0]}, {r['Source File'] for r in rows})

    def test_non_sqlite_member(self):
        self.add_zip(self.zip_path(), [('notes.session', b'plain text')])
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('not a plain SQLite database' in line for line in self.logs))


class PathMatchingTests(unittest.TestCase):
    def test_both_artifacts_search_exactly_these_paths(self):
        for name in ('get_telethon_sessions', 'get_telethon_entities'):
            self.assertEqual(telethonSessions.__artifacts_v2__[name]['paths'], EXPECTED_PATHS)

    def test_seeker_stages_sessions_and_sidecars_only(self):
        """The real zip seeker, run with the artifact's patterns, copies no look-alike file."""
        work = tempfile.mkdtemp(prefix='telethon_seek_')
        self.addCleanup(shutil.rmtree, work, True)
        home = fixture.TERMUX_HOME
        members = [(f'{home}/bot.session', fixture.session_bytes(8))]
        members += [(f'{home}/bot.session{suffix}', b'sidecar') for suffix in ('-wal', '-shm', '-journal')]
        members += [(f'{fixture.TELEGRAM_FILES}/bundle.zip', fixture.build_zip([('a.session', b'x')]))]
        members += [('data/media/0/Download/other.zip', b'PK')]
        members += [(f'{fixture.TELEGRAM_DOCUMENTS}/kit.zip', b'PK')]
        members += [(f'{fixture.TELEGRAM_DOCUMENTS}/notes.pdf', b'%PDF')]
        members += [(f'{home}/files/{name}', b'x') for name in fixture.UNRELATED_NAMES]
        members += [(f'data/media/0/Download/{name}', b'x') for name in fixture.UNRELATED_NAMES]
        evidence = os.path.join(work, 'evidence.zip')
        with open(evidence, 'wb') as handle:
            handle.write(fixture.build_zip(members))
        staged_root = os.path.join(work, 'data')
        os.makedirs(staged_root)
        seeker = FileSeekerZip(evidence, staged_root)
        for pattern in EXPECTED_PATHS:
            seeker.search(pattern)
        staged = sorted(os.path.relpath(os.path.join(d, f), staged_root).replace(os.sep, '/')
                        for d, _, files in os.walk(staged_root) for f in files)
        self.assertEqual(staged, sorted([
            f'{home}/bot.session', f'{home}/bot.session-wal', f'{home}/bot.session-shm',
            f'{home}/bot.session-journal', f'{fixture.TELEGRAM_FILES}/bundle.zip',
            f'{fixture.TELEGRAM_DOCUMENTS}/kit.zip']))


class UpperCaseTests(TelethonTestBase):
    """Telethon names every file <name>.session in lower case (sqlite.py, EXTENSION, lines 44-45 at
    dab6bc4d): a name not ending in '.session' gets it appended. The seekers match Android evidence
    case for case (search_files.match_form), so a file renamed afterwards to upper case is not
    staged. A zip member's name is compared whatever its case, since the module reads the zip."""

    def _stage(self, seeker_class, evidence, staged_root):
        seeker = seeker_class(evidence, staged_root)
        for pattern in EXPECTED_PATHS:
            seeker.search(pattern)
        return sorted(os.path.basename(f) for d, _, fs in os.walk(staged_root) for f in fs)

    def test_seekers_match_the_extension_case_for_case(self):
        names = ('upper.SESSION', 'mixed.Session', 'upper.SESSION-WAL', 'kept.SESSION.session')
        tree = self.path('evidence/data/media/0/Download/x')[:-2]
        for name in names:
            with open(os.path.join(tree, name), 'wb') as handle:
                handle.write(fixture.session_bytes(8))
        evidence_zip = self.path('evidence.zip')
        with open(evidence_zip, 'wb') as handle:
            handle.write(fixture.build_zip([(f'data/media/0/Download/{name}', b'x') for name in names]))
        for seeker_class, evidence in ((FileSeekerDir, self.path('evidence')), (FileSeekerZip, evidence_zip)):
            staged_root = self.path(f'staged_{seeker_class.__name__}/x')[:-2]
            self.assertEqual(self._stage(seeker_class, evidence, staged_root), ['kept.SESSION.session'],
                             seeker_class.__name__)

    def test_upper_case_member_in_a_zip_is_read(self):
        self.add_zip(f'{TELEGRAM_FILES}/u.zip', [('UPPER.SESSION', fixture.session_bytes(8))])
        rows, _ = self.sessions()
        self.assertEqual([(r['Session Name'], r['Source File']) for r in rows],
                         [('UPPER', f'{TELEGRAM_FILES}/u.zip!/UPPER.SESSION')])


class EvidenceIntegrityTests(unittest.TestCase):
    """Original evidence stays byte-identical; only the seeker's staged copies are opened."""

    def setUp(self):
        self.work = tempfile.mkdtemp(prefix='telethon_integrity_')
        self.addCleanup(shutil.rmtree, self.work, True)
        self.logs = []
        for target in (telethonSessions, search_files):
            patcher = mock.patch.object(target, 'logfunc', self.logs.append)
            patcher.start()
            self.addCleanup(patcher.stop)

    @staticmethod
    def _snapshot(root):
        found = {}
        for folder, _dirs, files in os.walk(root):
            for name in files:
                full = os.path.join(folder, name)
                with open(full, 'rb') as handle:
                    found[os.path.relpath(full, root)] = (hashlib.sha256(handle.read()).hexdigest(),
                                                          os.stat(full).st_mtime_ns)
        return found

    def _evidence_tree(self):
        root = os.path.join(self.work, 'evidence')
        home = os.path.join(root, fixture.TERMUX_HOME)
        downloads = os.path.join(root, fixture.DOWNLOADS)
        fixture.make_session(os.path.join(home, 'plain.session'), 8)
        fixture.make_wal_session(os.path.join(home, 'wal.session'))          # with -wal and -shm
        fixture.make_journal_session(os.path.join(downloads, 'mid.session'))  # with a hot -journal
        fixture.write_unrelated(os.path.join(downloads, 'misc'))
        db, wal, shm = fixture.wal_session_bytes(with_shm=True)
        journal_db, journal = fixture.journal_session_bytes()
        bundle = os.path.join(root, fixture.TELEGRAM_FILES, 'bundle.zip')
        os.makedirs(os.path.dirname(bundle))
        with open(bundle, 'wb') as handle:
            handle.write(fixture.build_zip([('w.session', db), ('w.session-wal', wal), ('w.session-shm', shm),
                                            ('j.session', journal_db), ('j.session-journal', journal)]))
        for folder, _dirs, files in os.walk(root):
            for name in files:
                os.chmod(os.path.join(folder, name), 0o444)
        return root

    def _run(self, staged_root, staged):
        relative = {path: os.path.relpath(path, staged_root).replace(os.sep, '/') for path in staged}
        context = SimpleNamespace(get_files_found=lambda: list(staged), get_relative_path=relative.__getitem__)
        rows = {}
        for name in ('get_telethon_sessions', 'get_telethon_entities'):
            rows[name] = getattr(telethonSessions, name).__wrapped__(context)[1]
        return rows

    def _check(self, seeker, evidence, staged_root):
        before = self._snapshot(evidence)
        staged = []
        for pattern in EXPECTED_PATHS:
            staged.extend(seeker.search(pattern))
        staged = sorted(set(map(str, staged)))
        staged_before = self._snapshot(staged_root)
        rows = self._run(staged_root, staged)
        self.assertEqual(self._snapshot(evidence), before)  # bytes and modification times
        staged_after = self._snapshot(staged_root)
        changed = sorted(name for name in staged_before if staged_after.get(name, (None,))[0]
                         != staged_before[name][0])
        added = sorted(set(staged_after) - set(staged_before))
        # SQLite may rewrite a staged -shm when it opens the staged WAL database read-only; that copy
        # is disposable. Nothing else staged changes, and nothing new is written beside the copies.
        self.assertTrue(all(name.endswith('.session-shm') for name in changed), changed)
        self.assertEqual(added, [])
        self.assertEqual(len(rows['get_telethon_sessions']), 5)
        self.assertTrue(rows['get_telethon_entities'])
        return staged

    def test_folder_evidence_is_unchanged(self):
        evidence = self._evidence_tree()
        staged_root = os.path.join(self.work, 'staged')
        os.makedirs(staged_root)
        staged = self._check(FileSeekerDir(evidence, staged_root), evidence, staged_root)
        self.assertFalse(any(path.startswith(evidence + os.sep) for path in staged))

    def test_zip_evidence_is_unchanged(self):
        tree = self._evidence_tree()
        evidence_zip = os.path.join(self.work, 'evidence.zip')
        with zipfile.ZipFile(evidence_zip, 'w', zipfile.ZIP_DEFLATED) as archive:
            for folder, _dirs, files in os.walk(tree):
                for name in sorted(files):
                    full = os.path.join(folder, name)
                    archive.write(full, os.path.relpath(full, tree).replace(os.sep, '/'))
        holder = os.path.join(self.work, 'zipholder')
        os.makedirs(holder)
        shutil.move(evidence_zip, os.path.join(holder, 'evidence.zip'))
        staged_root = os.path.join(self.work, 'staged')
        os.makedirs(staged_root)
        self._check(FileSeekerZip(os.path.join(holder, 'evidence.zip'), staged_root), holder, staged_root)


class SidecarTests(TelethonTestBase):
    def test_sidecars_are_never_opened_on_their_own(self):
        full = self.path('a/wal.session')
        fixture.make_wal_session(full)
        self.files.extend([full, full + '-wal', full + '-shm'])
        self.add('b/orphan.session-wal', b'no database beside this')
        self.add('b/orphan.session-journal', b'no database beside this')
        opened = []
        real_open = telethonSessions.open_sqlite_db_readonly

        def spy(path, *args, **kwargs):
            opened.append(path)
            return real_open(path, *args, **kwargs)

        with mock.patch.object(telethonSessions, 'open_sqlite_db_readonly', spy):
            rows, source = self.sessions()
            entities, _ = self.entities()
        self.assertEqual(opened, [full, full])
        self.assertEqual([r['Source File'] for r in rows], ['a/wal.session'])
        self.assertEqual(sorted(r['Entity ID'] for r in entities), [fixture.USER[0], fixture.USER_TWO[0]])
        self.assertEqual(source, full)
        self.assertIn('Telethon: b/orphan.session-wal has no database beside it, not read', self.logs)
        self.assertIn('Telethon: b/orphan.session-journal has no database beside it, not read', self.logs)

    def test_staged_hot_journal_rolled_back_as_sqlite_does(self):
        db, journal = fixture.journal_session_bytes()
        full = self.add('a/mid.session', db)
        self.add('a/mid.session-journal', journal)
        with mock.patch.object(telethonSessions, 'open_sqlite_db_readonly',
                               side_effect=AssertionError('opened in place despite a hot journal')):
            found = sorted((r['Entity ID'], r['Entity Name']) for r in self.entities()[0])
        self.assertEqual(found, _sqlite_rolled_back_ids(db, journal))
        self.assertEqual(found, [(fixture.USER[0], 'Test User One')])
        # The staged evidence copies are left as they were.
        self.assertEqual(fixture.file_bytes(full), db)
        self.assertEqual(fixture.file_bytes(full + '-journal'), journal)
        self.assertTrue(any('read in memory after rolling it back' in line for line in self.logs), self.logs)

    def test_without_the_journal_the_uncommitted_rows_would_show(self):
        db, journal = fixture.journal_session_bytes()
        image, restored, complete = telethonSessions.rollback_journal(db, journal)
        self.assertGreater(restored, 0)
        self.assertTrue(complete)
        self.assertNotEqual(image, db)
        self.add('a/nojournal.session', db)  # the same database, its journal missing
        self.assertEqual([r['Entity Name'] for r in self.entities()[0]], ['Uncommitted Rename'])

    def test_zip_hot_journal_rolled_back_in_memory(self):
        db, journal = fixture.journal_session_bytes()
        self.add_zip(f'{TELEGRAM_FILES}/j.zip', [('mid.session', db), ('mid.session-journal', journal)])
        found = sorted((r['Entity ID'], r['Entity Name']) for r in self.entities()[0])
        self.assertEqual(found, _sqlite_rolled_back_ids(db, journal))
        self.assertEqual(found, [(fixture.USER[0], 'Test User One')])

    def test_rolled_back_image_is_byte_identical_to_sqlites(self):
        db, journal = fixture.journal_session_bytes()
        work = self.path('oracle/o.session')
        with open(work, 'wb') as handle:
            handle.write(db)
        with open(work + '-journal', 'wb') as handle:
            handle.write(journal)
        con = sqlite3.connect(work)
        con.execute('SELECT count(*) FROM entities').fetchone()  # SQLite plays the journal back
        con.close()
        self.assertEqual(telethonSessions.rollback_journal(db, journal)[0], fixture.file_bytes(work))

    def test_journal_that_is_not_hot_changes_nothing(self):
        db = fixture.session_bytes(8)
        self.add('a/x.session', db)
        self.add('a/x.session-journal', bytes(512))  # zeroed header, as journal_mode=PERSIST leaves it
        self.assertEqual(len(self.entities()[0]), 4)
        self.assertEqual(telethonSessions.rollback_journal(db, bytes(512)), (db, 0, True))

    def test_journal_record_with_a_bad_checksum_ends_playback(self):
        db, journal = fixture.journal_session_bytes()
        sector = struct.unpack('>I', journal[20:24])[0]
        damaged = bytearray(journal)
        page_size = struct.unpack('>I', journal[24:28])[0]
        damaged[sector + 4 + page_size - 200] ^= 0xFF  # a byte the record checksum covers
        image, restored, complete = telethonSessions.rollback_journal(db, bytes(damaged))
        self.assertEqual(restored, 0)
        self.assertFalse(complete)
        original_pages = struct.unpack('>I', journal[16:20])[0]
        self.assertEqual(len(image), original_pages * page_size)  # truncated as SQLite truncates

    def test_zip_shm_member_is_not_read(self):
        db, wal, shm = fixture.wal_session_bytes(with_shm=True)
        self.add_zip(f'{TELEGRAM_FILES}/w.zip', [('w.session', db), ('w.session-wal', wal),
                                                ('w.session-shm', shm)])
        read = []
        real = telethonSessions._read_member  # pylint: disable=protected-access

        def spy(archive, info, where):
            read.append(info.filename)
            return real(archive, info, where)

        with mock.patch.object(telethonSessions, '_read_member', spy):
            ids = sorted(r['Entity ID'] for r in self.entities()[0])
        self.assertEqual(read, ['w.session', 'w.session-wal'])
        self.assertEqual(ids, [fixture.USER[0], fixture.USER_TWO[0]])


def _rechecksum_wal(wal):
    """The WAL with every frame's checksum recomputed in order, so edited frames verify."""
    out = bytearray(wal)
    page_size = struct.unpack('>I', out[8:12])[0]
    big_endian = bool(struct.unpack('>I', out[0:4])[0] & 1)
    running = struct.unpack('>2I', out[24:32])
    offset = 32
    while offset + 24 + page_size <= len(out):
        running = telethonSessions._wal_checksum(bytes(out[offset:offset + 8]), big_endian, *running)  # pylint: disable=protected-access
        running = telethonSessions._wal_checksum(bytes(out[offset + 24:offset + 24 + page_size]), big_endian, *running)  # pylint: disable=protected-access
        struct.pack_into('>2I', out, offset + 16, *running)
        offset += 24 + page_size
    return bytes(out)


class ReviewFindingTests(TelethonTestBase):
    """Regression tests for the review of PR 2515."""

    def _huge_page_wal(self):
        db, wal = fixture.wal_session_bytes()
        crafted = bytearray(wal)
        struct.pack_into('>I', crafted, 32, 0x7FFFFFF0)  # first frame's page number
        return db, _rechecksum_wal(bytes(crafted))

    def test_wal_cannot_grow_the_database_past_the_limit(self):
        db, wal = self._huge_page_wal()
        with self.assertRaises(ValueError):
            telethonSessions.apply_wal(db, wal)
        self.add_zip(f'{TELEGRAM_FILES}/w.zip', [('w.session', db), ('w.session-wal', wal)])
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('larger than the' in line and 'w.session not read' in line for line in self.logs), self.logs)

    def test_journal_cannot_grow_the_database_past_the_limit(self):
        db, journal = fixture.journal_session_bytes()
        crafted = bytearray(journal)
        sector = struct.unpack('>I', crafted[20:24])[0]
        struct.pack_into('>I', crafted, 16, 0xFFFFFFF0)       # header: original page count
        struct.pack_into('>I', crafted, sector, 0x7FFFFFF0)   # first record's page number (not checksummed)
        with self.assertRaises(ValueError):
            telethonSessions.rollback_journal(db, bytes(crafted))
        self.add('a/mid.session', db)
        self.add('a/mid.session-journal', bytes(crafted))
        self.add_zip(f'{TELEGRAM_FILES}/j.zip', [('j.session', db), ('j.session-journal', bytes(crafted))])
        self.assertEqual(self.sessions()[0], [])
        self.assertEqual(sum('larger than the' in line for line in self.logs), 2, self.logs)

    def _zip_with_duplicates(self, members):
        buffer = io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')  # zipfile warns on a duplicate name, which is the point here
            with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
                for name, data in members:
                    archive.writestr(name, data)
        return buffer.getvalue()

    def test_journal_original_page_count_is_checked_before_use(self):
        db, journal = fixture.journal_session_bytes()
        crafted = bytearray(journal)
        struct.pack_into('>I', crafted, 16, 0x7FFFFFF0)  # header: original page count only
        with self.assertRaises(ValueError):
            telethonSessions.rollback_journal(db, bytes(crafted))

    def test_duplicate_session_entries_are_each_read_and_told_apart(self):
        db = fixture.session_bytes(8, entities=(fixture.USER,))
        other = fixture.session_bytes(6, entities=(fixture.CHANNEL[:5],), sessions=[fixture.default_session(6, dc_id=4)])
        zip_path = f'{TELEGRAM_FILES}/dup.zip'
        self.add(zip_path, self._zip_with_duplicates([('a.session', db), ('a.session', other)]))
        rows, _ = self.sessions()
        self.assertEqual(sorted((r['Source File'], r['DC ID'], r['Schema Version']) for r in rows),
                         [(f'{zip_path}!/a.session (zip entry 1)', 2, 8), (f'{zip_path}!/a.session (zip entry 2)', 4, 6)])
        self.assertEqual(sorted((r['Source File'][-12:], r['Entity ID']) for r in self.entities()[0]),
                         [('zip entry 1)', fixture.USER[0]), ('zip entry 2)', fixture.CHANNEL[0])])
        self.assertEqual({r['Session Name'] for r in rows}, {'a'})
        self.assertEqual({r['Session Name'] for r in self.entities()[0]}, {'a'})

    def test_duplicate_sessions_with_one_sidecar_are_not_read(self):
        db, wal = fixture.wal_session_bytes()
        zip_path = f'{TELEGRAM_FILES}/dup.zip'
        self.add(zip_path, self._zip_with_duplicates([('a.session', db), ('a.session', db), ('a.session-wal', wal)]))
        self.add_zip(f'{TELEGRAM_FILES}/fine.zip', [('c.session', fixture.session_bytes(8))])
        self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['c'])
        self.assertEqual(sum('ambiguous and its recovery would be incomplete' in line for line in self.logs), 2, self.logs)

    def test_duplicate_sidecar_entries_leave_the_session_unread(self):
        db, wal = fixture.wal_session_bytes()
        zip_path = f'{TELEGRAM_FILES}/dupwal.zip'
        self.add(zip_path, self._zip_with_duplicates([('b.session', db), ('b.session-wal', wal), ('b.session-wal', wal)]))
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('2 -wal entries for that name' in line for line in self.logs), self.logs)

    def test_journal_that_rolls_back_to_an_unsound_database_is_ignored(self):
        # A journal belonging to another database: rolled back, the result fails the integrity
        # check, while the file as found is sound, so that is read, as scripts/sqlite_journal does.
        _db, journal = fixture.journal_session_bytes()
        sound = fixture.session_bytes(8, entities=(fixture.USER,))
        rolled, restored, complete = telethonSessions.rollback_journal(sound, journal)
        self.assertGreater(restored, 0)
        self.assertTrue(complete)
        self.assertFalse(telethonSessions._image_sound(rolled))  # pylint: disable=protected-access
        self.add_zip(f'{TELEGRAM_FILES}/stale.zip', [('s.session', sound), ('s.session-journal', journal)])
        self.assertEqual([r['Entity ID'] for r in self.entities()[0]], [fixture.USER[0]])
        self.assertTrue(any('read as found, with the journal ignored' in line for line in self.logs), self.logs)

    def test_neither_state_sound_leaves_the_session_unread(self):
        db, journal = fixture.journal_session_bytes()
        with mock.patch.object(telethonSessions, 'integrity_ok', return_value=False):
            self.add_zip(f'{TELEGRAM_FILES}/bad.zip', [('b.session', db), ('b.session-journal', journal)])
            self.add('a/b2.session', db)
            self.add('a/b2.session-journal', journal)
            self.assertEqual(self.sessions()[0], [])
        self.assertEqual(sum('passed the integrity check' in line for line in self.logs), 2, self.logs)

    def test_upper_case_sidecars_in_a_zip_are_applied(self):
        db, wal = fixture.wal_session_bytes()
        journal_db, journal = fixture.journal_session_bytes()
        self.add_zip(f'{TELEGRAM_FILES}/u.zip', [('UPPER.SESSION', db), ('UPPER.SESSION-WAL', wal),
                                                ('MID.SESSION', journal_db), ('MID.SESSION-JOURNAL', journal)])
        found = sorted((r['Session Name'], r['Entity ID'], r['Entity Name']) for r in self.entities()[0])
        self.assertEqual(found, [('MID', fixture.USER[0], 'Test User One'),
                                 ('UPPER', fixture.USER[0], 'Test User One'),
                                 ('UPPER', fixture.USER_TWO[0], 'Test User Two')])

    def test_sidecars_differing_only_in_case_are_ambiguous(self):
        db, wal = fixture.wal_session_bytes()
        self.add_zip(f'{TELEGRAM_FILES}/two.zip', [('x.session', db), ('x.session-wal', wal), ('x.session-WAL', wal)])
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('2 -wal entries for that name' in line for line in self.logs), self.logs)

    def test_sidecar_must_follow_the_exact_database_name(self):
        db, wal = fixture.wal_session_bytes()
        self.add_zip(f'{TELEGRAM_FILES}/n.zip', [('name.session', db), ('NAME.SESSION-wal', wal)])
        # NAME.SESSION-wal is not name.session's: the database is read without it.
        self.assertEqual([r['Entity ID'] for r in self.entities()[0]], [fixture.USER[0]])

    def test_damaged_lzma_member_is_skipped(self):
        data = fixture.session_bytes(8)
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_LZMA) as archive:
            archive.writestr('bad.session', data)
        raw = bytearray(buffer.getvalue())
        info = zipfile.ZipFile(io.BytesIO(bytes(raw))).getinfo('bad.session')
        name_len, extra_len = struct.unpack('<HH', raw[info.header_offset + 26:info.header_offset + 30])
        start = info.header_offset + 30 + name_len + extra_len
        for index in range(start + 40, start + info.compress_size - 8, 7):
            raw[index] ^= 0x5A
        self.add(f'{TELEGRAM_FILES}/lzma.zip', bytes(raw))
        self.add_zip(f'{TELEGRAM_FILES}/ok.zip', [('ok.session', fixture.session_bytes(8))])
        self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['ok'])
        self.assertTrue(any('bad.session could not be read from its zip' in line for line in self.logs), self.logs)

    def test_wal_and_hot_journal_together_leave_the_session_unread(self):
        db, wal = fixture.wal_session_bytes()
        _jdb, journal = fixture.journal_session_bytes()
        self.add_zip(f'{TELEGRAM_FILES}/both.zip', [('b.session', db), ('b.session-wal', wal),
                                                   ('b.session-journal', journal)])
        full = self.add('a/s.session', db)
        self.add('a/s.session-wal', wal)
        self.add('a/s.session-journal', journal)
        with mock.patch.object(telethonSessions, 'open_sqlite_db_readonly',
                               side_effect=AssertionError('opened despite competing sidecars')):
            self.assertEqual(self.sessions()[0], [])
        self.assertEqual(sum('both a -wal and a hot rollback journal' in line for line in self.logs), 2, self.logs)
        self.assertTrue(os.path.isfile(full))

    def test_wal_with_a_cold_journal_is_applied(self):
        db, wal = fixture.wal_session_bytes()
        self.add_zip(f'{TELEGRAM_FILES}/cold.zip', [('c.session', db), ('c.session-wal', wal),
                                                   ('c.session-journal', bytes(512))])
        self.assertEqual(sorted(r['Entity ID'] for r in self.entities()[0]), [fixture.USER[0], fixture.USER_TWO[0]])

    def test_damaged_entity_text_keeps_the_session_row(self):
        full = self.path('a/utf.session')
        fixture.make_session(full, 8, entities=(fixture.USER,))
        con = sqlite3.connect(full)
        con.execute("INSERT INTO entities VALUES (5550100005, 1, NULL, NULL, CAST(x'c3284142' AS TEXT), 1)")
        con.commit()
        con.close()
        self.files.append(full)
        rows, _ = self.sessions()
        self.assertEqual([(r['Session Name'], r['Entities Cached'], r['Auth Key Status']) for r in rows],
                         [('utf', 2, 'present (256 bytes)')])
        self.assertEqual(sorted((r['Entity ID'], r['Entity Name']) for r in self.entities()[0]),
                         [(fixture.USER[0], 'Test User One'), (5550100005, '\ufffd(AB')])
        line = [entry for entry in self.logs if 'not valid UTF-8' in entry]
        # Counted, never quoted.
        self.assertEqual(set(line), {'Telethon: a/utf.session: 1 entities value(s) not valid UTF-8, '
                                     'shown with U+FFFD in place of the bytes that do not decode'})

    def test_damaged_server_address_keeps_the_entities(self):
        full = self.path('a/srv.session')
        fixture.make_session(full, 8, entities=(fixture.USER, fixture.CHANNEL))
        con = sqlite3.connect(full)
        con.execute("UPDATE sessions SET server_address = CAST(x'c328' AS TEXT)")
        con.commit()
        con.close()
        self.files.append(full)
        rows, _ = self.sessions()
        self.assertEqual([(r['Session Name'], r['Auth Key Status'], r['Entities Cached'], r['Schema Version'])
                          for r in rows], [('srv', 'present (256 bytes)', 2, 8)])
        self.assertEqual([r['Server Address'] for r in rows], ['\ufffd('])
        self.assertEqual(sorted(r['Entity ID'] for r in self.entities()[0]), sorted([fixture.USER[0], fixture.CHANNEL[0]]))
        self.assertIn('Telethon: a/srv.session: 1 sessions value(s) not valid UTF-8, '
                      'shown with U+FFFD in place of the bytes that do not decode', self.logs)

    def test_blob_values_are_not_decoded_as_text(self):
        full = self.path('a/blob.session')
        fixture.make_session(full, 8, entities=(fixture.USER,))
        con = sqlite3.connect(full)
        con.execute("INSERT INTO entities VALUES (5550100006, 1, NULL, NULL, x'c328', 1)")
        con.commit()
        con.close()
        self.files.append(full)
        names = {r['Entity ID']: r['Entity Name'] for r in self.entities()[0]}
        self.assertNotIsInstance(names[5550100006], str)
        self.assertFalse(any('not valid UTF-8' in line for line in self.logs), self.logs)

    def test_journal_with_a_damaged_record_is_not_read(self):
        db, journal = fixture.journal_session_bytes()
        sector = struct.unpack('>I', journal[20:24])[0]
        page_size = struct.unpack('>I', journal[24:28])[0]
        records = struct.unpack('>I', journal[8:12])[0]
        damaged = bytearray(journal)
        last = sector + (page_size + 8) * (records - 1)
        damaged[last + 4 + page_size - 200] ^= 0xFF  # the last record fails its checksum
        partial, restored, complete = telethonSessions.rollback_journal(db, bytes(damaged))
        self.assertEqual((restored, complete), (records - 1, False))
        # Before, the integrity check alone decided: this partial rollback passes it, so it was
        # read and logged as rolled back, with one page left as the unfinished write had it.
        self.assertTrue(telethonSessions._image_sound(partial))  # pylint: disable=protected-access
        self.add('a/mid.session', db)
        self.add('a/mid.session-journal', bytes(damaged))
        self.add_zip(f'{TELEGRAM_FILES}/j.zip', [('j.session', db), ('j.session-journal', bytes(damaged))])
        self.assertEqual(self.sessions()[0], [])
        self.assertEqual(self.entities()[0], [])
        self.assertEqual(sum('could not be played back in full' in line for line in self.logs), 4, self.logs)

    def test_journal_missing_a_declared_record_is_not_read(self):
        db, journal = fixture.journal_session_bytes()
        records = struct.unpack('>I', journal[8:12])[0]
        self.assertNotEqual(records, 0xFFFFFFFF)
        sector = struct.unpack('>I', journal[20:24])[0]
        page_size = struct.unpack('>I', journal[24:28])[0]
        cut = journal[:sector + (page_size + 8) * (records - 1) + 10]  # last declared record cut short
        self.assertFalse(telethonSessions.rollback_journal(db, cut)[2])
        self.add_zip(f'{TELEGRAM_FILES}/j.zip', [('j.session', db), ('j.session-journal', cut)])
        self.assertEqual(self.sessions()[0], [])

    def test_hot_journal_with_an_invalid_first_header_is_not_read(self):
        db, journal = fixture.journal_session_bytes()
        bad_magic = bytearray(journal)
        bad_magic[0] ^= 0x01  # still hot: the first byte is not zero
        bad_size = bytearray(journal)
        struct.pack_into('>I', bad_size, 24, 1000)  # header: page size, not a power of two
        for crafted in (bytes(bad_magic), bytes(bad_size), journal[:20]):
            self.assertFalse(telethonSessions.rollback_journal(db, crafted)[2])
        # The file as found is what the old code fell back to.
        self.add_zip(f'{TELEGRAM_FILES}/m.zip', [('m.session', db), ('m.session-journal', bytes(bad_magic))])
        self.add('a/m.session', db)
        self.add('a/m.session-journal', journal[:20])
        self.assertEqual(self.sessions()[0], [])
        self.assertEqual(self.entities()[0], [])
        self.assertTrue(any('m.session not read' in line and 'could not be played back in full' in line
                            for line in self.logs), self.logs)

    def test_wal_with_another_page_size_is_not_applied(self):
        db, wal = fixture.wal_session_bytes()
        other = bytearray(db)
        size = struct.unpack('>H', db[16:18])[0]
        struct.pack_into('>H', other, 16, size * 2)  # the database header says another page size
        with self.assertRaises(ValueError):
            telethonSessions.apply_wal(bytes(other), wal)
        self.add_zip(f'{TELEGRAM_FILES}/w.zip', [('w.session', bytes(other)), ('w.session-wal', wal)])
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('w.session not read' in line and 'page size' in line for line in self.logs), self.logs)

    def test_version_table_without_a_version_column_gives_no_schema_version(self):
        full = self.path('a/nover.session')
        fixture.make_session(full, 8, entities=(fixture.USER,))
        con = sqlite3.connect(full)
        con.execute('DROP TABLE version')
        con.execute('CREATE TABLE version (other INTEGER)')
        con.execute('INSERT INTO version VALUES (99)')
        con.execute('DROP TABLE update_state')
        con.execute('CREATE TABLE update_state (other INTEGER)')
        con.execute('INSERT INTO update_state VALUES (0)')
        con.commit()
        con.close()
        self.files.append(full)
        rows, _ = self.sessions()
        self.assertEqual([(r['Schema Version'], r['Update State Date']) for r in rows], [('', '')])

    def test_wal_with_an_unsupported_format_version_is_not_replayed(self):
        db, wal = fixture.wal_session_bytes()
        crafted = bytearray(wal)
        struct.pack_into('>I', crafted, 4, 3007001)  # format version
        big_endian = bool(struct.unpack('>I', crafted[0:4])[0] & 1)
        header_sum = telethonSessions._wal_checksum(bytes(crafted[:24]), big_endian)  # pylint: disable=protected-access
        struct.pack_into('>2I', crafted, 24, *header_sum)
        crafted = _rechecksum_wal(bytes(crafted))
        with self.assertRaises(ValueError):
            telethonSessions.apply_wal(db, crafted)
        self.add_zip(f'{TELEGRAM_FILES}/v.zip', [('v.session', db), ('v.session-wal', crafted)])
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('format version 3007001' in line for line in self.logs), self.logs)

    def test_zip_entry_with_an_empty_name_is_skipped(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr(zipfile.ZipInfo(''), b'nameless')
            archive.writestr('after.session', fixture.session_bytes(8))
        self.add(f'{TELEGRAM_FILES}/empty.zip', buffer.getvalue())
        self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['after'])
        self.assertTrue(any('zip entry 1 has an empty name' in line for line in self.logs), self.logs)

    def _stored_zip_with_damaged(self, members, damaged):
        """A stored zip of members whose entry named damaged has one byte of its data flipped (bad CRC)."""
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_STORED) as archive:
            for name, data in members:
                archive.writestr(name, data)
        raw = bytearray(buffer.getvalue())
        info = zipfile.ZipFile(io.BytesIO(bytes(raw))).getinfo(damaged)
        name_len, extra_len = struct.unpack('<HH', raw[info.header_offset + 26:info.header_offset + 30])
        raw[info.header_offset + 30 + name_len + extra_len + 600] ^= 0xFF
        return bytes(raw)

    def test_unreadable_zip_journal_leaves_the_session_unread(self):
        db, journal = fixture.journal_session_bytes()
        # Read alone, this database shows the uncommitted rename.
        self.add_zip(f'{TELEGRAM_FILES}/alone.zip', [('alone.session', db)])
        self.assertEqual([r['Entity Name'] for r in self.entities()[0]], ['Uncommitted Rename'])
        self.files.clear()
        self.add(f'{TELEGRAM_FILES}/j.zip', self._stored_zip_with_damaged(
            [('j.session', db), ('j.session-journal', journal)], 'j.session-journal'))
        self.assertEqual(self.sessions()[0], [])
        self.assertEqual(self.entities()[0], [])
        self.assertTrue(any('rollback journal could not be read' in line for line in self.logs), self.logs)

    def test_unreadable_zip_wal_leaves_the_session_unread(self):
        db, wal = fixture.wal_session_bytes()
        self.add(f'{TELEGRAM_FILES}/w.zip', self._stored_zip_with_damaged(
            [('w.session', db), ('w.session-wal', wal)], 'w.session-wal'))
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('-wal could not be read' in line for line in self.logs), self.logs)

    def test_unreadable_staged_journal_leaves_the_session_unread(self):
        db, journal = fixture.journal_session_bytes()
        self.add('a/mid.session', db)
        self.add('a/mid.session-journal', journal)
        real = telethonSessions._read_bounded  # pylint: disable=protected-access

        def fail_journal(path, where):
            return None if path.endswith('-journal') else real(path, where)

        with mock.patch.object(telethonSessions, '_read_bounded', side_effect=fail_journal), \
                mock.patch.object(telethonSessions, 'open_sqlite_db_readonly',
                                  side_effect=AssertionError('opened in place despite its journal')):
            self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('rollback journal could not be read' in line for line in self.logs), self.logs)


class PrivacyTests(TelethonTestBase):
    def test_no_key_or_access_hash_in_rows_source_or_logs(self):
        db, wal = fixture.wal_session_bytes()
        self.add_session('data/data/com.termux/files/home/a.session', 8,
                         entities=(fixture.USER, fixture.USER_TWO, fixture.CHANNEL, fixture.SELF_MARKER))
        self.add_session('data/media/0/Download/b.session', 6,
                         entities=(fixture.USER[:5], fixture.USER_TWO[:5]))
        self.add_zip(f'{TELEGRAM_FILES}/c.zip', [('c.session', fixture.session_bytes(8)),
                                                 ('w.session', db), ('w.session-wal', wal),
                                                 ('cut.session', fixture.session_bytes(8)[:1500])])
        journal_db, journal = fixture.journal_session_bytes()
        self.add('data/media/0/Download/j.session', journal_db)
        self.add('data/media/0/Download/j.session-journal', journal)
        texts = []
        for name in ('get_telethon_sessions', 'get_telethon_entities'):
            headers, rows, source = self.run_artifact(name)
            self.assertTrue(rows)
            texts.extend([repr(headers), repr(rows), source])
            texts.extend(str(cell) for row in rows for cell in row)
        texts.extend(self.logs)
        self.assert_no_secrets(*texts)

    def test_the_marker_patterns_are_found_when_present(self):
        # Guards the guard: the forms searched for do match a leaked value.
        with self.assertRaises(AssertionError):
            self.assert_no_secrets(repr(fixture.AUTH_KEY))
        with self.assertRaises(AssertionError):
            self.assert_no_secrets(str(fixture.ACCESS_HASH))

    def test_credentials_are_never_selected(self):
        """No query selects a key or an access hash; their values reach no row, source path or log."""
        self.add_session('a/x.session', 8)
        seen = []
        real_read = telethonSessions._read_session  # pylint: disable=protected-access

        def spy(db, where):
            db.set_trace_callback(seen.append)
            return real_read(db, where)

        with mock.patch.object(telethonSessions, '_read_session', spy):
            self.run_artifact('get_telethon_sessions')
            self.run_artifact('get_telethon_entities')
        statements = '\n'.join(seen)
        self.assertIn('length(CAST("auth_key" AS BLOB))', statements)
        self.assertNotIn('"hash"', statements)
        self.assertNotRegex(statements, r'SELECT[^;]*\bauth_key\b(?!" AS BLOB|"\),)')


if __name__ == '__main__':
    unittest.main()
