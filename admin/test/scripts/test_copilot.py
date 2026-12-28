"""Microsoft Copilot (com.microsoft.copilot): test scenarios mapped to NIST CFTT.

Each test builds made-up Copilot files in a temporary extraction tree and runs the three
artifact functions of scripts/artifacts/copilot.py directly. Every value is invented.

Reference: NIST, Mobile Device Forensic Tool Specification, Test Assertions and Test Cases,
version 3.3 (2025), https://www.cftt.nist.gov/mobile_devices.htm. The module only presents
artifacts from a file system extraction, so the CFTT context is test case MDT-03-FILE.

Test scenario IDs (TC-ACC, TC-SES, TC-CONV, TC-DEL, TC-GEN) are defined for this module; the
method name carries the ID (test_tc_acc_01_... is TC-ACC-01). CFTT_MAP below gives, for each
scenario, the test aspect and the CFTT requirement / assertion it checks:

  1 Completeness of artifact presentation   MDT-CR-01 / MDT-CA-04 (adapted)
  2 Robustness against malformed input      MDT-CR-01 (derived)
  3 Correct text rendering                  MDT-CR-02 / MDT-CA-11
  4 Standardized time values (UTC)          MDT-RO-15 / MDT-AO-34
  5 Deleted artifacts                       MDT-RO-10 / MDT-AO-20 (adapted)
  6 Source file integrity                   MDT-CR-03 / MDT-CA-12
  7 Output consistency and traceability     CFTT objective (Section 1)
"""
import hashlib
import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from scripts.artifacts import copilot  # pylint: disable=wrong-import-position

PKG = Path('data', 'data', 'com.microsoft.copilot')
ACCOUNTS = PKG / 'shared_prefs' / 'com.microsoft.oneauth.accounts.xml'
CACHE = PKG / 'files' / 'offline_cache'
SID_A = 'a1b2c3d4-e5f6-4789-9abc-def012345678'
SID_B = 'b2c3d4e5-f6a7-4890-abcd-ef0123456789'


# CFTT_MAP: test scenario ID -> (test aspect, CFTT requirement / assertion)
CFTT_ASPECTS = {
    1: 'MDT-CR-01 / MDT-CA-04 (adapted)',
    2: 'MDT-CR-01 (derived)',
    3: 'MDT-CR-02 / MDT-CA-11',
    4: 'MDT-RO-15 / MDT-AO-34',
    5: 'MDT-RO-10 / MDT-AO-20 (adapted)',
    6: 'MDT-CR-03 / MDT-CA-12',
    7: 'CFTT objective (Section 1)',
}
CFTT_MAP = {
    'TC-ACC-01': 1,
    'TC-ACC-02': 2,
    'TC-ACC-03': 2,
    'TC-ACC-04': 2,
    'TC-ACC-05': 2,
    'TC-ACC-06': 2,
    'TC-ACC-07': 3,
    'TC-ACC-08': 1,
    'TC-ACC-09': 1,
    'TC-ACC-10': 2,
    'TC-ACC-11': 1,
    'TC-SES-01': 1,
    'TC-SES-02': 2,
    'TC-SES-03': 2,
    'TC-SES-04': 2,
    'TC-SES-05': 2,
    'TC-SES-06': 2,
    'TC-SES-07': 4,
    'TC-SES-08': 3,
    'TC-SES-09': 2,
    'TC-SES-10': 4,
    'TC-SES-11': 1,
    'TC-SES-12': 2,
    'TC-CONV-01': 1,
    'TC-CONV-02': 2,
    'TC-CONV-03': 2,
    'TC-CONV-04': 2,
    'TC-CONV-05': 2,
    'TC-CONV-06': 2,
    'TC-CONV-07': 3,
    'TC-CONV-08': 3,
    'TC-CONV-09': 2,
    'TC-CONV-10': 1,
    'TC-CONV-11': 1,
    'TC-CONV-12': 1,
    'TC-CONV-13': 7,
    'TC-CONV-14': 7,
    'TC-CONV-15': 2,
    'TC-DEL-01': 5,
    'TC-DEL-02': 5,
    'TC-DEL-03': 5,
    'TC-GEN-01': 6,
    'TC-GEN-02': 7,
    'TC-GEN-03': 2,
    'TC-GEN-04': 7,
    'TC-GEN-05': 1,
}


