"""Samsung telephony_info and the bandwidth statistics areas, on constructed stores with invented values."""
import datetime
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import networkTrackingAreas as areas  # pylint: disable=wrong-import-position
from scripts.artifacts import samsungTelephonyInfo as telephony  # pylint: disable=wrong-import-position

PHONE = 'data/user_de/0/com.android.phone/'
STATUS = 'Operator Numeric: 00101, AutoTimezone: ON, AutoTime: OFF'


class MobileNetworkHistoryTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        self.paths = []

    def path(self, relative):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        self.paths.append(path)
        return path

    def database(self, relative, *rows):
        db = sqlite3.connect(self.path(relative))
        db.execute('create table telephony_info (_id integer primary key, date, key, value1, value2, value3, value4, '
                   'value5)')
        db.executemany('insert into telephony_info (date, key, value1, value2) values (?, ?, ?, ?)', rows)
        db.commit()
        db.close()

    def preferences(self, relative, entries):
        text = ''.join(f'<int name="{name}" value="{value}" />' for name, value in entries.items())
        self.path(relative).write_text(f'<map><string name="other">x</string>{text}</map>', encoding='utf-8')

    def rows(self, function):
        context = SimpleNamespace(get_files_found=lambda: [str(path) for path in self.paths],
                                  get_relative_path=lambda path: str(pathlib.Path(path).relative_to(self.root)))
        headers, rows, _source = function.__wrapped__(context)
        for row in rows:
            self.assertEqual(len(row), len(headers))
        return rows

    def test_events_keep_repeats_slots_and_users(self):
        state = ('2026-01-02 03:04:05', 'airplane_mode_status', 'Airplane Mode: ON', None)
        self.database(PHONE + 'databases/telephony_database_slot0.db', state, state,
                      ('2026-01-02 03:04:04', 'new_key', 'one', 'two'),
                      ('2026-01-02 03:04:04', 'allow_nettype_list', 'setting', None),
                      ('2026-01-02 03:04:04', 'nitz_status', 'NITZ: ', STATUS))
        self.database('data/user_de/10/com.android.phone/databases/telephony_database_slot1.db',
                      ('2026-01-02 03:04:06', 'shutdown', 'requestShutdown', None))
        self.assertEqual(self.rows(telephony.get_samsung_radio_events), [
            ('2026-01-02 03:04:05', 'airplane_mode_status', 'Airplane Mode: ON', 1, '0', '0'),
            ('2026-01-02 03:04:05', 'airplane_mode_status', 'Airplane Mode: ON', 2, '0', '0'),
            ('2026-01-02 03:04:04', 'new_key', 'one; two', 3, '0', '0'),
            ('2026-01-02 03:04:06', 'shutdown', 'requestShutdown', 1, '1', '10')])

    def test_network_time_forms(self):
        local = '2026-01-01 22:06:05'
        self.database(
            PHONE + 'databases/telephony_database_slot0.db',
            (local, 'nitz_status', 'NITZ: 26/01/02,03:04:05-20,01,90061000 start=90061005 delay=5', STATUS),
            (local, 'nitz_status', 'NITZ: NitzData{mOriginalString=26/01/02,03:04:05+22,00, mZoneOffset=1}',
             'Operator Numeric: null, AutoTimezone: ON, AutoTime: ON'),
            (local, 'nitz_status', 'NITZ: 26/13/02,03:04:05+00,00,5 start=6 delay=1', None),
            (local, 'nitz_status', 'NITZ: null', None))
        utc = datetime.timezone.utc
        stamp = datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=utc)
        started = datetime.datetime(2026, 1, 1, 2, 3, 4, tzinfo=utc)
        self.assertEqual([row[:8] for row in self.rows(telephony.get_samsung_nitz)], [
            (stamp, started, local, '-05:00', 1, '00101', 'ON', 'OFF'),
            (stamp, '', local, '+05:30', 0, '', 'ON', 'ON'),
            ('', '', local, '+00:00', 0, '', '', ''),
            ('', '', local, '', '', '', '', '')])

    def test_areas(self):
        def key(network, network_type, area, link, level):
            return f'Plmn{network}Rat{network_type}Tac{area}Link{link}Level{level}Count'
        entries = {key('00101', 'LTE', 7, 1, 2): 3, key('00101', 'LTE', 7, 1, 3): 4, key('00101', 'LTE', 7, 0, 3): 1,
                   key('00101', 'LTE', -1, 1, 2): 3, key('00101', 'LTE', 2147483647, 1, 3): 4,
                   key('00102', 'HSPA+', -1, 1, 1): 5, key('00102', 'HSPA+', 2147483647, 1, 1): 6,
                   'Plmn00101RatLTETac7Link1Level2Data': 900, 'last_boot_count': 2}
        name = 'shared_prefs/com.android.phone_preferences.xml'
        self.preferences(PHONE + name, entries)
        self.preferences('data_mirror/data_de/null/0/com.android.phone/' + name, entries)
        self.preferences('data/user_de/10/com.android.phone/' + name, {key('00101', 'NR_NSA', 8, 1, 0): 1})
        self.assertEqual(self.rows(areas.get_network_tracking_areas), [
            ('00101', 'LTE', '7', 7, 1, '0'), ('00102', 'HSPA+', '', 11, 0, '0'),
            ('00101', 'NR_NSA', '8', 1, 0, '10')])

    def test_damaged_preferences_are_skipped(self):
        self.path(PHONE + 'shared_prefs/com.android.phone_preferences.xml').write_text('<map>', encoding='utf-8')
        self.assertEqual(self.rows(areas.get_network_tracking_areas), [])

    def test_a_damaged_binary_file_does_not_stop_the_next(self):
        name = 'shared_prefs/com.android.phone_preferences.xml'
        self.path(PHONE + name).write_bytes(b'ABX\x00\x10')
        self.preferences('data/user_de/10/com.android.phone/' + name, {'Plmn00101RatLTETac8Link1Level0Count': 1})
        self.assertEqual(self.rows(areas.get_network_tracking_areas), [('00101', 'LTE', '8', 1, 0, '10')])


if __name__ == '__main__':
    unittest.main()
