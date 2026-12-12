#!/usr/bin/env python3
"""Does the test suite notice when a protection is switched off? Slow, so run it by hand:

  python3 tests/mutate.py

Each entry disables one protection in a copy of mega.py. The gate tests must then fail.
"""
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MUTANTS = [
    ("write scope", 'if not in_scope(p, t["writes"])]', "if False]"),
    ("protected files", 'for p in changed if in_scope(p, plan.get("protected", []), fold=True)]', "for p in []]"),
    ("protected files in other case", 'for p in changed if in_scope(p, plan.get("protected", []), fold=True)]',
     'for p in changed if in_scope(p, plan.get("protected", []))]'),
    ("plain folder names", '            yield p + "/**"\n', "            pass\n"),
    ("empty result", "        if not changed:\n", "        if False:\n"),
    ("failing checks", 'if not after["ok"] or missing:', "if missing:"),
    ("promised artifacts", 'missing = [p for p in t.get("artifacts", [])', "missing = [p for p in []"),
    ("symlink out of the repo", 'if os.path.isabs(target) or target.startswith(".."):', "if False:"),
    ("symlink into .git", "elif any(in_scope(x, [\".git\"", "elif False and any(in_scope(x, [\".git\""),
    ("nested repository", 'elif mode == "160000":', "elif False:"),
    ("weak evidence label", '        if before["ok"]:\n            print', "        if False:\n            print"),
    ("parallel limit", 'if run.count("running") >= lim["max_parallel"]:', "if False:"),
    ("agent limit", 'if run.s["spawns"] >= lim["max_agents"]:', "if False:"),
    ("attempt limit", 'again = st["attempts"] < limits(run.s["plan"])["max_attempts"]', "again = True"),
    ("time limit", 'if time.time() - run.s["started"] > lim["max_minutes"] * 60:', "if False:"),
    ("raising limits", "if higher and not a.raise_limits:", "if False:"),
    ("waiting for dependencies", "        if waiting:\n", "        if False:\n"),
    ("indirect dependencies", "if a in above[b] or b in above[a]:",
     "if a in by_id[b].get('deps', []) or b in by_id[a].get('deps', []):"),
    ("final checks", '        if not final["ok"]:', "        if False:"),
    ("visible commands", "    if missing:\n        raise Stop(\"this plan", "    if False:\n        raise Stop(\"this plan"),
    ("uncommitted work in scope", "        if clash:\n", "        if False:\n"),
    ("uncommitted files in new folders", '"-uall", ', ""),
    ("lock", "        fcntl.flock(f, fcntl.LOCK_EX)\n        yield", "        yield"),
    ("reset before the first checks", "        reset_integration(run)\n        checks =", "        checks ="),
    ("wiping ignored files", '"-ffdqx"', '"-ffdq"'),
    ("killing a check's children", "os.killpg(p.pid, signal.SIGKILL)", "p.kill()"),
    ("killing checks on exit", "            finally:  # also when", "            else:  # also when"),
    ("output fence", '"| " + line for', "line for"),
    ("git variables", 'if not k.startswith("GIT_")', "if True"),
    ("naming the worker's own tests", "elif own:", "elif False:"),
    ("trying the worker's tests on the old code", "        if own:  # the worker", "        if False:  # the worker"),
    ("dropped dependencies", "if tid not in gone and gone &", "if False and gone &"),
    ("ignored links", "        if links:  # taken", "        if False:  # taken"),
    ("hook resolves links", "path = Path(os.path.realpath(os.path.join(", "path = Path(os.path.abspath(os.path.join("),
]


def survives(mutant):
    name, old, new = mutant
    with tempfile.TemporaryDirectory() as t:
        d = Path(t) / "repo"
        shutil.copytree(ROOT, d, ignore=shutil.ignore_patterns(".git", "__pycache__", "runs"))
        f = d / "skills/megaswarm/scripts/mega.py"
        text = f.read_text()
        if text.count(old) != 1:
            return f"BROKEN   {name}: the code to change was found {text.count(old)} times"
        f.write_text(text.replace(old, new))
        r = subprocess.run([sys.executable, "-m", "unittest", "-f", "tests.test_mega"], cwd=d, capture_output=True, timeout=600)
    return None if r.returncode else f"SURVIVED {name}"


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        bad = [b for b in ex.map(survives, MUTANTS) if b]
    print("\n".join(bad + [f"{len(MUTANTS) - len(bad)} of {len(MUTANTS)} switched-off protections were noticed"]))
    sys.exit(bool(bad))
