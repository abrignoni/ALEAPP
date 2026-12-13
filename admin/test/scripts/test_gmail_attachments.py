"""Gmail attachment entries (message field 14) become rows, linked to the files the app kept for them.

The stores and files are written here with invented values, in the table layout of the public test
images. The cases cover a stored file that is the recorded attachment, one that is not, an entry without
a file, a message with one entry and with several, one app instance per Android user, another app with the
same folder layout, and records that cannot be read.
"""
import hashlib
from pathlib import Path
import sqlite3
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts.gmailEmails import gmailAttachments, gmailEmails  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position

GMAIL = 'com.google.android.gm'
KEY_A = '0a0a0a0a_0b0b0b0b_0c0c0c0c_0d0d0d0d_0e0e0e0e'
KEY_B = '1a1a1a1a_1b1b1b1b_1c1c1c1c_1d1d1d1d_1e1e1e1e'


def varint(value):
    output = bytearray()
    while value > 127:
        output.append((value & 127) | 128)
        value >>= 7
    return bytes(output) + bytes([value])


def integer(field, value):
    return varint(field << 3) + varint(value)


def binary(field, value):
    return varint((field << 3) | 2) + varint(len(value)) + value


def attachment(name, mime_type, content, key, sha256=None):
    digest = hashlib.sha256(content).hexdigest() if sha256 is None else sha256
    detail = (binary(3, name.encode()) + binary(4, mime_type.encode()) + integer(5, len(content))
              + binary(6, binary(2, key.encode()) + binary(4, digest.encode())))
    return binary(14, binary(1, binary(2, b'0.1') + binary(4, detail)))


def message(*entries, reply_to=b''):
    data = integer(17, 1700000000123) + binary(5, b'Subject') + binary(8, b'<one@example.org>')
    if reply_to:
        data += binary(9, reply_to)
    return b'\0' + zlib.compress(data + b''.join(entries))


def make_store(root, blobs, storage='data/data', package=GMAIL, suffix='123'):
    path = Path(root) / storage / package / f'databases/bigTopDataDB.{suffix}'
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute('''CREATE TABLE item_messages(row_id INTEGER PRIMARY KEY AUTOINCREMENT, server_perm_id TEXT,
    items_row_id INTEGER, message_proto BLOB, zipped_message_proto BLOB, is_missing_details INTEGER,
    write_sequence_id INTEGER, message_details_external_storage_id TEXT, is_invalidated INTEGER,
    legacy_storage_id INTEGER)''')
    con.execute('''CREATE TABLE item_message_attachments(row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_messages_row_id INTEGER, is_synced INTEGER, attachment_url TEXT, attachment_cache_key TEXT,
    attachment_file_name TEXT, attachment_hash TEXT, message_synced_time_ms INTEGER)''')
    con.execute('CREATE TABLE items(row_id INTEGER PRIMARY KEY, item_summary_proto BLOB)')
    summary = binary(2, binary(1, b'm-1') + binary(2, binary(2, b'from@example.org')))
    con.execute('INSERT INTO items VALUES(1, ?)', (summary,))
    con.executemany('INSERT INTO item_messages(server_perm_id, items_row_id, zipped_message_proto) VALUES(?,1,?)',
                    [(f'm-{number}', blob) for number, blob in enumerate(blobs, 1)])
    con.commit()
    con.close()
    return path


def keep_file(root, folder, name, content, storage='data/data', package=GMAIL):
    path = Path(root) / storage / package / 'files/downloads/f00d/attachments' / folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


