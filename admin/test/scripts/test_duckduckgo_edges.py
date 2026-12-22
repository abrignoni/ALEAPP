"""Saved tab pages, days used, custom tabs and thumbnails without a usable filename timestamp."""
from pathlib import Path
import json
import sqlite3
import struct
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from PIL import Image
from scripts.artifacts import DuckDuckGo as artifact

PACKAGE = 'com.duckduckgo.mobile.android'
FILENAMES = ('1700000000000.jpg', 'not-a-time.jpg', '9'*100 + '.jpg')


def create_fixture(root):
    root = Path(root)
    app = root / 'CONSTRUCTED/data/data' / PACKAGE
    files = []
    path = app/'databases/app.db'
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE tabs (tabPreviewFile)')
    db.execute('INSERT INTO tabs VALUES (?)', (FILENAMES[0],))
    db.commit()
    db.close()
    files.append(path)
    for name in FILENAMES:
        path = app/'cache/tabPreviews/session'/name
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new('RGB', (4, 4), 'blue').save(path, format='JPEG')
        files.append(path)
    return files


class Context:
    def __init__(self, root, files):
        self.root, self.files = Path(root), files

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root))


def reader(source, query):
    connection = sqlite3.connect(source)
    try:
        return connection.execute(query).fetchall()
    finally:
        connection.close()


def padded(data, count=None):
    return struct.pack('<i', len(data) if count is None else count) + data + b'\0' * (-len(data) % 4)


