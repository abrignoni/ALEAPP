"""Actual SQLite flag fidelity and unchanged native library columns."""
import hashlib
import itertools
from pathlib import Path
import shutil
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from scripts.artifacts import easyVoiceRecorder as artifact

PACKAGE = 'com.coffeebeanventures.easyvoicerecorder'
FLAGS = [None, 0, 1, -1, 2, 0.5, '', '0', 'false', 'unknown', b'', b'0', b'\xff', 0]
URI = 'content://authority/tree/primary%3ARecordings/document/primary%3ARecordings%2Fnote.m4a'


class Context:
    def __init__(self, root, files):
        self.root, self.files = Path(root), list(map(str, files))

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root))


def hashes(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in Path(root).rglob('*') if p.is_file()}


def create_database(path, flags=None, wal=False, integer_affinity=False):
    flags = FLAGS if flags is None else flags
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    if wal:
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('PRAGMA wal_autocheckpoint=0')
    flag_column = 'should_be_stickied INTEGER' if integer_affinity else 'should_be_stickied'
    db.execute('CREATE TABLE files(path,length_in_seconds,' + flag_column + ',_id)')
    for index, value in enumerate(flags):
        db.execute('INSERT INTO files VALUES(?,?,?,?)',
                   (URI, None if index == 0 else -1 if index == 1 else index,
                    value, index // 2))
    db.commit()
    if wal:
        db.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        db.execute('INSERT INTO files VALUES(?,?,?,?)', (URI, 1, None, 99))
        db.execute('INSERT INTO files VALUES(?,?,?,?)', (URI, 1, 0, 99))
        db.execute('INSERT INTO files VALUES(?,?,?,?)', (URI, 1, 'unknown', 99))
        db.commit()
    return db


def direct_rows(path):
    db = sqlite3.connect('file:' + str(path) + '?mode=ro', uri=True)
    try:
        records = db.execute('SELECT path,length_in_seconds,should_be_stickied,_id '
                             'FROM files ORDER BY _id').fetchall()
    finally:
        db.close()
    # The fixture URI decodes to these known values, independently of _saf_parts.
    user = '10' if 'data/user/10' in Path(path).as_posix() else '0'
    return [(None, 'note.m4a', 'Recordings', duration if duration is not None and duration >= 0 else '',
             flag, uri, row_id, user)
            for uri, duration, flag, row_id in records]


class TestEasyVoiceStoredFlag(unittest.TestCase):
    def test_recording_is_looked_up_for_the_same_user_on_the_primary_volume(self):
        def uri(volume):
            return ('content://com.android.externalstorage.documents/tree/'
                    f'{volume}%3ARecordings/document/{volume}%3ARecordings%2Fa%20b.m4a')
        with patch.object(artifact, 'shared_storage_files', return_value=['/staged']) as find, \
                patch.object(artifact, 'check_in_media', return_value='ref'):
            recording = artifact._recording  # pylint: disable=protected-access
            self.assertEqual(recording(None, uri('primary'), '10', 'a b.m4a'), 'ref')
            find.assert_called_once_with(None, '/storage/emulated/10/Recordings/a b.m4a')
            self.assertIsNone(recording(None, uri('1A2B-3C4D'), '10', 'a b.m4a'))
            find.return_value = []
            self.assertIsNone(recording(None, uri('primary'), '0', 'a b.m4a'))

    def test_a_damaged_database_does_not_stop_another_user(self):
        with tempfile.TemporaryDirectory() as root:
            bad = Path(root)/'data/data'/PACKAGE/'databases/evr.db'
            good = Path(root)/'data/user/10'/PACKAGE/'databases/evr.db'
            create_database(good, [0]).close()
            bad.parent.mkdir(parents=True)
            bad.write_bytes(b'not a database' * 100)
            _, rows, _ = artifact.easyvoicerecorder_library.__wrapped__(Context(root, [bad, good]))
            self.assertEqual([r[-1] for r in rows], ['10'])

    def test_all_sqlite_storage_classes_and_false_value_distinctions(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'data/data'/PACKAGE/'databases/evr.db'
            create_database(path).close()
            before = hashes(root)
            headers, rows, source = artifact.easyvoicerecorder_library.__wrapped__(
                Context(root, [path]))
            expected = direct_rows(path)
            self.assertEqual(rows, expected)
            self.assertEqual([[type(v) for v in r] for r in rows],
                             [[type(v) for v in r] for r in expected])
            self.assertEqual(len(headers), 8)
            self.assertEqual(headers[4], 'should_be_stickied (as stored)')
            self.assertEqual(source, str(path))
            self.assertEqual([r[4] for r in rows], FLAGS)
            self.assertEqual(hashes(root), before)

    def test_genuine_integer_affinity_preserves_actual_stored_values(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root)/'data/data'/PACKAGE/'databases/evr.db'
            create_database(path, integer_affinity=True).close()
            _, rows, _ = artifact.easyvoicerecorder_library.__wrapped__(Context(root, [path]))
            expected = direct_rows(path)
            self.assertEqual(rows, expected)
            self.assertEqual([[type(v) for v in r] for r in rows],
                             [[type(v) for v in r] for r in expected])
            # Numeric text is converted by SQLite INTEGER affinity before the query.
            self.assertIsInstance(rows[7][4], int)
            self.assertEqual(rows[7][4], 0)
            self.assertIsInstance(rows[5][4], float)
            self.assertEqual(rows[12][4], b'\xff')

    def test_live_wal_rows_and_repeats(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            live = root/'build/evr.db'
            writer = create_database(live, wal=True)
            try:
                # Read an operational copy of the coherent live main and sidecars.
                dest = root/'operational/data/data'/PACKAGE/'databases/evr.db'
                dest.parent.mkdir(parents=True)
                for suffix in ['', '-wal', '-shm']:
                    shutil.copy2(str(live)+suffix, str(dest)+suffix)
                    Path(str(dest)+suffix).chmod(0o444)
                initial = hashes(dest.parent)
                _, rows, _ = artifact.easyvoicerecorder_library.__wrapped__(
                    Context(root/'operational', [dest]))
                self.assertEqual(rows, direct_rows(dest))
                self.assertEqual([r[4] for r in rows[-3:]], [None, 0, 'unknown'])
                self.assertEqual(hashes(dest.parent), initial)
            finally:
                writer.close()

    def test_selected_alias_policy_and_multiple_sources(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            paths = [root/p/PACKAGE/'databases/evr.db' for p in
                     ['data/data', 'data/user/0', 'data_mirror/data_ce/null/0', 'data/user/10']]
            for path, value in zip(paths, [0, 1, 0, 'unknown']):
                create_database(path, [value]).close()
            initial = hashes(root)
            for order in itertools.permutations(paths):
                context = Context(root, order)
                selected = artifact._files(context, artifact.DB_SUFFIX)  # pylint: disable=protected-access
                # Path 1 differs from path 0, so its row is kept; path 2 reads the same as path 0.
                self.assertEqual(set(selected), {str(paths[0]), str(paths[1]), str(paths[3])})
                _, rows, source = artifact.easyvoicerecorder_library.__wrapped__(context)
                self.assertEqual(rows, [r for p in selected for r in direct_rows(p)])
                self.assertEqual(source.splitlines(), selected)
            self.assertEqual(hashes(root), initial)
