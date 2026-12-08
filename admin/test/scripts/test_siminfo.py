"""siminfo adds MCC and MNC as the siminfo table stores them.

The first table copies the siminfo schema of the telephony.db of a public test image (Android 13);
every value is invented. The other cases are a table without mcc_string/mnc_string (blank), the
fallback schema without imsi, a -wal sidecar and a mirror copy (both skipped), and the path pattern
against an mmssms.db decoy in the same folder.
"""
import fnmatch
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import siminfo as module

REAL = ('CREATE TABLE siminfo(_id INTEGER PRIMARY KEY AUTOINCREMENT,icc_id TEXT NOT NULL,sim_id INTEGER '
        'DEFAULT -1,display_name TEXT,carrier_name TEXT,name_source INTEGER DEFAULT 0,color INTEGER DEFAULT '
        '0,number TEXT,display_number_format INTEGER NOT NULL DEFAULT 1,data_roaming INTEGER DEFAULT 0,mcc '
        'INTEGER DEFAULT 0,mnc INTEGER DEFAULT 0,mcc_string TEXT,mnc_string TEXT,ehplmns TEXT,hplmns '
        'TEXT,sim_provisioning_status INTEGER DEFAULT 0,is_embedded INTEGER DEFAULT 0,card_id TEXT NOT '
        'NULL,access_rules BLOB,access_rules_from_carrier_configs BLOB,is_removable INTEGER DEFAULT '
        '0,enable_cmas_extreme_threat_alerts INTEGER DEFAULT 1,enable_cmas_severe_threat_alerts INTEGER '
        'DEFAULT 1,enable_cmas_amber_alerts INTEGER DEFAULT 1,enable_emergency_alerts INTEGER DEFAULT '
        '1,alert_sound_duration INTEGER DEFAULT 4,alert_reminder_interval INTEGER DEFAULT '
        '0,enable_alert_vibrate INTEGER DEFAULT 1,enable_alert_speech INTEGER DEFAULT '
        '1,enable_etws_test_alerts INTEGER DEFAULT 0,enable_channel_50_alerts INTEGER DEFAULT '
        '1,enable_cmas_test_alerts INTEGER DEFAULT 0,show_cmas_opt_out_dialog INTEGER DEFAULT '
        '1,volte_vt_enabled INTEGER DEFAULT -1,vt_ims_enabled INTEGER DEFAULT -1,wfc_ims_enabled INTEGER '
        'DEFAULT -1,wfc_ims_mode INTEGER DEFAULT -1,wfc_ims_roaming_mode INTEGER DEFAULT '
        '-1,wfc_ims_roaming_enabled INTEGER DEFAULT -1,is_opportunistic INTEGER DEFAULT 0,group_uuid '
        'TEXT,is_metered INTEGER DEFAULT 1,iso_country_code TEXT,carrier_id INTEGER DEFAULT -1,profile_class '
        'INTEGER DEFAULT -1,subscription_type INTEGER DEFAULT 0,group_owner TEXT,data_enabled_override_rules '
        'TEXT,imsi TEXT,uicc_applications_enabled INTEGER DEFAULT 1,allowed_network_types BIGINT DEFAULT '
        '-1,ims_rcs_uce_enabled INTEGER DEFAULT 0,cross_sim_calling_enabled INTEGER DEFAULT 0,rcs_config '
        'BLOB,allowed_network_types_for_reasons TEXT,d2d_sharing_status INTEGER DEFAULT 0,voims_opt_in_status'
        ' INTEGER DEFAULT 0,d2d_sharing_contacts TEXT,nr_advanced_calling_enabled INTEGER DEFAULT '
        '-1,phone_number_source_carrier TEXT,phone_number_source_ims TEXT,port_index  INTEGER DEFAULT '
        '-1,usage_setting INTEGER DEFAULT -1)')
REAL_INSERT = ('INSERT INTO siminfo (icc_id, display_name, carrier_name, number, mcc, mnc, mcc_string, '
               'mnc_string, card_id, iso_country_code, carrier_id, imsi) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)')
PRIMARY = ('number TEXT, imsi TEXT, display_name TEXT, carrier_name TEXT, iso_country_code TEXT, '
           'carrier_id INTEGER, icc_id TEXT, mcc INTEGER, mnc INTEGER')
FALLBACK = 'number TEXT, card_id TEXT, display_name TEXT, carrier_name TEXT, icc_id TEXT'


