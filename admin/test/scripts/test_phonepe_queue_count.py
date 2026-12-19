"""PhonePe App Events: a queue whose header counts more elements than can be read keeps what was read
and logs the source with both counts."""
# pylint: disable=protected-access
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from scripts.artifacts import phonepe  # noqa: E402
import phonepe_stores_fixture  # noqa: E402


class Context:
    def __init__(self, root, files):
        self.root, self.files = root, files

    def get_files_found(self):
        return self.files

    def get_relative_path(self, path):
        return str(pathlib.Path(path).relative_to(self.root))


class TestPhonePeQueueCount(unittest.TestCase):
    def test_short_queue_is_logged_and_kept(self):
        raw = phonepe_stores_fixture.tree()['files/midwrite_uil_data_v2']
        elements, declared = phonepe._queue_elements(raw)
        self.assertEqual((len(elements), declared), (2, 3))
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            path = root / 'data/data/com.phonepe.app/files/midwrite_uil_data_v2'
            path.parent.mkdir(parents=True)
            path.write_bytes(raw)
            with patch.object(phonepe, 'logfunc') as log:
                _headers, rows, _sources = phonepe.get_phonepe_app_events.__wrapped__(Context(root, [path]))
        self.assertEqual([row[5] for row in rows], ['MIDWRITE_1', 'MIDWRITE_2'])
        messages = [call.args[0] for call in log.call_args_list]
        self.assertEqual(len(messages), 1)
        self.assertIn('midwrite_uil_data_v2', messages[0])
        self.assertIn('declares 3 elements but 2 were read', messages[0])

    def test_complete_queue_is_not_logged(self):
        raw = phonepe_stores_fixture.tree()['files/foxtrot_uil_data_v2']
        elements, declared = phonepe._queue_elements(raw)
        self.assertEqual(len(elements), declared)


if __name__ == '__main__':
    unittest.main()
