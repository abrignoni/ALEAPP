"""Telekom Mail: messages and attachments from telekom-database and files/attachments.

Each test builds a small app data folder with a subset of the columns the app writes and runs the artifacts
through the folder seeker. The values are made up for the test.
"""
import fnmatch
import json
import sqlite3
import sys
import tempfile
import unittest
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.artifacts import telekomMail as tk
from scripts.context import Context
from scripts.search_files import FileSeekerDir, FileSeekerZip

PKG = 'de.telekom.mail'
PNG = b'\x89PNG\r\n\x1a\n' + b'\x00' * 32
MS = 1767225600000  # 2026-01-01 00:00:00 UTC
ACCOUNT = '000000000000-0001'


class EvidenceContext:
    def __init__(self, root, seeker):
        self.root = root
        self.seeker = seeker

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace('\\', '/')

    def get_seeker(self):
        return self.seeker


def database(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute('''CREATE TABLE Mail (id INTEGER PRIMARY KEY, xguid TEXT, messageId TEXT, accountId TEXT,
        folderPath TEXT, subject TEXT, recipients TEXT, dateAndTime INTEGER, hasAttachments INTEGER,
        isForwarded INTEGER, priority TEXT, isAnswered INTEGER, isRead INTEGER, isReadLocally INTEGER,
        isDeletedLocally INTEGER, previewText TEXT, outboxState TEXT, attachments TEXT,
        sender_name TEXT, sender_address TEXT, html TEXT, plain TEXT, reply_to_name TEXT,
        reply_to_address TEXT)''')
    db.execute('CREATE TABLE Folder (accountId TEXT, name TEXT, path TEXT)')
    db.execute('CREATE TABLE Account (accountId TEXT, email TEXT)')
    db.execute("INSERT INTO Folder VALUES (?, 'Posteingang', 'INBOX')", (ACCOUNT,))
    db.execute("INSERT INTO Account VALUES (?, 'me@example.com')", (ACCOUNT,))
    uri = f'content://de.telekom.mail.fileprovider/internal_files/attachments/{ACCOUNT}/INBOX/mail%3A%3A2/fulls/0/logo'
    attachments = json.dumps([
        {'fileName': 'logo', 'mediaType': 'image', 'subType': 'png', 'sizeInBytes': 40, 'isInline': True,
         'index': 0, 'full': {'path': uri, 'status': 'NotAvailable'}, 'preview': {'path': '', 'status': ''}},
        {'fileName': 'gone', 'mediaType': 'image', 'subType': 'png', 'sizeInBytes': 40, 'isInline': True,
         'index': 1, 'full': {'path': uri.replace('/0/logo', '/1/gone'), 'status': 'NotAvailable'},
         'preview': {'path': '', 'status': ''}}])
    recipients = json.dumps([{'address': 'to@example.com', 'type': 'to'},
                             {'address': 'cc@example.com', 'type': 'cc', 'name': 'Cc Name'}])
    db.execute('''INSERT INTO Mail (id, xguid, messageId, accountId, folderPath, subject, recipients,
        dateAndTime, hasAttachments, isForwarded, priority, isAnswered, isRead, isDeletedLocally,
        previewText, attachments, sender_name, sender_address, html) VALUES
        (2, 'x', 'm', ?, 'INBOX', 'Hi', ?, ?, 0, 0, 'NORMAL', 0, 1, 0, 'Pre', ?, 'Sender',
         'from@example.com', '<div>Hello <a href="https://example.com">there</a></div>')''',
               (ACCOUNT, recipients, MS, attachments))
    db.commit()
    db.close()


@unittest.skipIf(sys.platform == 'win32', 'the fixture uses the app\'s mail:: folder names, which Windows refuses')
class TelekomMailTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        app = self.root / 'data' / 'data' / PKG
        database(app / 'databases' / 'telekom-database')
        files = app / 'files' / 'attachments' / ACCOUNT
        (files / 'INBOX' / 'mail::2' / 'fulls' / '0').mkdir(parents=True)
        (files / 'INBOX' / 'mail::2' / 'fulls' / '0' / 'logo').write_bytes(PNG)
        (files / 'INBOX' / 'Sent' / 'mail::abc' / 'previews' / '3').mkdir(parents=True)
        (files / 'INBOX' / 'Sent' / 'mail::abc' / 'previews' / '3' / 'pic.jpeg').write_bytes(PNG)

    def tearDown(self):
        self.temp.cleanup()

    def run_artifact(self, function):
        with tempfile.TemporaryDirectory() as staging:
            seeker = FileSeekerDir(str(self.root), staging)
            context = EvidenceContext(self.root, seeker)
            patterns = tk.__artifacts_v2__[function.__name__]['paths']
            for path in context.get_files_found():
                relative = 'root/' + context.get_relative_path(path)
                self.assertTrue(any(fnmatch.fnmatch(relative, p) for p in patterns), relative)
            with patch.object(tk, 'check_in_media', side_effect=lambda path, _name: 'media:' + Path(path).name):
                headers, rows, _source = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        self.assertTrue(all(len(row) == len(names) for row in rows))
        return [dict(zip(names, row)) for row in rows]

    def test_messages(self):
        rows = self.run_artifact(tk.telekom_mail_messages)
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['Date'], datetime(2026, 1, 1, tzinfo=timezone.utc))
        self.assertEqual((row['Body Text'], row['Body Format']), ('Hello there', 'HTML'))
        self.assertEqual((row['To'], row['Cc']), ('to@example.com', 'Cc Name <cc@example.com>'))
        self.assertEqual((row['Folder Name'], row['Account Email']), ('Posteingang', 'me@example.com'))
        self.assertEqual((row['Attachment'], row['Attachments Listed']), ('media:logo', 2))

    def test_attachments_link_by_recorded_path_and_keep_unnamed_files(self):
        rows = self.run_artifact(tk.telekom_mail_attachments)
        self.assertEqual(len(rows), 3)
        named = {row['File Name']: row for row in rows if row['Named by a Mail'] == 'Yes'}
        self.assertEqual((named['logo']['Media'], named['logo']['Media Format']), ('media:logo', 'PNG'))
        self.assertEqual(named['gone']['Media Format'], 'File not in extraction')
        unnamed = [row for row in rows if row['Named by a Mail'] == 'No']
        self.assertEqual(len(unnamed), 1)
        self.assertEqual((unnamed[0]['Copy'], unnamed[0]['Mail Folder Path'], unnamed[0]['Attachment Index'],
                          unnamed[0]['Media Format']), ('Preview', 'INBOX/Sent', '3', 'PNG'))
        self.assertEqual(unnamed[0]['Database'], '')
        live = Path('data', 'data', PKG, 'databases', 'telekom-database')
        self.assertTrue(all(Path(row['Database']) == live for row in named.values()))

    def test_rollback_copy_keeps_its_own_identical_attachment(self):
        app = self.root / 'data' / 'misc_ce' / '0' / 'rollback' / '7' / PKG
        snapshot = app / 'databases' / 'telekom-database'
        database(snapshot)
        held = app / 'files' / 'attachments' / ACCOUNT / 'INBOX' / 'mail::2' / 'fulls' / '0'
        held.mkdir(parents=True)
        (held / 'logo').write_bytes(PNG)
        db = sqlite3.connect(snapshot)
        db.execute("UPDATE Mail SET subject = 'Older'")
        db.commit()
        db.close()
        rows = [row for row in self.run_artifact(tk.telekom_mail_messages) if row['Subject'] == 'Older']
        self.assertEqual([row['Attachment'] for row in rows], ['media:logo'])

    def test_copies_are_joined_within_each_copy(self):
        second = self.root / 'data' / 'user' / '0' / PKG / 'databases' / 'telekom-database'
        database(second)
        db = sqlite3.connect(second)
        db.execute("UPDATE Mail SET subject = 'Changed'")
        db.execute("UPDATE Folder SET name = 'Renamed'")
        db.commit()
        db.close()
        rows = self.run_artifact(tk.telekom_mail_messages)
        self.assertEqual(sorted((row['Subject'], row['Folder Name']) for row in rows),
                         [('Changed', 'Renamed'), ('Hi', 'Posteingang')])
        self.assertEqual(sorted((row['Subject'], Path(row['Database']).parts[1]) for row in rows),
                         [('Changed', 'user'), ('Hi', 'data')])

    def test_identical_rollback_copy_adds_no_unnamed_files(self):
        app = self.root / 'data' / 'misc_ce' / '0' / 'rollback' / '7' / PKG
        database(app / 'databases' / 'telekom-database')
        held = app / 'files' / 'attachments' / ACCOUNT / 'INBOX' / 'mail::2' / 'fulls' / '0'
        held.mkdir(parents=True)
        (held / 'logo').write_bytes(PNG)
        rows = self.run_artifact(tk.telekom_mail_attachments)
        self.assertEqual(sorted((row['File Name'], row['Named by a Mail']) for row in rows),
                         [('gone', 'Yes'), ('logo', 'Yes'), ('pic.jpeg', 'No')])

    def test_repeated_snapshot_with_a_differing_file_keeps_the_mail_link(self):
        app = self.root / 'data' / 'misc_ce' / '0' / 'rollback' / '7' / PKG
        database(app / 'databases' / 'telekom-database')
        held = app / 'files' / 'attachments' / ACCOUNT / 'INBOX' / 'mail::2' / 'fulls' / '0'
        held.mkdir(parents=True)
        (held / 'logo').write_bytes(PNG + b'different')
        rows = [row for row in self.run_artifact(tk.telekom_mail_attachments) if row['File Name'] == 'logo']
        self.assertEqual(sorted((row['Named by a Mail'], row['Mail Subject'], row['File Size (bytes)']) for row in rows),
                         [('Yes', 'Hi', 40), ('Yes', 'Hi', 49)])
        # The snapshot's database repeated the live one and was not kept, so its file is listed
        # with the live database's mail and names that database.
        live = Path('data', 'data', PKG, 'databases', 'telekom-database')
        self.assertEqual([Path(row['Database']) for row in rows], [live, live])

    def test_provider_uri_outside_its_roots_is_not_followed(self):
        self.assertIsNone(tk._provider_tail(  # pylint: disable=protected-access
            'content://de.telekom.mail.fileprovider/external_files/Download/x'))
        self.assertIsNone(tk._provider_tail(  # pylint: disable=protected-access
            'content://de.telekom.mail.fileprovider/internal_files/../databases/x'))
        self.assertIsNone(tk._provider_tail(  # pylint: disable=protected-access
            'content://de.telekom.mail.fileprovider/cache/x'))


