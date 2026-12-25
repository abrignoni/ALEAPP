"""LINE messages take their side from from_mid, as the app does, and not from the status column.

The table has the columns the artifact reads; every value is made up."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import line

OWN = 'u-own'
# id, chat_id, from_mid, content, status, type
ROWS = [
    (1, OWN, None, None, 3, 33),
    (2, 'u-other', None, 'sent', 3, 1),
    (3, 'u-other', 'u-other', 'received', 3, 1),
    (4, 'u-other', '', 'failed', 4, 1),
    (5, 'c-group', OWN, 'sent from own id', 3, 1),
    (6, 'c-group', 'u-member', 'group message', 3, 1),
    (7, 'c-group', None, 'someone left', 3, 3),
    (8, 'c-group', None, None, 99, 5),
    (9, 'c-group', None, 'group call ended', 3, 4),
]


class LineMessageDirection(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        root = pathlib.Path(self.tmp.name)
        path = root / 'data/data/jp.naver.line.android/databases/naver_line'
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        db.executescript("""
            CREATE TABLE chat_history (id INTEGER PRIMARY KEY, chat_id TEXT, from_mid TEXT, content TEXT,
                created_time TEXT, status INTEGER, type INTEGER, attachement_type INTEGER, attachement_local_uri TEXT);
            CREATE TABLE membership (id TEXT, m_id TEXT);
            INSERT INTO membership VALUES ('c-group', 'u-member'), ('c-group', 'u-second');
        """)
        db.executemany("INSERT INTO chat_history VALUES (?, ?, ?, ?, '1700000000000', ?, ?, 0, NULL)", ROWS)
        db.commit()
        db.close()
        context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(root).as_posix())
        headers, rows, _ = line.get_line_messages.__wrapped__(context)
        self.names = [header[0] if isinstance(header, tuple) else header for header in headers]
        self.rows = [dict(zip(self.names, row)) for row in rows]

    def tearDown(self):
        self.tmp.cleanup()

    def column(self, name):
        return [row[name] for row in self.rows]

    def test_side_comes_from_the_sender(self):
        self.assertEqual(self.column('Direction'), ['', 'Outgoing', 'Incoming', 'Outgoing', 'Outgoing', 'Incoming',
                                                    '', 'Outgoing', ''])

    def test_group_members_are_shown_on_sent_messages_only(self):
        members = [set(value.split(',')) if value else None for value in self.column('To ID')]
        group = {'u-member', 'u-second'}
        self.assertEqual(members, [None, None, None, None, group, None, None, group, None])

    def test_status_is_the_state_of_the_message(self):
        self.assertEqual(self.column('Status'),
                         ['Fixed (3)', 'Fixed (3)', 'Fixed (3)', 'Failed (4)', 'Fixed (3)',
                          'Fixed (3)', 'Fixed (3)', 99, 'Fixed (3)'])

    def test_view_labels_sent_messages_as_the_local_users(self):
        view = line.__artifacts_v2__['get_line_messages']['data_views']['conversation']
        self.assertEqual((view['directionSentValue'], view['senderColumn'], view['sentMessageStaticLabel']),
                         ('Outgoing', 'From ID', 'Local User'))


if __name__ == '__main__':
    unittest.main()
