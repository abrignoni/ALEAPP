import sys
import unittest
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import sqlite3
import tempfile

from scripts.artifacts.storagePathViews import (android_user, canonical_path, snapshot_key, store_user,
                                                union_view_rows, unique_files, user_files,
                                                without_snapshot_repeats)


class FakeContext:
    """Stands in for the artifact Context: files_found are extracted paths and
    get_relative_path strips the run's own extraction folder."""

    def __init__(self, files, data_folder='/out/ALEAPP_Output/data'):
        self._files = list(files)
        self._data_folder = data_folder

    def get_files_found(self):
        return list(self._files)

    def get_relative_path(self, full_path):
        prefix = self._data_folder.replace('\\', '/') + '/'
        if full_path.replace('\\', '/').startswith(prefix):
            return full_path[len(prefix):]
        return full_path


def extracted(*relative, data_folder='/out/ALEAPP_Output/data'):
    return [f'{data_folder}/{r}' for r in relative]


class TestCanonicalPath(unittest.TestCase):
    def test_credential_encrypted_views_share_a_key(self):
        keys = {canonical_path(p)[0] for p in (
            'Dump/data/data/com.foo/databases/x.db',
            'Dump/data/user/0/com.foo/databases/x.db',
            'Dump/data_mirror/data_ce/null/0/com.foo/databases/x.db',
        )}
        self.assertEqual(len(keys), 1)

    def test_device_encrypted_views_share_a_key(self):
        keys = {canonical_path(p)[0] for p in (
            'Dump/data/user_de/0/com.foo/databases/x.db',
            'Dump/data_mirror/data_de/null/0/com.foo/databases/x.db',
        )}
        self.assertEqual(len(keys), 1)

    def test_credential_and_device_encrypted_stay_apart(self):
        """They are different directories holding different files. pixel3_a12 carries
        com.android.providers.telephony/databases/mmssms.db in both and they differ."""
        ce, _ = canonical_path('Dump/data/data/com.foo/databases/x.db')
        de, _ = canonical_path('Dump/data/user_de/0/com.foo/databases/x.db')
        self.assertNotEqual(ce, de)

    def test_android_users_stay_apart(self):
        a, _ = canonical_path('data/user/0/com.foo/databases/x.db')
        b, _ = canonical_path('data/user/10/com.foo/databases/x.db')
        self.assertNotEqual(a, b)

    def test_data_data_outranks_the_other_spellings(self):
        ranks = {p: canonical_path(p)[1] for p in (
            'Dump/data/data/com.foo/x',
            'Dump/data/user/0/com.foo/x',
            'Dump/data_mirror/data_ce/null/0/com.foo/x',
        )}
        self.assertEqual(min(ranks, key=ranks.get), 'Dump/data/data/com.foo/x')

    def test_paths_outside_an_app_data_directory_are_untouched(self):
        for path in ('Dump/system/build.prop', 'Dump/data/media/0/DCIM/a.jpg'):
            self.assertEqual(canonical_path(path), (path, 0))

    def test_keys_of_the_data_layouts_are_pinned(self):
        """The key is read by artifacts, so adding a view must not move these."""
        expected = {
            'Dump/data/data/com.foo/x.db': 'Dump/\x00ce:0\x00/com.foo/x.db',
            'Dump/data/user/10/com.foo/x.db': 'Dump/\x00ce:10\x00/com.foo/x.db',
            'Dump/data/user_de/10/com.foo/x.db': 'Dump/\x00de:10\x00/com.foo/x.db',
            'data_mirror/data_ce/null/0/com.foo/x.db': '\x00ce:0\x00/com.foo/x.db',
            'data_mirror/data_de/null/0/com.foo/x.db': '\x00de:0\x00/com.foo/x.db',
        }
        for path, key in expected.items():
            self.assertEqual(canonical_path(path)[0], key)

    def test_the_data_layout_spellings_keep_their_order(self):
        ranks = [canonical_path(p)[1] for p in (
            'Dump/data/data/com.foo/x',
            'Dump/data/user_de/0/com.foo/x',
            'Dump/data/user/0/com.foo/x',
            'Dump/data_mirror/data_ce/null/0/com.foo/x',
            'Dump/data_mirror/data_de/null/0/com.foo/x',
        )]
        self.assertEqual(ranks, sorted(ranks))
        self.assertEqual(len(set(ranks)), len(ranks))