# Deeply nested JSON. Whether the decoder can follow it depends on the Python version and the
# stack size: Python 3.11-3.13 stop at the recursion limit, while 3.14+ measure the C stack and
# can decode it on a machine with a large stack. Tests with TOO_DEEP therefore check only what
# holds either way: nothing escapes and the other files or entries are still reported.
TOO_DEEP = '[' * 100000 + ']' * 100000
# A file or JSON string whose whole content is this marker makes json.load / json.loads raise
# RecursionError, so the log-and-skip handler is exercised the same way on every Python version
# and stack size. Only the whole content counts, so an outer JSON that carries the marker as a
# string value (e.g. additional_properties) still decodes and only the inner read fails.
DEEP_MARKER = '__copilot_test_too_deep__'
_REAL_LOADS = json.loads


def _loads_hitting_the_limit(text, *args, **kwargs):
    if isinstance(text, (bytes, bytearray)):
        text = text.decode('utf-8-sig')
    if text.strip() == DEEP_MARKER:
        raise RecursionError('maximum recursion depth exceeded while decoding a JSON array')
    return _REAL_LOADS(text, *args, **kwargs)


def decoder_limit():
    """Patch json.load and json.loads as copilot.py sees them to fail on DEEP_MARKER."""
    return mock.patch.multiple(
        copilot.json, loads=_loads_hitting_the_limit,
        load=lambda fp, *args, **kwargs: _loads_hitting_the_limit(fp.read(), *args, **kwargs))


def utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


def account(**overrides):
    data = {
        'id': '00000000-0000-0000-abcd-1234567890ab', 'display_name': 'Test User',
        'first_name': 'Test', 'last_name': 'User', 'email': 'test.user@example.com',
        'login_name': 'test.user@example.com', 'account_type': 'MSA', 'birthday': '2000-01-01',
        'location': 'ID', 'realm_name': '', 'sovereignty': 'Global',
        'additional_properties': json.dumps({'iat': '1746750000', 'exp': '1746836400'}),
    }
    data.update(overrides)
    return {k: v for k, v in data.items() if v is not None}


def session(sid=SID_A, **overrides):
    data = {'id': sid, 'title': 'Sample session', 'updatedAt': '2026-05-09T03:12:45.123Z',
            'type': 'chat', 'isPinned': False, 'continuedAt': None, 'url': None, 'group': None,
            'hasUnreadMessages': False}
    data.update(overrides)
    return data


def message(mid, author, text=None, created='2026-05-09T03:12:40Z', content=None, **extra):
    data = {'id': mid, 'author': author, 'channel': 'text', 'createdAt': created,
            'content': content if content is not None else [{'type': 'text', 'text': text}]}
    data.update(extra)
    return data


