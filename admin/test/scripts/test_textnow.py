"""Text Now reads each textnow_data.db once across its storage views, adds Contact Name, and lists the
convo_<contact>.xml preference files.

The tables copy the schema of the textnow_data.db of the public pixel3_a11 image, and the preference
file copies the layout of that image's convo_*.xml files; every value is invented. The database is
written under data/data and data/user/0, as that image holds it.
"""
import datetime
import fnmatch
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import textnow as module

SCHEMA = (
    "CREATE TABLE messages (_id integer primary key autoincrement, message_id integer unique, contact_value text "
    "not null, contact_type integer, contact_name text not null, message_direction integer, message_type integer, "
    "message_text text not null, read boolean, date numeric not null, state integer default 0, attach text default "
    "'', message_source integer default 0, all_emoji boolean )",
    "CREATE TABLE contacts (_id integer primary key autoincrement, global_id numeric not null unique, contact_value "
    "text not null, contact_name text, contact_type numeric not null, avatar_initials text, avatar_color text)",
    "CREATE TABLE groups (_id integer primary key autoincrement, contact_value text not null unique, title text "
    "default '')",
    "CREATE TABLE group_members (_id integer primary key autoincrement, contact_value text not null, "
    "member_contact_value text not null, member_contact_type integer, member_display_name text not null,"
    "member_contact_uri text)",
)
PREFS = """<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <long name="earliest_message_id_+15550100" value="1001" />
    <string name="opaque-key">opaque-value</string>
</map>
"""
UTC = datetime.timezone.utc


class TextNow(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.folder.name)
        package = self.root / 'data/data/com.enflick.android.TextNow'
        self.db = package / 'databases/textnow_data.db'
        self.db.parent.mkdir(parents=True)
        con = sqlite3.connect(self.db)
        for statement in SCHEMA:
            con.execute(statement)
        con.executemany(
            'INSERT INTO messages (message_id, contact_value, contact_type, contact_name, message_direction, '
            'message_type, message_text, read, date) VALUES (?,?,?,?,?,?,?,?,?)',
            [(1001, '+15550100', 2, 'Contact A', 1, 1, 'hello', 1, 1700000000000),
             (1002, '+15550100', 2, '', 2, 1, 'reply', 1, 1700000100000),
             (1003, '+15550101', 2, 'Contact B', 2, 100, '60', 0, 1700000200000)])
        con.execute("INSERT INTO contacts (global_id, contact_value, contact_name, contact_type) "
                    "VALUES (1, '+15550100', 'Contact A', 2)")
        con.commit()
        con.close()
        self.view = self.root / 'data/user/0/com.enflick.android.TextNow/databases/textnow_data.db'
        self.view.parent.mkdir(parents=True)
        shutil.copy(self.db, self.view)
        self.prefs = package / 'shared_prefs/convo_+15550100.xml'
        self.prefs.parent.mkdir(parents=True)
        self.prefs.write_text(PREFS, encoding='utf-8')
        self.broken = package / 'shared_prefs/convo_+15550102.xml'
        self.broken.write_text('<map><long', encoding='utf-8')

    def tearDown(self):
        self.folder.cleanup()

    def run_artifact(self, function, files):
        context = SimpleNamespace(get_files_found=lambda: [str(f) for f in files],
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'logfunc'):
            return function.__wrapped__(context)

    def test_the_path_patterns(self):
        prefs = module.__artifacts_v2__['textnow_conversation_files']['paths']
        self.assertTrue(any(fnmatch.fnmatch(self.prefs.as_posix(), p) for p in prefs))
        decoy = self.prefs.parent / 'com.enflick.android.TextNow_preferences.xml'
        self.assertFalse(any(fnmatch.fnmatch(decoy.as_posix(), p) for p in prefs))

    def test_each_row_once_across_the_storage_views(self):
        files = [self.db, self.view]
        _, calls, calls_source = self.run_artifact(module.get_textnow_call_logs, files)
        _, messages, _ = self.run_artifact(module.get_textnow_messages, files)
        _, contacts, _ = self.run_artifact(module.get_textnow_contacts, files)
        self.assertEqual((len(calls), len(messages), len(contacts)), (1, 2, 1))
        self.assertEqual(calls_source, str(self.db))

    def test_a_database_without_rows_is_not_a_source(self):
        empty = self.root / 'data/user/10/com.enflick.android.TextNow/databases/textnow_data.db'
        empty.parent.mkdir(parents=True)
        con = sqlite3.connect(empty)
        for statement in SCHEMA:
            con.execute(statement)
        con.close()
        _, contacts, source = self.run_artifact(module.get_textnow_contacts, [self.db, empty])
        self.assertEqual((len(contacts), source), (1, str(self.db)))

    def test_contact_name(self):
        headers, calls, _ = self.run_artifact(module.get_textnow_call_logs, [self.db])
        self.assertEqual(headers[-1], 'Contact Name')
        self.assertEqual(calls, [(datetime.datetime.fromtimestamp(1700000200, UTC),
                                  datetime.datetime.fromtimestamp(1700000260, UTC),
                                  None, '+15550101', 'Outgoing', 'Contact B')])
        headers, messages, _ = self.run_artifact(module.get_textnow_messages, [self.db])
        self.assertEqual(headers[1:4], ('Direction', 'Contact Name', 'Message'))
        self.assertEqual([(row[1], row[3], row[2]) for row in messages],
                         [('Incoming', 'hello', 'Contact A'), ('Outgoing', 'reply', '')])
        self.assertEqual(headers[-2:], ('Message Type (as stored)', 'Message ID'))
        self.assertEqual([row[-2:] for row in messages], [(1, 1001), (1, 1002)])

    def test_a_messages_table_without_contact_name_keeps_its_rows(self):
        con = sqlite3.connect(self.db)
        con.execute('ALTER TABLE messages DROP COLUMN contact_name')
        con.commit()
        con.close()
        _, calls, _ = self.run_artifact(module.get_textnow_call_logs, [self.db])
        self.assertEqual([(row[4], row[5]) for row in calls], [('Outgoing', None)])
        _, messages, _ = self.run_artifact(module.get_textnow_messages, [self.db])
        self.assertEqual([(row[3], row[2]) for row in messages], [('hello', None), ('reply', None)])

    def test_conversation_files(self):
        headers, rows, source = self.run_artifact(module.textnow_conversation_files, [self.prefs, self.broken])
        self.assertEqual(headers, ('Contact', 'Earliest Message ID (as stored)'))
        self.assertEqual(rows, [('+15550100', '1001')])
        self.assertEqual(source, str(self.prefs))


if __name__ == '__main__':
    unittest.main()
