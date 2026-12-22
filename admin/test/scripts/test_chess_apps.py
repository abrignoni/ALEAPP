"""Chess.com and Chess With Friends: every Android user, sidecars, odd values, damaged databases."""
import datetime
import os
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import (ChessComAccount, ChessComFriends, ChessComGames,  # pylint: disable=wrong-import-position
                               ChessComMessages, ChessWithFriends)

STAMP = 1700000000
WHEN = datetime.datetime.fromtimestamp(STAMP, datetime.timezone.utc)
USERS = (('data/data', '0', 'ann'), ('data/user/10', '10', 'bob'))


class ChessTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def run_artifact(self, function, files):
        context = SimpleNamespace(get_files_found=lambda: [str(path) for path in files],
                                  get_relative_path=lambda path: str(pathlib.Path(path).relative_to(self.root)))
        with mock.patch.object(ChessComGames, 'logfunc'):
            headers, rows, source = function.__wrapped__(context)
        self.assertTrue(all(len(row) == len(headers) for row in rows))
        return rows, source.split('\n') if source else []

    def database(self, relative, statements):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        for statement in statements:
            db.execute(statement)
        db.commit()
        db.close()
        return path

    def chess_database(self, prefix, name):
        return self.database(f'{prefix}/com.chess/databases/chess-database', [
            'CREATE TABLE friends(id, username, first_name, last_name, last_login_date)',
            f"INSERT INTO friends VALUES (1, 'friend of {name}', 'f', 'l', {STAMP}), (2, 'odd', '', '', 'never'), "
            f"(3, 'far', '', '', {STAMP}000)",
            'CREATE TABLE messages(created_at, conversation_id, sender_username, content)',
            f"INSERT INTO messages VALUES ({STAMP}, 5, '{name}', 'hello')",
            'CREATE TABLE daily_games(game_start_time, timestamp, game_id, white_username, black_username, '
            'is_opponent_friend, result_message)',
            f"INSERT INTO daily_games VALUES ({STAMP}, {STAMP}, 1, '{name}', 'x', 1, 'won'), "
            f"({STAMP}, 0, 2, 'x', 'y', 0, '')"])

    def preferences(self, prefix, file_name, values):
        path = self.root / prefix / 'com.chess/shared_prefs' / file_name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('<map>' + ''.join(f'<string name="{name}">{value}</string>' for name, value in values)
                        + '</map>', encoding='utf-8')
        return path

    def test_every_user_is_read_and_sidecars_are_not_opened(self):
        files = []
        for prefix, _user, name in USERS:
            database = self.chess_database(prefix, name)
            for suffix in ('-wal', '-shm', '-journal'):
                sidecar = self.root / 'unopened' / prefix / f'chess-database{suffix}'
                sidecar.parent.mkdir(parents=True, exist_ok=True)
                sidecar.write_bytes(os.urandom(64))
                files.append(sidecar)
            files.append(database)
        rows, sources = self.run_artifact(ChessComFriends.get_ChessComFriends, files)
        # a value past the range of seconds is not read as another unit
        self.assertEqual(rows, [row for user, name in (('0', 'ann'), ('10', 'bob')) for row in (
            (1, f'friend of {name}', 'f', 'l', WHEN, user), (2, 'odd', '', '', 'never', user),
            (3, 'far', '', '', STAMP * 1000, user))])
        self.assertEqual(len(sources), 2)
        rows, _ = self.run_artifact(ChessComMessages.get_ChessComMessages, files)
        self.assertEqual(rows, [(WHEN, 5, 'ann', 'hello', '0'), (WHEN, 5, 'bob', 'hello', '10')])

    def test_games_use_the_name_of_the_same_user(self):
        files = [self.chess_database(prefix, name) for prefix, _user, name in USERS]
        files.append(self.preferences('data/data', ChessComGames.SESSION, [('pref_username', 'ann')]))
        rows, _ = self.run_artifact(ChessComGames.get_ChessComGames, files)
        self.assertEqual([(row[2], row[3], row[-1]) for row in rows], [(1, 'ann', '0'), (2, 'x', '10'), (1, 'bob', '10')])

    def test_two_rollback_snapshots_keep_their_own_games(self):
        files = []
        for number, name in ((1, 'ann'), (2, 'bob')):
            prefix = f'data/misc_ce/0/rollback/{number}'
            files += [self.chess_database(prefix, name),
                      self.preferences(prefix, ChessComGames.SESSION, [('pref_username', name)])]
        rows, _ = self.run_artifact(ChessComGames.get_ChessComGames, files)
        self.assertEqual([row[3] for row in rows], ['ann', 'bob'])

    def test_a_damaged_database_does_not_stop_the_others(self):
        damaged = self.root / 'data/data/com.chess/databases/chess-database'
        damaged.parent.mkdir(parents=True)
        damaged.write_bytes(b'SQLite format 3\x00' + b'\xff' * 5000)
        rows, _ = self.run_artifact(ChessComMessages.get_ChessComMessages,
                                    [damaged, self.chess_database('data/user/10', 'bob')])
        self.assertEqual([row[2] for row in rows], ['bob'])

    def test_account_fields_of_each_user(self):
        files = [self.preferences(prefix, ChessComGames.SESSION,
                                  [('pref_username', name), ('pref_member_since', since), ('other', 'x')])
                 for (prefix, _user, name), since in zip(USERS, (STAMP, 'unknown'))]
        files.append(self.preferences('data/data', 'com.chess.app.login_credentials.xml',
                                      [('pref_username_or_email', 'a&b')]))
        files.insert(0, self.root / 'data/user/11/com.chess/shared_prefs' / ChessComGames.SESSION)  # not staged
        rows, sources = self.run_artifact(ChessComAccount.get_ChessComAccount, files)
        self.assertEqual(rows, [('pref_username_or_email', 'a&b', '0'), ('pref_username', 'ann', '0'),
                                ('pref_member_since', '2023-11-14 22:13:20+00:00', '0'),
                                ('pref_username', 'bob', '10'), ('pref_member_since', 'unknown', '10')])
        self.assertEqual(len(sources), 4)

    def test_a_message_without_its_users_row_is_kept(self):
        path = self.database('data/user/10/com.zynga.chess.googleplay/db/wf_database.sqlite', [
            'CREATE TABLE users(user_id, name, email_address)', "INSERT INTO users VALUES (1, 'ann', 'mail')",
            'CREATE TABLE chat_messages(chat_message_id, user_id, message, created_at)',
            "INSERT INTO chat_messages VALUES (1, 1, 'one', 1), (2, 7, 'two', 2)"])
        rows, _ = self.run_artifact(ChessWithFriends.get_ChessWithFriends, [path])
        self.assertEqual(rows, [(2, None, None, 'two', 2, '10'), (1, 'ann', 'mail', 'one', 1, '10')])


if __name__ == '__main__':
    unittest.main()
