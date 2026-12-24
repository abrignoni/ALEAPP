"""Call Logs rows from synthetic contacts and Samsung logs databases, with made-up values."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts.artifacts import calllogs

BASE_MS = 1767225600123  # 2026-01-01 00:00:00.123 UTC


class EvidenceContext:
    def __init__(self, root):
        self.root = root

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace('\\', '/')


def _build(path, table, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute(f'CREATE TABLE {table} (number, date INTEGER, duration INTEGER, type INTEGER, name)')
    db.executemany(f'INSERT INTO {table} VALUES (?,?,?,?,?)', rows)
    db.commit()
    db.close()


class CallLogsTest(unittest.TestCase):
    def test_users_copies_times_and_directions(self):
        contacts = 'com.android.providers.contacts/databases/contacts2.db'
        first, second = ('5550100', BASE_MS, 60, 1, 'First'), ('5550101', BASE_MS, 5, 2, None)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            _build(root / 'data/data' / contacts, 'calls', [first])
            _build(root / 'data/user/0' / contacts, 'calls', [first, second])
            _build(root / 'data/user/10' / contacts, 'calls', [first])
            _build(root / 'data/data/com.sec.android.provider.logsprovider/databases/logs.db', 'logs', [second])
            headers, rows, source = calllogs.get_calllogs.__wrapped__(EvidenceContext(root))
        names = [header if isinstance(header, str) else header[0] for header in headers]
        rows = [dict(zip(names, row)) for row in rows]
        self.assertEqual(4, len(source.split('\n')))
        self.assertEqual(
            [('5550100', '0', 'Incoming'), ('5550100', '10', 'Incoming'), ('5550101', '0', 'Outgoing'),
             ('5550101', '0', 'Outgoing')],
            sorted((row['number'], row['Android User'], row['direction']) for row in rows))
        self.assertEqual({'2026-01-01T00:00:00.123000+00:00'}, {row['start_date'].isoformat() for row in rows})
        self.assertEqual(['2026-01-01T00:00:05.123000+00:00', None],
                         [row['Start Plus Talk Time (calculated)'] and row['Start Plus Talk Time (calculated)'].isoformat() for row in rows if row['name'] is None])


if __name__ == '__main__':
    unittest.main()
