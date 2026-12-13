"""settingsSearch reads data_key and looks up its title and package where the schema has them.

The databases are built here from the CREATE statements in the decompiled code: Google's
com.google.android.settings.intelligence versionCode 1000318641 (saved_queries with data_key, prefs_index
as FTS4) and Samsung's com.android.settings.intelligence versionCode 37 (saved_queries without data_key,
prefs_index as a plain table). Every value is invented.
"""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import settingsSearch as module

FTS_COLUMNS = (
    'data_title', 'data_title_normalized', 'data_summary_on', 'data_summary_on_normalized',
    'data_summary_off', 'data_summary_off_normalized', 'data_entries', 'data_keywords', 'package',
    'authority', 'screen_title', 'class_name', 'icon', 'intent_action', 'intent_target_package',
    'intent_target_class', 'enabled', 'data_key_reference', 'payload_type', 'payload', 'slice_uri',
    'work_profile', 'preference_clickable', 'highlight_preference', 'top_level_menu_key', 'is_spa_entry',
    'entry_path', 'label', 'preference_screen_key')


def _content_insert(db, values):
    names = ', '.join(f'c{position}{name}' for position, name in enumerate(FTS_COLUMNS))
    row = [values.get(name) for name in FTS_COLUMNS]
    db.execute(f'INSERT INTO prefs_index_content (docid, {names}) VALUES (NULL, {", ".join("?" * len(row))})', row)


def make_google_db(path):
    db = sqlite3.connect(path)
    # The FTS4 shadow table as SQLite creates it, so the test needs no FTS4 module.
    db.execute('CREATE TABLE prefs_index_content(docid INTEGER PRIMARY KEY, '
               + ', '.join(f'c{position}{name}' for position, name in enumerate(FTS_COLUMNS)) + ')')
    db.execute('CREATE TABLE saved_queries(query VARCHAR(64) NOT NULL, timestamp INTEGER, data_key VARCHAR(64))')
    _content_insert(db, {'data_title': 'Example title', 'package': 'com.example.settings',
                         'data_key_reference': 'example_key'})
    # Two index rows for one key, whose titles and packages sort in opposite orders.
    _content_insert(db, {'data_title': 'First title', 'package': 'com.example.b',
                         'data_key_reference': 'shared_key'})
    _content_insert(db, {'data_title': 'Second title', 'package': 'com.example.a',
                         'data_key_reference': 'shared_key'})
    db.executemany('INSERT INTO saved_queries VALUES (?, ?, ?)', [
        ('example one', 1700000000000, 'example_key'),
        ('example two', 1700000060000, 'shared_key'),
        ('example three', 1700000120000, 'missing_key'),
        ('example four', 1700000180000, None),
    ])
    db.commit()
    db.close()


def make_samsung_db(path):
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE prefs_index(data_title, package, data_key_reference)')
    db.execute('CREATE TABLE saved_queries(query VARCHAR(64) NOT NULL, type INTEGER, timestamp INTEGER, '
               'locale VARCHAR(64) NOT NULL)')
    db.execute("INSERT INTO saved_queries VALUES ('example five', 1, 1700000240000, 'en_GB')")
    db.commit()
    db.close()


class SettingsSearchDataKey(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def run_module(self, relative, maker):
        path = self.root.joinpath(*relative.split('/'))
        path.parent.mkdir(parents=True)
        maker(str(path))
        context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                  get_relative_path=lambda p: str(p).replace(str(self.root), ''))
        return module.get_settingsSearch.__wrapped__(context), str(path)

    def test_google_schema_gives_data_key_and_title_with_its_package(self):
        (headers, rows, source), path = self.run_module(
            'data/data/com.google.android.settings.intelligence/databases/search_index.db', make_google_db)
        self.assertEqual(headers, (('Timestamp', 'datetime'), 'Query', 'Data Key',
                                   'Title and Package (prefs_index)', 'Android User'))
        self.assertEqual([row[:4] for row in rows], [
            ('2023-11-14 22:13:20', 'example one', 'example_key', 'Example title [com.example.settings]'),
            ('2023-11-14 22:14:20', 'example two', 'shared_key',
             'First title [com.example.b] | Second title [com.example.a]'),
            ('2023-11-14 22:15:20', 'example three', 'missing_key', None),
            ('2023-11-14 22:16:20', 'example four', None, None),
        ])
        self.assertEqual(source, path)

    def test_samsung_schema_leaves_data_key_title_and_package_empty(self):
        (_headers, rows, _source), _path = self.run_module(
            'data/data/com.android.settings.intelligence/databases/search_index.db', make_samsung_db)
        self.assertEqual([row[:4] for row in rows], [('2023-11-14 22:17:20', 'example five', None, None)])

    def test_content_columns_are_found_by_name_not_position(self):
        def shifted(path):
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE prefs_index_content(docid INTEGER PRIMARY KEY, c0data_title, '
                       'c1data_key_reference, c2package)')
            db.execute('CREATE TABLE saved_queries(query, timestamp, data_key)')
            db.execute("INSERT INTO prefs_index_content VALUES (1, 'Title', 'k', 'com.example.moved')")
            db.execute("INSERT INTO saved_queries VALUES ('q', 1700000000000, 'k')")
            db.commit()
            db.close()
        (_headers, rows, _source), _path = self.run_module(
            'data/data/com.google.android.settings.intelligence/databases/search_index.db', shifted)
        self.assertEqual([row[:4] for row in rows], [('2023-11-14 22:13:20', 'q', 'k', 'Title [com.example.moved]')])


if __name__ == '__main__':
    unittest.main()
