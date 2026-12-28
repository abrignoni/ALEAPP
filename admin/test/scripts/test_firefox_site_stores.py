"""Firefox cookies, permissions, start page sites and closed tabs. All values here are made up."""
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import firefoxCookies, firefoxPermissions, firefoxRecentlyClosedTabs, firefoxTopSites

APP = 'data/data/org.mozilla.firefox/'
PROFILE = APP + 'files/mozilla/x.default/'


def run(function, stores):
    with tempfile.TemporaryDirectory() as folder:
        root = pathlib.Path(folder)
        files = []
        for relative, content in stores.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, str):
                path.write_text(content, encoding='utf-8')
            else:
                db = sqlite3.connect(path)
                for sql in content:
                    db.execute(sql)
                db.commit()
                db.close()
            files.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
        headers, rows, _source = function.__wrapped__(context)
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


class Stores(unittest.TestCase):
    def test_a_partitioned_cookie_names_the_page_it_was_set_under(self):
        store = ['CREATE TABLE moz_cookies (id, originAttributes, name, value, host, path, expiry, lastAccessed, creationTime)',
                 "INSERT INTO moz_cookies VALUES (1, '^partitionKey=%28https%2Cexample.com%29', 'n', 'v', '.ads.test', '/', 1, 1, 1)",
                 "INSERT INTO moz_cookies VALUES (2, '', 'n', 'v', 'example.com', '/', 1, 2000000, 1)"]
        rows = run(firefoxCookies.get_firefoxCookies, {
            PROFILE + 'cookies.sqlite': store, PROFILE.replace('data/data', 'data/user/0') + 'cookies.sqlite': store,
            PROFILE.replace('org.mozilla.firefox', 'org.torproject.torbrowser') + 'cookies.sqlite': store})
        self.assertEqual([r['Top-Level Site'] for r in rows], ['https://example.com', ''] * 2)
        self.assertEqual({r['Browser'] for r in rows}, {'org.mozilla.firefox', 'org.torproject.torbrowser'})

    def test_both_permission_stores_and_the_last_interaction(self):
        columns = ', '.join(firefoxPermissions.SITE_PERMISSIONS)
        values = ', '.join(['1', '-1'] + ['0'] * (len(firefoxPermissions.SITE_PERMISSIONS) - 2))
        rows = run(firefoxPermissions.get_firefoxPermissions, {
            PROFILE + 'permissions.sqlite': [
                'CREATE TABLE moz_perms (id, origin, type, permission, expireTime, modificationTime)',
                "INSERT INTO moz_perms VALUES (1, 'https://a.test^partitionKey=x', 'cookie', 2, 0, 1700000000000)",
                'CREATE TABLE moz_origin_interactions (origin, lastInteractionTime)',
                "INSERT INTO moz_origin_interactions VALUES ('https://a.test', 1700000001000), ('https://c.test', 1700000002000)"],
            APP + 'databases/site_permissions_database': [
                f'CREATE TABLE site_permissions (origin, saved_at, {columns})',
                f"INSERT INTO site_permissions VALUES ('https://b.test', 1700000000000, {values})"]})
        self.assertEqual([(r['Origin Site'], r['Permission Type'], r['Status'], bool(r['Last Interaction'])) for r in rows],
                         [('https://a.test^partitionKey=x', 'cookie', 'Block', True), ('https://b.test', 'location', 'Allow', False),
                          ('https://b.test', 'notification', 'Block', False), ('https://c.test', '', '', True)])

    def test_each_copy_keeps_its_own_interaction_time(self):
        def store(moment):
            return ['CREATE TABLE moz_perms (id, origin, type, permission, expireTime, modificationTime)',
                    "INSERT INTO moz_perms VALUES (1, 'https://a.test', 'cookie', 2, 0, 1700000000000)",
                    'CREATE TABLE moz_origin_interactions (origin, lastInteractionTime)',
                    f"INSERT INTO moz_origin_interactions VALUES ('https://a.test', {moment})"]
        other = PROFILE.replace('data/data', 'data/user/0')
        rows = run(firefoxPermissions.get_firefoxPermissions, {
            PROFILE + 'permissions.sqlite': store(1700000001000), other + 'permissions.sqlite': store(1700000002000)})
        self.assertEqual(sorted(r['Last Interaction'].second for r in rows), [21, 22])

    def test_each_copy_of_a_tab_keeps_its_own_pages(self):
        def store(title):
            return ['CREATE TABLE recently_closed_tabs (uuid, title, url, created_at)',
                    f"INSERT INTO recently_closed_tabs VALUES ('id1', '{title}', 'u', 1700000000000)"]

        def state(url):
            return json.dumps({'GECKO_STATE': {'history': {'entries': [{'url': url}]}}})
        other = APP.replace('data/data', 'data/user/0')
        folder = 'files/mozac.feature.recentlyclosed/id1'
        for second, pages in ((state('two'), ['one', 'two']), ('{', ['one', 'one'])):
            rows = run(firefoxRecentlyClosedTabs.get_firefoxRecentlyClosedTabs, {
                APP + 'databases/recently_closed_tabs': store('A'), other + 'databases/recently_closed_tabs': store('B'),
                APP + folder: state('one'), other + folder: second})
            self.assertEqual([r['Tab Pages'] for r in sorted(rows, key=lambda r: r['Title'])], pages)

    def test_sites_the_browser_added_are_left_out(self):
        rows = run(firefoxTopSites.get_firefoxTopSites, {APP + 'databases/top_sites': [
            'CREATE TABLE top_sites (id, title, url, is_default, created_at)',
            "INSERT INTO top_sites VALUES (1, 'Shipped', 'u', 1, 1), (2, 'Pinned', 'u', 0, 1)"]})
        self.assertEqual([r['Title'] for r in rows], ['Pinned'])

    def test_a_closed_tab_shows_its_pages(self):
        state = json.dumps({'GECKO_STATE': json.dumps({'history': {'entries': [{'url': 'one'}, {'url': 'two'}]}})})
        rows = run(firefoxRecentlyClosedTabs.get_firefoxRecentlyClosedTabs, {
            APP + 'databases/recently_closed_tabs': [
                'CREATE TABLE recently_closed_tabs (uuid, title, url, created_at)',
                "INSERT INTO recently_closed_tabs VALUES ('id1', 'T', 'two', 1700000000000), ('id2', 'T', 'x', 1700000000000)"],
            APP + 'files/mozac.feature.recentlyclosed/id1': state,
            APP + 'files/mozac.feature.recentlyclosed/id2': '{'})
        self.assertEqual([r['Tab Pages'] for r in rows], ['one\ntwo', ''])


if __name__ == '__main__':
    unittest.main()
