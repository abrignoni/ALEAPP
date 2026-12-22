"""Seven Chromium artifacts name the Android user and Samsung Internet on each row."""
import datetime
import pathlib
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
# pylint: disable=wrong-import-position
from admin.test.scripts.test_sdhms_stat_sources import context
from scripts.artifacts import chromeCookies, chromeCreditCards, chromeDIPS, chromeLoginData, \
    chromeMediaHistory, chromeNetworkActionPredictor, chromeOfflinePages

CHROME = 'com.android.chrome/app_chrome/Default'
SAMSUNG = 'com.sec.android.app.sbrowser/app_sbrowser/Default'
UTC = datetime.timezone.utc
WHEN = datetime.datetime(2024, 1, 2, 3, 4, 5, tzinfo=UTC)
STORED = (WHEN - datetime.datetime(1601, 1, 1, tzinfo=UTC)) // datetime.timedelta(microseconds=1)

COOKIES = 'CREATE TABLE cookies(last_access_utc, host_key, name, value, creation_utc, expires_utc, path'
LOGINS = 'CREATE TABLE logins(username_value, password_value, date_created, origin_url, blacklisted_by_user'
SESSION = ('CREATE TABLE playbackSession(last_updated_time_s, origin_id, url, position_ms, duration_ms, '
           'title, artist, album, source_title)')

# artifact, file name, table, one row
STORES = (
    (chromeCookies.get_chromeCookies, 'Cookies', COOKIES + ')', (STORED, 'a.example', 'n', 'v', STORED, 0, '/')),
    (chromeCreditCards.get_chromeCreditCards, 'Web Data', 'CREATE TABLE masked_credit_cards(id, last_four)', ('1', '0000')),
    (chromeDIPS.get_chromeDIPS, 'DIPS', 'CREATE TABLE bounces(site, first_bounce_time)', ('a.example', STORED)),
    (chromeLoginData.get_chromeLoginData, 'Login Data', LOGINS + ')', ('u', b'', STORED, 'https://a.example/', 0)),
    (chromeMediaHistory.get_chromeMediaHistorySessions, 'Media History', SESSION, (1, 1, 'u', 1, 1, 't', '', '', '')),
    (chromeMediaHistory.get_chromeMediaHistoryPlaybacks, 'Media History',
     'CREATE TABLE playback(last_updated_time_s, id, origin_id, url, watch_time_s, has_audio, has_video)',
     (1, 1, 1, 'u', 1, 1, 1)),
    (chromeMediaHistory.get_chromeMediaHistoryOrigins, 'Media History',
     'CREATE TABLE origin(last_updated_time_s, id, origin, aggregate_watchtime_audio_video_s)', (1, 1, 'o', 1)),
    (chromeNetworkActionPredictor.get_chromeNetworkActionPredictor, 'Network Action Predictor',
     'CREATE TABLE network_action_predictor(user_text, url, number_of_hits, number_of_misses)', ('a', 'u', 1, 0)),
    (chromeOfflinePages.get_chromeOfflinePages, 'Offline Pages/metadata/OfflinePages.db',
     'CREATE TABLE offlinepages_v1(creation_time, last_access_time, online_url, file_path, title, access_count, '
     'file_size, client_namespace)', (STORED, STORED, 'u', 'f', 't', 0, 1, 'last_n')),
)


