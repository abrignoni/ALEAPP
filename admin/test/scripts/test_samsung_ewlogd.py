"""Samsung ewlogd: rows from made-up logs in both container forms. Every value is invented."""
import struct
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import samsungEwlogd as ew  # pylint: disable=wrong-import-position

T = 1767225600
START = datetime(2026, 1, 1, tzinfo=timezone.utc)


def text(tag, message):
    return b'\x06' + tag.encode() + b'\0' + message.encode() + b'\0'


def value(item):
    if isinstance(item, list):
        return bytes([3, len(item)]) + b''.join(value(member) for member in item)
    if isinstance(item, str):
        return b'\x02' + struct.pack('<I', len(item)) + item.encode()
    return b'\x00' + struct.pack('<i', item)


def event(tag, item):
    return struct.pack('<I', tag) + value(item)


def records(*payloads):
    """The records of a chunk, one second apart."""
    return b''.join(struct.pack('<IIIIIIIH', 1000, 100, 101, i, 0, T + i, 5_000_000, len(payload)) + payload
                    for i, payload in enumerate(payloads))


def frame(body):
    return ew.zstd.compress(body)  # pylint: disable=c-extension-no-member


def newer(*chunks):
    out = b'\0' * 8 + b'EWLD' + b'\x01\0\0\0'
    for offset, body in chunks:
        packed = frame(body)
        out += struct.pack('<Qq', len(packed), offset) + packed
    return out


def older(body):
    packed = frame(body)
    return struct.pack('<Q', len(packed)) + packed


