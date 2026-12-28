"""Google apps Chime notifications: rows from made-up threads.notifications.db files.

The threads, accounts and gnp_accounts tables use the CREATE TABLE text the library writes.
Every value is invented.
"""
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import googleChimeNotifications as mod

THREADS = ('CREATE TABLE threads(_id INTEGER PRIMARY KEY,thread_id TEXT UNIQUE NOT NULL,read_state INTEGER '
           'NOT NULL DEFAULT(0),count_behavior INTEGER NOT NULL DEFAULT(0),system_tray_behavior INTEGER NOT '
           'NULL DEFAULT(0),last_updated__version INTEGER NOT NULL DEFAULT(0),last_notification_version '
           'INTEGER NOT NULL DEFAULT(0),creation_id INTEGER NOT NULL DEFAULT(0),notification_metadata BLOB,'
           'actions BLOB,rendered_message BLOB,payload_type TEXT,payload BLOB,update_thread_state_token TEXT,'
           'group_id TEXT,expiration_timestamp INTEGER NOT NULL DEFAULT(0),thread_stored_timestamp INTEGER '
           'NOT NULL DEFAULT(0),locally_removed INTEGER NOT NULL DEFAULT(0),storage_mode INTEGER NOT NULL '
           'DEFAULT(0),reference INTEGER NOT NULL DEFAULT(0),deletion_status INTEGER NOT NULL DEFAULT(0))')
OLD_THREADS = THREADS.replace(',deletion_status INTEGER NOT NULL DEFAULT(0)', '')
ACCOUNTS = ('CREATE TABLE accounts(_id INTEGER PRIMARY KEY,account_name TEXT UNIQUE NOT NULL,'
            'obfuscated_gaia_id TEXT,sync_version INTEGER NOT NULL DEFAULT(0))')
GNP = ('CREATE TABLE "gnp_accounts" (id INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL, account_specific_id TEXT, '
       'account_type INTEGER, registration_status INTEGER NOT NULL)')
APP = 'data/data/com.google.android.youtube/databases/'


def field(number, value):
    if isinstance(value, int):
        out, tag = bytearray(), number << 3
        for part in (tag, value):
            while True:
                byte = part & 0x7F
                part >>= 7
                out.append(byte | (0x80 if part else 0))
                if not part:
                    break
        return bytes(out)
    data = value.encode() if isinstance(value, str) else value
    return bytes([number << 3 | 2, len(data)]) + data


def message(title='T', text='X', usec=1700000000123456, url=None):
    out = field(1, title) + field(2, text) + field(3, field(1, 'https://icon.invalid/i'))
    if usec is not None:
        out += field(5, usec)
    if url is not None:
        out += field(6, url)
    return out


class ChimeNotificationsTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def make(self, rel, schema, inserts):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute(schema)
        for sql, args in inserts:
            con.execute(sql, args)
        con.commit()
        con.close()
        return str(path)

    def threads(self, rel, rows, schema=THREADS):
        cols = 'thread_id, read_state, rendered_message, group_id, expiration_timestamp, thread_stored_timestamp'
        if schema == THREADS:
            cols += ', deletion_status'
        marks = ', '.join('?' * len(cols.split(', ')))
        return self.make(rel, schema, [(f'INSERT INTO threads ({cols}) VALUES ({marks})', r) for r in rows])

    def accounts(self, folder, name, old=False):
        if old:
            return self.make(folder + 'accounts.notifications.db', ACCOUNTS,
                             [('INSERT INTO accounts (_id, account_name) VALUES (1, ?)', (name,))])
        return self.make(folder + 'gnp_fcm_database', GNP,
                         [('INSERT INTO gnp_accounts VALUES (1, ?, 1, 1)', (name,))])

    @staticmethod
    def run_artifact(files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=str)
        return mod.googleChimeNotifications.__wrapped__(context)

    def row(self, read=1, deletion=1, url=None, stored=1700000005000, expires=0):
        return ('t1', read, message(url=url), 'grp', expires, stored, deletion)

    def test_fields_times_and_labels(self):
        files = [self.threads(APP + '1_threads.notifications.db',
                              [self.row(read=4, deletion=2, url='https://example.invalid/x',
                                        expires=1700003600000000)]),
                 self.accounts(APP, 'acct-new')]
        headers, rows, source = self.run_artifact(files)
        self.assertEqual(len(rows), 1)
        r = dict(zip([h[0] if isinstance(h, tuple) else h for h in headers], rows[0]))
        self.assertEqual(r['Notification Time'].timestamp(), 1700000000.123456)
        self.assertEqual(r['Stored Time'].timestamp(), 1700000005)
        self.assertEqual(r['Expiration Time'].timestamp(), 1700003600)
        self.assertEqual((r['App'], r['Account'], r['Table']), ('com.google.android.youtube', 'acct-new', 'threads'))
        self.assertEqual((r['Title'], r['Text'], r['Destination URL']), ('T', 'X', 'https://example.invalid/x'))
        self.assertEqual((r['Read State'], r['Deletion Status']), ('Read (4)', 'Deleted (2)'))
        self.assertEqual((r['Thread ID'], r['Group ID'], r['Android User']), ('t1', 'grp', '0'))
        self.assertEqual(source, files[0])

    def test_unset_and_unknown_values(self):
        files = [self.threads(APP + '1_threads.notifications.db', [self.row(read=7, stored=0)[:-1]], OLD_THREADS)]
        con = sqlite3.connect(files[0])
        con.execute('UPDATE threads SET rendered_message = ?', (message(usec=None),))
        con.commit()
        con.close()
        _, rows, _ = self.run_artifact(files)
        self.assertEqual(rows[0][:3], ('', '', ''))
        self.assertEqual(rows[0][4], 'Not resolved (1)')
        self.assertEqual((rows[0][8], rows[0][9], rows[0][10]), ('', '7', ''))

    def test_account_stores(self):
        other = 'data/data/com.google.android.apps.photos/databases/'
        files = [self.threads(APP + '1_threads.notifications.db', [self.row()]),
                 self.threads(APP + '-1_threads.notifications.db', [('t2',) + self.row()[1:]]),
                 self.accounts(APP, 'acct-new'), self.accounts(APP, 'acct-old', old=True),
                 self.threads(other + '1_threads.notifications.db', [self.row()]),
                 self.accounts(other, 'acct-photos', old=True)]
        _, rows, _ = self.run_artifact(files)
        self.assertEqual(sorted((r[3], r[4]) for r in rows),
                         [('com.google.android.apps.photos', 'acct-photos'),
                          ('com.google.android.youtube', 'No account (-1)'),
                          ('com.google.android.youtube', 'acct-new')], 'the newer store wins')

    def test_storage_views_collapse_and_users_stay_apart(self):
        views = ['data/data/com.google.android.youtube/databases/',
                 'data/user/0/com.google.android.youtube/databases/',
                 'data/user/10/com.google.android.youtube/databases/']
        files = [self.threads(v + '1_threads.notifications.db', [self.row()]) for v in views]
        files.append(self.accounts(views[1], 'acct-0'))
        files.append(self.accounts(views[2], 'acct-10'))
        _, rows, _ = self.run_artifact(files)
        self.assertEqual(sorted((r[4], r[13]) for r in rows), [('acct-0', '0'), ('acct-10', '10')])

    def test_inbox_table_and_skips(self):
        inbox = self.make(APP + '1_inbox_threads.notifications.db', THREADS.replace('TABLE threads', 'TABLE inbox_threads'),
                          [('INSERT INTO inbox_threads (thread_id, rendered_message) VALUES (?, ?)', ('i1', message()))])
        optimized = self.make(APP + '1_optimized_threads.notifications.db', 'CREATE TABLE threads(_id INTEGER)', [])
        no_render = self.make(APP + '2_threads.notifications.db', 'CREATE TABLE threads(_id INTEGER, thread_id TEXT)', [])
        damaged = self.root / APP / '3_threads.notifications.db'
        damaged.write_bytes(b'not a database' * 100)
        _, rows, source = self.run_artifact([inbox, optimized, no_render, str(damaged)])
        self.assertEqual([(r[5], r[11]) for r in rows], [('inbox_threads', 'i1')])
        self.assertEqual(source, inbox)

    def test_bad_message_or_time_leaves_other_rows(self):
        files = [self.threads(APP + '1_threads.notifications.db',
                              [self.row(),
                               ('t2', 1, b'\x1d\x00', 'g', 0, 1700000006000, 1),
                               ('t3', 1, b'\x0a\xff\xff\xff\x7f', 'g', 0, 1700000007000, 1),
                               ('t4', 1, message(), 'g', 9223372036854775807, 1700000008000, 1)])]
        _, rows, _ = self.run_artifact(files)
        self.assertEqual([r[11] for r in rows], ['t1', 't2', 't3', 't4'])
        self.assertEqual(rows[0][6], 'T')
        self.assertEqual((rows[1][6], rows[2][6]), ('', ''), 'undecodable messages leave text blank')
        self.assertEqual((rows[3][2], rows[3][6]), ('', 'T'), 'an out-of-range time is left blank')

    def test_newer_store_wins_across_storage_views(self):
        live = 'data/data/com.google.android.youtube/databases/'
        view = 'data/user/0/com.google.android.youtube/databases/'
        files = [self.accounts(live, 'acct-new'),
                 self.threads(view + '1_threads.notifications.db', [self.row()]),
                 self.accounts(view, 'acct-old', old=True)]
        _, rows, _ = self.run_artifact(files)
        self.assertEqual([r[4] for r in rows], ['acct-new'])

    def test_rollback_snapshots_keep_their_own_accounts(self):
        snaps = ['data/misc_ce/0/rollback/101/com.google.android.youtube/databases/',
                 'data/misc_ce/10/rollback/102/com.google.android.youtube/databases/']
        files = []
        for snap, name in zip(snaps, ('acct-a', 'acct-b')):
            files.append(self.threads(snap + '1_threads.notifications.db', [self.row()]))
            files.append(self.accounts(snap, name))
        _, rows, _ = self.run_artifact(files)
        self.assertEqual(sorted(r[4] for r in rows), ['acct-a', 'acct-b'])

    def test_rendered_fields_tolerates_bad_input(self):
        self.assertEqual(mod.rendered_fields(None), ('', '', None, ''))
        self.assertEqual(mod.rendered_fields(b'\xff\xff\xff'), ('', '', None, ''))
        self.assertEqual(mod.rendered_fields(message(url='')), ('T', 'X', 1700000000123456, ''))
        self.assertEqual(mod.rendered_fields(message(title='(a'))[0], '(a', 'a title that also parses as protobuf')


if __name__ == '__main__':
    unittest.main()