class TestUserdataPartitionRoot(unittest.TestCase):
    """An extraction that exposes the userdata partition carries data/, user/<n>/ and
    user_de/<n>/ directly under a userdata folder (samsungs20_a13)."""

    def test_the_key_has_the_form_the_data_layouts_give(self):
        pairs = (
            ('Dump/Volumes/userdata/data/com.foo/x.db', 'Dump/Volumes/data/data/com.foo/x.db'),
            ('Dump/Volumes/userdata/user/150/com.foo/x.db', 'Dump/Volumes/data/user/150/com.foo/x.db'),
            ('Dump/Volumes/userdata/user_de/150/com.foo/x.db', 'Dump/Volumes/data/user_de/150/com.foo/x.db'),
        )
        for partition_root, data_layout in pairs:
            self.assertEqual(canonical_path(partition_root)[0], canonical_path(data_layout)[0])

    def test_storage_class_and_user_are_read(self):
        expected = {
            'Dump/userdata/data/com.foo/x.db': 'Dump/\x00ce:0\x00/com.foo/x.db',
            'Dump/userdata/user/150/com.foo/x.db': 'Dump/\x00ce:150\x00/com.foo/x.db',
            'Dump/userdata/user_de/0/com.foo/x.db': 'Dump/\x00de:0\x00/com.foo/x.db',
            'Dump/userdata/user_de/150/com.foo/x.db': 'Dump/\x00de:150\x00/com.foo/x.db',
            'userdata/data/com.foo/x.db': '\x00ce:0\x00/com.foo/x.db',
        }
        for path, key in expected.items():
            self.assertEqual(canonical_path(path)[0], key)

    def test_user_zero_spellings_share_a_key_and_data_is_preferred(self):
        data, data_rank = canonical_path('Dump/userdata/data/com.foo/x.db')
        user, user_rank = canonical_path('Dump/userdata/user/0/com.foo/x.db')
        self.assertEqual(data, user)
        self.assertLess(data_rank, user_rank)

    def test_credential_and_device_encrypted_stay_apart(self):
        ce, _ = canonical_path('Dump/userdata/data/com.foo/x.db')
        de, _ = canonical_path('Dump/userdata/user_de/0/com.foo/x.db')
        self.assertNotEqual(ce, de)

    def test_android_users_stay_apart(self):
        a, _ = canonical_path('Dump/userdata/data/com.foo/x.db')
        b, _ = canonical_path('Dump/userdata/user/150/com.foo/x.db')
        self.assertNotEqual(a, b)

    def test_a_storage_view_inside_an_app_directory_does_not_take_the_key(self):
        """An app can keep a data/user/0 folder in its own cache. The enclosing app
        data directory is the one that says whose storage the file is in."""
        key, _ = canonical_path('Dump/userdata/user/150/com.foo/cache/data/user/0/com.foo/y')
        self.assertEqual(key, 'Dump/\x00ce:150\x00/com.foo/cache/data/user/0/com.foo/y')

    def test_other_folders_of_the_partition_are_untouched(self):
        for path in ('Dump/userdata/system/users/0.xml',
                     'Dump/userdata/media/0/Android/data/com.foo/files/a.jpg',
                     'Dump/userdata/system_ce/0/accounts_ce.db',
                     'Dump/userdata/misc_de/0/apexdata/x',
                     'Dump/myuserdata/data/com.foo/x.db'):
            self.assertEqual(canonical_path(path), (path, 0))