class TelekomMailZipTest(unittest.TestCase):
    """The same app folder staged from a zip, where the seeker writes mail:: folders as mail__.

    Runs on every platform: the zip holds the app's names, and only the staged copies are
    renamed, so the artifact has to link them by the evidence name."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        Context.clear()
        self.temp.cleanup()

    def run_artifact(self, function, members):
        run = Path(tempfile.mkdtemp(dir=self.root))
        archive = run / 'evidence.zip'
        with zipfile.ZipFile(archive, 'w') as zf:
            for name, data in members.items():
                zf.writestr(name, data)
        staging = run / 'staged'
        staging.mkdir()
        seeker = FileSeekerZip(str(archive), str(staging))
        try:
            files = [path for pattern in tk.__artifacts_v2__[function.__name__]['paths']
                     for path in seeker.search(pattern)]
            self.assertTrue(any('mail__2' in path for path in files))
            Context.set_seeker(seeker)
            Context.set_data_folder(str(staging))
            Context.set_files_found(files)
            with patch.object(tk, 'check_in_media', side_effect=lambda path, _name: 'media:' + Path(path).name):
                headers, rows, _source = function.__wrapped__(Context)
        finally:
            seeker.cleanup()
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        return [dict(zip(names, row)) for row in rows]

    def members(self):
        db = self.root / 'telekom-database'
        database(db)
        base = f'data/data/{PKG}'
        return {f'{base}/databases/telekom-database': db.read_bytes(),
                f'{base}/files/attachments/{ACCOUNT}/INBOX/mail::2/fulls/0/logo': PNG}

    def test_a_renamed_staged_folder_still_links_the_attachment(self):
        members = self.members()
        rows = self.run_artifact(tk.telekom_mail_attachments, members)
        named = {row['File Name']: row for row in rows}
        self.assertEqual((named['logo']['Media'], named['logo']['Named by a Mail']), ('media:logo', 'Yes'))
        self.assertEqual(named['gone']['Media Format'], 'File not in extraction')
        self.assertEqual([row['Attachment'] for row in self.run_artifact(tk.telekom_mail_messages, members)],
                         ['media:logo'])


if __name__ == '__main__':
    unittest.main()
