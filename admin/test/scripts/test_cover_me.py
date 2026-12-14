"""Synthetic CoverMe activity stores for ordinary activity and cross-view counts."""
import fnmatch
import json
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from scripts.artifacts import coverMe as module

MS = 1700000000123


def _build(path, messages):
    db = sqlite3.connect(path)
    db.executescript("""
        CREATE TABLE myProfile (userId INTEGER, kexinId TEXT, countryId INTEGER, id INTEGER);
        INSERT INTO myProfile VALUES (1, 'public-id', 1, 3);
        CREATE TABLE tb_private_number (gainTime, expireTime, phoneNumber, displayName, countryCode, areaCode,
            status, primaryFlag, silentFlag, suspendFlag, callForwardFlag, forwardNumber, autoSMSReply,
            payType, userId, _id);
        INSERT INTO tb_private_number VALUES (1700000000123, 1700000060000, '5550101', 'Home', 1, 0, 1,
            1, 0, 0, 0, NULL, 0, 1, 1, 5);
        CREATE TABLE tb_private_trialcall (startTime, endTime, phoneNumber, planName, planType, productId,
            usedMinutesIn, usedMinutesOut, maxTotalMinutes, usedTextsIn, usedTextsOut, maxTotalTexts, expiration, planId);
        INSERT INTO tb_private_trialcall VALUES (1700000000, 1700000060, '5550101', 'Test', 1, 2, 0, 1,
            60, 0, 0, 5, 'end', 2);
        CREATE TABLE tb_private_history (call_time, call_type, call_length, my_country_code, friend_country_code, _id);
        INSERT INTO tb_private_history VALUES (1700000000123, 1, 3210, 1, 2, 9);
        CREATE TABLE chatgroup (id, groupId, groupOwnerId, groupType, groupName);
        INSERT INTO chatgroup VALUES (7, 'example', 'owner', 1, 'title');
        CREATE TABLE chatgroupmessage (_id, time, lockBeginTime, chatGroupId, isSelf, chatterName, messgeType,
            isReadedFlag, isDeleteFromRemote, jucoreMsgId);
        CREATE TABLE albumdata (imageUrl, videoUrl, videoFlag, videoTime, receiveTime, aId, albumType, msgId, _id);
        INSERT INTO albumdata VALUES ('images/sample.dat', NULL, 0, 0, 0, 7, 1, 7, 5);
    """)
    for i in messages:
        db.execute('INSERT INTO chatgroupmessage VALUES (?, ?, ?, 7, ?, NULL, 1, 1, 0, ?)',
                   (i, f'2023-11-14 17:13:{i:02}', '1700000000.123', i % 2, i))
    db.commit()
    db.close()


class CoverMeTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.files = []
        self.context = SimpleNamespace(get_files_found=lambda: self.files,
                                       get_relative_path=lambda path: Path(path).relative_to(self.root).as_posix())

    def _add(self, view, messages=(1,)):
        directory = self.root / view / 'ws.coverme.im/databases'
        directory.mkdir(parents=True)
        db = directory / 'kexin.db'
        _build(db, messages)
        self.files.append(str(db))
        events = directory / 'dt_event.db'
        conn = sqlite3.connect(events)
        conn.execute('CREATE TABLE dt_event_list (id, data, appVersion)')
        for i, event in enumerate(('call_end', 'unrelated', 'chat_access', 'chat_open')):
            payload = json.dumps({'time': MS, 'event': event, 'category': 'app', 'index': i, 'extra': 'excluded'})
            conn.execute('INSERT INTO dt_event_list VALUES (?, ?, ?)', (i, payload, '1.0'))
        conn.commit()
        conn.close()
        self.files.append(str(events))

    def _run(self, function):
        return function.__wrapped__(self.context)

    def test_differing_views_count_the_message_union(self):
        self._add('data/data', (1, 2))
        self._add('data/user/0', (2, 3))
        self._add('data/user/10', (4,))
        _, chats, sources = self._run(module.coverme_chats)
        self.assertEqual(len(chats), 2)
        self.assertEqual(sorted(r[:4] for r in chats), [
            ('2023-11-14 17:13:01', '2023-11-14 17:13:03', '0', 3),
            ('2023-11-14 17:13:04', '2023-11-14 17:13:04', '10', 1)])
        self.assertEqual(len(sources.splitlines()), 3)
        headers, messages, _ = self._run(module.coverme_messages)
        self.assertEqual(len(messages), 4)
        self.assertEqual({r[headers.index('Direction')] for r in messages}, {'Incoming', 'Outgoing'})
        self.assertNotIn('Is Self (as stored)', headers)
        self.assertEqual(messages[0][1], datetime.fromtimestamp(MS / 1000, timezone.utc))

    def test_reports_keep_users_separate(self):
        self._add('data/data')
        self._add('data/user/0')
        self._add('data/user/12')
        self.assertEqual(len(module.__artifacts_v2__), 8)
        for name, info in module.__artifacts_v2__.items():
            headers, rows, sources = self._run(getattr(module, name))
            self.assertEqual(len(rows), 4 if name == 'coverme_app_events' else 2, name)
            self.assertTrue(all(len(r) == len(headers) for r in rows), name)
            self.assertEqual({r[headers.index('Android User')] for r in rows}, {'0', '12'}, name)
            self.assertEqual(len(sources.splitlines()), 2, name)
            self.assertFalse(any(fnmatch.fnmatch(p.replace('ws.coverme.im', 'ws.coverme.im.other'), glob)
                                 for p in self.files for glob in info['paths']))
            if not isinstance(headers[0], tuple):
                self.assertCountEqual(info['output_types'], ('html', 'tsv', 'lava'))
            self.assertNotIn('chat', info)

    def test_stored_values_and_computed_call_end(self):
        self._add('data/data')
        start = datetime.fromtimestamp(MS / 1000, timezone.utc)
        end = datetime.fromtimestamp((MS + 3210) / 1000, timezone.utc)
        _, calls, _ = self._run(module.coverme_private_calls)
        self.assertEqual(calls, [(start, end, '0', 1, 3210, 1, 2, 9)])
        self.assertEqual(self._run(module.coverme_account)[1], [('0', 1, 'public-id', 1, 3)])
        self.assertEqual(self._run(module.coverme_private_numbers)[1][0][:4],
                         (start, datetime.fromtimestamp(1700000060, timezone.utc), '0', '5550101'))
        self.assertEqual(self._run(module.coverme_calling_plans)[1][0][:3],
                         (datetime.fromtimestamp(1700000000, timezone.utc),
                          datetime.fromtimestamp(1700000060, timezone.utc), '0'))
        self.assertEqual(self._run(module.coverme_hidden_album)[1], [('0', 'images/sample.dat', 0, 0, 0, 7, 1, 7, 5)])
        self.assertEqual(self._run(module.coverme_app_events)[1],
                         [(start, '0', 'app', 'call_end', 0, '1.0', 0), (start, '0', 'app', 'chat_open', 3, '1.0', 3)])

    def test_events_do_not_export_payloads(self):
        self._add('data/data')
        conn = sqlite3.connect(self.files[1])
        with conn:
            for i, fields in enumerate(({'event': 'call_end', 'index': {'object': 'other'}},
                                        {'event': {'call': 'other'}},
                                        {'category': ['message'], 'event': 'chat'}), 4):
                conn.execute('INSERT INTO dt_event_list VALUES (?, ?, ?)',
                             (i, json.dumps({'time': MS, **fields}), '1.0'))
        conn.close()
        _, events, _ = self._run(module.coverme_app_events)
        self.assertEqual(len(events), 3)
        self.assertEqual(events[-1][3:5], ('call_end', ''))

    def test_unreadable_copy_is_logged(self):
        self._add('data/data')
        bad = self.root / 'data/user/10/ws.coverme.im/databases/kexin.db'
        bad.parent.mkdir(parents=True)
        bad.write_bytes(b'unreadable test data')
        self.files.append(str(bad))
        with mock.patch.object(module, 'logfunc') as log:
            _, calls, sources = self._run(module.coverme_private_calls)
        self.assertEqual(len(calls), 1)
        self.assertEqual(sources, self.files[0])
        self.assertIn('data/user/10/', log.call_args.args[0])


if __name__ == '__main__':
    unittest.main()