class SamsungEwlogdTest(unittest.TestCase):
    def setUp(self):
        ew._CACHE.clear()  # pylint: disable=protected-access
        folder = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.files = []

    def add(self, name, data, folder='data/log/ewlogd'):
        path = self.root / folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.files.append(str(path))

    def rows(self, function):
        context = SimpleNamespace(get_files_found=lambda: self.files,
                                  get_relative_path=lambda path: Path(path).relative_to(self.root).as_posix())
        headers, rows, _ = function.__wrapped__(context)
        for row in rows:
            self.assertEqual(len(row), len(headers))
        return rows

    def test_newer_form_gives_time_offset_and_value(self):
        self.add('ewlog0_1_1.log', newer((-12600, records(text('A', 'Airplane Mode Changed (true)')))))
        self.assertEqual(self.rows(ew.samsungEwlogdAirplaneMode),
                         [(START + timedelta(milliseconds=5), '-03:30', 'true', 'ewlog0_1_1.log')])

    def test_older_form_has_no_offset(self):
        self.add('ewlog0_1_1.log', older(records(text('A', 'Airplane Mode Changed (false)'))))
        self.assertEqual(self.rows(ew.samsungEwlogdAirplaneMode)[0][1:3], ('', 'false'))

    def test_old_clock_is_the_time_minus_the_difference(self):
        self.add('ewlog3_1_1.log', newer((0, records(text('UsageStatsService', 'onTimeChanged_ diff=-3600000'),
                                                     text('Other', 'onTimeChanged_ diff=1')))))
        rows = self.rows(ew.samsungEwlogdClockChanges)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1] - rows[0][0], timedelta(hours=1))
        self.assertEqual(rows[0][3], -3600000)

    def test_lock_screen_entries(self):
        self.add('ewlog3_1_1.log', newer((0, records(
            text('SyntheticPasswordManager', 'weaver read failed (INCORRECT_KEY), slot: 1'),
            text('SyntheticPasswordManager', 'weaver read failed (THROTTLE), slot: 1'),
            text('ContextImpl', 'Calling a method: SemAnalyticsManager.fpHandleData:1\nsecond line'),
            text('SemFace', 'daemonCancel START'),
            text('BroadcastQueue', 'Skipping android.intent.ACTION_USER_PRESENT'),
            text('MotionRecognitionService', 'Receiver: ACTION_USER_PRESENT - UNLOCK SCREEN')))))
        self.add('ewlog2_1_1.log', newer((0, records(*[event(1, [0])] * 6,
                                                     event(30067, [0, 1, 0, 1, 0, 'keyguardGoingAway'])))))
        rows = self.rows(ew.samsungEwlogdUnlock)
        self.assertEqual([row[2] for row in rows], ['Passcode rejected', 'Passcode check throttled',
                                                    'Fingerprint data handled', 'User present',
                                                    'Lock screen going away'])
        self.assertNotIn('second line', rows[2][4])

    def test_device_events_keep_state_changes_and_known_screen_values(self):
        self.add('ewlog2_1_1.log', newer((0, records(
            event(70000, 1), event(70000, 310405), event(70000, 0),
            event(70001, ['ACTION_DOWN', 0, 1]), event(70001, ['ACTION_UP', 0, 1]),
            event(2723, [2, 2, 1, 2, 'Li-ion']), event(2723, [5, 2, 1, 2, 'Li-ion']), event(2723, [3, 2, 1, 0, 'Li-ion']),
            event(30067, [1, 0, 0, 'setKeyguardShown']), event(30067, [0, 1, 0, 0, 0, 'setKeyguardShown']),
            event(30067, [0, 0, 0, 0, 0, 'setKeyguardShown'])))))
        self.assertEqual([row[2] for row in self.rows(ew.samsungEwlogdDeviceEvents)],
                         ['Screen on', 'Screen off', 'Power key pressed', 'Charger connected (USB)',
                          'Charger disconnected', 'Lock screen shown', 'Lock screen hidden'])

    def test_activities(self):
        self.add('ewlog2_1_1.log', newer((0, records(
            event(30043, [0, 'a.b/.Main', 'resumeTopActivity']),
            event(30005, [150, 1, 2, 'a.b/.View', 'VIEW', 'NULL', 'https://example.com/...', 0, 'start:c.d:-1']),
            event(30003, [0, 1, 2, 'a.b/.View', 'NULL', 'NULL', 'NULL', 0])))))
        self.assertEqual(self.rows(ew.samsungEwlogdActivitiesResumed)[0][2:4], ('a.b/.Main', 0))
        self.assertEqual([row[2:9] for row in self.rows(ew.samsungEwlogdActivityIntents)],
                         [('Activity created', 'a.b/.View', 'VIEW', 'https://example.com/...', '', 'start:c.d:-1', 150),
                          ('New intent', 'a.b/.View', '', '', '', '', 0)])

    def test_a_copy_of_a_log_adds_no_entries(self):
        log = newer((0, records(text('A', 'Airplane Mode Changed (true)'))))
        self.add('ewlog0_1_1.log', log)
        self.add('ewlog0_1_1.log', log, 'data/media/0/log/ewlogd')
        self.assertEqual(len(self.rows(ew.samsungEwlogdAirplaneMode)), 1)
        self.assertEqual(len(self.rows(ew.samsungEwlogdFiles)), 2)

    def test_damaged_files(self):
        good = newer((0, records(text('A', 'b'))))
        self.add('ewlog0_1_1.log', good + b'\0' * 20)
        self.add('ewlog0_1_2.log', good + good[16:-3])
        self.add('ewlog0_1_3.log', b'')
        broken = bytearray(newer((0, records(text('A', 'b')))))
        broken[36] |= 0x08   # a reserved bit of the frame header, so the frame does not decode
        self.add('ewlog0_1_4.log', bytes(broken) + good[16:])
        self.add('notes.txt', b'not a log')
        self.assertEqual([(row[4], row[6], row[7]) for row in self.rows(ew.samsungEwlogdFiles)],
                         [(1, 20, 0), (1, 0, 1), (0, 0, 0), (1, 0, 1)])

    def test_chunk_that_does_not_end_on_a_record(self):
        good = records(text('A', 'Airplane Mode Changed (true)'))
        self.add('ewlog0_1_1.log', newer((0, good + good[:-4])))
        self.add('ewlog0_1_2.log', newer((0, good + b'\1' * 5)))
        self.assertEqual([(row[4], row[7]) for row in self.rows(ew.samsungEwlogdFiles)], [(1, 1), (1, 1)])

    def test_event_with_unknown_values_costs_only_itself(self):
        self.add('ewlog2_1_1.log', newer((0, records(
            event(2723, [2]), event(30067, []), event(70000, [[1]]), event(30043, [0]), event(30005, [0, 1]),
            event(70000, 1), event(30043, [0, 'a.b/.Main', 'x'])))))
        with mock.patch.object(ew, 'logfunc') as log:
            self.assertEqual([row[2] for row in self.rows(ew.samsungEwlogdDeviceEvents)], ['Screen on'])
            self.assertEqual([row[2] for row in self.rows(ew.samsungEwlogdActivitiesResumed)], ['a.b/.Main'])
            self.assertEqual(self.rows(ew.samsungEwlogdActivityIntents), [])
        self.assertEqual(log.call_count, 3)

    def events(self, *payloads):
        self.add('ewlog2_1_1.log', newer((0, records(*payloads))))

    def test_notifications(self):
        text_logged = 'Notification(channel=chat shortcut=NULL contentView=null defaults=0x0 category=msg actions=2)'
        nested = ('Notification(channel=c shortcut=NULL contentView=null defaults=0x0 '
                  'publicVersion=Notification(channel=c shortcut=NULL contentView=null category=msg))')
        self.events(event(2750, [10, 20, 'com.example', 7, 'a|b', 0, text_logged, 1]),
                    event(2750, [10, 20, 'com.example', 7, 'NULL', 0, nested, 0]),
                    event(27520, ['0|com.example|7|a|b|10100', 1, 1, 0, 0, 1]),
                    event(27530, ['0|com.example|7|null|10100', 2, 1, 1, 0, -1, -1, 'NULL']),
                    event(27530, ['0|com.example|7|null|10100', 99, 1, 1, 0, -1, -1, 'NULL']),
                    event(27530, ['0|com.example|7|group|10100|group', 8, 1, 1, 0, -1, -1, 'NULL']))
        rows = [row[2:-1] for row in self.rows(ew.samsungEwlogdNotifications)]
        self.assertEqual(rows, [('Updated', 'com.example', '', 'chat', 'msg', '', 7, 'a|b', 0),
                                ('Posted', 'com.example', '', 'c', '', '', 7, '', 0),
                                ('Tapped', 'com.example', '', '', '', '', '7', 'a|b', '0'),
                                ('Removed', 'com.example', 'Canceled by user', '', '', '', '7', '', '0'),
                                ('Removed', 'com.example', 99, '', '', '', '7', '', '0'),
                                ('Removed', 'com.example', 'App canceled', '', '', '', '7', 'group', '0')])

    def test_metrics_events(self):
        self.events(event(524292, [757, 1243, 758, 4, 806, 'com.example', 1241, 'permission.X']),
                    event(524292, [757, 39, 758, 1, 833, 35, 1089, 5]),
                    event(524292, [757, 39, 758, 2, 1089, 5]),
                    event(524292, [757, 853, 758, 4, 854, 'Page/window_animation_scale', 1089, 1]),
                    event(524292, [757, 853, 758, 4, 854, 'Page/enable_adb', 1089, 1]),
                    event(524292, [757, 925, 758, 4, 759, 112, 928, 0]),
                    event(90200, 'unlock_set_pin'),
                    event(524292, [757, 1032, 758, 4, 759, 1, 806, 'com.example', 1359, 500]),
                    event(524292, [757, 1697, 758, 10, 759, 1]),
                    event(524292, [757, 1697, 758, 15, 759, 1]),
                    event(524292, [757, 9999, 758, 1]),
                    struct.pack('<I', 524292))
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdPermissions)],
                         [('com.example', 'permission.X', 'Granted')])
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdSettings)],
                         [('Page opened', 'Developer options', ''), ('Preference set', 'Page/enable_adb', 1),
                          ('Quick Settings tile tapped', 'Airplane mode', 'Off before the tap'),
                          ('Lock type chosen', 'Screen lock', 'unlock_set_pin')])
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdCamera)], [('com.example', 'Front', 500)])
        self.assertEqual([row[2] for row in self.rows(ew.samsungEwlogdUnlock)], ['Face matched (lock screen)'])

    def test_state_and_network_events(self):
        self.events(event(30051, [0, 3]), event(40001, [3, 2, 0x82]), event(40001, [3, 0, 2]),
                    event(40001, [2, 2, 1]), event(50123, [-1, 14, 0]), event(50123, [77, 0, 20]),
                    event(34000, [0, 'motion']), event(34000, [0, 'unlocked']),
                    event(2824, ['com.example', 512]), event(2821, 'transport'), event(2825, [2, 30]),
                    event(50080, ['time.example', 12, -50]), event(50081, ['time.example', 'timed out']))
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdUserStates)], [('Unlocked', 0)])
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdAudioOutput)],
                         [('Media', 'Speaker', 'Speaker, Bluetooth A2DP')])
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdCell)],
                         [('', 'LTE', 'Unknown'), (77, 'Unknown', 'NR (5G)')])
        self.assertEqual(len(self.rows(ew.samsungEwlogdMotion)), 1)
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdBackups)],
                         [('App data backed up', 'com.example', 512, ''), ('Backup started', '', '', 'transport'),
                          ('Backup finished', '', '', '2 package(s), 30 ms')])
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdNetworkTime)],
                         [('Checked', -50, 12, 'time.example', ''), ('Failed', '', '', 'time.example', 'timed out')])

    def test_processes_are_grouped(self):
        self.events(event(30014, [0, 5, 10100, 'com.example', 'service', 'x']),
                    event(30014, [10, 6, 1010100, 'com.example', 'service', 'x']),
                    event(30014, [0, 7, 10100, 'com.example', 'service', 'x']), event(30014, [0]),
                    event(30014, [0, 8, 10100, ['x'], 'service', 'x']),
                    event(30014, [['x'], 9, 10100, 'com.example', 'service', 'x']))
        rows = self.rows(ew.samsungEwlogdProcesses)
        self.assertEqual([row[2:] for row in rows], [('com.example', 2, 0), ('com.example', 1, 10)])
        self.assertEqual(rows[0][1] - rows[0][0], timedelta(seconds=2))

    def test_an_event_with_a_value_of_another_type_is_skipped(self):
        service = [0, 'com.example/.Call', 1, 'X', 33, 33, 0, 0, 0, 1, '', 4]
        self.events(event(62000, 5), event(62000, 'Interaction with: 1a2b InputMethod (server), '),
                    event(30100, [0, 5, *service[2:]]), event(30100, service),
                    event(30023, [0, 5, 7, 900, 'remove task']), event(30023, [0, 5, 'com.example', 900, 'remove task']))
        for artifact in (ew.samsungEwlogdTouches, ew.samsungEwlogdForegroundServices, ew.samsungEwlogdAppStops):
            self.assertEqual(len(self.rows(artifact)), 1)

    def test_touches_and_menu_items(self):
        self.events(event(62000, 'Interaction with: 1a2b com.example/com.example.Main (server), '
                                 '[Gesture Monitor] swipe (server), PointerEventDispatcher0 (server), '),
                    event(62000, 'Interaction with: 1a2b InputMethod (server), '),
                    event(62000, 'Interaction with: 1a2b Panel:com.example/com.example.Main (server), '),
                    event(62000, 'Interaction with: 1a2b com.example.two (server), '),
                    event(62000, 'Interaction with: [Gesture Monitor] swipe (server), '),
                    event(62000, 'Interaction with: <none>'),
                    event(50000, [0, 'Delete']), event(40000, [2, 5, 0, 15, 'com.example']))
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdTouches)],
                         [('com.example', 'com.example/com.example.Main'), ('', 'InputMethod'),
                          ('com.example', 'Panel:com.example/com.example.Main'), ('com.example.two', 'com.example.two')])
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdMenuItems)], [('Delete',)])
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdVolume)], [('Ring', 5, 0, 15, 'com.example')])

    def test_suggested_replies_and_alerts(self):
        key = '0|com.example|7|chat|10100'
        self.events(event(27535, [key, 'key_text_replies', '[Yes, No]']),
                    event(27535, [key, 'key_contextual_actions', '[action]']),
                    event(27532, [key, 1, 1, 0]), event(27532, [key, 1, 11, 0]))
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdSuggestedReplies)],
                         [('com.example', '[Yes, No]', '7', 'chat', '0')])
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdNotifications)],
                         [('Alerted (vibration, sound)', 'com.example', '', '', '', '', '7', 'chat', '0')])

    def test_app_stops_and_services(self):
        self.events(*(event(30023, [0, 5, 'com.example:remote', 900, reason]) for reason in (
                        'stop com.example due to deletePackageX', 'stop com.example due to pkg removed',
                        'stop com.example due to clear data', 'stop com.example due to from pid 12', 'remove task',
                        'stop com.example due to start failure', 'empty #1')),
                    *(event(tag, [0, 'com.example/.Call', 1, 'X', 33, 33, 0, 0, 468, 1, 'Y', 4])
                      for tag in (30100, 30102)))
        self.assertEqual([row[2:4] for row in self.rows(ew.samsungEwlogdAppStops)],
                         [(name, 'com.example') for name in ('App removed', 'Package removed or replaced',
                                                             'App data cleared', 'Force stopped', 'Task removed')])
        self.assertEqual([row[2:-1] for row in self.rows(ew.samsungEwlogdForegroundServices)],
                         [('Started', 'com.example', '.Call', '', 0), ('Stopped', 'com.example', '.Call', 468, 0)])

    def test_contact_counts_list_changes_per_user(self):
        short = 'cp_s: [CONTACT con({}) dat(9) acc({{phone(1)={}}}) trash_acc([phone:1])  trash(1) calls([{}]) Iso(US) uId({}) ]'
        logs = 'logtype:100 cnt:3, logtype:300 cnt:4, logtype:999 cnt:5'
        self.events(event(52002, short.format(2, 2, logs, 0)), event(52002, short.format(0, 0, '', 150)),
                    event(52002, short.format(2, 2, logs, 0)), event(52002, short.format(1, 1, logs, 0)),
                    event(52002, 'cp_q: [ uri = 1(usr: 0)]'),
                    event(52002, 'contents_sample_state: [CONTACT contacts(1) data(9) accounts({phone(1)=1}) accounts '
                                 'deleted({}) calls([logtype:1000 cnt:3]) countryIso(US) userId(0)  ]'))
        rows = [row[2:9] + row[11:12] for row in self.rows(ew.samsungEwlogdContactCounts)]
        self.assertEqual(rows, [(2, '', 3, '', 4, '', 1, '0'), (0, '', 0, '', 0, '', 1, '150'), (1, 2, 3, 3, 4, 4, 1, '0'),
                                (1, 1, 3, 3, 0, 4, '', '0')])

    def test_no_zstd_decoder(self):
        self.add('ewlog0_1_1.log', newer((0, records(text('A', 'Airplane Mode Changed (true)')))))
        with mock.patch.object(ew, 'zstd', None), mock.patch.object(ew, 'logfunc') as log:
            self.assertEqual(self.rows(ew.samsungEwlogdAirplaneMode), [])
            self.assertEqual(self.rows(ew.samsungEwlogdFiles), [])
        self.assertEqual(log.call_count, 1)


if __name__ == '__main__':
    unittest.main()