class TestRawPartitionRoot(unittest.TestCase):
    def test_android_user_from_the_volume_root(self):
        for path, user in (
            ('lba0/data/com.foo/x.db', '0'),
            ('lba0/user/10/com.foo/x.db', '10'),
            (r'p1_lba2048\user_de\10\com.foo\x.db', '10'),
            ('p3_lba239616_basic_data_partition/user/7/com.foo/x.db', '7'),
            ('disk0_img_p1_lba2048/user/11/com.foo/x.db', '11'),
            ('lba0/user/10/com.foo/cache/data/user/0/com.foo/y', '10'),
        ):
            with self.subTest(path=path):
                self.assertEqual(android_user(path), user)

    def test_only_the_same_volume_user_and_storage_share_a_key(self):
        data, rank = canonical_path('lba0/data/com.foo/x.db')
        user, user_rank = canonical_path('lba0/user/0/com.foo/x.db')
        self.assertEqual(data, 'lba0/\x00ce:0\x00/com.foo/x.db')
        self.assertEqual(data, user)
        self.assertLess(rank, user_rank)
        self.assertEqual(canonical_path('lba0/user_de/10/com.foo/x.db')[0],
                         'lba0/\x00de:10\x00/com.foo/x.db')

    def test_unique_files_keeps_other_volumes_users_and_storage(self):
        files = extracted('lba0/user/0/com.foo/x.db', 'lba0/data/com.foo/x.db',
                          'p1_lba2048/data/com.foo/x.db', 'lba0/user/10/com.foo/x.db',
                          'lba0/user_de/0/com.foo/x.db')
        self.assertEqual(list(unique_files(FakeContext(files))), files[1:])

    def test_other_layouts_keep_their_user(self):
        for path, user in (
            ('lba0/data/user/10/com.foo/x.db', '10'),
            ('lba0/data/user_de/10/com.foo/x.db', '10'),
            ('lba0/media/0/Android/data/com.foo/x.db', ''),
            ('lba0/data/media/10/Android/data/com.foo/x.db', ''),
            ('lba0/data/system_ce/10/accounts_ce.db', ''),
            ('lba0/data/misc_ce/10/rollback/9/com.foo/x.db', ''),
            ('dump/lba0/user/10/com.foo/x.db', ''),
            ('lba0extra/user/10/com.foo/x.db', ''),
            ('user/10/com.foo/x.db', ''),
        ):
            with self.subTest(path=path):
                self.assertEqual(android_user(path), user)


class TestUniqueFiles(unittest.TestCase):
    def test_three_views_collapse_to_the_data_data_copy(self):
        files = extracted(
            'Dump/data/user/0/com.foo/databases/x.db',
            'Dump/data_mirror/data_ce/null/0/com.foo/databases/x.db',
            'Dump/data/data/com.foo/databases/x.db',
        )
        kept = unique_files(FakeContext(files))
        self.assertEqual(kept, [f for f in files if '/data/data/' in f])

    def test_an_extraction_with_one_view_is_unchanged(self):
        files = extracted(
            'Dump/data/data/com.foo/databases/x.db',
            'Dump/data/data/com.bar/databases/y.db',
        )
        self.assertEqual(unique_files(FakeContext(files)), files)

    def test_a_file_present_only_under_a_mirror_is_kept(self):
        files = extracted('Dump/data_mirror/data_ce/null/0/com.foo/databases/x.db')
        self.assertEqual(unique_files(FakeContext(files)), files)

    def test_order_follows_first_appearance(self):
        files = extracted(
            'Dump/data/user/0/com.b/x.db',
            'Dump/data/user/0/com.a/x.db',
            'Dump/data/data/com.b/x.db',
            'Dump/data/data/com.a/x.db',
        )
        kept = unique_files(FakeContext(files))
        self.assertEqual([Path(f).parent.name for f in kept], ['com.b', 'com.a'])

    def test_the_extraction_folder_is_not_mistaken_for_evidence(self):
        """The run's own folder is named 'data', so on an extraction whose members
        start with 'data/' the on-disk path reads .../data/data/data/com.foo. Only the
        evidence relative path distinguishes the harness boundary from the evidence."""
        files = extracted('data/data/com.foo/x.db', 'data/user/0/com.foo/x.db')
        kept = unique_files(FakeContext(files))
        self.assertEqual(kept, ['/out/ALEAPP_Output/data/data/data/com.foo/x.db'])

    def test_partition_root_users_are_all_kept(self):
        files = extracted(
            'Dump/userdata/data/com.foo/databases/x.db',
            'Dump/userdata/user/150/com.foo/databases/x.db',
            'Dump/userdata/user_de/0/com.foo/databases/x.db',
            'Dump/userdata/user_de/150/com.foo/databases/x.db',
        )
        self.assertEqual(unique_files(FakeContext(files)), files)

    def test_partition_root_user_zero_collapses_to_the_data_copy(self):
        files = extracted(
            'Dump/userdata/user/0/com.foo/databases/x.db',
            'Dump/userdata/data/com.foo/databases/x.db',
        )
        self.assertEqual(unique_files(FakeContext(files)), files[1:])

    def test_sidecars_track_their_database(self):
        files = extracted(
            'Dump/data/data/com.foo/databases/x.db',
            'Dump/data/data/com.foo/databases/x.db-wal',
            'Dump/data/user/0/com.foo/databases/x.db',
            'Dump/data/user/0/com.foo/databases/x.db-wal',
        )
        kept = unique_files(FakeContext(files))
        self.assertTrue(all('/data/data/' in f for f in kept))
        self.assertEqual(len(kept), 2)


