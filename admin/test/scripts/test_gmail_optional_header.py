"""Actual SQLite/zlib/protobuf rows retain emails without optional header mappings.

The stores are written here with invented values; the items table has the schema of the public
test images. The last test adds a thread of two messages, one with a two-entry field 4, and a second
thread summary that names one of them again, to check the address columns, the thread sender and the
labels. The name "Instagram" is one the decoder reads as a nested message when the field has no type. The
next adds a message without a server id, which takes no summary entry, not even one without an id, and a
summary id that is not UTF-8, which takes no message.
"""
from pathlib import Path
import sqlite3
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts.gmailEmails import gmailDownloadRequests, gmailEmails, gmailLabels  # pylint: disable=wrong-import-position
from scripts.context import Context  # pylint: disable=wrong-import-position
from scripts.ilapfuncs import decode_protobuf  # pylint: disable=wrong-import-position

MESSAGE_SCHEMA = '''CREATE TABLE item_messages(row_id INTEGER PRIMARY KEY AUTOINCREMENT,
server_perm_id TEXT,items_row_id INTEGER,message_proto BLOB,zipped_message_proto BLOB,
is_missing_details INTEGER,write_sequence_id INTEGER,message_details_external_storage_id TEXT,
is_invalidated INTEGER,legacy_storage_id INTEGER)'''
ATTACHMENT_SCHEMA = '''CREATE TABLE item_message_attachments(row_id INTEGER PRIMARY KEY AUTOINCREMENT,
item_messages_row_id INTEGER,is_synced INTEGER,attachment_url TEXT,attachment_cache_key TEXT,
attachment_file_name TEXT,attachment_hash TEXT,message_synced_time_ms INTEGER)'''
# The items table as the public test images hold it
ITEMS_SCHEMA = '''CREATE TABLE "items" ("row_id" INTEGER PRIMARY KEY ON CONFLICT ABORT AUTOINCREMENT,
"server_perm_id" TEXT, "item_summary_proto" BLOB, "recurrence_id" TEXT, "hidden" INTEGER,
"write_sequence_id" INTEGER, "server_version" INTEGER, "parent_server_perm_id" TEXT,
"legacy_storage_id" INTEGER, "legacy_first_message_storage_id" INTEGER)'''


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


def wire(header='valid'):
    data = integer(17, 1700000000123)
    data += binary(1, binary(2, b'recipient@example.org') + binary(3, b'Recipient'))
    data += binary(5, b'Subject')
    data += binary(6, binary(2, binary(3, binary(2, b'<p>body <a href="https://example.org">link</a></p>'))))
    if header == 'valid':
        data += binary(11, binary(8, b'mailer') + binary(9, b'signer') +
                       binary(15, b'Reply Name') + binary(17, b'reply@example.org'))
    elif header == 'integer':
        data += integer(11, 7)
    elif header == 'bytes':
        data += binary(11, b'opaque header')
    elif header == 'list':
        data += integer(11, 7) + integer(11, 8)
    elif header == 'empty':
        data += binary(11, b'')
    return b'\0' + zlib.compress(data)


def make_database(root, edge=True, suffix='123', storage='data/data'):
    path = Path(root) / (storage + '/com.google.android.gm/databases/bigTopDataDB.' + suffix)
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute(MESSAGE_SCHEMA)
    con.execute(ATTACHMENT_SCHEMA)
    variants = ['valid', 'absent', 'integer', 'bytes', 'list', 'empty', 'valid'] if edge else ['valid', 'valid']
    for i, header in enumerate(variants, 1):
        identifier = 'duplicate' if i in [2, 3] else ('long\n' + 'x' * 200 if i == 4 else str(i))
        con.execute('INSERT INTO item_messages VALUES(?,?,?,?,?,?,?,?,?,?)',
                    (i, identifier, None, None, wire(header), 0, 0, None, 0, None))
    con.execute('INSERT INTO item_messages VALUES(?,?,?,?,?,?,?,?,?,?)',
                (99, 'NULL-proto', None, None, None, 0, 0, None, 0, None))
    con.executemany('INSERT INTO item_message_attachments VALUES(?,?,?,?,?,?,?,?)', [
        (1, 1, 0, None, None, 'noname', None, 0),
        (2, 1, 0, None, None, 'missing.txt', None, 0)])
    con.commit()
    assert con.execute('PRAGMA quick_check').fetchone()[0] == 'ok'
    con.close()
    return path, variants


