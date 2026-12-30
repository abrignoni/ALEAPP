"""Firefox open tabs with their thumbnails, search terms with their pages, page views and the
bookmark folders left out. All values here are made up."""
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import firefox


def make_context(root, files):
    return SimpleNamespace(get_files_found=lambda: [str(path) for path in files],
                           get_relative_path=lambda path: str(pathlib.Path(path).relative_to(root)))


def as_dicts(result):
    headers, rows, source = result
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row)) for row in rows], source


def make_file(root, relative, content):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content if isinstance(content, bytes) else content.encode('utf-8'))
    return path


def make_places(root, relative):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE moz_places (id INTEGER PRIMARY KEY, url TEXT, title TEXT);
        CREATE TABLE moz_places_metadata_search_queries (id INTEGER PRIMARY KEY, term TEXT);
        CREATE TABLE moz_places_metadata (id INTEGER PRIMARY KEY, created_at INTEGER, updated_at INTEGER,
            place_id INTEGER, total_view_time INTEGER, search_query_id INTEGER, referrer_place_id INTEGER);
        CREATE TABLE moz_bookmarks (id INTEGER PRIMARY KEY, fk INTEGER, type INTEGER, parent INTEGER,
            position INTEGER, title TEXT, dateAdded INTEGER, lastModified INTEGER, guid TEXT, syncStatus INTEGER);
        INSERT INTO moz_places VALUES (1, 'https://a.example/', 'A'), (2, 'https://b.example/', 'B');
        INSERT INTO moz_places_metadata_search_queries VALUES (1, 'linked'), (2, 'unlinked');
        INSERT INTO moz_places_metadata VALUES (1, 1700000000123, 1700000060000, 1, 1500, 1, NULL),
            (2, 1700000100000, 1700000100000, 2, 0, NULL, 1);
        INSERT INTO moz_bookmarks VALUES (1, NULL, 2, 0, 0, 'root', 1, 1, 'root________', 1),
            (5, NULL, 2, 1, 0, 'mobile', 1, 1, 'mobile______', 1),
            (6, NULL, 2, 5, 0, 'My folder', 1700000000000, 1700000000000, 'aaaaaaaaaaaa', 1),
            (7, 2, 1, 6, 0, 'B', 1700000000000, 1700000000000, NULL, 1);
    """)
    db.commit()
    db.close()
    return path


class Firefox(unittest.TestCase):
    def read(self, artifact, *relatives):
        with tempfile.TemporaryDirectory() as root:
            files = [make_places(root, relative) for relative in relatives]
            return as_dicts(artifact.__wrapped__(make_context(root, files)))[0]

    def test_a_term_has_the_page_and_time_and_one_with_no_page_is_kept(self):
        rows = self.read(firefox.get_firefox_searches, 'data/user/10/org.mozilla.firefox/files/places.sqlite')
        self.assertEqual([(r['Search Term'], r['Page URL']) for r in rows if r['Page URL']],
                         [('linked', 'https://a.example/')])
        self.assertEqual([r['Record Created'] for r in rows if r['Search Term'] == 'unlinked'], [''])
        self.assertEqual({r['Android User'] for r in rows}, {'10'})

    def test_a_page_view_is_in_seconds_with_its_term_and_referrer(self):
        first, second = self.read(firefox.get_firefox_page_views, 'data/data/org.mozilla.firefox/files/places.sqlite')
        self.assertEqual((first['View Time (seconds)'], first['Search Term']), (1.5, 'linked'))
        self.assertEqual(first['Record Created'].isoformat(), '2023-11-14T22:13:20.123000+00:00')
        self.assertEqual((second['Referring Page'], second['Search Term']), ('https://a.example/', None))

    def test_the_folders_the_browser_makes_are_left_out(self):
        rows = self.read(firefox.get_firefox_bookmarks, 'data/data/org.mozilla.firefox/files/places.sqlite')
        self.assertEqual([(r['Title'], r['Folder']) for r in rows], [('My folder', 'mobile'), ('B', 'My folder')])

    def test_a_thumbnail_is_matched_inside_one_browser_and_user(self):
        state = json.dumps({'selectedTabId': 'tab-1', 'sessionStateTuples': [
            {'session': {'uuid': 'tab-1', 'url': 'https://a.example/', 'title': 'A', 'lastAccess': 1700000000000,
                         'createdAt': 0},
             'engineSession': {'GECKO_STATE': json.dumps(
                 {'history': {'entries': [{'url': 'https://z.example/'}, {'url': 'https://a.example/'}]}})}},
            {'session': {'uuid': 'tab-2'}, 'engineSession': {}}]})
        with tempfile.TemporaryDirectory() as root:
            files = []
            for user in (0, 10):
                app = f'data/user/{user}/org.mozilla.firefox'
                files.append(make_file(root, f'{app}/files/mozilla_components_session_storage_gecko.json', state))
            files.append(make_file(root, 'data/user/10/org.mozilla.firefox/cache/mozac_browser_thumbnails/'
                                         'thumbnails/tab-1.0', b'picture'))
            with patch.object(firefox, 'check_in_media', lambda path, _name: path):
                rows, source = as_dicts(firefox.get_firefox_open_tabs.__wrapped__(make_context(root, files)))
        self.assertEqual([(r['Android User'], bool(r['Thumbnail'])) for r in rows],
                         [('0', False), ('0', False), ('10', True), ('10', False)])
        self.assertEqual([r['Selected Tab'] for r in rows], ['Yes', 'No', 'Yes', 'No'])
        self.assertEqual(rows[0]['Tab Pages'], 'https://z.example/\nhttps://a.example/')
        self.assertEqual(rows[0]['Created At'], '')
        self.assertEqual(len(source.splitlines()), 3)

    def test_an_older_file_names_the_selected_tab_by_its_place(self):
        state = json.dumps({'selectedSessionIndex': 1, 'sessionStateTuples': [
            {'session': {'uuid': 'tab-1'}}, {'session': {'uuid': 'tab-2'}}]})
        with tempfile.TemporaryDirectory() as root:
            files = [make_file(root, 'data/data/org.mozilla.firefox/files/mozilla_components_session_storage_gecko.json', state)]
            rows, _source = as_dicts(firefox.get_firefox_open_tabs.__wrapped__(make_context(root, files)))
        self.assertEqual([r['Selected Tab'] for r in rows], ['No', 'Yes'])

    def test_a_broken_tabs_file_does_not_cost_the_others(self):
        with tempfile.TemporaryDirectory() as root:
            files = [make_file(root, 'data/data/org.mozilla.fenix/files/mozilla_components_session_storage_gecko.json', '{'),
                     make_file(root, 'data/data/org.mozilla.firefox/files/mozilla_components_session_storage_gecko.json',
                               json.dumps({'sessionStateTuples': [{'session': {'uuid': 'x', 'url': 'https://a.example/'}}]}))]
            with patch.object(firefox, 'logfunc'):
                rows, _source = as_dicts(firefox.get_firefox_open_tabs.__wrapped__(make_context(root, files)))
        self.assertEqual([r['Browser'] for r in rows], ['org.mozilla.firefox'])


if __name__ == '__main__':
    unittest.main()
