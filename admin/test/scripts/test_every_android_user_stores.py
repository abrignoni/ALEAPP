"""Native Downloads, Dahua DMSS and the app op accesses report every Android user."""
from pathlib import Path
import sqlite3
import tempfile
from types import SimpleNamespace
import unittest

from scripts.artifacts import discreteNative, dmss, downloads

DOWNLOAD_COLUMNS = ('lastmod', 'title', 'description', 'uri', '_data', 'hint', 'mimetype', 'notificationpackage',
                    'current_bytes', 'total_bytes', 'status', 'errorMsg', 'etag', 'is_visible_in_downloads_ui',
                    'deleted')


def database(root, relative, *statements):
    path = Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    for statement, *values in statements:
        con.execute(statement, values)
    con.commit()
    con.close()
    return path


def context(root, paths):
    return SimpleNamespace(get_files_found=lambda: [str(p) for p in paths],
                           get_relative_path=lambda p: str(Path(p).relative_to(root)))


class EveryAndroidUserTest(unittest.TestCase):
    def test_downloads_users_milliseconds_and_status(self):
        def rows_of(status, lastmod, saved):
            return (f"INSERT INTO downloads VALUES({','.join('?' * len(DOWNLOAD_COLUMNS))})", lastmod, 't', '', 'u',
                    saved, 'file:///asked', 'm', 'app', 1, 2, status, None, None, 1, 0)
        with tempfile.TemporaryDirectory() as root:
            table = f"CREATE TABLE downloads({','.join(DOWNLOAD_COLUMNS)})"
            inside = 'com.android.providers.downloads/databases/downloads.db'
            paths = [database(root, f'data/data/{inside}', (table,), rows_of(200, 1700000000123, '/saved')),
                     database(root, f'data/user/0/{inside}', (table,), rows_of(200, 1700000000123, '/saved')),
                     database(root, f'data/user/150/{inside}', (table,), rows_of(190, None, None),
                              rows_of(404, 0, None))]
            headers, rows, source = downloads.downloads.__wrapped__(context(root, paths))
        self.assertEqual(headers[-1], 'Android User')
        self.assertEqual([r[-1] for r in rows], ['0', '150', '150'])
        self.assertEqual(rows[0][0].isoformat(), '2023-11-14T22:13:20.123000+00:00')
        self.assertIsNone(rows[1][0])
        status, asked = headers.index('Status'), headers.index('Requested Path')
        self.assertEqual([r[status] for r in rows], ['SUCCESS (200)', 'PENDING (190)', 404])
        self.assertEqual([r[asked - 1:asked + 1] for r in rows],
                         [('/saved', 'file:///asked'), (None, 'file:///asked'), (None, 'file:///asked')])
        self.assertEqual(len(source.splitlines()), 2)

    def test_dmss_reads_both_users_and_both_iot_databases(self):
        with tempfile.TemporaryDirectory() as root:
            devices = ('CREATE TABLE devices(id, devicename, channelcount, uid, ip, port, username, password)',)
            channels = ('CREATE TABLE channels(did, num, name, isfavorite)',)
            paths = [database(root, f'data/user/{user}/com.mm.android.DMSS/databases/devicechannel.db', devices,
                              channels, ("INSERT INTO devices VALUES(1, ?, 4, 'u', 'i', 'p', 'n', 'w')", f'd{user}'),
                              ("INSERT INTO channels VALUES(1, 0, 'gate', '1')",)) for user in (0, 10)]
            headers, rows, source = dmss.get_dmss.__wrapped__(context(root, paths))
            self.assertEqual(len(headers), len(rows[0]))
            self.assertEqual(rows, [('d0', 0, 'gate', 'Yes', '0'), ('d10', 0, 'gate', 'Yes', '10')])
            self.assertEqual(len(source.splitlines()), 2)
            headers, rows, _ = dmss.get_dmss_info.__wrapped__(context(root, paths))
            self.assertEqual([r[-1] for r in rows], ['0', '10'])
            self.assertEqual(len(headers), len(rows[0]))
            other = database(root, 'data/data/com.mm.android.DMSS/databases/.db', ('CREATE TABLE x(y)',))
            headers, rows, source = dmss.get_dmss_sensors.__wrapped__(context(root, [other]))
            self.assertEqual((rows, source), ([], ''))

    def test_app_op_access_names_state_flag_and_user(self):
        xml = ('<h v="1"><u ui="1010123"><p pn="app.example"><o op="26"><a at="tag">'
               '<e nt="1700000000123" nd="2500" us="200" f="1" /><e nt="1700000000123" us="700" f="8" /></a></o>'
               '<o op="9999"><a><e nt="1700000000123" us="123456" f="1" /></a></o></p></u></h>')
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'data/system/appops/discrete/1700000000000tl'
            path.parent.mkdir(parents=True)
            path.write_text(xml, encoding='utf-8')
            headers, rows, _ = discreteNative.get_discreteNative.__wrapped__(context(root, [path]))
        self.assertEqual(len(headers), len(rows[0]))
        self.assertEqual(rows[0][1:], ('app.example', 'CAMERA', 'TOP', 2.5, 'SELF', 'tag', '10'))
        self.assertEqual(rows[1][3:6], ('CACHED', '', 'TRUSTED_PROXIED'))
        self.assertEqual(rows[2][2], '9999')
        self.assertIn('123456', str(rows[2][3]))


if __name__ == '__main__':
    unittest.main()
