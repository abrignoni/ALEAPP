"""Local times where Python finds no time zone list, as on Windows, which has none of its own."""
# pylint: disable=protected-access
import datetime
import sys
import unittest
import zoneinfo
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT))

from scripts.artifacts import rema_1000, samsungHealthCache  # noqa: E402

SUMMER = 1782871200000  # 2026-07-01 02:00:00 UTC
WINTER = 1798423200000  # 2026-12-28 02:00:00 UTC


class NoSystemTimeZones(unittest.TestCase):
    def setUp(self):
        saved = zoneinfo.TZPATH
        zoneinfo.reset_tzpath(to=())
        self.addCleanup(zoneinfo.reset_tzpath, saved)
        hidden = mock.patch.dict(sys.modules, {'tzdata': None})
        hidden.start()
        self.addCleanup(hidden.stop)
        zoneinfo.ZoneInfo.clear_cache()
        with self.assertRaises(zoneinfo.ZoneInfoNotFoundError):
            zoneinfo.ZoneInfo('Europe/Copenhagen')

    def test_samsung_health_day(self):
        self.assertEqual(samsungHealthCache._local_day(SUMMER, 'America/New_York'),
                         datetime.date(2026, 6, 30))
        self.assertEqual(samsungHealthCache._local_day(SUMMER, 'Asia/Seoul'), datetime.date(2026, 7, 1))
        with mock.patch.object(samsungHealthCache, 'logfunc') as log:
            self.assertEqual(samsungHealthCache._local_day(SUMMER, 'No/Such_Zone'), '')
        log.assert_called_once()

    def test_rema_receipt_time_in_summer_and_winter(self):
        receipts = [(when, 'card', 1050, 'A;STORE;TOWN;milk', '1000', 'Visa', '1234')
                    for when in (SUMMER, WINTER)]
        context = mock.Mock(get_files_found=lambda: ['receipts.db'])
        with mock.patch.object(rema_1000, 'get_sqlite_db_records', side_effect=[[('milk',)], receipts]):
            _headers, rows, _source = rema_1000.rema1000_receipt_prettified.__wrapped__(context)
        self.assertEqual([row[0] for row in rows], ['2026-07-01 04:00:00', '2026-12-28 03:00:00'])


if __name__ == '__main__':
    unittest.main()
