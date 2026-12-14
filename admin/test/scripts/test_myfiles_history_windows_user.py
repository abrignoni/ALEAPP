"""My Files Operation History names the Android user whose storage holds each database, for the
main user, a second user and a Secure Folder user, with slashes or with the backslashes a Windows
seeker stages. The folder layout is Android's; the case folders and the rows are invented."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from scripts.artifacts import smyfilesOpHistory as module

DATABASE = 'com.sec.android.app.myfiles/databases/OperationHistory.db'
USERS = {'Dump/data/data/': '0', 'Dump/data/user/10/': '10', 'Dump/data/user/150/': '150'}


class MyFilesHistoryUserTests(unittest.TestCase):

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        # A case folder that itself looks like Android user storage must not name the user.
        self.data = Path(folder.name) / 'user/123/case/data'
        self.paths = {}
        for number, relative in enumerate(USERS):
            path = self.data / relative / DATABASE
            path.parent.mkdir(parents=True)
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE operation_history (id, path, date, type, items, folders, page)')
            db.execute('INSERT INTO operation_history VALUES (1, NULL, ?, 1, ?, 0, 1)', ('date', number))
            db.commit()
            db.close()
            self.paths[str(path)] = relative + DATABASE

    def accounts(self, separator):
        context = mock.Mock()
        context.get_files_found.return_value = list(self.paths)
        context.get_relative_path.side_effect = lambda path: self.paths[path].replace('/', separator)
        with mock.patch.object(module.aG, 'versionf', '11'):
            headers, rows, _source = module.get_smyfiles_OpHistory.__wrapped__(context)
        self.assertEqual(headers[0], 'Account')
        return [row[0] for row in rows]

    def test_the_user_of_each_database(self):
        for separator in ('/', '\\'):
            with self.subTest(separator=separator):
                self.assertEqual(self.accounts(separator), ['0', '10', '150'])


if __name__ == '__main__':
    unittest.main()
