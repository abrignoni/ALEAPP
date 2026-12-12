"""Meta address book contacts (xccu_contacts.json) and the Instagram contact sync date.

The files are built in the shapes the artifacts read; every value is made up.
"""
import fnmatch
import json
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.artifacts import metaAddressBook as meta


class EvidenceContext:
    def __init__(self, root):
        self.root = root

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace('\\', '/')


def _varint(value):
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def _field(number, wire, payload):
    tag = _varint((number << 3) | wire)
    if wire == 0:
        return tag + _varint(payload)
    return tag + _varint(len(payload)) + payload


def preferences(entries):
    """An AndroidX DataStore PreferenceMap: entries of (key, field number, value)."""
    out = b''
    for key, number, value in entries:
        if isinstance(value, int):
            inner = _field(number, 0, value)
        else:
            inner = _field(number, 2, value.encode())
        out += _field(1, 2, _field(1, 2, key.encode()) + _field(2, 2, inner))
    return out


def contact(contact_id, display, first, last=None, points=()):
    entry = {'contactId': contact_id, 'displayName': display, 'firstName': first,
             'hash': 'h', 'hashWithoutContactPoints': 'h2',
             'contactPoints': {value: {'value': value, 'hash': 'p', 'type': kind} for kind, value in points}}
    if last is not None:
        entry['lastName'] = last
    return entry


class MetaAddressBookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'evidence'

    def tearDown(self):
        self.temp.cleanup()

    def write(self, rel, payload):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload if isinstance(payload, bytes) else json.dumps(payload).encode())
        return path

    def rows(self):
        context = EvidenceContext(self.root)
        headers, rows, source = meta.meta_address_book_contacts.__wrapped__(context)
        return [dict(zip(headers, row)) for row in rows], source

    def test_both_shapes_and_all_three_apps(self):
        self.write('data/data/com.facebook.katana/files/addressbook_xccu/111/xccu_contacts.json',
                   {'7': contact('7', 'A B', 'A', 'B', [('phone', '+10000000001'), ('email', 'a@x.test')])})
        self.write('data/data/com.instagram.android/files/addressbook_xccu/222/xccu_contacts.json',
                   {'8': contact('8', 'C', 'C', points=[('phone', '+10000000002')])})
        self.write('data/data/com.facebook.orca/files/addressbook/111/xccu_contacts.json',
                   {'contacts': {'9': contact('9', 'D E', 'D', 'E', [('PHONE', '+10000000003')])}})
        rows, source = self.rows()
        by_app = sorted((r['App'], r['Account Folder'], r['Contact ID'], r['Contact Point Type'],
                         r['Contact Point']) for r in rows)
        self.assertEqual(by_app, [
            ('Facebook', '111', '7', 'email', 'a@x.test'),
            ('Facebook', '111', '7', 'phone', '+10000000001'),
            ('Instagram', '222', '8', 'phone', '+10000000002'),
            ('Messenger', '111', '9', 'PHONE', '+10000000003'),
        ])
        instagram = [r for r in rows if r['App'] == 'Instagram'][0]
        self.assertEqual((instagram['Display Name'], instagram['First Name'], instagram['Last Name']), ('C', 'C', ''))
        self.assertEqual(len(source.split('\n')), 3)
        patterns = meta.__artifacts_v2__['meta_address_book_contacts']['paths']
        for path in EvidenceContext(self.root).get_files_found():
            rel = 'root/' + EvidenceContext(self.root).get_relative_path(path)
            self.assertTrue(any(fnmatch.fnmatch(rel, pattern) for pattern in patterns), rel)

    def test_contact_without_points_gets_one_row(self):
        self.write('data/data/com.facebook.katana/files/addressbook_xccu/1/xccu_contacts.json',
                   {'3': contact('3', 'No Point', 'No')})
        rows, _source = self.rows()
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]['Display Name'], rows[0]['Contact Point']), ('No Point', ''))

    def test_unreadable_file_is_logged_and_others_still_read(self):
        self.write('data/data/com.facebook.katana/files/addressbook_xccu/1/xccu_contacts.json', b'{not json')
        self.write('data/data/com.facebook.orca/files/addressbook/1/xccu_contacts.json',
                   {'3': contact('3', 'Kept', 'Kept', points=[('phone', '+10000000009')])})
        logged = []
        with mock.patch.object(meta, 'logfunc', side_effect=logged.append):
            rows, source = self.rows()
        self.assertEqual([r['Display Name'] for r in rows], ['Kept'])
        self.assertEqual(len(logged), 1)
        self.assertIn('JSONDecodeError', logged[0])
        self.assertTrue(source.endswith('orca/files/addressbook/1/xccu_contacts.json'))

    def test_a_file_outside_the_three_folders_is_not_read(self):
        self.write('data/data/com.example.other/files/addressbook_xccu/1/xccu_contacts.json',
                   {'3': contact('3', 'Other', 'Other', points=[('phone', '+10000000010')])})
        rows, source = self.rows()
        self.assertEqual((rows, source), ([], ''))


class InstagramSyncDateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'evidence'
        self.path = self.root / 'data/data/com.instagram.android/files/datastore/222_xccu.preferences_pb'
        self.path.parent.mkdir(parents=True)

    def tearDown(self):
        self.temp.cleanup()

    def run_artifact(self):
        return meta.instagram_contact_sync_date.__wrapped__(EvidenceContext(self.root))

    def test_sync_date_is_read_as_milliseconds(self):
        self.path.write_bytes(preferences([('222_xccu_root_hash', 5, 'abc'),
                                           ('222_last_sync_date', 4, 1767225600123)]))
        headers, rows, source = self.run_artifact()
        self.assertEqual(len(rows), 1)
        row = dict(zip([h[0] if isinstance(h, tuple) else h for h in headers], rows[0]))
        self.assertEqual(str(row['Last Sync Date']), '2026-01-01 00:00:00+00:00')
        self.assertEqual(row['Account Prefix'], '222')
        self.assertEqual(row['Last Sync Date (as stored)'], 1767225600123)
        self.assertTrue(source.endswith('222_xccu.preferences_pb'))
        patterns = meta.__artifacts_v2__['instagram_contact_sync_date']['paths']
        rel = 'root/' + EvidenceContext(self.root).get_relative_path(self.path)
        self.assertTrue(any(fnmatch.fnmatch(rel, pattern) for pattern in patterns))

    def test_file_without_the_key_gives_no_row(self):
        self.path.write_bytes(preferences([('222_xccu_root_hash', 5, 'abc')]))
        _headers, rows, source = self.run_artifact()
        self.assertEqual(rows, [])
        self.assertTrue(source.endswith('222_xccu.preferences_pb'))

    def test_damaged_file_is_logged(self):
        self.path.write_bytes(b'\x0a\xff\xff\xff\xff\x0f')
        logged = []
        with mock.patch.object(meta, 'logfunc', side_effect=logged.append):
            _headers, rows, source = self.run_artifact()
        self.assertEqual((rows, source), ([], ''))
        self.assertEqual(len(logged), 1)


if __name__ == '__main__':
    unittest.main()
