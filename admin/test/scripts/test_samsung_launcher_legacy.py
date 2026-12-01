"""Samsung Launcher Items (launcher.db): rows from a made-up launcher.db.

The tables use the CREATE TABLE text of the Samsung launcher's launcher.db. Every value is
invented.
"""
import sqlite3
import sys
import tempfile
import unittest
import unittest.mock
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import samsungLauncher  # pylint: disable=wrong-import-position

FAVORITES = ('CREATE TABLE favorites (_id INTEGER PRIMARY KEY,title TEXT,container INTEGER,'
             'screen INTEGER,cellX INTEGER,cellY INTEGER,spanX INTEGER,spanY INTEGER,rank INTEGER '
             'NOT NULL DEFAULT 0,itemType INTEGER,intent TEXT,appWidgetId INTEGER NOT NULL DEFAULT '
             '-1,appWidgetProvider TEXT,iconPackage TEXT,iconResource TEXT,icon BLOB,modified '
             'INTEGER NOT NULL DEFAULT 0,restored INTEGER NOT NULL DEFAULT 0,profileId INTEGER '
             'DEFAULT 0,options INTEGER NOT NULL DEFAULT 0,color INTEGER NOT NULL DEFAULT -1,hidden '
             'INTEGER NOT NULL DEFAULT 0)')
APPS_TRAY = ('CREATE TABLE appsTray (_id INTEGER PRIMARY KEY,itemType INTEGER,componentName TEXT,'
             'title TEXT,container INTEGER,screen INTEGER,rank INTEGER,options INTEGER,color '
             'INTEGER,hidden INTEGER,restored INTEGER,profileId INTEGER DEFAULT 0,modified INTEGER '
             'NOT NULL DEFAULT 0)')
INTENT = ('#Intent;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;'
          'launchFlags=0x10200000;component=com.example.app/.Main;end')
T0 = 1767225600000  # 2026-01-01 00:00:00 UTC, in milliseconds


class SamsungLauncherLegacyTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name, 'data', 'data', 'com.sec.android.app.launcher', 'databases',
                       'launcher.db')
        self.db.parent.mkdir(parents=True)
        con = sqlite3.connect(self.db)
        con.execute(FAVORITES)
        con.execute(APPS_TRAY)
        con.executemany('INSERT INTO favorites (_id, title, container, screen, cellX, cellY, rank, '
                        'itemType, intent, appWidgetProvider, modified, hidden) '
                        'VALUES (?,?,?,?,?,?,?,?,?,?,?,?)', [
                            (1, 'Example', -100, 0, 1, 2, 0, 0, INTENT, None, T0, 0),
                            (2, 'Tools', -101, 0, 3, 0, 0, 2, None, None, T0, 0),
                            (3, 'Inside', 2, 0, 0, 0, 1, 0, INTENT, None, 0, 0),
                            (4, None, -100, 1, 0, 0, 0, 4, None, 'com.example.w/.Widget', T0, 0),
                            (5, 'Odd', 99, 0, 0, 0, 0, 50, None, None, T0, 0)])
        con.executemany('INSERT INTO appsTray (_id, itemType, componentName, title, container, '
                        'screen, rank, hidden, modified) VALUES (?,?,?,?,?,?,?,?,?)', [
                            (10, 0, 'com.example.game/.Main', 'Game', -102, 0, 0, 4 | 2, T0 + 1000),
                            (11, 2, None, 'Folder A', -102, 0, 1, 0, T0)])
        con.commit()
        con.close()

    def tearDown(self):
        self.temp.cleanup()

    def rows(self):
        context = SimpleNamespace(get_files_found=lambda: [str(self.db)], get_relative_path=str)
        headers, rows, source = samsungLauncher.samsungLauncherLegacyItems.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(source, str(self.db))
        return {(r[names.index('Table')], r[names.index('Title')]): dict(zip(names, r))
                for r in rows}

    def test_codes_are_named_from_the_launcher_constants(self):
        rows = self.rows()
        example = rows[('favorites', 'Example')]
        self.assertEqual(example['Modified'], datetime(2026, 1, 1, tzinfo=timezone.utc))
        self.assertEqual(example['Component'], 'com.example.app/.Main')
        self.assertEqual(example['Item Type'], 'Application (0)')
        self.assertEqual(example['Container'], 'Desktop (-100)')
        self.assertEqual((example['Cell X'], example['Cell Y']), (1, 2))
        self.assertEqual(rows[('favorites', 'Tools')]['Container'], 'Hotseat (-101)')
        self.assertEqual(rows[('favorites', '')]['Item Type'], 'App widget (4)')
        self.assertEqual(rows[('favorites', '')]['Widget Provider'], 'com.example.w/.Widget')

    def test_a_folder_child_names_its_folder(self):
        self.assertEqual(self.rows()[('favorites', 'Inside')]['Container'], 'Folder Tools (2)')

    def test_unknown_values_are_shown_as_stored(self):
        odd = self.rows()[('favorites', 'Odd')]
        self.assertEqual((odd['Item Type'], odd['Container']), (50, 99))

    def test_modified_zero_is_blank(self):
        self.assertEqual(self.rows()[('favorites', 'Inside')]['Modified'], '')

    def test_apps_tray_rows_and_hidden_flags(self):
        game = self.rows()[('appsTray', 'Game')]
        self.assertEqual(game['Component'], 'com.example.game/.Main')
        self.assertEqual(game['Container'], 'Apps (-102)')
        self.assertEqual(game['Hidden'], 'Hidden by user, by game (6)')
        self.assertEqual(game['Cell X'], '')

    def test_android_user_is_read_from_the_path(self):
        self.assertEqual({r['Android User'] for r in self.rows().values()}, {'0'})

    def test_a_database_without_the_tables_gives_no_rows(self):
        con = sqlite3.connect(self.db)
        con.execute('DROP TABLE favorites')
        con.execute('DROP TABLE appsTray')
        con.commit()
        con.close()
        with unittest.mock.patch.object(samsungLauncher, 'logfunc') as log:
            self.assertEqual(self.rows(), {})
        self.assertEqual(sum('has no' in str(c) for c in log.call_args_list), 2)


if __name__ == '__main__':
    unittest.main()
