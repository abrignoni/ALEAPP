"""google_calculator_history also reads the ColorOS calculator's Expressions.db and names the app on each row.

The databases are written here with the AOSP ExactCalculator layout (ExpressionDB table,
CalculatorExpr serialization), the expressions table that a ColorOS calculator database seen on a
private sample also holds; the values are invented, so no value comes from an extraction.
"""
import fnmatch
import pathlib
import shutil
import sqlite3
import struct
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import googleCalculator as module


def _utf(text):
    raw = text.encode()
    return struct.pack('>H', len(raw)) + raw


def _expression(*tokens):
    """CalculatorExpr bytes: a constant is a str, an operator a one-character bytes."""
    body = b''
    for token in tokens:
        body += token if isinstance(token, bytes) else b'\x00' + _utf(token) + b'\x00'
    return struct.pack('>i', len(tokens)) + body


class GoogleCalculatorTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def _db(self, package, rows):
        path = self.root / 'data' / 'data' / package / 'databases' / 'Expressions.db'
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        db.execute('CREATE TABLE expressions (_id INTEGER PRIMARY KEY, flags INTEGER, timeStamp INTEGER, '
                   'expression BLOB)')
        db.executemany(f'INSERT INTO expressions VALUES ({", ".join("?" * len(rows[0]))})', rows)
        db.commit()
        db.close()
        return str(path)

    def _run(self, paths):
        context = SimpleNamespace(
            get_files_found=lambda: paths,
            get_relative_path=lambda path: pathlib.Path(path).relative_to(self.root).as_posix())
        return module.google_calculator_history.__wrapped__(context)

    def test_a_coloros_database_is_matched_and_named_on_each_row(self):
        patterns = module.__artifacts_v2__['google_calculator_history']['paths']
        for path, expected in (('/x/data/data/com.coloros.calculator/databases/Expressions.db', True),
                               ('/x/data/data/com.coloros.calculator/databases/Expressions.db-journal', True),
                               ('/x/data/data/com.coloros.calculator/databases/calculator_history.db', False),
                               ('/x/data/data/com.coloros.calculatorx/databases/Expressions.db', False)):
            self.assertEqual(any(fnmatch.fnmatch(path, p) for p in patterns), expected, path)
        path = self._db('com.coloros.calculator', [(1, 2, 1700000000000, _expression('12', b'+', '3'))])
        headers, rows, source = self._run([path])
        self.assertEqual(headers[:4], (('Saved', 'datetime'), 'Android User', 'App', 'Expression'))
        self.assertEqual([row[1:] for row in rows],
                         [('0', 'ColorOS Calculator', '12+3', '', '', '', 1, 'decoded')])
        self.assertEqual(source, path)


if __name__ == '__main__':
    unittest.main()
