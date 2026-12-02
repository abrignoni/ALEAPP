"""Time-zone fields can be present under several Samsung log keys."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import swellbeing
from scripts.artifacts.swellbeing import samsung_wellbeing_timezone


class SamsungTimezoneTest(unittest.TestCase):
    def test_logged_fields_and_empty_previous_zone(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'dwbCommon.db'
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE Logging(timeStamp INTEGER, key TEXT, value TEXT)')
            db.executemany('INSERT INTO Logging VALUES(1000000000000, ?, ?)', [
                ('DWB', 'prevTimezone(  ), newTimezone( UTC ), now( 1 )'),
                ('UsageDataManager::timeZoneChanged()', 'prevTimezone(UTC), newTimezone(Asia/Tokyo)'),
                ('DWB', 'unrelated: newTimezone(UTC)'),
                ('DWB', 'prevTimezone(UTC), newTimezone(broken'),
            ])
            db.commit()
            db.close()
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_relative_path=lambda _: 'data/data/example/databases/dwbCommon.db')
            _, rows, _ = samsung_wellbeing_timezone.__wrapped__(context)
            self.assertCountEqual([(r[1], r[2], r[3]) for r in rows], [
                ('', 'UTC', 'DWB'), ('UTC', 'Asia/Tokyo', 'UsageDataManager::timeZoneChanged()'),
            ])

    def test_differing_views_users_and_damaged_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            paths = []
            for view, zones in [('data/data', ['UTC', 'Europe/Paris']),
                                ('data/user/0', ['UTC', 'Asia/Tokyo']),
                                ('data/user/10', ['UTC']), ('data/user/11', ['GMT'])]:
                path = root / view / 'com.samsung.android.forest/databases/dwbCommon.db'
                path.parent.mkdir(parents=True)
                with sqlite3.connect(path) as db:
                    db.execute('CREATE TABLE Logging(timeStamp INTEGER, key TEXT, value TEXT)')
                    db.executemany("INSERT INTO Logging VALUES (1000000000000, 'DWB', ?)",
                                   [(f'prevTimezone(), newTimezone({zone})',) for zone in zones])
                db.close()
                paths.append(str(path))
            context = SimpleNamespace(get_files_found=lambda: paths,
                                      get_relative_path=lambda p: Path(p).relative_to(root).as_posix())
            read = swellbeing.get_sqlite_db_records

            def read_until_damaged(path, query):
                yield from read(path, query)
                if path == paths[-1]:
                    raise sqlite3.DatabaseError('damaged next page')

            with patch.object(swellbeing, 'get_sqlite_db_records', read_until_damaged), \
                    patch.object(swellbeing, 'logfunc') as log:
                _, rows, _ = samsung_wellbeing_timezone.__wrapped__(context)
            self.assertCountEqual([(r[4], r[2]) for r in rows], [
                ('0', 'UTC'), ('0', 'Europe/Paris'), ('0', 'Asia/Tokyo'), ('10', 'UTC'), ('11', 'GMT')])
            self.assertIn(context.get_relative_path(paths[-1]), log.call_args.args[0])
            self.assertIn('damaged next page', log.call_args.args[0])
