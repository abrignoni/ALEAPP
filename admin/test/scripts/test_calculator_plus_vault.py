"""calculatorPlusVault reads the photos and PIN of Calculator+ (eztools.calculator.photo.vault).

Every file is synthetic, written here: DES-encrypted photos and a cal.db photo table, and a
cal_settings.xml holding the app's MD5 form of a PIN. The photos sit where the app writes
them, in its external files folder (data/media/0/Android/data/<pkg>/files/photo_encrypt), and cal.db in its
data folder (two views, read once). The cases are the join by Android user, a photo whose path names no
user (joined on its GUID alone), a second user's photo (not named from the owner's cal.db), a row whose
dest_photo_path is missing or empty, one file named by two rows (a row for each), the path patterns, and bad inputs reported or logged and skipped.
"""
import fnmatch
import hashlib
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from Crypto.Cipher import DES

from scripts.artifacts import calculatorPlusVault as module

PKG = 'eztools.calculator.photo.vault'
JPEG = b'\xff\xd8\xff\xe0' + bytes(28)


def des(data):
    return DES.new(b'12345678', DES.MODE_ECB).encrypt(data)


def app_hex(pin):
    return ''.join(f'{b:x}' for b in hashlib.md5(pin.encode()).digest())


class CalculatorPlusVaultTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, prefix, relative, data):
        path = self.root / prefix / PKG / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(data, str):
            path.write_text(data, encoding='utf-8')
        else:
            path.write_bytes(data)
        return str(path)

    def _db(self, prefix, rows):
        path = self.root / prefix / PKG / 'databases' / 'cal.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE photo (_id INTEGER PRIMARY KEY, name TEXT, dest_photo_path TEXT)')
        db.executemany('INSERT INTO photo (name, dest_photo_path) VALUES (?, ?)', rows)
        db.commit()
        db.close()
        return str(path)

    def _run(self, function, paths):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        with mock.patch.object(module, 'check_in_embedded_media', return_value='ref') as media:
            result = function.__wrapped__(context)
        return result, media

    def test_patterns_take_the_app_folder_and_the_external_files_folder(self):
        photos = module.__artifacts_v2__['calculatorplus_photos']['paths']
        for relative in (f'data/data/{PKG}/databases/cal.db',
                         f'data/media/0/Android/data/{PKG}/files/photo_encrypt/g1',
                         f'data/user/10/{PKG}/files/photo_encrypt/g1'):
            self.assertTrue(any(fnmatch.fnmatch('x/' + relative, p) for p in photos), relative)
        self.assertFalse(any(fnmatch.fnmatch(f'x/data/data/{PKG}/databases/other.db', p) for p in photos))

    def test_photos_joined_by_android_user_with_a_name_only_fallback(self):
        # cal.db in the app's data folder (two views of it), the photos in its external files folder
        external = 'data/media/0/Android/data'
        paths = []
        for prefix in ('data/data', 'data/user/0'):
            paths.append(self._db(prefix, [('holiday.jpg', f'/sdcard/Android/data/{PKG}/files/photo_encrypt/g1'),
                                           ('gone.jpg', f'/sdcard/Android/data/{PKG}/files/photo_encrypt/g9'),
                                           ('beach.jpg', f'/sdcard/Android/data/{PKG}/files/photo_encrypt/g5'),
                                           ('g2', f'/sdcard/Android/data/{PKG}/files/photo_encrypt/g8'),
                                           ('blank.jpg', None)]))
        paths.append(self._file(external, 'files/photo_encrypt/g1', des(JPEG)))
        paths.append(self._file('storage/emulated/0/Android/data', 'files/photo_encrypt/g1', des(JPEG)))
        paths.append(self._file(external, 'files/photo_encrypt/g2', des(bytes(32))))
        paths.append(self._file(external, 'files/photo_encrypt/g3', b'12345'))
        paths.append(self._file('sdcard/Android/data', 'files/photo_encrypt/g5', des(JPEG)))
        paths.append(self._file('data/media/10/Android/data', 'files/photo_encrypt/g1', des(JPEG)))

        (headers, rows, source), media = self._run(module.calculatorplus_photos, paths)
        self.assertEqual(headers[:3], ('Android User', ('Media', 'media'), 'File Name'))
        self.assertEqual(len(headers), 8)
        self.assertEqual(sorted((row[2], row[0]) + row[3:7] for row in rows), [
            ('beach.jpg', '', 'g5', 'Decrypted', 'image/jpeg', 32),
            ('blank.jpg', '0', '', 'Not decrypted: no dest_photo_path', '', ''),
            ('g1', '10', 'g1', 'Decrypted', 'image/jpeg', 32),
            ('g2', '0', 'g2', 'Decrypted, not recognised', '', 32),
            ('g2', '0', 'g8', 'Not decrypted: file not found', '', ''),
            ('g3', '0', 'g3', 'Not decrypted: not a multiple of 8 bytes', '', 5),
            ('gone.jpg', '0', 'g9', 'Not decrypted: file not found', '', ''),
            ('holiday.jpg', '0', 'g1', 'Decrypted', 'image/jpeg', 32),
        ])
        self.assertEqual(media.call_count, 3)
        self.assertEqual(media.call_args.args[1], JPEG)
        self.assertEqual(len(source.split('\n')), 6)
        self.assertNotIn('/user/0/', source.replace('\\', '/'))
        self.assertNotIn('storage/emulated', source.replace('\\', '/'))

    def test_sdcard_alias_requires_one_user_same_relative_path_and_bytes(self):
        prefix = 'data/media/0/Android/data'
        other = 'data/media/10/Android/data'
        sdcard = 'sdcard/Android/data'
        folder = 'files/photo_encrypt/'
        paths = [
            self._db('data/data', [('one.jpg', '/photo_encrypt/g1')]),
            self._file(prefix, folder + 'g1', b'one'),
            self._file(sdcard, folder + 'g1', b'one'),
            self._file(prefix, folder + 'g2', b'two'),
            self._file(sdcard, folder + 'g2', b'changed'),
            self._file(prefix, folder + 'g3', b'three'),
            self._file(other, folder + 'g3', b'three'),
            self._file(sdcard, folder + 'g3', b'three'),
            self._file(prefix, folder + 'sub/g4', b'four'),
            self._file(sdcard, folder + 'g4', b'four'),
        ]
        (_, rows, _), _ = self._run(module.calculatorplus_photos, paths)
        by_guid = {}
        for row in rows:
            by_guid.setdefault(row[3], []).append((row[0], row[2]))
        self.assertEqual(by_guid['g1'], [('0', 'one.jpg')])
        self.assertCountEqual(by_guid['g2'], [('', 'g2'), ('0', 'g2')])
        self.assertCountEqual(by_guid['g3'], [('', 'g3'), ('0', 'g3'), ('10', 'g3')])
        self.assertCountEqual(by_guid['g4'], [('', 'g4'), ('0', 'g4')])

    def test_a_file_two_rows_name_gives_a_row_for_each(self):
        dest = f'/sdcard/Android/data/{PKG}/files/photo_encrypt/g7'
        db_path = self.root / 'data/data' / PKG / 'databases' / 'cal.db'
        db_path.parent.mkdir(parents=True)
        db = sqlite3.connect(db_path)
        db.execute('CREATE TABLE photo (_id INTEGER PRIMARY KEY, name TEXT, dest_photo_path TEXT)')
        db.execute("INSERT INTO photo (name, dest_photo_path) VALUES ('a.jpg', ?)", (dest,))
        db.execute("INSERT INTO photo (name, dest_photo_path) VALUES ('b.jpg', ?)", (dest,))
        db.commit()
        db.close()
        paths = [str(db_path), self._db('data/user/10', []),
                 self._file('data/media/0/Android/data', 'files/photo_encrypt/g7', des(JPEG))]
        (_headers, rows, source), media = self._run(module.calculatorplus_photos, paths)
        self.assertEqual(sorted((row[0], row[2], row[4]) for row in rows),
                         [('0', 'a.jpg', 'Decrypted'), ('0', 'b.jpg', 'Decrypted')])
        self.assertEqual(media.call_count, 1)
        self.assertNotIn('/user/10/', source.replace('\\', '/'))  # a cal.db with no rows is not a source

    def test_empty_preference_is_reported_and_absent_preference_is_skipped(self):
        pref = 'shared_prefs/cal_settings.xml'
        paths = [self._file('data/user/10', pref, '<map><string name="vault_password"/></map>'),
                 self._file('data/user/11', pref, '<map><string name="vault_password">  </string></map>'),
                 self._file('data/user/12', pref, '<map/>')]
        (_, rows, sources), _ = self._run(module.calculatorplus_pin, paths)
        self.assertCountEqual(rows, [('10', '', 'Empty stored hash', ''), ('11', '', 'Empty stored hash', '  ')])
        self.assertCountEqual(sources.splitlines(), paths[:2])

    def test_pin_recovered_per_user_and_unmatched_or_bad_files_reported(self):
        prefs = '<?xml version="1.0"?><map><string name="vault_password">{}</string></map>'
        paths = [self._file('data/data', 'shared_prefs/cal_settings.xml', prefs.format(app_hex('4821'))),
                 self._file('data/user/0', 'shared_prefs/cal_settings.xml', prefs.format(app_hex('4821'))),
                 self._file('data/user/10', 'shared_prefs/cal_settings.xml', prefs.format('abc')),
                 self._file('data/user/11', 'shared_prefs/cal_settings.xml', '<map><string'),
                 self._file('data/user/12', 'shared_prefs/cal_settings.xml', '<map/>')]  # no PIN: no row, no source

        with mock.patch.object(module, 'logfunc') as log:
            (headers, rows, source), _ = self._run(module.calculatorplus_pin, paths)

        self.assertEqual(headers, ('Android User', 'Recovered PIN', 'Outcome', 'Stored Hash (as stored)'))
        self.assertEqual(sorted(rows), [('0', '4821', 'Recovered', app_hex('4821')), ('10', '', 'Not matched', 'abc')])
        self.assertEqual(sum('not read' in str(call) for call in log.call_args_list), 1)
        self.assertEqual(len(source.split('\n')), 2)


if __name__ == '__main__':
    unittest.main()