class TestRollbackSnapshots(unittest.TestCase):
    """Snapshots of an app's data kept for a rollback, under misc_ce or misc_de."""

    SNAP = 'Dump/data/misc_ce/0/rollback/1731940472/com.foo/databases/x.db'
    LIVE = 'Dump/data/data/com.foo/databases/x.db'

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / 'ALEAPP_Output' / 'data'

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, relative, content):
        path = self.data / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return str(path)

    def run_unique(self, files):
        return unique_files(FakeContext(files, data_folder=str(self.data)))

    def test_the_snapshot_key_is_the_live_files_key(self):
        self.assertEqual(snapshot_key(self.SNAP), canonical_path(self.LIVE)[0])
        self.assertEqual(snapshot_key('SamsungS20/Volumes/userdata/misc_ce/0/rollback/9/com.foo/x'),
                         canonical_path('SamsungS20/Volumes/userdata/data/com.foo/x')[0])
        self.assertEqual(snapshot_key('data/misc_de/10/rollback/9/com.foo/x'),
                         canonical_path('data/user_de/10/com.foo/x')[0])

    def test_other_paths_have_no_snapshot_key(self):
        for path in (self.LIVE, 'Dump/data/misc_ce/0/apexrollback/9/com.android.foo/x',
                     'Dump/data/misc/wifi/x.json', 'Dump/data/rollback/9/rollback.json'):
            self.assertIsNone(snapshot_key(path))

    def test_an_identical_snapshot_is_left_out(self):
        live = self.write(self.LIVE, b'same')
        snap = self.write(self.SNAP, b'same')
        self.assertEqual(self.run_unique([snap, live]), [live])

    def test_raw_snapshots_match_live_files_only_on_the_same_volume(self):
        for storage, view in (('ce', 'user'), ('de', 'user_de')):
            with self.subTest(storage=storage):
                live = self.write(f'lba0/{view}/10/com.foo/x.db', b'same')
                snap = self.write(f'lba0/misc_{storage}/10/rollback/9/com.foo/x.db', b'same')
                other = self.write(f'p1_lba2048/misc_{storage}/10/rollback/9/com.foo/x.db', b'same')
                self.assertEqual(self.run_unique([snap, other, live]), [other, live])

    def test_a_snapshot_that_differs_is_kept_in_its_place(self):
        live = self.write(self.LIVE, b'now')
        snap = self.write(self.SNAP, b'before the update')
        self.assertEqual(self.run_unique([snap, live]), [snap, live])

    def test_a_snapshot_of_the_same_size_that_differs_is_kept(self):
        live = self.write(self.LIVE, b'abcd')
        snap = self.write(self.SNAP, b'abce')
        self.assertEqual(self.run_unique([live, snap]), [live, snap])

    def test_a_snapshot_without_its_live_copy_is_kept(self):
        snap = self.write(self.SNAP, b'only copy')
        other = self.write('Dump/data/data/com.bar/databases/x.db', b'only copy')
        self.assertEqual(self.run_unique([snap, other]), [snap, other])

    def test_a_snapshot_is_compared_with_its_own_users_copy(self):
        user10 = self.write('Dump/data/user/10/com.foo/databases/x.db', b'same')
        snap = self.write(self.SNAP, b'same')
        self.assertEqual(self.run_unique([user10, snap]), [user10, snap])
        snap10 = self.write('Dump/data/misc_ce/10/rollback/5/com.foo/databases/x.db', b'same')
        self.assertEqual(self.run_unique([user10, snap10]), [user10])

    def test_device_encrypted_snapshots_compare_with_user_de(self):
        live = self.write('Dump/data/user_de/0/com.foo/x.xml', b'same')
        snap = self.write('Dump/data/misc_de/0/rollback/5/com.foo/x.xml', b'same')
        ce_live = self.write('Dump/data/data/com.foo/x.xml', b'same')
        self.assertEqual(self.run_unique([ce_live, live, snap]), [ce_live, live])

    def test_live_views_still_collapse_beside_a_snapshot(self):
        live = self.write(self.LIVE, b'same')
        mirror = self.write('Dump/data_mirror/data_ce/null/0/com.foo/databases/x.db', b'same')
        snap = self.write(self.SNAP, b'same')
        self.assertEqual(self.run_unique([mirror, snap, live]), [live])

    def test_a_snapshot_names_no_android_user(self):
        """A kept snapshot must not share a (user, name) key with the live copy."""
        self.assertEqual(android_user(self.SNAP), '')