class Siminfo(unittest.TestCase):

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = pathlib.Path(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def path(self, prefix, user, name='telephony.db'):
        path = self.root.joinpath(*prefix.split('/'), 'user_de', user, 'com.android.providers.telephony',
                                  'databases', name)
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def database(self, prefix, user, columns, row):
        path = self.path(prefix, user)
        con = sqlite3.connect(path)
        con.execute(f'CREATE TABLE siminfo (_id INTEGER PRIMARY KEY, {columns})')
        con.execute(f'INSERT INTO siminfo ({", ".join(c.split()[0] for c in columns.split(", "))}) '
                    f'VALUES ({", ".join("?" * len(row))})', row)
        con.commit()
        con.close()
        return str(path)

    def real(self):
        path = self.path('data', '0')
        con = sqlite3.connect(path)
        con.execute(REAL)
        con.executemany(REAL_INSERT, [
            ('8901', 'SIM 1', 'Carrier', '+15550100', 1, 1, '001', '01', '8901', 'us', 1, '001010000000001'),
            ('8902', 'SIM 2', 'Carrier', '', 1, 1, '001', '01', '8902', 'us', 1, ''),
        ])
        con.commit()
        con.close()
        return str(path)

    def run_artifact(self, files):
        context = SimpleNamespace(get_files_found=lambda: files)
        with mock.patch.object(module, 'logdevinfo'):
            return module.get_siminfo.__wrapped__(context)

    def test_the_path_pattern(self):
        pattern = module.__artifacts_v2__['get_siminfo']['paths'][0]
        self.assertTrue(fnmatch.fnmatch(self.path('data', '0').as_posix(), pattern))
        self.assertFalse(fnmatch.fnmatch(self.path('data', '0', 'mmssms.db').as_posix(), pattern))

    def test_mcc_and_mnc_columns(self):
        real = self.real()
        without = self.database('data', '10', PRIMARY,
                                ('+15550102', '001010000000003', 'SIM 3', 'Carrier', 'us', 3, '8903', 1, 1))
        fallback = self.database('data', '12', FALLBACK, ('+15550103', 'card', 'SIM 4', 'Old', '8904'))
        mirror = self.database('mirror/data', '0', PRIMARY,
                               ('+15550104', '001010000000005', 'SIM 5', 'Carrier', 'us', 5, '8905', 1, 1))

        headers, rows, source = self.run_artifact([real, real + '-wal', without, fallback, mirror])

        self.assertEqual(headers[-3:], ('ICC ID', 'MCC', 'MNC'))
        self.assertEqual(len(headers), 13)
        self.assertEqual(rows, [
            ('0', -1, '+15550100', '', '', '001010000000001', 'SIM 1', 'Carrier', 'us', 1, '8901', '001', '01'),
            ('0', -1, '', '', '', '', 'SIM 2', 'Carrier', 'us', 1, '8902', '001', '01'),
            ('10', '', '+15550102', '', '', '001010000000003', 'SIM 3', 'Carrier', 'us', 3, '8903', '', ''),
            ('12', '', '+15550103', '', '', '', 'SIM 4', 'Old', '', '', '8904', '', ''),
        ])
        self.assertEqual(source.split('\n'), [pathlib.Path(p).as_posix() for p in (real, without, fallback)])

    def test_number_sources_and_slot(self):
        path = self.path('data', '0')
        con = sqlite3.connect(path)
        con.execute(REAL)
        con.execute('INSERT INTO siminfo (icc_id, sim_id, display_name, carrier_name, number, card_id, '
                    'iso_country_code, carrier_id, imsi, phone_number_source_carrier, '
                    'phone_number_source_ims) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                    ('8901', 0, 'SIM 1', 'Carrier', '', '8901', 'us', 1, '001010000000001',
                     '+15550110', '+15550111'))
        # carrier_name equal to iso_country_code once blanked IMSI, ISO Code and Carrier ID on any row.
        con.execute('INSERT INTO siminfo (icc_id, sim_id, display_name, carrier_name, card_id, '
                    'iso_country_code, carrier_id, imsi) VALUES (?,?,?,?,?,?,?,?)',
                    ('8902', -1, 'SIM 2', '', '8902', '', 2, '001010000000002'))
        con.commit()
        con.close()

        headers, rows, _ = self.run_artifact([str(path)])

        self.assertEqual(headers[1:5], ('SIM Slot (sim_id)', ('Number', 'phonenumber'),
                                        ('Number From Carrier', 'phonenumber'),
                                        ('Number From IMS', 'phonenumber')))
        self.assertEqual(rows[0][:6], ('0', 0, '', '+15550110', '+15550111', '001010000000001'))
        self.assertEqual(rows[1][:6], ('0', -1, None, '', '', '001010000000002'))
        self.assertEqual(rows[1][8:10], ('', 2))


if __name__ == '__main__':
    unittest.main()
