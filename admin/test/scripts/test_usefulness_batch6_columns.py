"""Storage views of one file are read once, and a store column appears only when needed."""
import json
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
# pylint: disable=wrong-import-position
from scripts.artifacts import bereal, berealAndroid, bitwarden, blockedNumbers

BLOCKED = 'CREATE TABLE blocked (_id INTEGER PRIMARY KEY, original_number TEXT, e164_number TEXT)'


def context(root, paths):
    return SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                           get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))


def cache_pair(folder, key, url, document=None, image=False):
    folder.mkdir(parents=True, exist_ok=True)
    meta = folder / f'{key}.0'
    meta.write_text(url + '\nGET\nHTTP/1.1 200 OK\n', encoding='utf-8')
    body = folder / f'{key}.1'
    if image:
        Image.new('RGB', (2, 2), (1, 2, 3)).save(body, format='PNG')
    else:
        body.write_text(json.dumps(document), encoding='utf-8')
    return [meta, body]


def blocked_db(root, relative, numbers):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute(BLOCKED)
    db.executemany('INSERT INTO blocked (original_number, e164_number) VALUES (?, ?)',
                   [(n, n) for n in numbers])
    db.commit()
    db.close()
    return path


class StorageViewsTest(unittest.TestCase):
    def test_bereal_device_user_reads_one_view(self):
        user = {'id': 'U1', 'username': 'shape', 'isMe': True}
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = []
            for view in ('data/data', 'data/user/0'):
                files += cache_pair(root / view / 'com.bereal.ft/cache/network', 'me',
                                    'https://api.test/person/me', {'user': user})
            with patch.object(bereal, 'check_in_media', return_value=''):
                _, single, _ = bereal.bereal_device_user.__wrapped__(context(root, files[:2]))
                headers, rows, _ = bereal.bereal_device_user.__wrapped__(context(root, files))
            self.assertTrue(single)
            self.assertEqual(rows, single)
            self.assertNotIn('Source File', headers)
            self.assertNotIn('Android User', headers)

    def test_bereal_device_user_names_two_users(self):
        user = {'id': 'U1', 'username': 'shape', 'isMe': True}
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = []
            for view in ('data/user/0', 'data/user/10'):
                files += cache_pair(root / view / 'com.bereal.ft/cache/network', 'me',
                                    'https://api.test/person/me', {'user': user})
            with patch.object(bereal, 'check_in_media', return_value=''):
                headers, rows, _ = bereal.bereal_device_user.__wrapped__(context(root, files))
            self.assertEqual(headers[-1], 'Android User')
            self.assertEqual(sorted(set(r[-1] for r in rows)), ['0', '10'])
            self.assertEqual(sum(r[-1] == '0' for r in rows), sum(r[-1] == '10' for r in rows))

    def test_bereal_android_cached_media_reads_one_view(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = []
            for view in ('data/data', 'data/user/0'):
                files += cache_pair(root / view / 'com.bereal.ft/cache/network', 'img',
                                    'https://images.test/a.png', image=True)
            with patch.object(berealAndroid, 'check_in_media', return_value='m'):
                _, rows, _ = berealAndroid.bereal_cached_media.__wrapped__(context(root, files))
            self.assertEqual(len(rows), 1)

    def test_pair_split_across_views_is_kept_whole(self):
        user = {'id': 'U1', 'username': 'shape', 'isMe': True}
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            whole = cache_pair(root / 'data/user/0/com.bereal.ft/cache/network', 'me',
                               'https://api.test/person/me', {'user': user})
            lone = root / 'data/data/com.bereal.ft/cache/network/me.0'
            lone.parent.mkdir(parents=True, exist_ok=True)
            lone.write_bytes(whole[0].read_bytes())
            files = [lone] + whole
            with patch.object(bereal, 'check_in_media', return_value=''):
                _, single, _ = bereal.bereal_device_user.__wrapped__(context(root, whole))
                _, rows, _ = bereal.bereal_device_user.__wrapped__(context(root, files))
            self.assertTrue(single)
            self.assertEqual(rows, single)
            _, rows, _ = berealAndroid.bereal_cached_api.__wrapped__(context(root, files))
            self.assertEqual(len(rows), 1)

    def test_lone_body_in_one_view_is_not_reported_twice(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            whole = cache_pair(root / 'data/user/0/com.bereal.ft/cache/network', 'img',
                               'https://images.test/a.png', image=True)
            lone = root / 'data/data/com.bereal.ft/cache/network/img.1'
            lone.parent.mkdir(parents=True, exist_ok=True)
            lone.write_bytes(whole[1].read_bytes())
            for files in ([lone] + whole, whole + [lone]):
                with patch.object(berealAndroid, 'check_in_media', return_value='m'):
                    _, rows, _ = berealAndroid.bereal_cached_media.__wrapped__(context(root, files))
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0][5], 'https://images.test/a.png')
                self.assertEqual(sorted(bereal._cache_view_files(context(root, files))),  # pylint: disable=protected-access
                                 sorted(str(p) for p in whole))

    def test_differing_copies_are_both_read(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            whole = cache_pair(root / 'data/user/0/com.bereal.ft/cache/network', 'img',
                               'https://images.test/a.png', image=True)
            lone = root / 'data/data/com.bereal.ft/cache/network/img.1'
            lone.parent.mkdir(parents=True, exist_ok=True)
            Image.new('RGB', (2, 2), (9, 9, 9)).save(lone, format='PNG')
            for files in ([lone] + whole, whole + [lone]):
                with patch.object(berealAndroid, 'check_in_media', return_value='m'):
                    _, rows, _ = berealAndroid.bereal_cached_media.__wrapped__(context(root, files))
                self.assertEqual(sorted(r[5] for r in rows), ['', 'https://images.test/a.png'])
            other = cache_pair(root / 'data/data/com.bereal.ft/cache/network', 'img',
                               'https://images.test/b.png', image=True)
            with patch.object(berealAndroid, 'check_in_media', return_value='m'):
                _, rows, _ = berealAndroid.bereal_cached_media.__wrapped__(context(root, other + whole))
            self.assertEqual(sorted(r[5] for r in rows),
                             ['https://images.test/a.png', 'https://images.test/b.png'])

    def test_rewritten_response_keeps_its_folder_picture(self):
        user = {'id': 'U1', 'username': 'shape', 'isMe': True, 'profilePicture': 'https://images.test/p'}
        other = {'id': 'U2', 'username': 'other', 'isMe': True, 'profilePicture': 'https://images.test/p'}
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = []
            for view, who in (('data/data', user), ('data/user/0', other)):
                net = root / view / 'com.bereal.ft/cache/network'
                files += cache_pair(net, 'me', 'https://api.test/person/me', {'user': who})
                files += cache_pair(net, 'pic', 'https://images.test/p', image=True)
            self.assertIn(str(files[-1]), bereal._cache_view_files(context(root, files)))  # pylint: disable=protected-access
            with patch.object(bereal, 'check_in_media', side_effect=lambda path, **kw: 'm:' + str(path)):
                _, rows, _ = bereal.bereal_device_user.__wrapped__(context(root, files))
            pictures = {r[1]: r[4] for r in rows}
            self.assertTrue(pictures['shape'])
            self.assertTrue(pictures['other'])

    def test_unreadable_copy_is_kept_not_fatal(self):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            files = []
            for view in ('data/data', 'data/user/0'):
                files += cache_pair(root / view / 'com.bereal.ft/cache/network', 'img',
                                    'https://images.test/a.png', image=True)
            with patch('filecmp.cmp', side_effect=PermissionError('denied')):
                for module in (bereal, berealAndroid):
                    kept = module._cache_view_files(context(root, files))  # pylint: disable=protected-access
                    self.assertEqual(sorted(kept), sorted(str(p) for p in files))


class StoreColumnTest(unittest.TestCase):
    def test_helper_is_the_same_in_both_modules(self):
        rows = [('a', 'data/user_de/0/x/db'), ('b', 'data/user_de/10/x/db')]
        for module in (bitwarden, blockedNumbers):
            with self.subTest(module=module.__name__):
                headers, out = module._name_store(('Value', 'Source File'), rows)  # pylint: disable=protected-access
                self.assertEqual((headers, out), (('Value', 'Android User'), [('a', '0'), ('b', '10')]))
                headers, out = module._name_store(('Value', 'Source File'), rows[:1])  # pylint: disable=protected-access
                self.assertEqual((headers, out), (('Value',), [('a',)]))

    def test_blocked_numbers_by_user_and_empty_store(self):
        base = 'com.android.providers.blockednumber/databases/blockednumbers.db'
        with tempfile.TemporaryDirectory() as root:
            first = blocked_db(root, f'data/user_de/0/{base}', ['111'])
            second = blocked_db(root, f'data/user_de/10/{base}', ['222'])
            headers, rows, _ = blockedNumbers.get_blocked_numbers.__wrapped__(context(root, [first, second]))
            self.assertEqual(headers[-1], 'Android User')
            self.assertEqual(sorted((r[1], r[-1]) for r in rows), [('111', '0'), ('222', '10')])
        with tempfile.TemporaryDirectory() as root:
            first = blocked_db(root, f'data/user_de/0/{base}', ['111'])
            empty = blocked_db(root, f'data/user_de/10/{base}', [])
            headers, rows, sources = blockedNumbers.get_blocked_numbers.__wrapped__(context(root, [first, empty]))
            self.assertEqual(headers, ('ID', 'Original Number', 'E.164 Number'))
            self.assertEqual(len(rows), 1)
            self.assertEqual(sources.splitlines(), [str(first)])


if __name__ == '__main__':
    unittest.main()
