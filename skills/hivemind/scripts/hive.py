#!/usr/bin/env python3
"""hive.py: project notes that know when they are stale. Python 3.9+ standard library only."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

KINDS = ["decision", "interface", "finding", "assume", "task", "blocker", "handoff"]
# A net for obvious mistakes, not a secret scanner.
SECRET = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY|\b(?:AKIA|ASIA)[0-9A-Z]{16}\b|\bgh[pousr]_\w{30,}|\bgithub_pat_\w{30,}"
    r"|\bsk[-_][\w-]{20,}|\bxox[abprs]-[\w-]{10,}|\beyJ[\w-]{10,}\.[\w-]{10,}\.|://[^/\s:]+:[^@\s]+@"
    r"|(?i:(?:password|passwd|secret|api[_-]?key|access[_-]?key|token)\b['\"]?\s*[:=]\s*['\"]?[^\s'\"]{8,})")


def root():
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    top = Path(r.stdout.strip() if r.returncode == 0 else ".").resolve()
    if "/.megaswarm/wt/" in top.as_posix() + "/":
        sys.exit("hive.py: this is a worker's worktree and will be deleted. Run it from the main checkout")
    return top


def digest(p):
    return hashlib.sha1(p.read_bytes()).hexdigest()[:12] if p.is_file() else "missing"


def load(path):
    """Replay the log. Returns (open notes by id, highest id, unreadable line numbers)."""
    notes, top, bad = {}, 0, []
    if path.exists():
        for n, line in enumerate(path.read_text("utf-8", "replace").splitlines(), 1):
            try:
                e = json.loads(line)
                if "close" in e:
                    notes.pop(e["close"], None)
                else:
                    e["text"], e["kind"], e["files"].items()
                    notes[e["id"]] = e
                    top = max(top, e["id"])
            except (ValueError, KeyError, TypeError, AttributeError):
                bad.append(n)
    return notes, top, bad


def main(args=None):
    ap = argparse.ArgumentParser(prog="hive.py", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add")
    p.add_argument("kind", choices=KINDS)
    p.add_argument("text")
    for o in ("--why", "--evidence", "--owner"):
        p.add_argument(o, default="")
    p.add_argument("--file", action="append", default=[], help="file this note is about; repeatable")
    p = sub.add_parser("close")
    p.add_argument("id", type=int)
    p.add_argument("--why", required=True)
    p = sub.add_parser("show")
    p.add_argument("--stale", action="store_true", help="only notes whose files changed")
    a = ap.parse_args(args)

    top_dir = root()
    d = top_dir / ".megaswarm"
    if d.is_symlink():
        sys.exit(f"hive.py: {d} is a symlink; refusing to use it")
    path = d / "hive.jsonl"

    if a.cmd == "show":
        notes, _, bad = load(path)
        shown = 0
        for kind in KINDS:
            for e in (e for e in notes.values() if e["kind"] == kind):
                stale = [f for f, h in e["files"].items() if digest(top_dir / f) != h]
                if a.stale and not stale:
                    continue
                shown += 1
                extra = "".join(f" | {k}: {e[k]}" for k in ("why", "evidence", "owner") if e.get(k))
                files = f" | files: {', '.join(e['files'])}" if e["files"] else ""
                print(f"#{e['id']} {kind} ({e['at']}){' STALE, changed: ' + ', '.join(stale) if stale else ''}\n"
                      f"   {e['text']}{extra}{files}")
        if bad:
            print(f"WARNING {path}: skipped unreadable line(s) {bad}")
        if not shown:
            print("no notes" if not a.stale else "no stale notes")
        return 0

    d.mkdir(exist_ok=True)
    (d / ".gitignore").write_text("*\n")
    with open(d / "hive.lock", "w") as lock:
        try:
            import fcntl
            fcntl.flock(lock, fcntl.LOCK_EX)
        except ImportError:
            sys.exit("hive.py: native Windows is not supported; run inside WSL")
        notes, top, _ = load(path)
        if a.cmd == "close":
            if a.id not in notes:
                sys.exit(f"hive.py: no open note #{a.id}")
            e, msg = {"close": a.id, "why": a.why}, f"closed #{a.id}"
        else:
            if a.kind == "finding" and not a.evidence.strip():
                sys.exit("hive.py: a finding needs --evidence. Not checked yet? Use: add assume")
            files = {}
            for f in a.file:
                full = Path(f).resolve()
                if top_dir not in full.parents or not full.is_file():
                    sys.exit(f"hive.py: {f} is not a file in this project")
                files[full.relative_to(top_dir).as_posix()] = digest(full)
            e = {"id": top + 1, "kind": a.kind, "at": time.strftime("%Y-%m-%d"), "text": a.text,
                 "why": a.why, "evidence": a.evidence, "owner": a.owner, "files": files}
            msg = f"#{top + 1} saved"
        if SECRET.search(" ".join(str(v) for v in e.values())):
            sys.exit("hive.py: that looks like a credential. Nothing was saved; note where it is kept instead")
        torn = path.exists() and not path.read_bytes().endswith(b"\n") and path.stat().st_size
        with open(path, "a", encoding="utf-8") as f:
            f.write(("\n" if torn else "") + json.dumps(e, ensure_ascii=False) + "\n")
    print(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
