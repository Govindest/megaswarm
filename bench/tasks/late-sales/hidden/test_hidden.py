import unittest
from datetime import date, datetime, timedelta, timezone

from shop.days import local_day
from shop.report import week_total, weekly


def at(offset, *a):
    return datetime(*a, tzinfo=timezone(timedelta(minutes=offset))).timestamp()


class Hidden(unittest.TestCase):
    def test_local_day(self):
        for off in (-480, -210, 0, 330, 840):
            for h, m in ((0, 0), (12, 0), (23, 59)):
                self.assertEqual(local_day(at(off, 2026, 6, 1, h, m), off), date(2026, 6, 1))

    def test_every_evening_lands_on_its_line(self):
        for off in (-480, 0, 600):
            sales = [(at(off, 2026, 6, d, 23, 30), d * 100) for d in range(1, 8)]
            got = weekly(sales, date(2026, 6, 3), off)
            self.assertEqual([x.split(": ")[1] for x in got], [f"{d}.00" for d in range(1, 8)])

    def test_sunday_and_neighbours(self):
        s = [(at(0, 2026, 6, 7, 12), 500), (at(0, 2026, 6, 8, 0), 700), (at(0, 2026, 5, 31, 23), 900)]
        got = weekly(s, date(2026, 6, 7))
        self.assertEqual((len(got), got[-1], got[0]), (7, "Sun 2026-06-07: 5.00", "Mon 2026-06-01: 0.00"))

    def test_total_matches_lines(self):
        s = [(at(-300, 2026, 6, d, 22), 111) for d in range(1, 10)]
        self.assertEqual(week_total(s, date(2026, 6, 2), -300), 777)
