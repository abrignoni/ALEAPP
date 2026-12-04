"""Facebook Messenger calls: Thread Participants names the call thread's members other than the account.

Built on create_fixture of test_messenger_evidence_scope (account 42, one call on thread 42, several copies
of msys_database_42), with a participants table added to every copy: the account and two other members,
one known as a contact and one by nickname only, and a row with no member id (not named), inserted in a
different order in the katana copy; a call with no thread key is not given the members of a row with no thread key.
Every value is invented.
"""
import fnmatch
import sqlite3
import tempfile
import unittest
from pathlib import Path

from admin.test.scripts.test_messenger_evidence_scope import create_fixture, run
from scripts.artifacts import FacebookMessenger as fb

MEMBERS = [(42, 42, None), (42, 43, None), (42, 44, 'Nick'), (42, None, 'No id')]


def add_participants(files, only=None):
    for path in files:
        if Path(path).name != 'msys_database_42' or (only and only not in str(path)):
            continue
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE participants(thread_key, contact_id, nickname)')
        rows = MEMBERS[::-1] if 'katana' in str(path) else MEMBERS
        db.executemany('INSERT INTO participants VALUES (?, ?, ?)', rows)
        db.execute("INSERT INTO contacts (id, name) VALUES (43, 'Anna')")
        db.commit()
        db.close()


class CallParticipants(unittest.TestCase):
    def test_the_path_pattern(self):
        patterns = fb.__artifacts_v2__['get_fb_msys_calls']['paths']
        for path, expected in (('/x/data/data/com.facebook.orca/databases/msys_database_42', True),
                               ('/x/data/user/10/com.facebook.katana/databases/msys_database_42-wal', True),
                               ('/x/data/data/com.facebook.orca/databases/threads_db2', False)):
            self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)

    def test_the_members_other_than_the_account_in_every_copy(self):
        with tempfile.TemporaryDirectory() as plain, tempfile.TemporaryDirectory() as folder:
            _, without = run(plain, create_fixture(plain), 'get_fb_msys_calls')
            files = create_fixture(folder)
            add_participants(files)
            headers, rows = run(folder, files, 'get_fb_msys_calls')
        members = headers.index('Thread Participants')
        self.assertEqual(headers[2:5], ['Party Name', 'Thread Participants', 'Call Direction'])
        # the copies still merge as they do without the table: the text does not depend on stored order
        self.assertEqual(len(rows), len(without))
        self.assertEqual({row[members] for row in rows}, {'Anna (43), Nick (44)'})

    def test_a_call_with_no_thread_key_names_no_members(self):
        with tempfile.TemporaryDirectory() as folder:
            files = create_fixture(folder)
            add_participants(files)
            for path in files:
                if Path(path).name == 'msys_database_42':
                    db = sqlite3.connect(path)
                    db.execute('UPDATE call_log SET thread_key = NULL')
                    db.execute("INSERT INTO participants VALUES (NULL, 45, 'Keyless')")
                    db.commit()
                    db.close()
            headers, rows = run(folder, files, 'get_fb_msys_calls')
        self.assertTrue(rows)
        self.assertEqual({row[headers.index('Thread Participants')] for row in rows}, {''})

    def test_without_participants_the_column_is_blank(self):
        with tempfile.TemporaryDirectory() as folder:
            headers, rows = run(folder, create_fixture(folder), 'get_fb_msys_calls')
        self.assertEqual({row[headers.index('Thread Participants')] for row in rows}, {''})


if __name__ == '__main__':
    unittest.main()
