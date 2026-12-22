"""Dust account rows and Element X log activity, over storage copies, users and damaged files."""
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import dust, elementX

DUST = 'com.radicalapps.cyberdust'
LOGS = 'io.element.android.x/cache/logs'
ROOM = '!room:example.org'
BASE = 'https://m.example.org/_matrix/client/v3/'


class Case(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)

    def put(self, name, data):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data, encoding='utf-8')
        return path

    def run_artifact(self, artifact):
        files = sorted(str(p) for p in self.root.rglob('*') if p.is_file())
        context = SimpleNamespace(
            get_files_found=lambda: files,
            get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        headers, rows, source = artifact.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertTrue(all(len(row) == len(names) for row in rows))
        return [dict(zip(names, row)) for row in rows], source


def prefs(**values):
    return '<map>' + ''.join(f'<string name="{k}">{v}</string>' for k, v in values.items()) + '</map>'


class DustAccount(Case):
    def account(self, view, name, account='A1', **more):
        self.put(f'{view}/{DUST}/shared_prefs/AppPreferences.xml',
                 prefs(loggedInAccountId=account, loggedInAccountUsername=name, lastToken='SECRET', **more))

    def firebase(self, view, account):
        record = json.dumps({'cachedTokenState': 'SECRET', 'userInfos': [json.dumps({'userId': account})],
                             'userMetadata': {'creationTimestamp': 1700000000000,
                                              'lastSignInTimestamp': 1700000001000}}).replace('"', '&quot;')
        self.put(f'{view}/{DUST}/shared_prefs/com.google.firebase.auth.api.Store.X.xml',
                 prefs(**{'com.google.firebase.auth.FIREBASE_USER': record}))

    def database(self, view, account, url):
        path = self.root / f'{view}/{DUST}/databases/room-db'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute('create table UserPhotoUrls(id, photoUrl, updatedTime)')
        db.execute('insert into UserPhotoUrls values(?,?,1700000002000)', (account, url))
        db.commit()
        db.close()

    def test_users_and_copies(self):
        self.account('data/data', 'owner')
        self.account('data/user/0', 'owner')
        self.account('data/user/10', 'second', 'B2')
        self.firebase('data/data', 'A1')
        self.firebase('data/user/10', 'SOMEONE-ELSE')
        self.database('data/data', 'A1', 'https://p')
        self.database('data/user/10', 'A1', 'https://not-theirs')
        rows, source = self.run_artifact(dust.dust_account)
        self.assertEqual([(r['Username'], r['Android User'], r['Picture URL'], bool(r['Firebase Account Created']))
                          for r in rows], [('owner', '0', 'https://p', True), ('second', '10', '', False)])
        self.assertNotIn('SECRET', repr(rows))
        self.assertEqual(len(source.split('\n')), 4)

    def test_copies_that_differ_are_both_read(self):
        self.account('data/data', 'old')
        self.account('data/user/0', 'new')
        rows, _ = self.run_artifact(dust.dust_account)
        self.assertEqual([r['Username'] for r in rows], ['old', 'new'])

    def test_each_copy_keeps_its_own_account_records(self):
        for view, name, account in (('data/data', 'a', 'A1'), ('data/user/0', 'b', 'B2')):
            self.account(view, name, account)
            self.firebase(view, account)
            self.database(view, account, f'https://{name}')
        self.database('data_mirror/data_ce/null/0', 'A1', 'https://other')
        rows, _ = self.run_artifact(dust.dust_account)
        self.assertEqual([(r['Username'], r['Picture URL'], bool(r['Firebase Account Created'])) for r in rows],
                         [('a', 'https://a', True), ('b', 'https://b', True)])

    def test_damaged_files_do_not_stop_another_user(self):
        self.put(f'data/data/{DUST}/shared_prefs/AppPreferences.xml', '<map><string')
        self.put(f'data/user/10/{DUST}/databases/room-db', 'not a database')
        self.put(f'data/user/10/{DUST}/shared_prefs/com.google.firebase.auth.api.Store.X.xml', prefs(xFIREBASE_USER='AAEC'))
        self.account('data/user/10', 'second')
        rows, _ = self.run_artifact(dust.dust_account)
        self.assertEqual([r['Username'] for r in rows], ['second'])

    def test_package_folder_alone(self):
        self.account('.', 'owner')
        self.firebase('.', 'A1')
        self.database('.', 'A1', 'https://p')
        rows, _ = self.run_artifact(dust.dust_account)
        self.assertEqual([(r['Username'], bool(r['Firebase Last Sign-in']), r['Picture URL'], r['Android User']) for r in rows],
                         [('owner', True, 'https://p', '')])


def line(second, kind, request, method, path, status=None, span=''):
    text = {'out': 'DEBUG x: Sending request num_attempt=1', 'again': 'DEBUG x: Sending request num_attempt=2',
            'in': 'DEBUG x: Got response'}[kind]
    tail = f' status={status}' if status else ''
    return (f'2026-01-02T03:04:{second:02d}.5Z {text} | f.rs:1 | spans: {span}send{{config=C request_id="REQ-{request}" '
            f'method={method} uri="{BASE}{path}" request_size="2B"{tail}}}\n')


class ElementX(Case):
    def test_send_retry_failure_and_typing(self):
        send = f'rooms/{ROOM}/send/m.room.encrypted/t1'
        self.put(f'data/data/{LOGS}/logs.1.log', ''.join([
            line(1, 'out', 5, 'PUT', send), line(2, 'again', 5, 'PUT', send),
            line(3, 'in', 5, 'PUT', send, 200),
            f'2026-01-02T03:04:04Z  INFO r: Sent event in room | spans: s{{room_id="{ROOM}" transaction_id="t1" e=true event_id="$e1"}}\n',
            line(5, 'out', 6, 'PUT', f'rooms/{ROOM}/typing/@u:example.org', span='typing_notice{typing=false} > '),
            line(6, 'in', 7, 'PUT', 'rooms/%21r%3Aexample.org/redact/%24e1/t2', 200),
            line(7, 'out', 8, 'POST', f'rooms/{ROOM}/leave'),
            line(8, 'out', 9, 'POST', 'keys/query')]))
        rows, _ = self.run_artifact(elementX.elementx_activity)
        self.assertEqual([(r['Activity'], r['Event ID'], r['Server Status']) for r in rows], [
            ('Sent to room', '$e1', '200'), ('Stopped typing', '', ''),
            ('Redacted an event', '$e1', '200'), ('Left room', '', '')])
        self.assertEqual((rows[0]['Timestamp'].second, rows[0]['Timestamp'].microsecond), (1, 500000))
        self.assertEqual(rows[2]['Room'], '!r:example.org')

    def test_a_longer_copy_of_one_log_adds_only_its_own_lines(self):
        read = f'rooms/{ROOM}/receipt/m.read/$e'
        first, answer = line(1, 'out', 1, 'POST', read), line(2, 'in', 1, 'POST', read, 200)
        self.put(f'data/data/{LOGS}/logs.1.log', first)
        self.put(f'data/user/0/{LOGS}/logs.1.log', first + answer)
        self.put(f'data/user/10/{LOGS}/logs.1.log', first)
        rows, _ = self.run_artifact(elementX.elementx_activity)
        self.assertEqual([(r['Server Status'], r['Android User']) for r in rows], [('200', '0'), ('', '10')])
        identifiers, _ = self.run_artifact(elementX.elementx_log_identifiers)
        self.assertEqual([(r['Identifier'], r['Regex Match Count'], r['Android User']) for r in identifiers],
                         [(ROOM, 2, '0'), (ROOM, 1, '10')])

    def test_a_copy_cut_inside_a_line_does_not_repeat_the_request(self):
        out = line(1, 'out', 1, 'POST', f'rooms/{ROOM}/receipt/m.read/$e')
        whole = out + line(2, 'in', 1, 'POST', f'rooms/{ROOM}/receipt/m.read/$e', 200)
        for cut, full in (('data/data', 'data/user/0'), ('data/user/0', 'data/data')):
            self.put(f'{cut}/{LOGS}/logs.1.log', out[:-8])
            self.put(f'{full}/{LOGS}/logs.1.log', whole)
            rows, _ = self.run_artifact(elementX.elementx_activity)
            self.assertEqual([r['Server Status'] for r in rows], ['200'])


if __name__ == '__main__':
    unittest.main()