class CopilotCase(unittest.TestCase):
    """Temporary extraction tree plus helpers that run each artifact."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / ACCOUNTS).parent.mkdir(parents=True)
        (self.root / CACHE).mkdir(parents=True)
        self.logs = []
        patcher = mock.patch.object(copilot, 'logfunc', side_effect=self.logs.append)
        patcher.start()
        self.addCleanup(patcher.stop)

    def tearDown(self):
        self.temp.cleanup()

    # -- writers -------------------------------------------------------------------------
    def write_bytes(self, rel, data):
        path = self.root / rel
        path.write_bytes(data)
        return path

    def write_json(self, rel, obj, **kwargs):
        return self.write_bytes(rel, json.dumps(obj, **kwargs).encode('utf-8'))

    def write_accounts(self, entries, use_value_attribute=False):
        """entries: list of (name, python object or raw string) as SharedPreferences <string>."""
        root = ET.Element('map')
        for name, value in entries:
            raw = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
            if use_value_attribute:
                ET.SubElement(root, 'string', name=name, value=raw)
            else:
                ET.SubElement(root, 'string', name=name).text = raw
        body = ET.tostring(root, encoding='unicode')
        return self.write_bytes(
            ACCOUNTS, ("<?xml version='1.0' encoding='utf-8' standalone='yes' ?>\n" + body).encode())

    def write_sessions(self, sessions):
        return self.write_json(CACHE / 'offline_sessions.json', {'sessions': sessions})

    def write_conv(self, sid, messages, **kwargs):
        return self.write_json(CACHE / f'offline_conv_{sid}.json',
                               {'conversationId': sid, 'messages': messages}, **kwargs)

    # -- runners -------------------------------------------------------------------------
    def run_artifact(self, func, files):
        # relative paths, as ALEAPP gives them, so storage-view keys are computed the same way
        context = SimpleNamespace(
            get_files_found=lambda: [str(f) for f in files],
            get_relative_path=lambda p: Path(p).relative_to(self.root).as_posix())
        headers, rows, source = func.__wrapped__(context)
        names = [h[0] if isinstance(h, tuple) else h for h in headers]
        return [dict(zip(names, r)) for r in rows], source

    def accounts(self, files=None):
        return self.run_artifact(copilot.copilot_account,
                                 files if files is not None else [self.root / ACCOUNTS])[0]

    def sessions(self, files=None):
        return self.run_artifact(copilot.copilot_sessions, files if files is not None
                                 else [self.root / CACHE / 'offline_sessions.json'])[0]

    def conversations(self, files=None):
        if files is None:   # as ALEAPP finds them: every conversation file plus the session list
            files = sorted((self.root / CACHE).glob('offline_conv_*.json'))
            if (self.root / CACHE / 'offline_sessions.json').exists():
                files.append(self.root / CACHE / 'offline_sessions.json')
        return self.run_artifact(copilot.copilot_sessions_conversation, files)[0]


class AccountTests(CopilotCase):
    def test_tc_acc_01_valid_account_is_reported_with_token_times(self):
        self.write_accounts([('acc-1', account())])
        rows = self.accounts()
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row['Display Name'], 'Test User')
        self.assertEqual(row['Email'], 'test.user@example.com')
        self.assertEqual(row['Token Issued'], utc(2025, 5, 9, 0, 20))
        self.assertEqual(row['Token Expiry'], utc(2025, 5, 10, 0, 20))
        self.assertEqual(row['Source File'], ACCOUNTS.as_posix())

    def test_tc_acc_02_empty_file_gives_no_rows_and_a_log_line(self):
        self.write_bytes(ACCOUNTS, b'')
        self.assertEqual(self.accounts(), [])
        self.assertTrue(any('XML not parsed' in line for line in self.logs))

    def test_tc_acc_03_truncated_xml_gives_no_rows_and_a_log_line(self):
        self.write_bytes(ACCOUNTS, b"<?xml version='1.0'?>\n<map>\n<string name=\"a\">{\"id\":")
        self.assertEqual(self.accounts(), [])
        self.assertTrue(any('XML not parsed' in line for line in self.logs))

    def test_tc_acc_04_entry_that_is_not_a_json_object_is_skipped_others_kept(self):
        self.write_accounts([('bad-1', 'not json'), ('bad-2', '["a", "list"]'),
                             ('acc-1', account())])
        rows = self.accounts()
        self.assertEqual([r['Display Name'] for r in rows], ['Test User'])

    def test_tc_acc_05_missing_fields_give_blank_cells_not_an_error(self):
        self.write_accounts([('acc-1', {'id': 'only-id'})])
        row = self.accounts()[0]
        self.assertEqual(row['Account ID'], 'only-id')
        self.assertEqual(row['Email'], '')
        self.assertIsNone(row['Token Issued'])
        self.assertIsNone(row['Token Expiry'])

    def test_tc_acc_06_bad_additional_properties_keep_the_row(self):
        self.write_accounts([
            ('acc-1', account(additional_properties='{broken')),
            ('acc-2', account(id='acc-2', additional_properties=json.dumps({'iat': 'abc'}))),
        ])
        rows = self.accounts()
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r['Token Issued'] is None for r in rows))

    def test_tc_acc_07_unicode_and_emoji_are_reported_unchanged(self):
        name = 'Dewi Ṡaraswati 王小明 \U0001F469‍\U0001F4BB'
        self.write_accounts([('acc-1', account(display_name=name, first_name='Ünïcødé'))])
        row = self.accounts()[0]
        self.assertEqual(row['Display Name'], name)
        self.assertEqual(row['First Name'], 'Ünïcødé')

    def test_tc_acc_08_every_account_is_reported(self):
        self.write_accounts([('acc-1', account()),
                             ('acc-2', account(id='acc-2', email='second@example.com'))])
        self.assertEqual(sorted(r['Email'] for r in self.accounts()),
                         ['second@example.com', 'test.user@example.com'])

    def test_tc_acc_09_value_attribute_form_is_read(self):
        self.write_accounts([('acc-1', account())], use_value_attribute=True)
        self.assertEqual(len(self.accounts()), 1)

    def test_tc_acc_10_too_deep_json_skips_only_that_entry(self):
        with self.subTest('real deep nesting: nothing escapes, other accounts reported'):
            self.write_accounts([('deep', TOO_DEEP), ('acc-1', account()),
                                 ('acc-2', account(id='acc-2', additional_properties=TOO_DEEP))])
            rows = {r['Account ID']: r for r in self.accounts()}
            self.assertEqual(sorted(rows), ['00000000-0000-0000-abcd-1234567890ab', 'acc-2'])
            self.assertIsNone(rows['acc-2']['Token Issued'])
        with self.subTest('decoder limit reached: entry skipped and logged'):
            self.logs.clear()
            self.write_accounts([('deep', DEEP_MARKER), ('acc-1', account()),
                                 ('acc-2', account(id='acc-2', additional_properties=DEEP_MARKER))])
            with decoder_limit():
                rows = {r['Account ID']: r for r in self.accounts()}
            self.assertEqual(sorted(rows), ['00000000-0000-0000-abcd-1234567890ab', 'acc-2'])
            self.assertIsNone(rows['acc-2']['Token Issued'])     # row kept, token values blank
            self.assertTrue(any('RecursionError' in line for line in self.logs))

    def test_tc_acc_11_future_expiry_is_reported_as_stored(self):
        exp = 4102444800                                     # 2100-01-01T00:00:00Z
        self.write_accounts([('acc-1', account(
            additional_properties=json.dumps({'iat': '1746750000', 'exp': str(exp)})))])
        row = self.accounts()[0]
        self.assertEqual(row['Token Expiry'], utc(2100, 1, 1))
        self.assertNotIn('Token Expired', row)


class SessionTests(CopilotCase):
    def test_tc_ses_01_valid_session_is_reported(self):
        self.write_sessions([session(isPinned=True, url='https://copilot.microsoft.com/x')])
        row = self.sessions()[0]
        self.assertEqual(row['Session ID'], SID_A)
        self.assertEqual(row['Updated At'], utc(2026, 5, 9, 3, 12, 45, 123000))
        self.assertIsNone(row['Continued At'])
        self.assertIs(row['Is Pinned'], True)
        self.assertEqual(row['URL'], 'https://copilot.microsoft.com/x')

    def test_tc_ses_02_empty_file_gives_no_rows_and_a_log_line(self):
        self.write_bytes(CACHE / 'offline_sessions.json', b'')
        self.assertEqual(self.sessions(), [])
        self.assertTrue(any('file not read' in line for line in self.logs))

    def test_tc_ses_03_truncated_json_gives_no_rows_and_a_log_line(self):
        self.write_bytes(CACHE / 'offline_sessions.json', b'{"sessions": [{"id": "a1"')
        self.assertEqual(self.sessions(), [])
        self.assertTrue(any('file not read' in line for line in self.logs))

    def test_tc_ses_04_unexpected_root_shapes_give_no_rows(self):
        for payload in ([], {'other': 1}, {'sessions': None}, 'text'):
            with self.subTest(payload=payload):
                self.write_json(CACHE / 'offline_sessions.json', payload)
                self.assertEqual(self.sessions(), [])

    def test_tc_ses_05_all_sessions_deleted_gives_no_rows(self):
        self.write_sessions([])
        self.assertEqual(self.sessions(), [])

    def test_tc_ses_06_missing_fields_give_blank_cells(self):
        self.write_sessions([{'id': SID_A}])
        row = self.sessions()[0]
        self.assertIsNone(row['Updated At'])
        self.assertEqual(row['Title'], '')
        self.assertIsNone(row['Is Pinned'])            # absent, not "unpinned"
        self.assertIsNone(row['Has Unread Messages'])  # absent, not "read"

    def test_tc_ses_07_unparseable_timestamp_is_blank_and_logged(self):
        self.write_sessions([session(updatedAt='yesterday')])
        row = self.sessions()[0]
        self.assertIsNone(row['Updated At'])
        self.assertTrue(any('timestamp not parsed' in line for line in self.logs))

    def test_tc_ses_08_unicode_titles_are_reported_unchanged(self):
        titles = ['Resep rendang 🍛🔥', '東京の旅行計画', 'مرحبا بالعالم',
                  'Café combining accent', '👨‍👩‍👧‍👦 family ZWJ', 'line one\nline two']
        self.write_sessions([session(sid=f'sid-{i}', title=t) for i, t in enumerate(titles)])
        self.assertEqual([r['Title'] for r in self.sessions()], titles)

    def test_tc_ses_09_non_object_entries_are_skipped(self):
        self.write_sessions(['text', 42, None, session()])
        self.assertEqual([r['Session ID'] for r in self.sessions()], [SID_A])

    def test_tc_ses_11_recorded_booleans_kept_and_absent_ones_blank(self):
        self.write_sessions([
            session('s-false', isPinned=False, hasUnreadMessages=False),
            session('s-true', isPinned=True, hasUnreadMessages=True),
            {'id': 's-absent', 'title': 'no flags'},
            session('s-null', isPinned=None, hasUnreadMessages=None),
        ])
        flags = {r['Session ID']: (r['Is Pinned'], r['Has Unread Messages'])
                 for r in self.sessions()}
        self.assertEqual(flags, {'s-false': (False, False), 's-true': (True, True),
                                 's-absent': (None, None), 's-null': (None, None)})
        self.assertIs(flags['s-false'][0], False)      # a recorded false stays False

    def test_tc_ses_12_too_deep_json_is_skipped_and_logged(self):
        with self.subTest('real deep nesting: nothing escapes, no session rows'):
            self.write_bytes(CACHE / 'offline_sessions.json',
                             ('{"sessions": ' + TOO_DEEP + '}').encode())
            self.assertEqual(self.sessions(), [])
        with self.subTest('decoder limit reached: file skipped and logged'):
            self.logs.clear()
            self.write_bytes(CACHE / 'offline_sessions.json', DEEP_MARKER.encode())
            with decoder_limit():
                self.assertEqual(self.sessions(), [])
            self.assertTrue(any('RecursionError' in line for line in self.logs))

    def test_tc_ses_10_timestamp_variants_are_converted_to_utc(self):
        cases = {
            '2026-05-09T03:12:45Z': utc(2026, 5, 9, 3, 12, 45),
            '2026-05-09T10:12:45+07:00': utc(2026, 5, 9, 3, 12, 45),
            '2026-05-09T03:12:45.1234567Z': utc(2026, 5, 9, 3, 12, 45, 123456),
            '2026-05-09T03:12:45': utc(2026, 5, 9, 3, 12, 45),
        }
        self.write_sessions([session(sid=f'sid-{i}', updatedAt=v) for i, v in enumerate(cases)])
        self.assertEqual([r['Updated At'] for r in self.sessions()], list(cases.values()))


class ConversationTests(CopilotCase):
    def test_tc_conv_01_text_and_citations_are_reported(self):
        self.write_conv(SID_A, [
            message('m1', 'human', 'Question?'),
            message('m2', 'ai', created='2026-05-09T03:12:45Z', content=[
                {'type': 'text', 'text': 'Part one.'}, {'type': 'text', 'text': 'Part two.'},
                {'type': 'citation', 'title': 'Source A', 'url': 'https://example.com/a'},
                {'type': 'citation', 'url': 'https://example.com/b'},
                {'type': 'citation', 'title': 'Title only'}]),
        ])
        rows = self.conversations()
        self.assertEqual([r['Author'] for r in rows], ['human', 'ai'])
        ai = rows[1]
        self.assertEqual(ai['Message'], 'Part one.\nPart two.')
        self.assertEqual(ai['Citations'],
                         'Source A (https://example.com/a);\nhttps://example.com/b;\nTitle only')
        self.assertEqual(ai['Created At'], utc(2026, 5, 9, 3, 12, 45))
        self.assertEqual(ai['Conversation ID'], SID_A)

    def test_tc_conv_02_empty_file_is_skipped_and_other_files_still_read(self):
        self.write_bytes(CACHE / f'offline_conv_{SID_B}.json', b'')
        self.write_conv(SID_A, [message('m1', 'human', 'kept')])
        rows = self.conversations()
        self.assertEqual([r['Message'] for r in rows], ['kept'])
        self.assertTrue(any(SID_B in line for line in self.logs))

    def test_tc_conv_03_truncated_json_is_skipped_and_other_files_still_read(self):
        self.write_bytes(CACHE / f'offline_conv_{SID_B}.json',
                         b'{"conversationId": "x", "messages": [{"id": "m1", "auth')
        self.write_conv(SID_A, [message('m1', 'human', 'kept')])
        self.assertEqual([r['Message'] for r in self.conversations()], ['kept'])
        self.assertTrue(any('file not read' in line for line in self.logs))

    def test_tc_conv_04_missing_fields_and_odd_shapes_do_not_stop_the_file(self):
        self.write_json(CACHE / f'offline_conv_{SID_A}.json', {'conversationId': SID_A, 'messages': [
            {'id': 'm1'},                                        # no author, time, content
            message('m2', 'ai', content='plain string'),         # content not a list
            message('m3', 'ai', content=['x', None, {'type': 'text'}]),  # bad parts
            'not a message',
            message('m4', 'human', 'kept'),
        ]})
        rows = self.conversations()
        self.assertEqual([r['Message ID'] for r in rows], ['m1', 'm2', 'm3', 'm4'])
        self.assertIsNone(rows[0]['Created At'])
        self.assertEqual(rows[0]['Author'], '')
        self.assertEqual(rows[3]['Message'], 'kept')

    def test_tc_conv_05_unknown_part_type_keeps_the_message_row(self):
        self.write_conv(SID_A, [message('m1', 'ai', content=[{'type': 'image', 'url': 'x'}])])
        rows = self.conversations()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['Message'], '')
        self.assertEqual(rows[0]['Other Parts'], 'image 1')
        self.assertEqual(rows[0]['Other Part Details'], 'image: url=x')

    def test_tc_conv_06_missing_or_null_messages_skip_only_that_file(self):
        self.write_json(CACHE / f'offline_conv_{SID_A}.json', {'conversationId': SID_A})
        self.write_json(CACHE / f'offline_conv_{SID_B}.json',
                        {'conversationId': SID_B, 'messages': None})
        self.write_conv('c3c4d5e6-0000-4000-8000-000000000003', [message('m1', 'human', 'kept')])
        self.assertEqual([r['Message'] for r in self.conversations()], ['kept'])
        self.assertEqual(sum('no messages list' in line for line in self.logs), 2)

    def test_tc_conv_07_unicode_emoji_and_escapes_are_decoded_exactly(self):
        text = 'Halo 👋 — 日本語, العربية, Café, 👩🏽‍🚀, tab\tand\nnewline'
        self.write_conv(SID_A, [message('m1', 'human', text)])           # escaped \uXXXX form
        self.write_conv(SID_B, [message('m1', 'human', text)], ensure_ascii=False)  # raw UTF-8
        self.assertEqual([r['Message'] for r in self.conversations()], [text, text])

    def test_tc_conv_08_utf8_bom_is_accepted(self):
        payload = json.dumps({'conversationId': SID_A,
                              'messages': [message('m1', 'human', 'with BOM')]})
        self.write_bytes(CACHE / f'offline_conv_{SID_A}.json', b'\xef\xbb\xbf' + payload.encode())
        self.assertEqual([r['Message'] for r in self.conversations()], ['with BOM'])

    def test_tc_conv_09_invalid_utf8_file_is_skipped_and_logged(self):
        self.write_bytes(CACHE / f'offline_conv_{SID_B}.json', b'{"messages": ["\xff\xfe"]}')
        self.write_conv(SID_A, [message('m1', 'human', 'kept')])
        self.assertEqual([r['Message'] for r in self.conversations()], ['kept'])
        self.assertTrue(any(SID_B in line for line in self.logs))

    def test_tc_conv_10_session_list_gives_titles_but_no_message_rows(self):
        self.write_sessions([session(title='Trip plans')])
        self.write_conv(SID_A, [message('m1', 'human', 'kept')])
        self.write_json(CACHE / 'other.json', {'messages': [message('x', 'ai', 'not read')]})
        files = [self.root / CACHE / 'offline_sessions.json', self.root / CACHE / 'other.json',
                 self.root / CACHE / f'offline_conv_{SID_A}.json']
        rows = self.conversations(files)
        self.assertEqual([r['Message'] for r in rows], ['kept'])
        self.assertEqual(rows[0]['Conversation Title'], 'Trip plans')

    def test_tc_conv_11_each_message_carries_its_conversation_title(self):
        self.write_sessions([session(SID_A, title='Resep rendang 🍛'), session(SID_B, title=None)])
        self.write_conv(SID_A, [message('m1', 'human', 'a1'), message('m2', 'ai', 'a2')])
        self.write_conv(SID_B, [message('m1', 'human', 'b1')])
        titles = {r['Message']: r['Conversation Title'] for r in self.conversations()}
        self.assertEqual(titles, {'a1': 'Resep rendang 🍛', 'a2': 'Resep rendang 🍛', 'b1': ''})

    def test_tc_conv_12_non_text_parts_are_counted_with_prompt_and_url(self):
        self.write_conv(SID_A, [message('m1', 'ai', content=[
            {'type': 'text', 'text': 'Here is the picture.'},
            {'type': 'image', 'prompt': 'a red bicycle', 'url': 'https://example.com/i.png',
             'width': 512},
            {'type': 'card', 'data': {'title': 'Weather', 'link': {'url': 'https://example.com/w'}}},
            {'type': 'card', 'data': {'title': 'No links'}},
            {'type': 'citation', 'title': 'S', 'url': 'https://example.com/s'},
            {'title': 'no type'},
        ])])
        row = self.conversations()[0]
        self.assertEqual(row['Message'], 'Here is the picture.')
        self.assertEqual(row['Citations'], 'S (https://example.com/s)')
        self.assertEqual(row['Other Parts'], 'image 1; card 2; unknown 1')
        self.assertEqual(row['Other Part Details'].split(';\n'), [
            'image: prompt=a red bicycle', 'image: url=https://example.com/i.png',
            'card: data.link.url=https://example.com/w'])

    def test_tc_conv_14_title_joins_across_storage_views_of_one_user(self):
        sessions_dir = self.root / CACHE                                    # data/data/...
        conv_dir = self.root / Path('data', 'user', '0', 'com.microsoft.copilot',
                                    'files', 'offline_cache')               # same user 0
        user10_dir = self.root / Path('data', 'user', '10', 'com.microsoft.copilot',
                                      'files', 'offline_cache')            # another user
        mirror_dir = self.root / Path('data_mirror', 'data_ce', 'null', '0',
                                      'com.microsoft.copilot', 'files', 'offline_cache')
        for folder in (conv_dir, user10_dir, mirror_dir):
            folder.mkdir(parents=True)
        self.write_sessions([session(SID_A, title='User 0 title'), session(SID_B, title='B')])
        self.write_json(conv_dir.relative_to(self.root) / f'offline_conv_{SID_A}.json',
                        {'conversationId': SID_A, 'messages': [message('m1', 'human', 'u0')]})
        self.write_json(mirror_dir.relative_to(self.root) / f'offline_conv_{SID_B}.json',
                        {'conversationId': SID_B, 'messages': [message('m1', 'human', 'mirror')]})
        self.write_json(user10_dir.relative_to(self.root) / f'offline_conv_{SID_A}.json',
                        {'conversationId': SID_A, 'messages': [message('m1', 'human', 'u10')]})
        files = [sessions_dir / 'offline_sessions.json',
                 conv_dir / f'offline_conv_{SID_A}.json',
                 mirror_dir / f'offline_conv_{SID_B}.json',
                 user10_dir / f'offline_conv_{SID_A}.json']
        titles = {r['Message']: r['Conversation Title'] for r in self.conversations(files)}
        self.assertEqual(titles, {'u0': 'User 0 title', 'mirror': 'B', 'u10': ''})

    def test_tc_conv_15_too_deep_json_skips_only_that_file(self):
        self.write_conv(SID_A, [message('m1', 'human', 'kept')])
        with self.subTest('real deep nesting: nothing escapes, other file reported'):
            self.write_bytes(CACHE / f'offline_conv_{SID_B}.json',
                             ('{"messages": ' + TOO_DEEP + '}').encode())
            self.assertEqual([r['Message'] for r in self.conversations()], ['kept'])
        with self.subTest('decoder limit reached: only that file skipped and logged'):
            self.logs.clear()
            self.write_bytes(CACHE / f'offline_conv_{SID_B}.json', DEEP_MARKER.encode())
            with decoder_limit():
                self.assertEqual([r['Message'] for r in self.conversations()], ['kept'])
            self.assertTrue(any(SID_B in line and 'RecursionError' in line for line in self.logs))

    def test_tc_conv_13_a_second_user_keeps_its_own_titles(self):
        self.write_sessions([session(SID_A, title='User 0 title')])
        self.write_conv(SID_A, [message('m1', 'human', 'user 0')])
        other = Path('data', 'user', '10', 'com.microsoft.copilot', 'files', 'offline_cache')
        (self.root / other).mkdir(parents=True)
        self.write_json(other / 'offline_sessions.json',
                        {'sessions': [session(SID_A, title='User 10 title')]})
        self.write_json(other / f'offline_conv_{SID_A}.json',
                        {'conversationId': SID_A, 'messages': [message('m1', 'human', 'user 10')]})
        files = [self.root / CACHE / 'offline_sessions.json',
                 self.root / CACHE / f'offline_conv_{SID_A}.json',
                 self.root / other / 'offline_sessions.json',
                 self.root / other / f'offline_conv_{SID_A}.json']
        titles = {r['Message']: r['Conversation Title'] for r in self.conversations(files)}
        self.assertEqual(titles, {'user 0': 'User 0 title', 'user 10': 'User 10 title'})


class DeletedSessionTests(CopilotCase):
    """A session removed from the list in the app (aspect 5, MDT-RO-10 adapted).

    These cases test active files left behind after a delete, not recovery of deleted data.
    How the app cleans up after a delete has to be confirmed on a device.
    """

    def test_tc_del_01_conversation_file_left_after_session_deleted_is_still_reported(self):
        self.write_sessions([session(SID_A)])                     # SID_B no longer listed
        self.write_conv(SID_A, [message('m1', 'human', 'listed')])
        self.write_conv(SID_B, [message('m1', 'human', 'orphan')])
        listed = {r['Session ID'] for r in self.sessions()}
        conv_ids = {r['Conversation ID'] for r in self.conversations()}
        self.assertEqual(listed, {SID_A})
        self.assertEqual(conv_ids, {SID_A, SID_B})
        self.assertEqual(conv_ids - listed, {SID_B})              # examiner can find orphans
        orphan = [r for r in self.conversations() if r['Conversation ID'] == SID_B]
        self.assertEqual(orphan[0]['Conversation Title'], '')    # no title once unlisted

    def test_tc_del_02_session_listed_without_its_conversation_file(self):
        self.write_sessions([session(SID_A), session(SID_B)])
        self.write_conv(SID_A, [message('m1', 'human', 'only one file')])
        self.assertEqual(len(self.sessions()), 2)
        self.assertEqual({r['Conversation ID'] for r in self.conversations()}, {SID_A})

    def test_tc_del_03_conversation_emptied_by_the_app(self):
        self.write_sessions([session(SID_A)])
        self.write_conv(SID_A, [])
        self.assertEqual(len(self.sessions()), 1)
        self.assertEqual(self.conversations(), [])


class GeneralTests(CopilotCase):
    def populate(self):
        self.write_accounts([('acc-1', account(display_name='Ünïcødé 🙂'))])
        self.write_sessions([session(SID_A), session(SID_B, title='第二')])
        self.write_conv(SID_A, [message('m1', 'human', 'Hi 👋'), message('m2', 'ai', 'Hello')])
        self.write_conv(SID_B, [message('m1', 'human', 'second')])
        self.write_bytes(CACHE / 'offline_conv_broken.json', b'{"oops"')

    def all_files(self):
        return sorted(p for p in self.root.rglob('*') if p.is_file())

    def run_all(self):
        return (self.accounts(), self.sessions(), self.conversations())

    def test_tc_gen_01_source_files_are_not_modified(self):
        self.populate()
        before = {p: (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
                  for p in self.all_files()}
        self.run_all()
        after = {p: (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime_ns)
                 for p in self.all_files()}
        self.assertEqual(before, after)

    def test_tc_gen_02_output_is_the_same_on_every_run(self):
        self.populate()
        self.assertEqual(self.run_all(), self.run_all())

    def test_tc_gen_03_no_input_files_gives_no_rows(self):
        self.assertEqual(self.accounts([]), [])
        self.assertEqual(self.sessions([]), [])
        self.assertEqual(self.conversations([]), [])

    def test_tc_gen_04_every_row_names_the_file_it_came_from(self):
        self.populate()
        for row in self.conversations():
            path = self.root / row['Source File']
            self.assertTrue(path.name.endswith(f"{row['Conversation ID']}.json"))
            data = json.loads(path.read_text(encoding='utf-8'))
            self.assertIn(row['Message ID'], [m['id'] for m in data['messages']])

    def test_tc_gen_05_record_counts_match_the_source(self):
        self.populate()
        self.assertEqual(len(self.accounts()), 1)
        self.assertEqual(len(self.sessions()), 2)
        self.assertEqual(len(self.conversations()), 3)   # the broken file adds none



class PartDetailsTests(unittest.TestCase):
    # pylint: disable=protected-access
    def test_values_deeper_than_four_levels_are_listed(self):
        part = {'card': {'a': [{'b': {'c': {'url': 'https://example.com/deep'}}}]}}
        self.assertEqual(copilot._part_details(part), ['card.a.b.c.url=https://example.com/deep'])

    def test_a_list_of_strings_under_a_url_field_is_listed(self):
        part = {'card': {'urls': ['https://example.com/1', '', 'https://example.com/2'],
                         'tags': ['not a link']}}
        self.assertEqual(copilot._part_details(part),
                         ['card.urls=https://example.com/1', 'card.urls=https://example.com/2'])


class CfttMapTests(unittest.TestCase):
    def test_every_scenario_has_one_test_and_every_test_one_scenario(self):
        tests = {name for cls in CopilotCase.__subclasses__() for name in dir(cls)
                 if name.startswith('test_tc_')}
        ids = {'-'.join(name.split('_')[1:4]).upper() for name in tests}
        self.assertEqual(len(tests), len(ids))
        self.assertEqual(ids, set(CFTT_MAP))
        self.assertTrue(set(CFTT_MAP.values()) <= set(CFTT_ASPECTS))


if __name__ == '__main__':
    unittest.main()
