"""Unit tests for scripts/artifacts/notesHome.py."""

import os
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone

from scripts.artifacts import notesHome


PKG = 'com.notes.todolist.notebook.checklist.notepad.android'
DECOY_PKG = 'com.example.other.notepad'

NOTES_V4_DDL = """
CREATE TABLE notes_table (
    note_id TEXT NOT NULL PRIMARY KEY,
    title TEXT NOT NULL,
    created INTEGER NOT NULL,
    modified INTEGER NOT NULL,
    content TEXT NOT NULL,
    preview TEXT NOT NULL,
    bgColor TEXT NOT NULL,
    category TEXT NOT NULL,
    isProtected INTEGER NOT NULL,
    password TEXT NOT NULL,
    noteType TEXT NOT NULL,
    reminderActivated INTEGER
);
CREATE TABLE category_table (
    name TEXT NOT NULL PRIMARY KEY,
    created INTEGER NOT NULL
);
CREATE TABLE reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    noteId TEXT NOT NULL,
    label TEXT NOT NULL,
    timeInMillis INTEGER NOT NULL,
    reminderType INTEGER NOT NULL,
    ringtoneEnabled INTEGER NOT NULL,
    ringtoneUri TEXT,
    vibrate INTEGER NOT NULL,
    repeatType INTEGER NOT NULL,
    volumeLevel INTEGER NOT NULL,
    alarmId INTEGER NOT NULL,
    isSnooze INTEGER NOT NULL
);
"""

NOTES_V5_DDL = """
CREATE TABLE notes_table (
    note_id TEXT NOT NULL PRIMARY KEY,
    title TEXT NOT NULL,
    created INTEGER NOT NULL,
    modified INTEGER NOT NULL,
    content TEXT NOT NULL,
    preview TEXT NOT NULL,
    bgColor TEXT NOT NULL,
    category TEXT NOT NULL,
    isProtected INTEGER NOT NULL,
    password TEXT NOT NULL,
    noteType TEXT NOT NULL,
    reminderActivated INTEGER,
    lockType TEXT
);
CREATE TABLE category_table (
    name TEXT NOT NULL PRIMARY KEY,
    created INTEGER NOT NULL
);
CREATE TABLE reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    noteId TEXT NOT NULL,
    label TEXT NOT NULL,
    timeInMillis INTEGER NOT NULL,
    reminderType INTEGER NOT NULL,
    ringtoneEnabled INTEGER NOT NULL,
    ringtoneUri TEXT,
    vibrate INTEGER NOT NULL,
    repeatType INTEGER NOT NULL,
    volumeLevel INTEGER NOT NULL,
    alarmId INTEGER NOT NULL,
    isSnooze INTEGER NOT NULL
);
"""

SEARCH_DDL = """
CREATE TABLE Search (
    searchText TEXT NOT NULL PRIMARY KEY,
    timeStamp INTEGER NOT NULL
);
"""


class _StubContext:
    def __init__(self, root, files_found):
        self._root = root
        self._files = files_found

    def get_files_found(self):
        return list(self._files)

    def get_relative_path(self, path):
        return os.path.relpath(path, self._root).replace('\\', '/')


