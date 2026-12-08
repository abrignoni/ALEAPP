"""Job Scheduler persisted jobs: field values from made-up jobs files, in text XML and in ABX.

The element and attribute names are the ones JobStore writes; every value is invented. The ABX
copy is written by the small encoder in reset_boot_setup_fixture.py, with string attributes.
"""
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
# pylint: disable=wrong-import-position
from scripts.artifacts import jobStore as js
from reset_boot_setup_fixture import AbxWriter

MS = 1767225600000  # 2026-01-01 00:00:00 UTC

JOBS = f'''<?xml version="1.0" encoding="utf-8"?>
<job-info version="1">
<job jobid="7" package="com.example.app" class="com.example.app.SyncService"
     sourcePackageName="com.example.app" sourceUserId="0" uid="10100" namespace="ns"
     sourceTag="tag" lastSuccessfulRunTime="0" lastFailedRunTime="{MS}" cumulativeExecutionTime="42">
<constraints net-capabilities-csv="12,16" idle="true" charging="false" prefer-charging="true"
             prefer-battery-not-low="true"/>
<periodic period="900000" flex="300000" delay="{MS + 1000}" deadline="{MS + 2000}"/>
<extras>
<string name="account">example</string>
<int-array name="ids" num="2"><item value="1"/><item value="2"/></int-array>
<null name="empty"/>
<pbundle_as_map name="inner"><boolean name="flag" value="true"/></pbundle_as_map>
</extras>
<job-work-item><extras><string name="work">one</string></extras></job-work-item>
<job-work-item><extras><long name="count" value="3"/></extras></job-work-item>
</job>
<job jobid="8" package="android" class="com.android.Service" uid="1000">
<constraints/>
<one-off/>
</job>
</job-info>
'''


def abx(text):
    """The ABX form of a text XML document."""
    writer = AbxWriter()

    def walk(element):
        writer.start(element.tag)
        for name, value in element.attrib.items():
            writer.attribute(name, value)
        if element.text and element.text.strip():
            writer.out.append(0x20 | 4)  # TEXT token, string type
            writer._string(element.text)  # pylint: disable=protected-access
        for child in element:
            walk(child)
        writer.end(element.tag)

    walk(ET.fromstring(text.split('?>', 1)[1]))
    return bytes(writer.out)


class JobStoreTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def rows(self, data, name='jobs.xml'):
        path = self.root / name
        path.write_bytes(data)
        return js._file_rows(str(path))  # pylint: disable=protected-access

    def check(self, rows):
        self.assertEqual(len(rows), 2)
        first, second = rows[0], rows[1]
        utc = datetime(2026, 1, 1, tzinfo=timezone.utc)
        # A zero last-run time is shown blank; a set one as a time.
        self.assertEqual(first[0:4], ('', utc, utc + timedelta(seconds=1), utc + timedelta(seconds=2)))
        self.assertEqual(first[4:12], ('com.example.app', '0', '10100', 'com.example.app',
                                       'com.example.app.SyncService', '7', 'ns', 'tag'))
        self.assertEqual(first[12:17], ('Periodic', '900000', '300000',
                                        'network, idle, prefer-battery-not-low, prefer-charging', '42'))
        self.assertEqual(first[17].split('\n'), [
            'account = example', 'ids = [1, 2]', 'empty = null', 'inner.flag = true',
            'work item 1: work = one', 'work item 2: count = 3'])
        # A one-off job with no delay or deadline, and no source package: the job's package.
        self.assertEqual(second[0:4], ('', '', '', ''))
        self.assertEqual((second[4], second[12], second[13], second[15], second[17]),
                         ('android', 'One-off', '', '', ''))

    def test_text_xml(self):
        self.check(self.rows(JOBS.encode()))

    def test_abx(self):
        data = abx(JOBS)
        self.assertTrue(data.startswith(b'ABX\x00'))
        self.check(self.rows(data, 'jobs_10100.xml'))

    def test_a_bundle_nested_too_deep_is_named_only(self):
        inner = '<string name="leaf">x</string>'
        for level in range(js.MAX_DEPTH + 1):
            inner = f'<pbundle_as_map name="b{level}">{inner}</pbundle_as_map>'
        text = JOBS.replace('<null name="empty"/>', inner)
        lines = self.rows(text.encode())[0][17].split('\n')
        self.assertTrue(any(line.endswith('= (nested bundle not read)') for line in lines))
        self.assertFalse(any('leaf' in line for line in lines))

    def test_an_unreadable_file_gives_no_rows(self):
        self.assertIsNone(self.rows(b'<job-info><job'))


if __name__ == '__main__':
    unittest.main()
