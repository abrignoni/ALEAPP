"""Wi-Fi Direct global device identity, stored times and source selection."""
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from scripts.artifacts import wifiSupplicant as module

REL = 'vendor/wifi/wpa/p2p_supplicant.conf'
PAIR = b'device_name=Example\np2p_device_persistent_mac_addr=02:00:00:00:00:01\n'


class WifiDirectTests(unittest.TestCase):

    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def _write(self, relative, content=PAIR):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return str(path)

    def _run(self, paths, infos=None):
        context = SimpleNamespace(get_files_found=lambda: paths,
                                  get_relative_path=lambda path: Path(path).relative_to(self.root).as_posix(),
                                  get_seeker=lambda: SimpleNamespace(file_infos=infos or {}))
        with patch.object(module, 'logfunc') as log:
            headers, rows, sources = module.wifiSupplicantConfig.__wrapped__(context)
        return headers, rows, sources.splitlines(), log

    def test_only_the_vendor_p2p_file_and_three_exports(self):
        spec = module.__artifacts_v2__['wifiSupplicantConfig']
        self.assertEqual(spec['paths'], ('*/' + REL,))
        self.assertEqual(spec['output_types'], ['html', 'tsv', 'lava'])

    def test_same_content_in_distinct_files_and_a_duplicate_hit(self):
        relative = [REL, 'data/' + REL, 'image/partition/userdata/' + REL]
        paths = [self._write(r) for r in relative]
        headers, rows, sources, _ = self._run(paths + [paths[0]])
        self.assertEqual(headers[2:], ('Configuration File', 'Key', 'Value', 'Line'))
        self.assertEqual(sources, paths)
        self.assertEqual([r[2] for r in rows], [r for r in relative for _ in range(2)])
        self.assertEqual([r[3:] for r in rows[:2]],
                         [('device_name', 'Example', 1), ('p2p_device_persistent_mac_addr', '02:00:00:00:00:01', 2)])

    def test_skip_unrelated_copies_and_the_other_file(self):
        decoys = ['data/media/0/backup/' + REL, 'data/media/0/backup/data/' + REL, 'backup/data/' + REL,
                  'storage/emulated/0/userdata/' + REL, 'data/misc/wifi/p2p_supplicant.conf',
                  'data/vendor/wifi/wpa/wpa_supplicant.conf']
        _, rows, sources, _ = self._run([self._write(p) for p in decoys])
        self.assertEqual((rows, sources), ([], []))

    def test_literal_brace_and_adjacent_comments(self):
        raw = (b'device_name={#note\r\n# other\n'
               b'p2p_device_persistent_mac_addr=02:00:00:00:00:01#note\n'
               b'device_name="Test #1"#note\n')
        _, rows, _, _ = self._run([self._write(REL, raw)])
        self.assertEqual([r[4:] for r in rows], [('{', 1), ('02:00:00:00:00:01', 3), ('"Test #1"', 4)])

    def test_no_block_or_unrelated_settings(self):
        raw = (b'other=setting\nnetwork={ # example\n device_name=ignored\n}#end\n'
               b'device_name=Visible\nnetwork={\n device_name=ignored')
        _, rows, _, _ = self._run([self._write(REL, raw)])
        self.assertEqual([r[3:] for r in rows], [('device_name', 'Visible', 5)])

    def test_physical_lines_and_non_utf8_bytes(self):
        raw = b'device_name=A\xe2\x80\xa8B\ndevice_name=\xfe\ndevice_name=\xff\n'
        _, rows, _, _ = self._run([self._write(REL, raw)])
        self.assertEqual([r[4:] for r in rows], [('A\u2028B', 1), (r'\xfe', 2), (r'\xff', 3)])

    def test_empty_sources_and_a_read_failure(self):
        empty = self._write('data/' + REL, b'# example\n')
        good = self._write('userdata/' + REL)
        missing = str(self.root / REL)
        _, rows, sources, log = self._run([empty, missing, good])
        self.assertEqual(len(rows), 2)
        self.assertEqual(sources, [empty, good])
        self.assertIn('FileNotFoundError', str(log.call_args_list))

    def test_recorded_time_only(self):
        path = self._write(REL)
        infos = {path: SimpleNamespace(modification_date=99.75)}
        _, rows, _, _ = self._run([path], infos)
        self.assertEqual(rows[0][:2], (datetime.fromtimestamp(99, timezone.utc), ''))
        _, rows, _, _ = self._run([path])
        self.assertEqual(rows[0][:2], ('', ''))


if __name__ == '__main__':
    unittest.main()
