"""InShot projects and clips: the project sort tolerates a missing creation time, and a cover
is matched within the same Android user. Values are made up."""
import json
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.artifacts import inshot

VP = 'files/inshot/.VideoProfile'
PC = 'files/inshot/.ProfileCover'


class EvidenceContext:
    def __init__(self, root):
        self.root = root

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace('\\', '/')


def _profile(path, document):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document), encoding='utf-8')


def _projects(root):
    with mock.patch.object(inshot, 'check_in_media', side_effect=lambda p, n: Path(p).read_bytes().decode()):
        headers, rows, _s = inshot.inshot_projects.__wrapped__(EvidenceContext(root))
    names = [h[0] if isinstance(h, tuple) else h for h in headers]
    return [dict(zip(names, row)) for row in rows]


class InshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / 'evidence'

    def tearDown(self):
        self.temp.cleanup()

    def test_projects_sort_tolerates_a_missing_create_time(self):
        pkg = 'data/data/com.camerasideas.instashot'
        _profile(self.root / f'{pkg}/{VP}/Video_A.profile', {'CreateTime': 1788709364000})
        _profile(self.root / f'{pkg}/{VP}/Video_B.profile', {})  # no CreateTime
        rows = _projects(self.root)  # must not raise
        self.assertEqual(len(rows), 2)
        # The timed project sorts first (reverse), the untimed one last with an empty Created.
        self.assertNotEqual(rows[0]['Created'], '')
        self.assertEqual(rows[1]['Created'], '')

    def test_cover_is_matched_within_the_same_user(self):
        for user_dir, name, cover_bytes in (('data/data', 'Video_X', b'COV0'),
                                            ('data/user/10', 'Video_Y', b'COV10')):
            pkg = f'{user_dir}/com.camerasideas.instashot'
            _profile(self.root / f'{pkg}/{VP}/{name}.profile', {'CreateTime': 1788709364000, 'Cover': 'c.jpg'})
            (self.root / f'{pkg}/{PC}').mkdir(parents=True, exist_ok=True)
            (self.root / f'{pkg}/{PC}/c.jpg').write_bytes(cover_bytes)
        rows = {r['Android User']: r['Cover'] for r in _projects(self.root)}
        self.assertEqual(rows, {'0': 'COV0', '10': 'COV10'})

    def test_snapshot_project_keeps_its_own_cover(self):
        # A rollback snapshot whose project differs from the live one, but whose cover is
        # byte-identical. The dedup drops the identical cover copy, so the index must be built
        # from every staged copy or the snapshot project's Cover goes blank.
        pkg = 'com.camerasideas.instashot'
        for store_dir, created in (('data/data', 1788709364000), ('data/misc_ce/0/rollback/1', 1788700000000)):
            _profile(self.root / f'{store_dir}/{pkg}/{VP}/Video_A.profile', {'CreateTime': created, 'Cover': 'c.jpg'})
            (self.root / f'{store_dir}/{pkg}/{PC}').mkdir(parents=True, exist_ok=True)
            (self.root / f'{store_dir}/{pkg}/{PC}/c.jpg').write_bytes(b'SAMECOVER')
        covers = [r['Cover'] for r in _projects(self.root)]
        self.assertEqual(len(covers), 2)
        self.assertTrue(all(c == 'SAMECOVER' for c in covers), covers)

    def test_cover_resolves_when_relative_paths_use_backslashes(self):
        # The folder seeker returns backslashes on Windows; the cover must still be matched.
        pkg = 'com.camerasideas.instashot'
        _profile(self.root / f'data/data/{pkg}/{VP}/Video_A.profile', {'CreateTime': 1788709364000, 'Cover': 'c.jpg'})
        (self.root / f'data/data/{pkg}/{PC}').mkdir(parents=True, exist_ok=True)
        (self.root / f'data/data/{pkg}/{PC}/c.jpg').write_bytes(b'WINCOVER')

        class WindowsPaths(EvidenceContext):
            def get_relative_path(self, path):
                return super().get_relative_path(path).replace('/', '\\')

        with mock.patch.object(inshot, 'check_in_media', side_effect=lambda p, n: Path(p).read_bytes().decode()):
            headers, rows, _s = inshot.inshot_projects.__wrapped__(WindowsPaths(self.root))
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        row = dict(zip(names, rows[0]))
        self.assertEqual(row['Cover'], 'WINCOVER')


if __name__ == '__main__':
    unittest.main()
