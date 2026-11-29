"""KakaoTalk for Android: field decryption, user database passphrase and media links.

Every fixture here is synthetic. The databases are written with the app's schemes as the
module implements them, so the round trip shows the reader and the schemes agree; the
known-answer test pins the key derivation to an independent implementation.
"""
import base64
import hashlib
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from Crypto.Cipher import AES  # pylint: disable=wrong-import-position
from scripts.artifacts import kakaoTalk  # pylint: disable=wrong-import-position

try:
    from sqlcipher3 import dbapi2 as sqlcipher
except ImportError:  # pragma: no cover - CI installs requirements.txt
    sqlcipher = None

OWNER = 900000001
FRIEND = 900000002
STRANGER = 900000003
CHAT = 7000000000000001
SALT_SEED = -1234567890123456789
JPEG = bytes.fromhex('ffd8ffe000104a46494600010100000100010000ffd9')


def encrypt(text, user_id, enc=31):
    data = text.encode('utf-8')
    pad = 16 - len(data) % 16
    cipher = AES.new(kakaoTalk.field_key(user_id, enc), AES.MODE_CBC, kakaoTalk._FIELD_IV)  # pylint: disable=protected-access
    return base64.b64encode(cipher.encrypt(data + bytes([pad]) * pad)).decode()


def varint(value):
    value &= (1 << 64) - 1
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def datastore_bytes(salt_seed):
    """A DataStore PreferenceMap written by hand: one long entry userDbPassPhraseSalt."""
    key = b'userDbPassPhraseSalt'
    value = b'\x20' + varint(salt_seed)                      # Value.long = field 4
    entry = b'\x0a' + varint(len(key)) + key + b'\x12' + varint(len(value)) + value
    return b'\x0a' + varint(len(entry)) + entry              # PreferenceMap.preferences = 1


CHAT_LOGS = ('CREATE TABLE chat_logs (_id INTEGER PRIMARY KEY AUTOINCREMENT, id INTEGER NOT '
             'NULL, type INTEGER, chat_id INTEGER NOT NULL, user_id INTEGER, message TEXT, '
             'attachment TEXT, created_at INTEGER, deleted_at INTEGER, client_message_id '
             'INTEGER, prev_id INTEGER, referer INTEGER, supplement TEXT, v TEXT, thread_id '
             'INTEGER, scope INTEGER)')
CHAT_ROOMS = 'CREATE TABLE chat_rooms (_id INTEGER PRIMARY KEY, id INTEGER, type TEXT, members TEXT)'


def write_kakaotalk_db(path, rows):
    con = sqlite3.connect(path)
    con.execute(CHAT_LOGS)
    con.execute(CHAT_ROOMS)
    con.execute('INSERT INTO chat_rooms (id, type, members) VALUES (?, ?, ?)',
                (CHAT, 'DirectChat', json.dumps([FRIEND])))
    for row in rows:
        con.execute('INSERT INTO chat_logs (id, type, chat_id, user_id, message, attachment, '
                    'created_at, deleted_at, v) VALUES (?,?,?,?,?,?,?,?,?)', row)
    con.commit()
    con.close()


def v(enc=31, mine=False):
    return json.dumps({'enc': enc, 'isMine': mine, 'origin': 'MSG'})


