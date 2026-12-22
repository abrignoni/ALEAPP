"""CNN: identifiers listed once with every key that holds them, and the screen log of a queued crash report.

Every value is invented.
"""
import base64
import json
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import cnn  # pylint: disable=wrong-import-position

PACKAGE = 'com.cnn.mobile.android.phone'


def identifier(path):
    return base64.b64encode(path.encode()).decode()


class CnnTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def file(self, relative, user='data/data'):
        path = self.root / user / PACKAGE / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def run_artifact(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: [str(path) for path in paths],
                                  get_relative_path=lambda path: str(Path(path).relative_to(self.root)))
        headers, rows, _source = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_an_identifier_two_stores_hold_is_one_row(self):
        page, video = identifier('/_pages/one'), identifier('/_components/video/two')
        meter = self.file('files/datastore/article_meter.preferences_pb')
        meter.write_bytes(b'')
        prefs = self.file(f'shared_prefs/{PACKAGE}_preferences.xml')
        history = json.dumps([{'stellarId': page}, {'stellarId': video}]).replace('"', '&quot;')
        watched = json.dumps([{'stellarId': video}]).replace('"', '&quot;')
        prefs.write_text(f'<map><string name="PAGE_VIEW_HISTORY_IDS">{history}</string>'
                         f'<string name="WATCH_HISTORY.VIDEO_IDS">{watched}</string></map>', encoding='utf-8')
        stored = {'article_meter_set': json.dumps([page]), 'last_article_meter_reset_date': '20260101'}
        with mock.patch.object(cnn, '_preferences', return_value=stored):
            rows = self.run_artifact(cnn.cnnAndroidArticles, [meter, prefs])
        self.assertEqual([(row['Path'], row['Stored Under']) for row in rows], [
            ('/_pages/one', 'article_meter_set, PAGE_VIEW_HISTORY_IDS'),
            ('/_components/video/two', 'PAGE_VIEW_HISTORY_IDS, WATCH_HISTORY.VIDEO_IDS')])
        self.assertEqual([row['Meter Reset Date (as stored, no zone recorded)'] for row in rows], ['20260101', ''])

    def test_copies_that_differ_are_all_read_and_rollback_copies_stay_apart(self):
        views = ['data/data', 'data/user/0', 'data/misc_ce/0/rollback/7', 'data/misc_ce/10/rollback/7']
        meters = []
        for number, view in enumerate(views):
            path = self.root / view / PACKAGE / 'files/datastore/article_meter.preferences_pb'
            path.parent.mkdir(parents=True)
            path.write_bytes(bytes([number]))
            meters.append(path)
        stored = {str(path): {'article_meter_set': json.dumps([identifier('/_pages/shared'), identifier(f'/_pages/{n}')]),
                              'last_article_meter_reset_date': f'2026010{n + 1}'} for n, path in enumerate(meters)}
        with mock.patch.object(cnn, '_preferences', side_effect=lambda path: stored[str(path)]):
            rows = self.run_artifact(cnn.cnnAndroidArticles, meters)
        found = [(row['Path'], row['Meter Reset Date (as stored, no zone recorded)'], row['Android User']) for row in rows]
        live = '20260101, 20260102'
        self.assertEqual(found, [
            ('/_pages/shared', live, '0'), ('/_pages/0', '20260101', '0'), ('/_pages/1', '20260102', '0'),
            ('/_pages/shared', '20260103', ''), ('/_pages/2', '20260103', ''),
            ('/_pages/shared', '20260104', ''), ('/_pages/3', '20260104', '')])

    def test_an_export_that_starts_at_the_app_folder(self):
        names = ('article_meter', 'article_shown')
        paths = [self.root / PACKAGE / f'files/datastore/{name}.preferences_pb' for name in names]
        paths[0].parent.mkdir(parents=True)
        for path in paths:
            path.write_bytes(b'')
        page = identifier('/_pages/one')
        with mock.patch.object(cnn, '_preferences', return_value={'article_meter_set': json.dumps([page]), 'current_article': page}):
            rows = self.run_artifact(cnn.cnnAndroidArticles, paths)
        self.assertEqual([row['Stored Under'] for row in rows], ['article_meter_set, current_article'])

    def test_an_address_is_kept_whole(self):
        found = [match.group(1) or match.group(2) for match in map(cnn.URL.search, (
            'Navigation: Article | Headline: null | Url: https://e.com/a,b(c) | Paid: false',
            'Navigation: Loading(url=https://e.com/a,b(c), pageType=null)',
            'Navigation: Loading(url=https://e.com/a(c) pageType=null)',
            'Navigation: PageView(url=https://e.com/a,b)'))]
        self.assertEqual(found, ['https://e.com/a,b(c)', 'https://e.com/a,b(c)', 'https://e.com/a(c)', 'https://e.com/a,b'])

    def test_the_screen_log_of_a_split_report(self):
        log = ('867 State: foreground\n1500 $A$:{"name":"x"}\n'
               '2500 Navigation: Article | Headline: A title | Url: https://example.com/2026/01/01/a | Paid: false\n'
               '3000 Navigation: Video | Headline: null | Url: https://example.com/v | Type: x\n')
        report = json.dumps({'session': {'startedAt': 1767225600, 'events': [
            {'timestamp': 1767225601, 'log': {'content': log.split('$A$')[0]}},
            {'timestamp': 1767225604, 'log': {'content': log}}, {'timestamp': 1767225605}]}}).encode()
        path = self.file('databases/com.google.android.datatransport.events', 'data/user/10')
        con = sqlite3.connect(path)
        con.execute('CREATE TABLE events (_id INTEGER PRIMARY KEY, transport_name TEXT, payload BLOB, inline BOOLEAN)')
        con.execute('CREATE TABLE event_payloads (sequence_num INTEGER, event_id INTEGER, bytes BLOB)')
        con.executemany('INSERT INTO events VALUES (?, ?, ?, ?)', [
            (1, 'FIREBASE_CRASHLYTICS_REPORT', b'', 0), (2, 'OTHER', report, 1),
            (3, 'FIREBASE_CRASHLYTICS_REPORT', b'not json', 1)])
        con.executemany('INSERT INTO event_payloads VALUES (?, 1, ?)', [(2, report[50:]), (1, report[:50])])
        con.commit()
        con.close()
        rows = self.run_artifact(cnn.cnnAndroidScreenLog, [path])
        self.assertEqual([row['Event'] for row in rows], ['State: foreground', 'Article', 'Video'])
        self.assertEqual(rows[1]['Time (session start plus offset)'],
                         datetime(2026, 1, 1, 0, 0, 2, 500000, tzinfo=timezone.utc))
        self.assertEqual((rows[1]['Headline'], rows[1]['URL']), ('A title', 'https://example.com/2026/01/01/a'))
        self.assertEqual(rows[2]['Headline'], '')
        self.assertEqual({row['Android User'] for row in rows}, {'10'})


if __name__ == '__main__':
    unittest.main()