def write(path, create, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute(create)
    for row in rows:
        db.execute(f'INSERT INTO {create.split("TABLE ")[1].split("(")[0]} VALUES ({",".join("?" * len(row))})', row)
    db.commit()
    db.close()
    return path


class ChromiumUserColumns(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def read(self, artifact, files):
        headers, rows, sources = artifact.__wrapped__(context(self.root, files))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows], sources.splitlines()

    def test_each_user_and_samsung_internet_are_named(self):
        for artifact, name, create, row in STORES:
            with self.subTest(artifact.__name__):
                base = pathlib.Path(artifact.__name__)
                files = [write(self.root / base / place / name, create, [row]) for place in (
                    f'data/data/{CHROME}', f'data/user/10/{CHROME}', f'data/data/{SAMSUNG}',
                    CHROME, f'data/misc_ce/13/rollback/1/{CHROME}')]
                damaged = self.root / base / f'data/user/11/{CHROME}' / name
                damaged.parent.mkdir(parents=True)
                damaged.write_bytes(b'not a database' * 100)
                missing = self.root / base / f'data/user/12/{CHROME}' / name
                rows, _ = self.read(artifact, [damaged, missing, *files])
                self.assertEqual([(r['Browser Name'], r['Android User']) for r in rows],
                                 [('Chrome', '0'), ('Chrome', '10'), ('Samsung Internet', '0'),
                                  ('Chrome', ''), ('Chrome', '')])

    def test_a_samsung_store_seen_only_under_a_magisk_mirror_is_read(self):
        for artifact, name, create, row in STORES:
            if artifact in (chromeDIPS.get_chromeDIPS, chromeCreditCards.get_chromeCreditCards):
                continue  # DIPS skips every mirror; Web Data has no mirror rule
            with self.subTest(artifact.__name__):
                path = write(self.root / artifact.__name__ / f'sbin/.magisk/mirror/data/data/{SAMSUNG}' / name,
                             create, [row])
                rows, _ = self.read(artifact, [path])
                self.assertEqual([r['Browser Name'] for r in rows], ['Samsung Internet'])

    def test_a_cookie_names_the_site_it_was_created_under(self):
        path = write(self.root / f'data/data/{CHROME}/Cookies', COOKIES + ', top_frame_site_key)', [
            (STORED, 'ad.example', 'n', 'v', STORED, 0, '/', 'https://news.example'),
            (STORED, 'news.example', 'n', 'v', STORED, 0, '/', '')])
        rows, _ = self.read(chromeCookies.get_chromeCookies, [path])
        self.assertEqual([row['Top-Level Site'] for row in rows], ['https://news.example', ''])
        older = write(self.root / f'data/user/10/{CHROME}/Cookies', COOKIES + ')',
                      [(STORED, 'a.example', 'n', 'v', STORED, 0, '/')])
        self.assertEqual(self.read(chromeCookies.get_chromeCookies, [older])[0][0]['Top-Level Site'], '')

    def test_a_login_reports_its_use_change_and_provider(self):
        path = write(self.root / f'data/data/{CHROME}/Login Data',
                     LOGINS + ', date_last_used, date_password_modified, federation_url)', [
                         ('u', b'', STORED, 'https://a.example/', 0, STORED + 60000000, STORED + 120000000,
                          'https://id.example'),
                         ('', b'', 0, 'https://b.example/', 1, 0, 0, '')])
        rows, _ = self.read(chromeLoginData.get_chromeLoginData, [path])
        minute = datetime.timedelta(minutes=1)
        self.assertEqual([(r['Created Time'], r['Last Used Time'], r['Password Modified Time'], r['Federation URL'])
                          for r in rows],
                         [(WHEN, WHEN + minute, WHEN + 2 * minute, 'https://id.example'), ('', '', '', '')])

    def test_offline_pages_show_the_client_and_its_lifetime(self):
        artifact, name, create, row = STORES[-1]
        path = write(self.root / f'data/data/{CHROME}' / name, create,
                     [row[:-1] + (client,) for client in ('last_n', 'download', 'something_new', '')])
        rows, _ = self.read(artifact, [path])
        self.assertEqual([r['Client Namespace'] for r in rows],
                         ['last_n (temporary)', 'download (persistent)', 'something_new', ''])

    def test_two_versions_of_one_browser_are_told_apart(self):
        artifact, name, create, row = STORES[-2]
        packages = ['com.brave.browser', 'com.brave.browser_beta']
        rows, _ = self.read(artifact, [write(self.root / f'data/data/{package}/app_chrome/Default' / name, create, [row])
                                       for package in packages])
        self.assertEqual([(r['Browser Name'], r['Browser Package']) for r in rows],
                         [('Brave', package) for package in packages])


if __name__ == '__main__':
    unittest.main()
