"""googleHome reads every home record, and wearOS names a paired watch only from the companion app."""

import os
import struct
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

# pylint: disable=wrong-import-position
from scripts.artifacts import googleHome, wearOS

HOME = "data/data/com.google.android.apps.chromecast.app/files/home_graph_dGVzdA.proto"
WEAR = "data/data/com.google.android.wearable.app/shared_prefs/"
GMS = "data/data/com.google.android.gms/shared_prefs/wearable.xml"


def _field(number, payload):
    """One length-delimited protobuf field; the constructed values stay under 128 bytes."""
    return bytes([number << 3 | 2, len(payload)]) + payload


def _home(home_id, name):
    coordinates = b"\x09" + struct.pack("<d", 1.5) + b"\x11" + struct.pack("<d", -2.5)
    return _field(2, _field(1, home_id) + _field(2, name) + _field(3, _field(1, b"1 Test St") + _field(2, coordinates)))


class _Context:
    def __init__(self, root):
        self.root = root

    def get_files_found(self):
        return [str(p) for p in sorted(Path(self.root).rglob("*")) if p.is_file()]

    def get_relative_path(self, path):
        return os.path.relpath(path, self.root).replace("\\", "/")


class GoogleHomeWearOsTest(unittest.TestCase):

    def setUp(self):
        self.sources = []

    def _run(self, function, files):
        with tempfile.TemporaryDirectory() as root, mock.patch.object(googleHome, "logfunc"), \
                mock.patch.object(wearOS, "logfunc"):
            for name, content in files.items():
                path = Path(root, name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
            headers, rows, sources = getattr(function, "__wrapped__", function)(_Context(root))
            names = [h[0] if isinstance(h, tuple) else h for h in headers]
            self.assertNotIn(root, repr(rows))
            self.sources = [os.path.relpath(s, root).replace("\\", "/") for s in sources.split("\n") if s]
            return [dict(zip(names, row, strict=True)) for row in rows]

    def test_one_home(self):
        rows = self._run(googleHome.googleHomeInfo, {HOME: _home(b"id-1", b"First")})
        self.assertEqual([(r["Account"], r["Home Name"], r["Latitude"], r["Longitude"]) for r in rows],
                         [("test", "First", 1.5, -2.5)])

    def test_two_homes_give_two_rows(self):
        rows = self._run(googleHome.googleHomeInfo, {HOME: _home(b"id-1", b"First") + _home(b"id-2", b"Second")})
        self.assertEqual([r["Home Name"] for r in rows], ["First", "Second"])

    def test_second_android_user_adds_a_row_and_a_storage_view_does_not(self):
        content = _home(b"id-1", b"First")
        rows = self._run(googleHome.googleHomeInfo, {
            HOME: content, HOME.replace("data/data", "data/user/0"): content,
            HOME.replace("data/data", "data/user/10"): _home(b"id-2", b"Second")})
        self.assertEqual([(r["Home Name"], r["Android User"]) for r in rows], [("First", "0"), ("Second", "10")])

    def test_file_without_a_home_is_still_a_source(self):
        rows = self._run(googleHome.googleHomeInfo, {HOME: _field(4, b"kitchen")})
        self.assertEqual((rows, self.sources), ([], [HOME]))

    def test_owner_is_not_shown_as_the_account(self):
        home = _field(2, _field(1, b"id-1") + _field(2, b"First") + _field(4, _field(1, b"owner")))
        rows = self._run(googleHome.googleHomeInfo, {HOME.replace("dGVzdA", "_w"): home})
        self.assertEqual([(r["Account"], r["Home Name"]) for r in rows], [("", "First")])

    def test_malformed_file_name_leaves_the_account_blank(self):
        prefs = (b'<map><string name="current_home_id_test">id-1</string>'
                 b'<long name="home_graph_last_refreshed_test" value="1644466265000" /></map>')
        rows = self._run(googleHome.googleHomeInfo, {
            HOME.replace("dGVzdA", "dGVz....dA"): _home(b"id-1", b"First"),
            "data/data/com.google.android.apps.chromecast.app/shared_prefs/"
            "com.google.android.apps.chromecast.app_preferences.xml": prefs})
        self.assertEqual([(r["Account"], r["Selected Home"], r["Home Graph Last Refreshed"]) for r in rows],
                         [("", "", "")])

    def test_selected_home_needs_both_identifiers(self):
        self.assertEqual([googleHome._selected(s, h)  # pylint: disable=protected-access
                          for s, h in (("id-1", "id-1"), ("id-2", "id-1"), ("id-1", ""), ("", "id-1"), (None, "id-1"))],
                         ["Yes", "No", "", "", ""])

    def test_sync_flags_map_only_true_and_false(self):
        rows = self._run(wearOS.wearOSPairedWatch, {
            WEAR + "com.google.android.wearable.app_preferences.xml":
                b'<map><string name="PREF_CURRENT_DEVICE_ADDRESS">00:00:00:00:00:01</string></map>',
            WEAR + "cloud_sync_settings.xml": b'<map><string name="cloud_sync_toggle_status">false</string></map>',
            WEAR + "watch_cloud_sync_status.xml":
                b'<map><string name="paired_watch_supports_cloud_sync">2</string></map>'})
        self.assertEqual([(r["Cloud Sync Toggle Status"], r["Paired Watch Supports Cloud Sync"]) for r in rows],
                         [("No", "2")])

    def test_play_services_alone_is_not_a_paired_watch(self):
        rows = self._run(wearOS.wearOSPairedWatch, {GMS: b'<map><int name="node_is_enrolled:abcd" value="2" /></map>'})
        self.assertEqual(rows, [])

    def test_companion_app_names_the_watch(self):
        rows = self._run(wearOS.wearOSPairedWatch, {
            WEAR + "com.google.android.wearable.app_preferences.xml":
                b'<map><string name="adb_hub_target">Test Watch</string>'
                b'<string name="PREF_CURRENT_DEVICE_ADDRESS">00:00:00:00:00:01</string></map>'})
        self.assertEqual([(r["Watch Name"], r["Watch Address"]) for r in rows], [("Test Watch", "00:00:00:00:00:01")])


if __name__ == "__main__":
    unittest.main()
