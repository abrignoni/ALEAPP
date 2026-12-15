"""Google Pay reads its data.db through scripts/sqlite_journal.py."""
import os
import shutil
import tempfile
import unittest
from unittest import mock

from admin.test.scripts.test_sqlite_journal import _build, _capture_interrupted_write
from scripts.artifacts.googlePay import _committed_rows

_LOG = 'scripts.sqlite_journal.logfunc'


class GooglePayCommittedRows(unittest.TestCase):
    """Google Pay reads its data.db through the shared helper."""

    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder)
        self.source = os.path.join(self.folder, 'source')
        self.path = os.path.join(self.folder, 'data.db')
        self.journal = f'{self.path}-journal'

    def test_hot_journal_gives_the_committed_rows(self):
        db = _build(self.source, rows=400)
        _capture_interrupted_write(db, self.source, self.path)
        db.close()
        with mock.patch(_LOG):
            rows = _committed_rows(self.path, 'SELECT value FROM items')
        self.assertEqual(len(rows), 400)
        self.assertTrue(all(value.startswith('old-') for (value,) in rows))

    def test_unsound_database_gives_no_rows(self):
        db = _build(self.source, rows=400)
        _capture_interrupted_write(db, self.source, self.path)
        db.close()
        with open(self.path, 'r+b') as handle:
            handle.seek(4096)
            handle.write(b'\xff' * 8192)
        with open(self.journal, 'r+b') as handle:
            handle.seek(512)
            handle.write(b'\xff' * 4096)
        with mock.patch('scripts.artifacts.googlePay.logfunc') as log:
            self.assertEqual(_committed_rows(self.path, 'SELECT value FROM items'), [])
        self.assertIn('not read', log.call_args.args[0])



if __name__ == '__main__':
    unittest.main()
