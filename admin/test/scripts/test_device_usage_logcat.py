"""deviceUsageLogcat: tag-anchored rules, year and zone, screen sessions, zips, epoch lines and bug reports left out.

Every log here is built in the layout logcat prints (threadtime with uid, epoch, and logs inside zips as the vendor
log folders keep them), and every value is an invented example. File times are given to the seeker's file_infos,
as an extraction records them.
"""
import io
import pathlib
import shutil
import struct
import tempfile
import unittest
import zipfile
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import deviceUsageLogcat as module

U = '  1000  1234  1250 I '


def properties(zone):
    def field(number, value):
        return bytes([number << 3 | 2, len(value)]) + value
    return field(1, field(1, b'persist.sys.timezone') + field(2, zone.encode()))


def log(*lines):
    return '\n'.join(lines) + '\n'


def archive(*members):
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w') as z:
        for name, stamp, body in members:
            z.writestr(zipfile.ZipInfo(name, stamp), body)
    return data.getvalue()


class DeviceUsageLogcatTests(unittest.TestCase):

    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())
        self.files = []
        self.infos = {}

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def put(self, relative, data, mtime=None):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data if isinstance(data, bytes) else data.encode())
        if mtime:
            stamp = datetime.fromisoformat(mtime).replace(tzinfo=timezone.utc).timestamp()
            self.infos[str(path)] = SimpleNamespace(times=SimpleNamespace(modified=stamp, modified_no_zone=None))
        self.files.append(str(path))
        return str(path)

    def zone(self, name='Europe/Rome'):
        return self.put('data/property/persistent_properties', properties(name))

    def run_both(self, files=None):
        seeker = SimpleNamespace(file_infos=self.infos)
        context = SimpleNamespace(get_files_found=lambda: self.files if files is None else files,
                                  get_relative_path=lambda path: path,
                                  get_seeker=lambda: seeker)
        return (module.deviceUsageLogcatEvents.__wrapped__(context)[1],
                module.deviceUsageLogcatSessions.__wrapped__(context)[1])

    def test_rules_classify_only_matching_lines(self):
        classify = module._classify  # pylint: disable=protected-access
        self.assertEqual(classify('screen_toggled', '1', 'events')[0].rule_id, 'screen_toggled_on')
        cases = [('screen_toggled', '2', ''), ('Foo', 'screen_toggled: 1', ''), ('screen_toggled', '1', 'main'),
                 ('wm_set_resumed_activity', '[-1,NULL,setResumedActivity]', 'events'),
                 ('ActivityTaskManager', 'START u0 {act=android.intent.action.MAIN} from uid 1000', '')]
        for tag, message, buffer in cases:
            self.assertIsNone(classify(tag, message, buffer), (tag, message))
        rule, package = classify('ActivityTaskManager',
                                 'START u0 {act=android.intent.action.MAIN cmp=com.example.chat/.Main} from uid 1', '')
        self.assertEqual((rule.rule_id, package), ('atm_start_intent', 'com.example.chat'))
        self.assertTrue(all('/+/' in r.source or '/blob/' in r.source for r in module.RULES))

    def test_year_from_the_recorded_file_time_across_a_new_year(self):
        self.zone('UTC')
        self.put('data/misc/logd/logcat', log('12-31 23:59:00.000' + U + 'screen_toggled: 1',
                                              '01-01 00:01:00.000' + U + 'screen_toggled: 0',
                                              '01-01 00:01:01.000' + U + 'other: x'), mtime='2027-01-01 00:05:00')
        rows, sessions = self.run_both()
        self.assertEqual([r[0] for r in rows], [datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc),
                                                datetime(2027, 1, 1, 0, 1, tzinfo=timezone.utc)])
        self.assertEqual({r[2] for r in rows}, {module.FILE_TIME_SOURCE})
        self.assertEqual(sessions[0][4], 120.0)

    def test_no_file_time_and_no_zone_leave_the_utc_time_empty(self):
        self.put('data/misc/logd/logcat', log('07-22 10:00:00.000' + U + 'screen_toggled: 1',
                                              '07-22 10:00:01.000' + U + 'x: y', '07-22 10:00:02.000' + U + 'x: y',
                                              '07-22 10:05:00.000' + U + 'screen_toggled: 0'))
        with mock.patch.object(module, 'logfunc') as logged:
            rows, sessions = self.run_both()
        self.assertEqual({(r[0], r[2], r[3]) for r in rows}, {('', '', '')})
        self.assertEqual((sessions[0][0], sessions[0][4]), ('', ''))
        self.assertTrue(any('(no year)' in str(call) for call in logged.call_args_list))

    def test_sessions_pair_on_and_off_and_keep_the_open_one(self):
        self.zone()
        self.put('data/misc/logd/logcat', log(
            '--------- beginning of events',
            '2026-07-22 10:00:00.000' + U + 'screen_toggled: 1',
            '2026-07-22 10:00:01.000' + U + 'wm_resume_activity: [0,1,2,com.example.launcher/.Home]',
            '2026-07-22 10:00:02.000' + U + 'wm_set_keyguard_shown: [0,0,0,0,setKeyguardShown]',
            '2026-07-22 10:00:03.000' + U + 'wm_set_resumed_activity: [0,com.example.chat/.Main,x]',
            '2026-07-22 10:00:04.000' + U + 'wm_resume_activity: [0,1,2,com.example.chat/.Main]',
            '2026-07-22 10:00:05.000' + U + 'wm_resume_activity: [0,1,2,com.example.maps/.Map]',
            '2026-07-22 10:01:00.000' + U + 'screen_toggled: 0',
            '2026-07-22 10:01:01.000' + U + 'power_sleep_requested: 0',
            '2026-07-22 11:00:00.000' + U + 'power_screen_state: [1,0,0,0,152]',
            '2026-07-22 11:00:01.000' + U + 'screen_toggled: 1'))
        rows, sessions = self.run_both()
        self.assertEqual(len(rows), 10)
        first, second = sessions
        self.assertEqual(first[0], datetime(2026, 7, 22, 8, 0, 2, tzinfo=timezone.utc))
        self.assertEqual((first[4], first[5], first[7]), (58.0, 'keyguard_hidden', 'screen_toggled_off'))
        self.assertEqual(first[9], 'com.example.chat, com.example.maps')  # the launcher resumed before the start
        self.assertEqual((second[1], second[5], second[7], second[9]),
                         ('', 'power_screen_state_on', module.OPEN_AT_END, ''))

    def test_an_epoch_start_and_a_local_end_without_zone_give_no_duration(self):
        self.put('data/misc/logd/logcat', log(
            '--------- beginning of events',
            '  1784714400.250  1000  1234  1250 I screen_toggled: 1',
            '2026-07-22 10:01:00.000' + U + 'screen_toggled: 0',
            '2026-07-22 10:01:01.000' + U + 'x: y'))
        _rows, sessions = self.run_both()
        self.assertEqual(sessions[0][1], '')  # no UTC end time without a zone
        self.assertEqual(sessions[0][4], '')

    def test_charger_rows_only_where_the_state_changes(self):
        self.put('data/log/android_logs/events', log(
            '2026-07-22 10:00:00.000' + U + 'battery_status: [2,2,1,2,Li-ion]',
            '2026-07-22 10:10:00.000' + U + 'battery_status: [5,2,1,2,Li-ion]',
            '2026-07-22 10:20:00.000' + U + 'battery_status: [3,2,1,0,Li-ion]',
            '2026-07-22 10:30:00.000' + U + 'battery_status: [3,3,1,0,Li-ion]'))
        rows, _ = self.run_both()
        self.assertEqual([r[4] for r in rows], ['First charger state observed: connected', 'Charger disconnected'])

    def test_text_that_is_not_logcat_is_skipped_and_a_bad_zip_is_logged(self):
        self.zone()
        self.put('data/log/LogService/0/eventinfo.log', log('{"Eventid": 1, "screen_toggled": 1}') * 10)
        self.put('data/log/notes.txt', log('12-31 23:59:00.000' + U + 'screen_toggled: 1', 'not a log line',
                                           'nor this'))
        self.put('data/log/archive.zip',
                 b'PK\x03\x04' + log('2026-07-22 10:00:00.000' + U + 'screen_toggled: 1').encode() * 5)
        with mock.patch.object(module, 'logfunc') as logged:
            rows, sessions = self.run_both()
        self.assertEqual((rows, sessions), ([], []))
        self.assertTrue(any('not a readable zip' in str(call) for call in logged.call_args_list))

    def test_bug_reports_in_the_log_folders_are_left_to_the_bug_report_modules(self):
        lines = log('2026-07-22 10:00:00.000' + U + 'screen_toggled: 1', '2026-07-22 10:00:01.000' + U + 'x: y',
                    '2026-07-22 10:00:02.000' + U + 'x: y')
        self.put('data/log/dumpstate_2026-07-22.zip', archive(('logcat.txt', (2026, 7, 22, 11, 0, 0), lines)))
        self.put('data/log/bugreport-device-2026-07-22.txt', lines)
        rows, sessions = self.run_both()
        self.assertEqual((rows, sessions), ([], []))

    def test_bug_report_exclusions_use_the_evidence_path_only(self):
        prefix = self.root / 'bugreport-review'
        text = log('2026-07-22 10:00:00.000' + U + 'screen_toggled: 1',
                   '2026-07-22 10:00:01.000' + U + 'screen_toggled: 0',
                   '2026-07-22 10:00:02.000' + U + 'other: x')
        self.put('bugreport-review/data/log/events', text)
        self.put('bugreport-review/data/log/bugreport-real.txt', text)
        seeker = SimpleNamespace(file_infos=self.infos)
        context = SimpleNamespace(get_files_found=lambda: self.files, get_seeker=lambda: seeker,
                                  get_relative_path=lambda path: pathlib.Path(path).relative_to(prefix).as_posix())
        with mock.patch.object(module, 'logfunc'):
            events = module.deviceUsageLogcatEvents.__wrapped__(context)[1]
            sessions = module.deviceUsageLogcatSessions.__wrapped__(context)[1]
        self.assertEqual([event[-1] for event in events], ['data/log/events'] * 2)
        self.assertEqual([session[-1] for session in sessions], ['data/log/events'])

    def test_the_same_file_listed_twice_gives_its_rows_once(self):
        path = self.put('data/misc/logd/logcat', log('2026-07-22 10:00:00.000' + U + 'screen_toggled: 1',
                                                     '2026-07-22 10:00:01.000' + U + 'x: y',
                                                     '2026-07-22 10:00:02.000' + U + 'x: y'))
        rows, _ = self.run_both([path, path, path.replace('\\', '/')])
        self.assertEqual(len(rows), 1)

    def test_epoch_lines_are_classified(self):
        self.put('data/misc/logd/logcat.1', log('--------- beginning of system',
                                                '  1784714400.250  1000  1234  1250 I PowerManagerService: Waking up from '
                                                'Asleep (uid=1000, reason=WAKE_REASON_POWER_BUTTON, '
                                                'details=android.policy:POWER)...',
                                                '  1784714401.000  1234  1250 I other: x',
                                                '  1784714402.000  1234  1250 I other: y'))
        rows, _ = self.run_both()
        self.assertEqual(rows[0][:4], (datetime(2026, 7, 22, 10, 0, 0, 250000, tzinfo=timezone.utc),
                                       '1784714400.250', 'epoch as printed', ''))
        self.assertEqual((rows[0][6], rows[0][9]), ('pms_waking_up', 'system'))

    def test_a_switch_to_line_changes_the_buffer(self):
        self.put('data/misc/logd/logcat.1', log('--------- beginning of events',
                                                '--------- switch to system',
                                                '  1784714400.250  1000  1234  1250 I PowerManagerService: Waking up from '
                                                'Asleep (uid=1000, reason=WAKE_REASON_POWER_BUTTON, '
                                                'details=android.policy:POWER)...',
                                                '  1784714401.000  1234  1250 I other: x',
                                                '  1784714402.000  1234  1250 I other: y'))
        rows, _ = self.run_both()
        self.assertEqual((rows[0][6], rows[0][9]), ('pms_waking_up', 'system'))

    def test_logcat_inside_a_zip_is_read_with_the_member_time(self):
        inner = archive(('events.log', (2026, 7, 23, 0, 0, 0),
                         log('07-22 10:00:00.000' + U + 'screen_toggled: 1', '07-22 10:00:01.000' + U + 'x: y',
                             '07-22 10:00:02.000' + U + 'x: y')))
        self.zone('UTC')
        zip_path = self.put('data/log/archive.zip', archive(
            ('logcat/main.log', (2027, 1, 1, 0, 5, 0), log('12-31 23:59:00.000' + U + 'screen_toggled: 1',
                                                           '01-01 00:01:00.000' + U + 'screen_toggled: 0',
                                                           '01-01 00:01:01.000' + U + 'other: x')),
            ('notes.txt', (2027, 1, 1, 0, 5, 0), log('12-31 23:59:00.000' + U + 'screen_toggled: 1',
                                                     'not a log line')),
            ('inner.zip', (2026, 7, 23, 0, 0, 0), inner)), mtime='2030-05-05 00:00:00')
        rows, _ = self.run_both()
        self.assertEqual([(r[0], r[2], r[11]) for r in rows], [
            (datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc), 'zip member modification time',
             zip_path + '!/logcat/main.log'),
            (datetime(2027, 1, 1, 0, 1, tzinfo=timezone.utc), 'zip member modification time',
             zip_path + '!/logcat/main.log'),
            (datetime(2026, 7, 22, 10, 0, tzinfo=timezone.utc), 'zip member modification time',
             zip_path + '!/inner.zip!/events.log')])


    def test_dos_time_is_a_local_reference_and_does_not_use_the_legacy_utc_field(self):
        self.zone('UTC')
        path = self.put('data/log/yearless', log('12-31 23:59:00.000' + U + 'screen_toggled: 1',
                                                '01-01 00:01:00.000' + U + 'screen_toggled: 0',
                                                '01-01 00:01:01.000' + U + 'other: x'))
        times = SimpleNamespace(modified=None, modified_no_zone='2026-12-31 23:59:59')
        self.infos[path] = SimpleNamespace(times=times, modification_date=12345)
        rows, sessions = self.run_both()
        self.assertEqual([r[0].year for r in rows], [2026, 2027])
        self.assertIn('no zone', rows[0][2])
        self.assertEqual(sessions[0][4], 120.0)
        times.modified_no_zone = '2026-12-31 00:00:00'
        self.assertEqual({row[0].year for row in self.run_both()[0]}, {2026})

    def test_yearless_log_keeps_file_order_across_new_year(self):
        self.put('data/log/yearless', log('12-31 23:59:00.000' + U + 'screen_toggled: 1',
                                          '01-01 00:01:00.000' + U + 'screen_toggled: 0',
                                          '01-01 00:01:01.000' + U + 'other: x'))
        with mock.patch.object(module, 'logfunc'):
            rows, sessions = self.run_both()
        self.assertEqual([row[10] for row in rows], [1, 2])
        self.assertEqual(sessions[0][2:5], ('12-31 23:59:00.000', '01-01 00:01:00.000', ''))
        self.assertEqual(sessions[0][7], 'screen_toggled_off')

    def test_member_timestamp_allows_the_next_year_within_a_day(self):
        self.zone('UTC')
        text = log('01-01 00:01:00.000' + U + 'screen_toggled: 1',
                   '01-01 00:01:01.000' + U + 'other: x', '01-01 00:01:02.000' + U + 'other: y')
        self.put('data/log/archive.zip', archive(('events', (2026, 12, 31, 23, 59, 0), text)))
        self.assertEqual(self.run_both()[0][0][0].year, 2027)

    def test_mixed_clocks_sort_on_utc_and_share_one_read(self):
        self.zone()
        self.put('data/log/mixed', log('1784707500.000' + U + 'screen_toggled: 0',
                                       '2026-07-22 10:00:00.000' + U + 'screen_toggled: 1',
                                       '2026-07-22 10:01:01.000' + U + 'other: x'))
        with mock.patch.object(module, '_file_events', wraps=module._file_events) as read:  # pylint: disable=protected-access
            rows, sessions = self.run_both()
        self.assertEqual([r[10] for r in rows], [2, 1])
        self.assertEqual(sessions[0][4], 300.0)
        self.assertEqual(read.call_count, 1)

    def test_state_changes_are_per_display(self):
        self.zone('UTC')
        self.put('data/log/display', log(*[
            f'2026-07-22 10:00:0{i}.000' + U + f'wm_set_keyguard_shown: [{fields},setKeyguardShown]'
            for i, fields in enumerate(('0,0,0,0,0', '1,1,0,0,0', '0,0,1,0,0', '0,0,0', '1,0,0,0,0'))]))
        rows, _ = self.run_both()
        self.assertEqual([r[10] for r in rows], [1, 2, 4, 5])

    def test_skips_archived_bug_reports_and_logs_bad_member_date(self):
        text = log('07-22 10:00:00.000' + U + 'screen_toggled: 1',
                   '07-22 10:00:01.000' + U + 'x: y', '07-22 10:00:02.000' + U + 'x: y')
        stamp = (2026, 7, 23, 0, 0, 0)
        nested = archive(('events', stamp, text))
        data = bytearray(archive(('badtime', stamp, text), ('dumpstate.txt', stamp, text),
                                 ('nested/dumpstate_foo.zip', stamp, nested), ('bugreport-demo.zip', stamp, nested),
                                 ('good', stamp, text)))
        struct.pack_into('<H', data, struct.unpack_from('<I', data, len(data) - 6)[0] + 14, 0)
        path = self.put('data/log/outer.zip', bytes(data))
        self.zone('UTC')
        with mock.patch.object(module, 'logfunc') as logged:
            rows, _ = self.run_both()
        self.assertEqual([r[11] for r in rows], [path + '!/badtime', path + '!/good'])
        self.assertEqual(rows[0][0], '')
        self.assertEqual(rows[1][0].year, 2026)
        self.assertIn('badtime', str(logged.call_args_list))

    def test_deflate_error_is_logged_and_later_members_survive(self):
        data = io.BytesIO()
        text = log('07-22 10:00:00.000' + U + 'screen_toggled: 1',
                   '07-22 10:00:01.000' + U + 'x: y', '07-22 10:00:02.000' + U + 'x: y')
        with zipfile.ZipFile(data, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('bad', text)
            z.writestr('good', text)
        damaged = bytearray(data.getvalue())
        damaged[30 + len('bad')] |= 6  # reserved DEFLATE block type
        path = self.put('data/log/outer.zip', bytes(damaged))
        self.zone('UTC')
        with mock.patch.object(module, 'logfunc') as logged:
            rows, _ = self.run_both()
        self.assertEqual([r[11] for r in rows], [path + '!/good'])
        self.assertIn('!/bad not read', str(logged.call_args_list))

    def test_epoch_nanoseconds_keep_the_printed_second_and_order(self):
        self.put('data/log/epoch', log(
            '         1784714400.999999999' + U + 'screen_toggled: 0',
            '         1784714400.999999998' + U + 'screen_toggled: 1',
            '         1784714401.000000000' + U + 'other: x'))
        rows, sessions = self.run_both()
        self.assertEqual([r[10] for r in rows], [2, 1])
        self.assertEqual([r[0] for r in rows], [datetime(2026, 7, 22, 10, 0, 0, 999999, timezone.utc)] * 2)
        self.assertEqual(sessions[0][2:4], ('1784714400.999999998', '1784714400.999999999'))

    def test_zone_sources_only_when_used(self):
        zone = self.zone('UTC')
        for stamp, used in (('2026-07-22 10:00:00.000', True), ('1784714400.000', False)):
            path = self.put('data/log/test', log(stamp + U + 'screen_toggled: 1', stamp + U + 'screen_toggled: 0',
                                                 stamp + U + 'other: x'))
            seeker = SimpleNamespace(file_infos={})
            context = SimpleNamespace(get_files_found=lambda path=path: [zone, path],
                                      get_relative_path=str, get_seeker=lambda seeker=seeker: seeker)
            for artifact in (module.deviceUsageLogcatEvents, module.deviceUsageLogcatSessions):
                _, rows, source = artifact.__wrapped__(context)
                self.assertTrue(rows[0][0])
                self.assertEqual(source.splitlines(), [path, zone] if used else [path])

    def test_lzma_error_is_logged_and_later_members_survive(self):
        data = io.BytesIO()
        text = log('1784714400.000' + U + 'screen_toggled: 1', '1784714401.000' + U + 'screen_toggled: 0',
                   '1784714402.000' + U + 'other: x')
        with zipfile.ZipFile(data, 'w', zipfile.ZIP_LZMA) as z:
            z.writestr('bad', text)
            z.writestr('good', text)
        damaged = bytearray(data.getvalue())
        damaged[30 + len('bad') + 9] ^= 1  # first compressed byte after the ZIP and LZMA headers
        path = self.put('data/log/outer.zip', bytes(damaged))
        with mock.patch.object(module, 'logfunc') as logged:
            rows, sessions = self.run_both()
        self.assertEqual([r[11] for r in rows], [path + '!/good'] * 2)
        self.assertEqual(sessions[0][-1], path + '!/good')
        self.assertIn('!/bad not read: LZMAError', str(logged.call_args_list))

    def test_physical_lines_in_files_and_members(self):
        # Separators inside a message neither start another event nor count as a physical line.
        text = ('1784714400.000' + U + 'other: note\vpart\fpart\x1cpart\u2028' +
                '1784714401.000' + U + 'screen_toggled: 0\r\n' +
                '1784714402.000' + U + 'screen_toggled: 1\r\n' +
                '1784714403.000' + U + 'screen_toggled: 0')
        self.put('data/log/plain', text)
        self.put('data/log/archive.zip', archive(('events', (2026, 7, 22, 10, 0, 0), text)))
        rows, sessions = self.run_both()
        self.assertEqual([r[10] for r in rows], [2, 3, 2, 3])
        self.assertEqual([(s[6], s[8]) for s in sessions], [(2, 3), (2, 3)])
        self.assertEqual([r[8] for r in rows], ['1', '0', '1', '0'])

    def test_control_characters_do_not_inflate_detection_count(self):
        text = '\u2028'.join('1784714400.000' + U + 'screen_toggled: 1' for _ in range(3))
        self.put('data/log/one-line', text)
        self.assertEqual(self.run_both(), ([], []))

    def test_unsupported_zip_version_does_not_hide_a_sibling(self):
        stamp = (2026, 7, 22, 10, 0, 0)
        text = log('1784714400.000' + U + 'screen_toggled: 1', '1784714401.000' + U + 'screen_toggled: 0',
                   '1784714402.000' + U + 'other: x')
        damaged = bytearray(archive(('events', stamp, text)))
        directory = struct.unpack_from('<I', damaged, len(damaged) - 6)[0]
        damaged[directory + 6] ^= 64  # flip one bit in the required extraction version
        self.put('data/log/bad.zip', bytes(damaged))
        path = self.put('data/log/outer.zip', archive(('nested.zip', stamp, bytes(damaged)), ('good', stamp, text)))
        with mock.patch.object(module, 'logfunc') as logged:
            rows, sessions = self.run_both()
        self.assertEqual([r[11] for r in rows], [path + '!/good'] * 2)
        self.assertEqual(sessions[0][-1], path + '!/good')
        self.assertIn('bad.zip not read', str(logged.call_args_list))
        self.assertIn('!/nested.zip not read', str(logged.call_args_list))
        self.assertEqual(str(logged.call_args_list).count('NotImplementedError'), 2)

    def test_beginning_markers_do_not_imply_every_buffer_switch(self):
        self.put('data/log/merged', log(
            '--------- beginning of system',
            '1784714400.000' + U + 'other: x',
            '--------- beginning of main',
            '1784714401.000' + U + 'other: y',
            '1784714402.000' + U + 'PowerManagerService: Waking up from Asleep '
            '(uid=1000, reason=WAKE_REASON_POWER_BUTTON, details=android.policy:POWER)...',
            '--------- beginning of events',
            '1784714403.000' + U + 'screen_toggled: 0'))
        rows, sessions = self.run_both()
        self.assertEqual([(r[6], r[9]) for r in rows], [('pms_waking_up', ''), ('screen_toggled_off', 'events')])
        self.assertEqual(sessions[0][4], 1.0)

    def test_power_key_actions_are_not_counted_as_presses(self):
        actions = ['ACTION_DOWN', 'ACTION_UP', 'ACTION_MULTIPLE', '0', '1']
        self.put('data/log/keys', log(*[
            f'178471440{i}.000' + U + f'intercept_power: [{action},0,1]' for i, action in enumerate(actions)]))
        rows, sessions = self.run_both()
        self.assertEqual([r[4] for r in rows], ['Power key event'] * len(actions))
        self.assertEqual([r[8] for r in rows], [f'[{action},0,1]' for action in actions])
        self.assertEqual(sessions, [])

    def test_rotated_log_can_return_to_an_unmarked_buffer(self):
        for preamble in ('', '1784714400.000' + U + 'screen_toggled: 1\n'):
            path = self.put('data/log/rotated', preamble + log(
                '--------- beginning of system',
                '1784714401.000' + U + 'PowerManagerService: Waking up from Asleep '
                '(uid=1000, reason=WAKE_REASON_POWER_BUTTON, details=android.policy:POWER)...',
                '1784714402.000' + U + 'other: x',
                '1784714403.000' + U + 'screen_toggled: 0'))
            rows, sessions = self.run_both([path])
            self.assertEqual([(r[6], r[9]) for r in rows[-2:]], [('pms_waking_up', 'system'),
                                                                  ('screen_toggled_off', '')])
            self.assertEqual(sessions[0][7], 'screen_toggled_off')

    def test_explicit_dividers_keep_the_buffer_until_the_next_marker(self):
        self.put('data/log/explicit', log(
            '--------- switch to system',
            '1784714400.000' + U + 'other: x',
            '1784714401.000' + U + 'screen_toggled: 1',
            '--------- switch to events',
            '1784714402.000' + U + 'other: y',
            '1784714403.000' + U + 'screen_toggled: 0'))
        rows, _ = self.run_both()
        self.assertEqual([(r[6], r[9]) for r in rows], [('screen_toggled_off', 'events')])


if __name__ == '__main__':
    unittest.main()
