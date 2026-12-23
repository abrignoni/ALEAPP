"""Records of Chromium's per-profile stores that share a key or have no folder of their own are all reported."""
import datetime
import pathlib
import sqlite3
import sys
import tempfile
import types
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
# pylint: disable=wrong-import-position
from admin.test.scripts.test_sdhms_stat_sources import context
from scripts.artifacts import chromePaymentsCustomerData as payments, chromiumFileSystem as storage, \
    chromiumNotifications as notifications, chromiumWebsiteUsage as usage

CHROME = 'com.android.chrome/app_chrome/Default'
SAMSUNG = 'com.sec.android.app.sbrowser/app_sbrowser/Default'
UTC = datetime.timezone.utc
WHEN = datetime.datetime(2024, 1, 2, 3, 4, 5, tzinfo=UTC)
STORED = (WHEN - datetime.datetime(1601, 1, 1, tzinfo=UTC)) // datetime.timedelta(microseconds=1)
LIVE = notifications.ccl_leveldb.KeyState.Live
DELETED = notifications.ccl_leveldb.KeyState.Deleted


def text(value):
    """A V8 one-byte string: tag, length, bytes."""
    return b'"' + bytes([len(value)]) + value.encode('latin-1')


def site_data(pairs, version):
    """A Blink-wrapped V8 object of string properties."""
    body = b'o' + b''.join(text(key) + text(value) for key, value in pairs) + b'{' + bytes([len(pairs)])
    trailer = b'\xfe' + bytes(12) if version >= 21 else b''
    return b'\xff' + bytes([version]) + trailer + b'\xff\x0f' + body


def varint(number):
    out = b''
    while number > 0x7f:
        out += bytes([number & 0x7f | 0x80])
        number >>= 7
    return out + bytes([number])


def protobuf(fields):
    """A protobuf message of int, bytes and nested dict fields."""
    out = b''
    for number, value in fields.items():
        if isinstance(value, int):
            out += varint(number << 3) + varint(value)
        else:
            value = protobuf(value) if isinstance(value, dict) else value
            out += varint(number << 3 | 2) + varint(len(value)) + value
    return out


def notification(title, created, data=b''):
    return protobuf({2: b'https://site.example/', 4: {1: title.encode(), 8: data}, 9: created})


def event(seconds, nanos, kind):
    return protobuf({2: {1: seconds, 2: nanos}, 3: kind})


class Database:
    """The part of RawLevelDb the readers use, over (key, sequence, state, value) records."""

    def __init__(self, records):
        self.records = records

    def iterate_records_raw(self):
        for key, seq, state, value in self.records:
            yield types.SimpleNamespace(user_key=key, seq=seq, state=state, value=value)

    def close(self):
        pass


