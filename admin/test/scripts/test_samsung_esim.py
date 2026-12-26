"""Samsung eSIM stores, on constructed databases and preference files with invented values."""
import datetime
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import samsungEsim as esim  # pylint: disable=wrong-import-position

EUICC = 'data/user_de/0/com.samsung.euicc/'
PHONE_UI = 'data/user_de/0/com.samsung.android.app.telephonyui/databases/'
UTC = datetime.timezone.utc


class SamsungEsimTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        self.paths = []

    def store(self, relative, *statements):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        db = sqlite3.connect(path)
        for statement in statements:
            db.execute(statement)
        db.commit()
        db.close()
        self.paths.append(path)

    def text(self, relative, text):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        self.paths.append(path)

    def rows(self, function):
        context = SimpleNamespace(get_files_found=lambda: [str(path) for path in self.paths],
                                  get_relative_path=lambda path: str(pathlib.Path(path).relative_to(self.root)))
        headers, rows, _source = function.__wrapped__(context)
        for row in rows:
            self.assertEqual(len(row), len(headers))
        return rows

    def test_log_lines_of_both_formats(self):
        self.store(EUICC + 'databases/esimLogger.db',
                   'create table ListEsimLogger (_id integer primary key, Timestamp, LogTime, LogData)',
                   "insert into ListEsimLogger values (1, '2026-01-02 03:04:05', '01-01 22:04:05:678', "
                   "'[EUICC]SIM_STATE_CHANGED[logicalSlotIndex: 1, physicalSlotIndex: 2, port: 0]: NOT_READY')",
                   "insert into ListEsimLogger values (2, 'not a date', '', 'another line')")
        self.store('data/user_de/10/com.samsung.euicc/databases/esimLogger.db',
                   'create table ListEsimLogger (_id integer primary key, Timestamp, LogData)',
                   "insert into ListEsimLogger values (1, '2026-01-02 03:04:05', '[UICC] SIM_STATE_CHANGED[0]: ABSENT')")
        first, other, second_user = self.rows(esim.get_samsung_euicc_log)
        stamp = datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)
        self.assertEqual(first[:5], (stamp, '01-01 22:04:05:678', 'EUICC', '1', 'NOT_READY'))
        self.assertEqual(other, ('', '', '', '', '', 'another line', 'ListEsimLogger', '0'))
        self.assertEqual(second_user[:5], (stamp, None, 'UICC', '0', 'ABSENT'))
        self.assertEqual(second_user[-1], '10')

    def test_preferences(self):
        self.text(EUICC + 'shared_prefs/dumpstate.xml',
                  '<map><string name="slotIndex_0">2026-01-02 03:04:05.678&#9;[UICC] SIM_STATE_CHANGED[0]: LOADED'
                  '</string><string name="freeVm">1</string></map>')
        self.text(EUICC + 'shared_prefs/NVM' + '1' * 32 + '.xml',
                  '<map><string name="FIRMWARE_VERSION">1.2.3</string></map>')
        self.text(EUICC + 'shared_prefs/NVMCOMMON.xml', '<map />')
        self.assertEqual(self.rows(esim.get_samsung_euicc_slot_state),
                         [('2026-01-02 03:04:05.678', '0', 'UICC', 'LOADED', '0')])
        self.assertEqual(self.rows(esim.get_samsung_euicc_eid), [('1' * 32, '1.2.3', '0')])

    def test_damaged_preferences_keep_the_eid(self):
        self.text(EUICC + 'shared_prefs/NVM' + '1' * 32 + '.xml', '<map>')
        self.assertEqual(self.rows(esim.get_samsung_euicc_eid), [('1' * 32, '', '0')])

    def test_a_damaged_binary_file_does_not_stop_the_next(self):
        name = 'com.samsung.euicc/shared_prefs/dumpstate.xml'
        self.text('data/user_de/0/' + name, 'ABX\x00\x10')
        self.text('data/user_de/10/' + name,
                  '<map><string name="slotIndex_0">2026-01-02 03:04:05.678&#9;[UICC] SIM_STATE_CHANGED[0]: LOADED'
                  '</string></map>')
        self.assertEqual(self.rows(esim.get_samsung_euicc_slot_state),
                         [('2026-01-02 03:04:05.678', '0', 'UICC', 'LOADED', '10')])

    def test_profiles_and_transfers(self):
        self.store('efs/sec_efs/sim_profile.db',
                   'create table ESimProfile (ICCID, NAME, PROFNAME, PLMN, PPRID, CLASS, ENABLE, ICON, LAST_UPDATED)',
                   "insert into ESimProfile values ('89A', 'eSIM 1', 'Plan', 'Carrier', '', 2, 1, 1, 1767323045000)",
                   'create table D2dTransferredSimInfo (ICCID, IS_TRANSFER_COMPLETED, NEW_DEVICE_NAME, '
                   'NEW_DEVICE_SERIAL, ODA_SUBSCRIPTION_RESULT_CODE, ODA_SUBSCRIPTION_TYPE, ODA_SUBSCRIPTION_DATA, '
                   'PHONE_NUMBER, CARRIER_NAME, SUBSCRIPTION_EXTRA_DATA_INT, SUBSCRIPTION_EXTRA_DATA_STRING)',
                   "insert into D2dTransferredSimInfo values ('89B', 0, 'Phone', 'S1', null, 0, null, '555', '00101', "
                   "null, null)",
                   "insert into D2dTransferredSimInfo values ('89C', 1, '', null, null, 1, null, null, null, null, "
                   "'89D')")
        self.assertEqual(self.rows(esim.get_samsung_esim_profiles),
                         [(datetime.datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC), '89A', 'eSIM 1', 'Plan', 'Carrier',
                           'Yes', 'EFS')])
        self.assertEqual(self.rows(esim.get_samsung_esim_transfers),
                         [('89B', '555', '00101', 'Transfer to another phone', 'No', 'Phone', 'S1', None, 'EFS'),
                          ('89C', None, None, 'Converted to eSIM', 'Yes', '', None, '89D', 'EFS')])

    def test_storage_copies_that_differ_are_joined(self):
        table = 'create table ListEsimLogger (_id integer primary key, Timestamp, LogTime, LogData)'
        old, shared, new = (f"insert into ListEsimLogger values ({i}, '2026-01-02 03:04:0{i}', '', 'line {i}')"
                            for i in (1, 2, 3))
        mirror = 'data_mirror/data_de/null/0/com.samsung.euicc/'
        self.store(EUICC + 'databases/esimLogger.db', table, shared, new)
        self.store(mirror + 'databases/esimLogger.db', table, old, shared)
        state = '<map><string name="slotIndex_0">2026-01-02 03:04:05.678&#9;[UICC] SIM_STATE_CHANGED[0]: {}</string></map>'
        self.text(EUICC + 'shared_prefs/dumpstate.xml', state.format('LOADED'))
        self.text(mirror + 'shared_prefs/dumpstate.xml', state.format('ABSENT'))
        self.assertEqual(sorted(row[5] for row in self.rows(esim.get_samsung_euicc_log)), ['line 1', 'line 2', 'line 3'])
        self.assertEqual(sorted(row[3] for row in self.rows(esim.get_samsung_euicc_slot_state)), ['ABSENT', 'LOADED'])

    def test_physical_sims(self):
        self.store(PHONE_UI + 'psimInfo.db',
                   'create table PsimInfo (ICCID, SIM_NAME, SIM_ICON, PSIM_EXTRA_DATA_INT, PSIM_EXTRA_DATA_STRING)',
                   "insert into PsimInfo values ('89A', 'SIM 1', 0, null, "
                   "'[updateTime: 2026-01-02 03:04:05.678, cause: New pSIM Inserted]')",
                   "insert into PsimInfo values ('89B', 'SIM 2', 0, null, 'other')")
        self.assertEqual(self.rows(esim.get_samsung_psim_info),
                         [('2026-01-02 03:04:05.678', 'New pSIM Inserted', '89A', 'SIM 1', '0'),
                          ('', 'other', '89B', 'SIM 2', '0')])

    def test_downloads_do_not_report_the_activation_code(self):
        self.store(EUICC + 'databases/downloaded_profile.db',
                   'create table downloaded_profiles (id integer primary key, hash, iccid, activationCode, timestamp, '
                   'smdsAddress)',
                   "insert into downloaded_profiles values (1, 'h', '89A', 'SECRET', '2026-01-02 03:04:05', 'ds')")
        rows = self.rows(esim.get_samsung_esim_downloads)
        self.assertEqual(rows[0][1:], ('89A', 'Yes', 'ds', '0'))
        self.assertNotIn('SECRET', str(rows))

    def test_notifications(self):
        columns = '(_id integer primary key, Eid, SeqNumber, Event, Timestamp, RetryCount'
        self.store(EUICC + 'databases/notification.db',
                   f'create table ListToSend {columns}, NotificationAddress, PendingNotification)',
                   "insert into ListToSend values (1, '11', 7, 'DELETE', '2026-01-02 03:04:05', 2, 'host', 'body')",
                   f'create table ListToRemove {columns})',
                   "insert into ListToRemove values (1, '11', 6, 'INSTALL', '2026-01-02 03:04:05', 0)")
        self.assertEqual([row[1:] for row in self.rows(esim.get_samsung_esim_notifications)],
                         [('DELETE', '11', 7, 'host', 2, 'ListToSend', '0'),
                          ('INSTALL', '11', 6, '', 0, 'ListToRemove', '0')])

    def test_file_that_is_not_sqlite(self):
        self.text(EUICC + 'databases/notification.db', 'not a database' * 100)
        self.assertEqual(self.rows(esim.get_samsung_esim_notifications), [])


if __name__ == '__main__':
    unittest.main()
