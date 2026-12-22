"""Media linked to GroupMe, TextNow and Wire messages, and the two artifacts that list the cached files.

Every name, ID, address, key and byte string is invented.
"""
import base64
import fnmatch
import hashlib
import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from Crypto.Cipher import AES

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from scripts.artifacts import groupMe, textnow, wireMessenger  # noqa: E402
from scripts.artifacts.FCMQueuedMessagesGroupMe import _java_string_hash_code  # noqa: E402

ACCOUNT = '00000000-0000-4000-8000-000000000001'
JPEG = b'\xff\xd8\xff\xe0' + b'test picture' * 3
URL = 'https://images.example.com/100x100.jpeg.aaaa'
KEY = bytes(range(32))


class Context:
    def __init__(self, root):
        self.root = Path(root)

    def get_files_found(self):
        return sorted(str(path) for path in self.root.rglob('*') if path.is_file())

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()

    def get_seeker(self):
        return SimpleNamespace(file_infos={}, search=lambda pattern: [
            path for path in self.get_files_found() if fnmatch.fnmatch('/' + self.get_relative_path(path), pattern)])


def database(path, *statements):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    for statement in statements:
        db.execute(*statement if isinstance(statement, tuple) else (statement,))
    db.commit()
    db.close()


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def column(result, name):
    headers = [header[0] if isinstance(header, tuple) else header for header in result[0]]
    return [row[headers.index(name)] for row in result[1]]


def encrypted(plain):
    pad = 16 - len(plain) % 16
    iv = bytes(16)
    return iv + AES.new(KEY, AES.MODE_CBC, iv).encrypt(plain + bytes([pad]) * pad)