class ChromiumStorageRecords(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def read(self, artifact, files):
        headers, rows, _ = artifact.__wrapped__(context(self.root, files))
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        for row in rows:
            self.assertEqual(len(row), len(names))
        return [dict(zip(names, row)) for row in rows]

    def file(self, relative, data=b''):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def quota(self, profile, rows):
        path = self.root / profile / 'WebStorage/QuotaManager'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE buckets(id INTEGER, storage_key, name, last_accessed, last_modified)')
        db.executemany('INSERT INTO buckets VALUES (?,?,?,?,?)', rows)
        db.commit()
        db.close()
        return path

    def leveldb(self, module, folder, records):
        marker = self.file(f'{folder}/CURRENT')
        with mock.patch.object(module.ccl_leveldb, 'RawLevelDb', lambda _folder: Database(records)):
            artifact = module.chromiumWebNotifications if module is notifications else module.chromiumWebsiteUsageEvents
            return self.read(artifact, [marker])

    def test_every_bucket_is_listed_with_or_without_a_file_system_folder(self):
        files = [self.quota(f'data/data/{CHROME}', [(10, 'https://b.example/^0https://top.example', '_default', STORED, STORED),
                                                    (2, 'https://a.example/', '_default', STORED, 0)]),
                 self.quota(f'data/user/150/{SAMSUNG}', [(1, 'https://c.example/', '_default', 0, 0)]),
                 self.file(f'data/user/11/{CHROME}/WebStorage/QuotaManager', b'not a database' * 90),
                 self.root / f'data/user/12/{CHROME}/WebStorage/QuotaManager',
                 self.file(f'data/data/{CHROME}/WebStorage/10/FileSystem/t/x'),
                 self.file(f'data/data/{CHROME}/WebStorage/77/FileSystem/t/x')]
        rows = self.read(storage.chromiumFileSystemBuckets, files)
        self.assertEqual(
            [(row['Bucket ID'], row['Site'], row['Top-Level Site'], row['Saved Entries'], row['Browser'],
              row['Android User']) for row in rows],
            [('2', 'https://a.example', '', '', 'Chrome', '0'),
             ('10', 'https://b.example', 'https://top.example', 0, 'Chrome', '0'),
             ('77', '', '', 0, 'Chrome', '0'),
             ('1', 'https://c.example', '', '', 'Samsung Internet', '150')])
        self.assertEqual((rows[0]['Bucket Last Accessed'], rows[0]['Bucket Last Modified']), (WHEN, ''))

    def test_a_bucket_whose_files_are_under_another_storage_view_is_one_row(self):
        row = (10, 'https://b.example/', '_default', STORED, STORED)
        files = [self.quota(f'data/data/{CHROME}', [row]), self.quota(f'data/user/0/{CHROME}', [row]),
                 self.file(f'data/user/0/{CHROME}/WebStorage/10/FileSystem/t/x')]
        for order in (files, files[::-1]):
            rows = self.read(storage.chromiumFileSystemBuckets, order)
            self.assertEqual([(row['Bucket ID'], row['Site'], row['Saved Entries']) for row in rows],
                             [('10', 'https://b.example', 0)])

    def test_entries_split_across_storage_views_are_each_counted_once(self):
        files = [self.quota(f'data/data/{CHROME}', [(10, 'https://b.example/', '_default', STORED, STORED)])]
        for view, letters in (('data/data', 't'), ('data/user/0', 'tp')):
            files += [self.file(f'{view}/{CHROME}/WebStorage/10/FileSystem/{letter}/Paths/{view[5:7]}{letter}')
                      for letter in letters]
        with mock.patch.object(storage, '_entries', lambda *_args: ({0: None, 1: None, 2: None}, {})):
            (row,) = self.read(storage.chromiumFileSystemBuckets, files)
        self.assertEqual(row['Saved Entries'], 4)

    def test_a_reused_notification_key_gives_a_row_per_notification(self):
        key = b'DATA:https://site.example/\0p#https://site.example/#1tag'
        rows = self.leveldb(notifications, f'data/data/{CHROME}/Platform Notifications', [
            (key, 1, LIVE, notification('first', STORED)), (key, 2, DELETED, b''),
            (key, 3, LIVE, notification('second', STORED + 1000000)),
            (key, 4, LIVE, notification('second clicked', STORED + 1000000)),
            (key, 4, LIVE, notification('second clicked', STORED + 1000000)), (key, 5, DELETED, b'')])
        self.assertEqual([(row['Title'], row['State']) for row in rows],
                         [('second clicked', 'Deleted, value kept'), ('first', 'Replaced, value kept')])

    def test_a_key_with_only_a_deletion_and_a_value_that_does_not_decode_keep_their_rows(self):
        rows = self.leveldb(notifications, f'data/user/10/{SAMSUNG}/Platform Notifications', [
            (b'DATA:https://a.example/\0p1', 1, DELETED, b''), (b'DATA:https://b.example/\0p1', 2, LIVE, b'\xff\xff')])
        self.assertEqual([(row['State'], row['Browser'], row['Android User']) for row in rows],
                         [('Deleted, key only', 'Samsung Internet', '10'), ('Live', 'Samsung Internet', '10')])

    @unittest.skipUnless(notifications.ccl_v8_value_deserializer, 'ccl_chromium_reader is not installed')
    def test_links_in_site_data_leave_out_tokens_and_pictures(self):
        pairs = (('access_token', 'secret'), ('badge', 'https://a.example/b.png'),
                 ('url', 'https://a.example/p?x=1&token=secret&y=2'),
                 ('back', 'https://a.example/#access_token=secret&state=x'))
        for version in (20, 21):
            with self.subTest(version=version):
                (row,) = self.leveldb(notifications, f'data/data/{CHROME}/Platform Notifications', [
                    (b'DATA:https://a.example/\0p1', 1, LIVE, notification('t', STORED, site_data(pairs, version)))])
                self.assertEqual(row['Links in Site Data'], 'https://a.example/p?x=1&token=[not shown]&y=2\n'
                                                            'https://a.example/#access_token=[not shown]&state=x')

    def test_damaged_site_data_leaves_only_the_links_blank(self):
        (row,) = self.leveldb(notifications, f'data/data/{CHROME}/Platform Notifications', [
            (b'DATA:https://a.example/\0p1', 1, LIVE, notification('t', STORED, b'\xff\x14\xff\x0fo"'))])
        self.assertEqual((row['Title'], row['Links in Site Data']), ('t', ''))

    def test_two_events_of_a_site_in_one_second_are_both_reported(self):
        key = b'5_01704164645_a.example'
        start, stop = event(1704164645, 100000000, 1), event(1704164645, 900000000, 2)
        rows = self.leveldb(usage, f'data/data/{CHROME}/shared_proto_db', [
            (key, 1, LIVE, start), (key, 2, LIVE, stop), (key, 2, LIVE, stop)])
        self.assertEqual([(row['Event'], row['State'], row['Event Time'].microsecond) for row in rows],
                         [('Stop browsing', 'Live', 900000), ('Start browsing', 'Overwritten, value kept', 100000)])

    def test_payments_customer_data_names_the_user_and_samsung_internet(self):
        files = []
        for place in (f'data/data/{CHROME}', f'data/user/10/{SAMSUNG}'):
            path = self.root / place / 'Web Data'
            path.parent.mkdir(parents=True)
            db = sqlite3.connect(path)
            db.execute('CREATE TABLE payments_customer_data(customer_id VARCHAR)')
            db.execute("INSERT INTO payments_customer_data VALUES ('1')")
            db.commit()
            db.close()
            files.append(path)
        rows = self.read(payments.get_chromePaymentsCustomerData, files)
        self.assertEqual([(row['Browser Name'], row['Android User']) for row in rows],
                         [('Chrome', '0'), ('Samsung Internet', '10')])


if __name__ == '__main__':
    unittest.main()
