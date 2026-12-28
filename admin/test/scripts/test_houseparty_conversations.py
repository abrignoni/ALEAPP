"""Houseparty - Conversations: thread rows and the lastMessageSender link."""

import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from scripts.artifacts import houseparty as module  # noqa: E402


def _table(names, rows):
    return {
        'column_names': names,
        'columns': {j: [row[j] for row in rows] for j in range(len(names))},
        'row_count': len(rows),
    }


PUBLIC = _table(['id', 'userName', 'fullName'], [
    ('acct-a', 'user_a', 'Full A'),
    ('acct-b', '', 'Full B'),
    ('acct-c', '', ''),
])

CONV_NAMES = ['id', 'type', 'lastMessageContent', 'lastMessageSender', 'sentAt',
              'isArchived', 'isLatestMessageFacemail', 'hasUnreadContent']


def _run(conversations):
    tables = {'class_RealmPublicUser': PUBLIC,
              'class_RealmConversation': _table(CONV_NAMES, conversations)}
    with mock.patch.object(module, '_stores', return_value=[('store.realm', tables)]):
        return module.housepartyConversations.__wrapped__(None)


class ConversationTests(unittest.TestCase):
    def test_columns_and_flags(self):
        headers, rows, source = _run([
            ('conv-1', 0, 'text one', 0, '2020-01-02 03:04:05 UTC', True, False, True),
        ])
        self.assertEqual(headers[0], ('Last Message At', 'datetime'))
        self.assertEqual(len(headers), len(rows[0]))
        row = rows[0]
        self.assertEqual(row[0].isoformat(), '2020-01-02T03:04:05+00:00')
        self.assertEqual(row[1:], ('conv-1', 'user_a', 'text one', True, True, False, 0))
        self.assertEqual(source, 'store.realm')

    def test_sender_falls_back_to_full_name_then_id(self):
        _, rows, _ = _run([
            ('c1', 0, 'x', 1, '', False, False, False),
            ('c2', 0, 'y', 2, '', False, False, False),
        ])
        self.assertEqual([r[2] for r in rows], ['Full B', 'acct-c'])

    def test_null_or_out_of_range_link_gives_empty_sender(self):
        _, rows, _ = _run([
            ('c1', 0, 'x', None, '', False, False, False),
            ('c2', 0, 'y', 9, '', False, False, False),
        ])
        self.assertEqual([r[2] for r in rows], ['', ''])
        self.assertEqual(rows[0][0], '')

    def test_no_conversation_rows_gives_no_source(self):
        _, rows, source = _run([])
        self.assertEqual(rows, [])
        self.assertEqual(source, '')


if __name__ == '__main__':
    unittest.main()
