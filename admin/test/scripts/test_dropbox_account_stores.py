"""Dropbox lists kept in the u<number> folders, and the cached picture of a thumbnail row."""
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts.artifacts import dropbox as artifact

APP = 'com.dropbox.android'


def database(root, relative, *statements):
    path = Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    for statement in statements:
        con.execute(statement)
    con.commit()
    con.close()
    return path


def context(root, paths):
    return SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                           get_relative_path=lambda p: str(Path(p).relative_to(root)))


class DropboxAccountStoresTest(unittest.TestCase):
    def test_recent_activity_of_two_accounts_and_two_users(self):
        with tempfile.TemporaryDirectory() as root:
            paths = [database(
                root, f'data/user/{user}/{APP}/u{account}/assistantrecents/recents.db',
                'CREATE TABLE recents(actionTimeStamp, eventType, isDir, fileName, filePath, '
                'sharedLinkName, sharedLinkUrl, isInVault)',
                f"INSERT INTO recents VALUES(1700000000123, 'ADD', 0, 'f{account}', '/f', NULL, NULL, 0)")
                for user, account in ((0, 11), (0, 22), (10, 11))]
            headers, rows, source = artifact.dropbox_recent_activity.__wrapped__(context(root, paths))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual([r[-2:] for r in rows], [('11', '0'), ('22', '0'), ('11', '10')])
        self.assertEqual(rows[0][0].isoformat(), '2023-11-14T22:13:20.123000+00:00')
        self.assertEqual(rows[0][2], 'File')
        self.assertEqual(len(source.splitlines()), 3)

    def test_shared_link_account_is_the_stored_one(self):
        with tempfile.TemporaryDirectory() as root:
            path = database(
                root, f'data/data/{APP}/global/viewedlinkshistory/viewedlinkhistorydir/viewed_links_history.db',
                'CREATE TABLE ViewedLinkEntry(userId, url, timestamp_ms, path, rlkey)',
                "INSERT INTO ViewedLinkEntry VALUES('33', 'https://x.example/s', 1700000000000, '/s', 'k')")
            headers, rows, _ = artifact.dropbox_shared_links_opened.__wrapped__(context(root, [path]))
        self.assertEqual(len(headers), 4)
        self.assertEqual(rows[0][1:], ('https://x.example/s', '33', '0'))

    def test_searches_views_and_uploads_read_their_columns(self):
        with tempfile.TemporaryDirectory() as root:
            base = f'data/data/{APP}/u7/'
            search = database(
                root, base + 'recentsearchesdir/recentSearches.db',
                'CREATE TABLE recent_search_queries(query, scope)',
                'CREATE TABLE recently_viewed_searches(title, scope, path, url, dateModified)',
                "INSERT INTO recent_search_queries VALUES('term', '/')",
                "INSERT INTO recently_viewed_searches VALUES('t', '/', '/t', 'u', 5)")
            views = database(
                root, base + 'fileviewlogger/file_view_logger.db',
                'CREATE TABLE file_views(viewOpType, actionTimeUtcMs, path, url, rev, isDir, source)',
                "INSERT INTO file_views VALUES(1, 1700000000000, '/a', NULL, 'r', 0, 2)")
            uploads = database(
                root, base + 'manualuploads/manual_uploads.db',
                'CREATE TABLE upload_tasks(enqueueTs, fileUri, path, mimeType, fileSizeInBytes, '
                'streamPosition, attemptCount, failureCount)',
                "INSERT INTO upload_tasks VALUES(NULL, 'content://a', '/a', 'image/jpeg', 9, 0, 1, 0)")
            for function, path, count in ((artifact.dropbox_searches, search, 2),
                                          (artifact.dropbox_file_views, views, 1),
                                          (artifact.dropbox_manual_uploads, uploads, 1)):
                headers, rows, _ = function.__wrapped__(context(root, [path]))
                self.assertEqual(len(rows), count)
                self.assertTrue(all(len(row) == len(headers) for row in rows))
                self.assertEqual(rows[0][-2:], ('7', '0'))

    def test_thumbnail_takes_the_picture_of_its_own_account_and_size(self):
        with tempfile.TemporaryDirectory() as root:
            paths = [database(
                root, f'data/data/{APP}/databases/{account}-db.db',
                'CREATE TABLE thumbnail_info(dropbox_canon_path, thumb_size, format, revision)',
                "INSERT INTO thumbnail_info VALUES('/pics/a.jpg', 'large', 'JPEG', 'r')",
                "INSERT INTO thumbnail_info VALUES('/pics/b.jpg', 'large', 'JPEG', 'r')")
                for account in (1, 2)]
            for account in (1, 2):
                picture = Path(root) / f'data/data/{APP}/cache/u{account}/tmp/Pics/A.jpg/large.jpg'
                picture.parent.mkdir(parents=True)
                picture.write_bytes(b'x')
                paths.append(picture)
            variant = Path(root) / f'data/data/{APP}/cache/u1/tmp/pics/a.jpg/large.png'
            variant.parent.mkdir(parents=True, exist_ok=True)
            variant.write_bytes(b'y')
            paths.append(variant)
            for name in ('Gone.png/large.jpg', 'Gone.png/large~case-0a1b2c3d.jpg'):
                extra = Path(root) / f'data/data/{APP}/cache/u1/tmp/{name}'
                extra.parent.mkdir(parents=True, exist_ok=True)
                extra.write_bytes(b'z')
                paths.append(extra)
            with patch.object(artifact, 'check_in_media', side_effect=lambda path, name: (path, name)):
                headers, rows, source = artifact.dropbox_thumbnails.__wrapped__(context(root, paths))
        self.assertTrue(source.endswith('Gone.png/large.jpg'))
        self.assertEqual(headers[0], ('Thumbnail', 'media'))
        self.assertEqual([(r[0] and (r[0][0].split('/cache/')[1], r[0][1]), r[1], r[-2]) for r in rows],
                         [(('u1/tmp/Pics/A.jpg/large.jpg', 'a.jpg'), '/pics/a.jpg', '1'),
                          (None, '/pics/b.jpg', '1'),
                          (('u2/tmp/Pics/A.jpg/large.jpg', 'a.jpg'), '/pics/a.jpg', '2'),
                          (None, '/pics/b.jpg', '2'),
                          (('u1/tmp/Gone.png/large.jpg', 'Gone.jpg'), '/Gone.png', '1')])
        self.assertEqual(rows[-1][2:], ('large', '', '', '1', '0'))

    def test_copies_that_differ_and_a_damaged_database_keep_their_rows(self):
        table = 'CREATE TABLE file_views(viewOpType, actionTimeUtcMs, path, url, rev, isDir, source)'
        views = 'fileviewlogger/file_view_logger.db'
        with tempfile.TemporaryDirectory() as root:
            paths = [database(root, f'data/{view}/{APP}/u7/{views}', table,
                              "INSERT INTO file_views(path) VALUES('/both')",
                              f"INSERT INTO file_views(path) VALUES('/{view[:4]}')") for view in ('data', 'user/0')]
            damaged = Path(root) / f'data/data/{APP}/u8/{views}'
            damaged.parent.mkdir(parents=True)
            damaged.write_bytes(b'SQLite format 3\0' + b'damaged ' * 1000)
            paths[1:1] = [damaged]
            _, rows, source = artifact.dropbox_file_views.__wrapped__(context(root, paths))
        self.assertEqual([r[1] for r in rows], ['/both', '/data', '/user'])
        self.assertEqual(len(source.splitlines()), 3)


if __name__ == '__main__':
    unittest.main()