def make_fixture(root):
    root = pathlib.Path(root)
    app = root / 'data/data/com.kakao.talk'
    (app / 'databases').mkdir(parents=True)
    (app / 'files/datastore').mkdir(parents=True)
    token = 'synthetic-token-1'
    photo_name = hashlib.sha256(f'relay://{token}.content'.encode()).hexdigest()
    media = root / 'media/0/Android/data/com.kakao.talk/contents' / base64.b64encode(
        b'2').decode() / str(CHAT) / photo_name[:2] / photo_name
    media.parent.mkdir(parents=True)
    media.write_bytes(JPEG)
    live_rows = [
        (1, 1, CHAT, FRIEND, encrypt('hello from friend', FRIEND), '{}', 1700000000, 0, v()),
        (2, 1, CHAT, OWNER, encrypt('reply from owner', OWNER), '{}', 1700000060, 0,
         v(mine=True)),
        (3, 2, CHAT, FRIEND, encrypt('photo', FRIEND),
         encrypt(json.dumps({'k': token, 'w': 1, 'h': 1}), FRIEND), 1700000120, 0, v()),
        (4, 51, CHAT, FRIEND, encrypt('{}', FRIEND),
         encrypt(json.dumps({'type': 'bye', 'duration': 42, 'callId': '555'}), FRIEND),
         1700000180, 0, v()),
        (5, 1, CHAT, STRANGER, encrypt('older scheme', STRANGER, enc=30), '{}', 1700000240,
         1700000300000, v(enc=30)),
        (6, 1, CHAT, FRIEND, 'bm90IGNpcGhlcnRleHQ=', '{}', 1700000300, 0, v()),
        (7, 2, CHAT, FRIEND, encrypt('photo not kept', FRIEND),
         encrypt(json.dumps({'k': 'missing-token'}), FRIEND), 1700000360, 0, v()),
        (9, 51 | 16384, CHAT, FRIEND, encrypt('{}', FRIEND),
         encrypt(json.dumps({'type': 'v_bye', 'duration': 7, 'callId': '556'}), FRIEND),
         1700000420, 0, v()),
        (10, 1, CHAT, FRIEND, b'\x01\x02\x03', b'\x04\x05', 1700000480, 0, v()),
        (11, 1, CHAT, FRIEND, 'plain text kept', '{}', 1700000540, 0, v(enc=-1)),
    ]
    write_kakaotalk_db(app / 'databases/KakaoTalk.db', live_rows)
    backup_rows = live_rows[:2] + [
        (8, 1, CHAT, FRIEND, encrypt('only in the backup', FRIEND), '{}', 1699999000, 0, v())]
    write_kakaotalk_db(app / ('databases/KakaoTalk.db_' + 'ab' * 32 + '_2026-11-27.backup'),
                       backup_rows)
    (app / 'files/datastore/Feature_DataStore.pref.preferences_pb').write_bytes(
        datastore_bytes(SALT_SEED))
    users = app / 'databases/crypto_user_database'
    con = sqlcipher.connect(str(users))  # pylint: disable=no-member
    con.execute(f"PRAGMA hexkey = '{kakaoTalk.user_db_passphrase(SALT_SEED).hex()}'")
    con.execute('CREATE TABLE user (_id INTEGER PRIMARY KEY, id INTEGER, nickname TEXT, '
                'friend_nickname TEXT, contact_name TEXT, phone_number TEXT, status_message '
                'TEXT, relation INTEGER, user_type INTEGER, blocked INTEGER, hidden INTEGER, '
                'favorite INTEGER, profile_image_url TEXT, created_at INTEGER, '
                'friend_added_at INTEGER)')
    con.execute('INSERT INTO user (id, nickname, friend_nickname, contact_name, phone_number, '
                'status_message, relation, user_type, blocked, hidden, favorite, '
                'profile_image_url, created_at, friend_added_at) VALUES '
                "(?, 'Friend Nick', '', 'Friend Contact', '+15550000000', NULL, 2, 0, 0, 0, "
                "1, '', 1700000000123, NULL)", (FRIEND,))
    con.commit()
    con.close()
    files = [p for p in root.rglob('*') if p.is_file()]
    return files


def run(func, files, folder):
    context = SimpleNamespace(
        get_files_found=lambda: [str(p) for p in files],
        get_relative_path=lambda p: str(pathlib.Path(p).relative_to(folder)))
    with patch('scripts.artifacts.kakaoTalk.check_in_media',
               side_effect=lambda path, name: 'media:' + name):
        return func.__wrapped__(context)


