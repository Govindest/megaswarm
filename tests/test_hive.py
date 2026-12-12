import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HIVE = Path(__file__).resolve().parent.parent / "skills/hivemind/scripts/hive.py"


class Hive(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q"], cwd=self.d, check=True)
        (self.d / "a.py").write_text("1")

    def tearDown(self):
        self.tmp.cleanup()

    def run_(self, *a, ok=True, cwd=None):
        r = subprocess.run([sys.executable, HIVE, *a], cwd=cwd or self.d, capture_output=True, text=True)
        self.assertEqual(ok, r.returncode == 0, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def test_notes_go_stale_when_their_file_changes(self):
        self.run_("add", "decision", "cents", "--why", "drift", "--file", "a.py")
        self.assertNotIn("STALE", self.run_("show"))
        self.assertIn("no stale notes", self.run_("show", "--stale"))
        (self.d / "a.py").write_text("2")
        self.assertIn("STALE, changed: a.py", self.run_("show", "--stale"))
        (self.d / "a.py").unlink()
        self.assertIn("STALE", self.run_("show"))
        self.run_("close", "1", "--why", "redone")
        self.assertIn("no notes", self.run_("show"))
        self.assertIn("#2 saved", self.run_("add", "assume", "ids are not reused"))

    def test_rules(self):
        self.assertIn("needs --evidence", self.run_("add", "finding", "x", ok=False))
        self.assertIn("not a file in this project", self.run_("add", "decision", "x", "--file", "/etc/hosts", ok=False))
        self.assertIn("no open note", self.run_("close", "9", "--why", "x", ok=False))
        for s in ["AKIA" + "A" * 16, "ghp_" + "a" * 36, "password = hunter2hunter2", "postgres://u:pw@h/db",
                  "-----BEGIN RSA PRIVATE KEY-----", "sk-ant-" + "a" * 30, "sk_live_" + "a" * 24,
                  "DB_PASSWORD=hunter2hunter2", "AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI", '{"password": "supersecret123"}',
                  "client_secret = abcdefgh1234"]:
            self.assertIn("credential", self.run_("add", "assume", s, ok=False), s)
        wt = self.d / ".megaswarm/wt/a"
        wt.mkdir(parents=True)
        subprocess.run(["git", "init", "-q"], cwd=wt, check=True)
        self.assertIn("will be deleted", self.run_("add", "assume", "x", ok=False, cwd=wt))
        self.run_("add", "decision", "rotate the token weekly; password rules live in auth.py")

    def test_damaged_line_is_skipped_and_reported(self):
        self.run_("add", "assume", "one")
        with open(self.d / ".megaswarm/hive.jsonl", "a") as f:
            f.write('{"id": 2, "ki')
        self.run_("add", "assume", "two")
        out = self.run_("show")
        self.assertIn("one", out), self.assertIn("two", out), self.assertIn("unreadable line(s) [2]", out)

    def test_concurrent_writers(self):
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(lambda i: self.run_("add", "assume", f"n{i}"), range(16)))
        self.assertEqual(16, self.run_("show").count("assume ("))

    def test_not_visible_to_git(self):
        self.run_("add", "assume", "x")
        r = subprocess.run(["git", "status", "--porcelain"], cwd=self.d, capture_output=True, text=True)
        self.assertNotIn("megaswarm", r.stdout)


if __name__ == "__main__":
    unittest.main()
