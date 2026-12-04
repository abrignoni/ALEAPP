"""coverMe reads kexin.db, dt_event.db and shared_prefs/kexin.xml of ws.coverme.im.

Every store is written here with invented values, so no value comes from an extraction. The cases are the
path patterns (with a nested decoy), the owner's stores under /data/data with a byte copy under
/data/user/0 (read once), a second Android user under /data/user/10 (its own rows), the exact rows of
each artifact, the artifacts whose first column is not a datetime off the timeline, a REAL infinity call
length, a numeric aeskey and JSON nested too deep (rows kept, the cell empty), and stores that are
not databases, lack their table or do not parse (logged by error type, left out of the source paths).
"""
import fnmatch
import json
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import coverMe as module

PKG = 'ws.coverme.im'
MS = 1_700_000_000_000  # 2023-11-14 22:13:20 UTC


def _at(seconds):
    return datetime.fromtimestamp(seconds, tz=timezone.utc)


def _kexin(path, user_id):
    db = sqlite3.connect(path)
    db.executescript('''
        CREATE TABLE successloginlogs (id INTEGER PRIMARY KEY, loginTime TEXT, location TEXT, isMainPassword INTEGER,
            messageSendNum INTEGER, phoneCallTime INTEGER, photoSendNum INTEGER, photoReceiveNum INTEGER,
            dataSend INTEGER, dataReceive INTEGER, authorityId INTEGER, userFaceImage TEXT);
        CREATE TABLE failedloginlogs (id INTEGER PRIMARY KEY, loginTime TEXT, failedPassword TEXT, userFaceImage TEXT,
            location TEXT, authorityId INTEGER);
        CREATE TABLE kexinuser (id INTEGER PRIMARY KEY, parentId INTEGER, isMainPassword INTEGER, password TEXT,
            data8 TEXT, question TEXT, voicePassword BLOB, aeskey BLOB, answer TEXT);
        CREATE TABLE myProfile (id INTEGER PRIMARY KEY, userId INTEGER, kexinId INTEGER, fullName TEXT, mobile TEXT,
            email TEXT, countryId INTEGER, gender INTEGER, birthday TEXT, city TEXT, state TEXT, company TEXT,
            aboutme TEXT, headPath TEXT, versionCode INTEGER, friendVersionCode INTEGER);
        CREATE TABLE setting (id INTEGER PRIMARY KEY, time INTEGER, key TEXT, value TEXT);
        CREATE TABLE tb_private_number (_id INTEGER PRIMARY KEY, gainTime INTEGER, expireTime INTEGER,
            phoneNumber TEXT, displayName TEXT, countryCode TEXT, areaCode TEXT, status INTEGER, primaryFlag INTEGER,
            silentFlag INTEGER, suspendFlag INTEGER, callForwardFlag INTEGER, forwardNumber TEXT,
            autoSMSReply INTEGER, autoSMSContent TEXT, payType INTEGER, userId TEXT);
        CREATE TABLE tb_private_trialcall (planId TEXT, startTime INTEGER, endTime INTEGER, phoneNumber TEXT,
            planName TEXT, planType INTEGER, productId TEXT, usedMinutesIn INTEGER, usedMinutesOut INTEGER,
            maxTotalMinutes INTEGER, usedTextsIn INTEGER, usedTextsOut INTEGER, maxTotalTexts INTEGER,
            expiration TEXT);
        CREATE TABLE tb_private_history (_id INTEGER PRIMARY KEY, call_time INTEGER, call_type INTEGER,
            call_length INTEGER, myPhone TEXT, friendPhone TEXT, my_country_code TEXT, friend_country_code TEXT,
            userId TEXT);
        CREATE TABLE chatgroup (id INTEGER PRIMARY KEY, groupId TEXT, groupOwnerId TEXT, groupType INTEGER,
            groupName TEXT, lastLockLevel INTEGER, lastLockTime INTEGER);
        CREATE TABLE chatgroupmessage (_id INTEGER PRIMARY KEY, time TEXT, lockBeginTime TEXT, chatGroupId INTEGER,
            isSelf INTEGER, chatterName TEXT, messgeType INTEGER, message TEXT, subMessage TEXT,
            isReadedFlag INTEGER, isDeleteFromRemote INTEGER, lockLevel INTEGER, aeskeyDecryptFailed INTEGER,
            jucoreMsgId INTEGER, messageHigh INTEGER, fileProgress TEXT);
        CREATE TABLE album (_id INTEGER PRIMARY KEY, albumName TEXT);
        CREATE TABLE albumdata (_id INTEGER PRIMARY KEY, imageUrl TEXT, videoUrl TEXT, videoFlag INTEGER,
            videoTime TEXT, receiveTime TEXT, aId INTEGER, albumType INTEGER, msgId INTEGER);
        CREATE TABLE secretary (id INTEGER PRIMARY KEY, time TEXT, type INTEGER, state INTEGER, level INTEGER,
            sender INTEGER, pre5 TEXT, content TEXT);
    ''')
    db.execute("INSERT INTO successloginlogs VALUES (1, '2023-11-14 17:13:20', '[1.5,2.5]', 1, 0, 0, 0, 0, 0, 0, 1, "
               "NULL)")
    db.execute("INSERT INTO failedloginlogs VALUES (1, '2023-11-14 17:20:00', '0000', NULL, NULL, NULL)")
    db.execute("INSERT INTO kexinuser VALUES (1, 0, 1, 'ab12', 'main', NULL, NULL, ?, NULL)", (b'k' * 64,))
    db.execute("INSERT INTO myProfile (id, userId, kexinId, fullName, countryId, gender, versionCode) "
               "VALUES (1, ?, 77, 'Y2lwaGVy\n', 1, 2, 5)", (user_id,))
    db.execute("INSERT INTO setting VALUES (1, ?, 'BindedEmail', 'someone@example.com')", (MS,))
    db.execute("INSERT INTO setting VALUES (2, ?, 'guidePageShown', '1')", (MS,))
    db.execute("INSERT INTO tb_private_number (_id, gainTime, expireTime, phoneNumber, displayName, status, "
               "primaryFlag, userId) VALUES (1, ?, ?, '5550100', 'Line', 0, 1, '1')", (MS, MS + 86_400_000))
    db.execute("INSERT INTO tb_private_trialcall (planId, startTime, endTime, phoneNumber, planName) "
               "VALUES ('p1', 1700000000, 1700086400, '5550100', 'Trial')")
    db.execute("INSERT INTO tb_private_history VALUES (1, ?, 3, 61500, 'bXk=\n', 'b3RoZXI=\n', '1', '1', '1')",
               (MS,))
    db.execute("INSERT INTO chatgroup VALUES (1, '5550199', '5550100', 10, NULL, 3, 0)")
    db.execute("INSERT INTO chatgroupmessage VALUES (1, '2023-11-14 17:13:20', NULL, 1, 1, NULL, 100, 'dGV4dA==\n', "
               "'dGV4dA==\n', 1, 0, 3, 0, 900, 0, NULL)")
    db.execute("INSERT INTO chatgroupmessage VALUES (2, '2023-11-14 17:14:00', '1.70000004E9', 1, 0, '5550199', 102, "
               "'cGlj\n', 'c3Vi\n', -1, -2, 3, 0, 901, -12, NULL)")
    db.execute("INSERT INTO album VALUES (1, 'YWxidW0=\n')")
    db.execute("INSERT INTO albumdata VALUES (1, 'images/hidden/1.dat', NULL, 0, NULL, NULL, 1, 0, 0)")
    db.execute("INSERT INTO secretary VALUES (1, '2023-11-14 17:00:00', 4, 1, 3, 0, NULL, 'c2Vj\n')")
    db.commit()
    db.close()