class ChatMedia(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = Path(holder.name)
        self.context = Context(self.root)
        self.data = {}
        for module in (groupMe, textnow, wireMessenger):
            patch = mock.patch.object(module, 'check_in_media', side_effect=lambda path, name='': 'file:' + str(path))
            patch.start()
            self.addCleanup(patch.stop)
            patch = mock.patch.object(module, 'logfunc')
            patch.start()
            self.addCleanup(patch.stop)
        patch = mock.patch.object(wireMessenger, 'check_in_embedded_media', side_effect=self.embedded)
        patch.start()
        self.addCleanup(patch.stop)

    def embedded(self, path, data, _name=''):
        self.data[str(path)] = data
        return 'plain:' + str(path)

    # GroupMe

    def groupme(self, folder):
        database(self.root / folder / 'com.groupme.android/databases/groupme.db',
                 'CREATE TABLE groups (group_id, name)', 'CREATE TABLE members (image_url)',
                 'CREATE TABLE messages (created_at, user_id, conversation_id, is_system, message_text, photo_url)',
                 ('INSERT INTO messages VALUES (1, 2, 3, 0, ?, ?)', ('a', URL)),
                 "INSERT INTO messages VALUES (2, 2, 3, 0, 'b', 'https://images.example.com/not-cached')",
                 "INSERT INTO messages VALUES (3, 2, 3, 0, 'c', NULL)")

    def cache(self, user, address, spelling='0', data=JPEG):
        return put(self.root / f'data/media/{user}/Android/data/com.groupme.android/cache/groupme_image_cache'
                   / f'{_java_string_hash_code(address)}{spelling}', data)

    def test_groupme_full_picture_comes_before_a_rendition(self):
        self.groupme('data/data')
        self.cache(0, URL + '.large')
        full = self.cache(0, URL, '.0')
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual(column(result, 'Picture'), [f'file:{full}', '', ''])

    def test_groupme_users_keep_their_own_cache(self):
        self.groupme('data/data')
        self.groupme('data/user/10')
        owner, second = self.cache(0, URL), self.cache(10, URL, data=JPEG + b'2')
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual([value for value in column(result, 'Picture') if value], [f'file:{owner}', f'file:{second}'])
        second.unlink()
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual([value for value in column(result, 'Picture') if value], [f'file:{owner}'])

    def test_groupme_cached_images_lists_files_no_address_names(self):
        self.groupme('data/data')
        self.cache(0, URL + '.preview')
        orphan = self.cache(0, 'https://images.example.com/removed')
        put(orphan.with_name('journal'), b'libcore.io.DiskLruCache')
        result = groupMe.groupme_cached_images.__wrapped__(self.context)
        self.assertEqual(sorted(column(result, 'Recorded In')), ['', 'messages.photo_url'])
        self.assertEqual(sorted(column(result, 'Rendition')), ['', '.preview'])
        self.assertEqual(sorted(column(result, 'Image URL')), ['', URL])

    def test_groupme_cached_images_reports_each_file_once(self):
        self.groupme('data/data')
        path = self.cache(0, URL)
        put(self.root / 'mnt/pass_through/0/emulated/0/Android/data/com.groupme.android/cache/groupme_image_cache'
            / path.name, JPEG)
        result = groupMe.groupme_cached_images.__wrapped__(self.context)
        self.assertEqual(column(result, 'Android User'), ['0'])
        self.assertEqual(column(result, 'Recorded In'), ['messages.photo_url'])

    def test_groupme_rollback_snapshot(self):
        self.groupme('data/data')
        self.groupme('data/misc_ce/0/rollback/5')
        database(self.root / 'data/misc_ce/0/rollback/5/com.groupme.android/databases/groupme.db',
                 'DELETE FROM messages WHERE created_at = 3')
        shared = self.cache(0, URL)
        old = put(self.root / 'data/misc_ce/0/rollback/5/com.groupme.android/cache/groupme_image_cache' / shared.name, JPEG)
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual(sorted(value for value in column(result, 'Picture') if value), sorted([f'file:{shared}', f'file:{old}']))
        self.assertEqual(len(groupMe.groupme_cached_images.__wrapped__(self.context)[1]), 2)
        old.unlink()
        result = groupMe.get_groupMe_chat.__wrapped__(self.context)
        self.assertEqual([value for value in column(result, 'Picture') if value], [f'file:{shared}'] * 2)

    # TextNow

    def textnow(self, attach='', text=''):
        database(self.root / 'data/data/com.enflick.android.TextNow/databases/textnow_data.db',
                 'CREATE TABLE messages (message_id, contact_value, contact_name, message_direction, message_type, '
                 'message_text, READ, DATE, attach)',
                 'CREATE TABLE groups (contact_value)', 'CREATE TABLE group_members (contact_value, member_contact_value)',
                 ("INSERT INTO messages VALUES (1, '+1', 'Other', 1, 2, ?, 1, 1000, ?)", (text, attach)))
        result = textnow.get_textnow_messages.__wrapped__(self.context)
        return column(result, 'Media') + column(result, 'Media Linked By')

    def test_textnow_attachment_path(self):
        other = put(self.root / 'data/media/10/Download/a [1].jpg', b'other user')
        self.assertTrue(other.exists())
        picture = put(self.root / 'data/media/0/Download/a [1].jpg', JPEG)
        self.assertEqual(self.textnow(attach='/storage/emulated/0/Download/a [1].jpg'),
                         [f'file:{picture}', 'Attachment path'])

    def test_textnow_attachment_staged_under_another_name(self):
        staged = str(put(self.root / 'data/media/0/Download/picture_1.jpg', JPEG))
        seeker = SimpleNamespace(search=lambda pattern: [staged], file_infos={
            staged: SimpleNamespace(source_path='data/media/0/Download/Picture.jpg')})
        self.context.get_seeker = lambda: seeker
        self.assertEqual(self.textnow(attach='/storage/emulated/0/Download/Picture.jpg')[0], f'file:{staged}')

    def test_textnow_link_in_the_image_cache(self):
        name = hashlib.sha256(URL.encode()).hexdigest() + '.0'
        picture = put(self.root / 'data/data/com.enflick.android.TextNow/cache/image_manager_disk_cache' / name, JPEG)
        self.assertEqual(self.textnow(text=URL), [f'file:{picture}', 'Image cache (message link)'])

    def test_textnow_without_a_file(self):
        self.assertEqual(self.textnow(attach='/storage/emulated/0/Download/gone.jpg', text=URL), ['', ''])

    # Wire

    def wire(self, stored, sha=None, source=None, label='AES_CBS__'):
        app = self.root / 'data/data/com.wire'
        put(app / 'shared_prefs/com.wire.preferences.xml',
            f'<map><string name="active_account">{ACCOUNT}</string></map>'.encode())
        encryption = label + base64.b64encode(KEY).decode() + '\n'
        database(app / 'databases' / ACCOUNT,
                 'CREATE TABLE Users (_id, name, picture)', 'CREATE TABLE Conversations (_id, name)',
                 'CREATE TABLE Likings (message_id, user_id, "action", "timestamp")',
                 'CREATE TABLE Messages (_id, conv_id, msg_type, user_id, content, time, duration, asset_id)',
                 'CREATE TABLE MsgDeletion (message_id, timestamp)',
                 'CREATE TABLE Assets2 (_id, name, encryption, mime, sha, size, source)',
                 f"INSERT INTO Users VALUES ('{ACCOUNT}', 'Owner', 'asset-2')",
                 f"INSERT INTO Messages VALUES ('m1', 'c', 'Asset', '{ACCOUNT}', '[]', 1000, NULL, 'asset-1'), "
                 f"('m2', 'c', 'Text', '{ACCOUNT}', '[]', 2000, NULL, NULL)",
                 ("INSERT INTO Assets2 VALUES ('asset-1', 'one.jpg', ?, 'image/jpeg', ?, 1, ?)",
                  (encryption, sha or hashlib.sha256(stored).digest(), source)),
                 ("INSERT INTO Assets2 VALUES ('asset-2', 'two.jpg', '', 'image/jpeg', ?, 1, NULL)",
                  (hashlib.sha256(JPEG).digest(),)),
                 "INSERT INTO MsgDeletion VALUES ('m3', 3000)")
        return app / f'cache/assets_{ACCOUNT}'

    def messages(self):
        result = wireMessenger.get_wire_messages.__wrapped__(self.context)
        self.assertEqual({len(row) for row in result[1]}, {len(result[0])})
        return column(result, 'Attachment'), column(result, 'Attachment From')

    def test_wire_cached_attachment_is_decrypted(self):
        stored = encrypted(JPEG)
        path = put(self.wire(stored) / 'asset-1', stored)
        self.assertEqual(self.messages(), ([f'plain:{path}', '', ''], ['App cache', '', '']))
        self.assertEqual(self.data[str(path)], JPEG)

    def test_wire_file_that_fails_a_check_is_not_shown(self):
        stored = encrypted(JPEG)
        path = put(self.wire(stored) / 'asset-1', stored[:-1] + b'x')
        self.assertEqual(self.messages()[0], ['', '', ''])
        database(self.root / 'data/data/com.wire/databases' / ACCOUNT,
                 ("UPDATE Assets2 SET sha = ? WHERE _id = 'asset-1'", (hashlib.sha256(path.read_bytes()).digest(),)))
        self.assertEqual(self.messages()[0], ['', '', ''])

    def test_wire_other_encryption_label_is_left_alone(self):
        stored = encrypted(JPEG)
        put(self.wire(stored, label='AES_GCM__') / 'asset-1', stored)
        self.assertEqual(self.messages()[0], ['', '', ''])

    def test_wire_original_file_needs_the_recorded_hash(self):
        source = json.dumps({'uri': 'file:///storage/emulated/0/Pictures/one%20a.jpg',
                             'sha': base64.b64encode(hashlib.sha256(JPEG).digest()).decode()})
        self.wire(b'not cached', source=source)
        original = put(self.root / 'data/media/0/Pictures/one a.jpg', JPEG)
        self.assertEqual(self.messages(), ([f'file:{original}', '', ''], ['Original file', '', '']))
        original.write_bytes(b'replaced')
        self.assertEqual(self.messages()[0], ['', '', ''])

    def test_wire_cached_attachments(self):
        stored = encrypted(JPEG)
        folder = self.wire(stored)
        put(folder / 'asset-1', stored)
        put(folder / 'asset-2', JPEG)
        put(folder / 'asset-3', JPEG)
        result = wireMessenger.wire_cached_attachments.__wrapped__(self.context)
        self.assertEqual(column(result, 'Used By'), ['Message', 'Profile picture', ''])
        self.assertEqual(column(result, 'Profile Name'), ['', 'Owner', ''])
        self.assertEqual([bool(value) for value in column(result, 'Attachment')], [True, True, False])


if __name__ == '__main__':
    unittest.main()
