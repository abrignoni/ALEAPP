"""Google Phone Call Notes and transcripts from synthetic fermat.db and fermat_files.

The tables are the ones the app creates, cut to the columns the artifact reads. Every value
is made up for the test.
"""
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

# pylint: disable=wrong-import-position
from scripts import blackboxprotobuf
from scripts.artifacts import callTranscription

BASE_MS = 1767225600000  # 2026-01-01 00:00:00 UTC
FILES = 'com.google.android.dialer/files'
RECORDED = f'/data/user/0/{FILES}/fermat_files'


class EvidenceContext:
    def __init__(self, root):
        self.root = root

    def get_files_found(self):
        return [str(path) for path in sorted(self.root.rglob('*')) if path.is_file()]

    def get_relative_path(self, path):
        return str(Path(path).relative_to(self.root)).replace('\\', '/')


def _transcript(entries):
    types = {'1': {'type': 'message', 'name': '', 'message_typedef': {
        '2': {'type': 'bytes', 'name': ''}, '3': {'type': 'int', 'name': ''}, '4': {'type': 'int', 'name': ''}}}}
    return bytes(blackboxprotobuf.encode_message(
        {'1': [{'2': text, '3': stamp, '4': side} for text, stamp, side in entries]}, types))


def _database(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.executescript(f'''
        CREATE TABLE fermat_data (createdTimestampMs INTEGER PRIMARY KEY, callId TEXT, callEndedTimestampMs INTEGER);
        CREATE TABLE fermat_summary_state (fermatDataCreatedTimestampMs INTEGER, summary TEXT, errorType TEXT);
        CREATE TABLE fermat_audio (fermatDataCreatedTimestampMs INTEGER, audioFilePath TEXT, audioSourceType TEXT,
            durationMs INTEGER);
        CREATE TABLE fermat_transcription_state (fermatDataCreatedTimestampMs INTEGER, transcriptionPath TEXT);
        INSERT INTO fermat_data VALUES ({BASE_MS}, 'call-1', {BASE_MS + 60000}), ({BASE_MS + 1000}, NULL, NULL);
        INSERT INTO fermat_summary_state VALUES ({BASE_MS}, 'Agreed to meet', NULL), ({BASE_MS}, NULL, 'error');
        INSERT INTO fermat_audio VALUES ({BASE_MS}, '{RECORDED}/one.wav', 'up link', 59500),
            ({BASE_MS}, '{RECORDED}/two.wav', 'down link', NULL), ({BASE_MS + 1000}, '{RECORDED}/gone.wav', 'up link', 1000);
        INSERT INTO fermat_transcription_state VALUES ({BASE_MS}, '{RECORDED}/one-transcription.pb');''')
    db.commit()
    db.close()


class CallNotesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()  # pylint: disable=consider-using-with
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def _run(self, function):
        headers, rows, source = function.__wrapped__(EvidenceContext(self.root))
        names = [header if isinstance(header, str) else header[0] for header in headers]
        for row in rows:
            self.assertEqual(len(names), len(row))
        return [dict(zip(names, row)) for row in rows], source

    def _write(self, relative, content):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def test_transcripts_with_one_and_several_entries(self):
        folder = f'data/data/{FILES}/fermat_files'
        self._write(f'{folder}/a-transcription.pb', _transcript([(b'Hello', BASE_MS, 3)]))
        self._write(f'{folder}/b-transcription.pb', _transcript([(b'Hi', BASE_MS, 2), (b'Yes', BASE_MS + 1000, 9), (b'Both', BASE_MS, 1)]))
        self._write(f'{folder}/c-transcription.pb', b'\x0a\xff')
        self._write(f'{folder}/e-transcription.pb', b'\x1d\x01')
        self._write(f'{folder}/d-duplex-logs.pb', b'\x0a\xff')
        rows, source = self._run(callTranscription.get_callTranscription)
        self.assertEqual([('Hello', 'Downlink (other party)'), ('Hi', 'Uplink (this phone)'), ('Yes', 9),
                          ('Both', 'Downlink and uplink')],
                         [(row['Transcript'], row['Side of Call']) for row in rows])
        self.assertEqual('2026-01-01T00:00:00+00:00', rows[0]['Timestamp'].isoformat())
        self.assertEqual(4, len(source.split('\n')))

    def test_empty_transcript(self):
        self._write(f'data/data/{FILES}/fermat_files/a-transcription.pb', b'')
        self.assertEqual([], self._run(callTranscription.get_callTranscription)[0])

    def test_a_differing_copy_adds_only_its_own_calls(self):
        for prefix in ('data/data', 'data/user/0'):
            _database(self.root / prefix / FILES / 'fermat.db')
        db = sqlite3.connect(self.root / 'data/user/0' / FILES / 'fermat.db')
        db.execute('INSERT INTO fermat_data VALUES (?, ?, NULL)', (BASE_MS + 9000, 'call-3'))
        db.commit()
        db.close()
        rows, _source = self._run(callTranscription.google_dialer_call_notes)
        self.assertEqual(['call-1', None, 'call-3'], [row['Call ID'] for row in rows])

    def test_a_damaged_database_does_not_stop_the_others(self):
        damaged = self.root / 'data/data' / FILES / 'fermat.db'
        _database(damaged)
        db = sqlite3.connect(damaged)
        db.executemany('INSERT INTO fermat_data VALUES (?, ?, NULL)',
                       [(BASE_MS + 5000 + number, f'damaged-{number}') for number in range(2000)])
        db.commit()
        db.close()
        content = damaged.read_bytes()
        damaged.write_bytes(content[:len(content) // 2] + b'\xff' * (len(content) - len(content) // 2))
        _database(self.root / 'data/user/10' / FILES / 'fermat.db')
        with patch.object(callTranscription, 'logfunc') as log:
            rows, _source = self._run(callTranscription.google_dialer_call_notes)
        self.assertEqual(['call-1', None], [row['Call ID'] for row in rows if row['Android User'] == '10'])
        self.assertTrue(any('only in part' in str(call) for call in log.call_args_list))

    def test_a_rollback_call_finds_the_live_recording(self):
        snapshot = self.root / 'data/misc_ce/10/rollback/77' / FILES
        _database(snapshot / 'fermat.db')
        for prefix in ('data/user/10', 'data/misc_ce/10/rollback/77'):
            self._write(f'{prefix}/{FILES}/fermat_files/one.wav', b'one')
        with patch.object(callTranscription, 'check_in_media', side_effect=lambda path, name: f'ref:{name}'):
            rows, _source = self._run(callTranscription.google_dialer_call_notes)
        self.assertEqual([('call-1', 'ref:one.wav'), (None, '')], [(row['Call ID'], row['Recording']) for row in rows])

    def test_live_and_rollback_calls_keep_their_own_recording(self):
        for prefix, audio in (('data/user/10', b'live'), ('data/misc_ce/10/rollback/77', b'before the update')):
            _database(self.root / prefix / FILES / 'fermat.db')
            self._write(f'{prefix}/{FILES}/fermat_files/one.wav', audio)
            self._write(f'{prefix}/{FILES}/fermat_files/left.wav', audio)
        db = sqlite3.connect(self.root / 'data/user/10' / FILES / 'fermat.db')
        db.execute('DELETE FROM fermat_data WHERE callId IS NULL')
        db.commit()
        db.close()
        with patch.object(callTranscription, 'check_in_media',
                          side_effect=lambda path, name: f'{name}: {Path(path).read_bytes().decode()}'):
            rows, _source = self._run(callTranscription.google_dialer_call_notes)
        self.assertEqual(
            [(None, '', ''), (None, '', 'left.wav: before the update'), (None, '10', 'left.wav: live'),
             ('call-1', '', 'one.wav: before the update'), ('call-1', '10', 'one.wav: live')],
            sorted(((row['Call ID'], row['Android User'], row['Recording']) for row in rows),
                   key=lambda row: (row[0] or '', *row[1:])))

    def test_recordings_no_record_names(self):
        self._write(f'data/data/{FILES}/fermat_files/left.wav', b'left')
        self._write(f'data/user/0/{FILES}/fermat_files/left.wav', b'left, longer')
        self._write(f'data/data/{FILES}/fermat_files/left-transcription.pb', b'')
        with patch.object(callTranscription, 'check_in_media', side_effect=lambda path, name: f'ref:{name}'):
            rows, source = self._run(callTranscription.google_dialer_call_notes)
        self.assertEqual([('', 'ref:left.wav', 'left.wav', '0')] * 2, [
            (row['Call Created (record key)'], row['Recording'], row['Audio Files'], row['Android User'])
            for row in rows])
        self.assertEqual(2, len(source.split('\n')))

    def test_call_notes_and_recordings_stay_with_their_user(self):
        for prefix in ('data/data', 'data/user/10'):
            _database(self.root / prefix / FILES / 'fermat.db')
        shutil.copytree(self.root / 'data/data', self.root / 'data/user/0')
        self._write(f'data/data/{FILES}/fermat_files/one.wav', b'one')
        self._write(f'data/data/{FILES}/fermat_files/two.wav', b'two')
        with patch.object(callTranscription, 'check_in_media', side_effect=lambda path, name: f'ref:{name}'):
            rows, _source = self._run(callTranscription.google_dialer_call_notes)
        self.assertEqual(4, len(rows))
        first, second = [row for row in rows if row['Android User'] == '0']
        self.assertEqual(['ref:one.wav', 'ref:two.wav'], first['Recording'])
        self.assertEqual('Agreed to meet', first['Summary'])
        self.assertEqual(f'{RECORDED}/one.wav (up link, 59.5 s)\n{RECORDED}/two.wav (down link)', first['Audio Files'])
        self.assertEqual(f'{RECORDED}/one-transcription.pb', first['Transcript Files'])
        self.assertEqual('2026-01-01T00:01:00+00:00', first['Call Ended'].isoformat())
        self.assertEqual(('', '', None), (second['Recording'], second['Call Ended'], second['Call ID']))
        self.assertEqual({''}, {row['Recording'] for row in rows if row['Android User'] == '10'})


if __name__ == '__main__':
    unittest.main()
