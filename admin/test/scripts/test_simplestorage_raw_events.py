"""Group stored rows with identical launch values, keep raw millisecond precision and unknown codes.

Also: each Android user's SimpleStorage is read (the owner's second storage view once), its
sidecars are not opened as databases, and a SimpleStorage without the table adds no rows.
"""
import pathlib
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from scripts.artifacts import SimpleStorage_applaunch as module
from scripts.artifacts.SimpleStorage_applaunch import SimpleStorage_applaunch

EVENTS = [(1700000000123, 'package', 1), (1700000000123, 'package', 1),
          (1700000000456, 'package', 1), (1700000000123, 'package', 999),
          (None, 'package', None), (0, 'package', 0), ('1700000000999', 'package', 'unknown')]

def create_fixture(root, empty=False, prefix='data/data', events=None, table=True):
    main = pathlib.Path(root) / prefix / 'com.google.android.as/databases/SimpleStorage'
    main.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(main)
    if table:
        con.execute('CREATE TABLE EchoAppLaunchMetricsEvents(timestampMillis, packageName, launchLocationId)')
        if not empty:
            con.executemany('INSERT INTO EchoAppLaunchMetricsEvents VALUES(?,?,?)', EVENTS if events is None else events)
    else:
        con.execute('CREATE TABLE Packages(packageName)')
    con.commit()
    con.close()
    return main

def make_context(paths, root):
    return SimpleNamespace(get_files_found=lambda: [str(path) for path in paths],
                           get_relative_path=lambda path: pathlib.Path(path).relative_to(root).as_posix())

class SimpleStorageRawTest(unittest.TestCase):
    def test_identical_events_grouped_unknown_and_null_values(self):
        with tempfile.TemporaryDirectory() as folder:
            main = create_fixture(folder)
            context = make_context([main], folder)
            with patch('scripts.artifacts.SimpleStorage_applaunch.Context.get_relative_path', return_value='data/data/com.google.android.as/databases/SimpleStorage'):
                headers, rows, source = SimpleStorage_applaunch.__wrapped__(context)
            self.assertEqual([(row[1], row[2], row[3]) for row in rows], [EVENTS[0]] + EVENTS[2:])
            self.assertEqual([row[5] for row in rows], [2, 1, 1, 1, 1, 1])
            self.assertTrue(all(row[6] == '' for row in rows))
            self.assertEqual(rows[0][0], rows[1][0])
            self.assertNotEqual(rows[0][1], rows[1][1])
            self.assertEqual(rows[0][4], 'Home Screen')
            self.assertEqual(rows[2][4], 999)
            self.assertIsNone(rows[3][0])
            self.assertIsNone(rows[3][4])
            self.assertEqual(headers[0], ('App Launched Timestamp', 'datetime'))
            self.assertEqual(headers[5], ('Stored Rows', 'number'))
            self.assertEqual(source, str(main))
            self.assertTrue(all(len(row) == len(headers) and row[-1] == '0' for row in rows))
            self.assertEqual(headers[-1], 'Android User')

    def test_prediction_rows_grouped_in_id_order(self):
        with tempfile.TemporaryDirectory() as folder:
            main = pathlib.Path(folder) / 'data/data/com.google.android.as/databases/SimpleStorage'
            main.parent.mkdir(parents=True)
            con = sqlite3.connect(main)
            con.execute('CREATE TABLE EchoAppLaunchMetricsEvents(timestampMillis INTEGER NOT NULL, '
                        'packageName TEXT NOT NULL, launchLocationId INTEGER NOT NULL, '
                        'predictionUiSurfaceId INTEGER NOT NULL, predictionSourceId INTEGER NOT NULL, '
                        'predictionRank INTEGER NOT NULL, id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL)')
            con.executemany('INSERT INTO EchoAppLaunchMetricsEvents VALUES(?,?,?,?,?,?,?)', [
                (1700000000000, 'com.example.a', 1, 1, 1, 0, 1),
                (1700000000000, 'com.example.a', 1, 1, 3, -1, 2),
                (1700000005000, 'com.example.b', 4, 1, 1, 2, 3),
                (1700000000000, 'com.example.a', 1, 1, 5, 4, 4),
                (1700000005000, 'com.example.b', 4, 1, 3, -1, 5)])
            con.commit()
            con.close()
            with patch('scripts.artifacts.SimpleStorage_applaunch.Context.get_relative_path', side_effect=lambda path: path):
                _, rows, _ = SimpleStorage_applaunch.__wrapped__(make_context([main], folder))
            self.assertEqual([(row[2], row[5], row[6]) for row in rows], [
                ('com.example.a', 3, 'source 1 rank 0; source 3 rank -1; source 5 rank 4'),
                ('com.example.b', 2, 'source 1 rank 2; source 3 rank -1')])

    def test_valid_empty_table(self):
        with tempfile.TemporaryDirectory() as folder:
            main = create_fixture(folder, empty=True)
            with patch('scripts.artifacts.SimpleStorage_applaunch.Context.get_relative_path', return_value='SimpleStorage'):
                _, rows, source = SimpleStorage_applaunch.__wrapped__(make_context([main], folder))
            self.assertEqual(rows, [])
            self.assertEqual(source, str(main))

    def test_each_user_read_once_and_sidecars_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            owner = create_fixture(folder, events=[(1700000000000, 'com.example.owner', 1)])
            owner_view = create_fixture(folder, prefix='data/user/0', events=[(1700000000000, 'com.example.owner', 1)])
            second = create_fixture(folder, prefix='data/user/10', events=[(1700000001000, 'com.example.second', 4)])
            sidecar = owner.with_name('SimpleStorage-wal')
            sidecar.write_bytes(b'')
            with patch('scripts.artifacts.SimpleStorage_applaunch.Context.get_relative_path', side_effect=lambda path: path), \
                    patch.object(module, 'does_table_exist_in_db', wraps=module.does_table_exist_in_db) as opened:
                _, rows, source = SimpleStorage_applaunch.__wrapped__(make_context([owner, sidecar, owner_view, second], folder))
            self.assertNotIn(str(sidecar), [str(call.args[0]) for call in opened.call_args_list])
            self.assertEqual([(row[1], row[2], row[4], row[7]) for row in rows],
                             [(1700000000000, 'com.example.owner', 'Home Screen', '0'),
                              (1700000001000, 'com.example.second', 'App Drawer', '10')])
            self.assertEqual(source, f'{owner}\n{second}')

    def test_database_without_the_table_adds_no_rows(self):
        with tempfile.TemporaryDirectory() as folder:
            without = create_fixture(folder, table=False)
            second = create_fixture(folder, prefix='data/user/10', events=[(1700000001000, 'com.example.second', 12)])
            with patch('scripts.artifacts.SimpleStorage_applaunch.logfunc') as log, \
                    patch('scripts.artifacts.SimpleStorage_applaunch.Context.get_relative_path', side_effect=lambda path: path):
                _, rows, source = SimpleStorage_applaunch.__wrapped__(make_context([without, second], folder))
            self.assertEqual([(row[2], row[4]) for row in rows], [('com.example.second', 'Recent Apps/Multi-Tasking Menu')])
            self.assertEqual(source, str(second))
            self.assertEqual(sum('holds no EchoAppLaunchMetricsEvents table' in str(call) for call in log.call_args_list), 1)
