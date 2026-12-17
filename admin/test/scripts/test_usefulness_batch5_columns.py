"""A column naming the store appears only when rows come from more than one store."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
# pylint: disable=wrong-import-position
from scripts.artifacts import auroraStore, avastCleanup, avesGallery, BashHistory
from scripts.artifacts.battery_usage_v9 import get_app_usage_events

ACCOUNT = ('CREATE TABLE account (addedAt INTEGER, email TEXT, displayName TEXT, type TEXT, '
           'isDefault INTEGER, authViaMicroG INTEGER, id TEXT)')
EVENTS = ('CREATE TABLE AppUsageEventEntity (timestamp INTEGER, appUsageEventType INTEGER, '
          'packageName TEXT, taskRootPackageName TEXT, uid INTEGER, userId INTEGER, '
          'instanceId INTEGER)')


def context(root, paths):
    return SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                           get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))


def database(root, relative, schema, row):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute(schema)
    db.execute(f'INSERT INTO {schema.split()[2]} VALUES ({",".join("?" * len(row))})', row)
    db.commit()
    db.close()
    return path


def history(root, relative, text):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    return path


class NameStoreTest(unittest.TestCase):
    def test_helper_is_the_same_in_every_module(self):
        rows = [('a', 'data/user/0/x/db'), ('b', 'data/user/10/x/db')]
        for module in (auroraStore, avastCleanup, avesGallery, BashHistory):
            with self.subTest(module=module.__name__):
                headers, out = module._name_store(('Value', 'Source File'), rows)  # pylint: disable=protected-access
                self.assertEqual(headers, ('Value', 'Android User'))
                self.assertEqual(out, [('a', '0'), ('b', '10')])
                headers, out = module._name_store(('Value', 'Source File'), rows[:1])  # pylint: disable=protected-access
                self.assertEqual((headers, out), (('Value',), [('a',)]))
                same_user = [('a', 'data/user/0/x/db'), ('b', 'backup/x/db')]
                headers, out = module._name_store(('Value', 'Source File'), same_user)  # pylint: disable=protected-access
                self.assertEqual((headers, out), (('Value', 'Source File'), same_user))

    def test_aurora_accounts_by_user(self):
        row = (1700000000000, 'shape@example.invalid', 'Name', 'ANONYMOUS', 1, 0, 'id')
        with tempfile.TemporaryDirectory() as root:
            first = database(root, 'data/user/0/com.aurora.store/databases/aurora_database', ACCOUNT, row)
            second = database(root, 'data/user/10/com.aurora.store/databases/aurora_database', ACCOUNT, row)
            headers, rows, _ = auroraStore.aurora_store_accounts.__wrapped__(context(root, [first, second]))
            self.assertEqual(headers[-1], 'Android User')
            self.assertEqual(sorted(r[-1] for r in rows), ['0', '10'])
            headers, rows, _ = auroraStore.aurora_store_accounts.__wrapped__(context(root, [first]))
            self.assertNotIn('Source File', headers)
            self.assertNotIn('Android User', headers)
            self.assertEqual(len(rows[0]), len(headers))

    def test_bash_history_by_user(self):
        with tempfile.TemporaryDirectory() as root:
            first = history(root, 'data/data/com.termux/files/home/.bash_history', 'ls\n')
            second = history(root, 'data/user/10/com.termux/files/home/.bash_history', 'pwd\n')
            headers, rows, _ = BashHistory.bashHistory.__wrapped__(context(root, [first, second]))
            self.assertEqual(headers, ('Entry Order', 'Command', 'Android User'))
            self.assertEqual(rows, [(1, 'ls\n', '0'), (1, 'pwd\n', '10')])

    def test_empty_history_is_not_named_as_a_source(self):
        with tempfile.TemporaryDirectory() as root:
            first = history(root, 'data/data/com.termux/files/home/.bash_history', 'ls\n')
            empty = history(root, 'data/user/10/com.termux/files/home/.bash_history', '')
            headers, rows, sources = BashHistory.bashHistory.__wrapped__(context(root, [first, empty]))
            self.assertEqual(headers, ('Entry Order', 'Command'))
            self.assertEqual(rows, [(1, 'ls\n')])
            self.assertEqual(sources.splitlines(), ['data/data/com.termux/files/home/.bash_history'])


class BatteryV9StoreColumnTest(unittest.TestCase):
    def run_events(self, root, relatives):
        paths = [database(root, relative, EVENTS, (1700000000000, 1, 'p', 'p', 10001, user, 1))
                 for relative, user in relatives]
        return get_app_usage_events.__wrapped__(context(root, paths))

    def test_users_name_the_databases(self):
        with tempfile.TemporaryDirectory() as root:
            headers, rows, _ = self.run_events(root, [
                ('data/user_de/0/com.android.settings/databases/battery-usage-db-v11', 10),
                ('data/user_de/10/com.android.settings/databases/battery-usage-db-v11', 0)])
            self.assertEqual(headers[-1], 'Android User')
            # userId is the event's, the last column is the database's user.
            self.assertEqual(sorted((r[5], r[-1]) for r in rows), [(0, '10'), (10, '0')])

    def test_one_user_with_two_databases_keeps_source_file(self):
        with tempfile.TemporaryDirectory() as root:
            headers, rows, _ = self.run_events(root, [
                ('data/user_de/0/com.android.settings/databases/battery-usage-db-v10', 0),
                ('data/user_de/0/com.android.settings/databases/battery-usage-db-v11', 0)])
            self.assertEqual(headers[-1], 'Source File')
            self.assertEqual(len({r[-1] for r in rows}), 2)

    def test_one_database_has_no_store_column(self):
        with tempfile.TemporaryDirectory() as root:
            headers, rows, _ = self.run_events(root, [
                ('data/user_de/0/com.android.settings/databases/battery-usage-db-v11', 0)])
            self.assertNotIn('Source File', headers)
            self.assertNotIn('Android User', headers)
            self.assertEqual(len(rows[0]), len(headers))


if __name__ == '__main__':
    unittest.main()
