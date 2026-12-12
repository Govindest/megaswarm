import unittest
from datetime import date, datetime, timezone

from shop.report import weekly


class ReportTest(unittest.TestCase):
    def test_noon_sale(self):
        ts = datetime(2026, 6, 1, 12, tzinfo=timezone.utc).timestamp()
        self.assertEqual(weekly([(ts, 1250)], date(2026, 6, 3))[0], "Mon 2026-06-01: 12.50")
