#!/usr/bin/env python3
"""Compare arms on frozen tasks with hidden tests.

  python3 bench/run.py prepare TASK ARM DIR     copy the fixture, print the prompt
  python3 bench/run.py score TASK DIR           run the hidden tests on the result
  python3 bench/run.py live --model M [...]     prepare, run `claude -p`, score (uses your plan or credits)
  python3 bench/run.py selftest                 hidden tests pass on the reference and fail on the fixture
"""
import argparse
import json
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = sorted(p.name for p in (HERE / "tasks").iterdir())
ARMS = {
    "plain": "{p}",
    "subagents": "{p}\n\nUse subagents to work on this in parallel where that helps.",
    "skill": "/megaswarm:{skill} {p}",
}


def prepare(task, arm, dest):
    src, dest = HERE / "tasks" / task, Path(dest)
    shutil.copytree(src / "repo", dest)
    (dest / ".gitignore").write_text("__pycache__/\n")
    for a in (["init", "-q", "-b", "main"], ["add", "-A"],
              ["-c", "user.name=bench", "-c", "user.email=bench@localhost", "commit", "-qm", "start"]):
        subprocess.run(["git", *a], cwd=dest, check=True)
    return ARMS[arm].format(p=(src / "prompt.md").read_text().strip(), skill=(src / "skill").read_text().strip())


def run_tests(cwd, *args):
    try:
        r = subprocess.run([sys.executable, "-m", "unittest", *args], cwd=cwd, capture_output=True, text=True, timeout=300)
        text = r.stderr
    except subprocess.TimeoutExpired as e:
        text = (e.stderr or b"").decode() if isinstance(e.stderr, bytes) else e.stderr or ""
    ran = re.search(r"^Ran (\d+) test", text, re.M)
    failed = sorted(set(re.findall(r"^(?:FAIL|ERROR): (\S+)", text, re.M)))
    return int(ran[1]) if ran else 0, failed


def hidden_total(task):
    return len(re.findall(r"^    def test_", (HERE / "tasks" / task / "hidden/test_hidden.py").read_text(), re.M))


def score(task, done):
    """Hidden tests run on a copy, so the evaluated code never sees them."""
    done = Path(done)
    with tempfile.TemporaryDirectory() as t:
        work = Path(t) / "w"
        shutil.copytree(done, work, ignore=shutil.ignore_patterns(".git", ".megaswarm", "__pycache__"), symlinks=True)
        own_ran, own_failed = run_tests(work, "discover", "-s", "tests")
        shutil.copy(HERE / "tasks" / task / "hidden/test_hidden.py", work / "hidden_check.py")
        ran, failed = run_tests(work, "hidden_check")
    total = hidden_total(task)
    passed = ran - len(failed) if ran == total else 0
    stat = subprocess.run("git add -AN . && git diff --shortstat HEAD", shell=True, cwd=done, capture_output=True, text=True)
    return {"task": task, "hidden_passed": passed, "hidden_total": total, "solved": passed == total,
            "failed": failed, "own_tests": own_ran, "own_failed": len(own_failed), "diff": stat.stdout.strip()}


def live(a):
    """Same model, tools and spending cap for every arm. User settings and MCP servers are off."""
    jobs = [(t, arm, i) for t in a.task for arm in a.arm for i in range(a.reps)]
    random.Random(a.seed).shuffle(jobs)
    out = HERE / "runs" / time.strftime("%Y%m%d-%H%M%S")
    out.mkdir(parents=True)
    # The skill arm gets the plugin alone. The repository also holds the hidden tests.
    plugin = Path(tempfile.mkdtemp(prefix="bench-plugin-"))
    for part in ("skills", "agents", "hooks", ".claude-plugin"):
        shutil.copytree(HERE.parent / part, plugin / part)
    for task, arm, i in jobs:
        d = Path(tempfile.mkdtemp(prefix="bench-")) / "repo"
        prompt = prepare(task, arm, d)
        cmd = ["claude", "-p", prompt, "--model", a.model, "--output-format", "json", "--strict-mcp-config",
               "--setting-sources", "project", "--permission-mode", "acceptEdits", "--allowedTools", "Bash",
               "--max-budget-usd", str(a.max_usd), "--no-session-persistence"]
        if arm == "skill":
            cmd += ["--plugin-dir", str(plugin)]
        t0 = time.time()
        r = subprocess.run(cmd, cwd=d, capture_output=True, text=True)
        row = {"arm": arm, "rep": i, "model": a.model, "seconds": round(time.time() - t0), **score(task, d)}
        try:
            j = json.loads(r.stdout)
            j = j if isinstance(j, dict) else j[-1]
            row.update(error=j.get("is_error"), usd_estimate=j.get("total_cost_usd"), turns=j.get("num_turns"),
                       agents=(j.get("subagent_stats") or {}).get("spawned"), usage=j.get("modelUsage"))
            if j.get("is_error"):
                row["message"] = str(j.get("result"))[:300]
        except ValueError:
            row["error"] = (r.stderr or r.stdout)[:500]
        with open(out / "results.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps({k: row.get(k) for k in ("task", "arm", "rep", "hidden_passed", "hidden_total", "seconds",
                                                  "usd_estimate", "agents", "message")}), flush=True)
    print(f"results in {out}")


def selftest():
    ok = True
    for task in TASKS:
        for ref in (True, False):
            with tempfile.TemporaryDirectory() as t:
                prepare(task, "plain", Path(t) / "r")
                if ref:
                    shutil.copytree(HERE / "tasks" / task / "reference", Path(t) / "r", dirs_exist_ok=True)
                s = score(task, Path(t) / "r")
            good = s["solved"] == ref
            ok &= good
            print(f"{'ok  ' if good else 'BAD '} {task:<14} {'reference' if ref else 'untouched'} "
                  f"{s['hidden_passed']}/{s['hidden_total']} {s['failed'] if ref else ''}")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("task", choices=TASKS), p.add_argument("arm", choices=ARMS), p.add_argument("dir")
    p = sub.add_parser("score")
    p.add_argument("task", choices=TASKS), p.add_argument("dir")
    p = sub.add_parser("live")
    p.add_argument("--task", nargs="+", choices=TASKS, default=TASKS)
    p.add_argument("--arm", nargs="+", choices=ARMS, default=list(ARMS))
    p.add_argument("--reps", type=int, default=1)
    p.add_argument("--model", required=True)
    p.add_argument("--max-usd", type=float, default=5, help="cap per run")
    p.add_argument("--seed", type=int, default=0)
    sub.add_parser("selftest")
    a = ap.parse_args()
    if a.cmd == "prepare":
        print(prepare(a.task, a.arm, a.dir))
    elif a.cmd == "score":
        print(json.dumps(score(a.task, a.dir)))
    elif a.cmd == "live":
        live(a)
    else:
        return selftest()


if __name__ == "__main__":
    sys.exit(main())
