import json
import random
import subprocess
import sys
import time
import unittest
from datetime import datetime

from kit import cron, csvlite, duration, globs, semver


class Semver(unittest.TestCase):
    def test_order(self):
        order = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11",
                 "1.0.0-rc.1", "1.0.0", "1.0.1", "1.2.0", "1.10.0", "2.0.0"]
        for i, a in enumerate(order):
            for j, b in enumerate(order):
                self.assertEqual(semver.compare(a, b), (i > j) - (i < j), (a, b))
        self.assertEqual(semver.compare("1.0.0+a", "1.0.0+b"), 0)

    def test_invalid(self):
        for s in ["1.0", "01.0.0", "1.0.0-01", "1.0.0-", "1.0.0-a..b", "v1.0.0", "", "1.0.0+", "1.0.0\n", "1.0.0-é"]:
            self.assertRaises(ValueError, semver.parse, s)
        semver.parse("1.0.0-0a.00b")

    def test_ranges(self):
        yes = [("1.9.9", "^1.2.3"), ("0.2.9", "^0.2.3"), ("0.0.3", "^0.0.3"), ("1.2.9", "~1.2.3"), ("1.2.3", "1.2.3"),
               ("1.5.0", ">=1.2.0 <2.0.0"), ("1.2.3-beta.2", ">=1.2.3-beta.1"), ("1.2.3-beta.2", "^1.2.3-beta.1")]
        no = [("2.0.0", "^1.2.3"), ("0.3.0", "^0.2.3"), ("0.0.4", "^0.0.3"), ("1.3.0", "~1.2.3"), ("1.2.2", "^1.2.3"),
              ("2.0.0-alpha", "^1.2.3"), ("1.5.0-beta", ">=1.2.0 <2.0.0"), ("1.2.4-beta", ">=1.2.3-beta.1")]
        for v, r in yes:
            self.assertIs(semver.satisfies(v, r), True, (v, r))
        for v, r in no:
            self.assertIs(semver.satisfies(v, r), False, (v, r))
        for r in ["", "^", ">>1.0.0", "1.x"]:
            self.assertRaises(ValueError, semver.satisfies, "1.0.0", r)


class Csv(unittest.TestCase):
    def test_loads(self):
        f = csvlite.loads
        self.assertEqual(f(""), [])
        self.assertEqual(f('a,"b,""c""\nd",\r\n,\n'), [["a", 'b,"c"\nd', ""], ["", ""]])
        self.assertEqual(f("a\n\nb"), [["a"], [""], ["b"]])
        for bad in ['a"b', '"a"b', '"a', '"a" ,b']:
            self.assertRaises(ValueError, f, bad)

    def test_round_trip(self):
        rng = random.Random(2)
        for _ in range(2000):
            rows = [["".join(rng.choice('a,"\n\r é') for _ in range(rng.randint(0, 4))) for _ in range(rng.randint(1, 3))]
                    for _ in range(rng.randint(0, 3))]
            self.assertEqual(csvlite.loads(csvlite.dumps(rows)), rows)
        self.assertEqual(csvlite.dumps([["a", "b c"]]), "a,b c\r\n")


class Cron(unittest.TestCase):
    def test_next(self):
        d = datetime
        for expr, after, want in [
            ("*/15 * * * *", d(2026, 1, 1, 0, 0, 30), d(2026, 1, 1, 0, 15)),
            ("0 0 * * *", d(2026, 1, 1), d(2026, 1, 2)),
            ("0 12 29 2 *", d(2026, 1, 1), d(2028, 2, 29, 12)),
            ("0 0 13 * 5", d(2026, 2, 1), d(2026, 2, 6)),
            ("0 0 */2 * 1", d(2026, 6, 1, 1), d(2026, 6, 15)),
            ("0 0 * * 7", d(2026, 6, 1), d(2026, 6, 7)),
            ("0 0 * * 5-7", d(2026, 6, 7), d(2026, 6, 12)),
            ("5,10-20/5 3 * * *", d(2026, 6, 1, 3, 10), d(2026, 6, 1, 3, 15)),
            ("59 23 31 12 *", d(2026, 12, 31, 23, 59), d(2027, 12, 31, 23, 59)),
        ]:
            self.assertEqual(cron.next_run(expr, after), want, expr)

    def test_invalid(self):
        for e in ["* * * *", "60 * * * *", "* 24 * * *", "* * 0 * *", "* * * 13 *", "* * * * 8", "*/0 * * * *",
                  "5-1 * * * *", "a * * * *", "", "1, * * * *", "0 0 31 2 *", "-1 * * * *"]:
            t = time.time()
            self.assertRaises(ValueError, cron.next_run, e, datetime(2026, 1, 1))
            self.assertLess(time.time() - t, 20)


