"""Stored call types survive independently of the existing CASE labels, and Type holds the label alone."""
import ast
import datetime
import pathlib
import sqlite3
import shutil
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts.calllog import get_calllog, __artifacts_v2__  # pylint: disable=wrong-import-position


def without_user(result):
    """The artifact's headers and rows with the Android User column taken out, and that column."""
    headers, rows, source = result
    index = headers.index('Android User')
    drop = lambda seq: tuple(seq[:index]) + tuple(seq[index + 1:])
    return drop(headers), [drop(row) for row in rows], source, [row[index] for row in rows]

TYPES = [1,2,3,4,5,6,7,0,8,None,-1,'1','unknown',1.5,1.0,0.0,'<b>unknown</b>']


def query_text():
    """The module's calls query, as run against a table without the phone account columns."""
    tree = ast.parse(pathlib.Path(sys.modules[get_calllog.__module__].__file__).read_text(encoding='utf-8'))
    for n in ast.walk(tree):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr=='execute'
                and isinstance(n.args[0], ast.JoinedStr)):
            text = ''.join(part.value if isinstance(part, ast.Constant) else 'NULL' for part in n.args[0].values)
            if 'FROM calls' in text:
                return text
    raise AssertionError('calls query not found')


def make_database(root):
    path = pathlib.Path(root) / 'data/data/com.android.providers.contacts/databases/calllog.db'
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE calls(date,phone_account_address,number,type,duration,'
                'geocoded_location,countryiso,_data,mime_type,transcription,deleted)')
    rows = [(1700000000123, None, '+15551234567', value, 12, None, 'US', None, None, None, 0)
            for value in TYPES]
    rows.extend([rows[0], (None, 'account', 'partner', None, 0, 'place', None, 'data', 'mime', 'text', 1),
                 (0, '', '', 0, 0, '', '', '', '', '', 0)])
    con.executemany('INSERT INTO calls VALUES(?,?,?,?,?,?,?,?,?,?,?)', rows)
    con.commit()
    assert con.execute('PRAGMA quick_check').fetchone()[0]=='ok'
    con.close()
    return path, rows


class CalllogRawTypeTest(unittest.TestCase):
    def test_native_types_case_mapping_duplicates_and_old_cells(self):
        with tempfile.TemporaryDirectory() as root:
            path, inputs = make_database(root)
            context = SimpleNamespace(get_files_found=lambda:[str(path)],
                                      get_relative_path=lambda p:str(pathlib.Path(p).relative_to(root)))
            headers, rows, source, _users = without_user(get_calllog.__wrapped__(context))
            con = sqlite3.connect(path)
            selected = con.execute(query_text()).fetchall()
            con.close()
            self.assertEqual(len(rows),len(inputs))
            self.assertEqual(source,str(path))
            self.assertEqual(headers[0],('Call Date','datetime'))
            self.assertEqual(headers[5:7],('Raw Call Type (as stored)','Type'))
            self.assertNotIn('Source File',headers)
            self.assertNotIn('html_columns',__artifacts_v2__['get_calllog'])
            for actual, sqlrow, original in zip(rows,selected,inputs):
                self.assertEqual((type(actual[5]),actual[5]),(type(original[3]),original[3]))
                date = datetime.datetime.fromtimestamp(int(sqlrow[0])/1000,datetime.timezone.utc) if sqlrow[0] else ''
                old = (date,sqlrow[1],sqlrow[2],sqlrow[3],
                       str(sqlrow[4]),sqlrow[5],sqlrow[6],sqlrow[7],sqlrow[8],sqlrow[9],str(sqlrow[10]))
                self.assertEqual(actual[:2]+actual[4:5]+actual[6:7]+actual[9:],old)
                self.assertEqual(actual[7:9],(None,''))  # No features column in this table.
                self.assertEqual(actual[2:4],('',''))
            self.assertEqual(rows[0],rows[len(TYPES)])
            self.assertEqual(rows[11][6],'Unknown')  # Text '1' stays subject to existing SQL comparison.
            self.assertEqual(rows[14][6],'Incoming')  # Real 1.0.
            self.assertEqual([row[6] for row in rows[:7]],
                             ['Incoming','Outgoing','Missed','Voicemail','Rejected','Blocked','Answered Externally'])
            self.assertEqual(rows[16][5],'<b>unknown</b>')

    def test_existing_alias_selection_and_independent_source_rows(self):
        with tempfile.TemporaryDirectory() as root:
            main, inputs = make_database(root)
            paths = [main]
            for user in [0,10]:
                target = pathlib.Path(root) / ('data/user/' + str(user)) / 'com.android.providers.contacts/databases/calllog.db'
                target.parent.mkdir(parents=True)
                shutil.copy2(main,target)
                paths.append(target)
            context = SimpleNamespace(get_files_found=lambda:list(map(str,paths)),
                                      get_relative_path=lambda p:str(pathlib.Path(p).relative_to(root)))
            headers, rows, sources, users = without_user(get_calllog.__wrapped__(context))
            self.assertEqual(len(rows),len(inputs)*2)
            self.assertEqual(rows[:len(inputs)],rows[len(inputs):])
            self.assertEqual(set(users[:len(inputs)]) | set(users[len(inputs):]),{'0','10'})
            self.assertEqual(sources.splitlines(),list(map(str,[main,paths[-1]])))
            self.assertNotIn('Source File',headers)
