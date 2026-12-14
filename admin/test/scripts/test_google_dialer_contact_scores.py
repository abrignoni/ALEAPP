import csv
import json
import os
import site
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from bs4 import BeautifulSoup


class TestGoogleDialerContactScores(unittest.TestCase):
    def test_score_precision_in_exports(self):
        repo = Path(__file__).resolve().parents[3]
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            evidence = root / 'input'
            path = evidence / 'data/data/com.google.android.dialer/databases/suggest_contact_database'
            path.parent.mkdir(parents=True)
            number = '+12025550137'
            with closing(sqlite3.connect(path)) as db:
                db.execute('CREATE TABLE ContactScore(normalizedNumber TEXT PRIMARY KEY, score REAL NOT NULL)')
                db.execute('INSERT INTO ContactScore VALUES (?, ?)', (number, 1.0000000000000002))
                db.commit()
                (stored_score,) = db.execute('SELECT score FROM ContactScore').fetchone()

            profile = root / 'scores.alprofile'
            profile.write_text(json.dumps({'leapp': 'aleapp', 'format_version': 1,
                                           'plugins': ['googleDialerContactScores']}), encoding='utf-8')
            # The home and settings folders are private so the run cannot touch the examiner's
            # history; the user site folder is pinned first, since it is found from them.
            home = root / 'home'
            home.mkdir()
            environment = dict(os.environ, HOME=str(home), USERPROFILE=str(home),
                               APPDATA=str(home), XDG_CONFIG_HOME=str(home),
                               PYTHONUSERBASE=site.getuserbase())
            run = subprocess.run(
                [sys.executable, str(repo / 'aleapp.py'), '-t', 'fs', '-i', str(evidence),
                 '-m', str(profile), '-o', str(root), '--custom_output_folder', 'report'],
                cwd=repo, env=environment, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, check=False)
            self.assertEqual(run.returncode, 0, run.stdout)
            report = root / 'report'
            with closing(sqlite3.connect(report / '_lava_artifacts.db')) as db:
                self.assertEqual(db.execute(
                    'SELECT normalized_number, score, typeof(score) FROM googledialercontactscores'
                ).fetchall(), [(number, stored_score, 'real')])

            expected = [(number, repr(stored_score))]
            with (report / '_TSV Exports/Google Dialer Contact Scores.tsv').open(
                    encoding='utf-8-sig', newline='') as stream:
                self.assertEqual([(r['Normalized Number'], r['Score'])
                                  for r in csv.DictReader(stream, delimiter='\t')], expected)
            html = (report / '_HTML/Google_Dialer_Contact_Scores.html').read_text(encoding='utf-8')
            table = BeautifulSoup(html, 'html.parser').select_one('table:has(tbody)')
            headers = [cell.get_text(strip=True) for cell in table.select('thead th')]
            html_rows = [dict(zip(headers, (cell.get_text(strip=True) for cell in row.select('td'))))
                         for row in table.select('tbody tr')]
            self.assertEqual([(row['Normalized Number'], row['Score']) for row in html_rows], expected)
