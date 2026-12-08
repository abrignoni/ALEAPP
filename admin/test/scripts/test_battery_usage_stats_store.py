"""Battery Usage Stats snapshots: field values from made-up .bus files, in text XML and in ABX.

The element and attribute names are the ones BatteryUsageStats writes; every value is invented.
One file has the Android 12 shape (no discharge_duration, no time_in_foreground_service) and
one the Android 15 shape (both present). The ABX copy is written by the small encoder in
reset_boot_setup_fixture.py, with string attributes.
"""
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
# pylint: disable=wrong-import-position
from scripts.artifacts import batteryUsageStatsStore as bus
from reset_boot_setup_fixture import AbxWriter

MS = 1767225600000  # 2026-01-01 00:00:00 UTC

ANDROID_12 = f'''<battery_usage_stats version="1" start_timestamp="{MS}" end_timestamp="{MS + 60000}"
 duration="60000" discharge_pct="3" discharge_lower="10.5" discharge_upper="12.5" battery_capacity="4000">
<aggregate scope="0" power="9.25"/><aggregate scope="1" power="7.0"/>
<uid uid="10100" highest_drain_package="com.example.app" time_in_foreground="1000"
 time_in_background="2000"/>
</battery_usage_stats>'''

ANDROID_15 = f'''<battery_usage_stats version="1" start_timestamp="{MS + 120000}" end_timestamp="{MS + 180000}"
 duration="60000" discharge_pct="1" discharge_lower="1" discharge_upper="2" discharge_duration="55000"
 battery_capacity="5000">
<aggregate scope="0" power="2.5"/>
<uid uid="1010100" highest_drain_package="com.example.other" time_in_foreground="10"
 time_in_background="20" time_in_foreground_service="30"/>
<uid uid="1000"/>
</battery_usage_stats>'''


def abx(text):
    """The ABX form of a text XML document with no text content."""
    writer = AbxWriter()

    def walk(element):
        writer.start(element.tag)
        for name, value in element.attrib.items():
            writer.attribute(name, value)
        for child in element:
            walk(child)
        writer.end(element.tag)

    walk(ET.fromstring(text))
    return bytes(writer.out)


class BatteryUsageStatsStoreTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        folder = self.root / 'data' / 'system' / 'battery-usage-stats'
        folder.mkdir(parents=True)
        (folder / f'{MS + 60000}.bus').write_text(ANDROID_12)
        (folder / f'{MS + 180000}.bus').write_bytes(abx(ANDROID_15))
        (folder / 'broken.bus').write_text('<battery_usage_stats')

    def tearDown(self):
        self.temp.cleanup()

    def run_artifact(self, function):
        files = sorted(str(path) for path in self.root.rglob('*.bus'))
        context = SimpleNamespace(get_files_found=lambda: files,
                                  get_relative_path=lambda p: str(Path(p).relative_to(self.root)))
        headers, rows, _source = function.__wrapped__(context)
        names = [header[0] if isinstance(header, tuple) else header for header in headers]
        self.assertTrue(all(len(row) == len(names) for row in rows))
        return [dict(zip(names, row)) for row in rows]

    def test_snapshots_in_both_shapes(self):
        rows = {row['Battery Capacity (mAh)']: row for row in self.run_artifact(bus.battery_usage_stats_snapshots)}
        self.assertEqual(sorted(rows), ['4000', '5000'])
        old, new = rows['4000'], rows['5000']
        self.assertEqual(old['Session Start'], datetime(2026, 1, 1, tzinfo=timezone.utc))
        self.assertEqual((old['Discharge Duration (ms)'], old['Device Consumed Power (mAh)'], old['UIDs Recorded']),
                         ('', '9.25', 1))
        self.assertEqual((new['Discharge Duration (ms)'], new['Device Consumed Power (mAh)'], new['UIDs Recorded']),
                         ('55000', '2.5', 2))
        self.assertNotIn('Source File', old)

    def test_apps_in_both_shapes(self):
        rows = {row['UID']: row for row in self.run_artifact(bus.battery_usage_stats_apps)}
        self.assertEqual((rows['10100']['Android User'], rows['10100']['Time in Foreground Service (ms)'],
                          rows['10100']['Time in Background (ms)']), (0, '', '2000'))
        self.assertEqual((rows['1010100']['Android User'], rows['1010100']['Highest Drain Process'],
                          rows['1010100']['Time in Foreground Service (ms)']), (10, 'com.example.other', '30'))
        self.assertEqual((rows['1000']['Highest Drain Process'], rows['1000']['Time in Foreground (ms)']), ('', ''))


if __name__ == '__main__':
    unittest.main()