def text16(value):
    return padded(value.encode('utf-16-le'), len(value.encode('utf-16-le')) // 2)


def page(version, current, url, title, loaded):
    entry = struct.pack('<i', current) if version >= 20250213 else b''
    entry += padded(url) + padded(url) + padded(b'https://from.example/') + struct.pack('<i', 1)
    entry += text16(title) + padded(b'state') + struct.pack('<i', 0) + padded(b'http://asked.example/') + padded(b'')
    entry += (padded(b'') if version >= 20151204 else b'') + struct.pack('<iqi', 0, loaded, 200)
    return entry + (padded(b'') if version >= 20260226 else b'')


def bundle(version, pages, selected=1):
    """A marshalled Bundle around a WebView state; pages are given oldest first."""
    if version >= 20250213:
        body = b''.join(page(version, int(i == selected), *p) for i, p in reversed(list(enumerate(pages))))
    else:
        body = struct.pack('<ii', len(pages), selected) + b''.join(page(version, 0, *p) for p in pages)
    state = struct.pack('<iI', len(body) + 4, version) + body
    key = 'WEBVIEW_CHROMIUM_STATE'
    raw_key = (key + '\0').encode('utf-16-le')
    parcel = b'BNDL' + struct.pack('<ii', 1, len(key)) + raw_key + b'\0' * (-len(raw_key) % 4)
    parcel += struct.pack('<i', 13) + padded(state)
    return struct.pack('<i', len(parcel)) + parcel


def database(root, user, name, *statements):
    path = Path(root) / f'data/user/{user}' / PACKAGE / 'databases' / name
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    for statement, *values in statements:
        db.execute(statement, values)
    db.commit()
    db.close()
    return path


class TestDuckDuckGoEdges(unittest.TestCase):
    def test_saved_pages_of_every_version_read_the_same(self):
        pages = [(b'https://one.example/', 'One', 13344473600000000),
                 (b'https://two.example/a', 'Tw\u00f6', 13344473601500000),
                 (b'https://three.example/ab', '', 0)]
        table = 'CREATE TABLE webview_sessions (tabId, sessionBundle, savedAt)'
        insert = 'INSERT INTO webview_sessions VALUES (?,?,?)'
        with tempfile.TemporaryDirectory() as directory:
            files = [database(directory, user, 'app.db', (table,),
                              *((insert, str(version), bundle(version, pages), 1700000000123)
                                for version in (20130814, 20151204, 20250213, 20260226)),
                              (insert, 'cut', bundle(20260226, pages)[:-80], 1),
                              (insert, 'newer', bundle(20300101, pages), 1),
                              (insert, 'none', None, 1))
                     for user in (0, 10)]
            with patch.object(artifact, 'logfunc') as log:
                headers, rows, _ = artifact.duckduckgo_tab_pages.__wrapped__(Context(directory, files))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(log.call_count, 6)
        self.assertEqual(len(rows), 2 * 4 * 3)
        by_tab = {}
        for row in rows:
            by_tab.setdefault((row[-2], row[-1]), []).append(row[:-2])
        self.assertEqual({user for _, user in by_tab}, {'0', '10'})
        first = by_tab['20130814', '0']
        self.assertTrue(all(value == first for value in by_tab.values()))
        self.assertEqual([r[3] for r in first], [p[0].decode() for p in pages])
        self.assertEqual([r[2] for r in first], ['One', 'Tw\u00f6', ''])
        self.assertEqual([r[4] for r in first], ['No', 'Yes', 'No'])
        self.assertEqual([r[5] for r in first], ['1 of 3', '2 of 3', '3 of 3'])
        self.assertEqual(first[1][0].isoformat(), '2023-11-14T22:13:21.500000+00:00')
        self.assertIsNone(first[2][0])
        self.assertEqual(first[0][1].isoformat(), '2023-11-14T22:13:20.123000+00:00')

    def test_custom_tab_and_a_store_without_tab_ids(self):
        entries = 'CREATE TABLE history_entries (id, url, title, isSerp, query)'
        with tempfile.TemporaryDirectory() as directory:
            files = [
                database(directory, 0, 'history.db', (entries,),
                         ('CREATE TABLE visits_list (historyEntryId, timestamp, tabId)',),
                         ("INSERT INTO history_entries VALUES (1, 'https://a.example', 'A', 0, NULL)",),
                         ("INSERT INTO visits_list VALUES (1, '2026-01-01T10:00:00', 'CustomTab-1')",),
                         ("INSERT INTO visits_list VALUES (1, '2026-01-01T11:00:00', 'tab')",),
                         ("INSERT INTO visits_list VALUES (1, '2026-01-01T12:00:00', '')",),
                         ("INSERT INTO visits_list VALUES (1, '2026-01-01T13:00:00', NULL)",)),
                database(directory, 10, 'history.db', (entries,),
                         ('CREATE TABLE visits_list (historyEntryId, timestamp)',),
                         ("INSERT INTO visits_list VALUES (1, '2026-01-02T10:00:00')",))]
            headers, rows, source = artifact.duckduckgo_history.__wrapped__(Context(directory, files))
        self.assertEqual(headers[-3:], ('Opened As Custom Tab', 'Tab ID', 'Android User'))
        self.assertEqual([r[-3:] for r in rows],
                         [('Yes', 'CustomTab-1', '0'), ('No', 'tab', '0'), ('', '', '0'),
                          ('', None, '0'), ('', '', '10')])
        self.assertEqual(source.splitlines(), [str(p) for p in files])

    def test_copies_that_differ_and_a_damaged_database_keep_their_rows(self):
        table = 'CREATE TABLE app_days_used (date, previous_date)'
        day = 'INSERT INTO app_days_used VALUES (?, NULL)'
        with tempfile.TemporaryDirectory() as directory:
            files = [database(directory, 0, 'app.db', (table,), (day, '2026-01-01'), (day, '2026-01-02')),
                     database(directory, 10, 'app.db'), database(directory, 11, 'app.db', (table,), (day, '2026-01-04'))]
            files[1].write_bytes(b'SQLite format 3\0' + b'damaged ' * 1000)
            other = Path(directory) / 'data/data' / PACKAGE / 'databases/app.db'
            other.parent.mkdir(parents=True)
            db = sqlite3.connect(other)
            db.execute(table)
            db.executemany(day, [('2026-01-01',), ('2026-01-03',)])
            db.commit()
            db.close()
            _, rows, _ = artifact.duckduckgo_days_used.__wrapped__(Context(directory, [*files, other]))
        self.assertEqual(sorted(rows), [('2026-01-01', '0'), ('2026-01-02', '0'), ('2026-01-03', '0'),
                                        ('2026-01-04', '11')])

    def test_saved_chats_of_storage_copies_that_differ(self):
        def store(folder):
            text = (Path(folder) / 'CURRENT').read_text(encoding='utf-8')
            chats = [{'chatId': chat, 'title': chat, 'model': 'm', 'messages': [
                {'role': 'user', 'createdAt': '2026-01-01T10:00:00.000Z', 'content': chat}]} for chat in text.split()]
            record = SimpleNamespace(seq=1, user_key=b'_https://duckduckgo.com\0\1savedAIChats',
                                     value=b'\1' + json.dumps({'chats': chats}).encode(),
                                     origin_file=Path(folder) / '000003.log')
            return SimpleNamespace(iterate_records_raw=lambda: [record])

        with tempfile.TemporaryDirectory() as directory:
            files = []
            for view, text in (('data/data', 'both first'), ('data/user/0', 'both second')):
                path = Path(directory) / view / PACKAGE / 'app_webview/Default/Local Storage/leveldb/CURRENT'
                path.parent.mkdir(parents=True)
                path.write_text(text, encoding='utf-8')
                files.append(path)
            with patch.object(artifact.ccl_leveldb, 'RawLevelDb', side_effect=store):
                headers, rows, source = artifact.duckduckgo_duckai.__wrapped__(Context(directory, files))
        self.assertEqual([r[headers.index('Title')] for r in rows], ['both', 'first', 'second'])
        self.assertEqual(len(source.splitlines()), 2)

    def test_days_used_of_every_user(self):
        table = 'CREATE TABLE app_days_used (date, previous_date)'
        with tempfile.TemporaryDirectory() as directory:
            files = [database(directory, user, 'app.db', (table,),
                              ('INSERT INTO app_days_used VALUES (?, NULL)', f'2026-01-0{user // 10 + 1}'))
                     for user in (0, 10)]
            _, rows, _ = artifact.duckduckgo_days_used.__wrapped__(Context(directory, files))
        self.assertEqual(rows, [('2026-01-01', '0'), ('2026-01-02', '10')])

    def test_mixed_names_preserve_images_with_blank_unknown_times(self):
        with tempfile.TemporaryDirectory() as directory:
            files = create_fixture(directory)
            files = [p for p in files if p.suffix == '.jpg' or p.name == 'app.db']
            with patch.object(artifact, 'get_sqlite_db_records', side_effect=reader), \
                 patch.object(artifact, 'check_in_media', side_effect=lambda p, _: 'media:'+Path(p).name), \
                 patch.object(artifact, 'logfunc') as log:
                headers, rows, _ = artifact.duckduckgo_thumbnails.__wrapped__(Context(directory, files))
        self.assertEqual(headers[0], ('Timestamp (UTC)', 'datetime'))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0][0], '2023-11-14 22:13:20')
        self.assertEqual(rows[0][1], 'Yes')
        self.assertEqual([r[0] for r in rows[1:]], [None, None])
        self.assertEqual([r[3] for r in rows], list(FILENAMES))
        self.assertTrue(all(r[2] and r[4] == '0' for r in rows))
        self.assertEqual(log.call_count, 2)

    def test_thumbnail_only_input_never_queries_an_image(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'not-a-time.jpg'
            path.write_bytes(b'fixture')
            with patch.object(artifact, 'get_sqlite_db_records') as query, \
                 patch.object(artifact, 'check_in_media', return_value='media'), \
                 patch.object(artifact, 'logfunc'):
                _, rows, _ = artifact.duckduckgo_thumbnails.__wrapped__(Context(directory, [path]))
            query.assert_not_called()
        self.assertEqual(len(rows), 1)
        self.assertIsNone(rows[0][0])


if __name__ == '__main__':
    unittest.main()
