import json
import multiprocessing
import os
import subprocess
import sys
import tempfile
import unittest

from jobq.store import Store
from jobq.worker import run_once


def drain(path, q):
    s, got = Store(path), []
    while True:
        j = s.claim(100.0, lease=1000)
        if j is None:
            break
        got.append(j["id"])
        s.finish(j["id"], j["token"], 100.0)
    q.put(got)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "q.db")
        self.s = Store(self.path)

    def tearDown(self):
        self.tmp.cleanup()


class StoreTest(Base):
    def test_order_and_due(self):
        s = self.s
        a, b, c = s.enqueue("k", 1, 10), s.enqueue("k", 2, 10, run_at=5), s.enqueue("k", 3, 10, run_at=50)
        self.assertEqual([s.claim(10)["id"], s.claim(10)["id"], s.claim(49.9)], [b, a, None])
        j = s.claim(50)
        self.assertEqual((j["id"], j["payload"], j["state"], j["attempts"]), (c, 3, "running", 1))

    def test_payload_round_trip_and_persistence(self):
        p = {"a": [1, None, True, "é\n"], "b": 1.5}
        i = self.s.enqueue("k", p, 1)
        self.assertEqual(Store(self.path).get(i)["payload"], p)
        self.assertIsNone(self.s.get(999))

    def test_backoff_then_dead_then_retry(self):
        s, i = self.s, self.s.enqueue("k", None, 0, max_attempts=2)
        j = s.claim(0)
        self.assertIs(s.fail(i, j["token"], "boom", 100), True)
        g = s.get(i)
        self.assertEqual((g["state"], g["run_at"], g["error"], g["attempts"]), ("queued", 120, "boom", 1))
        self.assertIsNone(s.claim(119))
        j = s.claim(120)
        s.fail(i, j["token"], "again", 120)
        self.assertEqual(s.get(i)["state"], "dead")
        self.assertIs(s.retry(i, 500), True)
        g = s.get(i)
        self.assertEqual((g["state"], g["attempts"], g["error"], g["run_at"]), ("queued", 0, None, 500))
        self.assertIs(s.retry(i, 500), False)
        self.assertIs(s.retry(999, 500), False)

    def test_lease_and_stale_token(self):
        s, i = self.s, self.s.enqueue("k", None, 0, max_attempts=2)
        old = s.claim(0, lease=10)
        self.assertIsNone(s.claim(9.9))
        new = s.claim(10, lease=10)
        self.assertEqual((new["id"], new["attempts"]), (i, 2))
        self.assertNotEqual(old["token"], new["token"])
        self.assertIs(s.finish(i, old["token"], 11), False)
        self.assertIs(s.fail(i, old["token"], "x", 11), False)
        self.assertEqual(s.get(i)["state"], "running")
        self.assertIsNone(s.claim(20))
        g = s.get(i)
        self.assertEqual((g["state"], g["error"]), ("dead", "lease expired"))
        self.assertIs(s.finish(i, new["token"], 21), False)

    def test_dead_lease_does_not_hide_next_job(self):
        s = self.s
        s.enqueue("k", 1, 0, max_attempts=1)
        s.claim(0, lease=1)
        b = s.enqueue("k", 2, 0)
        self.assertEqual(s.claim(5)["id"], b)

    def test_expired_keeps_order(self):
        s = self.s
        a, b = s.enqueue("k", 1, 0, run_at=0), s.enqueue("k", 2, 0, run_at=1)
        s.claim(0, lease=5)
        self.assertEqual(s.claim(10)["id"], a)
        self.assertEqual(s.claim(10)["id"], b)

    def test_keys(self):
        s = self.s
        a = s.enqueue("k", 1, 0, key="x", max_attempts=1)
        self.assertEqual(s.enqueue("k", 2, 0, key="x"), a)
        j = s.claim(0)
        self.assertEqual(s.enqueue("k", 2, 0, key="x"), a)
        s.fail(a, j["token"], "e", 0)
        b = s.enqueue("k", 3, 0, key="x")
        self.assertNotEqual(a, b)
        self.assertIs(s.retry(a, 1), False)
        j = s.claim(0)
        s.finish(b, j["token"], 0)
        self.assertIs(s.retry(a, 1), True)

    def test_stats_and_errors(self):
        self.assertEqual(self.s.stats(), {"queued": 0, "running": 0, "done": 0, "dead": 0})
        self.assertRaises(ValueError, self.s.enqueue, "", 1, 0)
        self.assertRaises(ValueError, self.s.enqueue, "k", 1, 0, max_attempts=0)

    def test_many_processes(self):
        ids = [self.s.enqueue("k", n, 0) for n in range(120)]
        ctx = multiprocessing.get_context("spawn")
        q = ctx.Queue()
        ps = [ctx.Process(target=drain, args=(self.path, q)) for _ in range(5)]
        [p.start() for p in ps]
        got = sum((q.get(timeout=60) for _ in ps), [])
        [p.join() for p in ps]
        self.assertEqual(sorted(got), ids)
        self.assertEqual(self.s.stats()["done"], 120)


class WorkerTest(Base):
    def test_paths(self):
        s, seen = self.s, []
        self.assertIs(run_once(s, {}, 0), False)
        a = s.enqueue("ok", [1], 0)
        self.assertIs(run_once(s, {"ok": seen.append}, 0), True)
        self.assertEqual((seen, s.get(a)["state"]), ([[1]], "done"))

        def bad(_):
            raise KeyError("z")
        b = s.enqueue("bad", None, 0)
        self.assertIs(run_once(s, {"bad": bad}, 0), True)
        self.assertEqual(s.get(b)["error"], "KeyError: 'z'")
        c = s.enqueue("what", None, 0)
        run_once(s, {}, 0)
        self.assertEqual(s.get(c)["error"], "no handler: what")

        def stop(_):
            raise KeyboardInterrupt
        s.enqueue("stop", None, 0)
        self.assertRaises(KeyboardInterrupt, run_once, s, {"stop": stop}, 0)


class CliTest(Base):
    def run_(self, *a):
        r = subprocess.run([sys.executable, "-m", "jobq", "--db", self.path, *a], capture_output=True, text=True)
        return r.returncode, r.stdout.strip(), r.stderr.strip()

    def test_cli(self):
        code, i, _ = self.run_("add", "mail", '{"to": "a"}', "--key", "k", "--max-attempts", "1", "--delay", "0")
        self.assertEqual(code, 0)
        shown = json.loads(self.run_("show", i)[1])
        self.assertEqual((shown["payload"], shown["key"], shown["max_attempts"]), ({"to": "a"}, "k", 1))
        self.assertNotIn("token", shown)
        self.assertEqual(json.loads(self.run_("stats")[1])["queued"], 1)
        for bad in (["add", "m", "{"], ["show", "99"], ["retry", "99"], ["retry", i]):
            code, out, err = self.run_(*bad)
            self.assertEqual((code, out, len(err.splitlines())), (1, "", 1), bad)
        self.s.fail(int(i), self.s.claim(1e12)["token"], "x", 1e12)
        self.assertEqual(self.run_("retry", i)[:2], (0, "ok"))