def _events(path):
    db = sqlite3.connect(path)
    db.execute('CREATE TABLE dt_event_list (id INTEGER PRIMARY KEY, data TEXT, appVersion TEXT, sessionid TEXT)')
    db.execute('INSERT INTO dt_event_list VALUES (225, ?, ?, ?)',
               (json.dumps({'time': MS, 'category': 'call', 'event': 'call_pstn_sender_end', 'value': 0,
                            'index': 1}), '2.8.49', 's1'))
    db.execute("INSERT INTO dt_event_list VALUES (226, 'not json', '2.8.49', 's1')")
    db.commit()
    db.close()


PREFS = '''<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<map>
    <boolean name="securitysettings_photo_intruder" value="true" />
    <long name="SecretaryLastLoginTime" value="1700000000000" />
    <string name="RegistTime">2023-11-14</string>
    <long name="currentUserId" value="1234567890123" />
    <boolean name="guide_shown" value="true" />
</map>
'''


class CoverMeTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _app(self, prefix, user_id=1):
        app = self.root / prefix / PKG
        (app / 'databases').mkdir(parents=True)
        (app / 'shared_prefs').mkdir()
        _kexin(str(app / 'databases' / 'kexin.db'), user_id)
        _events(str(app / 'databases' / 'dt_event.db'))
        (app / 'shared_prefs' / 'kexin.xml').write_text(PREFS, encoding='utf-8')
        return [str(app / 'databases' / 'kexin.db'), str(app / 'databases' / 'dt_event.db'),
                str(app / 'shared_prefs' / 'kexin.xml')]

    def _run(self, name, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return getattr(module, name).__wrapped__(context)

    def test_the_patterns_take_the_app_files_only(self):
        for name, meta in module.__artifacts_v2__.items():
            store = 'shared_prefs/kexin.xml' if name == 'coverme_protection_prefs' else (
                'databases/dt_event.db' if name == 'coverme_app_events' else 'databases/kexin.db')
            self.assertTrue(any(fnmatch.fnmatch(f'x/data/data/{PKG}/{store}', p) for p in meta['paths']), name)
            self.assertFalse(any(fnmatch.fnmatch(f'x/data/data/{PKG}.decoy/{store}', p) for p in meta['paths']),
                             name)

    def test_artifacts_without_a_datetime_first_column_are_off_the_timeline(self):
        for name, meta in module.__artifacts_v2__.items():
            headers, _, _ = self._run(name, [])
            first_is_time = isinstance(headers[0], tuple) and headers[0][1] == 'datetime'
            self.assertEqual(meta['output_types'] == 'standard', first_is_time, name)

    def test_owner_views_read_once_and_a_second_user_adds_its_rows(self):
        owner = self._app('data/data')
        shutil.copytree(self.root / 'data/data' / PKG, self.root / 'data/user/0' / PKG)
        mirror = [str(self.root / 'data/user/0' / pathlib.Path(path).relative_to(self.root / 'data/data'))
                  for path in owner]
        paths = owner + mirror + self._app('data/user/10', user_id=2)
        counts = {'coverme_success_logins': 1, 'coverme_failed_logins': 1, 'coverme_vault_passwords': 1,
                  'coverme_account': 1, 'coverme_settings': 1, 'coverme_protection_prefs': 4,
                  'coverme_private_numbers': 1, 'coverme_calling_plans': 1, 'coverme_private_calls': 1,
                  'coverme_chats': 1, 'coverme_messages': 2, 'coverme_hidden_album': 1, 'coverme_secretary': 1,
                  'coverme_app_events': 2}
        self.assertEqual(set(counts), set(module.__artifacts_v2__))
        for name, per_user in counts.items():
            headers, rows, source = self._run(name, paths)
            self.assertEqual(len(rows), 2 * per_user, name)
            users = headers.index('Android User')
            self.assertEqual(sorted({row[users] for row in rows}), ['0', '10'], name)
            self.assertEqual(len(source.split('\n')), 2, name)
            self.assertTrue(all(len(row) == len(headers) for row in rows), name)
        # both users hold Chat ID 5550199: the conversation key keeps them apart
        headers, rows, _ = self._run('coverme_messages', paths)
        self.assertEqual(headers[-1], 'Conversation (Android User / Chat Group ID)')
        self.assertEqual(sorted({row[-1] for row in rows}), ['0 / 1', '10 / 1'])

    def test_the_conversation_key_uses_the_local_chat_group_id(self):
        paths = self._app('data/data')
        db = sqlite3.connect(paths[0])
        # chatgroup 7 is gone and its local id equals another chat's groupId; one message has no chatGroupId
        db.execute("INSERT INTO chatgroup VALUES (2, '7', '5550100', 10, NULL, 3, 0)")
        db.execute("INSERT INTO chatgroupmessage VALUES (3, '2023-11-14 17:15:00', NULL, 7, 0, NULL, 100, 'x', 'x', "
                   "1, 0, 3, 0, 902, 0, NULL)")
        db.execute("INSERT INTO chatgroupmessage VALUES (4, '2023-11-14 17:16:00', NULL, 2, 0, NULL, 100, 'y', 'y', "
                   "1, 0, 3, 0, 903, 0, NULL)")
        db.execute("INSERT INTO chatgroupmessage VALUES (5, '2023-11-14 17:17:00', NULL, NULL, 0, NULL, 100, 'z', 'z', "
                   "1, 0, 3, 0, 904, 0, NULL)")
        db.commit()
        db.close()
        headers, rows, _ = self._run('coverme_messages', paths)
        shown = {row[headers.index('Record ID')]: (row[headers.index('Chat ID')], row[-1]) for row in rows}
        self.assertEqual(shown[3], (7, '0 / 7'))
        self.assertEqual(shown[4], ('7', '0 / 2'))
        self.assertEqual(shown[5], ('', '0 / message 5'))

    def test_a_protection_file_declaring_an_unknown_encoding_is_left_out(self):
        good = self._app('data/data')
        bad = self.root / 'data/user/10' / PKG / 'shared_prefs'
        bad.mkdir(parents=True)
        (bad / 'kexin.xml').write_bytes(b"<?xml version='1.0' encoding='no-such-encoding' ?><map />")
        _, rows, _ = self._run('coverme_protection_prefs', good + [str(bad / 'kexin.xml')])
        self.assertEqual({row[1] for row in rows}, {'0'})

    def test_the_rows_of_one_store(self):
        paths = self._app('data/data')
        _, rows, _ = self._run('coverme_messages', paths)
        self.assertEqual(rows[0], ('2023-11-14 17:13:20', '', 'Outgoing', '', 'dGV4dA==\n', '0', '5550199', 100, '',
                                   1, 0, 3, 0, 900, 0, '', 1, 1, '0 / 1'))
        self.assertEqual(rows[1][1], _at(1_700_000_040))
        self.assertEqual(rows[1][2:8], ('Incoming', '5550199', 'cGlj\n', '0', '5550199', 102))
        self.assertEqual(rows[1][8], 'c3Vi\n')

        _, rows, _ = self._run('coverme_private_calls', paths)
        self.assertEqual(rows, [(_at(1_700_000_000), _at(1_700_000_061), '0', 3, 61500, 'bXk=\n', 'b3RoZXI=\n', '1',
                                 '1', '1', 1)])

        _, rows, _ = self._run('coverme_settings', paths)
        self.assertEqual(rows, [(_at(1_700_000_000), '0', 'BindedEmail', 'someone@example.com', 1)])

        _, rows, _ = self._run('coverme_vault_passwords', paths)
        self.assertEqual(rows, [('0', 1, 0, 1, 'ab12', 'main', '', 'no', 64, '')])

        _, rows, _ = self._run('coverme_account', paths)
        self.assertEqual(rows, [('0', 1, 77, 'Y2lwaGVy\n', '', '', 1, '{"gender": 2, "versionCode": 5}', 1)])

        _, rows, _ = self._run('coverme_chats', paths)
        self.assertEqual(rows, [('2023-11-14 17:13:20', '2023-11-14 17:14:00', '0', 2, '5550199', '5550100', 10, '',
                                 3, 0, 1)])

        _, rows, _ = self._run('coverme_calling_plans', paths)
        self.assertEqual(rows[0][:4], (_at(1_700_000_000), _at(1_700_086_400), '0', '5550100'))

        _, rows, _ = self._run('coverme_hidden_album', paths)
        self.assertEqual(rows, [('0', 'images/hidden/1.dat', 0, '', '', 1, 'YWxidW0=\n', 0, 0, 1)])

        _, rows, _ = self._run('coverme_app_events', paths)
        self.assertEqual(rows[0], (_at(1_700_000_000), '0', 'call', 'call_pstn_sender_end', 0, 1, '2.8.49', 's1',
                                   225, ''))
        self.assertEqual(rows[1], ('', '0', '', '', '', '', '2.8.49', 's1', 226, 'not json'))

        _, rows, _ = self._run('coverme_protection_prefs', paths)
        self.assertEqual(rows, [('', '0', 'securitysettings_photo_intruder', 'true', 'boolean'),
                                (_at(1_700_000_000), '0', 'SecretaryLastLoginTime', '1700000000000', 'long'),
                                ('', '0', 'RegistTime', '2023-11-14', 'string'),
                                ('', '0', 'currentUserId', '1234567890123', 'long')])

    def test_album_path_falls_back_and_blob_profile_fields_are_hex(self):
        item = module._album_item(('i.dat', '', 1, None, None, None, 0, 0, 1, None))  # pylint: disable=protected-access
        self.assertEqual(item[0], 'i.dat')
        row = (1, 77, 'n', 'm', 'e', 2, 1, bytes([1, 255]), None, None, None, None, None, None, None, 1)
        other = module._account(row)[6]  # pylint: disable=protected-access
        self.assertEqual(json.loads(other), {'gender': 1, 'birthday': '01ff'})

    def test_odd_storage_classes_and_deep_json_keep_the_rows(self):
        call = module._call((1700000000000, 1, float('inf'), 'a', 'b'))  # pylint: disable=protected-access
        self.assertEqual(call[1:], ('', 1, float('inf'), 'a', 'b'))
        vault = module._vault((1, 'p', '', '', 'main', 1, None, 5, 'x'))  # pylint: disable=protected-access
        self.assertEqual(vault[-2:], ('', 'x'))
        self.assertEqual(module._json('[' * 100000), {})  # pylint: disable=protected-access

    def test_a_bad_store_is_logged_and_skipped(self):
        good = self._app('data/data')
        bad = self.root / 'data/user/10' / PKG
        (bad / 'databases').mkdir(parents=True)
        (bad / 'shared_prefs').mkdir()
        (bad / 'databases' / 'kexin.db').write_bytes(b'not a database at all, just bytes')
        empty = sqlite3.connect(str(bad / 'databases' / 'dt_event.db'))
        empty.execute('CREATE TABLE other (x)')
        empty.close()
        (bad / 'shared_prefs' / 'kexin.xml').write_text('<map', encoding='utf-8')
        paths = good + [str(bad / 'databases' / 'kexin.db'), str(bad / 'databases' / 'dt_event.db'),
                        str(bad / 'shared_prefs' / 'kexin.xml')]
        for name, store, error in (('coverme_messages', 'kexin.db', 'DatabaseError'),
                                   ('coverme_app_events', 'dt_event.db', 'OperationalError'),
                                   ('coverme_protection_prefs', 'kexin.xml', 'ParseError')):
            with mock.patch.object(module, 'logfunc') as log:
                headers, rows, source = self._run(name, paths)
            self.assertTrue(rows, name)
            users = headers.index('Android User')
            self.assertEqual({row[users] for row in rows}, {'0'}, name)
            self.assertEqual(sum(f'not read: {error}' in str(call) for call in log.call_args_list), 1, name)
            self.assertEqual(source, next(path for path in good if path.endswith(store)), name)


if __name__ == '__main__':
    unittest.main()