class Globs(unittest.TestCase):
    def test_match(self):
        yes = [("*.py", "a.py"), ("**/*.py", "a.py"), ("**/*.py", "x/y/a.py"), ("a/**", "a/b/c"), ("a/**/b", "a/b"),
               ("a?c", "abc"), ("[a-c]x", "bx"), ("[!a]x", "bx"), ("{a,b{c,d}}.t", "bd.t"), (r"\*", "*"), ("a.b", "a.b"),
               ("{a,}x", "x"), (r"\{a,b}", "{a,b}"), ("**", "a/b"), ("{a/b,c}/d", "a/b/d")]
        no = [("*.py", "x/a.py"), ("a?c", "a/c"), ("[!a]", "/"), ("a.b", "axb"), ("a/**/b", "ab"), ("a", "A"),
              ("*", "a\nb/c"), ("[!a]x", "ax"), ("a", "a\n")]
        for p, s in yes:
            self.assertTrue(globs.match(p, s), (p, s))
        for p, s in no:
            self.assertFalse(globs.match(p, s), (p, s))
        for p in ["[a", "{a,b", "a{b{c}"]:
            self.assertRaises(ValueError, globs.match, p, "a")

    def test_fast(self):
        t = time.time()
        self.assertFalse(globs.match("**/a/" * 12 + "b", "/".join("a" * 60)))
        self.assertFalse(globs.match("*a" * 14 + "b", "a" * 60))
        self.assertLess(time.time() - t, 3)


class Duration(unittest.TestCase):
    def test_all(self):
        self.assertEqual(duration.parse(" 1w2d3h4m5s "), 788645)
        self.assertEqual([duration.fmt(n) for n in (90, 0, -60, 604800, 90061)], ["1m30s", "0s", "-1m", "1w", "1d1h1m1s"])
        for n in range(-100000, 100000, 977):
            self.assertEqual(duration.parse(duration.fmt(n)), n)
        for bad in ["", "-", "5", "5x", "1s1m", "1m1m", "1 m", "1.5h", "--5m", "+5m", "٥m"]:
            self.assertRaises(ValueError, duration.parse, bad)


class Cli(unittest.TestCase):
    def run_(self, *a, data=""):
        r = subprocess.run([sys.executable, "-m", "kit", *a], input=data, capture_output=True, text=True)
        return r.returncode, r.stdout.strip(), r.stderr.strip()

    def test_ok(self):
        self.assertEqual(self.run_("semver", "1.0.0", "2.0.0"), (0, "-1", ""))
        self.assertEqual(self.run_("satisfies", "1.0.0", "^1.0.0"), (0, "true", ""))
        self.assertEqual(self.run_("glob", "*.py", "a/b.py"), (0, "false", ""))
        self.assertEqual(json.loads(self.run_("csv", data='a,"b"\r\n')[1]), [["a", "b"]])
        self.assertEqual(self.run_("cron", "0 0 * * *", "2026-01-01T05:00"), (0, "2026-01-02T00:00", ""))
        self.assertEqual(self.run_("duration", "--", "-5m"), (0, "-300", ""))

    def test_errors(self):
        for a in (["semver", "1", "2"], [], ["nope"], ["semver", "1.0.0"], ["cron", "* * * * *", "soon"]):
            code, out, err = self.run_(*a)
            self.assertEqual((code, out), (2, ""), a)
            self.assertEqual(len(err.splitlines()), 1, (a, err))