def _make_notes_db(path, schema_v5=False, note_rows=(), category_rows=(), reminder_rows=(), wal=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    con = sqlite3.connect(path)
    if wal:
        con.execute('PRAGMA journal_mode=WAL')
    con.executescript(NOTES_V5_DDL if schema_v5 else NOTES_V4_DDL)
    if schema_v5:
        con.executemany(
            'INSERT INTO notes_table VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
            note_rows,
        )
    else:
        con.executemany(
            'INSERT INTO notes_table VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',
            note_rows,
        )
    con.executemany('INSERT INTO category_table VALUES (?,?)', category_rows)
    con.executemany(
        'INSERT INTO reminders VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',
        reminder_rows,
    )
    con.commit()
    if not wal:
        con.close()
        return None
    return con


def _make_search_db(path, search_rows=()):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    con = sqlite3.connect(path)
    con.executescript(SEARCH_DDL)
    con.executemany('INSERT INTO Search VALUES (?,?)', search_rows)
    con.commit()
    con.close()


class NotesHomeArtifactTest(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_v4_notes_categories_reminders_and_html_stripping(self):
        db_path = os.path.join(self.root, 'data', 'data', PKG, 'databases', 'notes_db')
        _make_notes_db(
            db_path,
            schema_v5=False,
            note_rows=[
                (
                    'note_01',
                    'Sample Title\n',
                    1700000000000,
                    1700000060000,
                    'Line one&nbsp;<br>Line two<br><br>Line three',
                    'Line one',
                    '#FFECC8',
                    'other',
                    0,
                    '',
                    'NORMAL',
                    1,
                ),
            ],
            category_rows=[('other', 1700000000000), ('groceries', 1700000001000)],
            reminder_rows=[
                (1, 'note_01', 'Morning check', 1700086400000, 1, 1, 'content://ring/1', 1, 2, 5, 101, 0),
            ],
        )
        ctx = _StubContext(self.root, [db_path])

        headers, rows, source = notesHome.notes_home_notes.__wrapped__(ctx)
        self.assertEqual(len(headers), 14)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row[0], datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc))
        self.assertEqual(row[1], datetime(2023, 11, 14, 22, 14, 20, tzinfo=timezone.utc))
        self.assertEqual(row[2], 'note_01')
        self.assertEqual(row[3], 'Sample Title')
        self.assertEqual(row[4], 'Line one \nLine two\n\nLine three')
        self.assertEqual(row[5], 'other')
        self.assertEqual(row[6], 'NORMAL')
        self.assertEqual(row[7], '#FFECC8')
        self.assertEqual(row[8], 0)
        self.assertEqual(row[9], '')
        self.assertEqual(row[10], '')  # lockType absent in v4
        self.assertEqual(row[11], 1)
        self.assertEqual(row[12], '0')
        self.assertEqual(row[13], f'data/data/{PKG}/databases/notes_db')
        self.assertEqual(source, db_path)

        _, cat_rows, _ = notesHome.notes_home_categories.__wrapped__(ctx)
        self.assertEqual(len(cat_rows), 2)
        self.assertEqual(cat_rows[0][1], 'other')
        self.assertEqual(cat_rows[1][1], 'groceries')

        _, rem_rows, _ = notesHome.notes_home_reminders.__wrapped__(ctx)
        self.assertEqual(len(rem_rows), 1)
        self.assertEqual(rem_rows[0][0], datetime(2023, 11, 15, 22, 13, 20, tzinfo=timezone.utc))
        self.assertEqual(rem_rows[0][2], 'note_01')
        self.assertEqual(rem_rows[0][3], 'Morning check')
        self.assertEqual(rem_rows[0][7], 'content://ring/1')

    def test_v5_schema_reads_lock_type(self):
        db_path = os.path.join(self.root, 'data', 'data', PKG, 'databases', 'notes_db')
        _make_notes_db(
            db_path,
            schema_v5=True,
            note_rows=[
                (
                    'note_02',
                    'Locked Note',
                    1700000100000,
                    1700000200000,
                    '<p>First</p><p>Second</p>',
                    'First',
                    '#FFFFFF',
                    'work',
                    1,
                    '1234',
                    'TODO_LIST',
                    0,
                    'PIN',
                ),
            ],
        )
        ctx = _StubContext(self.root, [db_path])
        _, rows, _ = notesHome.notes_home_notes.__wrapped__(ctx)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][4], 'First\nSecond')
        self.assertEqual(rows[0][8], 1)
        self.assertEqual(rows[0][9], '1234')
        self.assertEqual(rows[0][10], 'PIN')

    def test_search_history_parsing(self):
        search_path = os.path.join(self.root, 'data', 'data', PKG, 'databases', 'search_db')
        _make_search_db(search_path, [('bakery', 1700000300000), ('invoice', 1700000400000)])
        ctx = _StubContext(self.root, [search_path])
        headers, rows, source = notesHome.notes_home_search.__wrapped__(ctx)
        self.assertEqual(len(headers), 4)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0][1], 'bakery')
        self.assertEqual(rows[1][1], 'invoice')
        self.assertEqual(rows[0][2], '0')
        self.assertEqual(source, search_path)

    def test_multi_container_deduplication_second_user_and_decoy(self):
        view_a = os.path.join(self.root, 'data', 'data', PKG, 'databases', 'notes_db')
        view_b = os.path.join(self.root, 'data', 'user', '0', PKG, 'databases', 'notes_db')
        user_10 = os.path.join(self.root, 'data', 'user', '10', PKG, 'databases', 'notes_db')
        decoy = os.path.join(self.root, 'data', 'data', DECOY_PKG, 'databases', 'notes_db')

        _make_notes_db(
            view_a,
            note_rows=[
                ('u0_n1', 'User0 Note', 1700000000000, 1700000005000, 'Body 0', 'Body 0',
                 '#FFECC8', 'other', 0, '', 'NORMAL', 0),
            ],
            category_rows=[('other', 1700000000000)],
        )
        os.makedirs(os.path.dirname(view_b), exist_ok=True)
        shutil.copy2(view_a, view_b)

        _make_notes_db(
            user_10,
            note_rows=[
                ('u10_n1', 'User10 Note A', 1700000010000, 1700000015000, 'Body 10A', 'Body 10A',
                 '#FFECC8', 'other', 0, '', 'NORMAL', 0),
                ('u10_n2', 'User10 Note B', 1700000020000, 1700000025000, 'Body 10B', 'Body 10B',
                 '#FFECC8', 'other', 0, '', 'NORMAL', 0),
            ],
            category_rows=[('other', 1700000010000)],
        )
        _make_notes_db(
            decoy,
            note_rows=[
                ('decoy_1', 'Decoy', 1700000030000, 1700000035000, 'Should not appear', 'x',
                 '#FFECC8', 'other', 0, '', 'NORMAL', 0),
            ],
            category_rows=[('decoy', 1700000030000)],
        )

        ctx = _StubContext(self.root, [view_a, view_b, user_10, decoy])
        _, rows, source = notesHome.notes_home_notes.__wrapped__(ctx)
        self.assertEqual(len(rows), 3)
        self.assertEqual([r[2] for r in rows], ['u0_n1', 'u10_n1', 'u10_n2'])
        self.assertEqual([r[12] for r in rows], ['0', '10', '10'])
        self.assertEqual(len(source.splitlines()), 2)

    def test_wal_sidecar_is_ignored_as_standalone_and_wal_rows_are_read(self):
        db_path = os.path.join(self.root, 'data', 'data', PKG, 'databases', 'notes_db')
        con = _make_notes_db(
            db_path,
            note_rows=[
                ('wal_1', 'WAL Note', 1700000500000, 1700000505000, 'Uncheckpointed', 'Uncheckpointed',
                 '#FFECC8', 'other', 0, '', 'NORMAL', 0),
            ],
            wal=True,
        )
        try:
            wal_path = db_path + '-wal'
            shm_path = db_path + '-shm'
            files = [p for p in (db_path, wal_path, shm_path) if os.path.exists(p)]
            ctx = _StubContext(self.root, files)
            _, rows, _ = notesHome.notes_home_notes.__wrapped__(ctx)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][2], 'wal_1')
        finally:
            con.close()

    def test_missing_tables_return_empty_without_error(self):
        db_path = os.path.join(self.root, 'data', 'data', PKG, 'databases', 'notes_db')
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        con = sqlite3.connect(db_path)
        con.execute('CREATE TABLE unrelated (id INTEGER)')
        con.commit()
        con.close()
        ctx = _StubContext(self.root, [db_path])
        _, rows, source = notesHome.notes_home_notes.__wrapped__(ctx)
        self.assertEqual(rows, [])
        self.assertEqual(source, '')


if __name__ == '__main__':
    unittest.main()
