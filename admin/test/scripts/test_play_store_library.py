"""Play Store library.db and localappstate.db. The stores are built here; the values are made up."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.artifacts import installedappsLibrary, installedappsVending

MS = 1767225600000  # 2026-01-01 00:00:00 UTC


class EvidenceContext:
    def __init__(self, root):
        self.root = root

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return Path(path).relative_to(self.root).as_posix()


class PlayStoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / 'evidence'

    def database(self, folder, name):
        path = self.root / folder / 'com.android.vending/databases' / name
        path.parent.mkdir(parents=True, exist_ok=True)
        return sqlite3.connect(path)

    def library(self, folder, *rows):
        db = self.database(folder, 'library.db')
        db.execute('CREATE TABLE ownership (account, library_id, doc_id, purchase_time, inapp_purchase_data, '
                   'subs_initiation_time, subs_valid_until_time, subs_auto_renewing)')
        db.executemany('INSERT INTO ownership VALUES (?, ?, ?, ?, ?, ?, ?, ?)', rows)
        db.commit()
        db.close()

    def run_artifact(self, function):
        headers, rows, _source = function.__wrapped__(EvidenceContext(self.root))
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, row)) for row in rows]

    def test_library_rows_name_the_user_and_the_library_id(self):
        for folder in ('data/data', 'data/user/10'):
            self.library(folder, ('acc', 'licensing', folder, 0, None, None, None, None))
        rows = self.run_artifact(installedappsLibrary.get_installedappsLibrary)
        self.assertEqual({(row['User'], row['Doc ID'], row['Library ID'], row['Library Entry Time']) for row in rows},
                         {('0', 'data/data', 'licensing', ''), ('10', 'data/user/10', 'licensing', '')})

    def test_appstate_with_and_without_the_newer_columns(self):
        for folder, extra in (('data/data', ''), ('data/user/10', ', install_reason, install_request_timestamp_ms, '
                                                                  'requesting_package_name')):
            db = self.database(folder, 'localappstate.db')
            db.execute('CREATE TABLE appstate (first_download_ms, package_name, title, last_update_timestamp_ms, '
                       f'auto_update, account{extra})')
            values = (0, 'a.b', 'T', 0, 1, 'acc') + (('single_install', MS, 'c.d') if extra else ())
            db.execute(f"INSERT INTO appstate VALUES ({', '.join('?' * len(values))})", values)
            db.commit()
            db.close()
        rows = {row['User']: row for row in self.run_artifact(installedappsVending.get_installedappsVending)}
        self.assertEqual((rows['0']['Install Request Time'], rows['0']['Requesting Package'], rows['0']['Title']),
                         ('', '', 'T'))
        self.assertEqual((str(rows['10']['Install Request Time']), rows['10']['Requesting Package'],
                          rows['10']['Install Reason'], rows['10']['Account']),
                         ('2026-01-01 00:00:00+00:00', 'c.d', 'single_install', 'acc'))


if __name__ == '__main__':
    unittest.main()
