"""My Files Operation History names the Secure Folder user when a Windows seeker stages the
database with backslashes. The folder layout is Android's; the case folder is invented."""
import unittest

from scripts.artifacts import smyfilesOpHistory as module


class MyFilesHistoryWindowsUserTests(unittest.TestCase):

    def test_the_secure_folder_user_on_a_backslash_staged_path(self):
        staged = ('C:\\case\\data\\Dump\\data\\user\\150\\com.sec.android.app.myfiles\\databases\\'
                  'OperationHistory.db')
        self.assertEqual(module.get_user(staged), '150')


if __name__ == '__main__':
    unittest.main()