class KeyDerivationTest(unittest.TestCase):
    def test_known_answer(self):
        # Test vector from github.com/minmoong/kakaotalk-db-decryptor at commit
        # ca410ce4c275ef72da7ff14a49734e55f4c21cf3, src/android/key.rs (enc 31).
        expected = bytes([131, 89, 153, 30, 225, 154, 237, 53, 182, 168, 180, 185, 99, 127,
                          112, 245, 23, 10, 186, 88, 52, 250, 53, 209, 38, 134, 191, 168,
                          228, 88, 159, 93])
        self.assertEqual(kakaoTalk.field_key(430023384, 31), expected)
        self.assertNotEqual(kakaoTalk.field_key(430023384, 30), expected)

    def test_passthrough_and_failure_return_stored_value(self):
        self.assertEqual(kakaoTalk.decrypt_field('{}', 1, 31), ('{}', False))
        self.assertEqual(kakaoTalk.decrypt_field('', 1, 31), ('', False))
        self.assertEqual(kakaoTalk.decrypt_field('not base64!', 1, 31), ('not base64!', False))
        wrong = encrypt('text', FRIEND)
        self.assertEqual(kakaoTalk.decrypt_field(wrong, OWNER, 31), (wrong, False))
        self.assertEqual(kakaoTalk.decrypt_field(wrong, FRIEND, 31), ('text', True))

    def test_datastore_passphrase(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / 'Feature_DataStore.pref.preferences_pb'
            path.write_bytes(datastore_bytes(SALT_SEED))
            self.assertEqual(kakaoTalk.read_passphrase(str(path)),
                             kakaoTalk.user_db_passphrase(SALT_SEED))
            path.write_bytes(b'')
            self.assertIsNone(kakaoTalk.read_passphrase(str(path)))


@unittest.skipIf(sqlcipher is None, 'sqlcipher3 is not installed')
class ArtifactTest(unittest.TestCase):
    def test_messages(self):
        with tempfile.TemporaryDirectory() as folder:
            files = make_fixture(folder)
            headers, rows, source = run(kakaoTalk.kakaotalk_messages, files, folder)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(len(rows), 11)
        self.assertTrue(all(len(r) == len(headers) for r in rows))
        by_id = {r[names.index('Log ID')]: dict(zip(names, r)) for r in rows}
        self.assertEqual(by_id[1]['Message'], 'hello from friend')
        self.assertEqual(by_id[1]['Sender'], 'Friend Nick')
        self.assertEqual(by_id[1]['Direction'], 'Received')
        self.assertEqual(by_id[1]['Participants'], 'Friend Nick')
        self.assertEqual(by_id[2]['Direction'], 'Sent')
        self.assertEqual(by_id[2]['Message'], 'reply from owner')
        self.assertEqual(by_id[2]['Sender'], '')
        self.assertTrue(by_id[3]['Media'].startswith('media:'))
        self.assertEqual(by_id[3]['Media Status'], 'Content file (image/jpeg)')
        self.assertEqual(json.loads(by_id[3]['Attachment'])['w'], 1)
        self.assertEqual(by_id[3]['Message Type'], 'Photo (2)')
        self.assertEqual(by_id[5]['Message'], 'older scheme')
        self.assertEqual(by_id[5]['Deleted'], 'Yes')
        self.assertEqual(by_id[5]['Deleted At (as stored)'], 1700000300000)
        self.assertEqual(by_id[6]['Message'], 'bm90IGNpcGhlcnRleHQ=')
        self.assertEqual(by_id[6]['Decryption'], 'Not decrypted: message')
        self.assertEqual(by_id[7]['Media Status'], 'Named file not found')
        self.assertEqual(by_id[8]['Found In'], 'Backup file')
        self.assertEqual(by_id[8]['Message'], 'only in the backup')
        self.assertEqual(sum(r['Found In'] == 'Live database' for r in by_id.values()), 10)
        self.assertEqual(by_id[9]['Message Type'],
                         'Mvoip (51), stored 16435 with DELETED_ALL_CHAT_TYPE')
        self.assertEqual(by_id[10]['Message'], '<3-byte BLOB as stored>')
        self.assertEqual(by_id[10]['Decryption'],
                         'Not decrypted: message (BLOB), attachment (BLOB)')
        self.assertEqual((by_id[11]['Message'], by_id[11]['Decryption']),
                         ('plain text kept', ''))
        self.assertEqual(by_id[1]['Created'].timestamp(), 1700000000)
        self.assertEqual(len(source.split('\n')), 2)

    def test_calls_and_contacts(self):
        with tempfile.TemporaryDirectory() as folder:
            files = make_fixture(folder)
            headers, rows, _ = run(kakaoTalk.kakaotalk_calls, files, folder)
            c_headers, contacts, c_source = run(kakaoTalk.kakaotalk_contacts, files, folder)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(len(rows), 2)
        call = dict(zip(names, rows[0]))
        self.assertEqual(dict(zip(names, rows[1]))['Call Event'], 'v_bye')
        self.assertEqual((call['Call Event'], call['Duration (s)'], call['Call ID']),
                         ('bye', 42, '555'))
        self.assertEqual(call['Sender'], 'Friend Nick')
        c_names = [h[0] if isinstance(h, tuple) else h for h in c_headers]
        self.assertEqual(len(contacts), 1)
        contact = dict(zip(c_names, contacts[0]))
        self.assertEqual(contact['Relation'], 'FriendInContact (2)')
        self.assertEqual(contact['Favorite'], 'Yes')
        self.assertEqual(contact['Record Created'].timestamp(), 1700000000.123)
        self.assertTrue(c_source.endswith('crypto_user_database'))

    def test_wrong_salt_leaves_names_blank(self):
        with tempfile.TemporaryDirectory() as folder:
            files = make_fixture(folder)
            store = next(p for p in files if p.name.endswith('preferences_pb'))
            store.write_bytes(datastore_bytes(4242424242))
            headers, rows, _ = run(kakaoTalk.kakaotalk_messages, files, folder)
            _, contacts, _ = run(kakaoTalk.kakaotalk_contacts, files, folder)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        self.assertEqual(len(rows), 11)
        self.assertTrue(all(r[names.index('Sender')] == '' for r in rows))
        self.assertEqual(contacts, [])

    def test_second_user_and_decoy_package(self):
        with tempfile.TemporaryDirectory() as folder:
            files = make_fixture(folder)
            root = pathlib.Path(folder)
            second = root / 'data/user/10/com.kakao.talk/databases'
            second.mkdir(parents=True)
            write_kakaotalk_db(second / 'KakaoTalk.db', [
                (1, 1, CHAT, FRIEND, encrypt('second user row', FRIEND), '{}', 1700001000, 0,
                 v())])
            decoy = root / 'data/data/com.kakao.talkx/databases'
            decoy.mkdir(parents=True)
            write_kakaotalk_db(decoy / 'KakaoTalk.db', [
                (1, 1, CHAT, FRIEND, encrypt('decoy row', FRIEND), '{}', 1700002000, 0, v())])
            files = [p for p in root.rglob('*') if p.is_file()
                     and 'com.kakao.talkx' not in str(p)] + [decoy / 'KakaoTalk.db']
            headers, rows, _ = run(kakaoTalk.kakaotalk_messages, files, folder)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        texts = [r[names.index('Message')] for r in rows]
        self.assertEqual(len(rows), 12)
        self.assertIn('second user row', texts)
        conversations = {r[names.index('Conversation')] for r in rows}
        self.assertEqual(conversations, {f'Android user 0: chat {CHAT}',
                                         f'Android user 10: chat {CHAT}'})
        self.assertNotIn('decoy row', texts)


    def test_media_lists_linked_and_orphaned_files(self):
        with tempfile.TemporaryDirectory() as folder:
            files = make_fixture(folder)
            orphan = (pathlib.Path(folder) / 'media/0/Android/data/com.kakao.talk/contents'
                      / base64.b64encode(b'3').decode() / str(CHAT) / 'ff' / ('ff' * 32))
            orphan.parent.mkdir(parents=True)
            orphan.write_bytes(b'not an image')
            headers, rows, _ = run(kakaoTalk.kakaotalk_media, files + [orphan], folder)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        by_name = {pathlib.Path(r[names.index('Path')]).name: dict(zip(names, r)) for r in rows}
        self.assertEqual(len(rows), 2)
        orphan_row = by_name['ff' * 32]
        self.assertEqual(orphan_row['Linked Log ID'], '')
        self.assertEqual(orphan_row['Message Type (folder)'], 'Video (3)')
        linked = next(r for n, r in by_name.items() if n != 'ff' * 32)
        self.assertEqual(linked['Linked Log ID'], '3 (content)')
        self.assertEqual(linked['Type From Bytes'], 'image/jpeg')

    def test_root_level_media_path_and_datastore_under_other_spelling(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = make_fixture(folder)
            moved = []
            for path in files:
                rel = path.relative_to(root).as_posix()
                if rel.startswith('media/0/'):
                    target = root / rel[len('media/0/'):]
                elif rel.endswith('preferences_pb'):
                    target = root / rel.replace('data/data/', 'data/user/0/')
                else:
                    moved.append(path)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                path.rename(target)
                moved.append(target)
            headers, rows, _ = run(kakaoTalk.kakaotalk_messages, moved, folder)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        by_id = {r[names.index('Log ID')]: dict(zip(names, r)) for r in rows}
        self.assertEqual(by_id[3]['Media Status'], 'Content file (image/jpeg)')
        self.assertEqual(by_id[1]['Sender'], 'Friend Nick')

    def test_out_of_range_time_leaves_one_cell_blank(self):
        self.assertEqual(kakaoTalk._ts(9223372036854775807), '')  # pylint: disable=protected-access
        self.assertEqual(kakaoTalk._ts(1700000000).year, 2023)  # pylint: disable=protected-access


    def test_rollback_snapshot_kept_beside_live_database(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = make_fixture(folder)
            snap = root / 'data/misc_ce/0/rollback/77/com.kakao.talk/databases'
            snap.mkdir(parents=True)
            write_kakaotalk_db(snap / 'KakaoTalk.db', [
                (1, 1, CHAT, FRIEND, encrypt('snapshot only row', FRIEND), '{}', 1690000000, 0,
                 v())])
            headers, rows, _ = run(kakaoTalk.kakaotalk_messages, files + [snap / 'KakaoTalk.db'],
                                   folder)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        texts = [r[names.index('Message')] for r in rows]
        self.assertEqual(len(rows), 12)
        self.assertIn('snapshot only row', texts)
        self.assertIn('hello from friend', texts)
        accounts = {r[names.index('Account')] for r in rows}
        self.assertEqual(accounts, {'Android user 0', 'Android user 0, rollback snapshot'})

    def test_same_media_name_in_both_folders_listed_twice(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = make_fixture(folder)
            media = next(p for p in files if '/contents/' in p.as_posix())
            rel = media.as_posix().split('/contents/', 1)[1]
            copy = root / 'data/data/com.kakao.talk/app_contents' / rel
            copy.parent.mkdir(parents=True)
            copy.write_bytes(b'different bytes')
            _, rows, _ = run(kakaoTalk.kakaotalk_media, files + [copy], folder)
        self.assertEqual(len(rows), 2)
        self.assertEqual({pathlib.Path(r[-1]).parts[3] for r in rows}, {'app_contents', 'data'})


    def test_snapshot_user_database_pairs_with_identical_datastore(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = make_fixture(folder)
            live = root / 'data/data/com.kakao.talk'
            snap = root / 'data/misc_ce/0/rollback/77/com.kakao.talk'
            (snap / 'databases').mkdir(parents=True)
            (snap / 'files/datastore').mkdir(parents=True)
            write_kakaotalk_db(snap / 'databases/KakaoTalk.db', [
                (1, 1, CHAT, FRIEND, encrypt('snapshot only row', FRIEND), '{}', 1690000000, 0,
                 v())])
            users = snap / 'databases/crypto_user_database'
            con = sqlcipher.connect(str(users))  # pylint: disable=no-member
            con.execute(f"PRAGMA hexkey = '{kakaoTalk.user_db_passphrase(SALT_SEED).hex()}'")
            con.execute('CREATE TABLE user (_id INTEGER PRIMARY KEY, id INTEGER, nickname TEXT)')
            con.execute("INSERT INTO user (id, nickname) VALUES (?, 'Older Nick')", (FRIEND,))
            con.commit()
            con.close()
            store = 'files/datastore/Feature_DataStore.pref.preferences_pb'
            (snap / store).write_bytes((live / store).read_bytes())
            extra = [snap / 'databases/KakaoTalk.db', users, snap / store]
            headers, rows, _ = run(kakaoTalk.kakaotalk_messages, files + extra, folder)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        snapshot_rows = [r for r in rows if r[names.index('Message')] == 'snapshot only row']
        self.assertEqual(len(snapshot_rows), 1)
        self.assertEqual(snapshot_rows[0][names.index('Sender')], 'Older Nick')


    def test_type_labels_name_every_flag(self):
        label = kakaoTalk._type_label  # pylint: disable=protected-access
        self.assertEqual(label(1), 'Text (1)')
        self.assertEqual(label(51 | 16384), 'Mvoip (51), stored 16435 with DELETED_ALL_CHAT_TYPE')
        self.assertEqual(label(1 | 268435456),
                         'Text (1), stored 268435457 with SECRET_CHAT_TYPE')
        self.assertEqual(label(32769),
                         '32769 (no name mapped), stored 32769 with OPENLINK_ILLEGAL_BLIND')
        self.assertEqual(label(-5), 'LostChatLogsFeed (-5)')


if __name__ == '__main__':
    unittest.main()
