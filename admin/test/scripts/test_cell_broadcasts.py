"""Cell broadcast alerts: rows from made-up cellbroadcasts.db and cell_broadcasts_v13.db.

The tables use the CREATE TABLE text Android writes. Every value is invented.
"""
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from scripts.artifacts import cellBroadcasts as mod

SVC = ('CREATE TABLE cell_broadcasts (_id INTEGER PRIMARY KEY AUTOINCREMENT,sub_id '
       'INTEGER,slot_index INTEGER DEFAULT 0,geo_scope INTEGER,plmn TEXT,lac INTEGER,cid '
       'INTEGER,serial_number INTEGER,service_category INTEGER,language TEXT,dcs INTEGER DEFAULT'
       ' 0,body TEXT,format INTEGER,priority INTEGER,etws_warning_type INTEGER,etws_is_primary '
       'BOOLEAN DEFAULT 0,cmas_message_class INTEGER,cmas_category INTEGER,cmas_response_type '
       'INTEGER,cmas_severity INTEGER,cmas_urgency INTEGER,cmas_certainty INTEGER,received_time '
       'BIGINT,location_check_time BIGINT DEFAULT -1,message_broadcasted BOOLEAN DEFAULT '
       '0,message_displayed BOOLEAN DEFAULT 0,geometries TEXT,maximum_wait_time INTEGER)')
RCV = ('CREATE TABLE broadcasts (_id INTEGER PRIMARY KEY AUTOINCREMENT,slot_index INTEGER '
       'DEFAULT 0,geo_scope INTEGER,plmn TEXT,lac INTEGER,cid INTEGER,serial_number '
       'INTEGER,service_category INTEGER,language TEXT,body TEXT,date INTEGER,read '
       'INTEGER,format INTEGER,priority INTEGER,etws_warning_type INTEGER,cmas_message_class '
       'INTEGER,cmas_category INTEGER,cmas_response_type INTEGER,cmas_severity '
       'INTEGER,cmas_urgency INTEGER,cmas_certainty INTEGER,isSmsSyncPending BOOLEAN)')
SVC_COLS = ('received_time, body, service_category, language, plmn, lac, cid, geo_scope, priority, '
            'cmas_message_class, cmas_severity, cmas_urgency, cmas_certainty, message_broadcasted, '
            'message_displayed, location_check_time, geometries, slot_index, sub_id, serial_number')


class CellBroadcastTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def db(self, rel, schema, insert=None, rows=()):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        con = sqlite3.connect(path)
        con.execute(schema)
        if rows:
            con.executemany(insert, rows)
        con.commit()
        con.close()
        return str(path)

    def service(self, rows, rel='data/user_de/0/com.google.android.cellbroadcastservice/databases/cellbroadcasts.db'):
        return self.db(rel, SVC, f'INSERT INTO cell_broadcasts ({SVC_COLS}) VALUES ({", ".join("?" * 20)})', rows)

    @staticmethod
    def run_artifact(func, files):
        context = SimpleNamespace(get_files_found=lambda: files, get_relative_path=str)
        return func.__wrapped__(context)

    def test_alert_rows_decoded_in_time_order(self):
        files = [self.service([
            (1700000200000, 'second', 4380, 'en', '00101', -1, -1, 1, 3, 4, -1, -1, -1, 1, 0, -1, None, 0, 1, 7),
            (1700000100000, 'first', 4379, 'en', '00101', 1234, 56789, 1, 3, 3, -1, -1, -1, 1, 1,
             1700000100500, '1|circle|1.0,2.0|3.0', 1, 2, 5)])]
        headers, rows, source = self.run_artifact(mod.cellBroadcastAlerts, files)
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(headers), len(rows[0]))
        first, second = rows
        self.assertEqual(first[0].timestamp(), 1700000100)
        self.assertEqual(first[1:8], ('first', 'Child abduction emergency (AMBER alert)', 4379, 'en',
                                      '00101', 1234, 56789))
        self.assertEqual(first[8:16], ('PLMN wide', 'Emergency', 'Child abduction emergency',
                                       'Unknown', 'Unknown', 'Unknown', 'Yes', 'Yes'))
        self.assertEqual(first[16].timestamp(), 1700000100, "shown to the second")
        self.assertEqual(first[17:], ('1|circle|1.0,2.0|3.0', 1, 2, 5))
        self.assertEqual((second[2], second[6], second[7], second[15], second[16]),
                         ('Required monthly test', '', '', 'No', ''), 'LAC/CID -1 and no check time are blank')
        self.assertEqual(source, files[0])

    def test_unknown_values_are_named_with_the_stored_number(self):
        files = [self.service([(1700000000000, 'x', 9999, 'en', '00101', 1, 2, 7, 9, 8, 5, 5, 5, 0, 0, -1, '', 0, 1, 1)])]
        _, rows, _ = self.run_artifact(mod.cellBroadcastAlerts, files)
        self.assertEqual(rows[0][2:4], ('Unknown (9999)', 9999))
        self.assertEqual(rows[0][8:14], ('Unknown (7)', 'Unknown (9)', 'Unknown (8)', 'Unknown (5)',
                                         'Unknown (5)', 'Unknown (5)'))

    def test_identical_rollback_snapshot_is_reported_once(self):
        row = (1700000000000, 'x', 4379, 'en', '00101', 1, 2, 1, 3, 3, -1, -1, -1, 1, 1, -1, '', 0, 1, 1)
        live = self.service([row])
        snap = self.service([row], 'data/misc_de/0/rollback/123/com.google.android.cellbroadcastservice/databases/cellbroadcasts.db')
        _, rows, _ = self.run_artifact(mod.cellBroadcastAlerts, [live, snap])
        self.assertEqual(len(rows), 1)

    def test_history_read_flag_and_user(self):
        insert = ('INSERT INTO broadcasts (date, body, service_category, read, plmn, serial_number) '
                  'VALUES (?, ?, ?, ?, ?, ?)')
        rows = [(1700000000000, 'a', 4379, 1, '00101', 3), (1700000001000, 'b', 4396, None, '00101', 4)]
        u0 = self.db('data/user_de/0/com.google.android.cellbroadcastreceiver/databases/cell_broadcasts_v13.db', RCV, insert, rows)
        u10 = self.db('data/user_de/10/com.google.android.cellbroadcastreceiver/databases/cell_broadcasts_v13.db', RCV, insert, rows[:1])
        headers, out, _ = self.run_artifact(mod.cellBroadcastAlertHistory, [u0, u10])
        self.assertEqual(len(headers), len(out[0]))
        self.assertEqual(sorted((r[1], r[3], r[4]) for r in out),
                         [('a', 'Yes', '0'), ('a', 'Yes', '10'), ('b', '', '0')])

    def test_missing_table_gives_no_rows(self):
        path = self.db('data/user_de/0/com.google.android.cellbroadcastservice/databases/cellbroadcasts.db',
                       'CREATE TABLE other (x)')
        _, rows, source = self.run_artifact(mod.cellBroadcastAlerts, [path])
        self.assertEqual((rows, source), ([], ''))


if __name__ == '__main__':
    unittest.main()
