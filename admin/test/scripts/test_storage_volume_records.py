"""android_storage_volume_records reports every volume record and skips files that are not storage.xml records."""
import pathlib
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import androidStorageVolumeRecords as module  # noqa: E402  pylint: disable=wrong-import-position

VOLUMES = '''<?xml version='1.0' encoding='utf-8' standalone='yes' ?>
<volumes version="3" primaryStorageUuid="00000000-1111-2222-3333-444444444444">
  <volume type="0" fsUuid="AAAA-0001" partGuid="" userFlags="0" createdMillis="1700000000000"
          lastSeenMillis="1700000100000" lastTrimMillis="0" lastBenchMillis="0" />
  <volume type="1" fsUuid="00000000-1111-2222-3333-444444444444" partGuid="0123456789abcdef0123456789abcdef"
          nickname="Example card" userFlags="1" createdMillis="1700000200000" lastTrimMillis="0" lastBenchMillis="0" />
  <volume type="5" fsUuid="AAAA-0002" userFlags="0" createdMillis="0" lastSeenMillis="86400000" />
</volumes>'''


def _run(files):
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for index, text in enumerate(files):
            path = pathlib.Path(folder) / str(index) / 'system' / 'storage.xml'
            path.parent.mkdir(parents=True)
            path.write_bytes(text if isinstance(text, bytes) else text.encode('utf-8'))
            paths.append(str(path))
        context = SimpleNamespace(get_files_found=lambda: paths, get_relative_path=lambda value: value)
        _, rows, source = module.android_storage_volume_records.__wrapped__(context)
    return rows, source, paths


class Records(unittest.TestCase):

    def test_portable_adopted_and_unknown_type(self):
        rows, source, paths = _run([VOLUMES])
        self.assertEqual(rows, [
            (datetime(2023, 11, 14, 22, 13, 20, tzinfo=timezone.utc),
             datetime(2023, 11, 14, 22, 15, tzinfo=timezone.utc), 'AAAA-0001', 'Public', '', ''),
            (datetime(2023, 11, 14, 22, 16, 40, tzinfo=timezone.utc), '',
             '00000000-1111-2222-3333-444444444444', 'Private', 'Example card',
             '0123456789abcdef0123456789abcdef'),
            ('', datetime(1970, 1, 2, tzinfo=timezone.utc), 'AAAA-0002', '5', '', ''),
        ])
        self.assertEqual(source, paths[0])

    def test_other_and_damaged_files_do_not_stop_the_rest(self):
        rows, source, paths = _run(['<map><string name="a">b</string></map>', '<volumes><volume', b'ABX\x00\x10', VOLUMES])
        self.assertEqual(len(rows), 3)
        self.assertEqual(source, paths[3])


if __name__ == '__main__':
    unittest.main()