class TestRollbackSnapshotSidecars(unittest.TestCase):
    """A snapshot whose main file matches the live copy can still hold rows in its -wal."""

    SNAP = 'Dump/data/misc_ce/0/rollback/7/com.foo/databases/x.db'
    LIVE = 'Dump/data/data/com.foo/databases/x.db'

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.data = self.root / 'ALEAPP_Output' / 'data'
        self.writer = self.root / 'writer.db'
        self.connection = sqlite3.connect(self.writer, isolation_level=None)
        self.connection.execute('PRAGMA journal_mode=WAL')
        self.connection.execute('PRAGMA wal_autocheckpoint=0')
        self.connection.execute('CREATE TABLE t(v TEXT)')
        self.connection.execute("INSERT INTO t VALUES ('in the main file')")
        self.connection.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        self.main = self.writer.read_bytes()
        self.connection.execute("INSERT INTO t VALUES ('only in the log')")
        self.wal = Path(f'{self.writer}-wal').read_bytes()

    def tearDown(self):
        self.connection.close()
        self.tmp.cleanup()

    def write(self, relative, content):
        path = self.data / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return str(path)

    def pair(self):
        return self.write(self.SNAP, self.main), self.write(self.LIVE, self.main)

    def run_unique(self, files):
        return unique_files(FakeContext(files, data_folder=str(self.data)))

    def test_a_snapshot_with_rows_only_in_its_wal_is_kept_and_reads_them(self):
        snap, live = self.pair()
        self.write(f'{self.SNAP}-wal', self.wal)
        self.assertEqual(self.run_unique([snap, live]), [snap, live])
        db = sqlite3.connect(f'{Path(snap).as_uri()}?mode=ro', uri=True)
        try:
            rows = [row[0] for row in db.execute('SELECT v FROM t')]
        finally:
            db.close()
        self.assertIn('only in the log', rows)

    def test_a_live_wal_the_snapshot_lacks_keeps_the_snapshot(self):
        snap, live = self.pair()
        self.write(f'{self.LIVE}-wal', self.wal)
        self.assertEqual(self.run_unique([snap, live]), [snap, live])

    def test_identical_wals_leave_the_snapshot_out(self):
        snap, live = self.pair()
        self.write(f'{self.SNAP}-wal', self.wal)
        self.write(f'{self.LIVE}-wal', self.wal)
        self.assertEqual(self.run_unique([snap, live]), [live])

    def test_a_missing_and_an_empty_wal_are_equal(self):
        snap, live = self.pair()
        self.write(f'{self.SNAP}-wal', b'')
        self.assertEqual(self.run_unique([snap, live]), [live])

    def test_a_wal_of_only_its_header_holds_no_content(self):
        snap, live = self.pair()
        self.write(f'{self.SNAP}-wal', self.wal[:32])
        self.assertEqual(self.run_unique([snap, live]), [live])

    def test_a_differing_shm_is_not_compared(self):
        snap, live = self.pair()
        self.write(f'{self.SNAP}-shm', b'a' * 32768)
        self.write(f'{self.LIVE}-shm', b'b' * 32768)
        self.assertEqual(self.run_unique([snap, live]), [live])

    def test_a_differing_journal_keeps_the_snapshot(self):
        snap, live = self.pair()
        self.write(f'{self.SNAP}-journal', b'\xd9\xd5\x05\xf9\x20\xa1\x63\xd7 pages')
        self.assertEqual(self.run_unique([snap, live]), [snap, live])

    def test_a_file_that_is_not_sqlite_ignores_a_neighbour_named_wal(self):
        snap = self.write(self.SNAP, b'not a database')
        live = self.write(self.LIVE, b'not a database')
        self.write(f'{self.SNAP}-wal', b'x' * 100)
        self.assertEqual(self.run_unique([snap, live]), [live])