def parse(paths, root, artifact=gmailEmails):
    return artifact.__wrapped__(SimpleNamespace(
        get_files_found=lambda: list(map(str, paths)),
        get_relative_path=lambda p: str(Path(p).relative_to(root))))


class GmailOptionalHeaderTest(unittest.TestCase):
    def setUp(self):
        self.original_data_folder = Context.get_data_folder()

    def tearDown(self):
        Context.set_data_folder(self.original_data_folder)

    def test_actual_wire_missing_and_unsupported_headers_keep_join_occurrences(self):
        with tempfile.TemporaryDirectory() as root:
            Context.set_data_folder(root)
            path, variants = make_database(root)
            with patch('scripts.artifacts.gmailEmails.logfunc') as log:
                headers, rows, source = parse([path], root)
            self.assertEqual(len(headers), 23)
            self.assertEqual(headers[0], ('Timestamp', 'datetime'))
            self.assertEqual(headers[15:20], ('Field 2 Addresses', 'Field 4 Addresses', 'Thread Sender',
                                              'Thread Sender Name', 'Labels'))
            self.assertEqual(headers[20:], ('Message ID', 'In Reply To ID', 'Android User'))
            self.assertEqual(source, str(path))
            self.assertEqual(len(rows), 8)
            self.assertEqual([r[3] for r in rows[:4]], ['1', '1', 'duplicate', 'duplicate'])
            self.assertCountEqual([r[7] for r in rows[:2]], ['', 'missing.txt'])
            self.assertTrue(all(r[4] == 'body link [1]' for r in rows))
            self.assertTrue(all(r[5] == '[1] https://example.org' for r in rows))
            self.assertTrue(all(r[8:10] == ('recipient@example.org', 'Recipient') for r in rows))
            self.assertTrue(all(r[12] == 'Subject' for r in rows))
            # No thread summary table in this store: the new columns stay blank
            self.assertTrue(all(r[15:20] == ('',) * 5 for r in rows))
            self.assertTrue(all(r[-1] == '0' for r in rows))
            for row in [rows[0], rows[1], rows[-1]]:
                self.assertEqual(row[10:12] + row[13:15],
                                 ('reply@example.org', 'Reply Name', 'mailer', 'signer'))
            for row in rows[2:-1]:
                self.assertEqual(row[10:12] + row[13:15], ('', '', '', ''))
            decoded = [decode_protobuf(zlib.decompress(wire(v)[1:]))[0] for v in variants]
            unsupported = [m['11'] for m in decoded if '11' in m and not isinstance(m['11'], dict)]
            self.assertEqual(log.call_count, len(unsupported))
            for call in log.call_args_list:
                diagnostic = call.args[0]
                self.assertNotIn(root, diagnostic)
                self.assertNotIn('\n', diagnostic)
                self.assertLess(len(diagnostic), 500)
                self.assertIn('header columns omitted', diagnostic)
            self.assertNotIn('NULL-proto', str(rows))

    def test_valid_later_store_and_unchanged_no_attachment_cells(self):
        with tempfile.TemporaryDirectory() as root:
            Context.set_data_folder(root)
            first, _ = make_database(root)
            second, _ = make_database(root, edge=False, suffix='456')
            with patch('scripts.artifacts.gmailEmails.logfunc'):
                _, rows, sources = parse([second, first], root)
            self.assertEqual(len(rows), 11)
            self.assertEqual(sources.splitlines(), [str(first), str(second)])
            self.assertEqual([r[2] for r in rows[-3:]], ['456'] * 3)
            self.assertEqual(rows[-1][6:8], ('', ''))
            self.assertEqual(rows[-1][10:12], ('reply@example.org', 'Reply Name'))

    def test_every_address_entry_and_the_thread_summary(self):
        with tempfile.TemporaryDirectory() as root:
            Context.set_data_folder(root)
            path = Path(root) / 'data/data/com.google.android.gm/databases/bigTopDataDB.789'
            path.parent.mkdir(parents=True, exist_ok=True)

            def message(field_2, field_4):
                return b'\0' + zlib.compress(integer(17, 1700000000123)
                                             + binary(1, binary(2, b'a@example.org') + binary(3, b'A'))
                                             + field_2 + field_4 + binary(5, b'Subject'))

            def entry(server_id, address, name, *labels):
                return binary(2, binary(1, server_id) + binary(2, binary(2, address) + binary(3, name))
                              + b''.join(binary(4, label) for label in labels))

            first = message(binary(2, binary(2, b'c@example.org')),
                            binary(4, binary(2, b'r@example.org') + binary(3, b'Instagram'))
                            + binary(4, binary(2, b's@example.org') + binary(3, b'Sam')))
            second = message(b'', binary(4, binary(2, b't@example.org')))
            # Thread 1 holds both messages; thread 2 names m-1 again with other labels
            thread = (entry(b'm-1', b'from@example.org', b'Instagram', b'^i', b'^u')
                      + entry(b'm-2', b'other@example.org', b'Robin', b'^f'))
            other = entry(b'm-1', b'wrong@example.org', b'Wrong', b'^k')
            con = sqlite3.connect(path)
            con.execute(MESSAGE_SCHEMA)
            con.execute(ATTACHMENT_SCHEMA)
            con.execute(ITEMS_SCHEMA)
            for row_id, server_id, items_row_id, blob in ((1, 'm-1', 1, first), (2, 'm-2', 1, second),
                                                          (3, 'm-3', 3, second)):
                con.execute('INSERT INTO item_messages VALUES(?,?,?,?,?,?,?,?,?,?)',
                            (row_id, server_id, items_row_id, None, blob, 0, 0, None, 0, None))
            con.execute('INSERT INTO items(row_id, server_perm_id, item_summary_proto) VALUES(?,?,?)',
                        (1, 'thread-1', b'\0' + zlib.compress(thread)))
            con.execute('INSERT INTO items(row_id, server_perm_id, item_summary_proto) VALUES(?,?,?)',
                        (2, 'thread-2', b'\0' + zlib.compress(other)))
            con.commit()
            con.close()
            with patch('scripts.artifacts.gmailEmails.logfunc') as log:
                _, rows, _ = parse([path], root)
            self.assertEqual(log.call_count, 0)
            self.assertEqual([r[3] for r in rows], ['m-1', 'm-2', 'm-3'])
            self.assertEqual(rows[0][8:10], ('a@example.org', 'A'))
            self.assertEqual(rows[0][15:20], ('c@example.org', 'Instagram <r@example.org>\nSam <s@example.org>',
                                              'from@example.org', 'Instagram', '^i ^u'))
            self.assertEqual(rows[1][15:20], ('', 't@example.org', 'other@example.org', 'Robin', '^f'))
            # m-3 names an items row that is not there
            self.assertEqual(rows[2][15:20], ('', 't@example.org', '', '', ''))

    def test_a_message_without_a_server_id_takes_no_summary_entry(self):
        with tempfile.TemporaryDirectory() as root:
            Context.set_data_folder(root)
            path = Path(root) / 'data/data/com.google.android.gm/databases/bigTopDataDB.790'
            path.parent.mkdir(parents=True, exist_ok=True)
            blob = b'\0' + zlib.compress(integer(17, 1700000000123) + binary(5, b'Subject'))
            no_id = binary(2, binary(2, binary(2, b'x@example.org') + binary(3, b'X')) + binary(4, b'^i'))
            con = sqlite3.connect(path)
            con.execute(MESSAGE_SCHEMA)
            con.execute(ATTACHMENT_SCHEMA)
            con.execute(ITEMS_SCHEMA)
            con.executemany('INSERT INTO item_messages VALUES(?,?,?,?,?,?,?,?,?,?)',
                            [(1, None, 1, None, blob, 0, 0, None, 0, None),
                             (2, 'm-2', 2, None, blob, 0, 0, None, 0, None)])
            con.execute('INSERT INTO items(row_id, server_perm_id, item_summary_proto) VALUES(?,?,?)',
                        (1, 'thread-1', b'\0' + zlib.compress(no_id)))
            con.commit()
            con.close()
            with patch('scripts.artifacts.gmailEmails.logfunc'):
                _, rows, _ = parse([path], root)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0][17:20], ('', '', ''))

    def test_a_malformed_summary_id_takes_no_message(self):
        with tempfile.TemporaryDirectory() as root:
            Context.set_data_folder(root)
            path = Path(root) / 'data/data/com.google.android.gm/databases/bigTopDataDB.791'
            path.parent.mkdir(parents=True, exist_ok=True)
            odd = b'\0' + zlib.compress(integer(17, 1700000000123) + binary(5, b'Subject'))
            summary = binary(2, binary(1, b'm-\xff') + binary(2, binary(2, b'wrong@example.org')) + binary(4, b'^k'))
            con = sqlite3.connect(path)
            con.execute(MESSAGE_SCHEMA)
            con.execute(ATTACHMENT_SCHEMA)
            con.execute(ITEMS_SCHEMA)
            # the stored id holds a literal replacement character, the summary id the byte 0xff
            con.execute('INSERT INTO item_messages VALUES(?,?,?,?,?,?,?,?,?,?)',
                        (1, 'm-\ufffd', 1, None, odd, 0, 0, None, 0, None))
            con.execute('INSERT INTO items(row_id, server_perm_id, item_summary_proto) VALUES(?,?,?)',
                        (1, 'thread-1', b'\0' + zlib.compress(summary)))
            con.commit()
            con.close()
            with patch('scripts.artifacts.gmailEmails.logfunc'):
                _, rows, _ = parse([path], root)
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0][15:20], ('', '', '', '', ''))

    def test_one_account_under_two_android_users_is_told_apart(self):
        with tempfile.TemporaryDirectory() as root:
            Context.set_data_folder(root)
            stores = [make_database(root, edge=False, storage=storage)[0]
                      for storage in ('data/data', 'data/user/10')]
            downloaders = []
            for store in stores:
                con = sqlite3.connect(store)
                con.execute('CREATE TABLE label_counts(label_server_perm_id TEXT, unread_count INTEGER, '
                            'total_count INTEGER, unseen_count INTEGER)')
                con.execute("INSERT INTO label_counts VALUES('^i', 0, 2, 0)")
                con.commit()
                con.close()
                downloader = store.with_name('downloader.db')
                con = sqlite3.connect(downloader)
                con.execute('CREATE TABLE download_requests(request_time_ms INTEGER, account_name TEXT, type TEXT, '
                            'caller_id TEXT, url TEXT, target_file_path TEXT, target_file_size INTEGER, priority INTEGER)')
                con.execute("INSERT INTO download_requests VALUES(1700000000000, 'a', 't', 'c', 'u', 'p', 1, 0)")
                con.commit()
                con.close()
                downloaders.append(downloader)
            for artifact, paths, per_store in ((gmailEmails, stores, 3), (gmailLabels, stores, 1),
                                               (gmailDownloadRequests, downloaders, 1)):
                with patch('scripts.artifacts.gmailEmails.logfunc'):
                    headers, rows, _ = parse(paths, root, artifact)
                self.assertEqual(headers[-1], 'Android User')
                self.assertTrue(all(len(row) == len(headers) for row in rows))
                self.assertEqual(sorted(row[-1] for row in rows), ['0'] * per_store + ['10'] * per_store)

if __name__ == '__main__':
    unittest.main()
