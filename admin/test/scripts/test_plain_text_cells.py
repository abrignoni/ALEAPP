"""The text an artifact stores carries no markup of its own.

Each artifact here once built a cell with <br>, <table> or <pre>, or escaped it, and the same
value went to LAVA and the TSV. Each is run through the wrapper on a file made for the test, and
the value is read back from the LAVA database, the TSV and the page.
"""
import csv
import html
import importlib
import json
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import types
import unittest
from unittest import mock

import bencoding

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts import blackboxprotobuf, lavafuncs  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.ilapfuncs import OutputParameters  # pylint: disable=wrong-import-position

URL = 'https://img.example.com/a.jpg?w=1&h=2'
AMPERSAND = 'R&D <plans>'

TORRENT = {
    b'announce': b'http://tracker.example.com/a?x=1&y=2',
    b'creation date': 1700000000,
    b'info': {
        b'files': [{b'length': 10, b'path': [b'Docs', b'Sub', b'a & b.txt']},
                   {b'length': 20, b'path': [b'c.txt']}],
        b'name': AMPERSAND.encode(), b'piece length': 16384, b'pieces': b'\x01' * 20}}


def write_sqlite(path, statements):
    with sqlite3.connect(path) as db:
        for sql, values in statements:
            db.execute(sql, values)
    db.close()