class TestWithoutSnapshotRepeats(unittest.TestCase):
    LIVE = 'Dump/data/data/com.foo/databases/x.db'
    LIVE10 = 'Dump/data/user/10/com.foo/databases/x.db'
    SNAP = 'Dump/data/misc_ce/0/rollback/7/com.foo/databases/x.db'
    SNAP10 = 'Dump/data/misc_ce/10/rollback/7/com.foo/databases/x.db'

    def test_a_snapshot_row_the_live_copy_repeats_is_left_out(self):
        rows = [('a', 1, self.LIVE), ('a', 1, self.SNAP)]
        self.assertEqual(without_snapshot_repeats(rows), [('a', 1, self.LIVE)])

    def test_a_row_only_the_snapshot_holds_is_kept(self):
        rows = [('a', 1, self.LIVE), ('a', 1, self.SNAP), ('gone', 2, self.SNAP)]
        self.assertEqual(without_snapshot_repeats(rows), [('a', 1, self.LIVE), ('gone', 2, self.SNAP)])

    def test_a_changed_row_is_kept(self):
        rows = [('a', 1, self.LIVE), ('a', 2, self.SNAP)]
        self.assertEqual(without_snapshot_repeats(rows), rows)

    def test_another_users_live_row_does_not_answer(self):
        rows = [('a', 1, self.LIVE10), ('a', 1, self.SNAP)]
        self.assertEqual(without_snapshot_repeats(rows), rows)
        rows = [('a', 1, self.LIVE10), ('a', 1, self.SNAP10)]
        self.assertEqual(without_snapshot_repeats(rows), [('a', 1, self.LIVE10)])

    def test_each_live_row_answers_for_one_snapshot_row(self):
        rows = [('a', 1, self.SNAP), ('a', 1, self.LIVE), ('a', 1, self.SNAP)]
        self.assertEqual(without_snapshot_repeats(rows), [('a', 1, self.LIVE), ('a', 1, self.SNAP)])

    def test_rows_from_live_sources_are_never_removed(self):
        rows = [('a', 1, self.LIVE), ('a', 1, self.LIVE), ('a', 1, 'Dump/data/data/com.bar/x.db')]
        self.assertEqual(without_snapshot_repeats(rows), rows)

    def test_the_source_can_sit_at_any_position(self):
        rows = [(self.LIVE, 'a'), (self.SNAP, 'a'), (self.SNAP, 'b')]
        self.assertEqual(without_snapshot_repeats(rows, 0), [(self.LIVE, 'a'), (self.SNAP, 'b')])

    def test_device_encrypted_snapshots_match_user_de(self):
        rows = [('a', 'Dump/data/user_de/0/com.foo/x'), ('a', 'Dump/data/misc_de/0/rollback/7/com.foo/x'),
                ('a', 'Dump/data/misc_ce/0/rollback/7/com.foo/x')]
        self.assertEqual(without_snapshot_repeats(rows), [rows[0], rows[2]])


