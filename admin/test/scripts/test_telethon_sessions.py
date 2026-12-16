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
from scripts import sqlite_journal  # pylint: disable=wrong-import-position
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
        for module in (telethonSessions, sqlite_journal):  # the shared reader logs which state it read
            patcher = mock.patch.object(module, 'logfunc', self.logs.append)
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
        self.assertIn('Telethon: a/random.session is not a plain SQLite database, not read', self.logs)
        self.assertIn('Telethon: a/browser.session is SQLite without a sessions and an entities table, not read',
                      self.logs)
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
        real_connect = sqlite3.connect
        opened = []

        def connect(database, *args, **kwargs):
            opened.append(database)
            return real_connect(database, *args, **kwargs)

        with mock.patch.object(telethonSessions.sqlite3, 'connect', connect), \
                mock.patch.object(telethonSessions.tempfile, 'TemporaryDirectory',
                                  side_effect=AssertionError('a member without sidecars written to disk')):
            rows, source = self.sessions()
        self.assertEqual(set(opened), {':memory:'})
        after = {os.path.join(d, f) for d, _, fs in os.walk(self.root) for f in fs}
        self.assertEqual(before, after)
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
        self.assertTrue(any('compression method 99 is not stored or deflate' in line for line in self.logs), self.logs)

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
        real_read = telethonSessions.read_sqlite_with_rollback

        def spy(path, *args, **kwargs):
            opened.append(path)
            return real_read(path, *args, **kwargs)

        with mock.patch.object(telethonSessions, 'read_sqlite_with_rollback', spy):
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
        found = sorted((r['Entity ID'], r['Entity Name']) for r in self.entities()[0])
        self.assertEqual(found, _sqlite_rolled_back_ids(db, journal))
        self.assertEqual(found, [(fixture.USER[0], 'Test User One')])
        # The staged evidence copies are left as they were.
        self.assertEqual(fixture.file_bytes(full), db)
        self.assertEqual(fixture.file_bytes(full + '-journal'), journal)
        self.assertTrue(any('read from a temporary copy after SQLite rolled it back' in line for line in self.logs), self.logs)

    def test_without_the_journal_the_uncommitted_rows_would_show(self):
        db, _journal = fixture.journal_session_bytes()
        self.add('a/nojournal.session', db)  # the same database, its journal missing
        self.assertEqual([r['Entity Name'] for r in self.entities()[0]], ['Uncommitted Rename'])

    def test_zip_hot_journal_rolled_back_on_a_temporary_copy(self):
        db, journal = fixture.journal_session_bytes()
        self.add_zip(f'{TELEGRAM_FILES}/j.zip', [('mid.session', db), ('mid.session-journal', journal)])
        found = sorted((r['Entity ID'], r['Entity Name']) for r in self.entities()[0])
        self.assertEqual(found, _sqlite_rolled_back_ids(db, journal))
        self.assertEqual(found, [(fixture.USER[0], 'Test User One')])

    def test_journal_that_is_not_hot_changes_nothing(self):
        db = fixture.session_bytes(8)
        self.add('a/x.session', db)
        self.add('a/x.session-journal', bytes(512))  # zeroed header, as journal_mode=PERSIST leaves it
        self.assertEqual(len(self.entities()[0]), 4)

    def test_temporary_folder_failures_skip_only_that_session(self):
        db, wal = fixture.wal_session_bytes()
        self.add_zip(f'{TELEGRAM_FILES}/a.zip', [('w.session', db), ('w.session-wal', wal)])
        self.add_zip(f'{TELEGRAM_FILES}/b.zip', [('ok.session', fixture.session_bytes(8))])
        scratch = self.path('scratch')
        os.makedirs(scratch)
        no_space = OSError(28, 'No space left on device')
        with mock.patch.object(tempfile, 'tempdir', scratch):
            with mock.patch.object(telethonSessions.tempfile, 'mkdtemp', side_effect=no_space):
                self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['ok'])
            with mock.patch.object(telethonSessions, 'open', create=True, side_effect=no_space):
                self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['ok'])
            self.assertEqual(os.listdir(scratch), [])  # the folder made before the write failed is gone
            with mock.patch.object(telethonSessions, 'read_sqlite_with_rollback', side_effect=no_space):
                self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['ok'])
            with mock.patch.object(telethonSessions.shutil, 'rmtree', side_effect=no_space):
                self.assertEqual(sorted(r['Session Name'] for r in self.sessions()[0]), ['ok', 'w'])
        self.assertTrue(any('no temporary folder' in line for line in self.logs), self.logs)
        self.assertTrue(any('could not be written to a temporary folder' in line for line in self.logs), self.logs)
        self.assertTrue(any('could not read' in line and 'No space left' in line for line in self.logs), self.logs)
        self.assertTrue(any('could not be removed' in line and 'by hand' in line for line in self.logs), self.logs)

    def test_zip_names_are_compared_as_stored(self):
        db, wal = fixture.wal_session_bytes()
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('a/b.session', db)
            # writestr would turn a backslash into a slash on Windows, so a placeholder of the
            # same length is written and swapped for one in both stored names afterwards.
            archive.writestr('a|b.session-wal', wal)
        raw = buffer.getvalue()
        self.assertEqual(raw.count(b'a|b.session-wal'), 2)  # local header and central directory
        self.add(f'{TELEGRAM_FILES}/s.zip', raw.replace(b'a|b.session-wal', b'a\\b.session-wal'))
        # As on Windows, where ZipInfo.filename turns a backslash into a slash.
        with mock.patch.object(zipfile.os, 'sep', '\\'):
            entities = self.entities()[0]
        self.assertEqual([r['Entity ID'] for r in entities], [fixture.USER[0]])  # the -wal's commit not applied
        self.assertEqual([r['Source File'] for r in entities], [f'{TELEGRAM_FILES}/s.zip!/a/b.session'])
        self.assertTrue(any('s.zip!/a\\b.session-wal (zip entry 2) has no database beside it' in line
                            for line in self.logs), self.logs)

    def test_os_errors_are_logged_without_the_examiners_path(self):
        full = self.add('a/x.session', fixture.session_bytes(8))
        zip_full = self.add_zip(f'{TELEGRAM_FILES}/z.zip', [('z.session', fixture.session_bytes(8))])
        with mock.patch.object(telethonSessions, 'open', create=True,
                               side_effect=PermissionError(13, 'Permission denied', full)), \
                mock.patch.object(telethonSessions.zipfile, 'ZipFile',
                                  side_effect=PermissionError(13, 'Permission denied', zip_full)):
            self.assertEqual(self.sessions()[0], [])
        self.assertIn('Telethon: could not read a/x.session: PermissionError: Permission denied', self.logs)
        self.assertTrue(any('z.zip could not be opened as a zip: PermissionError: Permission denied' in line
                            for line in self.logs), self.logs)
        self.assertFalse(any(self.root in line for line in self.logs), self.logs)

    def test_zip_name_with_a_nul_is_not_read(self):
        raw = bytearray(self._stored_zip_named('x.session_.txt', fixture.session_bytes(8)))
        raw = raw.replace(b'x.session_.txt', b'x.session\x00.txt')  # local and central names alike
        self.add(f'{TELEGRAM_FILES}/n.zip', bytes(raw))
        self.assertEqual(zipfile.ZipFile(self.path(f'{TELEGRAM_FILES}/n.zip')).infolist()[0].filename, 'x.session')
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('n.zip: zip entry 1 has a NUL in its name, not read' in line for line in self.logs), self.logs)

    def _stored_zip_named(self, name, data):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_STORED) as archive:
            archive.writestr(name, data)
        return buffer.getvalue()

    def test_session_sqlite_cannot_open_is_logged(self):
        self.add('a/locked.session', fixture.session_bytes(8))
        with mock.patch('scripts.sqlite_journal.open_sqlite_db_readonly', return_value=None):
            self.assertEqual(self.sessions()[0], [])
        self.assertIn('Telethon: a/locked.session could not be opened by SQLite, not read', self.logs)

    def test_backslash_is_part_of_a_posix_name(self):
        if os.sep != '/':
            self.skipTest('a backslash is a separator on this platform')
        # One staged file whose name holds a backslash. (A/b.session beside it would be taken for
        # the same file by scripts/artifacts/storagePathViews.unique_files, shared code that also
        # reads a backslash as a slash, so that pair is not tested here.)
        self.add('a\\b.session', fixture.session_bytes(8))
        self.add_zip(f'{TELEGRAM_FILES}/k.zip', [('x\\y.session', fixture.session_bytes(8))])
        rows = sorted((r['Source File'], r['Session Name']) for r in self.sessions()[0])
        self.assertEqual(rows, sorted([('a\\b.session', 'a\\b'),
                                       (f'{TELEGRAM_FILES}/k.zip!/x\\y.session', 'x\\y')]))

    def test_zip64_offset_overflow_skips_only_that_member(self):
        self.add_zip(f'{TELEGRAM_FILES}/a.zip', [('bad.session', fixture.session_bytes(8))])
        self.add_zip(f'{TELEGRAM_FILES}/b.zip', [('ok.session', fixture.session_bytes(8))])
        real_open = zipfile.ZipFile.open

        def open_member(archive, info, *args, **kwargs):
            if getattr(info, 'filename', info) == 'bad.session':
                raise OverflowError('Python int too large to convert to C ssize_t')
            return real_open(archive, info, *args, **kwargs)

        with mock.patch.object(zipfile.ZipFile, 'open', open_member):
            self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['ok'])
        self.assertTrue(any('bad.session could not be read from its zip: OverflowError' in line
                            for line in self.logs), self.logs)

    def test_storage_view_with_the_wal_is_not_set_aside(self):
        # The same database under two storage paths; only the /data/user/0 copy has the -wal.
        with_wal = self.path('data/user/0/com.termux/files/home/walbot.session')
        fixture.make_wal_session(with_wal)
        alias = self.path('data/data/com.termux/files/home/walbot.session')
        shutil.copyfile(with_wal, alias)
        self.files.extend([alias, with_wal, with_wal + '-wal', with_wal + '-shm'])
        entities = self.entities()[0]
        # The -wal's commit is read, and an entity both copies hold is listed once.
        self.assertEqual(sorted(r['Entity ID'] for r in entities), [fixture.USER[0], fixture.USER_TWO[0]])
        sessions = self.sessions()[0]
        self.assertEqual([(r['Entities Cached'], r['Source File']) for r in sessions],
                         [(2, 'data/user/0/com.termux/files/home/walbot.session')])
        self.assertFalse(any('has no database beside it' in line for line in self.logs), self.logs)
        self.assertIn(alias, self.sessions()[1].split('\n'))  # examined, so in the source path
        self.assertIn('Telethon: data/data/com.termux/files/home/walbot.session not read: '
                      'data/user/0/com.termux/files/home/walbot.session is the same database with -wal beside it',
                      self.logs)

    def test_storage_views_with_different_wals_are_both_read(self):
        first = self.path('data/user/0/com.termux/files/home/two.session')
        fixture.make_wal_session(first)
        second = self.path('data/data/com.termux/files/home/two.session')
        shutil.copyfile(first, second)
        shutil.copyfile(first + '-wal', second + '-wal')
        with open(second + '-wal', 'r+b') as handle:  # a different -wal: its last frame cut off
            handle.truncate(os.path.getsize(second + '-wal') - 1)
        self.files.extend([first, first + '-wal', second, second + '-wal'])
        rows = self.sessions()[0]
        self.assertEqual(sorted(r['Entities Cached'] for r in rows), [1, 2])
        self.assertFalse(any('is the same database with' in line for line in self.logs), self.logs)

    def test_storage_views_of_a_zip_keep_members_of_one_name_apart(self):
        # Two differing views of one zip; same-named sessions under different member paths.
        session = fixture.session_bytes(8)
        first = 'data/user/0/org.telegram.messenger/files/Telegram/Telegram Files/kit.zip'
        second = 'data/data/org.telegram.messenger/files/Telegram/Telegram Files/kit.zip'
        self.add_zip(first, [('a/bot.session', session)])
        self.add_zip(second, [('b/bot.session', session)])
        self.add_zip(f'{TELEGRAM_FILES}/same.zip', [('c/bot.session', session)])
        sessions = self.sessions()[0]
        self.assertEqual(sorted(r['Source File'] for r in sessions),
                         sorted([f'{second}!/b/bot.session', f'{first}!/a/bot.session',
                                 f'{TELEGRAM_FILES}/same.zip!/c/bot.session']))
        entities = self.entities()[0]
        self.assertEqual(len(entities), 3 * len([r for r in entities if r['Source File'].endswith('c/bot.session')]))

    def test_identical_rows_of_one_member_in_two_views_are_listed_once(self):
        session = fixture.session_bytes(8)
        first = 'data/user/0/org.telegram.messenger/files/Telegram/Telegram Files/kit.zip'
        second = 'data/data/org.telegram.messenger/files/Telegram/Telegram Files/kit.zip'
        self.add_zip(first, [('a/bot.session', session), ('readme.txt', b'one')])
        self.add_zip(second, [('a/bot.session', session), ('readme.txt', b'two')])  # the zips differ
        self.assertEqual(len(self.sessions()[0]), 1)

    def test_zip_member_shorter_than_recorded_is_not_read(self):
        db, wal = fixture.wal_session_bytes()
        raw = bytearray(fixture.build_zip([('w.session', db), ('w.session-wal', wal)]))
        name = b'w.session-wal'
        local = raw.index(b'PK\x03\x04' + raw[raw.index(name) - 26:raw.index(name) - 26 + 0])  # placeholder
        local = raw.rfind(b'PK\x03\x04', 0, raw.index(name))
        central = raw.rfind(b'PK\x01\x02', 0, raw.rindex(name))
        struct.pack_into('<I', raw, local + 22, len(wal) + 4096)     # recorded uncompressed size
        struct.pack_into('<I', raw, central + 24, len(wal) + 4096)
        self.add(f'{TELEGRAM_FILES}/short.zip', bytes(raw))
        self.assertEqual(self.entities()[0], [])
        self.assertTrue(any(f'records {len(wal) + 4096} bytes and it holds {len(wal)}' in line
                            for line in self.logs), self.logs)

    def test_orphan_sidecars_in_a_zip_are_logged(self):
        db, wal = fixture.wal_session_bytes()
        self.add_zip(f'{TELEGRAM_FILES}/o.zip', [('kept.session', db), ('gone.session-wal', wal),
                                                ('gone.session-JOURNAL', b'x'), ('other.db-wal', b'x')])
        self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['kept'])
        orphans = sorted(line for line in self.logs if 'has no database beside it' in line)
        self.assertEqual(len(orphans), 2, orphans)
        self.assertTrue(orphans[0].endswith('o.zip!/gone.session-JOURNAL (zip entry 3) has no database beside it, not read'))
        self.assertTrue(orphans[1].endswith('o.zip!/gone.session-wal (zip entry 2) has no database beside it, not read'))

    def test_zip_sidecars_are_read_from_a_temporary_folder_that_is_removed(self):
        db, wal, shm = fixture.wal_session_bytes(with_shm=True)
        self.add_zip(f'{TELEGRAM_FILES}/w.zip', [('w.session', db), ('w.session-wal', wal),
                                                ('w.session-shm', shm)])
        scratch = self.path('scratch')
        os.makedirs(scratch)
        # A folder of this test's own stands in for the system temporary folder.
        with mock.patch.object(tempfile, 'tempdir', scratch):
            ids = sorted(r['Entity ID'] for r in self.entities()[0])
            self.assertEqual(ids, [fixture.USER[0], fixture.USER_TWO[0]])  # the -wal's commit is applied
            self.assertEqual(os.listdir(scratch), [])
            with mock.patch.object(telethonSessions, 'read_sqlite_with_rollback',
                                   side_effect=sqlite3.DatabaseError('database disk image is malformed')):
                self.assertEqual(self.entities()[0], [])
            self.assertEqual(os.listdir(scratch), [])  # removed on the error path too
        self.assertTrue(any('could not read' in line and 'w.session' in line for line in self.logs), self.logs)

