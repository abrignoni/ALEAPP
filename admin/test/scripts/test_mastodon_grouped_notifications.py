"""Mastodon: grouped notifications and accounts.db, the layout the app writes since September 2024.
Tables follow the app's CREATE TABLE statements; every value is made up."""
import json
import os
import sqlite3
import tempfile
import unittest
from contextlib import closing
from types import SimpleNamespace

from scripts.artifacts import mastodon

_SCHEMA = '''
CREATE TABLE notifications_{0} (id VARCHAR(100) NOT NULL PRIMARY KEY, json TEXT NOT NULL,
    flags INTEGER NOT NULL DEFAULT 0, type INTEGER NOT NULL, time INTEGER NOT NULL, max_id VARCHAR(25) NOT NULL);
CREATE TABLE notifications_accounts_{0} (id VARCHAR(25) NOT NULL PRIMARY KEY, json TEXT NOT NULL);
CREATE TABLE notifications_statuses_{0} (id VARCHAR(25) NOT NULL PRIMARY KEY, json TEXT NOT NULL);
'''


def _group(key, kind, accounts, count=1, status=None):
    return {'group_key': key, 'type': kind, 'notifications_count': count, 'sample_account_ids': accounts,
            'status_id': status, 'latest_page_notification_at': '2026-01-02T03:04:05.678Z'}


class GroupedNotifications(unittest.TestCase):

    def _run(self, artifact, name, build):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'data/data/org.joinmastodon.android/databases', name)
            os.makedirs(os.path.dirname(path))
            with closing(sqlite3.connect(path)) as db:
                build(db)
                db.commit()
            context = SimpleNamespace(get_files_found=lambda: [path],
                                      get_relative_path=lambda p: os.path.relpath(p, folder))
            headers, rows, source = artifact.__wrapped__(context)
            self.assertEqual(source, path)
        names = [header if isinstance(header, str) else header[0] for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_groups_are_joined_to_their_accounts_and_post(self):
        def build(db):
            for suffix in ('all', 'mentions'):
                db.executescript(_SCHEMA.format(suffix))
            groups = [(_group('favourite-9', 'favourite', ['1', '2'], 5, '9'), 4), (_group('g2', 'poll', ['7']), 5)]
            db.executemany('INSERT INTO notifications_all VALUES (?,?,0,?,0,?)',
                           [(group['group_key'], json.dumps(group), number, '1') for group, number in groups])
            db.executemany('INSERT INTO notifications_accounts_all VALUES (?,?)',
                           [('1', '{"acct": "one"}'), ('2', '{"acct": "two@far.example"}')])
            db.execute('INSERT INTO notifications_statuses_all VALUES (?,?)', ('9', json.dumps(
                {'url': 'https://x.example/9', 'content': '<p>hi</p>', 'visibility': 'public',
                 'created_at': '2026-01-01T00:00:00Z'})))
            mentions = [_group('favourite-9', 'favourite', ['1']), _group('m1', 'mention', ['3'])]
            db.executemany('INSERT INTO notifications_mentions VALUES (?,?,0,2,0,?)',
                           [(group['group_key'], json.dumps(group), '1') for group in mentions])
            db.execute('INSERT INTO notifications_accounts_mentions VALUES (?,?)', ('3', '{"acct": "three"}'))

        favorite, poll, mention = self._run(mastodon.get_mastodon_notifications, 'x.db', build)
        self.assertEqual((favorite['Notification From'], favorite['Notifications In Group'],
                          favorite['Notification Type Interpretation'], favorite['Text Content'],
                          favorite['Reference URL'], favorite['Visibility']),
                         ('one, two@far.example', 5, 'Favorite', 'hi', 'https://x.example/9', 'public'))
        self.assertEqual(favorite['Notification Created Timestamp'].isoformat(), '2026-01-02T03:04:05.678000+00:00')
        self.assertEqual(favorite['Status Created Timestamp'].isoformat(), '2026-01-01T00:00:00+00:00')
        self.assertEqual((poll['Notification From'], poll['Notification Type Interpretation'], poll['Text Content']),
                         ('7', 'poll', None))
        self.assertEqual((mention['ID'], mention['Notification From']), ('m1', 'three'))

    def test_accounts_db(self):
        def build(db):
            db.execute('CREATE TABLE accounts (id text PRIMARY KEY, domain text, account_obj text, token text, '
                       'application text, info_last_updated bigint, flags bigint, push_keys text, '
                       'push_subscription text, legacy_filters text DEFAULT NULL, push_id text, '
                       'activation_info text, preferences text)')
            db.execute('INSERT INTO accounts (id, domain, account_obj, token, info_last_updated, push_subscription, '
                       'legacy_filters) VALUES (?,?,?,?,?,?,?)',
                       ('x_1', 'x.example', '{"acct": "me", "id": "1", "note": "<p>bio</p>", "bot": false}',
                        '{"access_token": "SECRET", "created_at": 1700000000}', 1700000100123,
                        '{"alerts": {"mention": true}}', '{"filters": [], "updated": 1700000200456}'))
            db.execute("INSERT INTO accounts (id, domain) VALUES ('y_2', 'y.example')")

        first, second = self._run(mastodon.get_mastodon_accounts, 'accounts.db', build)
        self.assertEqual([first[name].isoformat() for name in ('Token Created', 'Account Info Updated', 'Filters Updated')],
                         ['2023-11-14T22:13:20+00:00', '2023-11-14T22:15:00.123000+00:00',
                          '2023-11-14T22:16:40.456000+00:00'])
        self.assertEqual((first['Account (acct)'], first['Instance Domain'], first['Bio'], first['Mention Alerts'],
                          first['Is Bot']), ('me', 'x.example', 'bio', 'True', 'False'))
        self.assertNotIn('SECRET', str(first))
        self.assertEqual((second['Instance Domain'], second['Account (acct)']), ('y.example', ''))


if __name__ == '__main__':
    unittest.main()
