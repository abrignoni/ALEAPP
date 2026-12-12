"""privateSmsBox reads the messages, calls and contacts of privatesms.db.

The table layouts are copied from the public image pixel3_a12 (privatesms.db of com.privatesmsbox.calc), where the
three tables exist with no row; every value is an invented example. The cases are the path pattern (a decoy beside
it), the owner's database under /data/data and /data/user/0 (one set of rows), a second Android user under
/data/user/10 running the calculator build whose smshistory lacks the _network column (the layout minus that one
column, reported empty), and a file that is not a database (logged by error type and skipped). Further cases:
the conversation key of two users with one number, App taken from the folder above databases when a parent
folder also starts with com.privatesmsbox, and a database without the table (logged, kept in the sources).
"""
import fnmatch
import pathlib
import re
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import privateSmsBox as module
from scripts.ilapfuncs import check_output_types


LAYOUT = '''
    CREATE TABLE smshistory (_id INTEGER PRIMARY KEY,_number TEXT,time INTEGER NOT NULL,_text
    TEXT,_type INTEGER NOT NULL,_file TEXT,_error_code INTEGER NOT NULL default '-1',_star INTEGER
    NOT NULL default '0', _photobytes BLOB, _photothumb BLOB, _mmsct TEXT, _call_duration INTEGER
    NOT NULL default '0', _numberShort TEXT, _delivertime INTEGER NOT NULL default '0', _network
    INTEGER NOT NULL default '1', _mediasize INTEGER NOT NULL default '0', _messageid INTEGER NOT
    NULL default '0', _readtime INTEGER NOT NULL default '0', _sim_sub_id INTEGER NOT NULL default
    '-1', _composetime INTEGER NOT NULL default '0');
    CREATE TABLE callhistory (_id INTEGER PRIMARY KEY,_number TEXT,time INTEGER NOT NULL,_blocktype
    INTEGER NOT NULL,_smsblocktype INTEGER NOT NULL);
    CREATE TABLE usermaster (_id INTEGER PRIMARY KEY,_number TEXT,_smsblocktype INTEGER NOT
    NULL,_callblocktype INTEGER NOT NULL,_name TEXT,_draftmsg TEXT,_note TEXT, _photo TEXT,
    _photobytes BLOB, _rington TEXT, _psbnetstatus INTEGER NOT NULL default '0',
    _custom_notification TEXT DEFAULT 'false', _notification_visibility TEXT DEFAULT 'true',
    _notification_vibrate INTEGER default '1', _notification_led INTEGER default '1',
    _notification_title TEXT, _notification_icon INTEGER);
'''


class PrivateSmsBoxTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, prefix, package, network=True):
        path = self.root / prefix / package / 'databases' / 'privatesms.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        no_network = re.sub(r"\s_network\s+INTEGER\s+NOT\s+NULL\s+default\s+'1',", '', LAYOUT)
        db.executescript(LAYOUT if network else no_network)
        values = {'time': 1700000000000, '_delivertime': 0, '_readtime': 1700000005,
                  '_number': '+10000000001', '_text': 'synthetic text', '_type': 2, '_network': 1, '_id': 7}
        db.execute(f'INSERT INTO smshistory ({", ".join(values)}) VALUES ({", ".join("?" * len(values))})'
                   if network else
                   'INSERT INTO smshistory (time, _number, _text, _type, _id) VALUES (?, ?, ?, ?, ?)',
                   tuple(values.values()) if network else (1700000000, '+10000000002', 'other', 1, 1))
        db.execute('INSERT INTO callhistory (time, _number, _blocktype, _smsblocktype, _id) VALUES (?, ?, ?, ?, ?)',
                   (1700000000, '+10000000001', 1, 0, 3))
        db.execute('INSERT INTO usermaster (_name, _number, _smsblocktype, _callblocktype, _id) '
                   'VALUES (?, ?, ?, ?, ?)', ('Test Name', '+10000000001', 0, 0, 4))
        db.commit()
        db.close()
        return str(path)

    def _paths(self):
        bad = self.root / 'data/user/11/com.privatesmsbox/databases/privatesms.db'
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'not a database' * 100)
        return [self._db('data/data', 'com.privatesmsbox'), self._db('data/user/0', 'com.privatesmsbox'),
                self._db('data/user/10', 'com.privatesmsbox.calc', network=False), str(bad)]

    def _run(self, function, user_column=1):
        paths = self._paths()
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc') as log:
            headers, rows, source = function.__wrapped__(context)
        self.assertEqual([c.args[0].rsplit(' ', 1)[-1] for c in log.call_args_list], ['DatabaseError'])
        self.assertEqual(len(source.split('\n')), 2)
        self.assertNotIn('/user/0/', source.replace('\\', '/'))
        for row in rows:
            self.assertEqual(len(row), len(headers))
        return sorted(rows, key=lambda row: row[user_column])

    def test_path_pattern_is_anchored_on_the_package(self):
        pattern = module.__artifacts_v2__['privatesmsbox_messages']['paths'][0]
        self.assertTrue(fnmatch.fnmatch('/data/data/com.privatesmsbox.calc/databases/privatesms.db', pattern))
        self.assertTrue(fnmatch.fnmatch('/data/user/10/com.privatesmsbox/databases/privatesms.db-wal', pattern))
        self.assertFalse(fnmatch.fnmatch('/data/data/com.example.sms/databases/privatesms.db', pattern))

    def test_messages(self):
        rows = self._run(module.privatesmsbox_messages, user_column=6)
        owner, other = rows
        stamp = module.convert_unix_ts_to_utc(1700000000)
        self.assertEqual(owner[:10], (stamp, 1700000000000, '', module.convert_unix_ts_to_utc(1700000005), '',
                                      'synthetic text', '0', 'com.privatesmsbox', '+10000000001', ''))
        self.assertEqual((owner[10], owner[19], owner[20]), (2, 1, 7))
        self.assertEqual(other[:8], (stamp, 1700000000, '', '', '', 'other', '10', 'com.privatesmsbox.calc'))
        self.assertEqual(other[19], '')
        self.assertEqual((owner[-1], other[-1]), ('0/com.privatesmsbox/+10000000001',
                                                  '10/com.privatesmsbox.calc/+10000000002'))

    def _context(self, paths):
        return SimpleNamespace(get_files_found=lambda: paths,
                               get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())

    def test_two_users_with_one_number_are_two_conversations(self):
        paths = [self._db('data/data', 'com.privatesmsbox'), self._db('data/user/10', 'com.privatesmsbox')]
        _, rows, _ = module.privatesmsbox_messages.__wrapped__(self._context(paths))
        self.assertEqual(sorted(row[-1] for row in rows), ['0/com.privatesmsbox/+10000000001',
                                                           '10/com.privatesmsbox/+10000000001'])

    def test_app_is_the_folder_above_databases(self):
        paths = [self._db('com.privatesmsbox-export/data/data', 'com.privatesmsbox.calc')]
        _, rows, _ = module.privatesmsbox_calls.__wrapped__(self._context(paths))
        self.assertEqual(rows[0][2], 'com.privatesmsbox.calc')

    def test_matching_export_folder_does_not_admit_an_unrelated_package(self):
        decoy = self._db('com.privatesmsbox-export/data/data', 'com.example.sms')
        valid = self._db('com.privatesmsbox-export/data/data', 'com.privatesmsbox.calc')
        for reader in (module.privatesmsbox_messages, module.privatesmsbox_calls, module.privatesmsbox_contacts):
            with self.subTest(reader=reader.__name__), mock.patch.object(
                    module, 'open_sqlite_db_readonly', wraps=module.open_sqlite_db_readonly) as opened:
                _, rows, source = reader.__wrapped__(self._context([decoy, valid]))
                opened.assert_called_once_with(valid)
                self.assertEqual(source, valid)
                self.assertEqual(len(rows), 1)

    def test_unrelated_package_sharing_the_prefix_is_skipped(self):
        paths = [self._db('data/user/0', package) for package in
                 ('com.privatesmsboxother', 'com.privatesmsbox.backup')]
        with mock.patch.object(module, 'open_sqlite_db_readonly', wraps=module.open_sqlite_db_readonly) as opened:
            _, rows, source = module.privatesmsbox_messages.__wrapped__(self._context(paths))
            opened.assert_not_called()
        self.assertEqual((rows, source), ([], ''))

    def test_report_labels_do_not_claim_protection(self):
        for key in ('privatesmsbox_contacts', 'privatesmsbox_calls'):
            artifact = module.__artifacts_v2__[key]
            with self.subTest(key=key):
                self.assertNotIn('protect', (artifact['name'] + artifact['description']).lower())

    def test_a_database_without_the_table_is_logged_and_kept_in_the_sources(self):
        path = self.root / 'data/data/com.privatesmsbox/databases/privatesms.db'
        path.parent.mkdir(parents=True)
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE android_metadata (locale TEXT)')
        db.commit()
        db.close()
        with mock.patch.object(module, 'logfunc') as log:
            _, rows, source = module.privatesmsbox_calls.__wrapped__(self._context([str(path)]))
        self.assertEqual((rows, source), ([], str(path)))
        self.assertEqual([c.args[0] for c in log.call_args_list],
                         ['Private SMS Box: no callhistory table in data/data/com.privatesmsbox/databases/privatesms.db'])

    def test_calls(self):
        rows = self._run(module.privatesmsbox_calls)
        self.assertEqual([row[1:8] for row in rows],
                         [('0', 'com.privatesmsbox', 1700000000, '+10000000001', 1, 0, 3),
                          ('10', 'com.privatesmsbox.calc', 1700000000, '+10000000001', 1, 0, 3)])

    def test_undated_contacts_stay_out_of_the_timeline(self):
        outputs = module.__artifacts_v2__['privatesmsbox_contacts']['output_types']
        self.assertFalse(check_output_types('timeline', outputs))
        for output in ('html', 'tsv', 'lava'):
            self.assertTrue(check_output_types(output, outputs), output)
        for key in ('privatesmsbox_messages', 'privatesmsbox_calls'):
            self.assertTrue(check_output_types('timeline', module.__artifacts_v2__[key]['output_types']), key)

    def test_contacts(self):
        rows = self._run(module.privatesmsbox_contacts, user_column=0)
        self.assertEqual(rows[0][:11], ('0', 'com.privatesmsbox', 'Test Name', '+10000000001', 0, 0, '', '', '', 0, 4))
        self.assertEqual(rows[1][:2], ('10', 'com.privatesmsbox.calc'))


if __name__ == '__main__':
    unittest.main()
