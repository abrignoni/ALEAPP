"""Bluetooth Connections reads bt_config.bak beside bt_config.conf and reports only what they disagree on.

The files are synthetic, written here, so no value comes from an extraction. The cases are the path
patterns, a backup whose devices are the same, missing from or re-keyed in the current file, a backup
with no current file in its folder (another store's file is not used), a current file that cannot be
read (logged, the backup rows kept), a backup that adds nothing (not a source), and an empty value kept as
a value.
"""
import fnmatch
import pathlib
import shutil
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import bluetoothConnections as module

BAK = ('[Adapter]\nAddress = 00:11:22:33:44:55\nName = old name\n\n'
       '[aa:bb:cc:dd:ee:ff]\nName = Headset\nLinkKey = 0123\nTimestamp = 1700000000\n\n'
       '[11:22:33:44:55:66]\nName = Gone\nLinkKey = 0456\n\n'
       '[22:33:44:55:66:77]\nName = Watch\nLinkKey = 0789\n\n[Metrics]\nSalt256Bit = x\n')
CONF = ('[Adapter]\nAddress = 00:11:22:33:44:55\nName = new name\n\n'
        '[aa:bb:cc:dd:ee:ff]\nName = Headset\nLinkKey = 0123\nTimestamp = 1700000000\n\n'
        '[22:33:44:55:66:77]\nName = Watch\nLinkKey = 0999\n\n[Metrics]\nSalt256Bit = x\n')


class BluetoothBackupTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _file(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return str(path)

    def _run(self, files):
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: pathlib.Path(p).relative_to(self.root).as_posix())
        return module.get_bluetoothConnections.__wrapped__(context)

    def test_patterns_take_the_config_and_its_backup(self):
        paths = module.__artifacts_v2__['get_bluetoothConnections']['paths']
        for relative in ('data/misc/bluedroid/bt_config.conf', 'data/misc/bluedroid/bt_config.bak'):
            self.assertTrue(any(fnmatch.fnmatch('x/' + relative, p) for p in paths), relative)
        self.assertFalse(any(fnmatch.fnmatch('x/data/misc/bluedroid/bt_config.bak.old', p) for p in paths))

    def test_only_devices_the_files_disagree_on_come_from_the_backup(self):
        files = [self._file('data/misc/bluedroid/bt_config.conf', CONF),
                 self._file('data/misc/bluedroid/bt_config.bak', BAK)]
        headers, rows, source = self._run(files)
        self.assertEqual(headers[-1], 'Backup Comparison')
        self.assertEqual(sorted((row[2], row[4]) for row in rows), [
            ('11:22:33:44:55:66', 'bt_config.bak only'),
            ('22:33:44:55:66:77', ''),
            ('22:33:44:55:66:77', 'bt_config.bak; LinkKey differs from the first section for this device in bt_config.conf'),
            ('AA:BB:CC:DD:EE:FF', ''),
        ])
        self.assertEqual(len(source.split('\n')), 2)

    def test_unreadable_backup_timestamp_keeps_current_and_backup_rows(self):
        folder = 'data/misc/bluedroid/'
        conf = self._file(folder + 'bt_config.conf', CONF)
        bak = self._file(folder + 'bt_config.bak', '[11:22:33:44:55:66]\nName = Backup device\nTimestamp = unknown\n')
        _, rows, sources = self._run([conf, bak])
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[-1], ('', 'Backup device', '11:22:33:44:55:66', '', 'bt_config.bak only'))
        self.assertEqual(sources.splitlines(), [conf, bak])

    def test_backup_matching_a_later_section_names_the_first_section_in_the_verdict(self):
        folder = 'data/misc/bluedroid/'
        section = '[11:22:33:44:55:66]\n'
        conf = self._file(folder + 'bt_config.conf', section + 'LinkKey = A\n' + section + 'LinkKey = B\n')
        bak = self._file(folder + 'bt_config.bak', section + 'LinkKey = B\n')
        _, rows, _ = self._run([conf, bak])
        self.assertEqual([(row[3], row[4]) for row in rows], [
            ('A', ''), ('B', ''), ('B', 'bt_config.bak; LinkKey differs from the first section for this device in bt_config.conf'),
        ])

    def test_description_explains_when_comparison_is_unavailable(self):
        description = module.__artifacts_v2__['get_bluetoothConnections']['description']
        self.assertIn('missing or unreadable', description)
        self.assertIn("the backup's MAC-address sections with that status", description)

    def test_comparison_preserves_undecodable_bytes_and_exports_safe_text(self):
        record = b'[11:22:33:44:55:66]\rName = X\xff\rLinkKey = '
        conf = self.root / 'bt_config.conf'
        bak = self.root / 'bt_config.bak'
        conf.write_bytes(record + b'A\xff\r')
        for backup_key, expected in ((b'A\xfe', 2), (b'A\xff', 1), ('A\ufffd'.encode(), 2)):
            with self.subTest(backup_key=backup_key):
                bak.write_bytes(record + backup_key + b'\r')
                _, rows, sources = self._run([str(conf), str(bak)])
                self.assertEqual(len(rows), expected)
                self.assertEqual(len(sources.splitlines()), expected)
                self.assertEqual(rows[0][3], 'Undecodable LinkKey')
                self.assertEqual(rows[0][1], 'X\ufffd')
                for row in rows:
                    ''.join(row).encode('utf-8')
                if expected == 2:
                    self.assertIn('LinkKey differs', rows[1][4])
                if backup_key == 'A\ufffd'.encode():
                    self.assertEqual(rows[1][3], 'A\ufffd')

    def test_a_backup_is_compared_only_with_the_config_in_its_own_folder(self):
        files = [self._file('other/misc/bluedroid/bt_config.conf', BAK),
                 self._file('data/misc/bluedroid/bt_config.bak', BAK)]
        _, rows, _ = self._run(files)
        backup = [row for row in rows if row[4]]
        self.assertEqual(len(backup), 3)
        self.assertEqual({row[4] for row in backup}, {'bt_config.bak; no bt_config.conf in its folder'})

    def test_an_unreadable_config_keeps_thebackup_rows(self):
        conf = self._file('data/misc/bluedroid/bt_config.conf', CONF)
        bak = self._file('data/misc/bluedroid/bt_config.bak', BAK)
        real = module.device_sections

        def sections(path):
            if path == conf:
                raise OSError('denied')
            return real(path)

        with mock.patch.object(module, 'device_sections', side_effect=sections), \
                mock.patch.object(module, 'logfunc') as log:
            _, rows, source = self._run([conf, bak])
        self.assertEqual({row[4] for row in rows}, {'bt_config.bak; its bt_config.conf could not be read'})
        self.assertEqual(len(rows), 3)
        self.assertEqual(source, bak)
        self.assertIn('could not read', str(log.call_args_list))

    def test_a_backup_that_adds_nothing_is_not_a_source(self):
        conf = self._file('data/misc/bluedroid/bt_config.conf', CONF)
        bak = self._file('data/misc/bluedroid/bt_config.bak', CONF)
        _, rows, source = self._run([conf, bak])
        self.assertEqual({row[4] for row in rows}, {''})
        self.assertEqual(source, conf)

    def test_an_empty_value_is_a_value(self):
        path = self._file('a/bt_config.bak', '[aa:bb:cc:dd:ee:ff]\nName = \nLinkKey = 01\n')
        self.assertEqual(module.device_sections(path), [('AA:BB:CC:DD:EE:FF', {'Name': '', 'LinkKey': '01'})])

    def test_a_repeated_section_is_its_own_row_and_not_merged(self):
        path = self._file('a/bt_config.conf',
                          '[aa:bb:cc:dd:ee:ff]\nName = One\n[aa:bb:cc:dd:ee:ff]\nLinkKey = 02\n')
        with mock.patch.object(module, 'logfunc'):
            _, rows, _ = self._run([path])
        self.assertEqual([(row[1], row[3]) for row in rows], [('One', ''), ('', '02')])


if __name__ == '__main__':
    unittest.main()