class ReviewFindingTests(TelethonTestBase):
    """Regression tests for the review of PR 2515."""

    def _zip_with_duplicates(self, members):
        buffer = io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')  # zipfile warns on a duplicate name, which is the point here
            with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
                for name, data in members:
                    archive.writestr(name, data)
        return buffer.getvalue()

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
        self.assertEqual(sum('so which belongs to which is ambiguous' in line for line in self.logs), 2, self.logs)

    def test_duplicate_sidecar_entries_leave_the_session_unread(self):
        db, wal = fixture.wal_session_bytes()
        zip_path = f'{TELEGRAM_FILES}/dupwal.zip'
        self.add(zip_path, self._zip_with_duplicates([('b.session', db), ('b.session-wal', wal), ('b.session-wal', wal)]))
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('2 -wal entries for that name' in line for line in self.logs), self.logs)

    def test_neither_state_sound_leaves_the_session_unread(self):
        db, journal = fixture.journal_session_bytes()
        with mock.patch('scripts.sqlite_journal.integrity_ok', return_value=False):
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

    def test_bzip2_and_lzma_members_are_not_decompressed(self):
        # Their zipfile readers decompress an input chunk whole, so no read size bounds them.
        for method, name in ((zipfile.ZIP_BZIP2, 'bz.session'), (zipfile.ZIP_LZMA, 'xz.session')):
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, 'w', method) as archive:
                archive.writestr(name, fixture.session_bytes(8))
            self.add(f'{TELEGRAM_FILES}/{name}.zip', buffer.getvalue())
        self.add_zip(f'{TELEGRAM_FILES}/ok.zip', [('ok.session', fixture.session_bytes(8))])
        with mock.patch.object(zipfile.ZipFile, 'open', autospec=True, side_effect=zipfile.ZipFile.open) as opened:
            self.assertEqual([r['Session Name'] for r in self.sessions()[0]], ['ok'])
        self.assertEqual([call.args[1].filename for call in opened.call_args_list], ['ok.session'])
        for method in (zipfile.ZIP_BZIP2, zipfile.ZIP_LZMA):
            self.assertTrue(any(f'compression method {method} is not stored or deflate' in line
                                for line in self.logs), self.logs)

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
        self.assertTrue(any('its -journal could not be read from the zip' in line for line in self.logs), self.logs)

    def test_unreadable_zip_wal_leaves_the_session_unread(self):
        db, wal = fixture.wal_session_bytes()
        self.add(f'{TELEGRAM_FILES}/w.zip', self._stored_zip_with_damaged(
            [('w.session', db), ('w.session-wal', wal)], 'w.session-wal'))
        self.assertEqual(self.sessions()[0], [])
        self.assertTrue(any('-wal could not be read' in line for line in self.logs), self.logs)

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