class PlainTextCellsTest(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.stored = []
        self.logged = []
        Context.clear()
        lavafuncs.initialize_lava(self.tmpdir, self.tmpdir, 'fs')
        self._saved_log_paths = {name: getattr(OutputParameters, name) for name in vars(OutputParameters)
                                 if name.startswith('screen_output_file_path')}
        self.output_params = OutputParameters(self.tmpdir)
        Context.set_output_params(self.output_params)
        patcher = mock.patch('scripts.ilapfuncs.logfunc')
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        for name, value in self._saved_log_paths.items():
            setattr(OutputParameters, name, value)
        lavafuncs.lava_db.close()
        lavafuncs.lava_db = None
        lavafuncs.lava_data = None
        lavafuncs.lava_db_path = None
        Context.clear()
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def source(self, relative):
        path = pathlib.Path(self.output_params.data_folder, relative)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def run_artifact(self, module_name, function_name, *paths):
        """The artifact's TSV rows, checked against LAVA, and its page."""
        module = importlib.import_module(f'scripts.artifacts.{module_name}')
        report_folder = pathlib.Path(self.output_params.output_folder_base, '_HTML', 'Probe Category')
        report_folder.mkdir(parents=True, exist_ok=True)
        seeker = types.SimpleNamespace(file_infos={}, directory=self.tmpdir)
        with mock.patch.object(module, 'logfunc', create=True) as log:
            getattr(module, function_name)([str(path) for path in paths], str(report_folder), seeker, True)
        self.logged = [str(call.args[0]) for call in log.call_args_list]
        pages = list(pathlib.Path(self.tmpdir).rglob('*.temphtml'))
        exports = list(pathlib.Path(self.tmpdir).rglob('*.tsv'))
        self.assertEqual((len(pages), len(exports)), (1, 1))
        with open(exports[0], encoding='utf-8-sig', newline='') as handle:
            rows = list(csv.DictReader(handle, delimiter='\t'))
        lavafuncs.lava_db.commit()
        stored = lavafuncs.lava_db.execute(f'SELECT * FROM "{function_name.lower()}"').fetchall()
        self.assertEqual(len(stored), len(rows))
        self.stored = [[str(value) for value in tuple(row)] for row in stored]
        return rows, pages[0].read_text(encoding='utf-8')

    def assert_cell(self, rows, column, expected, page=None):
        """`expected` is in the TSV and in LAVA; the page shows it escaped, one line per <br>."""
        self.assertEqual(rows[0][column], expected)
        self.assertIn(expected, self.stored[0])
        if page is not None:
            self.assertIn(f"<td>{html.escape(expected).replace(chr(10), '<br>')}</td>", page)

    def test_torrent_data(self):
        path = self.source('Download/x.torrent')
        path.write_bytes(bencoding.bencode(TORRENT))
        rows, page = self.run_artifact('torrentData', 'get_TorrentData', path)
        self.assert_cell(rows, 'Path', 'Docs/Sub/a & b.txt\nc.txt', page)

    def test_torrent_info(self):
        path = self.source('Download/x.torrent')
        path.write_bytes(bencoding.bencode(TORRENT))
        rows, page = self.run_artifact('torrentinfo', 'get_torrentinfo', path)
        self.assert_cell(rows, 'Data', '\n'.join((
            'announce: http://tracker.example.com/a?x=1&y=2', 'creation date: 2023-11-14 22:13:20',
            'Files: Docs/Sub/a & b.txt', 'Files: c.txt', f'name: {AMPERSAND}', 'piece length: 16384')), page)

    def test_torrent_resume_info(self):
        path = self.source('Download/x.resume')
        path.write_bytes(bencoding.bencode({
            b'caption': AMPERSAND.encode(), b'creation date': 1700000000,
            b'info': {b'name': b'n', b'pieces': b'\x01'}, b'pieces': b'\x01'}))
        rows, page = self.run_artifact('torrentResumeinfo', 'get_torrentResumeinfo', path)
        self.assert_cell(rows, 'Data', "caption: b'R&D <plans>'\ncreation date: 2023-11-14 22:13:20\nname: b'n'", page)

    def test_unreadable_resume_file_does_not_lose_the_others(self):
        paths = [self.source(f'Download/{name}.resume') for name in 'abcde']
        paths[0].write_bytes(b'not bencoded')
        paths[1].write_bytes(bencoding.bencode([1, 2]) + b' ')
        paths[2].write_bytes(b'di1ei2ee ')
        paths[3].write_bytes(bencoding.bencode({b'caption': b'x', b'n': 1}))
        paths[4].write_bytes(b'd4:infod4:nameee ')
        paths = paths[3:] + paths[:3]
        rows, page = self.run_artifact('torrentResumeinfo', 'get_torrentResumeinfo', *paths)
        self.assertEqual([row['Data'] for row in rows], ["caption: b'x'\nn: 1", 'name: None'])
        self.assertEqual([line.replace('\\', '/').split(':')[0] for line in self.logged],
                         [f'Could not read Download/{name}.resume' for name in 'abc'])
        self.assertEqual([name for name in 'abcde' if f'{name}.resume' in page.split('<table')[0]], ['d', 'e'])

    def test_libretorrent(self):
        path = self.source('data/data/org.proninyaroslav.libretorrent/databases/libretorrent.db')
        resume = bencoding.bencode({
            b'active_time': 5, b'info': {b'files': [{b'length': 10, b'path': [b'a & b.txt']},
                                                    {b'length': 20, b'path': [b'Docs', b'S\xff', b'c.txt']}], b'name': b'n'},
            b'trackers': [], b'url': AMPERSAND.encode()})
        write_sqlite(path, [('CREATE TABLE FastResume(torrentId TEXT, data BLOB)', ()),
                            ('INSERT INTO FastResume VALUES(?,?)', ('hash', resume))])
        rows, page = self.run_artifact('libretorrentFR', 'get_libretorrentFR', path)
        self.assert_cell(rows, 'Length - Path', 'Length: 10 Path: a & b.txt\nLength: 20 Path: Docs/S\\xff/c.txt', page)
        self.assert_cell(rows, 'Key - Value', f'active_time: 5\nurl: {AMPERSAND}', page)

    def test_now_playing(self):
        path = self.source('data/data/com.google.android.as/databases/history_db')
        text = {'type': 'bytes', 'name': ''}
        entry = blackboxprotobuf.encode_message(
            {'7': b'UTC', '9': {'3': AMPERSAND.encode(), '4': b"Artist's", '13': b'A & B', '14': b'2024'}},
            {'7': text, '9': {'type': 'message', 'name': '',
                              'message_typedef': {key: text for key in ('3', '4', '13', '14')}}})
        write_sqlite(path, [('CREATE TABLE recognition_history(timestamp INTEGER, history_entry BLOB)', ()),
                            *[('INSERT INTO recognition_history VALUES(?,?)', (1700000000000 + n * 1000, entry))
                              for n in range(2)]])
        rows, page = self.run_artifact('googleNowPlaying', 'get_googleNowPlaying', path)
        self.assert_cell(rows, 'Timestamp', '2023-11-14 22:13:20\n2023-11-14 22:13:21', page)
        self.assert_cell(rows, 'Song Title', AMPERSAND, page)
        self.assert_cell(rows, 'Artist', "Artist's", page)
        self.assert_cell(rows, 'Album', 'A & B', page)

    def test_now_playing_text_that_parses_as_a_message(self):
        # 'B' and a space are the tag and the length of a 32-byte field.
        title = 'B ' + 'x' * 32
        path = self.source('data/data/com.google.android.as/databases/history_db')
        text = {'type': 'bytes', 'name': ''}
        entry = blackboxprotobuf.encode_message(
            {'7': b'UTC', '9': {key: title.encode() for key in ('3', '4', '13')}},
            {'7': text, '9': {'type': 'message', 'name': '', 'message_typedef': {key: text for key in ('3', '4', '13')}}})
        write_sqlite(path, [('CREATE TABLE recognition_history(timestamp INTEGER, history_entry BLOB)', ()),
                            ('INSERT INTO recognition_history VALUES(?,?)', (1700000000000, entry))])
        rows, _ = self.run_artifact('googleNowPlaying', 'get_googleNowPlaying', path)
        self.assertEqual([rows[0][column] for column in ('Song Title', 'Artist', 'Album')], [title] * 3)

    def test_rar_preferences(self):
        path = self.source('data/data/com.rarlab.rar/shared_prefs/com.rarlab.rar_preferences.xml')
        path.write_text('<map><string name="ArcHistory">["/sdcard/a &amp; b.rar",null,"/sdcard/c.rar"]</string>'
                        '<string name="Last">x &amp; y</string><int name="Count" value="3" /></map>', encoding='utf-8')
        rows, page = self.run_artifact('rarlabPreferences', 'get_rarlabPreferences', path)
        self.assert_cell(rows, 'Text', '/sdcard/a & b.rar\n\n/sdcard/c.rar', page)
        self.assertEqual([(row['Text'], row['Value']) for row in rows[1:]], [('x & y', ''), ('', '3')])

    def test_wellbeing_account(self):
        path = self.source('data/data/com.google.android.apps.wellbeing/files/AccountData.pb')
        path.write_bytes(blackboxprotobuf.encode_message(
            {'1': AMPERSAND.encode(), '2': 7}, {'1': {'type': 'bytes', 'name': ''}, '2': {'type': 'int', 'name': ''}}))
        rows, page = self.run_artifact('wellbeingaccount', 'get_wellbeingaccount', path)
        self.assert_cell(rows, 'Protobuf Parsed Data', '{\n    "1": "R&D <plans>",\n    "2": 7\n}')
        self.assertEqual(json.loads(rows[0]['Protobuf Parsed Data']), json.loads(rows[0]['Protobuf Data']))
        self.assertIn('<pre id="json">{<br>    &quot;1&quot;: &quot;R&amp;D &lt;plans&gt;&quot;,<br>', page)

    def test_adidas_user(self):
        path = self.source('data/data/com.runtastic.android/databases/user.db')
        write_sqlite(path, [('CREATE TABLE userProperty(id INTEGER, value TEXT, key TEXT)', ()),
                            ('INSERT INTO userProperty VALUES(1,?,?)', (URL, 'AvatarUrl'))])
        rows, page = self.run_artifact('AdidasUser', 'get_adidas_user', path)
        self.assert_cell(rows, 'Avatar URL', URL, page)

    def test_badoo_connections(self):
        path = self.source('data/data/com.badoo.mobile/databases/CombinedConnectionsDatabase')
        write_sqlite(path, [('CREATE TABLE connection(id, name, gender, origin, sort_timestamp, avatar_url, '
                             'display_message)', ()),
                            ('INSERT INTO connection VALUES(1,2,3,4,1700000000000,?,5)', (URL,))])
        rows, page = self.run_artifact('BadooConnections', 'get_badoo_conn', path)
        self.assert_cell(rows, 'Avatar URL', URL, page)

    def test_map_my_walk_users(self):
        path = self.source('data/data/com.mapmywalk.android2/databases/mmdk_user')
        write_sqlite(path, [('CREATE TABLE user_entity(id, username, email, display_name, birthdate, gender, height, '
                             'weight, timezone, date_joined, last_login, location_country, profile_image_medium)', ()),
                            ('INSERT INTO user_entity(id, profile_image_medium) VALUES(1,?)', (URL,))])
        rows, page = self.run_artifact('MMWUsers', 'get_map_users', path)
        self.assert_cell(rows, 'Profile Image URL', URL, page)

    def test_puma_users(self):
        path = self.source('data/data/com.pumapumatrac/databases/pumatrac-db')
        write_sqlite(path, [('CREATE TABLE users(id, email, name, sex, dateOfBirth, weight, height, country, location, '
                             'interestsIds, profileImageUrl, totalScore, followingCount, followersCount, goal_id, '
                             'preferences_workoutTimeOfDay, preferences_workoutDuration)', ()),
                            ('INSERT INTO users(id, profileImageUrl) VALUES(1,?)', (URL,))])
        rows, page = self.run_artifact('PumaUsers', 'get_puma_users', path)
        self.assert_cell(rows, 'Profile Image URL', URL, page)

    def test_pikpak_cloud_list(self):
        path = self.source('data/data/com.pikcloud.pikpak/databases/pikpak_files_1.db')
        write_sqlite(path, [('CREATE TABLE xpan_files(create_time, modify_time, delete_time, local_update_time, '
                             'user_id, name, kind, url, thumbnail_link)', ()),
                            ('INSERT INTO xpan_files(name, thumbnail_link) VALUES(?,?)', ('n', URL))])
        rows, page = self.run_artifact('pikpakCloudlist', 'get_pikpakCloudlist', path)
        self.assert_cell(rows, 'Thumbnail Link', URL, page)


if __name__ == '__main__':
    unittest.main()