class GmailAttachmentsTest(unittest.TestCase):
    def setUp(self):
        original = Context.get_data_folder()
        self.addCleanup(Context.set_data_folder, original)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name
        Context.set_data_folder(self.root)

    def parse(self, paths, artifact=gmailAttachments):
        context = SimpleNamespace(get_files_found=lambda: list(map(str, paths)),
                                  get_relative_path=lambda path: str(Path(path).relative_to(self.root)))
        with patch('scripts.artifacts.gmailEmails.check_in_media', side_effect=lambda path, name='': f'ref:{name}'), \
                patch('scripts.artifacts.gmailEmails.logfunc') as log:
            headers, rows, source = artifact.__wrapped__(context)
        names = [header if isinstance(header, str) else header[0] for header in headers]
        self.assertTrue(all(len(row) == len(names) for row in rows))
        return [dict(zip(names, row)) for row in rows], log, source

    def test_the_recorded_file_another_file_and_no_file(self):
        store = make_store(self.root, [
            message(attachment('a.gif', 'image/gif', b'gif bytes', KEY_A),
                    attachment('b.docx', 'application/msword', b'document', KEY_B)),
            message(attachment('c.pdf', 'application/pdf', b'pdf', 'no_such_folder')),
            message()])
        kept = [keep_file(self.root, f'd_0_0_{KEY_A}', 'a.gif', b'gif bytes'),
                keep_file(self.root, f'd_720_480_{KEY_B}', 'b_docx.png', b'picture of a page')]
        rows, log, source = self.parse([store, *kept])
        self.assertEqual(log.call_count, 0)
        self.assertEqual(source, str(store))
        self.assertEqual([row['Attachment Name'] for row in rows], ['a.gif', 'b.docx', 'c.pdf'])
        self.assertEqual([row['MIME Type'] for row in rows], ['image/gif', 'application/msword', 'application/pdf'])
        self.assertEqual([row['Size'] for row in rows], [9, 8, 3])
        self.assertEqual(rows[0]['SHA-256 (as stored)'], hashlib.sha256(b'gif bytes').hexdigest())
        self.assertEqual([row['Stored Attachment'] for row in rows], [['ref:a.gif'], '', ''])
        self.assertEqual([row['Other Stored File'] for row in rows], ['', ['ref:b_docx.png'], ''])
        self.assertEqual([row['Stored File Not Compared'] for row in rows], ['', '', ''])
        self.assertEqual(rows[1]['Stored File Paths'],
                         f'data/data/{GMAIL}/files/downloads/f00d/attachments/d_720_480_{KEY_B}/b_docx.png')
        self.assertEqual(rows[2]['Stored File Paths'], '')
        # the thread summary names m-1 only
        self.assertEqual([row['Thread Sender'] for row in rows], ['from@example.org', 'from@example.org', ''])
        self.assertEqual(rows[0]['Timestamp'].isoformat(), '2023-11-14T22:13:20.123000+00:00')

    def test_the_original_and_a_picture_of_it_share_a_row(self):
        store = make_store(self.root, [message(attachment('a.pdf', 'application/pdf', b'pdf', KEY_A))])
        kept = [keep_file(self.root, f'd_0_0_{KEY_A}', 'a.pdf', b'pdf'),
                keep_file(self.root, f'd_720_480_{KEY_A}', 'a_pdf.png', b'picture')]
        rows, _, _ = self.parse([store, *kept])
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Stored Attachment'], ['ref:a.pdf'])
        self.assertEqual(rows[0]['Other Stored File'], ['ref:a_pdf.png'])
        self.assertEqual(len(rows[0]['Stored File Paths'].splitlines()), 2)

    def test_files_stay_with_their_own_app_instance(self):
        blob = message(attachment('a.gif', 'image/gif', b'gif bytes', KEY_A))
        other = 'com.example.mail'
        paths = [make_store(self.root, [blob]), make_store(self.root, [blob], storage='data/user/10'),
                 keep_file(self.root, f'd_0_0_{KEY_A}', 'a.gif', b'gif bytes', storage='data/user/10'),
                 keep_file(self.root, f'd_0_0_{KEY_A}', 'a.gif', b'gif bytes', package=other)]
        rows, _, _ = self.parse(paths)
        self.assertEqual([(row['Android User'], row['Stored Attachment']) for row in rows],
                         [('0', ''), ('10', ['ref:a.gif'])])

    def test_an_entry_without_a_key_or_hash_claims_no_match(self):
        store = make_store(self.root, [message(attachment('a.gif', 'image/gif', b'x', ''),
                                               attachment('b.gif', 'image/gif', b'x', KEY_B, sha256=''))])
        kept = [keep_file(self.root, f'd_0_0_{KEY_A}', 'a.gif', b'x'),
                keep_file(self.root, f'd_0_0_{KEY_B}', 'b.gif', b'x')]
        rows, _, _ = self.parse([store, *kept])
        # a file with no stored hash to compare with is not reported as a different file
        self.assertEqual([(row['Stored Attachment'], row['Other Stored File'], row['Stored File Not Compared'])
                          for row in rows], [('', '', ''), ('', '', ['ref:b.gif'])])

    def test_a_file_that_cannot_be_hashed_is_not_compared(self):
        store = make_store(self.root, [message(attachment('a.gif', 'image/gif', b'x', KEY_A))])
        kept = keep_file(self.root, f'd_0_0_{KEY_A}', 'a.gif', b'x')
        with patch('scripts.artifacts.gmailEmails._sha256_of', return_value=''):
            rows, _, _ = self.parse([store, kept])
        self.assertEqual([(row['Stored Attachment'], row['Other Stored File'], row['Stored File Not Compared'])
                          for row in rows], [('', '', ['ref:a.gif'])])

    def test_texts_that_read_as_nested_messages_are_kept(self):
        text = b'\x0a\x03abc'  # also a valid message: field 1 holding three bytes
        blob = b'\0' + zlib.compress(integer(17, 1700000000123) + binary(5, text) + binary(8, text) + binary(9, text)
                                     + attachment('a.gif', 'image/gif', b'x', KEY_A))
        store = make_store(self.root, [blob])
        rows, _, _ = self.parse([store])
        self.assertEqual([row['Subject Line'] for row in rows], [text.decode()])
        rows, _, _ = self.parse([store], gmailEmails)
        self.assertEqual([(row['Message ID'], row['In Reply To ID']) for row in rows], [(text.decode(), text.decode())])

    def test_unreadable_records_are_logged_and_the_rest_kept(self):
        good = attachment('a.gif', 'image/gif', b'x', KEY_A)
        store = make_store(self.root, [b'\0not zlib', message(integer(14, 7)), message(good), None])
        rows, log, _ = self.parse([store])
        self.assertEqual([row['Email ID'] for row in rows], ['m-3'])
        self.assertEqual(log.call_count, 2)
        for call in log.call_args_list:
            self.assertNotIn(self.root, call.args[0])

    def test_the_message_reports_its_own_id_and_the_id_it_answers(self):
        store = make_store(self.root, [message(), message(reply_to=b'<one@example.org>')])
        rows, _, _ = self.parse([store], gmailEmails)
        self.assertEqual([(row['Message ID'], row['In Reply To ID']) for row in rows],
                         [('<one@example.org>', ''), ('<one@example.org>', '<one@example.org>')])


if __name__ == '__main__':
    unittest.main()
