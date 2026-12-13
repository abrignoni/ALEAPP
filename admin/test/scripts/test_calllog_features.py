"""The calls features bit mask is kept as stored and its AOSP CallLog.Calls bits are named."""
import pathlib
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts.calllog import get_calllog, decode_features  # pylint: disable=wrong-import-position


def without_user(result):
    """The artifact's headers and rows with the Android User column taken out, and that column."""
    headers, rows, source = result
    index = headers.index('Android User')
    drop = lambda seq: tuple(seq[:index]) + tuple(seq[index + 1:])
    return drop(headers), [drop(row) for row in rows], source, [row[index] for row in rows]

CASES = [
    (0, 'None set'), (1, 'Video'), (2, 'Pulled Externally'), (4, 'HD'), (8, 'Wi-Fi'),
    (16, 'Assisted Dialing'), (32, 'RTT'), (64, 'VoLTE'), (12, 'HD, Wi-Fi'), (68, 'HD, VoLTE'),
    (76, 'HD, Wi-Fi, VoLTE'), (127, 'Video, Pulled Externally, HD, Wi-Fi, Assisted Dialing, RTT, VoLTE'),
    (128, 'Other bits 0x80'), (320, 'VoLTE, Other bits 0x100'), ('8', 'Wi-Fi'), (8.0, 'Wi-Fi'),
    (None, ''), (-1, ''), ('wifi', ''), (8.5, ''), ('', ''), (True, ''),
]


class CalllogFeaturesTest(unittest.TestCase):
    def test_decode(self):
        for value, expected in CASES:
            with self.subTest(value=value):
                self.assertEqual(decode_features(value), expected)

    def test_columns_keep_stored_value_beside_names(self):
        with tempfile.TemporaryDirectory() as root:
            path = pathlib.Path(root) / 'data/data/com.android.providers.contacts/databases/calllog.db'
            path.parent.mkdir(parents=True)
            con = sqlite3.connect(path)
            con.execute('CREATE TABLE calls(date,phone_account_address,number,type,duration,geocoded_location,'
                        'countryiso,_data,mime_type,transcription,deleted,features)')
            values = [value for value, _ in CASES]
            con.executemany('INSERT INTO calls VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',
                            [(1700000000000 + i, None, '+15551234567', 3, 0, None, 'US', None, None, None, 0, v)
                             for i, v in enumerate(values)])
            con.commit()
            stored = [row[0] for row in con.execute('SELECT features FROM calls ORDER BY rowid')]
            con.close()
            context = SimpleNamespace(get_files_found=lambda: [str(path)],
                                      get_relative_path=lambda p: str(pathlib.Path(p).relative_to(root)))
            headers, rows, _source, _users = without_user(get_calllog.__wrapped__(context))
            self.assertEqual(headers[7:9], ('Raw Call Features (as stored)', 'Call Features'))
            self.assertEqual(len(rows), len(CASES))
            self.assertEqual([row[7] for row in rows], stored)
            self.assertEqual([row[8] for row in rows], [decode_features(v) for v in stored])
            self.assertEqual(rows[10][8], 'HD, Wi-Fi, VoLTE')


if __name__ == '__main__':
    unittest.main()