class TestKeepDifferingViews(unittest.TestCase):
    """keep_differing_views keeps a copy under another spelling when it reads differently."""

    DATA = 'Dump/data/data/com.foo/databases/x.db'
    USER0 = 'Dump/data/user/0/com.foo/databases/x.db'
    MIRROR = 'Dump/data_mirror/data_ce/null/0/com.foo/databases/x.db'
    USER10 = 'Dump/data/user/10/com.foo/databases/x.db'

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.data = self.root / 'ALEAPP_Output' / 'data'
        writer = self.root / 'writer.db'
        self.connection = sqlite3.connect(writer, isolation_level=None)
        self.connection.execute('PRAGMA journal_mode=WAL')
        self.connection.execute('PRAGMA wal_autocheckpoint=0')
        self.connection.execute('CREATE TABLE t(v TEXT)')
        self.connection.execute("INSERT INTO t VALUES ('shared')")
        self.connection.execute('PRAGMA wal_checkpoint(TRUNCATE)')
        self.main = writer.read_bytes()
        self.connection.execute("INSERT INTO t VALUES ('only in one log')")
        self.wal = Path(f'{writer}-wal').read_bytes()

    def tearDown(self):
        self.connection.close()
        self.tmp.cleanup()

    def write(self, relative, content):
        path = self.data / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        return str(path)

    def run_unique(self, files, keep=True):
        return unique_files(FakeContext(files, data_folder=str(self.data)), keep_differing_views=keep)

    def test_identical_copies_still_collapse(self):
        files = [self.write(self.USER0, self.main), self.write(self.DATA, self.main),
                 self.write(self.MIRROR, self.main)]
        self.assertEqual(self.run_unique(files), [files[1]])

    def test_a_copy_whose_wal_differs_is_kept_after_the_preferred_one(self):
        files = [self.write(self.USER0, self.main), self.write(self.DATA, self.main)]
        self.write(f'{self.USER0}-wal', self.wal)
        self.assertEqual(self.run_unique(files), [files[1], files[0]])

    def test_the_option_off_keeps_only_the_preferred_copy(self):
        files = [self.write(self.USER0, self.main), self.write(self.DATA, self.main)]
        self.write(f'{self.USER0}-wal', self.wal)
        self.assertEqual(self.run_unique(files, keep=False), [files[1]])
        self.assertEqual(unique_files(FakeContext(files, data_folder=str(self.data))), [files[1]])

    def test_of_two_extra_copies_reading_alike_one_is_kept(self):
        files = [self.write(self.DATA, self.main), self.write(self.USER0, self.main),
                 self.write(self.MIRROR, self.main)]
        self.write(f'{self.USER0}-wal', self.wal)
        self.write(f'{self.MIRROR}-wal', self.wal)
        self.assertEqual(self.run_unique(files), [files[0], files[1]])

    def test_an_unreadable_preferred_copy_keeps_the_good_one(self):
        files = [self.write(self.DATA, b'not a database'), self.write(self.USER0, self.main)]
        self.assertEqual(self.run_unique(files), files)

    def test_another_user_is_its_own_store(self):
        files = [self.write(self.DATA, self.main), self.write(self.USER10, self.main)]
        self.assertEqual(self.run_unique(files), files)

    def test_a_snapshot_matching_an_extra_copy_is_left_out(self):
        snap = 'Dump/data/misc_ce/0/rollback/7/com.foo/databases/x.db'
        files = [self.write(self.DATA, self.main), self.write(self.USER0, self.main), self.write(snap, self.main)]
        self.write(f'{self.USER0}-wal', self.wal)
        self.write(f'{snap}-wal', self.wal)
        self.assertEqual(self.run_unique(files), [files[0], files[1]])

    def test_user_files_passes_the_option_through(self):
        files = [self.write(self.DATA, self.main), self.write(self.USER0, self.main)]
        self.write(f'{self.USER0}-wal', self.wal)
        context = FakeContext(files, data_folder=str(self.data))
        self.assertEqual(len(user_files(context, 'x.db')), 1)
        self.assertEqual([p for p, _u in user_files(context, 'x.db', keep_differing_views=True)], files)


class TestUnionViewRows(unittest.TestCase):
    DATA = '/out/ALEAPP_Output/data/Dump/data/data/com.foo/databases/x.db'
    USER0 = '/out/ALEAPP_Output/data/Dump/data/user/0/com.foo/databases/x.db'
    MIRROR = '/out/ALEAPP_Output/data/Dump/data_mirror/data_ce/null/0/com.foo/databases/x.db'
    USER10 = '/out/ALEAPP_Output/data/Dump/data/user/10/com.foo/databases/x.db'

    def union(self, file_rows, ignore=()):
        return union_view_rows(FakeContext([]), file_rows, ignore)

    def test_shared_rows_once_and_each_copys_own_rows_kept(self):
        rows = self.union([(self.DATA, [('a',), ('b',)]), (self.USER0, [('a',), ('c',)])])
        self.assertEqual(rows, [('a',), ('b',), ('c',)])

    def test_a_row_held_twice_in_one_copy_stays_twice(self):
        rows = self.union([(self.DATA, [('a',), ('a',)]), (self.USER0, [('a',), ('a',), ('a',)])])
        self.assertEqual(rows, [('a',)] * 3)

    def test_three_copies(self):
        rows = self.union([(self.DATA, [('a',)]), (self.USER0, [('a',), ('b',)]), (self.MIRROR, [('b',), ('c',)])])
        self.assertEqual(rows, [('a',), ('b',), ('c',)])

    def test_another_users_rows_are_never_folded(self):
        rows = self.union([(self.DATA, [('a',)]), (self.USER10, [('a',)])])
        self.assertEqual(rows, [('a',), ('a',)])

    def test_an_ignored_path_column_does_not_split_a_shared_row(self):
        rows = self.union([(self.DATA, [('a', 'data/data')]), (self.USER0, [('a', 'data/user/0'), ('b', 'data/user/0')])],
                          ignore={1})
        self.assertEqual(rows, [('a', 'data/data'), ('b', 'data/user/0')])

    def test_without_ignore_a_path_column_splits_it(self):
        rows = self.union([(self.DATA, [('a', 'data/data')]), (self.USER0, [('a', 'data/user/0')])])
        self.assertEqual(len(rows), 2)

    def test_one_copy_passes_through(self):
        rows = [('a',), ('b',), ('a',)]
        self.assertEqual(self.union([(self.DATA, rows)]), rows)


class TestStoreUser(unittest.TestCase):
    """store_user names the live user and the rollback snapshot a path sits in."""

    def test_user_zero_live_paths(self):
        self.assertEqual(store_user('Dump/data/data/com.foo/databases/x.db'), '0')
        self.assertEqual(store_user('Dump/data/user/0/com.foo/databases/x.db'), '0')

    def test_a_nonzero_live_user_is_named(self):
        self.assertEqual(store_user('Dump/data/user/10/com.foo/databases/x.db'), '10')
        self.assertEqual(store_user('Dump/data/user_de/150/com.foo/x.xml'), '150')

    def test_a_rollback_snapshot_names_its_user_and_id(self):
        self.assertEqual(store_user('Dump/data/misc_ce/0/rollback/1731940472/com.foo/databases/x.db'),
                         '0 (rollback snapshot 1731940472)')
        self.assertEqual(store_user('Dump/data/misc_de/10/rollback/9/com.foo/x.xml'),
                         '10 (rollback snapshot 9)')
        self.assertEqual(store_user('SamsungS20/Volumes/userdata/misc_ce/10/rollback/5/com.foo/x'),
                         '10 (rollback snapshot 5)')

    def test_windows_separators_are_handled(self):
        self.assertEqual(store_user(r'Dump\data\user\10\com.foo\databases\x.db'), '10')
        self.assertEqual(store_user(r'Dump\data\misc_ce\0\rollback\7\com.foo\x.db'),
                         '0 (rollback snapshot 7)')

    def test_a_path_outside_app_data_names_no_user(self):
        self.assertEqual(store_user('Dump/data/misc/wifi/x.json'), '')
        self.assertEqual(store_user('Dump/system/build.prop'), '')


if __name__ == '__main__':
    unittest.main()
